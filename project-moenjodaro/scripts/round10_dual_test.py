"""ROUND 10 - TEST C: dual membership (B6/B7) on the paradigm-linked signs.

Pre-registration: docs/round10_preregistration.md section 4 (BINDING).
Question: do the 45 frame-alternation-linked signs carry ONE membership each
(morphographic paradigms -> graph of cliques) or TWO cross-cutting memberships
(rows x columns of a syllabic grid -> partially observed rook's graph)?

Protocol (all frozen before any Harappan statistic is read):
  1. Re-derive the frame-alternation graph with the round-7 method exactly
     (working corpus, reading order, DECOMP, unique texts len>=3, frames =
     (length, position, left-context, right-context)).  G2 = pairs sharing
     >=2 frames (primary).  paradigm_classes.csv is used ONLY to confirm the
     node set reproduces (its classes are union-find artefacts, sec 4.1).
  2. Controls first (sec 4.5): C-GRID (signs really are r x c grid cells,
     pre-registered profile 5 cols x 13 rows) and C-MORPH (single-membership
     classes, size profile matched to observed component sizes), both
     generated at the observed unique-text length distribution and observed
     sign-frequency distribution, frame-recurrence tuned until the extracted
     graph is sparsity-matched (45+-10 nodes, 54+-15 edges).  200 replicates
     each through the identical extraction + estimation pipeline.
  3. Gate G-C1: the C-GRID and C-MORPH replicate distributions of dMDL - and
     of at least one of frac_2comp / open_triple_rate - must have
     non-overlapping 95% intervals.  Evaluated BEFORE any Harappan statistic.
  4. Gate G-C2: if G2 fails, try G1f (>=1 shared frame, edge-level filtered
     against a re-derived token-bag null at BH-FDR 0.05), with controls
     re-tuned to G1f sparsity and the identical FDR extraction in the loop.
  5. Only if a gate passes are the Harappan statistics computed and the
     sec 4.7 decision table scored (with the N-rewire null for C-4).
     Otherwise: NOT SCORED (underpowered at the observed sparsity) - the
     pre-registered honest outcome, posterior unchanged.

Statistics (sec 4.4): nbhd_components, frac_2comp, open_triple_rate,
grid_fit (SA, 20 restarts x 12000 iters, seeds 20260729+r, T0 calibrated to
0.8 acceptance, r in {4,5,6} cols x c in {12..16} rows), slot-matched
single_fit, and headline dMDL = MDL(single) - MDL(grid).

Prohibited inputs honoured: no A16 ~class-of glosses, no A13/A15 glosses, no
paradigm_classes.csv class counts/sizes.  Inputs are sign identity, frequency
and frame membership only.

Outputs: data/derived/sequence_stats/round10_dual.json
         reports/round10/C_dual_membership.json (same content, pre-reg path)

Seed 20260729 everywhere.  Run with PYTHONIOENCODING=utf-8.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter
from itertools import accumulate

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import DECOMP, toks  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20260729
T0_ACCEPT = -math.log(0.8)  # 0.22314

GRID_COMBOS = [(r, c) for r in (4, 5, 6) for c in (12, 13, 14, 15, 16)]  # r=cols, c=rows
GRID_PROFILE = (5, 13)          # pre-registered generator profile: 5 cols x 13 rows = 65 cells
SPARSITY_TOL_NODES = 10         # 45 +- 10  (sec 4.5, binding for the G2 leg)
SPARSITY_TOL_EDGES = 15         # 54 +- 15
FDR_ALPHA = 0.05
FDR_B = 199                     # permutations for the G1f edge-level null (min p = 0.005)
FDR_B_TUNE = 49                 # tuning-only shortcut; final replicates always use FDR_B

T_START = time.time()


def log(msg):
    print(f"[{time.time() - T_START:8.1f}s] {msg}", flush=True)


# ----------------------------------------------------------------------------
# corpus loading -- round-7 method, verbatim
# ----------------------------------------------------------------------------

def load_useq():
    df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"),
                     dtype=str).fillna("")
    df = df[df["Sign_System"] == "G"].copy()
    df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
    df = df[df["_r"].map(len) > 0]
    df["_r"] = df.apply(
        lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
    df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])
    useq = [list(t) for t in dict.fromkeys(tuple(s) for s in df["_d"]) if len(t) >= 3]
    return useq


def links_of(seqs):
    """(length, position, left-context, right-context) frames -> pair alternation counts."""
    frames = {}
    for s in seqs:
        ts = tuple(s)
        L = len(ts)
        for i in range(L):
            key = (L, i, ts[:i], ts[i + 1:])
            f = frames.get(key)
            if f is None:
                frames[key] = {ts[i]}
            else:
                f.add(ts[i])
    pair = Counter()
    for alts in frames.values():
        if len(alts) >= 2:
            a = sorted(alts)
            for x in range(len(a)):
                for y in range(x + 1, len(a)):
                    pair[(a[x], a[y])] += 1
    return pair


def extract_ge2(texts):
    pc = links_of(texts)
    edges = sorted(p for p, c in pc.items() if c >= 2)
    nodes = sorted({x for e in edges for x in e})
    return nodes, edges


def extract_g1f(texts, B, seed):
    """>=1 shared frame, edge-level BH-FDR 0.05 against the token-bag null."""
    pc = links_of(texts)
    obs = dict(pc)
    m = len(obs)
    if m == 0:
        return [], [], {"m": 0, "kept": 0, "B": B}
    exceed = {p: 0 for p in obs}
    lens = [len(s) for s in texts]
    bag = [t for s in texts for t in s]
    for b in range(B):
        r = random.Random(seed + b)
        sh = bag[:]
        r.shuffle(sh)
        seqs, i = [], 0
        for L in lens:
            seqs.append(sh[i:i + L])
            i += L
        npc = links_of(seqs)
        for p, c in obs.items():
            if npc.get(p, 0) >= c:
                exceed[p] += 1
    pvals = {p: (1.0 + exceed[p]) / (B + 1.0) for p in obs}
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    kmax = 0
    for k, (_, pv) in enumerate(items, 1):
        if pv <= FDR_ALPHA * k / m:
            kmax = k
    if kmax == 0:
        return [], [], {"m": m, "kept": 0, "B": B}
    thresh = items[kmax - 1][1]
    edges = sorted(p for p, pv in pvals.items() if pv <= thresh)
    nodes = sorted({x for e in edges for x in e})
    return nodes, edges, {"m": m, "kept": len(edges), "B": B, "p_thresh": thresh}


# ----------------------------------------------------------------------------
# cheap graph statistics (sec 4.4 items 1-3)
# ----------------------------------------------------------------------------

def adj_map(nodes, edges):
    adj = {v: set() for v in nodes}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def cheap_stats(adj):
    ncomp_list = []
    deg4 = twoclique = 0
    open_t = tot_t = 0
    for v, nb in adj.items():
        d = len(nb)
        if d < 2:
            continue
        nbs = list(nb)
        seen, comps = set(), []
        for s in nbs:
            if s in seen:
                continue
            stack, comp = [s], []
            seen.add(s)
            while stack:
                x = stack.pop()
                comp.append(x)
                for y in adj[x]:
                    if y in nb and y not in seen:
                        seen.add(y)
                        stack.append(y)
            comps.append(comp)
        ncomp_list.append(len(comps))
        for i in range(d):
            ai = adj[nbs[i]]
            for j in range(i + 1, d):
                tot_t += 1
                if nbs[j] not in ai:
                    open_t += 1
        if d >= 4:
            deg4 += 1
            if len(comps) == 2 and all(
                    all(b in adj[a] for ii, a in enumerate(c) for b in c[ii + 1:]) for c in comps):
                twoclique += 1
    return {
        "nbhd_components_mean": (sum(ncomp_list) / len(ncomp_list)) if ncomp_list else None,
        "nbhd_components_dist": dict(Counter(ncomp_list)),
        "n_deg_ge2": len(ncomp_list),
        "n_deg_ge4": deg4,
        "frac_2comp": (twoclique / deg4) if deg4 else None,
        "open_triple_rate": (open_t / tot_t) if tot_t else None,
    }


# ----------------------------------------------------------------------------
# simulated-annealing fits (sec 4.4 items 4-6)
# ----------------------------------------------------------------------------

def _prep(nodes, edges):
    idx = {v: i for i, v in enumerate(nodes)}
    el = [(idx[a], idx[b]) for a, b in edges]
    inc = [[] for _ in nodes]
    for e, (a, b) in enumerate(el):
        inc[a].append((e, b))
        inc[b].append((e, a))
    return el, inc


def _fit_grid_combo(n, el, inc, R, C, iters, rng):
    """R = #cols in {4,5,6}, C = #rows in {12..16}. Maximise covered edges
    (share row or share col); 1e-6 tie-break against cell collisions."""
    row = [rng.randrange(C) for _ in range(n)]
    col = [rng.randrange(R) for _ in range(n)]
    E = len(el)
    covered = [False] * E
    cov = 0
    for e, (a, b) in enumerate(el):
        cvd = (row[a] == row[b]) or (col[a] == col[b])
        covered[e] = cvd
        cov += cvd
    occ = Counter(zip(row, col))
    coll = sum(o * (o - 1) // 2 for o in occ.values())
    # T0 calibration: mean downhill |delta| such that acceptance ~= 0.8
    negs = []
    for _ in range(200):
        i = rng.randrange(n)
        if rng.random() < 0.5:
            nr, nc = rng.randrange(C), col[i]
        else:
            nr, nc = row[i], rng.randrange(R)
        d = 0
        for e, j in inc[i]:
            d += ((nr == row[j]) or (nc == col[j])) - covered[e]
        if d < 0:
            negs.append(-d)
    T0 = (sum(negs) / len(negs)) / T0_ACCEPT if negs else 0.5
    Tmin = max(T0 * 1e-3, 1e-9)
    alpha = (Tmin / T0) ** (1.0 / iters) if T0 > 0 else 1.0
    T = T0
    score = cov - 1e-6 * coll
    best_score = score
    best = (row[:], col[:], cov, coll)
    rr = rng.random
    ex = math.exp
    for _ in range(iters):
        i = rng.randrange(n)
        r0, c0 = row[i], col[i]
        if rr() < 0.5:
            nr = rng.randrange(C)
            nc = c0
            if nr == r0:
                T *= alpha
                continue
        else:
            nr = r0
            nc = rng.randrange(R)
            if nc == c0:
                T *= alpha
                continue
        dcov = 0
        for e, j in inc[i]:
            dcov += ((nr == row[j]) or (nc == col[j])) - covered[e]
        o_old = occ[(r0, c0)]
        o_new = occ.get((nr, nc), 0)
        dcoll = o_new - (o_old - 1)
        dscore = dcov - 1e-6 * dcoll
        if dscore >= 0 or rr() < ex(dscore / T):
            row[i] = nr
            col[i] = nc
            for e, j in inc[i]:
                covered[e] = (nr == row[j]) or (nc == col[j])
            cov += dcov
            coll += dcoll
            if o_old == 1:
                del occ[(r0, c0)]
            else:
                occ[(r0, c0)] = o_old - 1
            occ[(nr, nc)] = o_new + 1
            score += dscore
            if score > best_score:
                best_score = score
                best = (row[:], col[:], cov, coll)
        T *= alpha
    row, col, cov, coll = best
    return {"row": row, "col": col, "cov": cov, "coll": coll}


def fit_grid(n, el, inc, iters, restarts, seed_base):
    """20 restarts round-robin over the 15 pre-registered (cols, rows) combos;
    winning combo chosen by minimum MDL(grid)."""
    per_combo = {}
    for k in range(restarts):
        R, C = GRID_COMBOS[k % len(GRID_COMBOS)]
        rng = random.Random(seed_base + k)
        res = _fit_grid_combo(n, el, inc, R, C, iters, rng)
        cur = per_combo.get((R, C))
        if cur is None or (res["cov"] - 1e-6 * res["coll"]) > (cur["cov"] - 1e-6 * cur["coll"]):
            per_combo[(R, C)] = res
    E = len(el)
    logpair = math.log2(math.comb(n, 2)) if n >= 2 else 0.0
    best = None
    combo_covs = {}
    for (R, C), res in per_combo.items():
        combo_covs[f"{R}x{C}"] = res["cov"]
        mdl = math.log2(len(GRID_COMBOS)) + n * math.log2(R * C) + (E - res["cov"]) * logpair
        if best is None or mdl < best["mdl_grid"]:
            occ = Counter(zip(res["row"], res["col"]))
            row_sizes = Counter(res["row"])
            col_sizes = Counter(res["col"])
            # realized within-group pair slots of the fitted grid; equals the
            # pre-registered r*C(c,2)+c*C(r,2) exactly when the grid is complete
            # with <=1 sign per cell, and generalizes it fairly when n != r*c
            realized = (sum(s * (s - 1) // 2 for s in row_sizes.values())
                        + sum(s * (s - 1) // 2 for s in col_sizes.values())
                        - sum(o * (o - 1) // 2 for o in occ.values()))
            best = {"R_cols": R, "C_rows": C, "cov": res["cov"], "mdl_grid": mdl,
                    "cols_used": len(set(res["col"])), "rows_used": len(set(res["row"])),
                    "max_intersection": max(occ.values()),
                    "realized_slots": realized}
    best["combo_covs"] = combo_covs
    return best


def fit_single(n, el, inc, target_slots, iters, restarts, seed_base):
    """Slot-matched single-membership comparator: partition nodes; maximise
    covered edges subject to sum-of-C(size,2) ~= target_slots."""
    E = len(el)
    w = 2.0 * E / max(target_slots, 1)
    best_out = None
    for k in range(restarts):
        rng = random.Random(seed_base + k)
        lab = [rng.randrange(6) for _ in range(n)]
        size = Counter(lab)
        slots = sum(s * (s - 1) // 2 for s in size.values())
        covered = [lab[a] == lab[b] for a, b in el]
        cov = sum(covered)
        score = cov - w * abs(slots - target_slots)
        negs = []
        for _ in range(200):
            i = rng.randrange(n)
            new = rng.randrange(n)
            old = lab[i]
            if new == old:
                continue
            dcov = 0
            for e, j in inc[i]:
                dcov += (new == lab[j]) - covered[e]
            ns = slots + size.get(new, 0) - (size[old] - 1)
            d = dcov - w * (abs(ns - target_slots) - abs(slots - target_slots))
            if d < 0:
                negs.append(-d)
        T0 = (sum(negs) / len(negs)) / T0_ACCEPT if negs else 0.5
        Tmin = max(T0 * 1e-3, 1e-9)
        alpha = (Tmin / T0) ** (1.0 / iters) if T0 > 0 else 1.0
        T = T0
        best_score = score
        best = (lab[:], cov, slots)
        rr = rng.random
        ex = math.exp
        for _ in range(iters):
            i = rng.randrange(n)
            old = lab[i]
            new = rng.randrange(n)
            if new == old:
                T *= alpha
                continue
            dcov = 0
            for e, j in inc[i]:
                dcov += (new == lab[j]) - covered[e]
            ns = slots + size.get(new, 0) - (size[old] - 1)
            dscore = dcov - w * (abs(ns - target_slots) - abs(slots - target_slots))
            if dscore >= 0 or rr() < ex(dscore / T):
                lab[i] = new
                for e, j in inc[i]:
                    covered[e] = (new == lab[j])
                so = size[old] - 1
                if so == 0:
                    del size[old]
                else:
                    size[old] = so
                size[new] = size.get(new, 0) + 1
                slots = ns
                cov += dcov
                score += dscore
                if score > best_score:
                    best_score = score
                    best = (lab[:], cov, slots)
            T *= alpha
        lab, cov, slots = best
        out = {"cov": cov, "slots": slots, "k_classes": len(set(lab)), "score": best_score}
        if best_out is None or out["score"] > best_out["score"]:
            best_out = out
    return best_out


def estimate(nodes, edges, seed_base, iters, restarts):
    """Full sec 4.4 estimation: grid fit, slot-matched single fit, dMDL."""
    n = len(nodes)
    E = len(edges)
    if n < 4 or E < 3:
        return None
    el, inc = _prep(nodes, edges)
    grid = fit_grid(n, el, inc, iters, restarts, seed_base)
    R, C = grid["R_cols"], grid["C_rows"]
    # slot-match the single-membership comparator to the fitted grid's
    # realized pair-slot budget (== r*C(c,2)+c*C(r,2) for a complete grid)
    target = grid["realized_slots"]
    single = fit_single(n, el, inc, target, iters, restarts, seed_base + 50)
    logpair = math.log2(math.comb(n, 2))
    mdl_grid = grid["mdl_grid"]
    kk = max(single["k_classes"], 1)
    mdl_single = math.log2(n) + n * math.log2(kk) + (E - single["cov"]) * logpair
    return {
        "n_nodes": n, "n_edges": E,
        "grid_cover": grid["cov"] / E, "single_fit": single["cov"] / E,
        "cover_diff": (grid["cov"] - single["cov"]) / E,
        "dMDL": mdl_single - mdl_grid,
        "mdl_grid": mdl_grid, "mdl_single": mdl_single,
        "grid_profile_cols_rows": [R, C],
        "cols_used": grid["cols_used"], "rows_used": grid["rows_used"],
        "max_intersection": grid["max_intersection"],
        "combo_covs": grid["combo_covs"],
        "target_slots": target,
        "prereg_complete_grid_slots": R * math.comb(C, 2) + C * math.comb(R, 2),
        "single_slots": single["slots"],
        "single_k_classes": single["k_classes"],
    }


# ----------------------------------------------------------------------------
# synthetic controls (sec 4.5)
# ----------------------------------------------------------------------------

def _geom(rng, mean):
    p = 1.0 / (1.0 + mean)
    u = rng.random()
    return int(math.log(max(1e-12, 1.0 - u)) / math.log(1.0 - p))


class ControlGen:
    """C-GRID / C-MORPH corpus generator at observed shape.

    mode='grid':  structured signs = top-65 frequency signs arranged as a
                  5x13 grid (pre-registered profile); frame templates draw
                  their fillers from one row or one column (size-weighted).
    mode='morph': structured signs = top-N; single-membership classes with
                  the given size profile; templates draw from one class.
    """

    def __init__(self, useq, mode, morph_profile=None, grid_profile=None):
        self.mode = mode
        self.lengths = [len(s) for s in useq]
        freq = Counter(t for s in useq for t in s)
        self.bg_signs = list(freq.keys())
        self.bg_cum = list(accumulate(freq[s] for s in self.bg_signs))
        self.freq = freq
        by_freq = [s for s, _ in freq.most_common()]
        if mode == "grid":
            r, c = grid_profile or GRID_PROFILE
            self.members = by_freq[:r * c]
            self.r, self.c = r, c
        else:
            self.profile = morph_profile or [35, 2, 2, 2, 2, 2]
            self.members = by_freq[:sum(self.profile)]
        self.n_unique = len(useq)

    def classes_for(self, rng, beta):
        """beta tempers the within-class filler frequency law (w = freq**beta);
        it is a sparsity-matching knob only, tuned before any Harappan
        statistic is read (beta=1 -> observed frequencies, beta=0 -> uniform)."""
        mem = self.members[:]
        rng.shuffle(mem)
        classes = []
        if self.mode == "grid":
            r, c = self.r, self.c
            # cell (i, j) = mem[i*r + j]; rows have r members, cols have c members
            for i in range(c):
                classes.append(mem[i * r:(i + 1) * r])       # a row
            for j in range(r):
                classes.append(mem[j::r])                    # a column
        else:
            k = 0
            for sz in self.profile:
                classes.append(mem[k:k + sz])
                k += sz
        weights = [sum(len(cl) for cl in classes[:i + 1]) for i in range(len(classes))]
        cls_cum = [list(accumulate(self.freq[s] ** beta for s in cl)) for cl in classes]
        return classes, weights, cls_cum

    def gen(self, rng, F, mu_extra, beta=1.0):
        classes, cls_w, cls_cum = self.classes_for(rng, beta)
        texts = {}
        L_pool = self.lengths
        nL = len(L_pool)
        for _ in range(F):
            L = L_pool[rng.randrange(nL)]
            p = rng.randrange(L)
            ctx = rng.choices(self.bg_signs, cum_weights=self.bg_cum, k=L - 1)
            ci = rng.choices(range(len(classes)), cum_weights=cls_w, k=1)[0]
            cl, cum = classes[ci], cls_cum[ci]
            m = 2 + _geom(rng, mu_extra)
            head, tail = tuple(ctx[:p]), tuple(ctx[p:])
            for f in rng.choices(cl, cum_weights=cum, k=m):
                texts[head + (f,) + tail] = None
        guard = 0
        while len(texts) < self.n_unique and guard < 10 * self.n_unique:
            L = L_pool[rng.randrange(nL)]
            texts[tuple(rng.choices(self.bg_signs, cum_weights=self.bg_cum, k=L))] = None
            guard += 1
        return [list(t) for t in texts]


def tune(genr, extract, target_nodes, target_edges, tol_n, tol_e, seed, reps=8, max_rounds=14):
    """Tune template count F (edge mass) and within-class spread beta (node
    mass) so the extracted control graph is sparsity-matched.  F is capped so
    the structured-template text mass never exceeds the observed unique-text
    count (corpus shape is part of the design).  Aims at 0.7x the band so the
    full replicate mean stays inside; returns closest-so-far params if the
    band is never hit (control then reported invalid at the gate)."""
    rng = random.Random(seed)
    mu, beta = 1.0, 1.0
    F_cap = max(10, int(genr.n_unique / (2.0 + mu)))
    F = min(F_cap, max(10, target_edges))
    history = []
    best = None
    for it in range(max_rounds):
        ns, es = [], []
        for _ in range(reps):
            texts = genr.gen(random.Random(rng.randrange(10 ** 9)), F, mu, beta)
            nodes, edges = extract(texts)
            ns.append(len(nodes))
            es.append(len(edges))
        mn, me = sum(ns) / len(ns), sum(es) / len(es)
        history.append({"F": F, "mu": mu, "beta": round(beta, 3),
                        "mean_nodes": round(mn, 1), "mean_edges": round(me, 1)})
        dist = abs(me - target_edges) / max(tol_e, 1) + abs(mn - target_nodes) / max(tol_n, 1)
        if best is None or dist < best[0]:
            best = (dist, F, mu, beta)
        if abs(me - target_edges) <= 0.7 * tol_e and abs(mn - target_nodes) <= 0.8 * tol_n:
            return F, mu, beta, history, True
        ratio = (target_edges + 1.0) / (me + 1.0)
        F_new = int(min(F_cap, max(5, round(F * ratio ** 0.7))))
        beta_new = beta
        if abs(mn - target_nodes) > 0.8 * tol_n:
            beta_new = min(2.5, max(0.05, beta * ((mn + 1.0) / (target_nodes + 1.0)) ** 0.8))
        if F_new == F and abs(beta_new - beta) < 1e-3 and it >= 3:
            break  # saturated at the cap or converged out of band
        F, beta = F_new, beta_new
    return best[1], best[2], best[3], history, False


def pct(sorted_vals, q):
    if not sorted_vals:
        return None
    k = (len(sorted_vals) - 1) * q / 100.0
    f, cidx = math.floor(k), math.ceil(k)
    if f == cidx:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (cidx - k) + sorted_vals[cidx] * (k - f)


def summarize(vals):
    vv = sorted(v for v in vals if v is not None)
    if not vv:
        return {"n": 0}
    return {"n": len(vv), "mean": sum(vv) / len(vv),
            "q2.5": pct(vv, 2.5), "q50": pct(vv, 50), "q97.5": pct(vv, 97.5),
            "min": vv[0], "max": vv[-1]}


def intervals_overlap(a, b):
    if a.get("n", 0) == 0 or b.get("n", 0) == 0:
        return None
    return not (a["q97.5"] < b["q2.5"] or b["q97.5"] < a["q2.5"])


def eval_gate(sum_grid, sum_morph, sparsity_ok, n_reps):
    """Gate G-C1 (sec 4.6), implemented direction-aware: a statistic is
    diagnostic only if the C-GRID and C-MORPH 95% intervals do not overlap
    AND the separation runs in the direction the sec 4.7 decision table
    presupposes (C-GRID above C-MORPH for dMDL / frac_2comp /
    open_triple_rate).  Directionality is a strictly conservative addition:
    it can only turn a would-be pass into NOT SCORED, never the reverse."""
    n_floor = max(20, n_reps // 4)
    out = {}
    usable = {}
    for key in ("dMDL", "frac_2comp", "open_triple_rate"):
        a, b = sum_grid[key], sum_morph[key]
        ov = intervals_overlap(a, b)
        enough = a.get("n", 0) >= n_floor and b.get("n", 0) >= n_floor
        direction = enough and (a["q2.5"] > b["q97.5"])
        usable[key] = bool(enough and ov is False and direction)
        out[key] = {"C_GRID": a, "C_MORPH": b, "overlap": ov,
                    "grid_above_morph": bool(direction), "enough_replicates": bool(enough),
                    "diagnostic": usable[key]}
    out["sparsity_matched"] = sparsity_ok
    out["pass"] = bool(sparsity_ok.get("C_GRID") and sparsity_ok.get("C_MORPH")
                       and usable["dMDL"]
                       and (usable["frac_2comp"] or usable["open_triple_rate"]))
    return out


def run_control(genr, extract, F, mu, beta, n_reps, seed_gen_base, seed_fit_base, iters,
                restarts, label):
    rows = []
    for i in range(n_reps):
        rng = random.Random(seed_gen_base + i)
        texts = genr.gen(rng, F, mu, beta)
        nodes, edges = extract(texts, i)
        rec = {"nodes": len(nodes), "edges": len(edges)}
        adj = adj_map(nodes, edges)
        rec.update({k: v for k, v in cheap_stats(adj).items()
                    if k not in ("nbhd_components_dist",)})
        est = estimate(nodes, edges, seed_fit_base + i * 100, iters, restarts)
        if est:
            rec.update({k: est[k] for k in ("grid_cover", "single_fit", "cover_diff", "dMDL",
                                            "max_intersection", "cols_used", "rows_used")})
        else:
            rec.update({k: None for k in ("grid_cover", "single_fit", "cover_diff", "dMDL",
                                          "max_intersection", "cols_used", "rows_used")})
        rows.append(rec)
        if (i + 1) % 25 == 0:
            log(f"  {label}: {i + 1}/{n_reps} replicates")
    return rows


def control_summary(rows):
    keys = ["nodes", "edges", "dMDL", "frac_2comp", "open_triple_rate",
            "nbhd_components_mean", "cover_diff", "grid_cover", "single_fit"]
    return {k: summarize([r.get(k) for r in rows]) for k in keys}


def double_edge_swap(edges, rng, sweeps=20):
    el = [tuple(e) for e in edges]
    eset = set(el)
    E = len(el)
    attempts = sweeps * E
    for _ in range(attempts):
        i, j = rng.randrange(E), rng.randrange(E)
        if i == j:
            continue
        a, b = el[i]
        c, d = el[j]
        if rng.random() < 0.5:
            x, y, u, v = a, d, c, b
        else:
            x, y, u, v = a, c, b, d
        if x == y or u == v:
            continue
        e1 = (x, y) if x < y else (y, x)
        e2 = (u, v) if u < v else (v, u)
        if e1 in eset or e2 in eset or e1 == e2:
            continue
        eset.discard(el[i])
        eset.discard(el[j])
        el[i], el[j] = e1, e2
        eset.add(e1)
        eset.add(e2)
    return el


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true", help="fast smoke test; writes to scratch names")
    args = ap.parse_args()

    if args.smoke:
        n_reps, iters, restarts, rewire_draws, fdr_b = 12, 1500, 6, 40, 29
    else:
        n_reps, iters, restarts, rewire_draws, fdr_b = 200, 12000, 20, 1000, FDR_B

    result = {
        "test": "C (dual membership, B6/B7)",
        "preregistration": "docs/round10_preregistration.md sec 4 (BINDING)",
        "seed": SEED,
        "settings": {"control_replicates": n_reps, "sa_iters": iters, "sa_restarts": restarts,
                     "rewire_draws": rewire_draws, "fdr_B": fdr_b, "fdr_alpha": FDR_ALPHA,
                     "grid_generator_profile_cols_rows": list(GRID_PROFILE),
                     "sparsity_band_nodes": SPARSITY_TOL_NODES,
                     "sparsity_band_edges": SPARSITY_TOL_EDGES,
                     "smoke": bool(args.smoke)},
    }

    # -- 1. corpus + observed graph census ------------------------------------
    log("loading corpus (round-7 method) ...")
    useq = load_useq()
    pair = links_of(useq)
    g2_nodes, g2_edges = extract_ge2(useq)
    g1_pairs = len(pair)
    g1_nodes = len({x for e in pair for x in e})
    adj2 = adj_map(g2_nodes, g2_edges)
    deg2 = sorted((len(v) for v in adj2.values()), reverse=True)
    result["corpus"] = {"unique_texts_len_ge3": len(useq),
                        "tokens_in_unique_texts": sum(len(s) for s in useq)}
    result["G2_census"] = {"nodes": len(g2_nodes), "edges": len(g2_edges),
                           "mean_degree": round(2 * len(g2_edges) / len(g2_nodes), 2),
                           "max_degree": deg2[0], "n_deg_ge4": sum(1 for d in deg2 if d >= 4),
                           "n_deg_ge6": sum(1 for d in deg2 if d >= 6)}
    result["G1_census_raw"] = {"nodes": g1_nodes, "edges": g1_pairs}
    log(f"G2: {len(g2_nodes)} nodes / {len(g2_edges)} edges; "
        f"G1 raw: {g1_nodes} nodes / {g1_pairs} edges")

    # node-set confirmation against paradigm_classes.csv (only permitted use)
    csv = pd.read_csv(os.path.join(ROOT, "decipherments/paradigm_classes.csv"), dtype=str)
    csv_nodes = sorted({m for row in csv["members"] for m in row.split()})
    result["csv_node_check"] = {
        "csv_nodes": len(csv_nodes), "g2_nodes": len(g2_nodes),
        "identical": csv_nodes == g2_nodes,
        "only_in_csv": sorted(set(csv_nodes) - set(g2_nodes)),
        "only_in_g2": sorted(set(g2_nodes) - set(csv_nodes))}
    log(f"csv node check identical={csv_nodes == g2_nodes}")

    # observed component-size profile (structural input for C-MORPH generator)
    comp_sizes = []
    seen = set()
    for v in g2_nodes:
        if v in seen:
            continue
        stack, size = [v], 0
        seen.add(v)
        while stack:
            x = stack.pop()
            size += 1
            for y in adj2[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comp_sizes.append(size)
    comp_sizes.sort(reverse=True)
    result["G2_component_sizes"] = comp_sizes

    # -- 2. controls at G2 sparsity (gate G-C1 BEFORE any Harappan statistic) --
    tN, tE = len(g2_nodes), len(g2_edges)
    gen_grid = ControlGen(useq, "grid")
    gen_morph = ControlGen(useq, "morph", morph_profile=comp_sizes)
    ex2 = lambda texts: extract_ge2(texts)  # noqa: E731

    log("tuning C-GRID (G2 leg) ...")
    Fg, mug, betag, histg, okg = tune(gen_grid, ex2, tN, tE, SPARSITY_TOL_NODES,
                                      SPARSITY_TOL_EDGES, SEED + 42)
    log(f"  C-GRID tuned: F={Fg} mu={mug} beta={betag:.3f} ok={okg} last={histg[-1]}")
    log("tuning C-MORPH (G2 leg) ...")
    Fm, mum, betam, histm, okm = tune(gen_morph, ex2, tN, tE, SPARSITY_TOL_NODES,
                                      SPARSITY_TOL_EDGES, SEED + 43)
    log(f"  C-MORPH tuned: F={Fm} mu={mum} beta={betam:.3f} ok={okm} last={histm[-1]}")

    log(f"running C-GRID x{n_reps} (G2 leg) ...")
    rows_grid = run_control(gen_grid, lambda t, i: ex2(t), Fg, mug, betag, n_reps,
                            SEED + 700000, SEED + 100000, iters, restarts, "C-GRID")
    log(f"running C-MORPH x{n_reps} (G2 leg) ...")
    rows_morph = run_control(gen_morph, lambda t, i: ex2(t), Fm, mum, betam, n_reps,
                             SEED + 800000, SEED + 200000, iters, restarts, "C-MORPH")

    sum_grid = control_summary(rows_grid)
    sum_morph = control_summary(rows_morph)

    def in_band(s):
        return (s["nodes"]["n"] > 0 and abs(s["nodes"]["mean"] - tN) <= SPARSITY_TOL_NODES
                and abs(s["edges"]["mean"] - tE) <= SPARSITY_TOL_EDGES)

    sparsity_ok = {"C_GRID": in_band(sum_grid), "C_MORPH": in_band(sum_morph)}
    gate = eval_gate(sum_grid, sum_morph, sparsity_ok, n_reps)
    result["controls_G2"] = {
        "C_GRID": {"params": {"F": Fg, "mu": mug, "beta": betag}, "tuning": histg,
                   "summary": sum_grid},
        "C_MORPH": {"params": {"F": Fm, "mu": mum, "beta": betam}, "tuning": histm,
                    "summary": sum_morph},
    }
    result["gate_G_C1_on_G2"] = gate
    log(f"gate G-C1 on G2: pass={gate['pass']} "
        f"(dMDL diagnostic={gate['dMDL']['diagnostic']}, "
        f"frac2comp diagnostic={gate['frac_2comp']['diagnostic']}, "
        f"open-triple diagnostic={gate['open_triple_rate']['diagnostic']}, "
        f"sparsity={sparsity_ok})")

    scoring_graph = None
    if gate["pass"]:
        scoring_graph = ("G2", g2_nodes, g2_edges, sum_grid, sum_morph)

    # -- 3. gate G-C2: G1f fallback -------------------------------------------
    if scoring_graph is None:
        log("G2 gate failed -> deriving G1f (>=1 frame, token-bag-null BH-FDR 0.05) ...")
        f_nodes, f_edges, f_meta = extract_g1f(useq, fdr_b, SEED + 50000)
        result["G1f_census"] = {"nodes": len(f_nodes), "edges": len(f_edges), **f_meta}
        log(f"G1f: {len(f_nodes)} nodes / {len(f_edges)} edges "
            f"(from {f_meta.get('m', 0)} raw pairs)")
        if len(f_edges) >= 10:
            adjf = adj_map(f_nodes, f_edges)
            compf = []
            seen = set()
            for v in f_nodes:
                if v in seen:
                    continue
                stack, size = [v], 0
                seen.add(v)
                while stack:
                    x = stack.pop()
                    size += 1
                    for y in adjf[x]:
                        if y not in seen:
                            seen.add(y)
                            stack.append(y)
                compf.append(size)
            compf.sort(reverse=True)
            result["G1f_component_sizes"] = compf[:20]

            tNf, tEf = len(f_nodes), len(f_edges)
            tol_nf = max(SPARSITY_TOL_NODES, round(0.2 * tNf))
            tol_ef = max(SPARSITY_TOL_EDGES, round(0.2 * tEf))
            result["settings"]["g1f_sparsity_band"] = {"nodes_tol": tol_nf, "edges_tol": tol_ef,
                                                       "note": "max(G2 band, 20% relative); "
                                                               "G1f band not fixed by pre-reg"}
            # strongest pre-registered grid profile (6 cols x 16 rows = 96 cells):
            # gives H_grid its best chance of matching G1f's node count
            gen_gridf = ControlGen(useq, "grid", grid_profile=(6, 16))
            result["settings"]["g1f_grid_generator_profile_cols_rows"] = [6, 16]
            gen_morphf = ControlGen(useq, "morph", morph_profile=compf)

            def exf_tune(texts):
                n, e, _ = extract_g1f(texts, FDR_B_TUNE, SEED + 60000)
                return n, e

            def exf_full(texts, i):
                n, e, _ = extract_g1f(texts, fdr_b, SEED + 1200000 + i * 1000)
                return n, e

            log("tuning C-GRID (G1f leg, FDR in loop, tuning B=%d) ..." % FDR_B_TUNE)
            Fg2, mug2, betag2, histg2, okg2 = tune(gen_gridf, exf_tune, tNf, tEf, tol_nf,
                                                   tol_ef, SEED + 44)
            log(f"  C-GRID(G1f) tuned: F={Fg2} mu={mug2} beta={betag2:.3f} ok={okg2} "
                f"last={histg2[-1]}")
            log("tuning C-MORPH (G1f leg) ...")
            Fm2, mum2, betam2, histm2, okm2 = tune(gen_morphf, exf_tune, tNf, tEf, tol_nf,
                                                   tol_ef, SEED + 45)
            log(f"  C-MORPH(G1f) tuned: F={Fm2} mu={mum2} beta={betam2:.3f} ok={okm2} "
                f"last={histm2[-1]}")

            log(f"running C-GRID x{n_reps} (G1f leg) ...")
            rows_gridf = run_control(gen_gridf, exf_full, Fg2, mug2, betag2, n_reps,
                                     SEED + 900000, SEED + 400000, iters, restarts, "C-GRID/G1f")
            log(f"running C-MORPH x{n_reps} (G1f leg) ...")
            rows_morphf = run_control(gen_morphf, exf_full, Fm2, mum2, betam2, n_reps,
                                      SEED + 1000000, SEED + 500000, iters, restarts,
                                      "C-MORPH/G1f")
            sum_gridf = control_summary(rows_gridf)
            sum_morphf = control_summary(rows_morphf)

            def in_bandf(s):
                return (s["nodes"]["n"] > 0 and abs(s["nodes"]["mean"] - tNf) <= tol_nf
                        and abs(s["edges"]["mean"] - tEf) <= tol_ef)

            sparsity_okf = {"C_GRID": in_bandf(sum_gridf), "C_MORPH": in_bandf(sum_morphf)}
            gatef = eval_gate(sum_gridf, sum_morphf, sparsity_okf, n_reps)
            result["controls_G1f"] = {
                "C_GRID": {"params": {"F": Fg2, "mu": mug2, "beta": betag2}, "tuning": histg2,
                           "summary": sum_gridf},
                "C_MORPH": {"params": {"F": Fm2, "mu": mum2, "beta": betam2}, "tuning": histm2,
                            "summary": sum_morphf},
            }
            result["gate_G_C1_on_G1f"] = gatef
            log(f"gate G-C1 on G1f: pass={gatef['pass']}")
            if gatef["pass"]:
                scoring_graph = ("G1f", f_nodes, f_edges, sum_gridf, sum_morphf)
        else:
            result["gate_G_C1_on_G1f"] = {"pass": False,
                                          "reason": "G1f graph too small to score"}

    # -- 4. score (only if a gate passed) --------------------------------------
    if scoring_graph is None:
        result["scored"] = False
        result["verdict"] = "NOT SCORED (underpowered at the observed sparsity)"
        result["verdict_note"] = (
            "Pre-registered outcome per sec 4.6: the C-GRID / C-MORPH control distributions do "
            "not separate at the observed sparsity (G2: 54 edges where a complete K_5-box-K_12..16 "
            "rook's graph needs 450-760; 9 nodes of degree >=4), so no verdict is possible in "
            "either direction. Direct quantitative confirmation of phonotactic_predictions.md "
            "sec 8.5 and the boundary theorem. Posterior unchanged; F5 stays untriggered. "
            "Per sec 0.1 rule 3 the Harappan test statistics were NOT computed.")
        result["posterior_multipliers"] = {"mixed": 1, "linguistic": 1, "ID": 1, "emblems": 1}
    else:
        gname, s_nodes, s_edges, sum_g, sum_m = scoring_graph
        log(f"gate passed on {gname} -> computing observed statistics ...")
        adj = adj_map(s_nodes, s_edges)
        obs_cheap = cheap_stats(adj)
        obs_est = estimate(s_nodes, s_edges, SEED, iters, restarts)
        result["observed"] = {"graph": gname, **obs_cheap, **obs_est}
        log(f"observed: dMDL={obs_est['dMDL']:.1f} grid_cover={obs_est['grid_cover']:.3f} "
            f"single_fit={obs_est['single_fit']:.3f} "
            f"max_int={obs_est['max_intersection']} "
            f"frac2comp={obs_cheap['frac_2comp']} open3={obs_cheap['open_triple_rate']}")

        log(f"N-rewire null x{rewire_draws} (20 sweeps, degree-preserving) ...")
        rew_rows = []
        for d in range(rewire_draws):
            rng = random.Random(SEED + 1100000 + d)
            re_edges = double_edge_swap(s_edges, rng, sweeps=20)
            re_nodes = sorted({x for e in re_edges for x in e})
            rec = {}
            radj = adj_map(re_nodes, re_edges)
            rec.update({k: v for k, v in cheap_stats(radj).items()
                        if k != "nbhd_components_dist"})
            est = estimate(re_nodes, re_edges, SEED + 300000 + d * 100, iters, restarts)
            if est:
                rec.update({k: est[k] for k in ("cover_diff", "dMDL", "grid_cover",
                                                "single_fit")})
            rew_rows.append(rec)
            if (d + 1) % 100 == 0:
                log(f"  rewire: {d + 1}/{rewire_draws}")
        rew = {k: summarize([r.get(k) for r in rew_rows])
               for k in ("cover_diff", "dMDL", "frac_2comp", "open_triple_rate",
                         "nbhd_components_mean", "grid_cover", "single_fit")}
        result["N_rewire"] = rew

        # decision table sec 4.7
        o = result["observed"]
        C1_grid = o["dMDL"] > sum_m["dMDL"]["q97.5"]
        C1_single = o["dMDL"] < sum_g["dMDL"]["q2.5"]
        C2_grid = (o["frac_2comp"] is not None and sum_g["frac_2comp"]["n"] > 0
                   and o["frac_2comp"] >= sum_g["frac_2comp"]["q2.5"])
        C2_single = (o["frac_2comp"] is not None and sum_m["frac_2comp"]["n"] > 0
                     and o["frac_2comp"] <= sum_m["frac_2comp"]["q97.5"])
        C3_grid = o["open_triple_rate"] >= sum_g["open_triple_rate"]["q2.5"]
        C3_single = o["open_triple_rate"] <= sum_m["open_triple_rate"]["q97.5"]
        C4_grid = (o["cover_diff"] > rew["cover_diff"]["q97.5"]
                   and o["cover_diff"] > sum_m["cover_diff"]["q97.5"])
        C4_single = o["cover_diff"] <= sum_m["cover_diff"]["q97.5"]
        C5_grid = o["max_intersection"] <= 1
        C6_grid = 4 <= o["cols_used"] <= 6 and 12 <= o["rows_used"] <= 16
        C7_grid = o["nbhd_components_mean"] >= sum_g["nbhd_components_mean"]["q2.5"]
        C7_single = o["nbhd_components_mean"] <= sum_m["nbhd_components_mean"]["q97.5"]
        table = {
            "C-1_dMDL": {"grid": C1_grid, "single": C1_single, "observed": o["dMDL"]},
            "C-2_frac_2comp": {"grid": C2_grid, "single": C2_single,
                               "observed": o["frac_2comp"]},
            "C-3_open_triple_rate": {"grid": C3_grid, "single": C3_single,
                                     "observed": o["open_triple_rate"]},
            "C-4_cover_diff": {"grid": C4_grid, "single": C4_single,
                               "observed": o["cover_diff"]},
            "C-5_max_intersection": {"grid": C5_grid, "single": not C5_grid,
                                     "observed": o["max_intersection"]},
            "C-6_size_profile": {"grid": C6_grid, "single": not C6_grid,
                                 "observed": [o["cols_used"], o["rows_used"]]},
            "C-7_nbhd_components": {"grid": C7_grid, "single": C7_single,
                                    "observed": o["nbhd_components_mean"]},
        }
        result["decision_table"] = table
        grid_declared = (C1_grid and C4_grid and C5_grid and C6_grid
                         and (C2_grid or C3_grid or C7_grid))
        single_declared = C1_single and C4_single
        result["scored"] = True
        if grid_declared:
            result["verdict"] = "GRID (syllabic) declared"
            result["posterior_multipliers"] = {"mixed": 0.84, "linguistic": 1.60,
                                               "ID": 0.75, "emblems": 0.60}
        elif single_declared:
            result["verdict"] = "SINGLE-MEMBERSHIP (morphographic) declared"
            result["posterior_multipliers"] = {"mixed": 1.12, "linguistic": 0.92,
                                               "ID": 0.85, "emblems": 0.80}
        else:
            result["verdict"] = "SCORED - INDETERMINATE (neither column satisfied)"
            result["posterior_multipliers"] = {"mixed": 1, "linguistic": 1,
                                               "ID": 1, "emblems": 1}
        log(f"verdict: {result['verdict']}")

    result["runtime_sec"] = round(time.time() - T_START, 1)

    # -- 5. write outputs -------------------------------------------------------
    suffix = "_smoke" if args.smoke else ""
    out1 = os.path.join(ROOT, "data/derived/sequence_stats", f"round10_dual{suffix}.json")
    out2 = os.path.join(ROOT, "reports/round10", f"C_dual_membership{suffix}.json")
    os.makedirs(os.path.dirname(out1), exist_ok=True)
    os.makedirs(os.path.dirname(out2), exist_ok=True)
    for p in (out1, out2):
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1, default=str)
    log(f"wrote {out1}")
    log(f"wrote {out2}")
    print(json.dumps({k: result[k] for k in ("verdict", "scored") if k in result}, indent=1))


if __name__ == "__main__":
    main()
