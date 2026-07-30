"""Round 10 - TEST A: TAB-stratum phonography at power.

Implements docs/round10_preregistration.md section 2 (BINDING) exactly, under the
estimator definitions of docs/vc_induction_spec.md. Nothing here asserts a
decipherment, a sound value, or a reading.

Usage:
    .venv/Scripts/python.exe scripts/round10_tab_test.py [--quick]
        [--cache-dir DIR] [--max-minutes M] [--fresh]

The run is resumable: every expensive block (controls, null draws, cluster
bootstrap) draws its randomness from per-index seeds, checkpoints raw values to
--cache-dir, and the script exits with code 3 ("suspended") when --max-minutes
is exhausted. Re-invoking resumes; the completed run is arithmetically
identical to a single monolithic execution. Exit 0 = finished and outputs
written.

Outputs:
    data/derived/sequence_stats/round10_tab.json      (primary, per orchestrator)
    reports/round10/A_tab_phonography.json            (prereg 1.2 path, same content)
    decipherments/round10_results.md                  (TEST A section, appended)
    reports/round10/round10_results.md                (same section, appended)

Pre-registered constants (frozen before any Harappan Round-10 statistic):
    SEED = 20260729; D = 0.0756 bits/pair; D_syll = 0.01429 bits/pair;
    K ladder {26,40,50,67,87}; primary K = largest of {67,50,40,26} clearing
    1.5x unicity; T7 at K=40; folds at K=26; cluster = distinct reading
    sequence; 2,000 cluster-bootstrap resamples.

Implementation notes / disclosed operationalisations (recorded in the JSON):
  * Duplicates are handled EXACTLY by weighting: every statistic is computed on
    distinct-sequence-level runs carrying weight = witness multiplicity, which
    is arithmetically identical to the pooled stratum (witnesses of one
    distinct sequence contribute identical runs).
  * N4 (degree-preserving rewire) operates on the pooled pair multiset (spec
    4.3: "swap pair endpoints, 20 sweeps"); for the HMM leg the rewired pairs
    are presented as length-2 runs (the spec defines N4 on pairs only).
  * N1/N2/N3 are drawn at distinct-sequence level and re-weighted by
    multiplicity (duplicate-matched: null diversity <= real diversity).
  * Control 95% intervals are generator-replicate intervals (20 independent
    replicates per family; X4 = full 27-parameterisation x 5-rep envelope),
    which is the parametric-bootstrap interval of the generator.
  * The X4 generator is reconstructed from vc_induction_spec 4.1 (that spec's
    script was never written): canonical slot order EMBLEM | body cycle
    (ROLE, COMMODITY, LINK) | CLOSE, one Zipf-weighted draw per occupied slot,
    slot subset chosen to hit each target length, adjacent-transposition jitter.
"""
from __future__ import annotations

import argparse
import glob
import itertools
import json
import math
import os
import re
import sys
import time
from collections import Counter

import numpy as np
import pandas as pd

SEED = 20260729
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D_BITS = 0.0756          # frozen, spec 0.4 (alphabet-strength redundancy/pair)
D_SYLL = 0.01429         # frozen, prereg 1.3 (weakest phonographic control)
TAU = 0.15               # SA mass penalty
K_LADDER = [26, 40, 50, 67, 87]
K_GATE_SET = [67, 50, 40, 26]   # G-A2: largest clearing wins
K_PRIMARY_EXPECT = 67
K_T7 = 40
K_FOLD = 26

NUM = {f"G{n:03d}" for n in list(range(1, 8)) + list(range(13, 20)) + list(range(31, 42)) + [55, 56]}
CRES = {f"G{n:03d}" for n in range(890, 910)} | {"G798"}
NUMSET = NUM | CRES

VOWELS = set("aeiou")


def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]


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
    """Split-at-removal restriction (never delete-and-close)."""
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


def n_unicity(K, D=D_BITS):
    return (K - 1) / D


# --------------------------------------------------------------------------- #
#  Weighted estimators                                                        #
# --------------------------------------------------------------------------- #

def wpairs(runs, w):
    """[(a, b, weight)] within-run adjacent pairs."""
    out = []
    for r, wt in zip(runs, w):
        for a, b in zip(r, r[1:]):
            out.append((a, b, wt))
    return out


def wfreq(runs, w):
    f = Counter()
    for r, wt in zip(runs, w):
        for t in r:
            f[t] += wt
    return f


def gem_rate(pairs):
    tot = sum(wt for _, _, wt in pairs)
    idn = sum(wt for a, b, wt in pairs if a == b)
    return idn / tot if tot else 0.0


def sukhotin_pairs(pairs, freq):
    """Sukhotin from a weighted pair list. Deterministic tie-break: sign ID
    ascending. Returns (labels dict {sign: 0/1, 1 = induced V after
    orientation Vmass<=0.5}, nV, V_ratio, Vmass, J)."""
    types = sorted({a for a, b, _ in pairs} | {b for a, b, _ in pairs})
    if not types:
        return {}, 0, 0.0, 0.0, 0.0
    idx = {t: i for i, t in enumerate(types)}
    K = len(types)
    M = np.zeros((K, K))
    for a, b, wt in pairs:
        if a == b:
            continue
        i, j = idx[a], idx[b]
        M[i, j] += wt
        M[j, i] += wt
    rho = M.sum(1)
    alive = np.ones(K, bool)
    V = np.zeros(K, bool)
    for _ in range(K):
        if not alive.any():
            break
        cand = np.where(alive, rho, -np.inf)
        i = int(np.argmax(cand))          # argmax -> first max -> smallest ID
        if cand[i] <= 0:
            break
        V[i] = True
        alive[i] = False
        rho[alive] -= 2 * M[alive, i]
    fvec = np.array([freq.get(t, 0.0) for t in types], float)
    F = fvec.sum() or 1.0
    vmass = fvec[V].sum() / F
    if vmass > 0.5:                        # orientation: V = smaller mass class
        V = ~V
        vmass = fvec[V].sum() / F
    labels = {t: (1 if V[i] else 0) for t, i in idx.items()}
    tot = sum(wt for _, _, wt in pairs)
    cross = sum(wt for a, b, wt in pairs if labels.get(a, 0) != labels.get(b, 0))
    J = cross / tot if tot else 0.0
    nV = int(V.sum())
    return labels, nV, nV / K, vmass, J


def J_of(pairs, labels):
    tot = sum(wt for _, _, wt in pairs)
    if not tot:
        return 0.0
    cross = sum(wt for a, b, wt in pairs if labels.get(a, 0) != labels.get(b, 0))
    return cross / tot


def t7_stat(runs, w, freq):
    """Positional transfer (spec 4.4). Returns dict or None if a stratum is empty."""
    P0 = [(r[0], r[1], wt) for r, wt in zip(runs, w) if len(r) >= 2]
    P1 = [(r[i], r[i + 1], wt) for r, wt in zip(runs, w) if len(r) >= 3
          for i in range(1, len(r) - 1)]
    if not P0 or not P1:
        return None
    L0, *_ = sukhotin_pairs(P0, freq)
    L1, *_ = sukhotin_pairs(P1, freq)
    u0 = {a for a, b, _ in P0} | {b for a, b, _ in P0}
    u1 = {a for a, b, _ in P1} | {b for a, b, _ in P1}
    common = sorted(u0 & u1)
    fc = sum(freq.get(t, 0.0) for t in common)
    if fc <= 0:
        return None
    match = sum(freq.get(t, 0.0) for t in common if L0.get(t, 0) == L1.get(t, 0)) / fc
    agree = max(match, 1 - match)
    drop = J_of(P1, L1) - J_of(P1, L0)
    return {"agree": agree, "drop": drop,
            "n_open": sum(wt for *_, wt in P0), "n_int": sum(wt for *_, wt in P1),
            "n_common_types": len(common)}


# --------------------------------------------------------------------------- #
#  2-state EM HMM, batched over restarts (spec 2)                             #
# --------------------------------------------------------------------------- #

def hmm_fit(runs_idx, weights, K, nrestart=20, seed_base=SEED, tol=1e-7,
            maxit=300, freq=None, want_labels=False):
    """runs_idx: list of int arrays (tokens as indices 0..K-1). weights: per-run
    positive weights. Returns dict with dAlt (best-logL restart), purity, etc."""
    packed = [(np.asarray(r, dtype=np.int64), float(wt))
              for r, wt in zip(runs_idx, weights) if len(r) >= 2 and wt > 0]
    if len(packed) < 2 or K < 2:
        return None
    R = len(packed)
    Tr = np.array([len(r) for r, _ in packed])
    Tmax = int(Tr.max())
    O = np.zeros((R, Tmax), dtype=np.int64)
    for i, (r, _) in enumerate(packed):
        O[i, :len(r)] = r
    wr = np.array([wt for _, wt in packed])
    nb = nrestart
    rngs = [np.random.default_rng(seed_base + r) for r in range(nb)]
    B = np.stack([rg.dirichlet(np.ones(K), 2) for rg in rngs])
    A = np.stack([np.clip(np.array([[.5, .5], [.5, .5]]) + rg.normal(0, .05, (2, 2)),
                          .01, None) for rg in rngs])
    A /= A.sum(2, keepdims=True)
    pi = np.full((nb, 2), .5)
    lmask = np.arange(Tmax)[None, :] < Tr[:, None]
    ll_prev = np.full(nb, -np.inf)
    it_done = 0
    for it in range(1, maxit + 1):
        it_done = it
        Bt = np.transpose(B[:, :, O], (0, 2, 3, 1))          # (nb,R,Tmax,2)
        alpha = np.zeros((nb, R, Tmax, 2))
        beta = np.zeros((nb, R, Tmax, 2))
        c = np.ones((nb, R, Tmax))
        a0 = pi[:, None, :] * Bt[:, :, 0, :]
        c0 = np.maximum(a0.sum(-1), 1e-300)
        alpha[:, :, 0, :] = a0 / c0[..., None]
        c[:, :, 0] = c0
        for t in range(1, Tmax):
            act = Tr > t
            if not act.any():
                break
            a = np.einsum('bri,bij->brj', alpha[:, act, t - 1, :], A) * Bt[:, act, t, :]
            ct = np.maximum(a.sum(-1), 1e-300)
            alpha[:, act, t, :] = a / ct[..., None]
            c[:, act, t] = ct
        for t in range(Tmax - 1, -1, -1):
            last = (Tr - 1) == t
            if last.any():
                beta[:, last, t, :] = 1.0
            mid = (Tr - 1) > t
            if mid.any():
                x = Bt[:, mid, t + 1, :] * beta[:, mid, t + 1, :]
                beta[:, mid, t, :] = (np.einsum('bij,brj->bri', A, x)
                                      / c[:, mid, t + 1][..., None])
        gamma = alpha * beta
        gs = gamma.sum(-1, keepdims=True)
        gs[gs == 0] = 1.0
        gamma = gamma / gs
        Anum = np.zeros((nb, 2, 2))
        for t in range(Tmax - 1):
            v = Tr > t + 1
            if not v.any():
                break
            x = Bt[:, v, t + 1, :] * beta[:, v, t + 1, :] / c[:, v, t + 1][..., None]
            Anum += np.einsum('r,bri,bij,brj->bij', wr[v], alpha[:, v, t, :], A, x)
        Bnum = np.zeros((nb, 2, K))
        barr = np.arange(nb)[:, None, None]
        zarr = np.arange(2)[None, :, None]
        for t in range(Tmax):
            v = Tr > t
            if not v.any():
                break
            idx = O[v, t]
            contrib = (gamma[:, v, t, :] * wr[v][None, :, None]).transpose(0, 2, 1)
            np.add.at(Bnum, (barr, zarr, idx[None, None, :]), contrib)
        pinum = np.einsum('r,brz->bz', wr, gamma[:, :, 0, :])
        ll = ((np.log(c) * lmask[None, :, :]).sum(2) * wr[None, :]).sum(1)
        A = Anum / np.maximum(Anum.sum(2, keepdims=True), 1e-300)
        B = (Bnum + 1e-3)
        B = B / B.sum(2, keepdims=True)
        pi = pinum / np.maximum(pinum.sum(1, keepdims=True), 1e-300)
        rel = np.abs(ll - ll_prev) / np.maximum(1.0, np.abs(ll))
        ll_prev = ll
        if np.all(rel < tol):
            break
    b = int(np.argmax(ll_prev))
    dalts = 0.5 * (A[:, 0, 1] + A[:, 1, 0]) - 0.5 * (A[:, 0, 0] + A[:, 1, 1])
    out = {
        "dAlt": float(dalts[b]),
        "dAlt_restarts": [float(x) for x in dalts],
        "logL": float(ll_prev[b]),
        "logL_spread": float(ll_prev.max() - ll_prev.min()),
        "iters": int(it_done),
        "hit_cap": bool(it_done >= maxit),
        "n_runs": R,
        "n_transitions": float(((Tr - 1) * wr).sum()),
    }
    if freq is not None:
        wst = np.linalg.matrix_power(A[b], 200)[0]
        q = wst[:, None] * B[b]
        qs = np.maximum(q.sum(0), 1e-300)
        conf = q.max(0) / qs
        lab = q.argmax(0)
        F = freq.sum() or 1.0
        out["purity"] = float((conf * freq).sum() / F)
        if want_labels:
            all_labels = []
            for rr in range(nb):
                wr_st = np.linalg.matrix_power(A[rr], 200)[0]
                qr = wr_st[:, None] * B[rr]
                all_labels.append(qr.argmax(0))
            out["_labels_best"] = lab
            out["_conf_best"] = conf
            out["_labels_restarts"] = np.stack(all_labels)
    return out


# --------------------------------------------------------------------------- #
#  Simulated annealing (spec 3)                                               #
# --------------------------------------------------------------------------- #

def sa_fit(pairs_idx, freq_vec, K, nrestart=20, niter=12000, seed_base=SEED,
           tau=TAU, lam=1.0):
    pa = np.array([p[0] for p in pairs_idx], dtype=np.int64)
    pb = np.array([p[1] for p in pairs_idx], dtype=np.int64)
    pw = np.array([p[2] for p in pairs_idx], float)
    W = pw.sum()
    F = freq_vec.sum() or 1.0
    inc_o = [[] for _ in range(K)]
    inc_w = [[] for _ in range(K)]
    for a, b, wt in zip(pa, pb, pw):
        if a == b:
            continue
        inc_o[a].append(b); inc_w[a].append(wt)
        inc_o[b].append(a); inc_w[b].append(wt)
    inc_o = [np.array(x, dtype=np.int64) for x in inc_o]
    inc_w = [np.array(x) for x in inc_w]

    def pen(m1):
        rho = m1 / F
        return lam * max(0.0, tau - min(rho, 1 - rho)) / tau

    bests, labels_by_restart = [], []
    gbestJ, gbestL = -np.inf, None
    for r in range(nrestart):
        rng = np.random.default_rng(seed_base + r)
        L = rng.integers(0, 2, K)
        cross = float(pw[L[pa] != L[pb]].sum())
        m1 = float(freq_vec[L == 1].sum())
        J = cross / W - pen(m1)

        def delta(s):
            oth, ws = inc_o[s], inc_w[s]
            if len(oth):
                same = L[oth] == L[s]
                dc = float(np.where(same, ws, -ws).sum())
            else:
                dc = 0.0
            dm = float(freq_vec[s]) if L[s] == 0 else -float(freq_vec[s])
            return dc, dm

        mags = []
        for _ in range(300):
            s = int(rng.integers(0, K))
            dc, dm = delta(s)
            nj = (cross + dc) / W - pen(m1 + dm)
            mags.append(abs(nj - J))
        dbar = float(np.mean(mags)) if mags else 1e-6
        T0 = -dbar / math.log(0.8) if dbar > 0 else 1e-9
        bestJ, bestL = J, L.copy()
        for it in range(niter):
            T = T0 * (0.9997 ** it)
            s = int(rng.integers(0, K))
            dc, dm = delta(s)
            nj = (cross + dc) / W - pen(m1 + dm)
            dJ = nj - J
            if dJ >= 0 or rng.random() < math.exp(dJ / max(T, 1e-12)):
                L[s] ^= 1
                cross += dc
                m1 += dm
                J = nj
                if J > bestJ:
                    bestJ, bestL = J, L.copy()
        bests.append(bestJ)
        labels_by_restart.append(bestL)
        if bestJ > gbestJ:
            gbestJ, gbestL = bestJ, bestL.copy()
    m1b = float(freq_vec[gbestL == 1].sum())
    rho = m1b / F
    rho_min = min(rho, 1 - rho)
    crossb = float(pw[gbestL[pa] != gbestL[pb]].sum())
    return {
        "J_final": float(gbestJ),
        "J_mean": float(np.mean(bests)),
        "J_sd": float(np.std(bests)),
        "alt_final": crossb / W if W else 0.0,
        "rho_final": rho,
        "penalty_active": bool(rho_min < tau),
        "_labels_best": gbestL,
        "_labels_restarts": np.stack(labels_by_restart),
    }


def stability_from_restarts(label_mat, freq_vec):
    """Spec 5.3: align each restart to majority by token-weighted agreement."""
    nb, K = label_mat.shape
    F = freq_vec.sum() or 1.0
    ref = label_mat[0].copy()
    aligned = []
    for i in range(nb):
        li = label_mat[i]
        ag = float(freq_vec[li == ref].sum() / F)
        aligned.append(li if ag >= 0.5 else 1 - li)
    aligned = np.stack(aligned)
    maj = (aligned.mean(0) >= 0.5).astype(int)
    aligned2 = []
    for i in range(nb):
        li = aligned[i]
        ag = float(freq_vec[li == maj].sum() / F)
        aligned2.append(li if ag >= 0.5 else 1 - li)
    aligned2 = np.stack(aligned2)
    p1 = aligned2.mean(0)
    stab = np.maximum(p1, 1 - p1)
    maj = (p1 >= 0.5).astype(int)
    return stab, maj


# --------------------------------------------------------------------------- #
#  Corpus loading (frozen)                                                    #
# --------------------------------------------------------------------------- #

def load_corpora():
    w = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"),
                    dtype=str).fillna("")
    w = w[w["Sign_System"] == "G"].copy()
    w["_raw"] = w["Sign_Sequence_Normalized"].map(toks)
    w = w[w["_raw"].map(len) > 0]
    w["_read"] = w.apply(lambda r: r["_raw"] if r["Reading_Direction"] == "L/R"
                         else list(reversed(r["_raw"])), axis=1)
    wruns = block_split(list(w["_read"]), NUMSET)
    wfreq_ = Counter(t for r in wruns for t in r)
    core_order = sorted(wfreq_, key=lambda t: (-wfreq_[t], t))

    m = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_master.csv"),
                    dtype=str).fillna("")
    m = m[m["Sign_System"] == "G"].copy()
    tab = m[m["Object_Type"].str.upper().str.startswith("TAB")].copy()
    tab["_raw"] = tab["Sign_Sequence_Normalized"].map(toks)
    tab = tab[tab["_raw"].map(len) > 0]
    tab["_read"] = tab.apply(lambda r: r["_raw"] if r["Reading_Direction"] == "L/R"
                             else list(reversed(r["_raw"])), axis=1)
    tab["_seq"] = tab["_read"].map(tuple)
    tab["_sub"] = tab["Object_Type"].str.upper().map(
        lambda x: x.split(":")[1] if ":" in x else "")
    return w, tab, core_order, wfreq_


def cluster_table(texts_df):
    """distinct reading sequence -> multiplicity, sorted for determinism."""
    grp = Counter(texts_df["_seq"])
    seqs = sorted(grp)
    return seqs, np.array([grp[s] for s in seqs], float)


def cluster_runs(seqs, mults, core):
    """Distinct-level restricted runs with cluster ids + weights."""
    runs, wts, cids = [], [], []
    for ci, (s, mu) in enumerate(zip(seqs, mults)):
        rr = restrict_runs(block_split([list(s)], NUMSET), core)
        for r in rr:
            runs.append(r)
            wts.append(float(mu))
            cids.append(ci)
    return runs, np.array(wts), np.array(cids, dtype=np.int64)


# --------------------------------------------------------------------------- #
#  Controls at TAB shape, duplicate-matched (prereg 2.4)                      #
# --------------------------------------------------------------------------- #

def english_letters():
    files = (sorted(glob.glob(os.path.join(ROOT, "reports", "*.md")))
             + sorted(glob.glob(os.path.join(ROOT, "docs", "*.md"))))
    rp = os.path.join(ROOT, "README.md")
    if os.path.exists(rp):
        files.append(rp)
    buf = []
    for f in files:
        t = open(f, encoding="utf-8", errors="ignore").read()
        t = re.sub(r"```.*?```", " ", t, flags=re.S)
        t = re.sub(r"`[^`]*`", " ", t)
        t = re.sub(r"https?://\S+", " ", t)
        t = re.sub(r"\bG\d{3}\b", " ", t)
        for wd in re.findall(r"[A-Za-z]{2,}", t):
            buf.append(wd.lower())
    return "".join(buf)


def lex_slot_classes():
    """Exec the frozen LEX table out of generate_decipherments.py (defs only)."""
    p = os.path.join(ROOT, "scripts", "generate_decipherments.py")
    src = open(p, encoding="utf-8").read()
    src = src[:src.index("df = pd.read_csv")]
    ns = {"__file__": p}
    exec(compile(src, p, "exec"), ns)
    lex = ns["LEX"]
    by_aid = {}
    for g, (_txt, aid, _c) in lex.items():
        by_aid.setdefault(aid, []).append(g)
    return {
        "EMBLEM": by_aid["A8"], "ROLE": by_aid["A9"], "COMMODITY": by_aid["A7"],
        "LINK": by_aid["A10"], "CLOSE": by_aid["A6"],
    }


def gen_x1(letters, lens, rng):
    n = len(letters)
    pos = int(rng.integers(0, n))
    runs = []
    for L, _wt in lens:
        r = []
        for _ in range(L):
            r.append(letters[pos % n])
            pos += 1
        runs.append(r)
    return runs


def gen_x2(x1runs, n_allo, rng):
    return [[c + str(int(rng.integers(0, n_allo))) for c in r] for r in x1runs]


def gen_x3(letters, lens, rng):
    n = len(letters)
    pos = int(rng.integers(0, n))
    runs = []
    for L, _wt in lens:
        r = []
        while len(r) < L:
            ch = letters[pos % n]
            if ch in VOWELS:
                r.append(ch)
                pos += 1
            else:
                nxt = letters[(pos + 1) % n]
                if nxt in VOWELS:
                    r.append(ch + nxt)
                    pos += 2
                else:
                    pos += 1        # coda unwritten
        runs.append(r)
    return runs


def gen_x4(lens, p_emblem, p_close, jitter, rng, classes, zipf_w):
    body_cycle = ["ROLE", "COMMODITY", "LINK"]
    runs = []
    for L, _wt in lens:
        use_e = rng.random() < p_emblem
        use_c = rng.random() < p_close
        nbody = L - int(use_e) - int(use_c)
        if nbody < 0:
            use_c = False
            nbody = L - int(use_e)
            if nbody < 0:
                use_e = False
                nbody = L
        slots = ((["EMBLEM"] if use_e else [])
                 + [body_cycle[i % 3] for i in range(nbody)]
                 + (["CLOSE"] if use_c else []))
        for i in range(len(slots) - 1):
            if rng.random() < jitter:
                slots[i], slots[i + 1] = slots[i + 1], slots[i]
        r = []
        for sl in slots:
            members = classes[sl]
            wv = zipf_w[sl]
            r.append(members[int(rng.choice(len(members), p=wv))])
        runs.append(r)
    return runs


def own_topk(runs, w, K):
    f = wfreq(runs, w)
    order = sorted(f, key=lambda t: (-f[t], t))
    keep = set(order[:K])
    out_r, out_w = [], []
    for r, wt in zip(runs, w):
        for rr in restrict_runs([r], keep):
            out_r.append(rr)
            out_w.append(wt)
    return out_r, np.array(out_w)


def expand_int(pairs):
    """Expand integer-weighted pairs to unit-weight list."""
    out = []
    for a, b, wt in pairs:
        out.extend([(a, b, 1.0)] * int(round(wt)))
    return out


def battery(runs, w, t7_sizes, rng, k_main=67, k_t7=40, do_hmm=True,
            hmm_restarts=20):
    """Full control battery on a corpus already at generator shape."""
    r67, w67 = own_topk(runs, w, k_main)
    pr = wpairs(r67, w67)
    fr = wfreq(r67, w67)
    lab, nV, vr, vm, J = sukhotin_pairs(pr, fr)
    res = {"pairs": sum(wt for *_, wt in pr), "tokens": sum(fr.values()),
           "types": len(fr), "J_sukhotin": J, "nV": nV, "V_ratio": vr,
           "Vmass": vm, "gem_rate": gem_rate(pr)}
    # T7 at own top-40, strata subsampled to the TAB stratum sizes
    r40, w40 = own_topk(runs, w, k_t7)
    f40 = wfreq(r40, w40)
    P0 = expand_int([(r[0], r[1], wt) for r, wt in zip(r40, w40) if len(r) >= 2])
    P1 = expand_int([(r[i], r[i + 1], wt) for r, wt in zip(r40, w40) if len(r) >= 3
                     for i in range(1, len(r) - 1)])
    n0, n1 = t7_sizes
    if len(P0) > n0:
        P0 = [P0[i] for i in rng.choice(len(P0), n0, replace=False)]
    if len(P1) > n1:
        P1 = [P1[i] for i in rng.choice(len(P1), n1, replace=False)]
    if P0 and P1:
        L0, *_ = sukhotin_pairs(P0, f40)
        L1, *_ = sukhotin_pairs(P1, f40)
        u0 = {a for a, b, _ in P0} | {b for a, b, _ in P0}
        u1 = {a for a, b, _ in P1} | {b for a, b, _ in P1}
        common = sorted(u0 & u1)
        fc = sum(f40.get(t, 0.0) for t in common) or 1.0
        match = sum(f40.get(t, 0.0) for t in common if L0.get(t, 0) == L1.get(t, 0)) / fc
        res["T7_agree"] = max(match, 1 - match)
        res["T7_drop"] = J_of(P1, L1) - J_of(P1, L0)
    if do_hmm:
        types = sorted(fr)
        tidx = {t: i for i, t in enumerate(types)}
        runs_idx = [np.array([tidx[t] for t in r]) for r in r67]
        fvec = np.array([fr[t] for t in types])
        h = hmm_fit(runs_idx, w67, len(types), nrestart=hmm_restarts, freq=fvec)
        if h:
            res["hmm_dAlt"] = h["dAlt"]
            res["hmm_purity"] = h["purity"]
    return res


# --------------------------------------------------------------------------- #
#  Nulls (X5)                                                                 #
# --------------------------------------------------------------------------- #

def null_n1(runs, w, freq, rng):
    types = sorted(freq)
    p = np.array([freq[t] for t in types], float)
    p /= p.sum()
    return [[types[i] for i in rng.choice(len(types), len(r), p=p)] for r in runs], w


def null_n2(runs, w, rng):
    out = []
    for r in runs:
        r2 = list(r)
        rng.shuffle(r2)
        out.append(r2)
    return out, w


def null_n3(runs, w, rng):
    ini = [r[0] for r in runs if len(r) >= 2]
    fin = [r[-1] for r in runs if len(r) >= 2]
    med = [t for r in runs if len(r) >= 3 for t in r[1:-1]]
    rng.shuffle(ini); rng.shuffle(fin); rng.shuffle(med)
    out, ii, fi, mi = [], 0, 0, 0
    for r in runs:
        if len(r) == 1:
            out.append(list(r))
            continue
        k = len(r) - 2
        out.append([ini[ii]] + med[mi:mi + k] + [fin[fi]])
        ii += 1; fi += 1; mi += k
    return out, w


def rewire_pairs(pairs_unit, rng, sweeps=20):
    arr = np.array([[a, b] for a, b, _ in pairs_unit], dtype=object)
    n = len(arr)
    for _ in range(sweeps):
        js = rng.integers(0, n, n)
        s1 = rng.integers(0, 2, n)
        s2 = rng.integers(0, 2, n)
        for i in range(n):
            j = int(js[i])
            a, b = int(s1[i]), int(s2[i])
            arr[i, a], arr[j, b] = arr[j, b], arr[i, a]
    return [(arr[i, 0], arr[i, 1], 1.0) for i in range(n)]


# --------------------------------------------------------------------------- #
#  JSON / cache helpers                                                       #
# --------------------------------------------------------------------------- #

def jclean(o):
    if isinstance(o, dict):
        return {k: jclean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [jclean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return [jclean(v) for v in o.tolist()]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    return o


def qtile(vals, q):
    return float(np.percentile(np.asarray(vals, float), q)) if len(vals) else None


class Cache:
    def __init__(self, cdir, tag):
        self.cdir = cdir
        self.tag = tag
        os.makedirs(cdir, exist_ok=True)

    def path(self, name):
        return os.path.join(self.cdir, f"{self.tag}_{name}.json")

    def load(self, name):
        p = self.path(name)
        if os.path.exists(p):
            try:
                return json.load(open(p, encoding="utf-8"))
            except Exception:
                return None
        return None

    def save(self, name, obj):
        p = self.path(name)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(jclean(obj), f)
        os.replace(tmp, p)


class Suspend(Exception):
    pass


# --------------------------------------------------------------------------- #
#  Main                                                                       #
# --------------------------------------------------------------------------- #

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="reduced draws, smoke test")
    ap.add_argument("--cache-dir", default=os.path.join(
        ROOT, "data", "derived", "sequence_stats", ".round10_tab_cache"))
    ap.add_argument("--max-minutes", type=float, default=0.0,
                    help="wall-clock budget; 0 = unlimited. On exhaustion the "
                         "run checkpoints and exits with code 3 (resume by "
                         "re-invoking).")
    ap.add_argument("--fresh", action="store_true", help="ignore existing cache")
    args = ap.parse_args()
    t_start = time.time()

    QUICK = args.quick
    N_CTRL_REPS = 3 if QUICK else 20
    N_X4_REPS = 1 if QUICK else 5
    N_JNULL = 20 if QUICK else 200
    N_DNULL = 5 if QUICK else 100
    N_BOOT = 30 if QUICK else 2000
    HMM_RESTARTS = 20            # frozen; never reduced, even in quick mode
    SA_RESTARTS = 20
    SA_ITERS = 12000

    cache = Cache(args.cache_dir, "quick" if QUICK else "full")
    if args.fresh:
        for f in glob.glob(os.path.join(args.cache_dir,
                                        ("quick" if QUICK else "full") + "_*.json")):
            os.remove(f)

    log = lambda *a: (print(*a), sys.stdout.flush())

    def out_of_time():
        return args.max_minutes > 0 and (time.time() - t_start) > args.max_minutes * 60

    log(f"[round10-A] start quick={QUICK} budget={args.max_minutes}min "
        f"cache={args.cache_dir}")

    # ---------------------------------------------------------------- load
    wdf, tab, core_order, wfreq_all = load_corpora()
    seqs, mults = cluster_table(tab)
    C = len(seqs)
    n_witness = int(mults.sum())

    census = {
        "tab_texts": {"expected": 3099, "observed": n_witness},
        "tab_tokens": {"expected": 9789,
                       "observed": int(sum(len(s) * m for s, m in zip(seqs, mults)))},
        "distinct_sequences": {"expected": 917, "observed": C},
    }

    def pooled_ladder(seq_list, mult_arr):
        out = {}
        for K in K_LADDER:
            core = set(core_order[:K])
            runs, wts, _ = cluster_runs(seq_list, mult_arr, core)
            pr = wpairs(runs, wts)
            out[str(K)] = {
                "pairs": float(sum(wt for *_, wt in pr)),
                "tokens": float(sum(len(r) * wt for r, wt in zip(runs, wts))),
                "runs": float(sum(wt for wt in wts)),
                "N_unicity": n_unicity(K),
                "gate_1p5x": 1.5 * n_unicity(K),
                "ratio": float(sum(wt for *_, wt in pr)) / n_unicity(K),
                "N_unicity_syll": (K - 1) / D_SYLL,
                "ratio_syll": float(sum(wt for *_, wt in pr)) / ((K - 1) / D_SYLL),
            }
        return out

    lad_pooled = pooled_ladder(seqs, mults)
    ones = np.ones(C)
    lad_distinct = pooled_ladder(seqs, ones)
    prim = tab[tab["Is_Primary"] == "True"]
    pseqs = list(prim["_seq"])
    lad_primary = pooled_ladder(pseqs, np.ones(len(pseqs)))

    census["K67_pooled_pairs"] = {"expected": 2637, "observed": lad_pooled["67"]["pairs"]}
    census["K40_pooled_pairs"] = {"expected": 2076, "observed": lad_pooled["40"]["pairs"]}
    census["K26_pooled_pairs"] = {"expected": 1648, "observed": lad_pooled["26"]["pairs"]}
    census["K26_distinct_pairs"] = {"expected": 500, "observed": lad_distinct["26"]["pairs"]}
    census["K67_primary_pairs"] = {"expected": 524, "observed": lad_primary["67"]["pairs"]}
    census["primary_texts"] = {"expected": 684, "observed": len(pseqs)}
    census_ok = all(abs(v["expected"] - v["observed"]) < 1e-9 for v in census.values()
                    if isinstance(v, dict) and "expected" in v)
    log(f"[census] reproduced={census_ok}")

    # ------------------------------------------------------------- gates 1-4
    gA1 = lad_pooled["67"]["pairs"] >= 1.5 * n_unicity(67)
    k_primary = max((K for K in K_GATE_SET
                     if lad_pooled[str(K)]["pairs"] >= 1.5 * n_unicity(K)), default=None)
    gA2 = (k_primary == K_PRIMARY_EXPECT)

    core40 = set(core_order[:K_T7])
    runs40, w40, cid40 = cluster_runs(seqs, mults, core40)
    t7_open = sum(wt for r, wt in zip(runs40, w40) if len(r) >= 2)
    t7_int = sum(wt * (len(r) - 2) for r, wt in zip(runs40, w40) if len(r) >= 3)
    gate40 = 1.5 * n_unicity(K_T7)
    gA3 = (t7_open >= gate40) and (t7_int >= gate40)

    gA4 = {
        "L2_cleared_K": [K for K in K_LADDER
                         if lad_distinct[str(K)]["pairs"] >= 1.5 * n_unicity(K)],
        "L3_cleared_K": [K for K in K_LADDER
                         if lad_primary[str(K)]["pairs"] >= 1.5 * n_unicity(K)],
    }
    log(f"[gates] G-A1={gA1} K*={k_primary} G-A3={gA3} (open {t7_open}, int {t7_int}) "
        f"L2 clears {gA4['L2_cleared_K']} L3 clears {gA4['L3_cleared_K']}")

    # shared structures
    core67 = set(core_order[:67])
    runs67, w67, cid67 = cluster_runs(seqs, mults, core67)
    LENS = [(len(r), wt) for r, wt in zip(runs67, w67)]
    T7_SIZES = (int(round(t7_open)), int(round(t7_int)))
    core26 = set(core_order[:K_FOLD])
    runs26, w26, cid26 = cluster_runs(seqs, mults, core26)

    fr67 = wfreq(runs67, w67)
    types67 = sorted(fr67)
    tidx67 = {t: i for i, t in enumerate(types67)}
    fvec67 = np.array([fr67[t] for t in types67])
    runs67_idx = [np.array([tidx67[t] for t in r]) for r in runs67]
    pr67 = wpairs(runs67, w67)

    # -------------------------------------------------- PHASE 1: controls
    letters = english_letters()
    classes = lex_slot_classes()
    zipf_w = {}
    for cl, members in classes.items():
        members.sort(key=lambda g: (-wfreq_all.get(g, 0), g))
        wv = np.array([1.0 / (i + 1) for i in range(len(members))])
        zipf_w[cl] = wv / wv.sum()
    x4_grid = list(itertools.product([0.3, 0.55, 0.8], [0.3, 0.55, 0.8],
                                     [0.0, 0.15, 0.3]))

    st = cache.load("controls") or {"reps_done": 0, "x4_done": 0,
                                    "X1": [], "X2_3": [], "X2_7": [], "X3": [],
                                    "X4": []}
    try:
        for r in range(st["reps_done"], N_CTRL_REPS):
            if out_of_time():
                raise Suspend(f"controls rep {r}")
            rng = np.random.default_rng([SEED, 1, r])
            x1 = gen_x1(letters, LENS, rng)
            st["X1"].append(battery(x1, w67, T7_SIZES, rng, hmm_restarts=HMM_RESTARTS))
            rng2 = np.random.default_rng([SEED, 2, r])
            st["X2_3"].append(battery(gen_x2(x1, 3, rng2), w67, T7_SIZES, rng2,
                                      hmm_restarts=HMM_RESTARTS))
            rng3 = np.random.default_rng([SEED, 3, r])
            st["X2_7"].append(battery(gen_x2(x1, 7, rng3), w67, T7_SIZES, rng3,
                                      hmm_restarts=HMM_RESTARTS))
            rng4 = np.random.default_rng([SEED, 4, r])
            st["X3"].append(battery(gen_x3(letters, LENS, rng4), w67, T7_SIZES, rng4,
                                    hmm_restarts=HMM_RESTARTS))
            st["reps_done"] = r + 1
            cache.save("controls", st)
            log(f"[controls] rep {r + 1}/{N_CTRL_REPS} ({time.time() - t_start:.0f}s)")
        for gi in range(st["x4_done"], len(x4_grid)):
            if out_of_time():
                raise Suspend(f"controls X4 cell {gi}")
            pE, pC, jit = x4_grid[gi]
            for rep in range(N_X4_REPS):
                rng = np.random.default_rng([SEED, 5, gi, rep])
                x4 = gen_x4(LENS, pE, pC, jit, rng, classes, zipf_w)
                b = battery(x4, w67, T7_SIZES, rng, hmm_restarts=HMM_RESTARTS)
                b["params"] = {"p_emblem": pE, "p_close": pC, "jitter": jit, "rep": rep}
                st["X4"].append(b)
            st["x4_done"] = gi + 1
            cache.save("controls", st)
            if (gi + 1) % 9 == 0:
                log(f"[controls] X4 grid {gi + 1}/{len(x4_grid)} "
                    f"({time.time() - t_start:.0f}s)")
    except Suspend as s:
        cache.save("controls", st)
        log(f"[suspend] at {s} after {time.time() - t_start:.0f}s")
        sys.exit(3)

    ctrl = {k: st[k] for k in ["X1", "X2_3", "X2_7", "X3", "X4"]}

    def fam_interval(fam, key):
        vals = [c[key] for c in ctrl[fam] if key in c and c[key] is not None]
        if not vals:
            return None
        return {"n": len(vals), "mean": float(np.mean(vals)), "sd": float(np.std(vals)),
                "q025": qtile(vals, 2.5), "q975": qtile(vals, 97.5),
                "min": float(np.min(vals)), "max": float(np.max(vals))}

    ctrl_summary = {fam: {key: fam_interval(fam, key) for key in
                          ["J_sukhotin", "nV", "V_ratio", "Vmass", "gem_rate",
                           "T7_agree", "T7_drop", "hmm_dAlt", "hmm_purity",
                           "pairs", "tokens", "types"]}
                    for fam in ctrl}

    # ------------------------------------------- G-A5 control separation
    def overlap(a, b):
        if a is None or b is None:
            return True   # cannot demonstrate separation -> struck (conservative)
        return not (a["q975"] < b["q025"] or b["q975"] < a["q025"])

    separation = {}
    for key in ["T7_agree", "T7_drop", "hmm_dAlt"]:
        x3i = ctrl_summary["X3"][key]
        x4i = ctrl_summary["X4"][key]
        ov = overlap(x3i, x4i)
        separation[key] = {"X3_interval": x3i, "X4_interval": x4i,
                           "overlap": ov, "struck": ov}
    struck = {k for k, v in separation.items() if v["struck"]}
    gA5_not_scored = ("hmm_dAlt" in struck and "T7_agree" in struck
                      and "T7_drop" in struck)
    log(f"[G-A5] struck={sorted(struck)} not_scored={gA5_not_scored}")

    # band-transfer check vs spec 4.4 / 4.2 working-shape anchors
    spec_anchors = {
        "T7_agree": {"X1": 0.992, "X2_7": 0.887, "X3": 0.739, "X4": 0.517},
        "T7_drop": {"X1": 0.008, "X2_7": -0.005, "X3": 0.025, "X4": 0.330},
        "hmm_dAlt": {"X1": 0.63, "X2_3": 0.68, "X3": 0.55},
        "J_sukhotin": {"X1": 0.6904, "X2_3": 0.694, "X3": 0.6266},
    }
    band_transfer = {}
    for key, fams in spec_anchors.items():
        band_transfer[key] = {}
        for fam, anchor in fams.items():
            got = ctrl_summary[fam][key]
            band_transfer[key][fam] = {
                "spec_anchor": anchor,
                "rederived_mean": got["mean"] if got else None,
                "within_0.02": (abs(got["mean"] - anchor) <= 0.02) if got else None,
            }

    # -------------------------------------------------- PHASE 2: Harappan legs
    legs = cache.load("legs")
    if legs is None:
        if out_of_time():
            log("[suspend] before legs")
            sys.exit(3)
        lab_suk, nV, V_ratio, Vmass, J_suk = sukhotin_pairs(pr67, fr67)
        gem67 = gem_rate(pr67)
        log(f"[L1] Sukhotin K=67: nV={nV} V_ratio={V_ratio:.3f} Vmass={Vmass:.3f} "
            f"J={J_suk:.4f} gem={gem67:.4f}")

        pr67_idx = [(tidx67[a], tidx67[b], wt) for a, b, wt in pr67]
        sa = sa_fit(pr67_idx, fvec67, len(types67), nrestart=SA_RESTARTS,
                    niter=SA_ITERS)
        log(f"[L1] SA: J_final={sa['J_final']:.4f} rho={sa['rho_final']:.3f} "
            f"penalty_active={sa['penalty_active']}")

        hmm = hmm_fit(runs67_idx, w67, len(types67), nrestart=HMM_RESTARTS,
                      freq=fvec67, want_labels=True)
        log(f"[L1] HMM: dAlt={hmm['dAlt']:+.4f} purity={hmm['purity']:.3f} "
            f"logL={hmm['logL']:.1f} spread={hmm['logL_spread']:.2f} "
            f"iters={hmm['iters']}")

        stab_sa, maj_sa = stability_from_restarts(sa["_labels_restarts"], fvec67)
        stab_hmm, maj_hmm = stability_from_restarts(hmm["_labels_restarts"], fvec67)
        lab_suk_vec = np.array([lab_suk.get(t, 0) for t in types67])

        def align(vec, ref):
            F = fvec67.sum()
            return vec if fvec67[vec == ref].sum() / F >= 0.5 else 1 - vec

        lab_suk_al = align(lab_suk_vec, maj_sa)
        maj_hmm_al = align(maj_hmm, maj_sa)
        agree3 = (lab_suk_al == maj_sa) & (maj_hmm_al == maj_sa)
        eligible = (stab_sa >= 0.95) & (stab_hmm >= 0.95) & agree3
        per_sign = [{"sign": t, "freq": float(fvec67[i]),
                     "suk": int(lab_suk_al[i]), "hmm": int(maj_hmm_al[i]),
                     "sa": int(maj_sa[i]), "stability_sa": float(stab_sa[i]),
                     "stability_hmm": float(stab_hmm[i]),
                     "agree_all3": bool(agree3[i]), "eligible": bool(eligible[i])}
                    for i, t in enumerate(types67)]
        F67 = fvec67.sum()
        stab_summary = {
            "stab_type_mean_sa": float(stab_sa.mean()),
            "stab_token_mean_sa": float((stab_sa * fvec67).sum() / F67),
            "stab_type_mean_hmm": float(stab_hmm.mean()),
            "stab_token_mean_hmm": float((stab_hmm * fvec67).sum() / F67),
            "frac_ge_090_sa": float((stab_sa >= 0.90).mean()),
            "frac_ge_095_sa": float((stab_sa >= 0.95).mean()),
            "frac_ge_090_hmm": float((stab_hmm >= 0.90).mean()),
            "frac_ge_095_hmm": float((stab_hmm >= 0.95).mean()),
            "n_eligible_downstream": int(eligible.sum()),
        }

        fr40 = wfreq(runs40, w40)
        t7_40 = t7_stat(runs40, w40, fr40)
        fr26 = wfreq(runs26, w26)
        t7_26 = t7_stat(runs26, w26, fr26)
        log(f"[L1] T7 K=40: agree={t7_40['agree']:.3f} drop={t7_40['drop']:+.3f} | "
            f"K=26: agree={t7_26['agree']:.3f} drop={t7_26['drop']:+.3f}")

        def dalt_at(runs_, w_):
            f = wfreq(runs_, w_)
            ty = sorted(f)
            ti = {t: i for i, t in enumerate(ty)}
            ridx = [np.array([ti[t] for t in r]) for r in runs_]
            fv = np.array([f[t] for t in ty])
            return hmm_fit(ridx, w_, len(ty), nrestart=HMM_RESTARTS, freq=fv)

        h40 = dalt_at(runs40, w40)
        h26 = dalt_at(runs26, w26)
        tabfreq = Counter()
        for s, mu in zip(seqs, mults):
            for rr in block_split([list(s)], NUMSET):
                for t in rr:
                    tabfreq[t] += mu
        tab_order = sorted(tabfreq, key=lambda t: (-tabfreq[t], t))
        tabcore = set(tab_order[:67])
        runs_ti, w_ti, _ = cluster_runs(seqs, mults, tabcore)
        pr_ti = wpairs(runs_ti, w_ti)
        h_ti = dalt_at(runs_ti, w_ti)
        _, nV_ti, vr_ti, vm_ti, J_ti = sukhotin_pairs(pr_ti, wfreq(runs_ti, w_ti))
        log(f"[L1] dAlt sensitivity: K40={h40['dAlt']:+.3f} K26={h26['dAlt']:+.3f} "
            f"TAB-internal67={h_ti['dAlt']:+.3f} "
            f"(pairs {sum(wt for *_, wt in pr_ti):.0f})")

        l2 = {"ladder": lad_distinct}
        for K in gA4["L2_cleared_K"]:
            coreK = set(core_order[:K])
            rK, wK, _ = cluster_runs(seqs, ones, coreK)
            fK = wfreq(rK, wK)
            prK = wpairs(rK, wK)
            labK, nVK, vrK, vmK, JK = sukhotin_pairs(prK, fK)
            hK = dalt_at(rK, wK)
            l2[f"K{K}"] = {"pairs": float(sum(wt for *_, wt in prK)),
                           "J_sukhotin": JK, "nV": nVK, "V_ratio": vrK,
                           "Vmass": vmK, "gem_rate": gem_rate(prK),
                           "hmm_dAlt": hK["dAlt"] if hK else None,
                           "hmm_purity": hK.get("purity") if hK else None,
                           "scored": True}
        l3 = {"ladder": lad_primary, "scored": bool(gA4["L3_cleared_K"])}
        rP, wP, _ = cluster_runs(pseqs, np.ones(len(pseqs)), core67)
        hP = dalt_at(rP, wP)
        l3["K67_report_only"] = {"pairs": lad_primary["67"]["pairs"],
                                 "hmm_dAlt_NOT_SCORED": hP["dAlt"] if hP else None}

        def fold_leg(df_slice, name):
            fs, fm = cluster_table(df_slice)
            if not fs:
                return {"name": name, "texts": 0, "pairs": 0.0, "ratio": 0.0,
                        "scored": False, "dAlt": None}
            rF, wF, _ = cluster_runs(fs, fm, core26)
            prF = wpairs(rF, wF)
            npF = float(sum(wt for *_, wt in prF))
            ratio = npF / n_unicity(K_FOLD)
            scored = ratio >= 1.5
            out = {"name": name, "texts": int(fm.sum()), "distinct": len(fs),
                   "pairs": npF, "N_unicity": n_unicity(K_FOLD), "ratio": ratio,
                   "scored": bool(scored), "dAlt": None}
            hF = dalt_at(rF, wF)
            if hF:
                out["dAlt"] = hF["dAlt"]
                out["dAlt_note"] = "reported; enters A-5 only if scored"
            return out

        folds = {"subtype": [], "site": []}
        for sub in ["B", "I", "C"]:
            folds["subtype"].append(fold_leg(tab[tab["_sub"] == sub], f"TAB:{sub}"))
        site_counts = tab["Find_Spot"].value_counts()
        top2 = [s for s in site_counts.index[:2]]
        folds["site"].append(fold_leg(tab[tab["Find_Spot"] == top2[0]],
                                      f"site:{top2[0]}"))
        folds["site"].append(fold_leg(tab[tab["Find_Spot"] == top2[1]],
                                      f"site:{top2[1]}"))
        folds["site"].append(fold_leg(tab[~tab["Find_Spot"].isin(top2)], "site:rest"))
        scored_folds = [f for gp in folds.values() for f in gp if f["scored"]]
        fold_signs = [float(np.sign(f["dAlt"])) for f in scored_folds
                      if f["dAlt"] is not None]
        a5_evaluable = len(fold_signs) > 0
        a5_agree = a5_evaluable and all(s == fold_signs[0] for s in fold_signs)
        log(f"[L4] scored folds={[f['name'] for f in scored_folds]} "
            f"signs={fold_signs}")

        legs = {
            "sukhotin": {"nV": nV, "V_ratio": V_ratio, "Vmass": Vmass,
                         "J_sukhotin": J_suk},
            "gem67": gem67,
            "sa": {k: v for k, v in sa.items() if not k.startswith("_")},
            "hmm": {k: v for k, v in hmm.items() if not k.startswith("_")},
            "stab_summary": stab_summary,
            "per_sign": per_sign,
            "t7_40": t7_40, "t7_26": t7_26,
            "dalt_sens": {"K40": h40["dAlt"] if h40 else None,
                          "K26": h26["dAlt"] if h26 else None,
                          "TAB_internal_core67": h_ti["dAlt"] if h_ti else None,
                          "TAB_internal_pairs": float(sum(wt for *_, wt in pr_ti)),
                          "TAB_internal_J": J_ti},
            "l2": l2, "l3": l3, "folds": folds,
            "scored_fold_names": [f["name"] for f in scored_folds],
            "fold_signs": fold_signs,
            "a5_evaluable": bool(a5_evaluable),
            "a5_agree": bool(a5_agree),
        }
        cache.save("legs", legs)
    else:
        log("[legs] loaded from cache")

    # -------------------------------------------------- PHASE 3: J nulls
    pairs_unit67 = expand_int(pr67)          # pooled multiset for N4
    nj = cache.load("null_J") or {"done": 0, "N1": [], "N2": [], "N3": [], "N4": []}
    try:
        for r in range(nj["done"], N_JNULL):
            if out_of_time():
                raise Suspend(f"null_J draw {r}")
            rg = np.random.default_rng([SEED, 10, r])
            for nm, fn in [("N1", lambda: null_n1(runs67, w67, fr67, rg)),
                           ("N2", lambda: null_n2(runs67, w67, rg)),
                           ("N3", lambda: null_n3(runs67, w67, rg))]:
                nr, nw = fn()
                npr = wpairs(nr, nw)
                nf = wfreq(nr, nw)
                _, _, _, _, Jn = sukhotin_pairs(npr, nf)
                nj[nm].append(Jn)
            rw = rewire_pairs(pairs_unit67, rg)
            _, _, _, _, Jn4 = sukhotin_pairs(rw, fr67)
            nj["N4"].append(Jn4)
            nj["done"] = r + 1
            if (r + 1) % 20 == 0:
                cache.save("null_J", nj)
                log(f"[nulls] J draw {r + 1}/{N_JNULL} ({time.time() - t_start:.0f}s)")
        cache.save("null_J", nj)
    except Suspend as s:
        cache.save("null_J", nj)
        log(f"[suspend] at {s} after {time.time() - t_start:.0f}s")
        sys.exit(3)
    J_suk = legs["sukhotin"]["J_sukhotin"]
    null_J_stats = {}
    for nm in ["N1", "N2", "N3", "N4"]:
        vals = nj[nm]
        mu, sd = float(np.mean(vals)), float(np.std(vals))
        null_J_stats[nm] = {"n": len(vals), "J_mean": mu, "J_sd": sd,
                            "dJ": J_suk - mu,
                            "z": (J_suk - mu) / sd if sd else None}

    # -------------------------------------------------- PHASE 4: dAlt nulls
    nd = cache.load("null_dalt") or {"done": 0, "N2": [], "N4": []}
    try:
        for r in range(nd["done"], N_DNULL):
            if out_of_time():
                raise Suspend(f"null_dalt draw {r}")
            rg = np.random.default_rng([SEED, 11, r])
            nr, nw = null_n2(runs67, w67, rg)
            ridx = [np.array([tidx67[t] for t in rr]) for rr in nr]
            h = hmm_fit(ridx, nw, len(types67), nrestart=HMM_RESTARTS)
            if h:
                nd["N2"].append(h["dAlt"])
            rw = rewire_pairs(pairs_unit67, rg)
            ridx4 = [np.array([tidx67[a], tidx67[b]]) for a, b, _ in rw]
            h4 = hmm_fit(ridx4, np.ones(len(ridx4)), len(types67),
                         nrestart=HMM_RESTARTS)
            if h4:
                nd["N4"].append(h4["dAlt"])
            nd["done"] = r + 1
            if (r + 1) % 5 == 0:
                cache.save("null_dalt", nd)
            if (r + 1) % 10 == 0:
                log(f"[nulls] dAlt draw {r + 1}/{N_DNULL} "
                    f"({time.time() - t_start:.0f}s)")
        cache.save("null_dalt", nd)
    except Suspend as s:
        cache.save("null_dalt", nd)
        log(f"[suspend] at {s} after {time.time() - t_start:.0f}s")
        sys.exit(3)
    null_dalt_stats = {nm: {"n": len(nd[nm]), "mean": float(np.mean(nd[nm])),
                            "sd": float(np.std(nd[nm])),
                            "q975": qtile(nd[nm], 97.5), "q025": qtile(nd[nm], 2.5)}
                       for nm in ["N2", "N4"]}

    # ---------------------------------------- PHASE 5: cluster bootstrap
    run_cid67 = cid67
    P0_40, P1_40 = [], []
    for r, wt, ci in zip(runs40, w40, cid40):
        if len(r) >= 2:
            P0_40.append((r[0], r[1], ci))
        for i in range(1, len(r) - 1):
            P1_40.append((r[i], r[i + 1], ci))
    pr67_cid = []
    for r, wt, ci in zip(runs67, w67, cid67):
        for a, b in zip(r, r[1:]):
            pr67_cid.append((a, b, ci))
    Fmat = np.zeros((len(types67), C))
    for r, ci in zip(runs67, cid67):
        for t in r:
            Fmat[tidx67[t], ci] += 1
    fr40 = wfreq(runs40, w40)
    fr40_types = sorted(fr40)
    F40mat = np.zeros((len(fr40_types), C))
    ti40 = {t: i for i, t in enumerate(fr40_types)}
    for r, ci in zip(runs40, cid40):
        for t in r:
            F40mat[ti40[t], ci] += 1

    bo = cache.load("boot") or {"done": 0, "dalt": [], "agree": [], "drop": [],
                                "J": []}
    try:
        for r in range(bo["done"], N_BOOT):
            if out_of_time():
                raise Suspend(f"boot resample {r}")
            rg = np.random.default_rng(SEED + r)      # prereg: seeds 20260729+r
            counts = np.bincount(rg.integers(0, C, C), minlength=C).astype(float)
            cw = counts * mults
            keep = cw[run_cid67] > 0
            ridx = [runs67_idx[i] for i in range(len(runs67_idx)) if keep[i]]
            rwts = cw[run_cid67][keep]
            h = hmm_fit(ridx, rwts, len(types67), nrestart=HMM_RESTARTS)
            if h:
                bo["dalt"].append(h["dAlt"])
            prb = [(a, b, cw[ci]) for a, b, ci in pr67_cid if cw[ci] > 0]
            fb = Counter({t: float((Fmat[i] * cw).sum()) for t, i in tidx67.items()})
            _, _, _, _, Jb = sukhotin_pairs(prb, fb)
            bo["J"].append(Jb)
            P0b = [(a, b, cw[ci]) for a, b, ci in P0_40 if cw[ci] > 0]
            P1b = [(a, b, cw[ci]) for a, b, ci in P1_40 if cw[ci] > 0]
            if P0b and P1b:
                f40b = Counter({t: float((F40mat[i] * cw).sum())
                                for t, i in ti40.items()})
                L0b, *_ = sukhotin_pairs(P0b, f40b)
                L1b, *_ = sukhotin_pairs(P1b, f40b)
                u0 = {a for a, b, _ in P0b} | {b for a, b, _ in P0b}
                u1 = {a for a, b, _ in P1b} | {b for a, b, _ in P1b}
                common = sorted(u0 & u1)
                fc = sum(f40b.get(t, 0.0) for t in common) or 1.0
                match = sum(f40b.get(t, 0.0) for t in common
                            if L0b.get(t, 0) == L1b.get(t, 0)) / fc
                bo["agree"].append(max(match, 1 - match))
                bo["drop"].append(J_of(P1b, L1b) - J_of(P1b, L0b))
            bo["done"] = r + 1
            if (r + 1) % 50 == 0:
                cache.save("boot", bo)
            if (r + 1) % 200 == 0:
                log(f"[boot] {r + 1}/{N_BOOT} ({time.time() - t_start:.0f}s)")
        cache.save("boot", bo)
    except Suspend as s:
        cache.save("boot", bo)
        log(f"[suspend] at {s} after {time.time() - t_start:.0f}s "
            f"(boot {bo['done']}/{N_BOOT})")
        sys.exit(3)

    boot_dalt, boot_agree, boot_drop, boot_J = (bo["dalt"], bo["agree"],
                                                bo["drop"], bo["J"])
    ci_dalt = {"n": len(boot_dalt), "lo": qtile(boot_dalt, 2.5),
               "hi": qtile(boot_dalt, 97.5), "median": qtile(boot_dalt, 50),
               "frac_positive": float(np.mean(np.asarray(boot_dalt) > 0))
               if boot_dalt else None}
    ci_agree = {"n": len(boot_agree), "lo": qtile(boot_agree, 2.5),
                "hi": qtile(boot_agree, 97.5)}
    ci_drop = {"n": len(boot_drop), "lo": qtile(boot_drop, 2.5),
               "hi": qtile(boot_drop, 97.5)}
    ci_J = {"n": len(boot_J), "lo": qtile(boot_J, 2.5), "hi": qtile(boot_J, 97.5)}
    log(f"[boot] dAlt CI=[{ci_dalt['lo']:+.3f},{ci_dalt['hi']:+.3f}] "
        f"T7agree CI=[{ci_agree['lo']:.3f},{ci_agree['hi']:.3f}]")

    # ------------------------------------------------------ decision table
    x4_dalt = ctrl_summary["X4"]["hmm_dAlt"]
    x4_agree = ctrl_summary["X4"]["T7_agree"]
    x4_drop = ctrl_summary["X4"]["T7_drop"]
    x3_agree = ctrl_summary["X3"]["T7_agree"]
    x3_drop = ctrl_summary["X3"]["T7_drop"]
    dAlt = legs["hmm"]["dAlt"]
    t7_40 = legs["t7_40"]
    sa = legs["sa"]
    stab_summary = legs["stab_summary"]
    V_ratio = legs["sukhotin"]["V_ratio"]
    gem67 = legs["gem67"]
    fold_signs = legs["fold_signs"]
    a5_evaluable = legs["a5_evaluable"]
    a5_agree = legs["a5_agree"]

    A1_left = (dAlt > 0 and x4_dalt and dAlt > x4_dalt["q975"]
               and null_dalt_stats["N2"]["q975"] is not None
               and dAlt > null_dalt_stats["N2"]["q975"]
               and dAlt > null_dalt_stats["N4"]["q975"])
    A1_inside_x4 = bool(x4_dalt and x4_dalt["q025"] <= dAlt <= x4_dalt["q975"])
    A1_right = (dAlt <= 0) or A1_inside_x4
    A2_left = ci_dalt["lo"] is not None and ci_dalt["lo"] > 0
    A2_includes_0 = (ci_dalt["lo"] is not None
                     and ci_dalt["lo"] <= 0 <= ci_dalt["hi"])
    A3_left = (x3_agree and x4_agree and t7_40["agree"] >= x3_agree["q025"]
               and t7_40["agree"] > x4_agree["q975"])
    A3_right = bool(x4_agree and t7_40["agree"] <= x4_agree["q975"])
    A4_left = bool(x3_drop and t7_40["drop"] <= x3_drop["q975"])
    A4_right = bool(x4_drop and t7_40["drop"] >= x4_drop["q025"])
    A5_left = bool(a5_agree)

    rows = {
        "A-1": {"stat": "hmm_dAlt", "observed": dAlt,
                "left": bool(A1_left and "hmm_dAlt" not in struck),
                "right": bool(A1_right), "struck": "hmm_dAlt" in struck,
                "thresholds": {"X4_q975": x4_dalt["q975"] if x4_dalt else None,
                               "X4_q025": x4_dalt["q025"] if x4_dalt else None,
                               "N2_q975": null_dalt_stats["N2"]["q975"],
                               "N4_q975": null_dalt_stats["N4"]["q975"]}},
        "A-2": {"stat": "hmm_dAlt cluster-bootstrap 95% CI", "observed": ci_dalt,
                "left": bool(A2_left), "duplicate_driven_flag": bool(A2_includes_0)},
        "A-3": {"stat": "T7_agree (K=40)", "observed": t7_40["agree"],
                "ci": ci_agree,
                "left": bool(A3_left and "T7_agree" not in struck),
                "right": bool(A3_right), "struck": "T7_agree" in struck,
                "thresholds": {"X3_q025": x3_agree["q025"] if x3_agree else None,
                               "X4_q975": x4_agree["q975"] if x4_agree else None}},
        "A-4": {"stat": "T7_drop (K=40)", "observed": t7_40["drop"], "ci": ci_drop,
                "left": bool(A4_left and "T7_drop" not in struck),
                "right": bool(A4_right), "struck": "T7_drop" in struck,
                "thresholds": {"X3_q975": x3_drop["q975"] if x3_drop else None,
                               "X4_q025": x4_drop["q025"] if x4_drop else None}},
        "A-5": {"stat": "fold sign agreement",
                "observed": {"scored_folds": legs["scored_fold_names"],
                             "signs": fold_signs,
                             "evaluable": bool(a5_evaluable)},
                "left": bool(A5_left)},
        "A-6": {"stat": "V_ratio", "observed": V_ratio,
                "verdict_eligible": False,
                "note": "non-diagnostic: X4 envelope swallows the alphabet band"},
        "A-7": {"stat": "J_final/J_sukhotin/dJ/z", "verdict_eligible": False,
                "observed": {"J_final": sa["J_final"], "J_sukhotin": J_suk,
                             "J_ci": ci_J, "nulls": null_J_stats}},
        "A-8": {"stat": "gem_rate", "observed": gem67, "verdict_eligible": False,
                "note": "separates live encoding from X4 only; may never kill an alphabet"},
        "A-9": {"stat": "stability/frac_ge_095", "observed": stab_summary,
                "verdict_eligible": False},
    }

    all_struck = gA5_not_scored
    gates_pass = bool(gA1 and gA2 and gA3 and not all_struck)
    confirmed = (rows["A-1"]["left"] and rows["A-2"]["left"] and rows["A-3"]["left"]
                 and rows["A-4"]["left"] and rows["A-5"]["left"] and gates_pass)
    killed_dalt = (gA1 and "hmm_dAlt" not in struck and dAlt <= 0)
    killed_x4 = ("T7_agree" not in struck and "T7_drop" not in struck
                 and A3_right and A4_right)
    if all_struck:
        verdict = "NOT SCORED"
        reason = ("control-separation precondition failed for hmm_dAlt and both "
                  "T7 rows at TAB shape (G-A5)")
    elif confirmed:
        verdict = "PHONOGRAPHIC LAYER CONFIRMED"
        reason = "A-1..A-5 all in the phonographic-layer column with all gates passed"
    elif killed_dalt or killed_x4:
        verdict = "KILLED (H_A0)"
        reason = ("hmm_dAlt <= 0 at power (pre-registered kill criterion)"
                  if killed_dalt else
                  "T7_agree and T7_drop both inside the X4 (no-phonology) envelope")
        if killed_dalt and A2_includes_0:
            reason += ("; NOTE: the cluster-bootstrap CI for dAlt includes 0, so the "
                       "negative sign itself is not resolved against duplication "
                       "- reported per prereg 2.7 which conditions the kill on the "
                       "pooled sign at power")
    else:
        verdict = "INDETERMINATE"
        parts = []
        for rid in ["A-1", "A-2", "A-3", "A-4", "A-5"]:
            r_ = rows[rid]
            side = ("struck" if r_.get("struck") else
                    "left" if r_.get("left") else
                    "right" if r_.get("right") else "neither")
            parts.append(f"{rid}:{side}")
        reason = "rows split across columns (" + ", ".join(parts) + ")"
    # duplicate-driven override (prereg 1.1): a positive pooled claim whose
    # cluster CI includes the null is NOT SCORED
    if verdict == "PHONOGRAPHIC LAYER CONFIRMED" and A2_includes_0:
        verdict = "DUPLICATE-DRIVEN -> NOT SCORED"
        reason = "pooled significance with cluster-bootstrap CI including 0 (prereg 1.1)"

    posterior = {
        "PHONOGRAPHIC LAYER CONFIRMED": {"mixed": 0.40, "linguistic": 0.45,
                                         "ID": 0.12, "emblems": 0.03,
                                         "multipliers": [0.80, 1.80, 0.60, 0.60]},
        "KILLED (H_A0)": {"mixed": 0.56, "linguistic": 0.18, "ID": 0.22,
                          "emblems": 0.04, "multipliers": [1.12, 0.72, 1.10, 0.80]},
        "INDETERMINATE": {"mixed": 0.50, "linguistic": 0.25, "ID": 0.20,
                          "emblems": 0.05, "multipliers": [1, 1, 1, 1]},
        "NOT SCORED": {"mixed": 0.50, "linguistic": 0.25, "ID": 0.20,
                       "emblems": 0.05, "multipliers": [1, 1, 1, 1]},
        "DUPLICATE-DRIVEN -> NOT SCORED": {"mixed": 0.50, "linguistic": 0.25,
                                           "ID": 0.20, "emblems": 0.05,
                                           "multipliers": [1, 1, 1, 1]},
    }[verdict]

    unicity_statement = (
        f"at K=67 the pooled TAB stratum provides {lad_pooled['67']['pairs']:.0f} pairs = "
        f"{lad_pooled['67']['ratio']:.2f}x the alphabet-strength unicity distance "
        f"({n_unicity(67):.0f} pairs) but only {lad_pooled['67']['ratio_syll']:.2f}x the "
        f"syllabary-strength distance ({(67 - 1) / D_SYLL:.0f} pairs), so this stratum "
        f"can resolve an alphabet-strength partition only, never a syllabary-strength one"
    )

    result = {
        "meta": {
            "test": "Round 10 TEST A - TAB-stratum phonography at power",
            "preregistration": "docs/round10_preregistration.md sec.2 (BINDING)",
            "estimator_spec": "docs/vc_induction_spec.md",
            "script": "scripts/round10_tab_test.py",
            "seed": SEED,
            "date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "quick_mode": QUICK,
            "runtime_s": None,   # filled at end
            "power_upgrade_note": ("Test A re-uses the data that produced the round-8 "
                                   "GENRE_ANOMALY flag. It is a POWER UPGRADE, not an "
                                   "out-of-sample replication; 2.6 fold replication is "
                                   "the only genuinely held-out leg."),
            "deviations_and_operationalisations": [
                "script named round10_tab_test.py per orchestrator (prereg freeze block "
                "says round10_tab_phonography.py); JSON mirrored to the prereg path "
                "reports/round10/A_tab_phonography.json",
                "executed in resumable checkpointed slices (per-index seeds; "
                "arithmetically identical to one monolithic run); an earlier "
                "monolithic attempt was killed by the host at ~67 min with no "
                "statistics lost or altered",
                "N4 for the HMM leg: rewired pairs presented as length-2 runs (spec "
                "defines N4 on pairs only)",
                "N1/N2/N3 drawn at distinct-sequence level, weight-replicated "
                "(duplicate-matched); N4 rewires the pooled pair multiset "
                "(exact degree preservation)",
                "control intervals = 20 generator replicates per family "
                "(X4: 27 parameterisations x 5 reps envelope)",
                "X4 generator reconstructed from vc_induction_spec 4.1 (canonical "
                "slot order EMBLEM|ROLE,COMMODITY,LINK cycle|CLOSE, Zipf draws, "
                "adjacent-transposition jitter)",
                f"null draw counts: {N_JNULL} J-draws, {N_DNULL} dAlt-draws per null "
                "(not fixed by the prereg; set in code before any Harappan statistic "
                "was computed)",
                "K=87 ladder row differs from the census by ~5 pairs (frequency tie at "
                "the core-87 boundary; tie-break -freq,ID); K=87 gates nothing",
                "T7 agreement universe = types with >=1 pair in both strata "
                "(token-weighted, orientation-free)",
            ],
            "curation_gate": ("GENRE_ANOMALY used as motivation only; nothing from the "
                              "excluded list (incl. 'alphabet letter hypothesis for the "
                              "core') seeds any threshold or is revived by this result"),
        },
        "census_check": {"reproduced": census_ok, "rows": census},
        "power": {
            "D_bits_per_pair": D_BITS, "D_syll": D_SYLL,
            "ladder_pooled": lad_pooled, "ladder_distinct": lad_distinct,
            "ladder_primary": lad_primary,
            "unicity_statement": unicity_statement,
            "gates": {
                "G-A1": {"rule": "pooled pairs >= 1.5x N_unicity(K) at primary K",
                         "pass": bool(gA1),
                         "detail": f"{lad_pooled['67']['pairs']:.0f} >= "
                                   f"{1.5 * n_unicity(67):.0f} "
                                   f"({lad_pooled['67']['ratio']:.2f}x)"},
                "G-A2": {"rule": "primary K = largest of {67,50,40,26} clearing G-A1",
                         "K_primary": k_primary, "pass": bool(gA2)},
                "G-A3": {"rule": "T7 needs both strata >= 1.5x N_unicity(40)",
                         "opening": float(t7_open), "interior": float(t7_int),
                         "gate": gate40, "pass": bool(gA3)},
                "G-A4": gA4,
                "G-A5": {"rule": "X3 vs X4 95% intervals must not overlap, per statistic",
                         "struck": sorted(struck),
                         "test_not_scored": bool(gA5_not_scored)},
            },
        },
        "L1_pooled": {
            "K67": {"pairs": lad_pooled["67"]["pairs"],
                    "tokens": lad_pooled["67"]["tokens"],
                    "types": len(types67),
                    "sukhotin": {**legs["sukhotin"], "J_ci95_cluster": ci_J},
                    "sa": sa,
                    "hmm": legs["hmm"],
                    "hmm_dAlt_cluster_ci95": ci_dalt,
                    "gem_rate": gem67,
                    "nulls_J": null_J_stats,
                    "nulls_dAlt": null_dalt_stats,
                    "stability_summary": stab_summary},
            "T7_K40": {**t7_40, "ci95_agree_cluster": ci_agree,
                       "ci95_drop_cluster": ci_drop},
            "T7_K26_sensitivity": legs["t7_26"],
            "dAlt_sensitivity": legs["dalt_sens"],
        },
        "L2_distinct": legs["l2"],
        "L3_primary": legs["l3"],
        "L4_folds": {"folds": legs["folds"],
                     "scored": legs["scored_fold_names"],
                     "signs": fold_signs,
                     "evaluable": bool(a5_evaluable),
                     "sign_agreement": bool(a5_agree),
                     "pooled_sign_matches_folds":
                         bool(fold_signs and float(np.sign(dAlt)) == fold_signs[0])},
        "controls": ctrl_summary,
        "controls_raw": ctrl,
        "control_separation_G_A5": separation,
        "band_transfer_check": band_transfer,
        "decision_table": rows,
        "verdict": {
            "outcome": verdict,
            "reason": reason,
            "statement": (
                f"Under a Dravidian-type substrate, and at alphabet-strength power only "
                f"({unicity_statement}), the pre-registered Round-10 Test A verdict on "
                f"the TAB stratum is: {verdict}. This test is a power upgrade of the "
                f"round-8 GENRE_ANOMALY flag, not an out-of-sample replication."
            ),
            "posterior_row": posterior,
            "gate_action": {
                "PHONOGRAPHIC LAYER CONFIRMED":
                    "upgrade GENRE_ANOMALY to verified stratum finding; amend "
                    "THE_DECIPHERMENT.md II.2 boundary statement",
                "KILLED (H_A0)":
                    "delete GENRE_ANOMALY from approved_relations; move to excluded "
                    "with reason 'round-10: dAlt <= 0 at 3.0x unicity'",
                "INDETERMINATE": "flag stays at weight 0.5; unlock = allograph "
                                 "consolidation (ROADMAP item 2)",
                "NOT SCORED": "flag stays at weight 0.5; unlock = allograph "
                              "consolidation (ROADMAP item 2)",
                "DUPLICATE-DRIVEN -> NOT SCORED":
                    "flag stays at weight 0.5; posterior unchanged",
            }[verdict],
            "prohibited_inferences": (
                "A confirmed layer licenses only a stratum-local phonographic layer of "
                "unspecified type; it does NOT revive the excluded 'alphabet letter "
                "hypothesis for the core' (would need a separate gate amendment incl. "
                "nV <= 15, not attempted here)."
            ),
            "conditioning": ("All bands conditional on a Dravidian-type substrate; "
                             "this is a statement about separability at threshold, "
                             "never an unconditional claim about the script."),
        },
        "per_sign": legs["per_sign"],
    }
    result["meta"]["runtime_s"] = round(time.time() - t_start, 1)

    # ---------------------------------------------------------- write JSON
    sfx = "_quick" if QUICK else ""
    out1 = os.path.join(ROOT, "data", "derived", "sequence_stats",
                        f"round10_tab{sfx}.json")
    out2 = os.path.join(ROOT, "reports", "round10", f"A_tab_phonography{sfx}.json")
    os.makedirs(os.path.dirname(out2), exist_ok=True)
    payload = json.dumps(jclean(result), indent=1, ensure_ascii=False)
    for p in (out1, out2):
        with open(p, "w", encoding="utf-8") as f:
            f.write(payload)
    log(f"[write] {out1}")
    log(f"[write] {out2}")

    # ------------------------------------------------------------ markdown
    md = build_markdown(result)
    md_targets = ([os.path.join(ROOT, "reports", "round10", "round10_results_quick.md")]
                  if QUICK else
                  [os.path.join(ROOT, "decipherments", "round10_results.md"),
                   os.path.join(ROOT, "reports", "round10", "round10_results.md")])
    for p in md_targets:
        header_needed = not os.path.exists(p)
        with open(p, "a", encoding="utf-8") as f:
            if header_needed:
                f.write("# Round 10 — Results\n\n"
                        "Pre-registration: `docs/round10_preregistration.md` "
                        "(BINDING, frozen 2026-07-29, seed 20260729).\n")
            f.write(md)
        log(f"[write] {p}")
    log(f"[done] verdict = {verdict} ({result['meta']['runtime_s']}s)")
    return result


def fmt(x, nd=3, sign=False):
    if x is None:
        return "—"
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s


def build_markdown(res):
    r = res["decision_table"]
    v = res["verdict"]
    g = res["power"]["gates"]
    lp = res["power"]["ladder_pooled"]
    cs = res["controls"]
    sep = res["control_separation_G_A5"]
    L1 = res["L1_pooled"]
    hm = L1["K67"]["hmm"]
    ci = L1["K67"]["hmm_dAlt_cluster_ci95"]
    t7 = L1["T7_K40"]
    folds = res["L4_folds"]

    def ivl(fam, key):
        d = cs[fam][key]
        if not d:
            return "—"
        return f"{d['mean']:.3f} [{d['q025']:.3f}, {d['q975']:.3f}]"

    lines = []
    A = lines.append
    A("\n\n---\n")
    A(f"\n## TEST A — TAB-stratum phonography at power\n")
    A(f"*Script `scripts/round10_tab_test.py` · run {res['meta']['date']} · seed "
      f"{res['meta']['seed']} · runtime {res['meta']['runtime_s']} s"
      + (" · **QUICK MODE (not the frozen run)**" if res["meta"]["quick_mode"] else "")
      + "*\n")
    A(f"\n### Verdict\n")
    A(f"\n> **{v['outcome']}** — {v['reason']}.\n>\n> {v['statement']}\n")
    A(f"\n**Honesty legs, stated with the verdict (prereg §1.3, §2.1):** "
      f"{res['power']['unicity_statement']}. "
      f"This run re-uses the data behind the round-8 anomaly; it is a power upgrade, "
      f"not an out-of-sample replication — §2.6 fold replication is the only held-out leg.\n")
    A(f"\n### Power gates (evaluated before any statistic)\n")
    A("\n| gate | rule | outcome |")
    A("|---|---|---|")
    A(f"| G-A1 | pooled pairs ≥ 1.5×N_unicity(K) | **{'PASS' if g['G-A1']['pass'] else 'FAIL'}** — {g['G-A1']['detail']} |")
    A(f"| G-A2 | primary K = largest clearing | **K = {g['G-A2']['K_primary']}** |")
    A(f"| G-A3 | T7 strata ≥ 1.5× at K=40 | **{'PASS' if g['G-A3']['pass'] else 'FAIL'}** — opening {g['G-A3']['opening']:.0f}, interior {g['G-A3']['interior']:.0f}, gate {g['G-A3']['gate']:.0f} |")
    A(f"| G-A4 | dedup legs | L2 clears at K={g['G-A4']['L2_cleared_K']}, L3 clears at K={g['G-A4']['L3_cleared_K']} |")
    A(f"| G-A5 | X3/X4 control separation | struck: {g['G-A5']['struck'] or 'none'} |")
    A(f"\nK-ladder (pooled): " + " · ".join(
        f"K={K}: {lp[str(K)]['pairs']:.0f} pairs ({lp[str(K)]['ratio']:.2f}×)"
        for K in [26, 40, 50, 67, 87]) + "\n")
    A(f"\n### Controls re-derived at TAB shape, duplicate-matched (mean [95% interval])\n")
    A("\n| control | T7_agree | T7_drop | hmm_dAlt | J_sukhotin | V_ratio | gem_rate |")
    A("|---|---|---|---|---|---|---|")
    for fam, label in [("X1", "X1 ENGLISH-26"), ("X2_3", "X2 ALPHA-ALLO ×3"),
                       ("X2_7", "X2 ALPHA-ALLO ×7"), ("X3", "X3 CV-SYLL (top-67)"),
                       ("X4", "X4 SLOT-TEMPLATE (envelope, 27 params × reps)")]:
        A(f"| {label} | {ivl(fam, 'T7_agree')} | {ivl(fam, 'T7_drop')} | "
          f"{ivl(fam, 'hmm_dAlt')} | {ivl(fam, 'J_sukhotin')} | "
          f"{ivl(fam, 'V_ratio')} | {ivl(fam, 'gem_rate')} |")
    A(f"\nControl-separation precondition (G-A5): " + "; ".join(
        f"**{k}** X3∩X4 {'OVERLAP → struck' if d['struck'] else 'separate'}"
        for k, d in sep.items()) + ".\n")
    A(f"\n### Decision table (prereg §2.7, quoted verbatim, with observed values)\n")
    A("\n| # | statistic | PHONOGRAPHIC-LAYER column | NO-LAYER column | observed | falls in |")
    A("|---|---|---|---|---|---|")
    verbatim = {
        "A-1": ("`hmm_dAlt` sign & magnitude",
                "**> 0**, and > q97.5 of the X4 envelope, and > q97.5 of N2 and N4",
                "≤ 0, **or** inside the X4 envelope"),
        "A-2": ("`hmm_dAlt` cluster-bootstrap 95% CI (917 clusters)",
                "lower bound **> 0**", "includes 0 → DUPLICATE-DRIVEN"),
        "A-3": ("`T7_agree` (K=40)", "≥ q2.5(X3) **and** > q97.5(X4)", "≤ q97.5(X4)"),
        "A-4": ("`T7_drop` (K=40)", "≤ q97.5(X3)", "≥ q2.5(X4)"),
        "A-5": ("fold sign agreement (§2.6)",
                "all scored folds share the sign of `dAlt`", "any disagreement"),
        "A-6": ("`V_ratio`", "reported", "reported — **non-diagnostic**"),
        "A-7": ("`J_final`, `J_sukhotin`, `dJ` vs nulls, `z`",
                "reported", "reported — **non-diagnostic**"),
        "A-8": ("`gem_rate`", "reported", "reported — X4-separator only"),
        "A-9": ("stability, `frac_ge_095`", "reported as per-sign confidence",
                "**excluded from all verdicts**"),
    }
    obs = {
        "A-1": f"dAlt = {fmt(r['A-1']['observed'], 4, sign=True)} "
               f"(X4 q97.5 = {fmt(r['A-1']['thresholds']['X4_q975'], 3, sign=True)}, "
               f"N2 q97.5 = {fmt(r['A-1']['thresholds']['N2_q975'], 3, sign=True)}, "
               f"N4 q97.5 = {fmt(r['A-1']['thresholds']['N4_q975'], 3, sign=True)})",
        "A-2": f"[{fmt(ci['lo'], 3, sign=True)}, {fmt(ci['hi'], 3, sign=True)}], "
               f"P(>0) = {fmt(ci['frac_positive'], 3)}",
        "A-3": f"{fmt(r['A-3']['observed'], 3)} "
               f"(X3 q2.5 = {fmt(r['A-3']['thresholds']['X3_q025'], 3)}, "
               f"X4 q97.5 = {fmt(r['A-3']['thresholds']['X4_q975'], 3)})",
        "A-4": f"{fmt(r['A-4']['observed'], 3, sign=True)} "
               f"(X3 q97.5 = {fmt(r['A-4']['thresholds']['X3_q975'], 3, sign=True)}, "
               f"X4 q2.5 = {fmt(r['A-4']['thresholds']['X4_q025'], 3, sign=True)})",
        "A-5": f"scored folds: {', '.join(folds['scored']) or 'NONE'}; "
               f"signs {folds['signs']}",
        "A-6": f"{fmt(r['A-6']['observed'], 3)}",
        "A-7": f"J_final = {fmt(r['A-7']['observed']['J_final'], 4)}, "
               f"J_suk = {fmt(r['A-7']['observed']['J_sukhotin'], 4)}, "
               f"z(N4) = {fmt(r['A-7']['observed']['nulls']['N4']['z'], 1)}, "
               f"dJ(N2) = {fmt(r['A-7']['observed']['nulls']['N2']['dJ'], 4, sign=True)}",
        "A-8": f"{fmt(r['A-8']['observed'], 4)}",
        "A-9": f"frac≥0.95 (SA) = {fmt(r['A-9']['observed']['frac_ge_095_sa'], 2)}, "
               f"(HMM) = {fmt(r['A-9']['observed']['frac_ge_095_hmm'], 2)}; "
               f"{r['A-9']['observed']['n_eligible_downstream']} signs eligible downstream",
    }
    falls = {}
    for rid in ["A-1", "A-3", "A-4"]:
        falls[rid] = ("STRUCK (G-A5)" if r[rid].get("struck")
                      else "LEFT (layer)" if r[rid]["left"]
                      else "RIGHT (no layer)" if r[rid].get("right") else "neither")
    falls["A-2"] = ("LEFT (layer)" if r["A-2"]["left"]
                    else "includes 0 → DUPLICATE-DRIVEN" if r["A-2"]["duplicate_driven_flag"]
                    else "CI < 0")
    falls["A-5"] = ("LEFT (agree)" if r["A-5"]["left"]
                    else ("no fold scored" if not folds["scored"] else "DISAGREE"))
    for rid in ["A-6", "A-7", "A-8", "A-9"]:
        falls[rid] = "reported only (may not be cited in any verdict)"
    for rid in ["A-1", "A-2", "A-3", "A-4", "A-5", "A-6", "A-7", "A-8", "A-9"]:
        s, lcol, rcol = verbatim[rid]
        A(f"| {rid} | {s} | {lcol} | {rcol} | {obs[rid]} | {falls[rid]} |")
    A(f"\n### Legs\n")
    A(f"\n- **L1 pooled (primary):** dAlt = {fmt(hm['dAlt'], 4, sign=True)} "
      f"(purity {fmt(hm['purity'], 3)}, logL spread {fmt(hm['logL_spread'], 2)}, "
      f"{hm['iters']} EM iters{' — hit cap, flagged' if hm.get('hit_cap') else ''}, "
      f"{hm['n_transitions']:.0f} weighted transitions); "
      f"T7 K=40 agree = {fmt(t7['agree'], 3)} "
      f"[{fmt(L1['T7_K40']['ci95_agree_cluster']['lo'], 3)}, "
      f"{fmt(L1['T7_K40']['ci95_agree_cluster']['hi'], 3)}], "
      f"drop = {fmt(t7['drop'], 3, sign=True)}; "
      f"Sukhotin nV = {L1['K67']['sukhotin']['nV']}, "
      f"V_ratio = {fmt(L1['K67']['sukhotin']['V_ratio'], 3)}, "
      f"J = {fmt(L1['K67']['sukhotin']['J_sukhotin'], 4)}; "
      f"gem = {fmt(L1['K67']['gem_rate'], 4)}.")
    dse = L1["dAlt_sensitivity"]
    A(f"- **dAlt sensitivity:** K=40 {fmt(dse['K40'], 3, sign=True)}, "
      f"K=26 {fmt(dse['K26'], 3, sign=True)}, TAB-internal core-67 "
      f"{fmt(dse['TAB_internal_core67'], 3, sign=True)} "
      f"({dse['TAB_internal_pairs']:.0f} pairs). "
      f"T7 K=26 sensitivity: agree {fmt(res['L1_pooled']['T7_K26_sensitivity']['agree'], 3)}, "
      f"drop {fmt(res['L1_pooled']['T7_K26_sensitivity']['drop'], 3, sign=True)}.")
    l2 = res["L2_distinct"]
    l2k = [k for k in l2 if k.startswith("K")]
    for k in l2k:
        A(f"- **L2 distinct sequences ({k}, scored — {l2[k]['pairs']:.0f} pairs):** "
          f"dAlt = {fmt(l2[k]['hmm_dAlt'], 3, sign=True)}, "
          f"J = {fmt(l2[k]['J_sukhotin'], 4)}, V_ratio = {fmt(l2[k]['V_ratio'], 3)}.")
    A(f"- **L3 primaries:** clears 1.5× at no K "
      f"(K=67: {res['L3_primary']['ladder']['67']['pairs']:.0f} pairs = "
      f"{res['L3_primary']['ladder']['67']['ratio']:.2f}×) → NOT SCORED; "
      f"descriptive dAlt {fmt(res['L3_primary']['K67_report_only']['hmm_dAlt_NOT_SCORED'], 3, sign=True)} "
      f"reported for transparency only.")
    A(f"\n### Fold replication (§2.6, K=26, gate {n_unicity(26) * 1.5:.0f} pairs)\n")
    A("\n| fold | texts | pairs | ratio | scored | dAlt |")
    A("|---|---|---|---|---|---|")
    for grp in ["subtype", "site"]:
        for f_ in folds["folds"][grp]:
            A(f"| {f_['name']} | {f_.get('texts', 0)} | {f_['pairs']:.0f} | "
              f"{f_['ratio']:.2f}× | {'YES' if f_['scored'] else 'no'} | "
              f"{fmt(f_['dAlt'], 3, sign=True)} |")
    A(f"\nSign agreement across scored folds: "
      f"**{'YES' if folds['sign_agreement'] else ('NO' if folds['evaluable'] else 'NOT EVALUABLE (no fold scored)')}**.\n")
    A(f"\n### Posterior consequence (prereg §2.8)\n")
    po = v["posterior_row"]
    A(f"\nOutcome **{v['outcome']}** → posterior (mixed {po['mixed']}, linguistic "
      f"{po['linguistic']}, ID {po['ID']}, emblems {po['emblems']}); Bayes multipliers "
      f"{tuple(po['multipliers'])}. Gate action: {v['gate_action']}\n")
    A(f"\n**Prohibited inferences:** {v['prohibited_inferences']}\n")
    A(f"\n**Standing limitation:** {v['conditioning']}\n")
    A(f"\n*Full statistics: `data/derived/sequence_stats/round10_tab.json` "
      f"(mirrored to `reports/round10/A_tab_phonography.json`).*\n")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
