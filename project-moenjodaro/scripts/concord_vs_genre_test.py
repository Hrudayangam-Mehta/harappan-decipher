"""P2 — THE REGISTERED A6 FALSIFIER (panel-demanded, both schools).

Question: is the choice of terminal sign driven by the OBJECT GENRE (operator
reading: different document types close differently) or by CONCORD with the
preceding sign-class (suffix reading: agglutinative morphotactics select the
suffix from the stem)?

Method: conditional mutual information with stratified permutation nulls.
  I(T; LEFT | GENRE): permute T within genre strata      -> concord signal
  I(T; GENRE | LEFT): permute T within left-class strata -> genre signal
Terminals tested: G740, G400, G520, G390 (the four biggest closers).
Left classes: NUM, CRESC, NOUN(fish/leaf/bird), HEADER(lens), PERSON, JARFAM, OTHER.
Genres: SEAL, TAB, POT, TAG, UC, OTHER.
"""
import json, math, os, random, sys
from collections import Counter
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) >= 2]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

NUM = {"G001","G002","G003","G004","G005","G006","G007","G031","G032","G033","G034","G035","G036","G041","G013","G015","G016","G017","G018","G019","G055","G056"}
CRESC = {"G890","G892","G893","G896","G897","G900","G904","G905","G906","G908","G909","G798"}
NOUN = {"G219","G220","G231","G233","G235","G240","G242","G243","G255","G803","G806","G840","G845","G415","G416","G705","G706","G388","G384"}
HEADER = {"G817","G820","G861","G920","G550","G692","G503","G790","G368","G365","G575","G850"}
PERSON = {"G090","G100","G140","G151","G154","G156","G125","G142"}
JARFAM = {"G740","G741","G742","G760"}
TERMS = ["G740", "G400", "G520", "G390"]

def lclass(t):
    for name, s in (("NUM",NUM),("CRESC",CRESC),("NOUN",NOUN),("HEADER",HEADER),("PERSON",PERSON),("JARFAM",JARFAM)):
        if t in s: return name
    return "OTHER"

rows = []
for _, r in df.iterrows():
    s = r["_d"]
    if len(s) < 2 or s[-1] not in TERMS:
        continue
    rows.append((s[-1], lclass(s[-2]), r["Object_Type"].split(":")[0] or "OTHER"))
n = len(rows)
T = [x[0] for x in rows]; L = [x[1] for x in rows]; G = [x[2] for x in rows]

def cond_mi(t, x, z):
    """I(T;X|Z) in bits."""
    cz, ctz, cxz, ctxz = Counter(), Counter(), Counter(), Counter()
    for ti, xi, zi in zip(t, x, z):
        cz[zi]+=1; ctz[(ti,zi)]+=1; cxz[(xi,zi)]+=1; ctxz[(ti,xi,zi)]+=1
    N = len(t); mi = 0.0
    for (ti, xi, zi), c in ctxz.items():
        p = c/N
        mi += p * math.log2((c * cz[zi]) / (ctz[(ti,zi)] * cxz[(xi,zi)]))
    return mi

def perm_null(t, x, z, n_perm=500, seed=9):
    """permute t WITHIN strata of z."""
    rng = random.Random(seed)
    idx_by = {}
    for i, zi in enumerate(z):
        idx_by.setdefault(zi, []).append(i)
    obs = cond_mi(t, x, z)
    nulls = []
    t2 = list(t)
    for _ in range(n_perm):
        for zi, idxs in idx_by.items():
            vals = [t[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                t2[i] = v
        nulls.append(cond_mi(t2, x, z))
    import statistics
    mu, sd = statistics.mean(nulls), statistics.pstdev(nulls) or 1e-9
    p = sum(1 for v in nulls if v >= obs) / n_perm
    return obs, mu, sd, (obs-mu)/sd, p

concord = perm_null(T, L, G)   # I(T; LEFT | GENRE), null permutes T within genre
genre = perm_null(T, G, L)     # I(T; GENRE | LEFT), null permutes T within left-class

res = {
  "n_texts": n,
  "I_T_LEFT_given_GENRE": {"obs_bits": round(concord[0],4), "null_mean": round(concord[1],4),
                             "z": round(concord[3],1), "p": concord[4]},
  "I_T_GENRE_given_LEFT": {"obs_bits": round(genre[0],4), "null_mean": round(genre[1],4),
                             "z": round(genre[3],1), "p": genre[4]},
  "terminal_by_leftclass": {t: dict(Counter(l for tt,l,_ in rows if tt==t).most_common()) for t in TERMS},
  "terminal_by_genre": {t: dict(Counter(g for tt,_,g in rows if tt==t).most_common()) for t in TERMS},
  "interpretation_rule": "suffix/concord reading predicts LEFT>>GENRE; operator reading predicts GENRE>>LEFT; both significant = mixed system",
}
json.dump(res, open(os.path.join(ROOT, "data/derived/sequence_stats/concord_vs_genre.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
