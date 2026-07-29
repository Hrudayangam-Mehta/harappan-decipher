"""Phonotactic calibration harness for docs/phonotactic_predictions.md.

Generates three synthetic corpora from ONE Proto-Dravidian-type generator
(Krishnamurti phonology + agglutinative suffix chains), rendered under three
writing systems, each matched to the real Harappan text-length distribution:

    ALPHABET   28 letters   (10 V + 18 C, long vowels written)
    SYLLABARY  ~55 signs    (Linear-B-like CV: length neutralised, C-series
                             merged, codas unwritten)
    LOGO       ~590 signs   (one sign per morpheme: root or suffix)

then measures the same discriminator vector on all three AND on the real
corpus, so that every number quoted in the predictions document has a
calibrated expectation rather than an assertion.

Usage:
    .venv/Scripts/python.exe scripts/phonotactic_calibration.py

Tier: EXPERIMENTAL (calibration instrument, not a claim about the corpus).
Nothing here asserts a decipherment; it fixes thresholds for the decision table.
"""
from __future__ import annotations
import os, random, math, itertools
from collections import Counter, defaultdict
import pandas as pd
import networkx as nx

SEED = 20260729
random.seed(SEED)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- real corpus
def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]

def load_real():
    df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"),
                     dtype=str).fillna("")
    df = df[df["Sign_System"] == "G"].copy()
    df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)
    df = df[df["_raw"].map(len) > 0]
    df["_read"] = df.apply(
        lambda r: r["_raw"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_raw"])),
        axis=1)
    return df, list(df["_read"])

NUMERALS = set(
    "G001 G002 G003 G004 G005 G006 G007 G031 G032 G033 G034 G035 G036 G041 "
    "G013 G015 G016 G017 G018 G019 G055 G056 "
    "G890 G892 G893 G900 G904 G905 G906 G908 G909 G798".split())

# ------------------------------------------- Proto-Dravidian-type phonology
# Krishnamurti (2003): 5 vowel qualities x length; 18 consonants; (C)V(C) roots;
# no initial clusters; initial C restricted (no liquids, no retroflex nasal,
# no *r/*z/*n-alveolar); word-final = vowel or single sonorant; enunciative -u.
Vshort = list("aiueo")
Vlong = ["A", "I", "U", "E", "O"]                 # a: i: u: e: o:
V = Vshort + Vlong
C_all = ["k", "c", "T", "t", "p", "G", "J", "N", "n", "m",
         "y", "r", "l", "v", "Z", "L", "R", "F"]  # G=velar nasal J=palatal nasal
C_init = ["k", "c", "T", "t", "p", "n", "m", "y", "v", "J", "G"]   # 11 of 18
C_fin = ["m", "n", "N", "y", "r", "l", "L", "Z", "R", "F"]

def make_root(rnd=random):
    shape = rnd.choices(["CV", "CVC", "CVVC", "CVCC", "CVCV"],
                        weights=[10, 45, 20, 15, 10])[0]
    c1 = rnd.choice(C_init)
    if shape == "CV":
        return [c1, rnd.choice(V)]
    if shape == "CVC":
        return [c1, rnd.choice(Vshort), rnd.choice(C_fin)]
    if shape == "CVVC":
        return [c1, rnd.choice(Vlong), rnd.choice(C_fin)]
    if shape == "CVCC":
        return [c1, rnd.choice(Vshort), rnd.choice(["k", "t", "T", "c", "p"]),
                rnd.choice(["k", "t", "T", "c", "p"])]
    return [c1, rnd.choice(Vshort), rnd.choice(C_all), rnd.choice(V)]

NROOT = 600
ROOTS = [make_root() for _ in range(NROOT)]
ROOT_W = [1.0 / (i + 1) for i in range(NROOT)]          # Zipfian lexical use

SUFFIX = {  # derivational + number + case, in Dravidian order
    "u": ["u"], "ai": ["a", "i"], "am": ["a", "m"], "an": ["a", "n"],
    "aL": ["a", "L"], "ar": ["a", "r"], "kaL": ["k", "a", "L"],
    "kku": ["k", "k", "u"], "in": ["i", "n"], "il": ["i", "l"],
    "Al": ["A", "l"], "attu": ["a", "t", "t", "u"], "ku": ["k", "u"],
    "ei": ["e", "i"], "O": ["O"], "ttu": ["t", "t", "u"],
    "avu": ["a", "v", "u"], "iya": ["i", "y", "a"],
}
SUF_KEYS = list(SUFFIX)
SUF_W = [1.0 / (i + 1) ** 0.7 for i in range(len(SUF_KEYS))]

def make_word():
    ri = random.choices(range(NROOT), weights=ROOT_W)[0]
    morphs = [("R%d" % ri, list(ROOTS[ri]))]
    for _ in range(random.choices([0, 1, 2, 3], weights=[25, 45, 25, 5])[0]):
        k = random.choices(SUF_KEYS, weights=SUF_W)[0]
        morphs.append((k, list(SUFFIX[k])))
    ph = [p for _, m in morphs for p in m]
    if ph[-1] not in V and ph[-1] not in C_fin:
        ph.append("u")                                   # enunciative
    return morphs, ph

# ---------------------------------------------------------------- encodings
def enc_alpha(morphs, ph):
    return ["a:" + p for p in ph]

CSER = {"k": "k", "G": "k", "c": "c", "J": "c", "T": "t", "t": "t", "p": "p",
        "m": "m", "n": "n", "N": "n", "F": "n", "y": "j", "r": "r", "l": "r",
        "L": "r", "R": "r", "Z": "z", "v": "w"}
VQ = {"a": "a", "A": "a", "i": "i", "I": "i", "u": "u", "U": "u",
      "e": "e", "E": "e", "o": "o", "O": "o"}

def enc_syll(morphs, ph):
    out, i = [], 0
    while i < len(ph):
        p = ph[i]
        if p in V:
            out.append("s:" + VQ[p]); i += 1
        elif i + 1 < len(ph) and ph[i + 1] in V:
            out.append("s:" + CSER[p] + VQ[ph[i + 1]]); i += 2
        else:
            i += 1                                       # coda unwritten
    return out or ["s:a"]

def enc_logo(morphs, ph):
    return ["L:" + k for k, _ in morphs]

def gen_corpus(enc, lens):
    """Whole-word texts: never truncate mid-word, so text-final == word-final."""
    corpus, nwords = [], []
    for target in lens:
        signs, nw = [], 0
        while len(signs) < target:
            m, ph = make_word(); signs += enc(m, ph); nw += 1
        corpus.append(signs); nwords.append(nw)
    return corpus, sum(nwords) / len(nwords)

# ---------------------------------------------------------------- statistics
def ent(counter):
    tot = sum(counter.values())
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c)

def cover80(counter):
    tot = sum(counter.values()); c = 0
    for i, (_, n) in enumerate(counter.most_common(), 1):
        c += n
        if c / tot >= 0.80:
            return i
    return len(counter)

def sukhotin(corpus):
    """Sukhotin (1962): greedily peel off the sign with the highest residual
    adjacency mass; those are the 'vowels'."""
    types = sorted({t for s in corpus for t in s})
    idx = {t: i for i, t in enumerate(types)}
    n = len(types)
    M = [[0] * n for _ in range(n)]
    for s in corpus:
        for a, b in zip(s, s[1:]):
            if a == b:
                continue
            i, j = idx[a], idx[b]
            M[i][j] += 1; M[j][i] += 1
    rs = [sum(r) for r in M]
    rem, vow = set(range(n)), set()
    while rem:
        cand = max(rem, key=lambda i: rs[i])
        if rs[cand] <= 0:
            break
        vow.add(cand); rem.discard(cand)
        for i in rem:
            rs[i] -= 2 * M[i][cand]
    return {types[i] for i in vow}

def J_cross(corpus, vset):
    """Sukhotin J = fraction of adjacent pairs that cross the induced partition."""
    tot = cross = 0
    for s in corpus:
        for a, b in zip(s, s[1:]):
            tot += 1
            if (a in vset) != (b in vset):
                cross += 1
    return cross / tot if tot else 0.0

def shuffle_within(corpus):
    out = []
    for s in corpus:
        t = s[:]; random.shuffle(t); out.append(t)
    return out

def shuffle_positional(corpus):
    """Null that PRESERVES positional grammar: initial signs stay initial,
    finals stay final, medials stay medial. Required, because an emblem-initial /
    close-final formulary mimics V/C alternation for Sukhotin."""
    ini = [s[0] for s in corpus]; fin = [s[-1] for s in corpus]
    med = [t for s in corpus for t in s[1:-1]]
    random.shuffle(ini); random.shuffle(fin); random.shuffle(med)
    out, mi = [], 0
    for s in corpus:
        k = len(s) - 2
        out.append([ini.pop()] + med[mi:mi + k] + [fin.pop()]); mi += k
    return out

def core_min(corpus, minn=20):
    tf = Counter(t for s in corpus for t in s)
    return {g for g, n in tf.items() if n >= minn}

def restrict(corpus, keep, minlen=3):
    out = [[t for t in s if t in keep] for s in corpus]
    return [s for s in out if len(s) >= minlen]

def sukhotin_block(corpus, reps=120):
    vs = sukhotin(corpus)
    tf = Counter(t for s in corpus for t in s)
    J = J_cross(corpus, vs)
    def stats(f):
        v = [J_cross(x, sukhotin(x)) for x in (f(corpus) for _ in range(reps))]
        mu = sum(v) / len(v)
        sd = (sum((a - mu) ** 2 for a in v) / len(v)) ** 0.5
        return mu, (J - mu) / sd if sd else float("nan")
    m1, z1 = stats(shuffle_within)
    m2, z2 = stats(shuffle_positional)
    return dict(inv=len(tf), nV=len(vs),
                Vmass=sum(tf[t] for t in vs) / sum(tf.values()),
                J=J, null_shuf=m1, z_shuf=z1, null_pos=m2, z_pos=z2)

def vset_stability(corpus, boots=25):
    vs = sukhotin(corpus)
    tf = Counter(t for s in corpus for t in s)
    js = []
    for _ in range(boots):
        bs = [random.choice(corpus) for _ in corpus]
        v2 = sukhotin(bs)
        inter = sum(tf[t] for t in vs & v2); union = sum(tf[t] for t in vs | v2)
        js.append(inter / union if union else 0.0)
    return sum(js) / len(js), min(js)

def repetition(corpus, reps=20):
    obs = sum(1 for s in corpus if len(set(s)) < len(s)) / len(corpus)
    tf = Counter(t for s in corpus for t in s)
    ty, w = zip(*tf.items())
    nl = [sum(1 for s in (random.choices(ty, weights=w, k=len(x)) for x in corpus)
              if len(set(s)) < len(s)) / len(corpus) for _ in range(reps)]
    mu = sum(nl) / len(nl)
    return obs, mu, obs / mu if mu else float("nan")

def geminate_rate(corpus):
    tot = sum(max(0, len(s) - 1) for s in corpus)
    idn = sum(1 for s in corpus for a, b in zip(s, s[1:]) if a == b)
    return idn, tot, idn / tot if tot else 0.0

def slot_profile(corpus, which):
    tf = Counter(t for s in corpus for t in s)
    sel = Counter(s[-1] if which == "fin" else s[0] for s in corpus)
    tot = sum(sel.values())
    return dict(types=len(sel), ratio=len(sel) / len(tf), cover80=cover80(sel),
                top1=sel.most_common(1)[0][1] / tot,
                top5=sum(n for _, n in sel.most_common(5)) / tot,
                H=ent(sel), H_inv=ent(tf))

def suffix_ladder(corpus, topn=20, minobs=4):
    """Dravidian is exclusively suffixing with rigid morpheme order. Among the
    frequent terminal-zone signs, order should be a strict partial order."""
    fin = Counter(s[-1] for s in corpus)
    T = [g for g, _ in fin.most_common(topn)]
    Ts = set(T)
    pre = Counter()
    for s in corpus:
        ks = [g for g in s if g in Ts]
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                if a != b:
                    pre[(a, b)] += 1
    sc = []
    for a, b in itertools.combinations(T, 2):
        f, r = pre[(a, b)], pre[(b, a)]
        if f + r >= minobs:
            sc.append(abs(f - r) / (f + r))
    dist = Counter(len([g for g in s if g in Ts]) for s in corpus)
    n = len(corpus)
    return dict(pairs=len(sc), antisym=sum(sc) / len(sc) if sc else float("nan"),
                t0=dist[0] / n, t1=dist[1] / n, t2=dist[2] / n,
                t3plus=sum(v for k, v in dist.items() if k >= 3) / n)

def rook_graph(corpus, keep, k=6):
    """CV syllabary prediction: the frame-substitution graph is a rook's graph
    K_c [] K_v -- each sign sits in exactly TWO maximal cliques (its consonant
    row and its vowel column) and any two cliques share <=1 node."""
    fr = defaultdict(Counter)
    for s in corpus:
        for i in range(len(s)):
            L = s[i - 1] if i > 0 else "^"
            R = s[i + 1] if i < len(s) - 1 else "$"
            if s[i] in keep:
                fr[(L, R)][s[i]] += 1
    pair = Counter()
    for _, mem in fr.items():
        for a, b in itertools.combinations(sorted(mem), 2):
            pair[(a, b)] += 1
    best = defaultdict(list)
    for (a, b), n in pair.items():
        best[a].append((n, b)); best[b].append((n, a))
    topk = {a: {b for _, b in sorted(v, reverse=True)[:k]} for a, v in best.items()}
    G = nx.Graph()
    for a, nb in topk.items():
        for b in nb:
            if a in topk.get(b, ()):                      # mutual top-k
                G.add_edge(a, b)
    G = G.subgraph([n for n in G if G.degree(n) > 0])
    if G.number_of_nodes() < 4:
        return None
    cl = [c for c in nx.find_cliques(G) if len(c) >= 3]
    per = Counter()
    for c in cl:
        for n in c:
            per[n] += 1
    ints = [len(set(a) & set(b)) for a, b in itertools.combinations(cl, 2)] or [0]
    return dict(nodes=G.number_of_nodes(), edges=G.number_of_edges(),
                deg=2 * G.number_of_edges() / G.number_of_nodes(),
                clust=nx.average_clustering(G), ncliq=len(cl),
                cliq_per_node=sum(per.values()) / max(1, len(per)),
                frac_nodes_le2=sum(1 for n in G if per[n] <= 2) / G.number_of_nodes(),
                mean_cliq=sum(len(c) for c in cl) / max(1, len(cl)),
                frac_int_le1=sum(1 for x in ints if x <= 1) / len(ints))

def frame_power(corpus):
    fr = defaultdict(Counter)
    for s in corpus:
        for i in range(len(s)):
            L = s[i - 1] if i > 0 else "^"
            R = s[i + 1] if i < len(s) - 1 else "$"
            fr[(L, R)][s[i]] += 1
    multi = [v for v in fr.values() if len(v) >= 2]
    return dict(frames=len(fr), multi=len(multi),
                ge3=sum(1 for v in multi if len(v) >= 3),
                ge5=sum(1 for v in multi if len(v) >= 5))

# ---------------------------------------------------------------------- main
def main():
    df, REAL = load_real()
    LENS = [len(s) for s in REAL]
    corpora = {}
    for nm, enc in [("ALPHABET", enc_alpha), ("SYLLABARY", enc_syll), ("LOGO", enc_logo)]:
        c, w = gen_corpus(enc, LENS)
        corpora[nm] = c
        print(f"{nm:<11} texts={len(c)} inv={len({t for s in c for t in s}):>4} "
              f"meanSigns={sum(len(s) for s in c)/len(c):.2f} meanWords={w:.2f}")
    corpora["REAL"] = REAL
    corpora["REAL_NONUM"] = [s for s in ([t for t in x if t not in NUMERALS] for x in REAL) if s]
    print(f"{'REAL':<11} texts={len(REAL)} inv={len({t for s in REAL for t in s}):>4} "
          f"meanSigns={sum(len(s) for s in REAL)/len(REAL):.2f}")

    print("\n=== A. SUKHOTIN J, full inventory and frequent core (n>=20) ===")
    print(f"{'corpus':<11} {'set':<5} {'inv':>4} {'|V|':>4} {'Vmass':>6} {'J':>6} "
          f"{'nullS':>6} {'zS':>6} {'nullP':>6} {'zP':>6}")
    for nm, c in corpora.items():
        for tag, sub in [("FULL", [s for s in c if len(s) >= 3]),
                         ("CORE", restrict(c, core_min(c)))]:
            r = sukhotin_block(sub)
            print(f"{nm:<11} {tag:<5} {r['inv']:>4} {r['nV']:>4} {r['Vmass']:>6.3f} "
                  f"{r['J']:>6.3f} {r['null_shuf']:>6.3f} {r['z_shuf']:>6.1f} "
                  f"{r['null_pos']:>6.3f} {r['z_pos']:>6.1f}")

    print("\n=== B. V-set stability (bootstrap mass-Jaccard) ===")
    for nm, c in corpora.items():
        m, lo = vset_stability(restrict(c, core_min(c)))
        print(f"  {nm:<11} mean={m:.3f} min={lo:.3f}")

    print("\n=== C. Within-text repetition vs iid-unigram null ===")
    for nm, c in corpora.items():
        o, n, r = repetition(c)
        print(f"  {nm:<11} obs={o:.3f} iid={n:.3f} ratio={r:.2f}")

    print("\n=== D. Adjacent-identical (geminate) rate ===")
    for nm, c in corpora.items():
        i, t, r = geminate_rate(c)
        print(f"  {nm:<11} {i}/{t} = {r:.4f}")

    print("\n=== E. Final and initial slot ===")
    for which in ("fin", "ini"):
        print(f"  -- {which} --")
        for nm, c in corpora.items():
            p = slot_profile(c, which)
            print(f"  {nm:<11} types={p['types']:>4} /inv={p['ratio']:.2f} "
                  f"cover80={p['cover80']:>3} top1={p['top1']:.3f} top5={p['top5']:.3f} "
                  f"H={p['H']:.2f}")

    print("\n=== F. Suffix ladder / terminal multiplicity ===")
    for nm, c in corpora.items():
        r = suffix_ladder(c)
        print(f"  {nm:<11} pairs={r['pairs']:>3} antisym={r['antisym']:.3f} "
              f"terminals/text 0:{r['t0']:.2f} 1:{r['t1']:.2f} 2:{r['t2']:.2f} 3+:{r['t3plus']:.2f}")

    print("\n=== G. Rook's-graph (vowel-echo) test ===")
    for nm, c in corpora.items():
        r = rook_graph(c, core_min(c))
        print(f"  {nm:<11} {r}")

    print("\n=== H. Frame power (raw material for grid methods) ===")
    for nm, c in corpora.items():
        print(f"  {nm:<11} {frame_power(c)}")

if __name__ == "__main__":
    main()
