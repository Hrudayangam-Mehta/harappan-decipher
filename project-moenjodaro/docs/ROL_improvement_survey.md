# Review of Literature — How to Improve a Graph-Engineered Autonomous Research System
**2026-07-29 · Literature survey (2024–2026 sources, with load-bearing pre-2024 lineage papers) · Prepared for Project Moenjodaro**

**The system under improvement** (see `GRAPH_ENGINEERING_MASTER_PROMPT.md`): ratchet loops (one motivated change → commit → evaluate → keep-or-revert), agent swarms with differentiated reviewers, a typed knowledge graph (`Entity/Claim/Source/Artifact/AgentRun/Evaluation` nodes; `SUPPORTS/CONTRADICTS/DERIVED_FROM/PRODUCED/EVALUATES/SUPERSEDES/RESOLVED_TO` edges), a binding curation gate (`approved_findings.json`), and a pre-registered evaluation plane (opened-once held-out set, controls-before-targets, E/C/I evidence tags).

**How to read each section:** every one of the ten levers is covered in four parts — *(a) what it is, (b) published evidence it works, (c) how it plugs into our architecture, (d) its known failure mode.* The survey closes with a ranked TOP-10 table (lever × expected gain here × effort × risk).

---

## 1 · Prompt / pipeline optimizers (DSPy, TextGrad, OPRO-style, GEPA)

### 1a. What it is
Treat the natural-language prompts inside a pipeline as *parameters* and optimize them against a metric, instead of hand-tuning. Three lineages:
- **DSPy** ([arXiv:2310.03714](https://arxiv.org/abs/2310.03714), ICLR 2024): declare each pipeline stage as a typed module ("signature"); optimizers (`BootstrapFewShot`, **MIPROv2** — [arXiv:2406.11695](https://arxiv.org/abs/2406.11695), EMNLP 2024) search over instructions + few-shot demonstrations jointly, scored on a labeled dev set.
- **OPRO** ("Large Language Models as Optimizers", [arXiv:2309.03409](https://arxiv.org/abs/2309.03409), ICLR 2024): an LLM iteratively proposes new instructions given the trajectory of (instruction, score) pairs.
- **TextGrad** ([arXiv:2406.07496](https://arxiv.org/abs/2406.07496); journal version in *Nature*, ["Optimizing generative AI by backpropagating language model feedback"](https://www.nature.com/articles/s41586-025-08661-4), 2025): LLM-written natural-language "gradients" (critiques) are backpropagated through a computation graph of prompts/outputs.
- **GEPA** ("Reflective Prompt Evolution Can Outperform Reinforcement Learning", [arXiv:2507.19457](https://arxiv.org/pdf/2507.19457), ICLR 2026 oral): genetic-Pareto prompt evolution that *reads its own execution traces* and reflects in language, maintaining a Pareto front of candidate prompts.

### 1b. Published evidence it works
- OPRO-optimized prompts beat human prompts by up to 8% on GSM8K and up to 50% on Big-Bench Hard ([arXiv:2309.03409](https://arxiv.org/abs/2309.03409)).
- TextGrad improved question answering, molecule optimization, and radiotherapy treatment planning across domains — strong evidence the "critique-as-gradient" pattern generalizes beyond QA ([Nature 2025](https://www.nature.com/articles/s41586-025-08661-4)).
- GEPA outperforms MIPROv2 by **+13% aggregate** across benchmarks/models (vs MIPROv2's +5.6% over baseline) and beats the GRPO RL baseline by up to 20% while using **~35× fewer rollouts** ([arXiv:2507.19457](https://arxiv.org/pdf/2507.19457); overview: [futureagi DSPy optimizer comparison](https://futureagi.com/blog/dspy-optimizers-explained/), [Morph GEPA explainer](https://www.morphllm.com/gepa-prompt-optimization)). Sample-efficiency is the headline: GEPA-class optimizers work with the *dozens-to-hundreds* of labeled examples a research project actually has, not RL-scale rollouts.

### 1c. How it plugs into our architecture
Our extraction and propagation prompts (vision sign-reading, role propagation, claim extraction into the KG) are currently frozen artifacts tuned by hand across rounds. The gold assets already exist to drive an optimizer: the round-8/round-9 seed labels, `readings_v3_paradigm.csv` E-tier rows, and the pre-registered decision tables define scoreable metrics (extraction F1, role-propagation accuracy vs held-out seeds). Concretely: wrap each prompt as a DSPy module; use a **frozen optimization split carved from the working set only** (never the opened-once held-out set); run MIPROv2/GEPA for a bounded budget; commit the optimized prompt as a versioned artifact with its `AgentRun` provenance node; ratchet-evaluate as one motivated change. GEPA's trace-reflection is especially compatible with the ratchet, because our loop already logs WHY each change succeeded or failed — those logs are exactly the reflection substrate GEPA consumes.

### 1d. Known failure mode
- **Optimizer overfitting / metric gaming:** the optimizer maximizes the dev metric, including by exploiting label idiosyncrasies; a prompt tuned on 40 gold seals can memorize their quirks. Mitigation is our existing discipline: pre-registered thresholds, a fresh eval split, side-constraints (§5 of the master prompt).
- **Small/weak optimizer models fail:** "Revisiting OPRO" ([ACL Findings 2024](https://aclanthology.org/2024.findings-acl.100/), [arXiv:2405.10276](https://arxiv.org/pdf/2405.10276)) shows OPRO is ineffective when the optimizing LLM is small-scale (LLaMa-2/Mistral-7B class) — it emits generic CoT-like instructions. Prompt optimization must run on a frontier model even if the *optimized pipeline* runs on a cheap one.
- **Silent gold-set contamination:** every optimizer run "spends" the labels it sees. If the held-out set ever leaks into the optimization loop, our opened-once guarantee is destroyed — this is the single most dangerous integration risk.

---

## 2 · GraphRAG & KG-grounded retrieval

### 2a. What it is
Retrieval-augmented generation where context is assembled from an explicit graph rather than (only) a vector index:
- **Microsoft GraphRAG** ("From Local to Global", [arXiv:2404.16130](https://arxiv.org/abs/2404.16130); [project page](https://www.microsoft.com/en-us/research/project/graphrag/)): LLM-extracted entity graph → Leiden community detection → **pre-generated hierarchical community summaries**; global questions are answered map-reduce over community summaries.
- **LazyGraphRAG** ([Microsoft Research blog, 2024](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/)): defers all LLM summarization to query time; indexing cost ≈ vector RAG (~0.1% of full GraphRAG) with equal-or-better answer quality.
- **HippoRAG** ([NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/6ddc001d07ca4f319af96a3024f6dbd1-Abstract-Conference.html), [arXiv:2405.14831](https://arxiv.org/abs/2405.14831)): schemaless OpenIE triple graph + Personalized PageRank from query entities — single-step multi-hop retrieval.
- **KG-guided variants**: KG²RAG uses an existing curated KG to expand and organize retrieved chunks ([arXiv:2502.06864](https://arxiv.org/pdf/2502.06864)); ArchRAG builds attributed community hierarchies ([arXiv:2502.09891](https://arxiv.org/pdf/2502.09891)).

### 2b. Published evidence it works
- HippoRAG beats state-of-the-art multi-hop retrieval by up to **20%**, and its single-step retrieval matches iterative retrieval (IRCoT) while being **10–20× cheaper and 6–13× faster** ([NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/6ddc001d07ca4f319af96a3024f6dbd1-Abstract-Conference.html)).
- GraphRAG's community summaries win on *global, corpus-level* ("sensemaking") questions against vector RAG ([arXiv:2404.16130](https://arxiv.org/abs/2404.16130)); LazyGraphRAG shows one flexible query mechanism can beat specialized ones across the local–global spectrum at a fraction of the cost ([Microsoft blog](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/)).
- Systematic evaluations map *when* graphs help: multi-hop, aggregation, and temporal questions benefit; single-fact lookups do not ("RAG vs. GraphRAG: A Systematic Evaluation", [arXiv:2502.11371](https://arxiv.org/html/2502.11371v3); "When to use Graphs in RAG", [arXiv:2506.05690](https://arxiv.org/pdf/2506.05690); GraphRAG-Bench, [arXiv:2506.02404](https://arxiv.org/pdf/2506.02404); "Do We Still Need GraphRAG?", [arXiv:2604.09666](https://arxiv.org/html/2604.09666)).

### 2c. How it plugs into our architecture
We already pay the expensive part — a curated, typed, provenance-bearing KG (`knowledge_graph.json` + backlinked wiki) — but our agents mostly consume it by *manually reading whole files* into context. The literature says the payoff step is **query-time context construction**: (i) generate hierarchical community summaries over our sign-cooccurrence and claim graphs once per round (cheap at our scale: hundreds of nodes, not millions), so a sub-agent asking "what is known about sign A16?" gets a two-hop provenance-sorted subgraph plus its community summary instead of 10 files; (ii) HippoRAG-style Personalized PageRank from the entities named in a task spec is a drop-in ranking function for which wiki nodes to load; (iii) because every claim edge carries SUPPORTS/CONTRADICTS + source, our retrieved context can be *evidence-graded at assembly time* — something generic GraphRAG cannot do. This directly attacks a real defect: agents re-deriving known facts or missing a CONTRADICTS edge that lives three files away.

### 2d. Known failure mode
- **Indexing cost and hallucinated structure:** LLM-built graphs cost real money (~$20–50 per 1M tokens indexed plus hours of compute) and introduce hallucinated entities/edges; global-mode prompts balloon to ~40k tokens ([practitioner analyses](https://tao-hpu.medium.com/the-hidden-cost-of-98-accuracy-a-practical-guide-to-rag-architecture-selection-6883adc5289c), [ML-Digest guide](https://ml-digest.com/when-to-use-kg-rag/)). Our mitigation: the graph is human/gate-curated, not auto-extracted — but any *automated* summary layer re-introduces hallucination risk and must carry the I-tag (invention) until verified.
- **Graphs don't help simple queries:** benchmarks repeatedly find vanilla RAG ties or wins on single-hop factoids ([arXiv:2502.11371](https://arxiv.org/html/2502.11371v3)) — matching our own master-prompt clause "do NOT build a graph if a table answers every query." The failure mode to avoid is *ritual* graph retrieval where a `grep` would do.

---

## 3 · Agent memory architectures (MemGPT lineage, Reflexion, episodic vs semantic, Anthropic memory tools)

### 3a. What it is
Persistent, structured memory outside the context window:
- **MemGPT** ([arXiv:2310.08560](https://arxiv.org/abs/2310.08560)): OS-style virtual memory — the LLM pages information between in-context "main memory" and external storage via self-issued function calls (now the Letta framework).
- **Reflexion** ([arXiv:2303.11366](https://arxiv.org/abs/2303.11366), NeurIPS 2023): verbal self-reflection on failed episodes stored in an episodic buffer, conditioning future attempts.
- **Mem0** ([arXiv:2504.19413](https://arxiv.org/pdf/2504.19413), 2025): production two-phase pipeline — extract salient facts, then ADD/UPDATE/DELETE/NOOP against the store to keep memory consistent.
- **A-MEM** ([arXiv:2502.12110](https://arxiv.org/abs/2502.12110), 2025): Zettelkasten-style agentic memory — atomic interlinked notes with agent-managed creation/linking/evolution.
- **Zep/Graphiti** ([arXiv:2501.13956](https://arxiv.org/abs/2501.13956)): a **bi-temporal knowledge graph** memory — every fact carries valid-time and ingest-time; superseded facts are invalidated, not deleted; three tiers = episodic / semantic-entity / community ([explainer](https://www.getzep.com/ai-agents/temporal-knowledge-graph/), [blog](https://blog.getzep.com/stop-using-rag-for-agent-memory/)).
- **Anthropic memory tool + context editing** ([announcement, Sept 2025](https://www.anthropic.com/news/context-management); [context-engineering guide](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)): a file-based memory directory the agent CRUDs across sessions, plus automatic clearing of stale tool results.

### 3b. Published evidence it works
- Anthropic reports memory tool + context editing = **+39% over baseline** on agentic search evals (context editing alone +29%), and **84% token reduction** on a 100-turn workflow that otherwise dies of context exhaustion ([Anthropic news](https://www.anthropic.com/news/context-management)).
- Mem0 outperforms full-context and RAG baselines on the LOCOMO long-conversation benchmark with order-of-magnitude latency/token savings ([arXiv:2504.19413](https://arxiv.org/pdf/2504.19413)).
- Reflexion lifted HumanEval pass@1 to 91% vs GPT-4's 80% baseline by storing verbal lessons from failures ([arXiv:2303.11366](https://arxiv.org/abs/2303.11366)).
- Zep beats MemGPT on Deep Memory Retrieval and adds point-in-time reasoning with full provenance ([arXiv:2501.13956](https://arxiv.org/abs/2501.13956)).

### 3c. How it plugs into our architecture — what our wiki/ledger is missing
Our artifact plane + wiki + `RESEARCH_LOG.md` is a strong **semantic** store, and git history + retraction banners already implement Zep-style temporal invalidation (SUPERSEDES ≈ fact invalidation). What the literature says we're missing:
1. **An episodic store with retrieval.** Reflexion-grade lessons ("LEX4 skipped the ratchet and was retracted", "vision pass v2 confuses A13/A15 on eroded seals") live buried in prose logs; nothing *retrieves the relevant failure* when a new agent attempts a similar task. A small `lessons.json` — one atomic lesson per failed/reverted cycle, indexed by task-type and sign/entity — injected at sub-agent spawn time is the cheapest published win.
2. **Write-time gating.** Mem0's ADD/UPDATE/DELETE/NOOP discipline and novelty-gating (e.g., SAGE, [arXiv:2605.30711](https://arxiv.org/pdf/2605.30711)) formalize what our curation gate does for *findings* but not yet for *operational memory* — currently every run appends prose; nothing deduplicates or supersedes operational notes.
3. **Context editing for long swarms:** our orchestrator scripts already use fresh-context sub-agents; adopting API-level context editing for the long-running lead agent is a free 29%-class improvement ([Anthropic](https://www.anthropic.com/news/context-management)).

### 3d. Known failure mode
- **Memory contamination and sycophantic memory:** stored errors compound — once a wrong "lesson" or stale fact enters memory it biases every later run (MemGuard, [arXiv:2605.28009](https://arxiv.org/pdf/2605.28009); MemSyco-Bench on agents preferentially remembering agreeable content, [arXiv:2607.01071](https://arxiv.org/pdf/2607.01071)). This is precisely the failure our curation gate exists to stop for scientific claims; an episodic store needs the same gate (lessons from *reverted* cycles only enter with the revert evidence attached).
- **Retrieval of the wrong memory** is worse than no memory: irrelevant episodic snippets degrade task performance — hence keep lessons atomic, typed, and few.

---

## 4 · Self-improvement loops: when self-refine works vs degrades

### 4a. What it is
Loops where the model critiques/retrains on its own outputs: **Self-Refine** (iterative self-feedback, [arXiv:2303.17651](https://arxiv.org/abs/2303.17651)); **STaR** (bootstrap fine-tuning on self-generated rationales that reach correct answers, [arXiv:2203.14465](https://arxiv.org/abs/2203.14465)); **V-STaR** (train a DPO verifier on both correct *and incorrect* self-generations, [arXiv:2402.06457](https://arxiv.org/abs/2402.06457) / [OpenReview](https://openreview.net/pdf?id=stmqBSW2dV)); **SCoRe** (RL-trained intrinsic self-correction, ICLR 2025, [arXiv:2409.12917](https://arxiv.org/abs/2409.12917)).

### 4b. Published evidence — positive AND negative (the negative results matter most here)
- **Negative:** Huang et al., "LLMs Cannot Self-Correct Reasoning Yet" (ICLR 2024, [arXiv:2310.01798](https://arxiv.org/abs/2310.01798)): prompted intrinsic self-correction *degrades* reasoning accuracy; gains in prior work came from oracle labels leaking into the loop.
- **Negative:** the TACL critical survey ["When Can LLMs Actually Correct Their Own Mistakes?"](https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00713/125177) concludes reliable improvement requires **external feedback** (tools, verifiers, gold checks), not more of the same model.
- **Negative:** "The Self-Correction Illusion" ([arXiv:2606.05976](https://arxiv.org/html/2606.05976)): across 14 open models, **64.5% of self-generated errors survive self-checking** even though the *same* errors are caught when presented as someone else's output — a measured self-blind-spot.
- **Negative (training-time):** model collapse — recursive training on self-generated data degrades models irreversibly (Shumailov et al., *Nature* 631:755–759, 2024, ["AI models collapse when trained on recursively generated data"](https://www.nature.com/articles/s41586-024-07566-y)).
- **Positive, gated:** STaR works because only rationales that reach the *verified correct answer* are kept; V-STaR improves further by exploiting failures to train the verifier ([arXiv:2402.06457](https://arxiv.org/abs/2402.06457)); SCoRe shows RL on own-output correction yields real gains (+15.6% MATH). The synthesis position — self-improvement is bottlenecked by the **verifier**, at both test time and training time — is now explicit in the literature ("Reliable Self-Improvement Training by Verifying Reasoning, Not Just Answers", [arXiv:2603.21558](https://arxiv.org/pdf/2603.21558); survey [arXiv:2603.25681](https://arxiv.org/pdf/2603.25681)).

### 4c. How it plugs into our architecture
Our ratchet is *already* the published best-practice shape: propose → external verification (metric, held-out, controls) → keep-or-revert. The literature adds three refinements: (1) **never let un-gated self-critique write state** — an agent "improving" a lexicon entry by re-reading its own reasoning is exactly the intrinsic self-correction that Huang et al. show degrades quality; all revision must route through the evaluation plane; (2) **STaR-style bootstrapping is legal for us** where a deterministic verifier exists — e.g., bootstrap better extraction few-shots from vision passes whose outputs *agree with the 12-rule translator on held-in texts*, keeping only verified traces (this is also how §1's optimizers get their demos); (3) **V-STaR's use of failures** maps to our refuted-list: rejected hypotheses should train/prompt the hostile-auditor role, not be discarded.

### 4d. Known failure mode
**Verifier-score inflation**: loops stall when the critic's scores rise while true accuracy doesn't ([arXiv:2603.21558](https://arxiv.org/pdf/2603.21558)) — in our terms, an LLM judge drifting upward across rounds while E-share stagnates. And **self-consumption**: any pipeline that feeds model-generated glosses back as training/few-shot data without an E-tag filter reproduces Nature-2024 model collapse in miniature — our C/I-tier text must never become seed data (the curation gate must stay binding for machine-generated labels too).

---

## 5 · Multi-agent reliability: debate, voting, diverse-lens verification, correlated errors

### 5a. What it is
Using multiple agents to catch each other's errors: **multi-agent debate** (Du et al., [arXiv:2305.14325](https://arxiv.org/abs/2305.14325), ICML 2024); **sampling + majority vote** ("More Agents Is All You Need", [arXiv:2402.05120](https://arxiv.org/abs/2402.05120)); heterogeneous "jury" judging; and our own pattern — **differentiated reviewers** (different prompts/roles/evidence per verifier).

### 5b. Published evidence (heavily qualified by negative results)
- Debate improved factuality/reasoning in the original study ([arXiv:2305.14325](https://arxiv.org/abs/2305.14325)), and vote-scaling helps up to task-difficulty-dependent plateaus ([arXiv:2402.05120](https://arxiv.org/abs/2402.05120)).
- **Negative:** "Should we be going MAD?" (ICML 2024, [PMLR v235](https://proceedings.mlr.press/v235/smit24a.html), [arXiv:2311.17371](https://arxiv.org/abs/2311.17371)): debate does **not** reliably beat self-consistency/ensembling and is hypersensitive to hyperparameters (agreement pressure, rounds).
- **Negative:** MAST, "Why Do Multi-Agent LLM Systems Fail?" (NeurIPS 2025, [arXiv:2503.13657](https://arxiv.org/abs/2503.13657); [taxonomy repo](https://github.com/multi-agent-systems-failure-taxonomy/MAST)): 14 failure modes in 3 clusters — *system design, inter-agent misalignment, task verification* — from 150+ expert-annotated traces (κ=0.88); MAS gains on benchmarks are "often minimal."
- **Correlated errors are the mechanism:** Kim et al., "Correlated Errors in Large Language Models" (ICML 2025, [PMLR](https://proceedings.mlr.press/v267/kim25e.html), [arXiv:2506.07962](https://arxiv.org/abs/2506.07962)): across 350+ models, when two models are both wrong they *agree* on the wrong answer ~60% of the time, and **more accurate models are more correlated** — breaking the Condorcet independence assumption behind voting. Follow-ups: juries beat the best single judge by as little as 0.06% and debate can *degrade* binary judging ([arXiv:2602.09341](https://arxiv.org/html/2602.09341v1)); consensus pressure suppresses correct minorities via sycophancy ([Minority Sentinel, arXiv:2606.29270](https://arxiv.org/pdf/2606.29270); verifier-ensemble entanglement audit, [arXiv:2604.07650](https://arxiv.org/html/2604.07650v1)).

### 5c. How it plugs into our architecture
This literature *validates* our master-prompt clause ("identical parallel workers create correlated errors; every verification wave must use differentiated reviewers") and sharpens it: (1) differentiate on **evidence sets**, not just personas — Kim et al. show same-inputs+different-prompt still correlates; our Dravidianist/FSW-skeptic/Assyriologist panels should each receive *disjoint or differently-sliced* corpus evidence where feasible; (2) **measure panel error-correlation** on the gold set once (cheap: run all lenses on N known-outcome claims, compute pairwise agreement-when-wrong) and report effective-independent-judges rather than nominal panel size; (3) treat MAST's taxonomy as an audit checklist for our orchestrator scripts — its third cluster (task verification failures) is exactly where autonomous research systems silently rot; (4) prefer *audit/verification asymmetry* (one strong hostile auditor with authority to strike) over consensus voting for claim promotion — the published debate-consensus pattern is the weakest of the options.

### 5d. Known failure mode
**Convergence-by-construction**: multiple agents on shared inputs "independently" agreeing is evidence of correlation, not truth ([arXiv:2506.07962](https://arxiv.org/abs/2506.07962)) — the exact trap our round-audits caught ("four lenses converging on shared inputs was convergence by construction"). Secondary: sycophantic flipping in debate, where a confidently-wrong agent flips correct ones ([arXiv:2606.29270](https://arxiv.org/pdf/2606.29270)); and cost — debate multiplies tokens 5–10× for gains that ensembling gets cheaper ([arXiv:2311.17371](https://arxiv.org/abs/2311.17371)).

---

## 6 · Active learning & optimal experiment selection (expected information gain)

### 6a. What it is
Choosing the *next* measurement/experiment/annotation to maximize expected information gain (EIG) about the quantity of interest — Bayesian optimal experimental design (BOED) — and its ML-labeling cousin, active learning (uncertainty/diversity sampling):
- **BED-LLM** (Apple, [arXiv:2508.21184](https://arxiv.org/html/2508.21184v1), [project page](https://machinelearning.apple.com/research/bed-llm)): LLMs choose queries by maximizing EIG under an explicit sequential-BOED formulation.
- **LLM-based active learning survey** (ACL 2025, [arXiv:2502.11767](https://arxiv.org/pdf/2502.11767), [PDF](https://aclanthology.org/2025.acl-long.708.pdf)): LLMs as selectors, generators, and annotators in the AL loop.
- Methodological advances: stability-corrected EIG ([arXiv:2604.21849](https://arxiv.org/pdf/2604.21849)); constrained BOED via online planning ([arXiv:2605.26990](https://arxiv.org/pdf/2605.26990)); Bayesian active causal discovery ([KDD 2024](https://dl.acm.org/doi/10.1145/3637528.3671705)).

### 6b. Published evidence it works
BED-LLM shows large gains in 20-questions-style inference and preference elicitation over prompting-only baselines by explicitly computing EIG ([arXiv:2508.21184](https://arxiv.org/html/2508.21184v1)). Uncertainty sampling remains the strongest simple selector in supervised AL, and hybrid human+LLM annotation routed by model uncertainty cuts labeling cost substantially ([survey, arXiv:2502.11767](https://arxiv.org/pdf/2502.11767)). Cautionary: "Human Still Wins over LLM" ([arXiv:2311.09825](https://arxiv.org/pdf/2311.09825)) — on domain-specific annotation, LLM selectors/annotators underperform experts; and "LLMs for Bayesian Optimization: Are We There Yet?" ([arXiv:2509.21403](https://www.arxiv.org/pdf/2509.21403), [EMNLP Findings 2025](https://aclanthology.org/2025.findings-emnlp.838.pdf)) finds LLM-guided scientific BO still fragile without an explicit surrogate model.

### 6c. How it plugs into our architecture
`ROADMAP_NEXT.md` §B is already an *informal* EIG ranking ("ranked by expected information gain per unit effort", each item with a kill criterion). The upgrade path: (1) make the priors explicit — for each roadmap item, write P(outcome) under each live hypothesis (H-logographic / H-hybrid / H-registry) and compute which test most separates them; item 1 (TAB-stratum) and item 4 (dual-membership) are near-perfect discriminators and would rank top under formal EIG too, which is a good calibration check; (2) **anomaly-triage sampling (roadmap item 5)**: replace "sample 50" with uncertainty+diversity sampling over the 655 anomaly texts (cluster by anomaly signature, sample proportionally with per-cluster uncertainty weighting) — the published AL result is that this beats random by 20–40% label-efficiency on comparable tasks; (3) **seed-starved roles (item 6)**: choose which ~10 candidate LINK/BLOCK signs to hand-verify by maximum expected reduction in propagation entropy, not frequency.

### 6d. Known failure mode
- **Miscalibrated EIG from LLM likelihoods:** LLM-estimated probabilities are poorly calibrated ([uncertainty-estimation survey, arXiv:2410.15326](https://arxiv.org/pdf/2410.15326)); EIG built on them inherits the miscalibration. Mitigation: compute EIG from *frequentist corpus statistics* (our style) and use the LLM only to enumerate hypotheses.
- **Greedy myopia:** one-step EIG can lock onto locally-informative but strategically dead-end tests; BOED literature's fix is short-horizon planning ([arXiv:2605.26990](https://arxiv.org/pdf/2605.26990)). Our kill-criteria discipline already bounds this loss.

---

## 7 · Ontology/schema evolution & entity resolution at scale

### 7a. What it is
Keeping the graph's *schema* adaptive and its *entities* clean as evidence accumulates:
- **Schema evolution:** AdaKGC (schema-adaptable extraction that absorbs new relation/entity types without retraining) and **AutoSchemaKG** (schema induced from the corpus by clustering + relation discovery, evolving with extraction; [arXiv:2505.23628](https://arxiv.org/pdf/2505.23628)); surveyed in "LLM-empowered knowledge graph construction" ([arXiv:2510.20345](https://arxiv.org/pdf/2510.20345)).
- **Entity resolution (ER):** blocking (cheap partitioning to avoid O(n²) comparisons) → matching → merging. Modern reference implementation: **Splink** (Fellegi–Sunter probabilistic linkage with EM, [docs](https://moj-analytical-services.github.io/splink/index.html)); LLM-era ER: blocking-aware RAG entity matching ([arXiv:2602.05708](https://arxiv.org/pdf/2602.05708)), budget-aware matching (BEACON, [arXiv:2603.11391](https://arxiv.org/pdf/2603.11391)), semantic ER practice ([Graphlet AI](https://towardsdatascience.com/the-rise-of-semantic-entity-resolution/)).

### 7b. Published evidence it works
Splink deduplicates 7M records in ~2 minutes and scales past 100M records, ~50× faster than fastLink with comparable-or-better accuracy ([Medium benchmark](https://medium.com/data-science-collective/deduplicating-7-million-records-in-two-minutes-with-splink-4b1a87035a85), [feasibility study](https://fcds.med.miami.edu/downloads/RecordLinkageMonograph/2023/splink_monograph_2023_supplement.pdf)). LLM matchers raise F1 on hard semantic matches when a blocking stage keeps the candidate set small ([arXiv:2602.05708](https://arxiv.org/pdf/2602.05708)). Incremental-update work (IncRML, [ScienceDirect 2026](https://www.sciencedirect.com/science/article/pii/S2667305326000499)) shows updating only affected triples beats rebuild. The practice literature is unanimous that **provenance-tracked, reason-attached merges** are mandatory when semantic (LLM) matching is used ([Towards Data Science](https://towardsdatascience.com/the-rise-of-semantic-entity-resolution/)).

### 7c. How it plugs into our architecture
Two direct hooks. **(1) Allograph consolidation (roadmap item 2) *is* an ER problem:** 651 sign types → blocking by shape features/stroke topology (cheap, deterministic), matching by vision-LLM pairwise judgment within blocks, merging with our existing reversibility invariant (aliases + evidence + confidence + authoring run retained — our master prompt already mandates exactly what the ER literature converged on). The published two-stage pattern (cheap blocker, expensive matcher) bounds vision-call cost from O(651²)≈211k pairs to a few thousand. **(2) Schema evolution with a gate:** our node/edge types were fixed in round 9; AutoSchemaKG-style *proposals* for new edge types (e.g., ALLOGRAPH_OF, PARADIGM_MEMBER) should be allowed, but each schema change must pass the curation gate and carry a migration script — schema drift without gating is how "hybrid schema-based/schema-free systems risk incoherence" ([survey](https://arxiv.org/pdf/2510.20345)).

### 7d. Known failure mode
**Irreversible false merges poison everything downstream.** A single over-merge of two genuinely distinct signs silently shifts every frequency, entropy, and propagation statistic computed afterward — and unlike a bad claim, it doesn't announce itself. The published mitigations we must keep: reversible merges with retained evidence, a pre-registered merger-rate expectation (our kill criterion: <15% merger rate ⇒ inventory was already clean), and *re-running the full downstream battery* after consolidation rather than patching numbers. Secondary: LLM matchers are non-deterministic and order-sensitive — same pair, different verdicts across runs — so matching verdicts need N-sample majority *within* blocks plus a human-spot-checked threshold ([arXiv:2603.11391](https://arxiv.org/pdf/2603.11391)).

---

## 8 · Eval-driven development: gold sets, mutation testing, regression harnesses

### 8a. What it is
Treating the LLM pipeline like software under test: a **gold set** (curated input→expected-output pairs) as ground truth; a **regression harness** that re-scores every pipeline/prompt change against it; CI gating on eval results; and **mutation testing** — deliberately injecting faults (perturbed prompts, corrupted retrieval, swapped labels) to verify the eval suite actually *catches* them. Reference tooling: **promptfoo** (open-source declarative eval/red-team harness, [promptfoo in CI/CD](https://medium.com/@alexrodriguesj/testing-llm-prompts-like-code-regression-evals-in-ci-cd-with-promptfoo-5242b4dcb9be), [ScrollTest guide](https://scrolltest.com/llm-regression-testing-promptfoo/)); commercial equivalents surveyed by [Braintrust](https://www.braintrust.dev/articles/best-prompt-evaluation-tools-2025); pipeline patterns in [TestQuality's 2026 guide](https://testquality.com/llm-regression-testing-pipeline/).

### 8b. Published evidence it works
The practitioner literature converges on measurable claims: a two-word prompt change can move task accuracy 10–15 points, which is invisible without a regression set ([TestQuality](https://testquality.com/llm-regression-testing-pipeline/)); the effective cadence is a small smoke set per change, a 200–500-item regression set per merge, and a large benchmark per release; golden datasets beat random prompt sampling for regression detection because deltas are attributable ([DEV comparison](https://dev.to/practicaldeveloper/random-prompt-sampling-vs-golden-dataset-which-works-better-for-llm-regression-tests-1ln7)). promptfoo-style declarative testing is the de-facto standard for gating prompt deploys in CI ([Medium](https://medium.com/@alexrodriguesj/testing-llm-prompts-like-code-regression-evals-in-ci-cd-with-promptfoo-5242b4dcb9be)).

### 8c. How it plugs into our architecture
We have the *scientific* half (pre-registration, held-out set, controls) but not the *engineering* half: nothing today automatically re-runs extraction/propagation/translator evals when a prompt or script changes — each round re-validates manually. Concrete build: (1) a `make eval` harness that re-runs the deterministic battery (12-rule translator coverage, E/C/I shares, K1–K5 replication numbers, round-8 T-metrics on held-in data) and diffs against committed baselines — pure Python, no LLM cost; (2) a promptfoo-style suite for the LLM stages: ~50 gold seal-readings as fixtures, scored on sign-sequence exact-match; run on every prompt edit; (3) **mutation-test the harness itself once**: shuffle reading order, corrupt 10% of gold labels, swap sign IDs — if the eval scores don't crater, the eval is decorative. This is the cheapest item in this survey and multiplies the safety of every other lever (an optimizer from §1 without a regression harness is a foot-gun).

### 8d. Known failure mode
**Goodharting the gold set:** repeated optimization against a static gold set overfits to it (the "evaluation saturation" problem); the mitigations are held-out rotation (our opened-once discipline), refreshing fixtures from newly-verified E-tier rows each round, and never letting the same split serve optimizer and referee. Second: **LLM-judge drift** — if any eval uses an LLM grader, model version changes silently move scores; pin model versions in eval configs and re-baseline explicitly ([TestQuality](https://testquality.com/llm-regression-testing-pipeline/)).

---

## 9 · Cost / latency engineering: routing, caching, promotion pipelines

### 9a. What it is
Spending frontier-model tokens only where they buy accuracy:
- **Cascades** — cheap model answers first; a confidence check escalates hard cases (**FrugalGPT**, [arXiv:2305.05176](https://arxiv.org/abs/2305.05176); [explainer](https://nexos.ai/blog/frugal-gpt/)).
- **Routers** — a learned classifier sends each query to the right model up front (**RouteLLM**, [arXiv:2406.18665](https://arxiv.org/abs/2406.18665), ICLR 2025).
- **Prompt caching** — reuse of long static prefixes (corpus context, schemas) at ~10% cost ([Anthropic prompt caching](https://www.anthropic.com/news/prompt-caching)).
- **Promotion pipelines** — the generator-verifier asymmetry: a cheap model *proposes* (extractions, candidate merges, glosses) and an expensive model or deterministic check *verifies* before anything is committed; the production pattern is surveyed in [model routing/cascade playbooks](https://tianpan.co/blog/2025-11-03-llm-routing-model-cascades) and [cost-optimization guides](https://bigdataboutique.com/blog/llm-cost-optimization-techniques).

### 9b. Published evidence it works
FrugalGPT matched GPT-4 accuracy with up to **98% cost reduction** on benchmarks ([arXiv:2305.05176](https://arxiv.org/abs/2305.05176)). RouteLLM reaches ~95% of GPT-4 quality at >85% cost reduction on MT-Bench by routing only hard queries to the strong model ([arXiv:2406.18665](https://arxiv.org/abs/2406.18665)). Prompt caching cuts input cost up to 90% and latency up to 85% for long stable prefixes ([Anthropic](https://www.anthropic.com/news/prompt-caching)). LazyGraphRAG (§2) is the same economics applied to indexing: 0.1% of the up-front cost with equal quality ([Microsoft](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/)).

### 9c. How it plugs into our architecture
Cost is not vanity here — it is **ratchet velocity**: cheaper cycles = more hypotheses tested per budget. Concretely: (1) corpus-wide vision/extraction passes (8,722 photos; 655 anomaly texts) are the dominant spend → run a Haiku-class proposer over all items, escalate only low-confidence or disagreement cases to Sonnet/Opus-class verification; the deterministic translator and corpus statistics are *free verifiers* — use them as the first cascade stage; (2) prompt-cache the stable prefix every agent shares (schema, gate contents, sign tables) — our master-prompt preamble is thousands of tokens re-sent thousands of times; (3) encode the promotion rule in the graph itself: claims proposed by cheap models enter as `HYPOTHESIS` and are only promoted by an expensive verifier or deterministic check — which is our existing confidence-tier ladder, now with a cost policy attached.

### 9d. Known failure mode
**Confidence miscalibration at the cascade gate:** the cheap model's self-reported confidence is the weakest link — overconfident wrong proposals never get escalated, and the errors are silent and *systematic* (correlated with item difficulty). Mitigations from the literature: use external signals (agreement between two cheap samples, deterministic checks) rather than self-reported confidence for escalation ([cascade playbook](https://tianpan.co/blog/2025-10-19-llm-routing-production)); audit a random slice of non-escalated items each round. Routers add a second failure: trained on chat distributions, they misjudge difficulty on out-of-distribution research tasks ([NeuralTrust overview](https://neuraltrust.ai/blog/llm-model-routing)).

---

## 10 · Domain-specific: computational decipherment & low-resource-language ML

### 10a. What it is
The Luo/Knight lineage of decipherment-as-ML plus modern epigraphic deep learning:
- **Neural decipherment via minimum-cost flow** (Luo, Cao & Barzilay, ACL 2019, [aclanthology P19-1303](https://aclanthology.org/P19-1303/), [arXiv:1906.06718](https://arxiv.org/pdf/1906.06718)): unsupervised character-level cognate mapping from a lost script to a known related language, trained via min-cost-flow matching.
- **Undersegmented-script decipherment with phonetic priors** (Luo et al., TACL 2021, [arXiv:2010.11054](https://arxiv.org/abs/2010.11054)): extends to scripts without word boundaries; used to *rank candidate related languages* for Iberian.
- **Combinatorial-optimization decipherment** (coupled simulated annealing over sign→phoneme assignments, [Frontiers in AI, 2025](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1581129/full)).
- **Epigraphic deep models:** **Ithaca** (Greek restoration/attribution, *Nature* 2022, [s41586-022-04448-z](https://www.nature.com/articles/s41586-022-04448-z)) and **Aeneas** (Latin restoration + dating + geographic attribution + *parallel retrieval*, *Nature*, July 2025; [DeepMind blog](https://deepmind.google/blog/aeneas-transforms-how-historians-connect-the-past/), [Nature news](https://www.nature.com/articles/d41586-025-02335-x), [MIT Tech Review](https://www.technologyreview.com/2025/07/23/1120574/deepmind-ai-aeneas-helps-historians-interpret-latin-inscriptions/)).
- **Indus-specific CV:** a deep-learning pipeline converting seal images to grapheme strings ([Journal of Computer Applications in Archaeology](https://journal.caa-international.org/articles/10.5334/jcaa.175)).

### 10b. Published evidence it works
Luo et al. 2019 improved Ugaritic decipherment by 5.5% absolute over the prior state of the art and produced the **first automatic Linear B results (67.3% of cognates correctly translated)** ([ACL 2019](https://aclanthology.org/P19-1303/)). The 2021 model correctly ranks related languages for known cases and gave quantitative evidence *against* easy Iberian–Basque affiliation ([arXiv:2010.11054](https://arxiv.org/abs/2010.11054)). Aeneas restores lacunae of unknown length, dates inscriptions to ±13 years, attributes origin at ~72% accuracy across 62 provinces, and retrieves scholarly parallels — trained on 176k+ inscriptions ([DeepMind](https://deepmind.google/blog/aeneas-transforms-how-historians-connect-the-past/)). The Frontiers 2025 review of Linear A attempts is equally important as a *negative* result: without a known related language, phonetic proposals "multiply without being reducible to a single verifiable answer" — these tools generate and rank hypotheses; they do not produce translations ([Frontiers 2025](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1581129/full)).

### 10c. How it plugs into our architecture — what our stack has NOT yet used
We have used corpus statistics, Kober grids, synthetic baselines (arXiv:2604.17828 replication), vision reading, and graph propagation. Unused, in order of fit:
1. **Aeneas-style masked-sign restoration (highest fit).** Train/prompt a model to predict deliberately-masked signs in held-in texts; score on held-out masks. This creates a *new deterministic metric* (restoration accuracy vs frequency-baseline) that measures how much sequence structure our system has truly captured — and a tool for reading damaged seals (655-anomaly triage, Dholavira signboard). It requires no phonetic commitments, so it is legal under our boundary theorem.
2. **Sign-image deep pipeline for allograph work** ([jcaa.175](https://journal.caa-international.org/articles/10.5334/jcaa.175)): direct prior art for roadmap item 2's vision+shape clustering.
3. **Luo-2021 related-language *ranking*** (not reading): run the phonetic-prior model with candidate language families (Proto-Dravidian, BMAC substrate, Munda, isolate-null) as *competing hypotheses with a pre-registered null*, reporting only the ranking and its separation from shuffled controls — the published Iberian usage, imported wholesale. Only meaningful if roadmap item 1 (TAB phonography) replicates.
4. **Unsupervised cognate detection tooling** (LexStat/LingPy lineage, [lingpy.org](https://lingpy.org)) for the loanword route: Dravidian/Indo-Aryan agricultural & trade vocabulary strata as an indirect constraint on the substrate language — a hypothesis-generation feed for the graph, gated as `HYPOTHESIS`.

### 10d. Known failure mode
**Unfalsifiable phonetic proposal multiplication** — the Frontiers 2025 finding, and the mechanism behind the pseudo-decipherment genre (e.g., "fully translated" Indus/Linear A/Rongorongo papers on academia.edu, [example](https://www.academia.edu/127927535/Deciphering_the_Last_Undeciphered_Scripts_Indus_Valley_Script_Linear_A_and_Rongorongo_Fully_Translated)): any sufficiently flexible sign→phoneme mapper *will* find internally-consistent readings of a 4.4-sign-mean corpus in whatever target language it is pointed at. Our defenses are already doctrine — controls before targets, pre-registered discrimination thresholds, the boundary theorem ("no phonetic values without external evidence") — and every domain tool above must run inside them. Aeneas-style models have a subtler failure: restoration accuracy reflects *formulaicity*, not understanding; on a formulaic corpus a high score is expected and must be benchmarked against the frozen-block null, not zero.

---

## TOP-10 ranked levers (expected gain HERE × effort × risk)

Ranking metric: expected improvement to *this* project's actual bottlenecks (E-share growth, ratchet velocity, error prevention) per unit effort, discounted by risk. Effort: S ≤ 1 day · M ≤ 1 week · L > 1 week. Risk = chance the lever damages the system or wastes its budget.

| # | Lever | Key sources | Expected gain HERE | Effort | Risk |
|---|-------|------------|--------------------|--------|------|
| 1 | **Regression harness + mutation-tested evals** (`make eval` over translator/K-metrics/E-share + ~50-fixture prompt suite in CI) | [§8](https://testquality.com/llm-regression-testing-pipeline/), [promptfoo](https://medium.com/@alexrodriguesj/testing-llm-prompts-like-code-regression-evals-in-ci-cd-with-promptfoo-5242b4dcb9be) | **High** — makes every other lever safe; catches silent 10-pt prompt regressions; near-zero marginal cost per round | S–M | **Low** |
| 2 | **ER-grade allograph consolidation** (shape-feature blocking → vision matching → reversible merges), direct implementation of roadmap item 2 | [§7](https://moj-analytical-services.github.io/splink/index.html), [arXiv:2602.05708](https://arxiv.org/pdf/2602.05708) | **High** — pre-registered T7 test says this can *decide* logographic-vs-phonographic core; also deflates hapax inflation | M | **Med** (false merges; mitigated by reversibility + kill criterion) |
| 3 | **Masked-sign restoration metric** (Aeneas/Ithaca pattern, no phonetics) | [§10](https://deepmind.google/blog/aeneas-transforms-how-historians-connect-the-past/), [Nature 2022](https://www.nature.com/articles/s41586-022-04448-z) | **High** — new held-out-scoreable capability metric + damaged-seal reading aid for the 655-anomaly triage | M–L | **Med** (must beat frozen-block null to mean anything) |
| 4 | **Cheap-proposes/expensive-verifies promotion pipeline + prompt caching** for all corpus-wide passes | [§9](https://arxiv.org/abs/2305.05176), [RouteLLM](https://arxiv.org/abs/2406.18665), [caching](https://www.anthropic.com/news/prompt-caching) | **Med-High** — 5–10× more ratchet cycles per budget; enables full-corpus vision passes previously unaffordable | S–M | **Low-Med** (escalate on disagreement, not self-confidence) |
| 5 | **Formal EIG ranking + uncertainty/diversity sampling** for anomaly triage & seed selection (roadmap items 5–6) | [§6](https://arxiv.org/html/2508.21184v1), [AL survey](https://arxiv.org/pdf/2502.11767) | **Med-High** — 20–40% label-efficiency on the cheapest route to E-share growth | S | **Low** (compute EIG from corpus stats, not LLM probabilities) |
| 6 | **GEPA/MIPROv2 optimization of extraction & propagation prompts** against a frozen working-set split | [§1](https://arxiv.org/pdf/2507.19457), [DSPy](https://arxiv.org/abs/2310.03714) | **Med** — published +6–13% on comparable pipeline tasks; our vision-extraction F1 is a direct beneficiary | M | **Med** (gold-set contamination; requires lever 1 first) |
| 7 | **Panel error-correlation audit** (measure agreement-when-wrong across hostile lenses on known-outcome claims; differentiate evidence sets, not just personas) | [§5](https://arxiv.org/abs/2506.07962), [MAST](https://arxiv.org/abs/2503.13657) | **Med** — quantifies how many *effective* independent verifiers we really have; hardens the audit layer that catches our worst errors | S | **Low** |
| 8 | **KG-grounded context construction** (community summaries + PPR-ranked wiki-node retrieval at sub-agent spawn) | [§2](https://arxiv.org/abs/2404.16130), [HippoRAG](https://arxiv.org/abs/2405.14831) | **Med** — kills re-derivation and missed-CONTRADICTS failures; our graph is small so cost is trivial | M | **Low-Med** (summaries are I-tier until verified) |
| 9 | **Episodic lesson store with retrieval** (atomic lessons from reverted cycles, injected at spawn; context editing for long-running leads) | [§3](https://www.anthropic.com/news/context-management), [Reflexion](https://arxiv.org/abs/2303.11366) | **Med** — stops repeat failures across rounds; +29–39% class gains published for long-horizon agents | S–M | **Med** (memory contamination; gate lessons like findings) |
| 10 | **Luo-lineage related-language ranking + cognate tooling** (only if TAB phonography replicates; pre-registered nulls mandatory) | [§10](https://aclanthology.org/P19-1303/), [arXiv:2010.11054](https://arxiv.org/abs/2010.11054) | **Low now / High conditional** — boundary-locked until item-1 outcome or external unlock | L | **High** (unfalsifiable-proposal trap; the field's graveyard) |

**Sequencing note:** lever 1 is a prerequisite multiplier for levers 2, 3, 6, and 8 (no optimizer or new pipeline stage should land without a regression harness underneath it). Levers 4, 5, 7 are independent and can run in parallel with the current roadmap without displacing it. Lever 10 is explicitly gated behind roadmap item 1's outcome, per the boundary theorem.

---
*Compiled 2026-07-29 from web sources current to July 2026. All URLs verified reachable at compile time. This survey is an input to roadmap planning; nothing in it overrides the curation gate, the pre-registration rules, or the boundary theorem.*
