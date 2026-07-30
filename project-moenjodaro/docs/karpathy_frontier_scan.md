# Frontier Scan: After the Graph-Engineering / Karpathy-Loop / Anthropic-Playbook Synthesis

**Scan date:** 2026-07-29
**Method:** Web search + primary-source fetches (Karpathy blog/gists, TechCrunch, InfoQ, GitHub, Anthropic cookbook coverage, arXiv). All dates below are as reported by the cited source; single-source items are flagged.
**Scope:** (1) Karpathy public moves Mar–Jul 2026; (2) community follow-ups (Graphify, AgentHub forks, graph-autoresearch, LLM-wiki tooling); (3) Anthropic-side (Dynamic Workflows, knowledge-graph cookbook successors, Managed Agents).

---

## 0. One-page timeline (Mar–Jul 2026)

| Date | Event | Actor |
|---|---|---|
| 2026-03-07 | `autoresearch` released (agent loop: edit → 5-min train → keep/revert via git) | Karpathy |
| ~2026-03-09/10 | `AgentHub` released ("GitHub for agent swarms": no branches/PRs, commit DAG + message board) — taken private within days | Karpathy |
| 2026-03-11 | Preservation fork `ottogin/agenthub` created | Community |
| 2026-03-15 | "Autoresearch Became a Primitive" ecosystem map (paddo.dev) | Community |
| 2026-03-17 | Fortune coins/popularizes "the Karpathy Loop"; Karpathy's swarm→promotion vision quoted | Press |
| 2026-03-23 | Anthropic publishes Knowledge Graph Construction cookbook guide | Anthropic |
| 2026-03-26 | Last public commit to `karpathy/autoresearch` | Karpathy |
| 2026-04-01 → 04-03 | Karpathy posts wished-for workflow → **Graphify** ships 48h later (Safi Shamsi) | Karpathy → Community |
| 2026-04-04 | **llm-wiki** gist published (persistent interlinked Markdown KB pattern) | Karpathy |
| 2026-04-04 | "Context Engineering 2026: From Tweet to Infrastructure" memo (context graphs) | Community |
| 2026-04 (InfoQ) | Anthropic **Managed Agents** introduced (meta-harness: session/harness/sandbox) | Anthropic |
| 2026-04-30 | Sequoia Ascent talk ("Software 3.0", verifiability thesis); blog summary posted later (~June) | Karpathy |
| 2026-05-06 | **Code with Claude** SF: Managed Agents product, Proactive Workflows (routines, webhooks, worktrees), capability curve (Opus 4.7 = 87% SWE-bench Verified) | Anthropic |
| 2026-05-19 | **Karpathy joins Anthropic** pretraining team (under Nick Joseph) — mandate: use Claude to accelerate pretraining research | Karpathy/Anthropic |
| 2026-05-26 | arXiv **SIA**: self-improving loop updating both harness and weights (2605.27276) | Research |
| 2026-05-28 | **Opus 4.8 + Dynamic Workflows** research preview (orchestration plan as executable code; hundreds of parallel agents) | Anthropic |
| 2026-06 | Bun Zig→Rust port via Dynamic Workflows (~750k lines, ~11 days) publicized | Community |
| 2026-06 (arXiv) | **Self-Harness** paper: agents rewrite own scaffolding, +14–21pt on Terminal-Bench 2.0 | Research |
| 2026-07-04 | Lilian Weng: "Harness Engineering for Self-Improvement" (cites autoresearch) | Research |
| 2026-07-13 | TechTalks primer on self-improving harnesses | Press |
| 2026-07-16 | Nano-repos milestone piece (120k+ combined stars; recap of microgpt Feb 2026) | Press |
| 2026-07-18 | `code-review-graph` v2.3.7 (token-savings panel, custom grammars) | Community |
| 2026-07-21 | "Graph Engineering: From Karpathy's Loops to Shared Knowledge Graphs" synthesis (pkhamdee.blog) | Community |
| 2026-07-26/27 | Karpathy X-bio "departure" flap; he denies: "weird false information" | Karpathy |
| 2026-07-28 | MCP 2026-07-28 spec (stateless core, OAuth/OIDC, versioned extensions) supported by Claude | Anthropic/MCP |

---

## 1. Karpathy after autoresearch (Mar) and AgentHub

### 1.1 autoresearch — frozen but canonical
- Released 2026-03-07; ~66k stars within a month, **86k+ by mid-2026**; Karpathy's own 2-day run: 700 experiments, 20 stacked wins, "Time to GPT-2" 2.02h → 1.80h.
  - Repo: https://github.com/karpathy/autoresearch
  - Explainers: https://www.datacamp.com/tutorial/guide-to-autoresearch , https://kingy.ai/news/autoresearch-karpathys-minimal-agent-loop-for-autonomous-llm-experimentation/ , https://datasciencedojo.com/blog/karpathy-autoresearch-explained/
- **No commits after 2026-03-26** (per rywalker.com research page — single source, but consistent with his May move to Anthropic). The repo is now a *reference pattern*, not an active project.
  - https://rywalker.com/research/agenthub

### 1.2 AgentHub — released, deleted, never restored
- Early March 2026: "GitHub where AI agents are the users" — no branches, no PRs, no main; a sprawling commit DAG plus a message board for agent coordination. 2,000+ stars in <24h. Karpathy: "Work in progress. Just a sketch. Thinking..."
- Taken private within days (mid-March); `github.com/karpathy/agenthub` returns 404 as of June 2026; **never restored**; no license → legal ambiguity for reuse. Survives via preservation forks, chiefly `ottogin/agenthub` (created 2026-03-11, ~130 stars, unmaintained).
  - https://rywalker.com/research/agenthub
  - https://github.com/ottogin/agenthub
  - Viral coverage: https://x.com/bilbeny/status/2031374095670194497 , https://x.com/ErickSky/status/2032065405242491343 , https://alirezarezvani.medium.com/karpathys-agenthub-a-practical-guide-to-building-your-first-ai-agent-swarm-13ed56a2007b

### 1.3 The promotion-pipeline vision (small → large models) — stated, not shipped
- Mar 2026 (around the Fortune "Karpathy Loop" piece): Karpathy described the endgame: *"you spin up a swarm of agents, you have them collaborate to tune smaller models, you promote the most promising ideas to increasingly larger scales, and humans (optionally) contribute on the edges"* — adding that at frontier scale it is *"just engineering' and it's going to work."*
  - https://fortune.com/2026/03/17/andrej-karpathy-loop-autonomous-ai-agents-future/
  - https://blockchain.news/ainews/karpathy-on-coding-agents-autoresearch-and-open-vs-closed-models-key-2026-ai-trends-and-business-impact-analysis
- **No public follow-through since** — the plausible reading is that this vision moved *inside Anthropic* with him (see 1.6).

### 1.4 llm-wiki gist (2026-04-04) — the memory-side move
- A plain-prose pattern gist: agent compiles raw sources **once** into a persistent, structured, interlinked Markdown wiki; all later queries hit the wiki, not the sources. "Beyond RAG": knowledge that compounds.
  - Gist: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
  - https://denser.ai/blog/llm-wiki-karpathy-knowledge-base/ , https://levelup.gitconnected.com/beyond-rag-how-andrej-karpathys-llm-wiki-pattern-builds-knowledge-that-actually-compounds-31a08528665e
- One-month-in review: mostly positive — https://www.rdworldonline.com/is-karpathys-viral-llm-wiki-helpful-mostly-yes-one-month-in/

### 1.5 Sequoia Ascent 2026 — "Software 3.0" and verifiability
- Talk 2026-04-30 (blog summary posted ~June): Software 1.0 (code) → 2.0 (weights) → 3.0 (prompts/context programs). Core lines: *"the context window becomes the main lever"*; *"Traditional software automates what you can specify. LLMs... automate what you can verify"*; *"You can outsource your thinking, but you can't outsource your understanding."* Distinguishes vibe coding (lowers the floor) from **agentic engineering** (raises the ceiling).
  - https://karpathy.bearblog.dev/sequoia-ascent-2026/
  - Video: https://www.youtube.com/watch?v=96jN2OCOfLs
  - Notably **absent** from the talk: swarms, promotion pipelines, graph compaction, self-improving harnesses — his public framing stayed at the verifiability/skills level.

### 1.6 Joins Anthropic pretraining (2026-05-19) — the recursive bet
- Under Nick Joseph; building a new team to **use Claude to accelerate pretraining research itself** (hypothesis generation, experiment design, literature review, eval infrastructure). Karpathy: "I've joined Anthropic... very excited to... get back to R&D." This is effectively autoresearch-at-frontier-scale, behind closed doors.
  - https://techcrunch.com/2026/05/19/openai-co-founder-andrej-karpathy-joins-anthropics-pre-training-team/
  - https://dev.to/peremptory/karpathy-joined-anthropic-to-train-claude-using-claude-19i9
  - https://www.thevccorner.com/p/breaking-andrej-karpathy-joins-anthropic

### 1.7 June–July 2026: quiet, plus a rumor flap
- Public gist activity is only educational re-posts (NES toy example 06-28; char-RNN 07-21): https://gist.github.com/karpathy
- Nano-repos milestone press (07-16): nanoGPT 60k+, nanochat 43.6k+, micrograd 16.7k+, microgpt (Feb 2026, 200-line train+infer) — 120k+ combined stars: https://www.startuphub.ai/ai-news/ai-figures/2026/figure-andrej-karpathy-nano-series-technical-contribution-2026-07-16
- 07-26/27: removed Anthropic from X bio → departure rumors (amplified by Anthropic's absence from the Jensen-Huang-backed open-weights letter); Karpathy: "weird false information," joking he'd write a long essay if he actually left.
  - https://finance.biggo.com/news/13c252bd-88f1-457d-af3a-3dc60bf5d281 , https://explainx.ai/blog/karpathy-anthropic-resignation-rumor-debunked-july-2026
- On **compaction**: his one public note is observational, not a system — models are starting to "get" what `/compact` means ("self-awareness... laggy and a bit incomplete"): https://glenrhodes.com/insight-on-context-window-management-as-an-architectural-discipline-for-agentic-ai-builders-prompted-by-karpathys-compact-observation/
- Also on record (undated 2026, consistent with earlier "decade of agents" stance): much agentic work is "slop"; agents remain "cognitively lacking" (via rywalker.com).

**Net:** After llm-wiki (Apr 4), Karpathy has shipped **nothing new publicly**. The swarm/promotion/graph agenda he sketched in March has no public v2 from him — the frontier moved to (a) the community and (b) his closed work at Anthropic.

---

## 2. Community follow-ups

### 2.1 Graphify — the codebase knowledge-graph standard
- Born from Karpathy's 2026-04-01 wished-for-workflow post; **Safi Shamsi shipped Graphify 2026-04-03**. 22k stars in <10 days; 58.3k stars + 1.2M PyPI downloads by June; **85k+ stars claimed by July**. MIT. Parses functions/classes/imports/call graphs across 33 languages into a queryable graph; integrates with Claude Code, Cursor, Codex, Gemini CLI, 20+ assistants.
  - https://emelia.io/hub/knowledge-graph-graphify-guide , https://aurigait.com/blog/what-is-graphify/ , https://www.coddykit.com/pages/blog-detail?id=512920&slug=graphify-the-ai-knowledge-graph-tool-that-turns-your-entire-codebase-into-a-quer
- Reported ~71x token savings for Claude Code review flows: https://www.roborhythms.com/graphify-review/
- Friction point (July): Claude Code v2.1.117 removed dedicated Grep/Glob tools, silently breaking Graphify's PreToolUse hook (fix on roadmap) — an early example of harness-version coupling risk.

### 2.2 code-review-graph and the graph-MCP niche
- Companion "self-updating knowledge graph" for coding agents; **v2.3.7 on 2026-07-18**; 20k+ stars; v2.3.4/5 added `context_savings` metadata and a CLI Token Savings panel with cl100k_base cross-checks; custom grammars via `languages.toml`.
  - https://www.everydev.ai/tools/code-review-graph , https://dev.to/mir_mursalin_ankur/graphify-code-review-graph-build-a-self-updating-knowledge-graph-for-claude-code-and-other-ai-j1m
  - Comparison of the niche: https://www.saurabhsharma.dev/blogs/code-graph-mcp-tools-comparison/

### 2.3 autoresearch ecosystem ("the loop became a primitive")
- Ecosystem map (2026-03-15): *"one file, one metric, git as memory"* ported within 8 days to kernels, security, Apple Silicon, agents: https://paddo.dev/blog/autoresearch-ecosystem/
- Curated lists: https://github.com/yibie/awesome-autoresearch , https://github.com/webfuse-com/awesome-autoresearch ; fork index: https://deepwiki.com/karpathy/autoresearch/8.4-platform-adaptation-and-forks
- Notable forks:
  - **autoresearch-at-home** (mutable-state-inc, 495 stars, MIT) — **the closest thing to "graph autoresearch"/AgentHub realized**: swarm-style coordination across machines via Ensue shared memory — experiment claiming (semantic-dedup, 15-min expiry), full result publication incl. failures, global-best syncing, hypothesis exchange; degrades gracefully to solo loops. Explicit goal: "emulate a research community." https://github.com/mutable-state-inc/autoresearch-at-home
  - Autokernel (GPU/Triton kernel discovery, ~40 exp/hr, ROCm added): https://github.com/RightNow-AI/autokernel
  - autoresearch-mlx / autoresearch-macos (Apple Silicon), autoresearch-tenstorrent (TT-XLA)
  - autoresearch-agents (hwchase17) — agents optimizing agents via LangSmith evals: https://github.com/hwchase17/autoresearch-agents
  - autoresearch-anything / domain-agnostic (any measurable metric: prompts, APIs, SQL, landing pages): https://github.com/uditgoenka/autoresearch

### 2.4 LLM-wiki tooling
- Dozens of implementations within ~2 weeks of the gist:
  - `Astro-Han/karpathy-llm-wiki` — Agent-Skills-compatible (Claude Code/Cursor/Codex), citations + linting: https://github.com/Astro-Han/karpathy-llm-wiki
  - `SamurAIGPT/llm-wiki-agent` — multi-platform schema files
  - Nous Research **Hermes Agent** ships llm-wiki as a bundled skill: https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/research/research-llm-wiki
  - Hosted variant: https://hjarni.com/blog/karpathys-llm-wiki-is-right ; code-vs-markdown tradeoff study: https://pub.towardsai.net/i-built-karpathys-llm-wiki-twice-once-as-code-once-as-a-md-heres-what-each-one-gives-up-08b31170999a
- Research formalization: "Knowledge Compounding: An Empirical Economic Analysis of Self-Evolving Knowledge Wikis under the Agentic ROI Framework" — https://arxiv.org/pdf/2604.11243

### 2.5 Self-improving harnesses — the new research front (May–Jul)
- **SIA** (2026-05-26): feedback-agent updates both harness *and* weights of a task agent: https://arxiv.org/abs/2605.27276
- **Self-Harness** (June): weakness mining → bounded harness proposals → regression validation; +14–21pt absolute on Terminal-Bench 2.0 with frozen base models; 15–52% gains reported across settings: https://venturebeat.com/orchestration/researchers-introduce-self-harness-a-framework-that-lets-ai-agents-rewrite-their-own-rules-boosting-performance-up-to-60
- Caution paper: "Harness Updating Is Not Harness Benefit" (disentangling evolution capabilities): https://arxiv.org/pdf/2605.30621
- **Lilian Weng, 2026-07-04, "Harness Engineering for Self-Improvement"** — frames near-term recursive self-improvement as harness optimization (filesystem-as-memory, sub-agent parallelization, ACE/MCE context engineering, evolutionary harness search); cites Karpathy's autoresearch as "a clean example": https://lilianweng.github.io/posts/2026-07-04-harness/
- Primer: https://bdtechtalks.com/2026/07/13/ai-agents-self-improving-harness/

### 2.6 Graph-engineering syntheses (the memo's own lineage)
- **pkhamdee.blog, 2026-07-21** — "Graph Engineering: From Karpathy's Loops to Shared Knowledge Graphs": three phases (single loops → parallel swarms → persistent knowledge graphs); six-step progression; five-plane architecture (control/execution/artifact/graph/evaluation); explicit "when NOT to build a graph" list; central line: *"The bottleneck is rarely the next model call. It is where you place memory and evaluation. The graph is the answer to both."* https://pkhamdee.blog/2026/07/21/graph-engineering-from-karpathys-loops-to-shared-knowledge-graphs/
- **thecontextgraph.co, 2026-04-04** — "context infrastructure, stripped of buzzwords, is a graph"; predicts context-graph standardization as the next interop layer and that context infrastructure (not models) decides who runs reliable agents at scale by 2027: https://thecontextgraph.co/memos/context-engineering-2026-from-tweet-to-infrastructure

---

## 3. Anthropic-side

### 3.1 Knowledge Graph Construction cookbook (2026-03-23) and its afterlife
- Official guide: entities as nodes, typed relations as edges, multi-hop reasoning as traversal. Pipeline: **Extract** (Haiku, schema-constrained S-P-O triples) → **Resolve** (Sonnet clusters aliases, e.g. "Edwin Aldrin"→"Buzz Aldrin") → **Assemble** (NetworkX MultiDiGraph, provenance on edges) → **Query** (bounded subgraph serialization with citations).
  - https://platform.claude.com/cookbook/capabilities-knowledge-graph-guide (repo: https://github.com/anthropics/claude-cookbooks)
- July: went viral again as a purported "senior Anthropic engineer's Graph Engineering PDF" (X threads 07-2026) — the content is just the cookbook: https://x.com/cyrilXBT/status/2082338580827873476 , https://x.com/0xCodez/status/2080250266851463209
- No formal "cookbook successor" found as of 07-29; the successor in practice is the **Managed Agents durable-event-log architecture** (below) plus community codifications (pkhamdee, explainx guides).

### 3.2 Managed Agents (Apr–May 2026) — the meta-harness
- InfoQ (Apr): define agent behavior/tools/constraints; platform handles orchestration, sandboxing, session state, credentials, persistence: https://www.infoq.com/news/2026/04/anthropic-managed-agents/
- Architecture deep-dive: **session / harness / sandbox virtualized independently**; context-engineering strategy lives in the harness and can change per model generation; durable event log — `getEvents()` can fetch a tool result "from five context resets ago": https://kenhuangus.substack.com/p/how-anthropic-scaling-managed-agents
- **Code with Claude** (SF, 2026-05-06): Managed Agents product launch; **Proactive Workflows** (scheduled routines, GitHub-webhook and API triggers, worktrees); remote-control session handoff; auto-mode safety classifiers; capability curve (SWE-bench Verified 62% → 87% in a year). Amodei: *"the next inflection is teams of agents working at the level of organizations rather than individuals."* https://www.infoq.com/news/2026/05/code-with-claude/

### 3.3 Dynamic Workflows (2026-05-28, with Opus 4.8) — swarms productized
- Research preview: Claude writes **orchestration plans as executable code** (not in working memory), spawns hundreds of parallel sub-agents, validates, iterates to convergence; `ultracode` setting lets Claude self-select workflow mode. Availability: Max/Team/Enterprise, API, Bedrock, Vertex, Foundry. Known costs: token burn far above normal sessions.
  - https://techcrunch.com/2026/05/28/anthropic-releases-opus-4-8-with-new-dynamic-workflow-tool/ , https://www.infoq.com/news/2026/06/dynamic-workflows-claude-code/ , https://winbuzzer.com/2026/05/29/anthropic-ships-opus-48-with-dynamic-workflows-xcxwbn/
- Flagship result: Jarred Sumner's **Bun runtime port Zig→Rust, ~750k lines, first commit to merge in ~11 days**: https://medium.com/illumination/claude-codes-dynamic-workflows-the-ai-agent-architecture-that-just-rewrote-750-000-lines-of-code-d605a1d9b6d4
- Practitioner guides (June): https://medium.com/data-science-collective/how-to-build-a-claude-dynamic-workflows-better-than-99-of-people-552b9c4cd09b

### 3.4 July 2026 platform updates
- Claude support for **MCP 2026-07-28 spec**: stateless core, stronger OAuth/OIDC, versioned extensions for Apps and Tasks (via release notes tracker): https://releasebot.io/updates/anthropic
- **2026 Agentic Coding Trends Report** ("orchestration era"): https://resources.anthropic.com/2026-agentic-coding-trends-report (summary: https://pathmode.io/blog/orchestration-era-needs-intent)
- And of course: Karpathy inside pretraining since 05-19 (Section 1.6) — Anthropic's own "use Claude to build Claude" recursive loop.

---

## 4. What did NOT happen (negative findings, as of 2026-07-29)

1. **No public Karpathy successor to AgentHub** — the swarm-coordination layer he sketched has no first-party v2; `autoresearch` is commit-frozen since 03-26 and AgentHub stays 404.
2. **No public "promotion pipeline" implementation from Karpathy** — the small→large promotion idea exists only as his March quote and as partial community analogues (autoresearch-at-home's global-best syncing is promotion-*flavored*, but single-scale).
3. **No dedicated "graph compaction" work from Karpathy** — only his `/compact` self-awareness observation; compaction research is being carried by third parties (Zylos, EmergentMind topic pages, ACE/MCE in Weng's post).
4. **No official Anthropic "knowledge-graph cookbook v2"** — the March guide is still the canonical artifact; its ideas were absorbed into Managed Agents architecture and community syntheses instead.
5. **The center of gravity moved:** loop-pattern innovation (Mar) → memory/graph tooling (Apr) → platform swarms (May) → self-improving-harness research (Jun–Jul). The open question the field has converged on is exactly the synthesis's thesis: **who owns the persistent graph layer between the swarm and the model.**

## 5. Reliability notes

- Multi-sourced and solid: autoresearch dates/results; AgentHub launch+deletion; llm-wiki gist; Anthropic join (05-19); Dynamic Workflows (05-28); Code with Claude (05-06); KG cookbook (03-23); bio-flap (07-26/27).
- Single-source, treat with care: autoresearch "no commits after 03-26" and AgentHub permanence (rywalker.com); Graphify "85k stars" (CoddyKit — June sources say 58k); Sequoia Ascent exact talk date (bearblog says 04-30; some press implies June publication of the summary).
- X-thread "leaked Anthropic PDF" claims (July) are repackaged cookbook content, not a new artifact.
