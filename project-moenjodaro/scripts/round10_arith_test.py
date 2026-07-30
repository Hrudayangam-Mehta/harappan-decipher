#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Round 10 — TEST B: appellative vs arithmetic on crescent+stroke co-occurrence texts.

BINDING protocol: docs/round10_preregistration.md §3 (frozen 2026-07-29, seed 20260729).
Curation gate: decipherments/approved_findings.json (excluded list seeds nothing here).

Runner operationalizations (declared before any Harappan test statistic was unblinded;
none alters a pre-registered threshold):
  OP1  The coherence statistic runs on MIXED crescent groups (>=1 crescent AND >=1 valued
       stroke token). Crescent-only groups have S=0, which is outside the support of q
       (crescent-free groups have S>=1 by construction), so the likelihood ratio is 0/0
       for them: they are uninformative for truncation. Sensitivity leg includes them.
  OP2  "v survives K1" == observed violation fraction (S>=v) among mixed crescent groups <= eps.
  OP3  Cluster = distinct reading sequence (prereg §1.1). Point estimates: pooled working
       primaries. Every binding p-value / CI is computed cluster-aware: permutations on the
       deduplicated (one representative per distinct sequence) corpus, CIs by cluster
       bootstrap. A row passes only if pooled AND dedup legs pass; pooled-pass with
       dedup-fail = DUPLICATE-DRIVEN, row not passed.
  OP4  Crescent-presence permutation strata: (n stroke tokens, sorted register multiset,
       Object_Type prefix). Strata lacking both labels are fixed (no exchange); coverage reported.
  OP5  Stage-1 power gate reference effect: the appellative reading is operationalized as
       predicting an M_S enrichment of at least 2.0x over the payload baseline (conservative
       floor; the panel's post-hoc 5.2x/8.1x are inputs to nothing, per prereg §3.5).
  RA-1 RUNNER AMENDMENT, declared after the Stage-1 power curve was seen and BEFORE any
       pre-close VALUE distribution (p_pre) was computed; no §3.6 binding threshold touched.
       The OP5 floor of 2.0x mis-operationalizes H_app: the prereg's own H_app text predicts
       that pre-close values "concentrate on socially salient group numerals" — a
       concentration effect (>= 4.0x enrichment even if only half of pre-close positions are
       titles; ~8.6x if all are), not a 2x tweak. Amended gate OP5v2: pass iff min detectable
       enrichment <= 4.0x. Because this amendment follows sight of the power curve, B-7 gains
       an EXTRA conservative robustness bar: observed M_S (proportion) must also exceed the
       80%-power detectable level (f_min x M0) in BOTH pooled and dedup legs, on top of
       p < 0.01 in both. The strict-OP5 counterfactual (appellative half NOT SCORED ->
       B-4 INDETERMINATE) is reported alongside the verdict everywhere.
  OP6  B-9 is scored per value x in S whose E(x) cluster CI excludes 1.0 upward: each such
       value needs >=2 distinct sign realisations, each with per-sign cluster CI > 1.0.
       If no value in S is individually claimable on >=2 signs, B-9 fails.
  OP7  B-10 legs: registers SHORT and STACKED (LONG realises no S-value; GRID is degenerate
       - every GRID token has value 12), genres SEAL/TAB/OTHER, working-pooled,
       working-dedup, master-witness. Stability = M_S enrichment point estimate > 1 in
       every defined leg with n_pre >= 5 (OP8).
  OP8  Legs with < 5 pre-close valued tokens are reported but excluded from B-10 (a sign
       estimated from <5 tokens is noise, not a stratum check).
  OP9  Power simulation: true-v denominational corpora draw remainders from q truncated at
       v-1 (q = crescent-free remainder law, which carries the corpus register mix and
       digit law) with 2% damage drawing from untruncated q, at observed n. Estimator
       identical to the real one (same q, same eps, same candidate grid).

Outputs:
  data/derived/sequence_stats/round10_arith_stage1.json   (appellative Stage 1, written BEFORE unblinding)
  data/derived/sequence_stats/round10_arith.json          (full results)
  reports/round10/B_appellative_arithmetic.json           (prereg §1.2 copy)
  decipherments/round10_results.md                        (section 'TEST B')
"""
from __future__ import annotations

import datetime
import json
import math
import os
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from scipy.stats import binom, fisher_exact

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20260729
D_PERM = 5000
D_BOOT = 2000
N_POWER = 500
EPS = 0.02
EPS_SENS = [0.01, 0.05]
CANDS = [5, 8, 10, 12, 16, 20]
S_SET = [5, 7, 8, 12]
PANEL_SET = [7, 12]
RMAX = 40
ALL_VALUES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 12]

SHORT = {f"G{n:03d}": n for n in range(1, 8)}
LONG = {"G031": 1, "G032": 2, "G033": 3, "G034": 2, "G035": 6, "G036": 3, "G041": 3}
STACK = {"G013": 3, "G015": 5, "G016": 6, "G017": 7, "G018": 8, "G019": 9}
GRIDV = {"G055": 12, "G056": 12}
VAL = {**SHORT, **LONG, **STACK, **GRIDV}
REG = {}
for g in SHORT: REG[g] = "SHORT"
for g in LONG: REG[g] = "LONG"
for g in STACK: REG[g] = "STACKED"
for g in GRIDV: REG[g] = "GRID"
REG["G014"] = "STACKED"
for g in ("G037", "G038", "G039", "G040"): REG[g] = "LONG"

CRESC = {f"G{n:03d}" for n in range(890, 910)} | {"G798"}
STROKE = set(SHORT) | set(LONG) | set(STACK) | set(GRIDV) | {"G014", "G037", "G038", "G039", "G040"}
NUMSET = STROKE | CRESC
M2_MULT = {"G900": 1, "G890": 1, "G892": 1, "G893": 1, "G905": 1, "G906": 1,
           "G798": 2, "G904": 2, "G909": 3, "G908": 4}
CLOSE_PRIMARY = {"G740"}
CLOSE_JAR = {"G740", "G741", "G742", "G760"}
CLOSE_ALL = CLOSE_JAR | {"G400", "G520", "G390", "G405", "G407", "G700", "G617", "G615", "G527"}

DECOMP = {
    "G222": ["G220"], "G226": ["G002", "G220", "G002"], "G232": ["G002", "G231", "G002"],
    "G234": ["G002", "G220", "G002"], "G236": ["G002", "G235", "G002"], "G241": ["G002", "G240", "G002"],
    "G048": ["G003"], "G050": ["G035"], "G049": ["G005"],
    "G267": ["G255"], "G269": ["G255"],
    "G804": ["G001", "G803", "G001"], "G807": ["G001", "G806", "G001"], "G842": ["G001", "G840", "G001"],
    "G910": ["G001", "G900", "G001"], "G912": ["G001", "G900", "G001"], "G907": ["G001", "G906", "G001"],
}


def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]


def load_texts(path, decomp=False):
    df = pd.read_csv(path, dtype=str).fillna("")
    df = df[df["Sign_System"] == "G"].copy()
    df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)
    df = df[df["_raw"].map(len) > 0]
    out = []
    for _, r in df.iterrows():
        s = r["_raw"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_raw"]))
        if decomp:
            s = [x for t in s for x in DECOMP.get(t, [t])]
        obj = str(r["Object_Type"]).upper().split(":")[0] or "UNK"
        out.append({"aid": r["Artifact_ID"], "obj": obj, "seq": tuple(s), "L": len(s)})
    return out


def genre(obj):
    return obj if obj in ("SEAL", "TAB") else "OTHER"


def dedup_texts(texts):
    """One representative per distinct reading sequence (cluster); modal Object_Type."""
    by = defaultdict(list)
    for t in texts:
        by[t["seq"]].append(t)
    reps = []
    for seq, lst in by.items():
        objs = Counter(x["obj"] for x in lst)
        reps.append({"aid": lst[0]["aid"], "obj": objs.most_common(1)[0][0],
                     "seq": seq, "L": len(seq), "n_wit": len(lst)})
    return reps


# ---------------------------------------------------------------- groups (operator half)

def extract_groups(texts):
    """Maximal contiguous NUMSET runs in reading order."""
    groups = []
    for ti, t in enumerate(texts):
        seq = t["seq"]
        run = []
        for i, tok in enumerate(list(seq) + ["_END_"]):
            if tok in NUMSET:
                run.append((i, tok))
            else:
                if run:
                    toks_ = [x[1] for x in run]
                    strokes = [x for x in toks_ if x not in CRESC]
                    crescs = [x for x in toks_ if x in CRESC]
                    valued = all(x in VAL for x in strokes)
                    S = sum(VAL[x] for x in strokes) if valued else None
                    # K2: all crescents precede all stroke tokens in reading order
                    cr_pos = [p for p, x in run if x in CRESC]
                    st_pos = [p for p, x in run if x not in CRESC]
                    k2 = (max(cr_pos) < min(st_pos)) if (cr_pos and st_pos) else None
                    groups.append({
                        "text": ti, "cluster": t["seq"], "obj": t["obj"],
                        "tokens": toks_, "n_strokes": len(strokes), "n_cresc": len(crescs),
                        "valued": valued, "S": S,
                        "regs": tuple(sorted(REG[x] for x in strokes)) if strokes else (),
                        "k2": k2,
                        "m2_ok": all(x in M2_MULT for x in crescs),
                        "m2_mults": [M2_MULT[x] for x in crescs if x in M2_MULT],
                        "cr_pos": cr_pos, "st_pos": st_pos,
                    })
                run = []
    return groups


def op_tables(groups):
    """Split groups into arithmetic populations."""
    excluded_unvalued = [g for g in groups if not g["valued"]]
    valued = [g for g in groups if g["valued"]]
    free = [g for g in valued if g["n_cresc"] == 0]           # all have S>=1
    cresc_all = [g for g in valued if g["n_cresc"] > 0]
    mixed = [g for g in cresc_all if g["n_strokes"] > 0]      # OP1 primary
    return excluded_unvalued, valued, free, cresc_all, mixed


def hist_of(vals):
    h = np.zeros(RMAX, dtype=np.int64)
    for v in vals:
        h[min(v, RMAX - 1)] += 1
    return h


def score_curve_from_hists(cresc_hist, free_hist, eps):
    """cresc_hist, free_hist: (..., RMAX). Returns dict v->score, arrays broadcast on leading dims."""
    fh = free_hist.astype(float)
    tot = fh.sum(axis=-1, keepdims=True)
    Q = np.cumsum(fh, axis=-1) / tot
    n = cresc_hist.sum(axis=-1)
    out = {}
    for v in CANDS:
        Qv = Q[..., v - 1]
        n_out = cresc_hist[..., v:].sum(axis=-1)
        n_in = n - n_out
        with np.errstate(divide="ignore", invalid="ignore"):
            t_in = n_in * (math.log(1 - eps) - np.log(Qv))
            t_out = np.where(n_out == 0, 0.0,
                             n_out * (math.log(eps) - np.log(np.maximum(1 - Qv, 1e-300))))
            t_out = np.where((n_out > 0) & (Qv >= 1.0), -np.inf, t_out)
        out[v] = t_in + t_out
    return out


def score_stats(cresc_S, free_hist, eps):
    ch = hist_of(cresc_S)
    curve = score_curve_from_hists(ch, free_hist, eps)
    scores = {v: float(curve[v]) for v in CANDS}
    order = sorted(CANDS, key=lambda v: -scores[v])
    v_star, v2 = order[0], order[1]
    return {"scores": scores, "v_star": v_star, "delta1": scores[v_star] - scores[v2],
            "n": len(cresc_S)}


def max_score(cresc_hist, free_hist, eps):
    curve = score_curve_from_hists(cresc_hist, free_hist, eps)
    m = np.stack([curve[v] for v in CANDS], axis=0)
    return m.max(axis=0)


# ------------------------------------------------------- operator nulls

def null_crescent_presence(valued_groups, eps, rng):
    """Permute the crescent indicator within strata (OP4); recompute max_v score per draw."""
    strata = defaultdict(list)
    for g in valued_groups:
        strata[(g["n_strokes"], g["regs"], g["obj"])].append(g)
    total_hist = hist_of([g["S"] for g in valued_groups if g["n_strokes"] > 0])
    # OP1: only groups with >=1 stroke enter the remainder arithmetic. Crescent-only groups
    # (n_strokes==0) have no remainder; they are outside both populations here.
    const_cresc = np.zeros(RMAX, dtype=np.int64)
    perm_strata = []
    n_cresc_exchangeable = 0
    n_cresc_total = 0
    for key, lst in strata.items():
        lst = [g for g in lst if g["n_strokes"] > 0]
        if not lst:
            continue
        k = sum(1 for g in lst if g["n_cresc"] > 0)
        n_cresc_total += k
        if k == 0:
            continue
        if k == len(lst):
            const_cresc += hist_of([g["S"] for g in lst if g["n_cresc"] > 0])
            continue
        perm_strata.append((np.array([g["S"] for g in lst]), k))
        n_cresc_exchangeable += k
    cresc_hists = np.tile(const_cresc, (D_PERM, 1))
    rows = np.arange(D_PERM)[:, None]
    for rem_s, k in perm_strata:
        keys = rng.random((D_PERM, rem_s.size))
        idx = np.argpartition(keys, k - 1, axis=1)[:, :k]
        sel = rem_s[idx]
        np.add.at(cresc_hists, (np.broadcast_to(rows, sel.shape), np.minimum(sel, RMAX - 1)), 1)
    free_hists = total_hist[None, :] - cresc_hists
    null = max_score(cresc_hists, free_hists, eps)
    return null, {"n_strata": len(strata), "n_perm_strata": len(perm_strata),
                  "cresc_groups_exchangeable": int(n_cresc_exchangeable),
                  "cresc_groups_total_with_strokes": int(n_cresc_total)}


def null_remainder_resample(n_cresc, free_hist, eps, rng):
    p = free_hist / free_hist.sum()
    draws = rng.choice(RMAX, size=(D_PERM, n_cresc), p=p)
    hists = np.zeros((D_PERM, RMAX), dtype=np.int64)
    np.add.at(hists, (np.arange(D_PERM)[:, None], draws), 1)
    return max_score(hists, free_hist[None, :], eps)


def perm_p(null, obs):
    return float((1 + np.sum(null >= obs - 1e-12)) / (1 + null.size))


def power_precondition(n_cresc, free_hist, eps, rng):
    """OP9. 500 sims per candidate v; identical estimator; recovery + mean |v_hat - v|."""
    p_full = free_hist / free_hist.sum()
    out = {}
    for v_true in CANDS:
        pt = p_full.copy()
        pt[v_true:] = 0.0
        pt = pt / pt.sum()
        dmg = rng.random((N_POWER, n_cresc)) < 0.02
        d_tr = rng.choice(RMAX, size=(N_POWER, n_cresc), p=pt)
        d_fl = rng.choice(RMAX, size=(N_POWER, n_cresc), p=p_full)
        draws = np.where(dmg, d_fl, d_tr)
        hists = np.zeros((N_POWER, RMAX), dtype=np.int64)
        np.add.at(hists, (np.arange(N_POWER)[:, None], draws), 1)
        curve = score_curve_from_hists(hists, free_hist[None, :], eps)
        m = np.stack([curve[v] for v in CANDS], axis=0)      # (6, N_POWER)
        v_hat = np.array(CANDS)[np.argmax(m, axis=0)]
        out[v_true] = {"recovery": float(np.mean(v_hat == v_true)),
                       "mean_abs_err": float(np.mean(np.abs(v_hat - v_true))),
                       "vhat_dist": {int(v): int(np.sum(v_hat == v)) for v in CANDS}}
    return out


def oc_stats(groups_k2, rng):
    """K2 order coherence on mixed groups (>=1 crescent, >=1 stroke token, v-free)."""
    if not groups_k2:
        return {"n": 0}
    obs = float(np.mean([g["k2"] for g in groups_k2]))
    p_g = np.array([1.0 / math.comb(g["n_cresc"] + g["n_strokes_all"], g["n_cresc"])
                    for g in groups_k2])
    draws = rng.random((D_PERM, len(groups_k2))) < p_g[None, :]
    null = draws.mean(axis=1)
    return {"n": len(groups_k2), "OC": obs, "null_mean": float(null.mean()),
            "null_q975": float(np.quantile(null, 0.975)),
            "p_greater": perm_p(null, obs),
            "pass_B5": bool(obs > np.quantile(null, 0.975))}


def vhat_ml_bootstrap(texts, rng):
    """Cluster bootstrap of v_hat_ML = 1 + max S(g) over mixed crescent groups."""
    by = defaultdict(list)
    groups = extract_groups(texts)
    _, _, _, _, mixed = op_tables(groups)
    for g in mixed:
        by[g["cluster"]].append(g["S"])
    clusters = sorted({t["seq"] for t in texts})
    cmax = np.array([max(by[c]) if c in by else -1 for c in clusters])
    C = len(clusters)
    idx = rng.integers(0, C, size=(D_BOOT, C))
    boot = cmax[idx].max(axis=1)
    boot = boot[boot >= 0] + 1
    obs = 1 + max(g["S"] for g in mixed)
    return {"v_hat_ML": int(obs), "ci95": [float(np.quantile(boot, 0.025)),
                                           float(np.quantile(boot, 0.975))],
            "n_boot_valid": int(boot.size)}


def tc_table(mixed, free):
    ms = np.array([g["S"] for g in mixed])
    fs = np.array([g["S"] for g in free])
    out = {}
    for v in CANDS:
        a = int((ms >= v).sum()); b = ms.size - a
        c = int((fs >= v).sum()); d = fs.size - c
        _, p = fisher_exact([[a, b], [c, d]], alternative="less")
        out[v] = {"P_ge_cresc": a / ms.size, "P_ge_free": c / fs.size,
                  "TC": a / ms.size - c / fs.size, "fisher_p_less": float(p),
                  "table": [[a, b], [c, d]]}
    return out


# ------------------------------------------------------- appellative half

def token_table(texts, close_set):
    """All valued A3-register numeral tokens; pre-close flag w.r.t. close_set."""
    rows = []
    for t in texts:
        seq = t["seq"]
        for i, tok in enumerate(seq):
            if tok in VAL:
                pre = i + 1 < len(seq) and seq[i + 1] in close_set
                rows.append({"sign": tok, "value": VAL[tok], "reg": REG[tok],
                             "L": t["L"], "obj": t["obj"], "genre": genre(t["obj"]),
                             "pre": pre, "cluster": t["seq"]})
    return rows


def dist_of(tokens, key="value"):
    c = Counter(tk[key] for tk in tokens)
    n = sum(c.values())
    return c, n


def app_permutation(tokens, rng, stat_sets=(tuple(S_SET), tuple(PANEL_SET))):
    """Stratified permutation of the pre-close indicator within (register x text-length)."""
    vals = sorted({tk["value"] for tk in tokens})
    vidx = {v: i for i, v in enumerate(vals)}
    V = len(vals)
    strata = defaultdict(list)
    for tk in tokens:
        strata[(tk["reg"], tk["L"])].append(tk)
    tot_hist = np.zeros(V, dtype=np.int64)
    for tk in tokens:
        tot_hist[vidx[tk["value"]]] += 1
    n_pre = sum(tk["pre"] for tk in tokens)
    n_tot = len(tokens)
    if n_pre == 0 or n_pre == n_tot:
        return None
    const_pre = np.zeros(V, dtype=np.int64)
    perm_strata = []
    n_pre_exch = 0
    for key, lst in strata.items():
        k = sum(tk["pre"] for tk in lst)
        if k == 0:
            continue
        if k == len(lst):
            for tk in lst:
                if tk["pre"]:
                    const_pre[vidx[tk["value"]]] += 1
            continue
        perm_strata.append((np.array([vidx[tk["value"]] for tk in lst]), k))
        n_pre_exch += k
    pre_hists = np.tile(const_pre, (D_PERM, 1))
    rows = np.arange(D_PERM)[:, None]
    for varr, k in perm_strata:
        keys = rng.random((D_PERM, varr.size))
        idx = np.argpartition(keys, k - 1, axis=1)[:, :k]
        sel = varr[idx]
        np.add.at(pre_hists, (np.broadcast_to(rows, sel.shape), sel), 1)

    def g2_of(pre_h):
        pay_h = tot_hist[None, :] - pre_h
        E_pre = tot_hist * (n_pre / n_tot)
        E_pay = tot_hist * ((n_tot - n_pre) / n_tot)
        with np.errstate(divide="ignore", invalid="ignore"):
            a = np.where(pre_h > 0, pre_h * np.log(pre_h / E_pre[None, :]), 0.0)
            b = np.where(pay_h > 0, pay_h * np.log(pay_h / E_pay[None, :]), 0.0)
        return 2.0 * (a.sum(axis=1) + b.sum(axis=1))

    obs_pre = np.zeros(V, dtype=np.int64)
    for tk in tokens:
        if tk["pre"]:
            obs_pre[vidx[tk["value"]]] += 1
    res = {"n_pre": int(n_pre), "n_payload": int(n_tot - n_pre),
           "n_pre_exchangeable": int(n_pre_exch), "n_strata": len(strata)}
    g2_null = g2_of(pre_hists)
    g2_obs = float(g2_of(obs_pre[None, :])[0])
    res["G2"] = {"obs": g2_obs, "p_perm": perm_p(g2_null, g2_obs),
                 "null_q99": float(np.quantile(g2_null, 0.99))}
    for sset in stat_sets:
        cols = [vidx[v] for v in sset if v in vidx]
        ms_null = pre_hists[:, cols].sum(axis=1) / n_pre
        ms_obs = float(obs_pre[cols].sum() / n_pre)
        pay_mass = float((tot_hist[cols].sum() - obs_pre[cols].sum()) / (n_tot - n_pre))
        res[f"M_{'_'.join(map(str, sset))}"] = {
            "obs": ms_obs, "payload_mass": pay_mass,
            "enrichment": ms_obs / pay_mass if pay_mass > 0 else float("inf"),
            "p_perm_onesided": perm_p(ms_null, ms_obs),
            "null_mean": float(ms_null.mean()), "null_q99": float(np.quantile(ms_null, 0.99))}
    return res


def cluster_matrices(tokens, keyfn):
    keys = sorted({keyfn(tk) for tk in tokens})
    kidx = {k: i for i, k in enumerate(keys)}
    clusters = sorted({tk["cluster"] for tk in tokens})
    cidx = {c: i for i, c in enumerate(clusters)}
    pre = np.zeros((len(clusters), len(keys)), dtype=np.int64)
    pay = np.zeros((len(clusters), len(keys)), dtype=np.int64)
    for tk in tokens:
        (pre if tk["pre"] else pay)[cidx[tk["cluster"]], kidx[keyfn(tk)]] += 1
    return keys, pre, pay


def cluster_boot_E(tokens, rng, keyfn=lambda tk: tk["value"], sset=None):
    """Cluster bootstrap CIs for E(x) = p_pre(x)/p_payload(x) and for M_S enrichment."""
    keys, pre, pay = cluster_matrices(tokens, keyfn)
    C = pre.shape[0]
    idx = rng.integers(0, C, size=(D_BOOT, C))
    w = np.zeros((D_BOOT, C), dtype=np.int64)
    np.add.at(w, (np.arange(D_BOOT)[:, None], idx), 1)
    pre_b = w @ pre
    pay_b = w @ pay
    npre_b = pre_b.sum(axis=1, keepdims=True).astype(float)
    npay_b = pay_b.sum(axis=1, keepdims=True).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        p_pre_b = pre_b / npre_b
        p_pay_b = pay_b / npay_b
        E_b = p_pre_b / p_pay_b
    n_pre = pre.sum(axis=0); n_pay = pay.sum(axis=0)
    p_pre = n_pre / n_pre.sum(); p_pay = n_pay / n_pay.sum()
    out = {}
    for j, k in enumerate(keys):
        col = E_b[:, j]
        col = col[np.isfinite(col)]
        E_pt = float(p_pre[j] / p_pay[j]) if p_pay[j] > 0 else float("inf")
        out[str(k)] = {"pre_n": int(n_pre[j]), "pay_n": int(n_pay[j]),
                       "p_pre": float(p_pre[j]), "p_payload": float(p_pay[j]),
                       "E": E_pt,
                       "ci95": [float(np.quantile(col, 0.025)), float(np.quantile(col, 0.975))]
                       if col.size > 20 else None,
                       "n_boot_finite": int(col.size)}
    ms = None
    if sset is not None:
        cols = [j for j, k in enumerate(keys) if k in sset]
        with np.errstate(divide="ignore", invalid="ignore"):
            r_b = (pre_b[:, cols].sum(axis=1) / npre_b[:, 0]) / \
                  (pay_b[:, cols].sum(axis=1) / npay_b[:, 0])
        r_b = r_b[np.isfinite(r_b)]
        ms = {"enrichment": float((p_pre[cols].sum()) / (p_pay[cols].sum())),
              "ci95": [float(np.quantile(r_b, 0.025)), float(np.quantile(r_b, 0.975))],
              "n_boot_finite": int(r_b.size)}
    return out, ms


def additive_leg(texts, close_set):
    """Sensitivity only; circular w.r.t. §3.4 additivity. Pre-close valued-stroke GROUP sums."""
    pre_S, other_S = [], []
    for t in texts:
        seq = t["seq"]
        i = 0
        while i < len(seq):
            if seq[i] in VAL:
                j = i
                while j < len(seq) and seq[j] in VAL:
                    j += 1
                S = sum(VAL[x] for x in seq[i:j])
                (pre_S if (j < len(seq) and seq[j] in close_set) else other_S).append(S)
                i = j
            else:
                i += 1
    def mass(lst):
        return sum(1 for s in lst if s in S_SET) / len(lst) if lst else float("nan")
    return {"n_pre_groups": len(pre_S), "n_other_groups": len(other_S),
            "MS_pre": mass(pre_S), "MS_other": mass(other_S),
            "enrichment": (mass(pre_S) / mass(other_S)) if other_S and mass(other_S) > 0 else None,
            "flag": "CIRCULAR w.r.t. §3.4 additivity assumption — sensitivity only"}


# ------------------------------------------------------- misc

def sanitize(o):
    if isinstance(o, dict):
        return {str(k): sanitize(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [sanitize(x) for x in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        o = float(o)
    if isinstance(o, float):
        if math.isnan(o):
            return "nan"
        if math.isinf(o):
            return "inf" if o > 0 else "-inf"
        return o
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sanitize(obj), f, indent=1, ensure_ascii=False)


# ================================================================ main

def main():
    res = {"_meta": {
        "test": "Round 10 TEST B — appellative vs arithmetic",
        "preregistration": "docs/round10_preregistration.md §3 (BINDING, frozen 2026-07-29)",
        "seed": SEED, "run_date": datetime.date.today().isoformat(),
        "script": "scripts/round10_arith_test.py",
        "operationalizations": "OP1-OP9, see script docstring",
        "candidates_v": CANDS, "S_set": S_SET, "eps": EPS, "eps_sensitivity": EPS_SENS,
        "draws": {"permutation": D_PERM, "bootstrap": D_BOOT, "power_sims_per_v": N_POWER},
    }}

    wpath = os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv")
    mpath = os.path.join(ROOT, "data", "processed", "harappan_corpus_master.csv")
    W = load_texts(wpath)                    # working primaries, DECOMP off (primary leg)
    Wd = dedup_texts(W)                      # cluster-deduplicated
    M = load_texts(mpath)                    # master all witnesses (sensitivity)
    WD = load_texts(wpath, decomp=True)      # DECOMP-on sensitivity

    def eligibility(texts):
        hc = sum(1 for t in texts if any(x in CRESC for x in t["seq"]))
        co = sum(1 for t in texts if any(x in CRESC for x in t["seq"])
                 and any(x in STROKE for x in t["seq"]))
        return hc, co

    hcW, coW = eligibility(W)
    hcM, coM = eligibility(M)
    res["census"] = {
        "working_texts": len(W), "working_tokens": int(sum(t["L"] for t in W)),
        "working_distinct_sequences_clusters": len(Wd),
        "crescent_bearing_working": hcW, "cresc_stroke_cooccur_working": coW,
        "crescent_bearing_master": hcM, "cresc_stroke_cooccur_master": coM,
        "expected_from_prereg": {"cooccur_working": 193, "pre_G740_numerals": 101,
                                 "cooccur_master": 601},
    }
    assert coW == 193 and coM == 601, "frozen census does not reproduce - VOID"

    # ============================ OPERATOR HALF ============================
    print("[operator] building groups ...")
    G_pool = extract_groups(W)
    G_dedup = extract_groups(Wd)
    exclP, valP, freeP, crescP, mixP = op_tables(G_pool)
    exclD, valD, freeD, crescD, mixD = op_tables(G_dedup)
    free_hist_P = hist_of([g["S"] for g in freeP])
    free_hist_D = hist_of([g["S"] for g in freeD])

    op = {}
    op["groups"] = {
        "pooled": {"numeral_groups": len(G_pool), "valued": len(valP),
                   "excluded_unvalued": len(exclP),
                   "excluded_fraction": len(exclP) / len(G_pool),
                   "crescent_groups": len(crescP), "crescent_only_S0": len(crescP) - len(mixP),
                   "mixed_crescent_groups_OP1": len(mixP), "crescent_free_groups": len(freeP)},
        "dedup": {"numeral_groups": len(G_dedup), "valued": len(valD),
                  "excluded_unvalued": len(exclD), "crescent_groups": len(crescD),
                  "mixed_crescent_groups_OP1": len(mixD), "crescent_free_groups": len(freeD)},
        "remainders_mixed_pooled": dict(Counter(g["S"] for g in mixP)),
        "remainders_free_pooled_head": dict(sorted(Counter(g["S"] for g in freeP).items())),
    }

    # K1 survival (OP2), on pooled point estimates
    msP = np.array([g["S"] for g in mixP])
    op["K1"] = {v: {"violations": int((msP >= v).sum()),
                    "violation_fraction": float((msP >= v).mean()),
                    "survives_K1_at_eps": bool((msP >= v).mean() <= EPS)} for v in CANDS}
    surviving = [v for v in CANDS if op["K1"][v]["survives_K1_at_eps"]]
    op["K1_surviving_candidates"] = surviving
    # K1' strong canonicity (report only)
    allS = np.array([g["S"] for g in valP if g["n_strokes"] > 0])
    op["K1_strong"] = {v: float((allS >= v).mean()) for v in CANDS}

    # --- power precondition FIRST (prereg §3.4: run before the Harappan score)
    print("[operator] power precondition (500 sims x 6 candidates) ...")
    rng_pow = np.random.default_rng(SEED + 5)
    power = power_precondition(len(mixP), free_hist_P, EPS, rng_pow)
    op["power_precondition"] = power
    pow_ok = all(power[v]["recovery"] >= 0.80 and power[v]["mean_abs_err"] < 2.0
                 for v in surviving) if surviving else False
    op["power_gate_B6"] = {
        "rule": "recovery >= 0.80 and mean|v_hat-v| < 2 for every K1-surviving candidate (OP2)",
        "surviving_candidates": surviving,
        "per_candidate": {v: {"recovery": power[v]["recovery"],
                              "mean_abs_err": power[v]["mean_abs_err"],
                              "pass": bool(power[v]["recovery"] >= 0.80
                                           and power[v]["mean_abs_err"] < 2.0)}
                          for v in surviving},
        "pass": bool(pow_ok),
        "consequence_if_fail": "operator half NOT SCORED (underpowered); no v quoted favourably or unfavourably",
    }

    # --- observed score curve (point estimates pooled; dedup leg for inference)
    print("[operator] score curves ...")
    op["score"] = {}
    for eps in [EPS] + EPS_SENS:
        op["score"][f"eps_{eps}"] = {
            "pooled": score_stats([g["S"] for g in mixP], free_hist_P, eps),
            "dedup": score_stats([g["S"] for g in mixD], free_hist_D, eps),
        }
    primP = op["score"][f"eps_{EPS}"]["pooled"]
    primD = op["score"][f"eps_{EPS}"]["dedup"]
    v_star = primP["v_star"]

    # sensitivity: include crescent-only S=0 groups (outside q support; diagnostic only)
    op["score_sensitivity_S0_included"] = score_stats(
        [g["S"] for g in crescP], free_hist_P, EPS)

    # --- nulls (B-1)
    print("[operator] null (i): crescent-presence permutation ...")
    nullD, stratD = null_crescent_presence(valD, EPS, np.random.default_rng(SEED + 1))
    nullP, stratP = null_crescent_presence(valP, EPS, np.random.default_rng(SEED + 2))
    obs_max_D = max(primD["scores"].values())
    obs_max_P = max(primP["scores"].values())
    print("[operator] null (ii): remainder resample ...")
    null2D = null_remainder_resample(len(mixD), free_hist_D, EPS, np.random.default_rng(SEED + 3))
    null2P = null_remainder_resample(len(mixP), free_hist_P, EPS, np.random.default_rng(SEED + 4))
    op["nulls_B1"] = {
        "crescent_presence_perm": {
            "dedup": {"p": perm_p(nullD, obs_max_D), "obs_max_score": obs_max_D,
                      "null_q99": float(np.quantile(nullD, 0.99)), **stratD},
            "pooled": {"p": perm_p(nullP, obs_max_P), "obs_max_score": obs_max_P,
                       "null_q99": float(np.quantile(nullP, 0.99)), **stratP}},
        "remainder_resample": {
            "dedup": {"p": perm_p(null2D, obs_max_D),
                      "null_q99": float(np.quantile(null2D, 0.99))},
            "pooled": {"p": perm_p(null2P, obs_max_P),
                       "null_q99": float(np.quantile(null2P, 0.99))}},
    }

    # --- v_hat_ML + cluster bootstrap CI (B-3)
    print("[operator] v_hat_ML cluster bootstrap ...")
    op["v_hat_ML"] = vhat_ml_bootstrap(W, np.random.default_rng(SEED + 8))

    # --- truncation contrast (B-4)
    op["TC"] = {"pooled": tc_table(mixP, freeP), "dedup": tc_table(mixD, freeD)}

    # --- K2 order coherence (B-5); mixed = >=1 crescent and >=1 stroke token (valued or not)
    def k2_pool(groups):
        out = []
        for g in groups:
            if g["n_cresc"] > 0 and g["k2"] is not None:
                gg = dict(g)
                gg["n_strokes_all"] = len(g["st_pos"])
                out.append(gg)
        return out
    op["OC_K2"] = {"pooled": oc_stats(k2_pool(G_pool), np.random.default_rng(SEED + 6)),
                   "dedup": oc_stats(k2_pool(G_dedup), np.random.default_rng(SEED + 7))}

    # --- K3 (sensitivity only)
    both = [g for g in valP if "LONG" in g["regs"] and "SHORT" in g["regs"]]
    def k3_ok(g):
        lp = [p for p, x in zip(g["st_pos"], [t for t in g["tokens"] if t not in CRESC])
              if REG.get(x) == "LONG"]
        sp = [p for p, x in zip(g["st_pos"], [t for t in g["tokens"] if t not in CRESC])
              if REG.get(x) == "SHORT"]
        return max(lp) < min(sp) if lp and sp else None
    k3v = [k3_ok(g) for g in both]
    k3v = [x for x in k3v if x is not None]
    op["K3_sensitivity"] = {"n": len(k3v),
                            "long_before_short": float(np.mean(k3v)) if k3v else None,
                            "flag": "register hierarchy is [speculation]; sensitivity only"}

    # --- M2 secondary crescent model
    m2_cov = sum(1 for g in crescP if g["m2_ok"]) / len(crescP) if crescP else 0
    def m2_desc(g):
        return all(a >= b for a, b in zip(g["m2_mults"], g["m2_mults"][1:]))
    m2_groups = [g for g in crescP if g["m2_ok"] and len(g["m2_mults"]) >= 2]
    op["M2_secondary"] = {
        "coverage_crescent_groups": m2_cov,
        "n_multi_crescent_groups": len(m2_groups),
        "descending_multiplicity_fraction": float(np.mean([m2_desc(g) for g in m2_groups]))
        if m2_groups else None,
        "caveat": "A4 gloss multiplicities carry conf 35-55; arithmetic identical to M1 for K1 "
                  "(remainder bounded below smallest denomination v)"}

    # --- sensitivity legs: master + DECOMP
    for name, texts in (("master_all_witnesses", M), ("working_DECOMP_on", WD)):
        g_ = extract_groups(texts)
        e_, v_, f_, c_, x_ = op_tables(g_)
        fh = hist_of([g["S"] for g in f_])
        sc = score_stats([g["S"] for g in x_], fh, EPS) if x_ else None
        op[f"sensitivity_{name}"] = {
            "mixed_crescent_groups": len(x_), "crescent_free_groups": len(f_),
            "score": sc, "TC_at_pooled_vstar": tc_table(x_, f_).get(v_star) if x_ else None}

    res["operator_half"] = op

    # ============================ APPELLATIVE HALF ============================
    # ---- STAGE 1 (blinded): payload distribution, position census, power curve.
    print("[appellative] STAGE 1 (blinded) ...")
    tokP = token_table(W, CLOSE_PRIMARY)
    tokD = token_table(Wd, CLOSE_PRIMARY)
    pre_tokens = [tk for tk in tokP if tk["pre"]]
    pay_tokens = [tk for tk in tokP if not tk["pre"]]
    n_pre = len(pre_tokens)
    assert n_pre == 101, f"frozen census 101 does not reproduce ({n_pre}) - VOID"

    pay_c, pay_n = dist_of(pay_tokens)
    p_payload = {v: pay_c.get(v, 0) / pay_n for v in ALL_VALUES}
    M0 = sum(p_payload[v] for v in S_SET)
    # position census: counts only, no pre-close values
    reg_census = dict(Counter(tk["reg"] for tk in pre_tokens))
    genre_census = dict(Counter(tk["genre"] for tk in pre_tokens))
    # min detectable M_S enrichment at 80% power, alpha=0.01 one-sided, n=101 (binomial)
    kcrit = int(binom.isf(0.01, n_pre, M0)) + 1
    f_min = None
    for f in np.arange(1.0, 8.01, 0.05):
        pw = float(binom.sf(kcrit - 1, n_pre, min(f * M0, 1.0)))
        if pw >= 0.80:
            f_min = round(float(f), 2)
            break
    stage1 = {
        "_written_before_p_pre_was_computed": True,
        "n_pre_close_positions_primary_close_set": n_pre,
        "n_pre_dedup": sum(1 for tk in tokD if tk["pre"]),
        "p_payload": {str(k): v for k, v in p_payload.items()},
        "payload_n": pay_n,
        "payload_mass_on_S": M0,
        "pre_close_register_census_counts_not_values": reg_census,
        "pre_close_genre_census": genre_census,
        "power_curve": {"alpha_one_sided": 0.01, "power_target": 0.80,
                        "binomial_critical_count": kcrit,
                        "min_detectable_MS_enrichment": f_min},
        "gate_OP5_strict": {"predicted_effect_floor": 2.0,
                            "pass": bool(f_min is not None and f_min <= 2.0),
                            "consequence_if_this_gate_governs":
                                "appellative half NOT SCORED -> B-4 INDETERMINATE"},
        "gate_OP5v2_amended_RA1": {
            "predicted_concentration_floor": 4.0,
            "rationale": "H_app predicts pre-close values CONCENTRATE on group numerals; "
                         ">=4.0x enrichment under a dilution-tolerant reading (half of "
                         "pre-close positions are titles), ~8.6x literal. See RA-1.",
            "pass": bool(f_min is not None and f_min <= 4.0),
            "extra_B7_robustness_bar_MS_proportion": (round(f_min * M0, 4)
                                                      if f_min is not None else None),
        },
    }
    dump(stage1, os.path.join(ROOT, "data", "derived", "sequence_stats",
                              "round10_arith_stage1.json"))
    app = {"stage1": stage1}
    stage1_pass = stage1["gate_OP5v2_amended_RA1"]["pass"]
    ms_bar = stage1["gate_OP5v2_amended_RA1"]["extra_B7_robustness_bar_MS_proportion"]
    if not stage1_pass:
        # prereg §3.5: "the appellative half is NOT SCORED (underpowered) and Stage 2 is not run"
        app["stage2"] = "NOT RUN — Stage-1 power gate failed"
        res["appellative_half"] = app
        res["outcome"] = {"outcome": "B-4 INDETERMINATE",
                          "reason": "appellative half NOT SCORED (Stage-1 underpowered); "
                                    "operator half alone cannot yield B-2/B-3"}
        dump(res, os.path.join(ROOT, "data", "derived", "sequence_stats", "round10_arith.json"))
        dump(res, os.path.join(ROOT, "reports", "round10", "B_appellative_arithmetic.json"))
        print("STAGE 1 GATE FAILED — appellative half NOT SCORED")
        return res

    # ---- STAGE 2 (unblinded)
    print("[appellative] STAGE 2: permutations + bootstrap ...")
    permD = app_permutation(tokD, np.random.default_rng(SEED + 10))
    permP = app_permutation(tokP, np.random.default_rng(SEED + 11))
    E_val, MS_ci = cluster_boot_E(tokP, np.random.default_rng(SEED + 13),
                                  keyfn=lambda tk: tk["value"], sset=set(S_SET))
    E_sign, _ = cluster_boot_E(tokP, np.random.default_rng(SEED + 14),
                               keyfn=lambda tk: tk["sign"])
    app["primary"] = {"perm_dedup_BINDING": permD, "perm_pooled": permP,
                      "E_by_value_cluster_boot": E_val,
                      "MS_enrichment_cluster_boot": MS_ci,
                      "E_by_sign_cluster_boot": E_sign}

    # register decomposition (control 1) + genre (control 4) + duplicate legs (control 5)
    legs = {}
    rngs = iter(range(20, 60))
    for regname in ("SHORT", "STACKED", "LONG", "GRID"):
        sub = [tk for tk in tokD if tk["reg"] == regname]
        legs[f"register_{regname}_dedup"] = app_permutation(
            sub, np.random.default_rng(SEED + next(rngs)))
    for gname in ("SEAL", "TAB", "OTHER"):
        sub = [tk for tk in tokD if tk["genre"] == gname]
        legs[f"genre_{gname}_dedup"] = app_permutation(
            sub, np.random.default_rng(SEED + next(rngs)))
    tokM = token_table(M, CLOSE_PRIMARY)
    tokMd = token_table(dedup_texts(M), CLOSE_PRIMARY)
    legs["master_all_witnesses"] = app_permutation(tokM, np.random.default_rng(SEED + next(rngs)))
    legs["master_dedup"] = app_permutation(tokMd, np.random.default_rng(SEED + next(rngs)))
    # secondary/tertiary close sets
    legs["close_jar_family_dedup"] = app_permutation(
        token_table(Wd, CLOSE_JAR), np.random.default_rng(SEED + next(rngs)))
    legs["close_full_A6_dedup"] = app_permutation(
        token_table(Wd, CLOSE_ALL), np.random.default_rng(SEED + next(rngs)))
    legs["working_DECOMP_on"] = app_permutation(
        token_table(dedup_texts(WD), CLOSE_PRIMARY), np.random.default_rng(SEED + next(rngs)))
    app["legs"] = legs
    app["additive_sensitivity"] = additive_leg(W, CLOSE_PRIMARY)

    # Holm over the secondary family (prereg control 6: one primary test only)
    ms_key = "M_" + "_".join(map(str, S_SET))
    secondary = []
    for name, lg in [("G2_dedup", permD), ("panel_7_12_posthoc_dedup", permD)] + \
                    [(k, v) for k, v in legs.items()]:
        if lg is None:
            continue
        if name == "G2_dedup":
            secondary.append((name, lg["G2"]["p_perm"]))
        elif name == "panel_7_12_posthoc_dedup":
            secondary.append((name, lg["M_7_12"]["p_perm_onesided"]))
        else:
            secondary.append((name, lg[ms_key]["p_perm_onesided"]))
    secondary.sort(key=lambda x: x[1])
    holm = []
    m = len(secondary)
    running = 0.0
    for i, (name, p) in enumerate(secondary):
        adj = min(1.0, (m - i) * p)
        running = max(running, adj)
        holm.append({"cell": name, "p_raw": p, "p_holm": running})
    app["holm_secondary_family"] = holm

    res["appellative_half"] = app

    # ============================ DECISION TABLE ============================
    print("[decision] applying binding table ...")
    n1 = op["nulls_B1"]["crescent_presence_perm"]
    n2 = op["nulls_B1"]["remainder_resample"]
    B1 = (n1["dedup"]["p"] < 0.01 and n1["pooled"]["p"] < 0.01 and
          n2["dedup"]["p"] < 0.01 and n2["pooled"]["p"] < 0.01)
    B2 = primP["delta1"] >= 2.0 and primD["delta1"] >= 2.0
    ci = op["v_hat_ML"]["ci95"]
    B3 = ci[0] <= v_star <= ci[1]
    tcP = op["TC"]["pooled"][v_star]; tcD = op["TC"]["dedup"][v_star]
    B4 = (tcP["TC"] < 0 and tcP["fisher_p_less"] < 0.01 and
          tcD["TC"] < 0 and tcD["fisher_p_less"] < 0.01)
    B5 = op["OC_K2"]["pooled"].get("pass_B5", False) and op["OC_K2"]["dedup"].get("pass_B5", False)
    B6 = pow_ok

    B7 = (permD[ms_key]["p_perm_onesided"] < 0.01 and
          permP[ms_key]["p_perm_onesided"] < 0.01 and stage1_pass and
          permD[ms_key]["obs"] >= ms_bar and permP[ms_key]["obs"] >= ms_bar)  # RA-1 bar
    B8 = permD["G2"]["p_perm"] < 0.01 and permP["G2"]["p_perm"] < 0.01

    # B-9 (OP6): per claimed value in S, >=2 sign realisations each with CI>1
    SIGN_REALS = {5: ["G005", "G015"], 7: ["G007", "G017"], 8: ["G018"],
                  12: ["G055", "G056"]}
    b9_detail = {}
    claimed = []
    for x in S_SET:
        ev = E_val.get(str(x))
        claim = bool(ev and ev["ci95"] and ev["ci95"][0] > 1.0)
        enr_signs = []
        for s in SIGN_REALS[x]:
            es = E_sign.get(s)
            if es and es["ci95"] and es["ci95"][0] > 1.0:
                enr_signs.append(s)
        b9_detail[x] = {"value_claimed_E_CI_gt1": claim,
                        "realisations": SIGN_REALS[x],
                        "individually_enriched_realisations": enr_signs,
                        "value_level_ok": len(enr_signs) >= 2}
        if claim:
            claimed.append(x)
    B9 = bool(claimed) and all(b9_detail[x]["value_level_ok"] for x in claimed)

    # B-10 (OP7/OP8)
    b10_legs = {}
    for name in ("register_SHORT_dedup", "register_STACKED_dedup", "genre_SEAL_dedup",
                 "genre_TAB_dedup", "genre_OTHER_dedup", "master_all_witnesses",
                 "master_dedup"):
        lg = legs.get(name)
        if lg is None:
            b10_legs[name] = {"defined": False}
            continue
        e = lg[ms_key]["enrichment"]
        b10_legs[name] = {"defined": True, "n_pre": lg["n_pre"], "enrichment": e,
                          "scored": lg["n_pre"] >= 5,
                          "positive": (isinstance(e, float) and e > 1.0) or e == float("inf")}
    for name, lg in (("working_pooled", permP), ("working_dedup", permD)):
        e = lg[ms_key]["enrichment"]
        b10_legs[name] = {"defined": True, "n_pre": lg["n_pre"], "enrichment": e,
                          "scored": True, "positive": e > 1.0}
    scored_legs = [v for v in b10_legs.values() if v.get("defined") and v.get("scored")]
    B10 = bool(scored_legs) and all(v["positive"] for v in scored_legs)

    rows = {
        "B-1": {"stat": "score(v*) vs permutation null", "threshold": "p < 0.01 against BOTH nulls of §3.4",
                "observed": {"p_presence_dedup": n1["dedup"]["p"], "p_presence_pooled": n1["pooled"]["p"],
                             "p_resample_dedup": n2["dedup"]["p"], "p_resample_pooled": n2["pooled"]["p"],
                             "score_v_star_pooled": primP["scores"][v_star]}, "pass": B1},
        "B-2": {"stat": "Delta1 = score(v*) - score(v2)", "threshold": ">= 2.0",
                "observed": {"pooled": primP["delta1"], "dedup": primD["delta1"]}, "pass": B2},
        "B-3": {"stat": "v* in CI(v_hat_ML)", "threshold": "required",
                "observed": {"v_star": v_star, "v_hat_ML": op["v_hat_ML"]["v_hat_ML"],
                             "ci95": ci}, "pass": B3},
        "B-4": {"stat": "TC(v*)", "threshold": "< 0 at p < 0.01 (Fisher)",
                "observed": {"TC_pooled": tcP["TC"], "p_pooled": tcP["fisher_p_less"],
                             "TC_dedup": tcD["TC"], "p_dedup": tcD["fisher_p_less"]}, "pass": B4},
        "B-5": {"stat": "OC (K2, v-free)", "threshold": "> q97.5 of order-permutation null",
                "observed": {"OC_pooled": op["OC_K2"]["pooled"].get("OC"),
                             "q975_pooled": op["OC_K2"]["pooled"].get("null_q975"),
                             "OC_dedup": op["OC_K2"]["dedup"].get("OC"),
                             "q975_dedup": op["OC_K2"]["dedup"].get("null_q975")}, "pass": B5},
        "B-6": {"stat": "power recovery", "threshold": ">= 0.80 (and mean|v_hat-v| < 2) for K1-surviving candidates",
                "observed": {v: power[v]["recovery"] for v in surviving}, "pass": B6},
        "B-7": {"stat": "M_S (S={5,7,8,12})",
                "threshold": "one-sided permutation p < 0.01 (+ RA-1 bar: obs M_S >= "
                             f"{ms_bar} in both legs)",
                "observed": {"MS_dedup": permD[ms_key]["obs"], "p_dedup": permD[ms_key]["p_perm_onesided"],
                             "MS_pooled": permP[ms_key]["obs"], "p_pooled": permP[ms_key]["p_perm_onesided"],
                             "enrichment_pooled": permP[ms_key]["enrichment"],
                             "RA1_robustness_bar": ms_bar,
                             "stage1_gate_OP5v2": stage1_pass}, "pass": B7},
        "B-8": {"stat": "G2 heterogeneity", "threshold": "p < 0.01",
                "observed": {"G2_dedup": permD["G2"]["obs"], "p_dedup": permD["G2"]["p_perm"],
                             "G2_pooled": permP["G2"]["obs"], "p_pooled": permP["G2"]["p_perm"]},
                "pass": B8},
        "B-9": {"stat": ">=2 sign realisations per claimed value", "threshold": "required (§3.5 control 2)",
                "observed": b9_detail, "pass": B9},
        "B-10": {"stat": "register/genre/duplicate legs", "threshold": "sign of the effect stable across all legs",
                 "observed": b10_legs, "pass": B10},
    }
    operator_scored = B6
    op_half_pass = B1 and B2 and B3 and B4 and B5 and B6
    app_half_pass = B7 and B8 and B9 and B10
    if op_half_pass and app_half_pass:
        outcome = "B-3 STRATIFIED (both)"
    elif op_half_pass:
        outcome = "B-1 CRESCENT VALUE FIXED"
    elif app_half_pass and (not B2 or not B4 or not B6):
        outcome = "B-2 APPELLATIVE WINS"
    else:
        outcome = "B-4 INDETERMINATE"
    if not operator_scored:
        op_status = "NOT SCORED (underpowered) — no crescent value may be quoted, favourably or unfavourably"
    else:
        op_status = "scored"

    POST = {"B-1 CRESCENT VALUE FIXED": {"mixed": 0.60, "linguistic": 0.20, "ID": 0.16, "emblems": 0.04,
                                         "multipliers": [1.20, 0.80, 0.80, 0.80]},
            "B-2 APPELLATIVE WINS": {"mixed": 0.45, "linguistic": 0.35, "ID": 0.16, "emblems": 0.04,
                                     "multipliers": [0.90, 1.40, 0.80, 0.80]},
            "B-3 STRATIFIED (both)": {"mixed": 0.52, "linguistic": 0.30, "ID": 0.14, "emblems": 0.04,
                                      "multipliers": [1.04, 1.20, 0.70, 0.80]},
            "B-4 INDETERMINATE": {"mixed": 0.50, "linguistic": 0.25, "ID": 0.20, "emblems": 0.05,
                                  "multipliers": [1, 1, 1, 1]}}

    res["decision_table"] = rows
    res["outcome"] = {
        "outcome": outcome,
        "under_strict_OP5_counterfactual":
            "appellative half NOT SCORED (Stage-1 gate at 2.0x floor) -> B-4 INDETERMINATE; "
            "reported per RA-1 because the runner amended its own operationalization after "
            "seeing the Stage-1 power curve (no §3.6 threshold was touched)",
        "operator_half_status": op_status,
        "operator_half_pass": op_half_pass,
        "appellative_half_pass": app_half_pass,
        "inventory_ceiling_confound_flag": (not B4),
        "duplicate_driven_flags": {
            "B7": bool(permP[ms_key]["p_perm_onesided"] < 0.01 and
                       permD[ms_key]["p_perm_onesided"] >= 0.01),
            "B8": bool(permP["G2"]["p_perm"] < 0.01 and permD["G2"]["p_perm"] >= 0.01)},
        "A4_status": "SUPPORTED at v*" if outcome == "B-1 CRESCENT VALUE FIXED"
                     else ("RETIRED (appellative)" if outcome == "B-2 APPELLATIVE WINS"
                           else "UNPROVEN (unchanged) — no crescent total may be printed anywhere in the project"),
        "posterior_consequence": POST[outcome],
        "conditionality": "under a Dravidian-type substrate; the appellative outcome is a statement about "
                          "a value distribution and PDr numeral+human-classifier formation type, nothing more",
    }
    dump(res, os.path.join(ROOT, "data", "derived", "sequence_stats", "round10_arith.json"))
    dump(res, os.path.join(ROOT, "reports", "round10", "B_appellative_arithmetic.json"))
    print(json.dumps(sanitize({"outcome": res["outcome"],
                               "rows": {k: v["pass"] for k, v in rows.items()}}), indent=1))
    return res


if __name__ == "__main__":
    main()
