"""Round 8 — alphabet/phonography simulation on the non-numeral frequent core.

Implements docs/vc_induction_spec.md (V/C induction spec, frozen 2026-07-29) with the
Round-8 protocol deltas requested by the workflow orchestrator:

  * corpus prep: reading-order texts, numerals/crescents EXCLUDED with the
    split-not-close rule (a removed sign breaks the sequence into two runs),
    phonographic-candidate set = frequent non-numeral core, TEXTS OF LENGTH >= 3;
  * estimators: Sukhotin (deterministic tie-break), 2-state EM HMM (20 restarts,
    scaled forward-backward, Laplace floor), simulated-annealing auto-loop
    (12,000 iterations, J logged EVERY iteration, 20 restarts);
  * controls, shape-matched to the Harappan run-length profile: X1 ENGLISH letters
    (inline text), X3 CV-syllabary re-encoding, X4 slot-template (no phonology,
    built from the project's own verified sign classes; rigidity sweep -> envelope),
    X5 frequency-matched nulls N1..N4 (each fully re-induced);
  * T7 positional transfer (the primary discriminator), 200 bootstraps, control
    strata subsampled to the Harappan stratum sizes;
  * context groups (object-type prefix and site) run through the same induction,
    plus a group<->sign cross-link network for D3;
  * outputs: data/derived/simulation/{results.json, learning_curve.png,
    alphabet_table.csv, context_network.json}.

Per the spec: J is reported but EXCLUDED from the verdict (X4 covers it);
the verdict is scored on decision-table rows 1-4 only (T7_agree, T7_drop,
V_ratio, hmm_dAlt), anchored on controls, and INDETERMINATE is a legal outcome.

Seed 20260729 everywhere.  Tier: EXPERIMENTAL (instrument).
"""
from __future__ import annotations

import json
import math
import os
import time
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEED = 20260729
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "data", "derived", "simulation")
os.makedirs(OUTDIR, exist_ok=True)

T0_ACCEPT = 0.8          # mean-magnitude worsening move accepted with p=0.8 at it=0
SA_ITERS = 12000
SA_RESTARTS = 20
SA_COOL = 0.9997
SA_TAU = 0.15
SA_LAMBDA = 1.0
HMM_RESTARTS = 20
HMM_MAXIT = 300
HMM_TOL = 1e-7
HMM_EPS = 1e-3
T7_BOOTS = 200
NULL_REPS = 25

# ----------------------------------------------------------------- corpus load

def toks(seq):
    return [t for t in str(seq).split()
            if t and t not in {"/", "?"} and not t.endswith("000")]

NUM = {f"G{n:03d}" for n in list(range(1, 8)) + list(range(13, 20))
       + list(range(31, 42)) + [55, 56]}
CRES = {f"G{n:03d}" for n in range(890, 910)} | {"G798"}
NUMSET = NUM | CRES


def load_texts():
    df = pd.read_csv(os.path.join(ROOT, "data", "processed",
                                  "harappan_corpus_working.csv"), dtype=str).fillna("")
    df = df[df["Sign_System"] == "G"].copy()
    df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)
    df = df[df["_raw"].map(len) > 0]
    df["_read"] = df.apply(
        lambda r: r["_raw"] if r["Reading_Direction"] == "L/R"
        else list(reversed(r["_raw"])), axis=1)
    return df


def block_split(seqs, blockers):
    out = []
    for s in seqs:
        cur = []
        for t in s:
            if t in blockers:
                if cur:
                    out.append(cur)
                cur = []
            else:
                cur.append(t)
        if cur:
            out.append(cur)
    return out


def restrict_runs(runs, keep):
    out = []
    for s in runs:
        cur = []
        for t in s:
            if t in keep:
                cur.append(t)
            else:
                if cur:
                    out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    return out


def top_k(runs, k):
    tf = Counter(t for s in runs for t in s)
    return {g for g, _ in tf.most_common(k)}


def coverage_point(runs, frac=0.80):
    tf = Counter(t for s in runs for t in s)
    tot = sum(tf.values())
    c = 0
    for i, (_, n) in enumerate(tf.most_common(), 1):
        c += n
        if c / tot >= frac:
            return i
    return len(tf)

# --------------------------------------------------------------- corpus object

class Corp:
    """Runs + indexed pairs + token frequencies (singletons count in freq)."""

    def __init__(self, runs):
        self.runs = runs
        self.freq = Counter(t for s in runs for t in s)
        self.syms = sorted(self.freq)
        self.idx = {s: i for i, s in enumerate(self.syms)}
        self.K = len(self.syms)
        self.f = np.array([self.freq[s] for s in self.syms], dtype=float)
        self.pairs = [(self.idx[a], self.idx[b])
                      for s in runs for a, b in zip(s, s[1:])]
        self.ntok = int(self.f.sum())

    def run_lengths(self):
        return [len(s) for s in self.runs]

    def gem_rate(self):
        if not self.pairs:
            return 0.0
        return sum(1 for a, b in self.pairs if a == b) / len(self.pairs)

# ------------------------------------------------------------------- estimators

def sukhotin_pairs(pairs_idx, K):
    """Sukhotin 1962, greedy peel, deterministic tie-break on ascending index."""
    M = np.zeros((K, K))
    for i, j in pairs_idx:
        if i == j:
            continue
        M[i, j] += 1
        M[j, i] += 1
    rs = M.sum(1)
    alive = list(range(K))          # ascending -> max() returns smallest index on tie
    vow = set()
    while alive:
        cand = max(alive, key=lambda i: rs[i])
        if rs[cand] <= 0:
            break
        vow.add(cand)
        alive.remove(cand)
        rs -= 2 * M[:, cand]
    return np.array([1 if i in vow else 0 for i in range(K)], dtype=int)


def orient(lab, f):
    """Convention: class 1 ('V') is the smaller class by token mass."""
    tot = f.sum()
    if tot and f[lab == 1].sum() / tot > 0.5:
        return 1 - lab
    return lab


def J_of(pairs_idx, lab):
    if not pairs_idx:
        return 0.0
    cross = sum(1 for i, j in pairs_idx if lab[i] != lab[j])
    return cross / len(pairs_idx)


def agree_w(labA, labB, f):
    """Token-weighted, orientation-aligned agreement in [0.5, 1]. chance=0.5."""
    m = f[labA == labB].sum() / f.sum() if f.sum() else 0.5
    return max(m, 1 - m)


def vc_acc(lab, gold, f):
    """Token-weighted accuracy vs gold vowel labels, orientation-free."""
    m = f[lab == gold].sum() / f.sum()
    return max(m, 1 - m)

# ---- simulated annealing -----------------------------------------------------

def sa_penalty(rho):
    return SA_LAMBDA * max(0.0, SA_TAU - min(rho, 1 - rho)) / SA_TAU


def sa_J(cross, npairs, mass1, tot):
    return cross / npairs - sa_penalty(mass1 / tot)


def sa_anneal(corp, seed, iters=SA_ITERS, keep_trace=False):
    rng = np.random.default_rng(seed)
    K = corp.K
    f = corp.f
    tot = f.sum()
    pairs = [(i, j) for i, j in corp.pairs]
    npairs = len(pairs)
    nbr = [[] for _ in range(K)]
    for i, j in pairs:
        if i != j:
            nbr[i].append(j)
            nbr[j].append(i)
    nbr = [np.array(v, dtype=int) if v else np.empty(0, dtype=int) for v in nbr]

    lab = rng.integers(0, 2, K)
    cross = sum(1 for i, j in pairs if lab[i] != lab[j])
    mass1 = f[lab == 1].sum()
    Jcur = sa_J(cross, npairs, mass1, tot)

    def delta(s):
        dcross = len(nbr[s]) - 2 * int((lab[nbr[s]] != lab[s]).sum())
        dmass = f[s] if lab[s] == 0 else -f[s]
        return dcross, dmass, sa_J(cross + dcross, npairs, mass1 + dmass, tot) - Jcur

    # T0 calibration: 300 probe flips from the initial labeling
    probes = [abs(delta(int(rng.integers(0, K)))[2]) for _ in range(300)]
    dbar = float(np.mean(probes)) or 1e-4
    T0 = -dbar / math.log(T0_ACCEPT)

    Jbest = Jcur
    lab_best = lab.copy()
    tr_cur = np.empty(iters, dtype=np.float32) if keep_trace else None
    tr_best = np.empty(iters, dtype=np.float32) if keep_trace else None
    dipped = False
    for it in range(iters):
        T = T0 * (SA_COOL ** it)
        s = int(rng.integers(0, K))
        dcross, dmass, dJ = delta(s)
        if dJ >= 0 or rng.random() < math.exp(dJ / max(T, 1e-12)):
            if dJ < 0:
                dipped = True
            lab[s] = 1 - lab[s]
            cross += dcross
            mass1 += dmass
            Jcur += dJ
            if Jcur > Jbest:
                Jbest = Jcur
                lab_best = lab.copy()
        if keep_trace:
            tr_cur[it] = Jcur
            tr_best[it] = Jbest
    lab_best = orient(lab_best, f)
    rho = f[lab_best == 1].sum() / tot if tot else 0.0
    return dict(J=Jbest, lab=lab_best, rho=rho,
                penalty_active=bool(min(rho, 1 - rho) <= SA_TAU),
                dipped=dipped, tr_cur=tr_cur, tr_best=tr_best)


def sa_battery(corp, restarts=SA_RESTARTS, iters=SA_ITERS, keep_trace=False):
    res = [sa_anneal(corp, SEED + r, iters, keep_trace) for r in range(restarts)]
    Js = np.array([r["J"] for r in res])
    best = res[int(Js.argmax())]
    labs = np.stack([r["lab"] for r in res])
    out = dict(J_final=float(Js.max()), J_mean=float(Js.mean()),
               J_sd=float(Js.std()), rho_final=float(best["rho"]),
               penalty_active=bool(best["penalty_active"]),
               all_dipped=bool(all(r["dipped"] for r in res)))
    return out, best["lab"], labs, res

# ---- 2-state EM HMM (batched, scaled) -----------------------------------------

def hmm2(corp, seed):
    runs = [s for s in corp.runs if len(s) >= 2]
    if not runs:
        return None
    K = corp.K
    lens = np.array([len(s) for s in runs])
    N, Tmax = len(runs), int(lens.max())
    obs = np.zeros((N, Tmax), dtype=int)
    for n, s in enumerate(runs):
        obs[n, :len(s)] = [corp.idx[t] for t in s]
    mask = np.arange(Tmax)[None, :] < lens[:, None]

    rng = np.random.default_rng(seed)
    B = rng.dirichlet(np.ones(K), 2)
    A = np.clip(np.full((2, 2), .5) + rng.normal(0, .05, (2, 2)), .01, None)
    A /= A.sum(1, keepdims=True)
    pi = np.array([0.5, 0.5])

    prev = -np.inf
    trace = []
    for it in range(HMM_MAXIT):
        Bo = B[:, obs].transpose(1, 2, 0)              # (N, Tmax, 2)
        alpha = np.zeros((N, Tmax, 2))
        c = np.ones((N, Tmax))
        a0 = pi[None, :] * Bo[:, 0]
        c[:, 0] = a0.sum(1)
        alpha[:, 0] = a0 / c[:, 0, None]
        for t in range(1, Tmax):
            act = mask[:, t]
            at = (alpha[:, t - 1] @ A) * Bo[:, t]
            ct = at.sum(1)
            ct = np.where(ct > 0, ct, 1.0)
            alpha[:, t] = np.where(act[:, None], at / ct[:, None], alpha[:, t])
            c[:, t] = np.where(act, ct, 1.0)
        logL = float(np.log(c).sum())
        trace.append(logL)

        beta = np.ones((N, Tmax, 2))
        for t in range(Tmax - 2, -1, -1):
            has_next = lens > t + 1
            bt = ((Bo[:, t + 1] * beta[:, t + 1]) @ A.T) / c[:, t + 1, None]
            beta[:, t] = np.where(has_next[:, None], bt, beta[:, t])

        gamma = alpha * beta
        gs = gamma.sum(2, keepdims=True)
        gamma = np.where(gs > 0, gamma / np.where(gs > 0, gs, 1), 0.5)

        Anum = np.zeros((2, 2))
        for t in range(Tmax - 1):
            val = lens > t + 1
            if not val.any():
                break
            xi = (alpha[val, t, :, None] * A[None] *
                  (Bo[val, t + 1] * beta[val, t + 1])[:, None, :] /
                  c[val, t + 1, None, None])
            Anum += xi.sum(0)
        BnumK = np.zeros((K, 2))
        for t in range(Tmax):
            val = mask[:, t]
            if not val.any():
                break
            np.add.at(BnumK, obs[val, t], gamma[val, t])

        pi = gamma[:, 0].sum(0)
        pi /= pi.sum()
        A = Anum / np.where(Anum.sum(1, keepdims=True) > 0,
                            Anum.sum(1, keepdims=True), 1)
        B = (BnumK.T + HMM_EPS)
        B /= B.sum(1, keepdims=True)

        if abs(logL - prev) / max(1.0, abs(logL)) < HMM_TOL:
            break
        prev = logL

    w = np.linalg.matrix_power(A, 200)[0]
    q = w[:, None] * B                                    # (2, K)
    q = q / q.sum(0, keepdims=True)
    lab = q.argmax(0)
    conf = q.max(0)
    dAlt = 0.5 * (A[0, 1] + A[1, 0]) - 0.5 * (A[0, 0] + A[1, 1])
    return dict(logL=logL, iters=it + 1, capped=bool(it + 1 >= HMM_MAXIT),
                A=A, lab=lab, conf=conf, dAlt=float(dAlt), trace=trace)


def hmm_battery(corp, restarts=HMM_RESTARTS):
    res = [hmm2(corp, SEED + r) for r in range(restarts)]
    res = [r for r in res if r is not None]
    if not res:
        return None, None, None, None
    Ls = np.array([r["logL"] for r in res])
    best = res[int(Ls.argmax())]
    f = corp.f
    purity = float((f * best["conf"]).sum() / f.sum())
    labs = np.stack([orient(r["lab"], f) for r in res])
    out = dict(hmm_logL=float(Ls.max()), logL_spread=float(Ls.max() - Ls.min()),
               hmm_iters=int(best["iters"]), hmm_capped=bool(best["capped"]),
               hmm_dAlt=best["dAlt"], hmm_purity=purity,
               dAlt_all=[round(float(r["dAlt"]), 4) for r in res])
    return out, orient(best["lab"], f), labs, best["trace"]

# ---- T7 positional transfer ----------------------------------------------------

def strata(runs, idx):
    P0 = [(idx[r[0]], idx[r[1]]) for r in runs if len(r) >= 2]
    P1 = [(idx[r[i]], idx[r[i + 1]]) for r in runs if len(r) >= 3
          for i in range(1, len(r) - 1)]
    return P0, P1


def t7_once(P0, P1, K, f):
    L0 = sukhotin_pairs(P0, K)
    L1 = sukhotin_pairs(P1, K)
    seen0 = {i for p in P0 for i in p}
    seen1 = {i for p in P1 for i in p}
    both = np.array(sorted(seen0 & seen1), dtype=int)
    if len(both) == 0:
        return 0.5, 0.0
    ag = agree_w(L0[both], L1[both], f[both])
    drop = J_of(P1, L1) - J_of(P1, L0)
    return ag, drop


def t7(runs, K_target=40, boots=T7_BOOTS, sub=None, seed=SEED):
    """sub=(n0,n1): subsample control strata to Harappan sizes."""
    keep = top_k(runs, K_target)
    rr = restrict_runs(runs, keep)
    corp = Corp(rr)
    rng = np.random.default_rng(seed)

    def build(runs_):
        P0, P1 = strata(runs_, corp.idx)
        if sub:
            if len(P0) > sub[0]:
                P0 = [P0[i] for i in rng.choice(len(P0), sub[0], replace=False)]
            if len(P1) > sub[1]:
                P1 = [P1[i] for i in rng.choice(len(P1), sub[1], replace=False)]
        return P0, P1

    P0, P1 = build(corp.runs)
    ag, drop = t7_once(P0, P1, corp.K, corp.f)
    ags, drops = [], []
    for _ in range(boots):
        bs = [corp.runs[i] for i in rng.integers(0, len(corp.runs), len(corp.runs))]
        b0, b1 = build(bs)
        if not b0 or not b1:
            continue
        a, d = t7_once(b0, b1, corp.K, corp.f)
        ags.append(a)
        drops.append(d)
    ci = (lambda v: [float(np.percentile(v, 2.5)),
                     float(np.percentile(v, 97.5))] if v else None)
    return dict(T7_agree=float(ag), T7_drop=float(drop),
                agree_CI=ci(ags), drop_CI=ci(drops),
                n_pairs_opening=len(P0), n_pairs_interior=len(P1))

# ---- nulls ---------------------------------------------------------------------

def null_J(corp, kind, rng):
    if kind == "N4":
        pairs = list(corp.pairs)
        for _ in range(20 * len(pairs)):
            a, b = rng.integers(0, len(pairs), 2)
            (i1, j1), (i2, j2) = pairs[a], pairs[b]
            pairs[a], pairs[b] = (i1, j2), (i2, j1)
        lab = sukhotin_pairs(pairs, corp.K)
        return J_of(pairs, lab)
    if kind == "N1":
        p = corp.f / corp.f.sum()
        runs = [[corp.syms[i] for i in rng.choice(corp.K, len(s), p=p)]
                for s in corp.runs]
    elif kind == "N2":
        runs = []
        for s in corp.runs:
            t = list(s)
            rng.shuffle(t)
            runs.append(t)
    elif kind == "N3":
        multi = [s for s in corp.runs if len(s) >= 2]
        singles = [s for s in corp.runs if len(s) == 1]
        ini = [s[0] for s in multi]
        fin = [s[-1] for s in multi]
        med = [t for s in multi for t in s[1:-1]]
        rng.shuffle(ini); rng.shuffle(fin); rng.shuffle(med)
        runs, mi = [], 0
        for s in multi:
            k = len(s) - 2
            runs.append([ini.pop()] + med[mi:mi + k] + [fin.pop()])
            mi += k
        runs += singles
    c = Corp(runs)
    lab = sukhotin_pairs(c.pairs, c.K)
    return J_of(c.pairs, lab)


def null_battery(corp, J_ref, reps=NULL_REPS):
    out = {}
    for koff, kind in enumerate(("N1", "N2", "N3", "N4")):
        rng = np.random.default_rng(SEED + 101 * (koff + 1))
        vals = np.array([null_J(corp, kind, rng) for _ in range(reps)])
        mu, sd = float(vals.mean()), float(vals.std())
        out[kind] = dict(J_null=mu, sd=sd, dJ=float(J_ref - mu),
                         z=float((J_ref - mu) / sd) if sd else None)
    return out

# ---- full battery ---------------------------------------------------------------

def unicity(J, p0, K, npairs):
    if J <= p0 or J >= 1 or p0 <= 0:
        return None
    D = J * math.log2(J / p0) + (1 - J) * math.log2((1 - J) / (1 - p0))
    return dict(bits=K - 1, D_per_pair=D, N_unicity=(K - 1) / D,
                ratio=npairs / ((K - 1) / D))


def battery(name, runs, gold=None, keep_trace=False, t7_sub=None,
            sa_restarts=SA_RESTARTS, hmm_restarts=HMM_RESTARTS,
            with_nulls=True, with_t7=True, t7_K=40):
    t_start = time.time()
    corp = Corp(runs)
    res = dict(corpus=name, inv=corp.K, runs=len(corp.runs),
               tokens=corp.ntok, pairs=len(corp.pairs),
               singleton_runs=sum(1 for s in corp.runs if len(s) == 1),
               gem_rate=round(corp.gem_rate(), 5))

    lab_suk = orient(sukhotin_pairs(corp.pairs, corp.K), corp.f)
    res["J_sukhotin"] = round(J_of(corp.pairs, lab_suk), 4)
    res["nV"] = int(lab_suk.sum())
    res["V_ratio"] = round(res["nV"] / corp.K, 4)
    res["Vmass"] = round(float(corp.f[lab_suk == 1].sum() / corp.f.sum()), 4)

    sa_out, lab_sa, labs_sa, sa_res = sa_battery(corp, sa_restarts,
                                                 keep_trace=keep_trace)
    res.update({k: (round(v, 4) if isinstance(v, float) else v)
                for k, v in sa_out.items()})

    hmm_out, lab_hmm, labs_hmm, hmm_trace = hmm_battery(corp, hmm_restarts)
    if hmm_out:
        res.update({k: (round(v, 4) if isinstance(v, float) else v)
                    for k, v in hmm_out.items() if k != "dAlt_all"})
        res["hmm_dAlt_restarts"] = hmm_out["dAlt_all"]
        res["agree_suk_hmm"] = round(agree_w(lab_suk, lab_hmm, corp.f), 4)
        res["agree_hmm_sa"] = round(agree_w(lab_hmm, lab_sa, corp.f), 4)
    res["agree_suk_sa"] = round(agree_w(lab_suk, lab_sa, corp.f), 4)

    if gold is not None:
        g = np.array([gold.get(s, 0) for s in corp.syms])
        res["VCacc_suk"] = round(vc_acc(lab_suk, g, corp.f), 4)
        res["VCacc_sa"] = round(vc_acc(lab_sa, g, corp.f), 4)
        if hmm_out:
            res["VCacc_hmm"] = round(vc_acc(lab_hmm, g, corp.f), 4)

    if with_nulls:
        res["nulls"] = null_battery(corp, res["J_sukhotin"])
        p0 = res["nulls"]["N4"]["J_null"]
        u = unicity(res["J_sukhotin"], p0, corp.K, len(corp.pairs))
        res["unicity"] = ({k: round(v, 4) if isinstance(v, float) else v
                           for k, v in u.items()} if u else None)

    if with_t7:
        res["t7"] = t7(runs, K_target=t7_K, sub=t7_sub)

    # per-sign stability across restarts (SA and HMM), aligned to majority
    def stab(labs):
        if labs is None:
            return None
        maj = (labs.mean(0) >= 0.5).astype(int)
        aligned = []
        for L in labs:
            m = corp.f[L == maj].sum() / corp.f.sum()
            aligned.append(L if m >= 0.5 else 1 - L)
        aligned = np.stack(aligned)
        p1 = aligned.mean(0)
        return np.maximum(p1, 1 - p1), (aligned.mean(0) >= 0.5).astype(int)

    st_sa, maj_sa = stab(labs_sa)
    st_hmm, maj_hmm = (stab(labs_hmm) if labs_hmm is not None else (None, None))
    res["stab_type_mean"] = round(float(st_sa.mean()), 4)
    res["stab_token_mean"] = round(float((corp.f * st_sa).sum() / corp.f.sum()), 4)
    res["frac_ge_090"] = round(float((st_sa >= 0.90).mean()), 4)
    res["frac_ge_095"] = round(float((st_sa >= 0.95).mean()), 4)
    res["elapsed_s"] = round(time.time() - t_start, 1)

    per_sign = dict(syms=corp.syms, freq=corp.f.tolist(),
                    suk=lab_suk.tolist(), sa=maj_sa.tolist(),
                    hmm=(lab_hmm.tolist() if lab_hmm is not None else None),
                    stab_sa=st_sa.tolist(),
                    stab_hmm=(st_hmm.tolist() if st_hmm is not None else None))
    traces = dict(
        sa_cur=[r["tr_cur"] for r in sa_res] if keep_trace else None,
        sa_best=[r["tr_best"] for r in sa_res] if keep_trace else None,
        hmm=hmm_trace)
    return res, per_sign, traces, corp

# --------------------------------------------------------------- control corpora

ENGLISH_TEXT = """
The river rises in the high mountains where the snow melts slowly through the
long spring, and it gathers strength from a hundred small streams before it
reaches the plain. Along its banks the first farmers settled, because the flood
brought fresh silt every year and the harvest was certain even when the rains
failed. In time the villages grew into towns, and the towns learned to trade
with one another, sending grain and cotton and dried fish up and down the water
in flat boats steered with long poles. A city is a promise that strangers can
keep. When the boats came in, the porters carried the bales to the warehouses,
and the clerks stood at the doors with their tablets, marking what came in and
what went out, who had paid and who still owed, which house had sent the goods
and which house would receive them. Writing did not begin with poetry; it began
with accounts, with the patient counting of jars and bundles, with the need to
remember promises after the people who made them had gone back down the river.
The signs the clerks used were simple at first, a picture of the thing itself,
a jar for a jar, a fish for a fish. But a picture cannot show a debt or a name
or the difference between what is owed and what is given freely, and so the
signs slowly bent away from pictures and became marks of speech, or marks of
office, or marks of number, and only the clerks could say which was which.
Consider how a seal works. A merchant presses a carved stone into soft clay,
and the image stands for the merchant himself, for his house and his word. The
seal does not need to be read aloud; it needs to be recognised. A thousand
seals in a city are a thousand signatures, and the difference between a
signature and a sentence is the difference between a name and a story. Some
scripts never wanted to tell stories. They wanted to certify, to warrant, to
close an account and open another, and they did this so well that for
centuries nobody needed them to do anything else. The wheel turns in the
potters lane from before dawn until the light fails, and the same shapes come
off the wheel by the hundred, tall jars for oil, wide bowls for grain, narrow
necked flasks for the sweet water that sellers carry through the streets. On
the shoulder of some jars the potter scratches a mark before the clay dries,
one mark for his own workshop and sometimes a second for the buyer who ordered
the batch. Nobody taught these marks in a school. They pass from master to
apprentice with the trade itself, the way the shape of the jar passes, and a
stranger who wants to learn them must first learn whose hands make what.
In the evening the streets narrow toward the river gate, and the carts wait in
a line while the officers of the gate look at each load and press their stamps
into the wet clay tags that hang from the netting. A tag is a small thing, but
it carries the whole authority of the city on its face. If the tag is broken
the load is suspect, and the carter must wait in the sun while a runner goes
to the office of weights and asks whether the seal was ever issued at all.
Order of this kind does not come from kings alone. It comes from ten thousand
small agreements kept every day, from the man who measures barley with a level
stroke of the stick, from the woman who weaves the standard width of cloth,
from the boy who learns that the long stroke means ten and the short stroke
means one and that the crescent doubles whatever stands beside it. Number is
the first grammar. Before anyone wrote a prayer, someone wrote four, and then
wrote it again under a different sign to say four of what. The scholars who
came later, digging in the ruined mounds, found the tablets and the seals and
the potters marks all mixed together in the same streets, and they argued for
a hundred years about which marks were words and which were only badges. The
argument was never idle. A word implies a language, a language implies a
people, and a people implies a history that someone alive today may claim or
deny. So the small stones with their carved bulls and their brief rows of
signs became witnesses in disputes they could not understand, and every new
method, every count and table and clever statistic, was another way of asking
the same old question: did these people write their speech, or did they write
their world? Perhaps the honest answer is that a city can be full of writing
and still keep its voice to itself. The clerk at the warehouse door did not
need to spell the sound of his own name; the seal did that work, and the
number signs did the rest. What survives of such a city is exact and silent,
like a ledger with the names torn out. We can count what they counted. We
cannot yet say what they called it. And still the river rises every spring,
and the silt comes down to the plain, and the mounds by the dry channel keep
their rows of small stones facing upward, patient as clerks, waiting for the
account to be settled. Whoever walks there picks up a broken seal and feels
the old authority in it, the pressure of a hand five thousand years gone,
saying in a script nobody reads: this was weighed, this was measured, this
was true. The dig season ends when the heat comes. The trenches are covered
with sand against the wind, the finds are wrapped in cotton and carried to
the store rooms, and the long tables fill with trays of numbered fragments.
At night the epigraphers sit with their drawings and sort the signs into
families, the tall signs and the round signs, the signs that always begin a
line and the signs that always end one, the signs that never appear twice in
the same short text. Slowly the families take shape, and the shape is itself
a kind of answer, though not the answer anyone wanted. For the pattern of a
list is not the pattern of a song, and whatever these rows of signs are
doing, they do it the way a form does it, one entry to a slot, one slot to a
purpose, everything in its place and nothing said twice, which is how an
office speaks when it must be understood by everyone and trusted by all.
"""


def english_letters():
    words = [''.join(ch for ch in w.lower() if ch.isalpha())
             for w in ENGLISH_TEXT.split()]
    return ''.join(w for w in words if len(w) >= 2)


def chunk_stream(stream, lens):
    """Cut a token stream into runs matching the target length sequence.
    Tiles the stream if it is shorter than the token budget."""
    need = sum(lens)
    while len(stream) < need:
        stream = stream + stream
    out, p = [], 0
    for L in lens:
        out.append(list(stream[p:p + L]))
        p += L
    return out


def cv_stream(letters):
    V = set("aeiou")
    out, i = [], 0
    while i < len(letters):
        ch = letters[i]
        if ch in V:
            out.append(ch)
            i += 1
        elif i + 1 < len(letters) and letters[i + 1] in V:
            out.append(ch + letters[i + 1])
            i += 2
        else:
            i += 1
    return out

# X4 slot template: the project's own verified sign classes (generate_decipherments.LEX)
X4_CLASSES = {
    "EMBLEM": ["G820", "G817", "G861", "G920", "G550", "G692", "G690", "G503",
               "G790", "G368", "G365", "G575", "G850"],
    "ROLE": ["G090", "G100", "G140", "G151", "G154", "G156", "G125", "G142"],
    "LINK": ["G060", "G176", "G590", "G435", "G440", "G436", "G460", "G530",
             "G482", "G923", "G717", "G070", "G495", "G350", "G413"],
    "COMMODITY": ["G220", "G240", "G235", "G233", "G231", "G219", "G242", "G243",
                  "G255", "G803", "G806", "G840", "G845", "G415", "G416", "G705",
                  "G706", "G388", "G384"],
    "CLOSE": ["G740", "G741", "G742", "G760", "G400", "G520", "G390", "G405",
              "G407", "G700", "G617", "G615", "G527"],
}
X4_BODY = ["ROLE", "LINK", "COMMODITY"]


def x4_corpus(lens, p_emb, p_close, jitter, seed):
    rng = np.random.default_rng(seed)
    zipf = {c: np.array([1.0 / (i + 1) for i in range(len(v))])
            for c, v in X4_CLASSES.items()}
    for c in zipf:
        zipf[c] /= zipf[c].sum()
    out = []
    for L in lens:
        slots = []
        use_emb = rng.random() < p_emb
        use_close = rng.random() < p_close
        if use_emb:
            slots.append("EMBLEM")
        nbody = L - len(slots) - (1 if use_close else 0)
        for b in range(max(0, nbody)):
            slots.append(X4_BODY[b % 3])
        if use_close and len(slots) < L:
            slots.append("CLOSE")
        while len(slots) < L:
            slots.append(X4_BODY[len(slots) % 3])
        slots = slots[:L]
        for i in range(len(slots) - 1):
            if rng.random() < jitter:
                slots[i], slots[i + 1] = slots[i + 1], slots[i]
        out.append([X4_CLASSES[c][rng.choice(len(X4_CLASSES[c]), p=zipf[c])]
                    for c in slots])
    return out

# ------------------------------------------------------------------------- main

def main():
    t_all = time.time()
    print("=== Round 8 alphabet simulation (spec: docs/vc_induction_spec.md) ===")
    df = load_texts()
    texts_all = list(df["_read"])
    df3 = df[df["_read"].map(len) >= 3]
    texts = list(df3["_read"])
    print(f"texts total={len(texts_all)}  len>=3={len(texts)}")

    runs_nonum = block_split(texts, NUMSET)
    stream = Corp(runs_nonum)
    K80 = coverage_point(runs_nonum, 0.80)
    CORE67 = top_k(runs_nonum, 67)
    CORE_K80 = top_k(runs_nonum, K80)
    cov67 = sum(stream.freq[s] for s in CORE67) / stream.ntok
    print(f"numeral-split: runs={len(runs_nonum)} tokens={stream.ntok} "
          f"types={stream.K}  80%-coverage K={K80}  67-core covers {cov67:.3f}")

    HAR67 = restrict_runs(runs_nonum, CORE67)
    HAR_K80 = restrict_runs(runs_nonum, CORE_K80)
    LEN = [len(s) for s in HAR67]
    NTOK = sum(LEN)
    print(f"HAR67: runs={len(HAR67)} tokens={NTOK}")

    # ---------------- controls, shape-matched to HAR67 run lengths -------------
    letters = english_letters()
    print(f"inline English letters available: {len(letters)}")
    X1 = chunk_stream(letters, LEN)
    gold_en = {ch: (1 if ch in "aeiou" else 0)
               for ch in sorted(set(''.join(letters)))}

    cv = cv_stream(letters)
    X3_full = chunk_stream(cv, LEN)
    X3 = restrict_runs(X3_full, top_k(X3_full, 67))

    rng = np.random.default_rng(SEED)
    N2_runs = []
    for s in HAR67:
        t = list(s)
        rng.shuffle(t)
        N2_runs.append(t)

    X4_central = x4_corpus(LEN, 0.55, 0.55, 0.15, SEED)

    # ---------------- full batteries -------------------------------------------
    results, per_signs, all_traces = {}, {}, {}

    def run(name, runs, **kw):
        print(f"-- battery: {name}")
        r, ps, tr, corp = battery(name, runs, **kw)
        results[name] = r
        per_signs[name] = ps
        all_traces[name] = tr
        print(f"   J_suk={r['J_sukhotin']} J_sa={r['J_final']} nV={r['nV']} "
              f"Vratio={r['V_ratio']} dAlt={r.get('hmm_dAlt')} "
              f"T7={r.get('t7', {}).get('T7_agree')} ({r['elapsed_s']}s)")
        return corp

    corp67 = run("HARAPPAN_K67", HAR67, keep_trace=True)
    h_t7 = results["HARAPPAN_K67"]["t7"]
    SUB = (h_t7["n_pairs_opening"], h_t7["n_pairs_interior"])

    run("X1_ENGLISH", X1, gold=gold_en, keep_trace=True, t7_sub=SUB, t7_K=26)
    run("X3_CVSYLL", X3, keep_trace=True, t7_sub=SUB)
    run("N2_SHUFFLED_NULL", N2_runs, keep_trace=True, t7_sub=SUB)
    run("X4_SLOT_TEMPLATE", X4_central, t7_sub=SUB)
    run("HARAPPAN_K80", HAR_K80, with_t7=False)

    # X3 full-inventory J (no top-67 restriction), report only
    c3f = Corp(X3_full)
    lab3f = orient(sukhotin_pairs(c3f.pairs, c3f.K), c3f.f)
    results["X3_CVSYLL"]["J_full_inventory"] = round(J_of(c3f.pairs, lab3f), 4)
    results["X3_CVSYLL"]["inv_full"] = c3f.K

    # ---------------- X4 rigidity sweep -> envelope -----------------------------
    print("-- X4 sweep (envelope)")
    sweep = []
    for pe in (0.3, 0.55, 0.8):
        for pc in (0.3, 0.55, 0.8):
            for jit in (0.0, 0.15, 0.3):
                for rep in range(3):
                    xr = x4_corpus(LEN, pe, pc, jit, SEED + rep * 977
                                   + int(pe * 100) * 7 + int(pc * 100) * 13
                                   + int(jit * 100) * 31)
                    c = Corp(xr)
                    lab = orient(sukhotin_pairs(c.pairs, c.K), c.f)
                    row = dict(p_emb=pe, p_close=pc, jitter=jit, rep=rep,
                               J=round(J_of(c.pairs, lab), 4),
                               V_ratio=round(float(lab.sum()) / c.K, 4),
                               gem=round(c.gem_rate(), 5))
                    if rep == 0:
                        tt = t7(xr, K_target=40, boots=0, sub=SUB,
                                seed=SEED + int(pe * 100 + pc * 10 + jit * 1000))
                        row["T7_agree"] = round(tt["T7_agree"], 4)
                        row["T7_drop"] = round(tt["T7_drop"], 4)
                    if rep == 0 and abs(pe - pc) < 1e-9:
                        h, _, _, _ = hmm_battery(c, restarts=10)
                        row["dAlt"] = round(h["hmm_dAlt"], 4)
                    sweep.append(row)
    env = {}
    for k in ("J", "V_ratio", "gem", "T7_agree", "T7_drop", "dAlt"):
        vals = [r[k] for r in sweep if k in r]
        env[k] = [float(min(vals)), float(max(vals))]
    results["X4_sweep"] = dict(rows=sweep, envelope=env)
    print(f"   envelope: {env}")

    # ---------------- K sweep + protocol sensitivities --------------------------
    ksweep = {}
    for K in sorted({40, 50, 60, 67, 80, K80, 100, 120}):
        c = Corp(restrict_runs(runs_nonum, top_k(runs_nonum, K)))
        lab = orient(sukhotin_pairs(c.pairs, c.K), c.f)
        ksweep[str(K)] = dict(J=round(J_of(c.pairs, lab), 4), nV=int(lab.sum()),
                              pairs=len(c.pairs))
    # continuity with the spec pilot: all text lengths (no >=3 filter)
    runs_all = restrict_runs(block_split(texts_all, NUMSET),
                             top_k(block_split(texts_all, NUMSET), 67))
    c_all = Corp(runs_all)
    lab_all = orient(sukhotin_pairs(c_all.pairs, c_all.K), c_all.f)
    # delete-and-close protocol variant
    dc = [[t for t in s if t in CORE67] for s in texts]
    dc = [s for s in dc if len(s) >= 2]
    c_dc = Corp(dc)
    lab_dc = orient(sukhotin_pairs(c_dc.pairs, c_dc.K), c_dc.f)
    results["sensitivity"] = dict(
        k_sweep=ksweep,
        all_lengths_K67=dict(J=round(J_of(c_all.pairs, lab_all), 4),
                             nV=int(lab_all.sum()), pairs=len(c_all.pairs)),
        delete_and_close_K67=dict(J=round(J_of(c_dc.pairs, lab_dc), 4),
                                  pairs=len(c_dc.pairs)))

    # ---------------- context groups -------------------------------------------
    print("-- context groups")
    def obj_group(o):
        p = str(o).split(":")[0]
        return p if p in {"SEAL", "TAB", "POT", "UC"} else "OTHER_OBJ"

    def site_group(s):
        return {"Mohenjo-daro": "MOHENJO_DARO", "Harappa": "HARAPPA"}.get(s, "OTHER_SITE")

    groups = {}
    df3g = df3.copy()
    df3g["_obj"] = df3g["Object_Type"].map(obj_group)
    df3g["_site"] = df3g["Find_Spot"].map(site_group)
    for col, names in (("_obj", ["SEAL", "TAB", "POT", "UC", "OTHER_OBJ"]),
                       ("_site", ["MOHENJO_DARO", "HARAPPA", "OTHER_SITE"])):
        for g in names:
            sub = list(df3g[df3g[col] == g]["_read"])
            if not sub:
                continue
            gr = restrict_runs(block_split(sub, NUMSET), CORE67)
            gc = Corp(gr)
            if len(gc.pairs) < 30:
                groups[g] = dict(n_texts=len(sub), pairs=len(gc.pairs),
                                 verdict="SKIPPED (too few pairs)")
                continue
            lab = orient(sukhotin_pairs(gc.pairs, gc.K), gc.f)
            sa_out, _, _, _ = sa_battery(gc, restarts=10, iters=6000)
            hm, _, _, _ = hmm_battery(gc, restarts=10)
            rngg = np.random.default_rng(SEED + 5)
            p0 = float(np.mean([null_J(gc, "N4", rngg) for _ in range(10)]))
            J = J_of(gc.pairs, lab)
            u = unicity(J, p0, gc.K, len(gc.pairs))
            groups[g] = dict(
                n_texts=len(sub), runs=len(gc.runs), tokens=gc.ntok,
                pairs=len(gc.pairs), inv=gc.K,
                J_sukhotin=round(J, 4), nV=int(lab.sum()),
                V_ratio=round(float(lab.sum()) / gc.K, 4),
                J_sa=sa_out["J_final"],
                hmm_dAlt=(hm or {}).get("hmm_dAlt"),
                hmm_purity=(hm or {}).get("hmm_purity"),
                unicity_ratio=(round(u["ratio"], 2) if u else None),
                powered=bool(u and u["ratio"] >= 1.5))
            print(f"   {g:<13} texts={len(sub):>5} pairs={len(gc.pairs):>5} "
                  f"J={J:.3f} dAlt={(hm or {}).get('hmm_dAlt')} "
                  f"unicity={groups[g]['unicity_ratio']}")
    results["context_groups"] = groups

    # ---------------- cross-link network (D3) -----------------------------------
    top40 = [s for s, _ in Counter(
        t for s_ in HAR67 for t in s_).most_common(40)]
    ps = per_signs["HARAPPAN_K67"]
    cls_lookup = {}
    for s, st, sa_l, hm_l, sk_l in zip(ps["syms"], ps["stab_sa"], ps["sa"],
                                       ps["hmm"] or [None] * len(ps["syms"]),
                                       ps["suk"]):
        agree3 = (hm_l is not None and sa_l == hm_l == sk_l)
        if st >= 0.90 and agree3:
            cls_lookup[s] = "V-like" if sa_l == 1 else "C-like"
        else:
            cls_lookup[s] = "UNSTABLE"

    gnodes, gvecs = [], {}
    for g, gd in groups.items():
        if "verdict" in gd:
            continue
        sub = list(df3g[(df3g["_obj"] == g) | (df3g["_site"] == g)]["_read"])
        cnt = Counter(t for s in restrict_runs(block_split(sub, NUMSET), CORE67)
                      for t in s)
        gvecs[g] = np.array([cnt.get(s, 0) for s in top40], dtype=float)
        gnodes.append(dict(id=g, kind="group", n_texts=gd["n_texts"],
                           J=gd["J_sukhotin"], dAlt=gd.get("hmm_dAlt")))
    har_freq = Counter(t for s_ in HAR67 for t in s_)
    nodes = gnodes + [dict(id=s, kind="sign", freq=int(har_freq[s]),
                           cls=cls_lookup.get(s, "UNSTABLE")) for s in top40]
    links = []
    for g, vec in gvecs.items():
        tot = vec.sum()
        for s, w in zip(top40, vec):
            if w > 0:
                links.append(dict(source=g, target=s, weight=int(w),
                                  share=round(float(w / tot), 4)))
    gnames = list(gvecs)
    for i in range(len(gnames)):
        for j in range(i + 1, len(gnames)):
            a, b = gvecs[gnames[i]], gvecs[gnames[j]]
            cos = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
            links.append(dict(source=gnames[i], target=gnames[j],
                              weight=round(cos, 4), kind="group-group"))
    network = dict(nodes=nodes, links=links,
                   note="bipartite group->sign token weights + group-group cosine "
                        "similarity over top-40 core sign frequency vectors")
    with open(os.path.join(OUTDIR, "context_network.json"), "w",
              encoding="utf-8") as fh:
        json.dump(network, fh, indent=1)

    # ---------------- decision table (pre-registered, spec section 6) ------------
    H = results["HARAPPAN_K67"]
    t7a, t7d = H["t7"]["T7_agree"], H["t7"]["T7_drop"]
    vr, dalt = H["V_ratio"], H["hmm_dAlt"]
    x4e = results["X4_sweep"]["envelope"]

    def band(val, alpha, syll, logo):
        cols = []
        if alpha(val):
            cols.append("ALPHABET")
        if syll(val):
            cols.append("SYLLABARY")
        if logo(val):
            cols.append("LOGO/FORMULARY")
        return cols or ["OUTSIDE-ALL-BANDS"]

    rows = {
        "1_T7_agree": dict(
            value=t7a, CI=H["t7"]["agree_CI"],
            bands=band(t7a, lambda v: v >= 0.87,
                       lambda v: 0.70 <= v <= 0.82, lambda v: v <= 0.60),
            in_X4_envelope=bool(x4e["T7_agree"][0] <= t7a <= x4e["T7_agree"][1]),
            diagnostic="YES - primary"),
        "2_T7_drop": dict(
            value=t7d, CI=H["t7"]["drop_CI"],
            bands=band(t7d, lambda v: v <= 0.02,
                       lambda v: 0.02 < v <= 0.06, lambda v: v >= 0.15),
            in_X4_envelope=bool(x4e["T7_drop"][0] <= t7d <= x4e["T7_drop"][1]),
            diagnostic="YES - primary"),
        "3_V_ratio": dict(
            value=vr,
            bands=band(vr, lambda v: 0.29 <= v <= 0.38,
                       lambda v: 0.40 <= v <= 0.48, lambda v: False),
            in_X4_envelope=bool(x4e["V_ratio"][0] <= vr <= x4e["V_ratio"][1]),
            diagnostic="YES vs X3; NO vs X4 (envelope covers alphabet band)"),
        "4_hmm_dAlt": dict(
            value=dalt, restarts=H["hmm_dAlt_restarts"],
            bands=band(dalt, lambda v: v >= 0.55,
                       lambda v: 0.45 <= v <= 0.60, lambda v: v < 0),
            in_X4_envelope=bool(x4e["dAlt"][0] <= dalt <= x4e["dAlt"][1]),
            X4_dAlt_envelope=x4e["dAlt"],
            diagnostic="YES (sign is first-class)"),
        "6_gem_rate": dict(
            value=H["gem_rate"],
            note="separates live encoding from X4 only; F2 void vs allography",
            X4_envelope=x4e["gem"], diagnostic="only against X4"),
        "7_J": dict(
            value_sa=H["J_final"], value_suk=H["J_sukhotin"],
            X4_envelope=x4e["J"],
            diagnostic="NO - pre-registered non-diagnostic (X4 covers all bands)"),
    }
    r1, r2 = rows["1_T7_agree"]["bands"], rows["2_T7_drop"]["bands"]
    r3, r4 = rows["3_V_ratio"]["bands"], rows["4_hmm_dAlt"]["bands"]
    alpha_ok = all("ALPHABET" in r for r in (r1, r2, r3, r4))
    syll_ok = (all("SYLLABARY" in r for r in (r1, r2, r3)) and dalt > 0)
    logo_ok = (("LOGO/FORMULARY" in r1 and "LOGO/FORMULARY" in r2) or
               all(rows[k]["in_X4_envelope"] for k in
                   ("1_T7_agree", "2_T7_drop", "3_V_ratio", "4_hmm_dAlt")))
    if alpha_ok:
        verdict = "ALPHABET-like"
    elif syll_ok:
        verdict = "SYLLABARY-like"
    elif logo_ok:
        verdict = "LOGOGRAPHIC/FORMULARY"
    else:
        verdict = "INDETERMINATE"
    detail = dict(rows=rows, alphabet_joint=alpha_ok, syllabary_joint=syll_ok,
                  logo_joint=logo_ok, verdict=verdict,
                  note="verdict scored on rows 1-4 only; J (row 7) and stability "
                       "(row 9) pre-registered non-diagnostic; conditional on a "
                       "Dravidian-type substrate")
    results["decision_table"] = detail
    print(f"== decision table verdict: {verdict}")
    print(json.dumps({k: v.get('bands', v.get('value')) for k, v in rows.items()},
                     default=str))

    # ---------------- alphabet_table.csv ----------------------------------------
    tab = []
    for s, fq, st, sa_l, hm_l, sk_l in zip(
            ps["syms"], ps["freq"], ps["stab_sa"], ps["sa"],
            ps["hmm"] or [None] * len(ps["syms"]), ps["suk"]):
        tab.append(dict(sign=s, freq=int(fq),
                        cls=cls_lookup[s],
                        sukhotin_lab="V" if sk_l == 1 else "C",
                        sa_majority_lab="V" if sa_l == 1 else "C",
                        hmm_lab=("V" if hm_l == 1 else "C") if hm_l is not None else "",
                        stability_sa=round(st, 3),
                        stability_hmm=round(ps["stab_hmm"][ps["syms"].index(s)], 3)
                        if ps["stab_hmm"] else ""))
    tab_df = pd.DataFrame(tab).sort_values(["cls", "freq"],
                                           ascending=[True, False])
    tab_df.rename(columns={"cls": "class"}, inplace=True)
    tab_df.to_csv(os.path.join(OUTDIR, "alphabet_table.csv"), index=False)
    n_stable = int((tab_df["class"] != "UNSTABLE").sum())
    print(f"alphabet_table.csv: {len(tab_df)} signs, {n_stable} stable class calls")

    # ---------------- learning curve figure -------------------------------------
    INK, MUTED, GRID, SURF = "#0b0b0b", "#898781", "#e1e0d9", "#fcfcfb"
    SER = {"HARAPPAN_K67": ("#2a78d6", "Harappan core"),
           "X1_ENGLISH": ("#eb6834", "English letters"),
           "X3_CVSYLL": ("#1baf7a", "CV syllabary"),
           "N2_SHUFFLED_NULL": ("#eda100", "Shuffled null")}
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0), facecolor=SURF)
    ds = 25  # downsample step for plotting
    for ax in axes:
        ax.set_facecolor(SURF)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(GRID)
        ax.tick_params(colors=MUTED, labelsize=9)
        ax.grid(True, color=GRID, linewidth=0.7, alpha=0.8)
        ax.set_axisbelow(True)
    axA, axB = axes

    def nudge(ys, gap):
        """Push label y-positions apart (ascending) by at least `gap`."""
        order = np.argsort(ys)
        adj = np.array(ys, dtype=float)
        for a, b in zip(order, order[1:]):
            if adj[b] - adj[a] < gap:
                adj[b] = adj[a] + gap
        return adj

    xs = np.arange(0, SA_ITERS, ds)
    endA = []
    for name, (col, lbl) in SER.items():
        tr = all_traces[name]
        best = np.stack([t[::ds] for t in tr["sa_best"]])
        env = best.max(0)
        axA.plot(xs, np.asarray(tr["sa_cur"][0][::ds], dtype=float),
                 color=col, lw=0.7, alpha=0.28)
        axA.plot(xs, env, color=col, lw=2.0)
        endA.append((float(env[-1]), lbl))
    ylo, yhi = axA.get_ylim()
    labA = nudge([y for y, _ in endA], 0.05 * (yhi - ylo))
    for (y, lbl), yl in zip(endA, labA):
        axA.annotate(f"{lbl}  J={y:.3f}", xy=(xs[-1], yl),
                     xytext=(6, 0), textcoords="offset points",
                     va="center", fontsize=9, color=INK)
    axA.set_xlim(0, SA_ITERS * 1.38)
    axA.set_title("Simulated annealing: alternation objective J",
                  color=INK, fontsize=11, loc="left")
    axA.set_xlabel("SA iteration (12,000; J logged every iteration; "
                   "faint = restart 0 J-current, bold = 20-restart best envelope)",
                   color=MUTED, fontsize=8.5)
    axA.set_ylabel("J (penalised cross-class fraction)", color=MUTED, fontsize=9)
    endB = []
    for name, (col, lbl) in SER.items():
        tr = np.asarray(all_traces[name]["hmm"], dtype=float)
        ntok = results[name]["tokens"]
        y = tr / ntok
        axB.plot(np.arange(1, len(y) + 1), y, color=col, lw=2.0)
        endB.append((len(y), float(y[-1]), lbl))
    ylo, yhi = axB.get_ylim()
    labB = nudge([y for _, y, _ in endB], 0.05 * (yhi - ylo))
    for (x, y, lbl), yl in zip(endB, labB):
        axB.annotate(f"{lbl}", xy=(x, yl), xytext=(6, 0),
                     textcoords="offset points", va="center",
                     fontsize=9, color=INK)
    axB.set_xscale("log")
    axB.set_title("2-state HMM: EM log-likelihood per token (best restart)",
                  color=INK, fontsize=11, loc="left")
    axB.set_xlabel("EM iteration (log scale)", color=MUTED, fontsize=8.5)
    axB.set_ylabel("log-likelihood / token", color=MUTED, fontsize=9)
    xmax = max(len(np.asarray(all_traces[n]["hmm"])) for n in SER)
    axB.set_xlim(1, xmax * 3.2)
    fig.suptitle("Round 8 — V/C induction learning curves: Harappan non-numeral "
                 "core vs shape-matched controls (seed 20260729)",
                 color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(os.path.join(OUTDIR, "learning_curve.png"), dpi=160,
                facecolor=SURF)
    plt.close(fig)
    print("learning_curve.png written")

    # ---------------- results.json ----------------------------------------------
    curves = {}
    for name in SER:
        tr = all_traces[name]
        best = np.stack([t[::50] for t in tr["sa_best"]])
        curves[name] = dict(
            sa_iter=list(range(0, SA_ITERS, 50)),
            sa_best_envelope=[round(float(v), 4) for v in best.max(0)],
            sa_cur_restart0=[round(float(v), 4)
                             for v in np.asarray(tr["sa_cur"][0][::50], float)],
            hmm_logL_per_token=[round(float(v) / results[name]["tokens"], 5)
                                for v in tr["hmm"]])
    per_sign_out = [dict(sign=s, freq=int(fq), cls=cls_lookup[s],
                         stability_sa=round(st, 3))
                    for s, fq, st in zip(ps["syms"], ps["freq"], ps["stab_sa"])]

    x4_sweep = results.pop("X4_sweep")
    sensitivity = results.pop("sensitivity")
    context_groups = results.pop("context_groups")
    decision_table = results.pop("decision_table")
    payload = dict(
        meta=dict(seed=SEED, date="2026-07-29",
                  spec="docs/vc_induction_spec.md",
                  script="scripts/round8_alphabet_sim.py",
                  protocol=dict(text_min_len=3, numeral_rule="split-not-close",
                                core_K=67, K80_on_this_stream=K80,
                                core67_coverage=round(cov67, 4),
                                sa_iters=SA_ITERS, sa_restarts=SA_RESTARTS,
                                hmm_restarts=HMM_RESTARTS, t7_boots=T7_BOOTS),
                  tier="EXPERIMENTAL",
                  conditionality="all phonographic bands conditional on a "
                                 "Dravidian-type substrate"),
        corpus=dict(texts_total=len(texts_all), texts_len3=len(texts),
                    nonum_runs=len(runs_nonum), nonum_tokens=stream.ntok,
                    nonum_types=stream.K),
        corpora=results,
        x4_sweep=x4_sweep,
        sensitivity=sensitivity,
        context_groups=context_groups,
        decision_table=decision_table,
        per_sign=per_sign_out,
        curves=curves)

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return o

    with open(os.path.join(OUTDIR, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(clean(payload), fh, indent=1)
    print(f"results.json written.  total elapsed {time.time() - t_all:.0f}s")

    # headline
    print("\n=== HEADLINE ===")
    for n in ("HARAPPAN_K67", "X1_ENGLISH", "X3_CVSYLL", "N2_SHUFFLED_NULL",
              "X4_SLOT_TEMPLATE"):
        r = results[n]
        print(f"{n:<18} J_sa={r['J_final']:.4f} J_suk={r['J_sukhotin']:.4f} "
              f"Vratio={r['V_ratio']:.3f} dAlt={r.get('hmm_dAlt')} "
              f"T7agree={r.get('t7', {}).get('T7_agree')} "
              f"T7drop={r.get('t7', {}).get('T7_drop')}")
    print(f"VERDICT: {verdict}")


if __name__ == "__main__":
    main()
