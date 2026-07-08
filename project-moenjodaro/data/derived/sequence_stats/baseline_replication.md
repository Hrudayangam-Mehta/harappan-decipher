# Baseline replication

| view | N | tokens | types | mean len | Zipf | H1 | H(n|n-1) | hapax | uniq | uniq-null | non-rep |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A_all | 3641 | 13786 | 651 | 3.786 | -1.485 | 6.826 | 4.146 | 0.293 | 0.8322 | 0.9097 | 0.9003 |
| B_complete | 1410 | 6403 | 539 | 4.541 | -1.345 | 6.954 | 3.757 | 0.39 | 0.9277 | 0.9802 | 0.9428 |
| C_unique_texts | 3257 | 12818 | 651 | 3.936 | -1.47 | 6.891 | 4.153 | 0.303 | 0.9303 | 0.9341 | 0.8999 |
| D_complete_unique | 1323 | 6106 | 539 | 4.615 | -1.332 | 6.963 | 3.762 | 0.401 | 0.9887 | 0.9848 | 0.9402 |

Targets: Zipf -1.49 · H(n|n-1) 3.23 bits · mean 4.4 · hapax 33% · uniqueness 98.3% (Kriger MD-unicorn subset).
