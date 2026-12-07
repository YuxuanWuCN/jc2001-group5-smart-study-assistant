# StudyGraph — Final Technical Report (JC2001 Group 5, BSc BMIS)

**Course:** JC2001 Introduction to Software Engineering (2026–2027) | **Programme:** BSc Business Management and Information Systems | **Group:** Group 5 (`11` Members) | **Supervisor:** Dr. Shahzad Mumtaz | **Submission:** December 2026

---

# 1 Introduction and Project Context

## 1.1 Project Overview

We built **StudyGraph** for **JC2001 Introduction to Software Engineering (2026–2027)** at the University of Aberdeen (Joint Institute with South China Normal University, BSc Business Management and Information Systems). Our target user is an undergraduate preparing for time-constrained examinations in rule-dense, boundary-sensitive subjects—civil and contract law, computer architecture, econometrics, software engineering, operations research, management information systems, probability and statistics, marketing, and academic English—where learning that an answer is wrong without learning *why* a distractor felt plausible barely improves subsequent performance.

Our delivered software is a single-process, offline-capable web application. A FastAPI service exposes `48` unique OpenAPI paths and `50` HTTP operations across seven routers (`workspace`, `retrieval`, `auth`, `health`, `reports`, `diagnose`, and `quiz`) while serving a zero-build ECMAScript 6+ single-page application (`frontend/index.html` and `frontend/retrieval.html`) from the same origin and port (`127.0.0.1:8000`). Every third-party front-end dependency—Apache ECharts `5.5.1`, KaTeX mathematics rendering, and `jsMind` outline rendering—is vendored directly inside `frontend/vendor/`, so the interface loads identically without internet access, Node build pipelines, or external content delivery networks.

Across Cycles 1 to 4, our system evolved into three complementary functional pillars unified under one local server:

1. **Deterministic Option-Level Misconception Diagnosis (`view-quiz` and `view-tutor`):** We authored `17` curated examination questions across nine subjects comprising `68` options and `51` `TrapDetail` misconception records (`backend/app/data/seed_questions.py`). Selecting an incorrect option executes `POST /api/diagnose`, performing an $O(1)$ dictionary lookup over pre-audited records rather than calling a language model for grading or error classification. The response opens a sliding five-layer **Trap Drawer** alongside the original stem while providing non-spoiling Socratic guidance, and any signed-in attempt persists to SQLite (`learning_attempts`) for `#view-report`.
2. **Personal Course Workspace and Progressive Study Notes (`view-personal` and `view-report`):** Backed by an eight-table `SQLite` database (`profiles`, `sessions`, `courses`, `materials`, `material_files`, `course_guides`, `attempts`, plus `learning_attempts` via `learning_records.py`) with PBKDF2-HMAC-SHA256 credential hashing (`260,000` iterations), learners upload lecture files (`PDF`, `PPTX`, `DOCX`, `TXT`, `Markdown`), inspect coordinate-linked original pages, maintain interactive `jsMind` concept maps, answer extracted course exercises, review isolated per-account Learning Status metrics inside `#view-report`, and optionally generate progressive bilingual study notes validated against source block identifiers.
3. **Bounded GraphRAG Concept Learning (`/retrieval.html`) and Offline MMLU Benchmark (`graphrag_final/`):** We decoupled knowledge-graph experimentation into two clean boundaries. At runtime, `/retrieval.html` serves an audited three-topic Computer Architecture knowledge subgraph (`tlb`, `cache`, `pipeline`; `12` nodes and `9` edges; SHA-256 `6f77b66b1c0fa98c8463983a950b6d53b50d88d09deb0144d1355aaaadbb93f7`) enforced by explicit refusal gates when queries step outside scope. Offline, a Neo4j-backed evaluation pipeline benchmarks graph-augmented prompting across `12` MMLU academic subjects (`4,457` stored items, `n = 1,991` sampled items), revealing exact empirical bounds where context helps versus where multi-hop neighbours degrade accuracy.

## 1.2 The Diagnostic Blindness Problem

Conventional computer-based revision banks answer a binary question: did the candidate click the key letter `A`–`D`? Educational psychology research shows that verification feedback alone—telling learners they scored wrong—carries thin corrective information compared with targeted elaborated feedback that exposes erroneous reasoning mechanisms (Hattie and Timperley, 2007; Roediger and Karpicke, 2006). In rule-dense university examinations, distractors are engineered specifically to exploit predictable boundary mistakes rather than total ignorance (Haladyna, Downing and Rodriguez, 2002).

Concrete items from our own curated corpus illustrate why binary verdicts leave errors intact:

- **Jurisdictional deadline confusion (`law_1`):** Under Civil Code Article 152, a party induced by fraud holds a formative right of revocation governed by a strict one-year exclusion period starting from awareness, not a general three-year limitation period starting at contract formation. Labelling Option `A` merely "Incorrect — Answer is B" fails to tell the student whether they misapplied the clock trigger, the statutory duration, or the distinction between claim rights and formative rights.
- **Pipeline forwarding hazards (`cs_1`):** Choosing Option `C` reveals that the student confounded Read-After-Write (RAW) register data dependencies resolved by EX/MEM forwarding with structural resource contention requiring multi-port hardware replication.
- **OLS estimator properties (`econ_1`):** Confusing unbiasedness under zero conditional mean with Gauss–Markov minimum-variance efficiency (BLUE) stems from conflating $E(u \mid X) = 0$ with homoscedasticity $\mathrm{Var}(u \mid X) = \sigma^2$.
- **Software process model applicability (`se_1`):** Recommending strict waterfall phase gates under rapidly shifting requirements reflects failure to diagnose requirements volatility before selecting an incremental or iterative lifecycle (Sommerville, 2016).

Repeating items that deliver only binary verdicts encourages superficial recognition of correct letters while preserving the underlying conceptual bug. At the same time, turning to consumer generative AI chatbots introduces two opposing failure modes during revision: **answer spoiling**, where the model prints the solution immediately instead of cultivating retrieval effort (VanLehn, 2011), and **plausible hallucination**, where stochastic generation invents statutory deadlines, sign conventions, or algorithmic complexity bounds without warning.

## 1.3 Related Study Systems and Competitive Positioning

Before specifying requirements in Cycle 1, we benchmarked four families of study tools against two operational criteria: **diagnostic granularity** (whether feedback explains *why a specific distractor failed*) and **offline determinism** (whether core pedagogy functions reliably with zero subscription fee, zero API quota, and zero network latency). Following Osterwalder et al. (2014), Figure 1.1 maps our Personas A and B jobs, pains, and expected gains directly onto our implemented architecture, while Figure 1.2 plots market alternatives across both axes.

![Figure 1.1: Value proposition canvas linking learner jobs, pains and gains to our delivered StudyGraph Cycle 4 capabilities.](reports/figures/fig_1_1_value_proposition.svg)

Flashcard spaced-repetition engines such as Anki achieve full offline reliability and high scheduling efficiency for declarative facts, yet rely entirely on learner self-grading and cannot inspect *which* misconception produced an error. Freemium question banks (Quizlet and textbook portals) expand question volume but retain binary grading and gate offline access behind recurring subscriptions. Homework solution platforms (Chegg) supply static worked keys to the entire item without diagnosing why a particular distractor fooled the candidate. Conversely, general-purpose chatbots (ChatGPT) and cloud Socratic assistants (Khanmigo) offer free-text dialogue yet depend on external connectivity, rate limits, and paid tiers while risking hallucinations or premature answer disclosure on jurisdiction-specific coursework.

![Figure 1.2: Competitive positioning map comparing error attribution depth against offline determinism across study platforms.](reports/figures/fig_1_2_competitor_map.svg)

Our architectural gap analysis therefore identified a distinct local-first niche: **pre-authored, bijective distractor attribution paired with optional bounded model augmentation**. Rather than competing with general cloud chatbots on open-world breadth, we commit every curated distractor to an audited misconception record (`TrapDetail`) validated at server start and inside continuous integration, delivering deterministic feedback in under two milliseconds locally while confining generative models to optional Socratic rephrasing, user-initiated slide summaries, and strictly bounded CS retrieval experiments.

## 1.4 Intended Users, Design Commitments, and Objectives

Our stakeholder analysis distinguishes five primary and secondary roles interacting with **StudyGraph**:

- **Independent Learner (Persona A — Year 2 BMIS Exam Candidate):** Uses `view-quiz`, `view-tutor`, `view-graph`, and `/retrieval.html` under tight revision windows, demanding minimal UI clicks, stem preservation while reading hints, and reliable offline operation on campus laptops.
- **Returning Learner & Document Owner (Persona B — Cross-Session Reviser):** Creates an authenticated local SQLite account, uploads lecture decks (`PDF`/`PPTX`/`DOCX`), builds concept outlines (`jsMind`), reviews generated study notes, and saves course practice answers across restarts.
- **Content Author:** Authors and validates portable JSON question packs via our CLI validator (`scripts/validate_question_pack.py`), relying on strict schema invariants so incomplete traps never enter the runtime bank.
- **Public Guest Reader:** Browses opt-in shared course portfolios read-only via public routes (`portal-profiles.js`) without ever accessing private credentials, practice attempts, or write controls.
- **Module Supervisor & Examiner:** Audits code structure, requirements traceability, test repeatability (`pytest` and `node --test`), honest disclosure of system limits (`seed_baseline` compatibility vs. account-scoped Learning Status provenance), and negative benchmark results.

To prevent vague aspiration statements, we formalised **Five Project Objectives (Objectives 1–5)** in Cycle 1 and audited all Cycle 4 increments against them, summarised alongside our four architectural commitments in Table 1.1.

**Table 1.1: Five Project Objectives (Objectives 1–5) mapped to our architectural commitments and Cycle 4 verification anchors.**

| Objective | Measurable Engineering Goal | Architectural Realisation | Verification Anchor |
| :--- | :--- | :--- | :--- |
| **Objective 1: Option-Level Attribution** | Bind every distractor in our curated bank `1:1` to an authored `TrapDetail` record returned in `< 5 ms` via `POST /api/diagnose`. | Bijective `option.trap_id -> traps[id]` dictionary lookup; pydantic start-up and test invariants across `17` items / `51` traps. | `tests/test_quiz.py` (`21`), `tests/test_diagnose.py` (`10`) |
| **Objective 2: Non-Spoiling Context** | Disclose diagnosis alongside the intact stem and highlighted correct option while preventing answer leaks in Socratic cues. | Inline five-layer **Trap Drawer** (`index.html`), plus prompt-isolated Socratic follow-up drawer (`view-tutor`). | `tests/test_e2e_frontend.py` (`12`), UI state checks |
| **Objective 3: Offline-First Workspace** | Operate all core diagnostic, concept-retrieval, and SQLite course workflows from one local server with zero required keys or CDNs. | Single-origin FastAPI monolith (`48` paths, `50` HTTP ops), vendored JS/CSS, eight-table `.local/workspace.sqlite3`, and mock/template fallbacks. | `tests/test_workspace*.py` (`193`), `tests/test_health.py` (`8`) |
| **Objective 4: GraphRAG Grounding & Honesty** | Quantify where knowledge-graph context helps or harms LLM accuracy (`12` MMLU subjects) and enforce explicit refusal gates on narrow corpora. | Decoupled `graphrag_final/` offline harness (`n = 1,991` evaluated) plus `/retrieval.html` word-boundary + BFS refusal tree (`12` audit cases). | `tests/test_retrieval.py` (`43`), `tests/test_learning.py` (`42`) |
| **Objective 5: Engineering Rigour & Clarity** | Maintain automated backend and front-end regression gates (`0` unhandled HTTP `500`s) plus strict per-account telemetry provenance. | `29` Python test modules (`660` cases) + `6` Node CJS test files (`117` cases), CI pack validator, dual-mode `/api/reports/*` provenance gates. | `pytest` (`660` pass) & `node --test` (`117` pass) |

## 1.5 Iterative Delivery Across Cycles 1–4

We structured software construction across four incremental delivery cycles rather than big-bang integration (Sommerville, 2016). As summarised in Table 1.2, Cycles 1 and 2 established problem framing and the deterministic four-subject (12-question, 36-trap) proof of concept; Cycle 3 hardened adversarial input boundaries, added the offline MMLU GraphRAG pipeline, and onboarded our eleventh member (**Luo Wenxi**, `50106012`) to strengthen independent verification; and Cycle 4 delivered the SQLite personal course workspace, English-default `StudyGraph` unification, bounded concept learning, pack authoring tooling, and per-account `Learning Status` SQLite telemetry replacing unmeasured static mock badges.

**Table 1.2: Progressive feature and quality evolution across JC2001 Cycles 1–4.**

| Cycle | Period | Primary Engineering Additions | Key Verification & Scope Corrections |
| :---: | :--- | :--- | :--- |
| **Cycle 1** | Weeks 1–3 | Problem framing, competitor audit, persona scenarios, R01–R14 MoSCoW baseline, UML drafts. | Froze `Won't Have` cuts (R11–R14) and offline constraint after supervisor gate feedback. |
| **Cycle 2** | Weeks 4–6 | FastAPI monolith, 12-question / 36-trap seed bank, five-state quiz UI, Trap Drawer, initial unit tests. | Replaced naive `snake_case`/`camelCase` mismatches with bidirectional `CamelModel` schemas. |
| **Cycle 3** | Weeks 7–8 | Bank expanded to `17` items / `9` subjects / `51` traps; offline Neo4j MMLU pipeline (`n = 1,991`); `Luo Wenxi (50106012)` joined QA (`11` members). | Disclosed negative MMLU deltas (Physics -1.32 pp, US History -1.00 pp); isolated Neo4j from runtime. |
| **Cycle 4** | Weeks 9–12 | Eight-table SQLite Workspace & `learning_attempts` (`35+3` ops), PDF/PPTX/DOCX parsing, progressive `2N+1` study guide, `@openmaic/generation@0.3.32` IPC, `/retrieval.html` refusal prototype, pack CLI (`C4-01`/`C4-02` fixed), EN-default SPA, per-account `#view-report` (`Learning Status`). | Replaced unlinked mock radar telemetry in `#view-report` with account-scoped SQLite attempt history while preserving explicit `seed_baseline` legacy API mode; expanded regression gate to `660` Python + `117` Node checks (`777` total, `0` failures). |

## 1.6 Explicit Claims, Non-Claims, and Report Structure

Rigorous engineering reporting separates verified software facts from hypotheses we have not tested clinically (Sommerville, 2016). Accordingly:

- **What we claim and prove empirically:** Our delivered system installs cleanly and runs end-to-end offline on a single localhost port (`127.0.0.1:8000`); all `777` automated tests (`660` `pytest` cases across `29` modules and `117` Node assertions across `6` modules) pass deterministically with zero warnings; every curated distractor routes via $O(1)$ lookup to an audited `TrapDetail`; workspace ownership and PBKDF2 authentication isolate separate SQLite profiles and `learning_attempts` telemetry cleanly (`test_learning_records.py`, `23` cases); bounded concept retrieval refuses out-of-scope queries on `/learn` cleanly; and our MMLU evaluation accurately measures context-injection effects across `1,991` sampled items (`+0.50 pp` micro / `+0.60 pp` macro, including disclosed negative transfers).
- **What we explicitly do not claim:** We conducted no institutional ethics-approved human cohort trial, and therefore make no statistical claim regarding examination score improvements or long-term learning retention. Unparameterised `GET /api/reports/*` payloads retain explicit `seed_baseline` markers for legacy API compatibility, whereas parameterised account-mode payloads (`account_records` / `no_records`) isolate personal practice summaries and daily accuracy trends cleanly (`dimensions` and `scores` remain empty in account mode because automated misconception radar weights are not yet calibrated). All client usability walkthroughs serve as acceptance verification scripts rather than randomised controlled trials.

Chapter 2 formalises functional requirements (R01–R18), MoSCoW prioritisation, non-functional quality thresholds, and requirement validation checks. Chapter 3 develops actors, UML use cases (UC-01 to UC-12), and our race-safe event state machine. Chapter 4 analyses the four-layer modular monolith using Kruchten's `4+1` views, class models, sequence diagrams, reuse risk trade-offs, and Architecture Decision Records (ADR-01 to ADR-08). Chapter 5 documents backend, database, parsing, scheduling, retrieval, frontend, and single-port deployment internals without source-code dumps. Chapter 6 details testing strategies, equivalence partitioning, interface error classes, SQA governance, MMLU findings, and threats to validity. Chapter 7 evaluates Objectives 1–5, reflects candidly on Git workflow history, analyses Lehman's software evolution laws, and outlines post-submission work. Harvard References, Appendix A (11-member signed `0%` Workload Profile), and Appendix B (Bidirectional RTM) conclude this report.

---

# 2 Functional and Non-Functional Requirements

## 2.1 Requirements Elicitation and User–System Separation

We derived our requirements baseline during Cycle 1 from four complementary elicitation channels (Sommerville, 2016, Ch. 4; ISO/IEC/IEEE, 2018): (1) the JC2001 project brief specifying diagnostic scope and deliverable constraints; (2) structured scenario walkthroughs constructed around Personas A and B; (3) the competitive matrix (Section 1.3) revealing where binary tools fail; and (4) oral supervisor feedback from Dr. Shahzad Mumtaz emphasising strict offline reproducibility, explicit provenance boundaries, and transparent failure reporting. Following Cycle 3, extension requests agreed through module contract reviews were formally captured under Change Control (Section 2.5) as R15–R18 without retroactively altering the Cycle 1 baseline (R01–R14).

Following software engineering best practice covered in Lecture 5 (Sommerville, 2016), we deliberately separated **user requirements**—concise natural-language statements written for learners and examiners describing observable services—from **system requirements**—precise engineering contracts specifying HTTP paths, status codes, database constraints, timing thresholds, and deterministic invariants. Confusing these two levels often causes either unimplementable wishlists for developers or incomprehensible schema jargon for stakeholders. For instance, our user requirement `"When an incorrect choice is selected offline, explain why the underlying reasoning failed without revealing the final letter prematurely"` translates into system requirement R03: `POST /api/diagnose` accepts `{question_id, selected_option}`, validates payload types against `DiagnoseRequest`, and within 5 ms resolves `OptionItem.trap_id` into a structured `TrapDetail` record whose Socratic prompt omits the correct option key.

## 2.2 Baseline Functional Requirements (R01–R14)

We prioritised all requirements using the **MoSCoW** method (`Must Have`, `Should Have`, `Could Have`, `Won't Have`) to guard a ten-week delivery envelope against uncontrolled feature creep. Figure 2.1 illustrates the resulting distribution across all `18` functional requirements (R01–R18), and Table 2.1 reports the status of our `14` baseline requirements (R01–R14) audited against our delivered Cycle 4 build. Zero candidates sit in `Could Have`: ambiguous wishes were either promoted into load-bearing `Should Have` deliverables (R07, R08, R10, R18) or consciously deferred into `Won't Have` (R11–R14).

![Figure 2.1: MoSCoW distribution across all eighteen functional requirements delivered or excluded across Cycles 1–4.](reports/figures/fig_2_1_moscow_distribution.svg)

Notice that Table 2.1 assigns `Partial` strictly to two baseline items (`R04` and `R10`) while verifying `R05` as **Met**. During earlier integration drafts, static sidebar badges and placeholder radar series risked misleading readers into believing fabricated scores represented student progress. Across Cycle 4 completion, we enforced **transparency paired with real per-account persistence**: `POST /api/reports/attempts` persists signed-in quiz and course practice answers into SQLite (`learning_attempts`), enabling `#view-report` (`Learning Status`) to display real isolated KPIs, subject accuracy breakdowns, recent 10 attempts, and empty `no_records` guidance per signed-in account (`R05` Met; verified by `test_learning_records.py`, `23` cases, and `test_no_unmeasured_learning_metrics_in_html`). At the same time, `R04` remains candidly `Partial`: while daily accuracy trend `points` compute directly from SQLite in account mode, unparameterised `GET /api/reports/*` retains its explicit `seed_baseline` compatibility fixture and five-axis competency radar dimensions remain `[]` in account mode until automated trap-weight calibration ships. Similarly, `R10` reflects our deliberate architectural decision (`ADR-02`) to run Neo4j MMLU evaluation offline while gating runtime concept retrieval strictly to our audited three-topic CS subgraph (`/retrieval.html`).

**Table 2.1: Baseline functional requirements (R01–R14), MoSCoW priority, and verified Cycle 4 status.**

| ID | User / System Requirement Summary | Priority | Status | Verified Cycle 4 Evidence & Candid Qualification |
| :-: | :--- | :---: | :---: | :--- |
| **R01** | Browse & filter curated questions by subject | Must | **Met** | Filters `17` questions across `9` subjects (`GET /api/quiz`); unknown subjects return empty HTTP `200 []`, while invalid `limit < 1` returns HTTP `422`. |
| **R02** | Submit multiple-choice response with race safety | Must | **Met** | `POST /api/diagnose` returns typed verdict; client `AbortController` discards out-of-order responses. |
| **R03** | Option-level misconception trap diagnosis | Must | **Met** | `51` `TrapDetail` records mapped `1:1` to every distractor; constant-time dictionary lookup offline. |
| **R04** | Daily accuracy trend & five-axis competency radar | Must | **Partial** | Daily `points` aggregate live from SQLite `learning_attempts` inside `#view-report`; however, 5-axis radar dimensions (`dimensions`/`scores`) and `trap_distribution` return `[]` in account mode and keep explicit `seed_baseline` on unparameterised `GET /api/reports/trend`. |
| **R05** | Per-account Learning Status summary & honest zero state | Must | **Met** | `POST /api/reports/attempts` persists quiz/course attempts cleanly by `account_id`; `#view-report` shows isolated KPIs, subject breakdown, recent 10 answers, and empty `no_records` state (`test_learning_records.py`, `23`). |
| **R06** | Profile sign-in, registration & sample demo | Must | **Met** | `auth_service.py` + SQLite `profiles` (`260,000`-iter PBKDF2 hashes + session tokens); single passwordless sample `50106070`. |
| **R07** | English-default SPA & runtime EN/ZH toggle | Should | **Met** | `SiteI18n` defaults to English (`StudyGraph`) while toggling `EN`/`ZH` without reload across `index.html`, `retrieval.html`, and course outlines. |
| **R08** | Dual visual themes (`Dark` / `Light` CSS tokens) | Should | **Met** | `theme-init.js`, `app.js` (`initTheme()`), and CSS tokens default to `dark` and switch cleanly while preserving quiz state (`frontend_requests.test.cjs` theme checks). |
| **R09** | Zero-build single-process offline execution | Must | **Met** | All vendor bundles (`ECharts`, `KaTeX`, `jsMind`) local; `python backend/run.py` runs completely air-gapped. |
| **R10** | GraphRAG augmentation & bounded refusal gate | Should | **Partial** | Decoupled offline Neo4j MMLU eval (`n = 1,991`) plus `/retrieval.html` 3-topic prototype; excluded from main quiz runtime to guarantee zero hallucination. |
| **R11** | Institutional cloud multi-tenant SSO server | Won't | **Excluded** | Out of local PoC scope (Section 2.5); local profiles isolated cleanly per SQLite file instead. |
| **R12** | Native iOS / Android mobile binaries | Won't | **Excluded** | Responsive web SPA serves laptop and tablet screens without platform-store maintenance. |
| **R13** | Competitive social leaderboards & UGC feeds | Won't | **Excluded** | Avoids privacy/moderation risk; replaced by opt-in read-only course sharing (`/api/workspace/sharing`). |
| **R14** | Psychometric computerised adaptive testing (CAT) | Won't | **Excluded** | Replaced by prerequisite-aware course outlines (`deeptutor_order.py`) rather than item-response theory calibration. |

## 2.3 Cycle 4 Requirement Extensions (R15–R18)

During Cycle 4 (Weeks 9–12), we expanded **StudyGraph** from a static seed-question showcase into a persistent personal revision workspace accompanied by pack-authoring tooling and reproducible retrieval benchmarks. Because these capabilities were governed through explicit Cycle 4 contract specifications rather than the Week 2 brief, we catalogue them transparently as R15–R18 in Table 2.2. Crucially, R15–R17 inherit our non-functional offline commitment (R09): uploaded files reside inside local SQLite `BLOB` storage, document parsing uses optional local `MinerU` / `Docling` virtual environments rather than third-party SaaS document APIs, and guide synthesis degrades gracefully or preserves partial checkpoints when rate-limited.

**Table 2.2: Cycle 4 functional requirement extensions (R15–R18), priority, and implementation status.**

| ID | Extended Requirement Statement | Priority | Status | Delivered Capability & Contract Boundary |
| :-: | :--- | :---: | :---: | :--- |
| **R15** | Upload & structurally parse personal course documents | Must | **Met** | Supports `PDF`, `PPTX`, `DOCX`, `TXT`, `MD` (`<= 12 MB`, `<= 150` pages, `<= 180,000` chars); flags `U+FFFD` glyph errors before AI use. |
| **R16** | Author, visualise & study concept outlines & notes | Must | **Met** | `jsMind` interactive outlines, source-page thumbnails, progressive `2N+1` bilingual study guides, and `/ask` BM25 evidence retrieval. |
| **R17** | Prerequisite-aware curriculum planning & CLI pack tools | Must | **Met** | `@openmaic/generation@0.3.32` Node IPC + `deeptutor_order.py` cycle checks; `validate_question_pack.py` validates authoring JSON (`C4-01`/`C4-02` resolved). |
| **R18** | Reproducible bounded retrieval & MMLU benchmark harness | Should | **Met** | `RetrievalService` (`12` fixed audit cases with refusal states) + `graphrag_final/systematic_eval_engine.py` reproducible offline pipeline. |

## 2.4 Non-Functional Requirements Taxonomy

In JC2001 Lecture 5, Sommerville (2016, Ch. 4) warns that vague quality slogans ("the system shall be fast and secure") are untestable during verification; every non-functional requirement must bind a concrete metric to a classification (**Product**, **Organisational**, or **External**) so trade-offs become visible. Table 2.3 organises our ten non-functional requirements (`NFR-U1` through `NFR-M2`) using that exact taxonomy and reports candidly on two thresholds where Cycle 4 reality exposed metric tension (`NFR-P2` and `NFR-M2`).

**Table 2.3: Non-functional requirements classified by Lecture 5 taxonomy, target metrics, and measured status.**

| ID | NFR Class | Attribute & Target Threshold | Measured Cycle 4 Result | Status |
| :-: | :--- | :--- | :--- | :---: |
| **NFR-U1** | Product (Usability) | Navigate from landing portal to first distractor diagnosis within `<= 3` clicks without reading docs. | Reached in `2` clicks (`Enter Study Workspace -> Select Option`); Trap Drawer keeps stem intact. | **Met** |
| **NFR-U2** | Product (Accessibility) | Instant EN/ZH toggle + Dark/Light theme switching without losing current question or draft state. | Verified across `117` Node UI assertions (`SiteI18n` EN default, `theme-init.js` dark default & toggle state preserved). | **Met** |
| **NFR-P1** | Product (Latency) | Diagnostic API P95 response `< 100 ms` locally (`POST /api/diagnose`, `/api/quiz`). | Observed ~1.5–4 ms local round-trip on curated $O(1)$ lookup path. | **Met** |
| **NFR-P2** | Product (Load Time) | Cold first contentful paint (FCP) `< 100 ms` on localhost browser reload. | `~392 ms` measured with vendored `ECharts`, `KaTeX`, `jsMind` parsed eagerly on initial load. | **Unmet** |
| **NFR-R1** | Product (Availability) | Core quiz, diagnosis, SQLite workspace, and `/retrieval.html` execute `100%` offline without API keys. | Verified in air-gapped pytest + Node runs (`DASHSCOPE_API_KEY` & `QWEN_API_KEY` cleared). | **Met** |
| **NFR-R2** | Product (Safety) | Zero unhandled HTTP `500` responses under malformed, truncated, or high-burst input (`401/404/409/422`). | `38` adversarial backend tests + `12` stress tests pass (`0` unhandled `500`s). | **Met** |
| **NFR-S1** | Organisational / Security | Parameterised SQL (`?` placeholders), PBKDF2 hashing, strict origin/host binding, XSS escaping. | `WorkspaceStore` & `LearningRecordStore` use parameterised SQLite queries; `260k` PBKDF2; session-only API keys; `study-math.js` escapes HTML/links. | **Met** |
| **NFR-S2** | External (Privacy) | Zero committed credentials, hardcoded Aura host URIs, or learner SQLite blobs in Git. | `.local/` gitignored; hardcoded legacy Aura host URI removed (`index.html`); keys stripped from error strings. | **Met** |
| **NFR-M1** | Organisational (Modularity) | Clean separation across SPA presentation, HTTP routers, services, schemas, and tests. | `7` routers (`48` paths / `50` ops), stateless domain services, `CamelModel` boundary contracts. | **Met** |
| **NFR-M2** | Organisational (Testability) | Automated test suite green (`>= 140` cases, `0` failures) in fast local CI (`<= 10 s` baseline goal). | **`777` passed (`660` Python + `117` Node, `0` failures, `0` warnings)**; wall time **`~148 s`** (`~120 s` Python + `~28 s` Node) due to real SQLite, ZIP, PDF, and Node IPC tests. | **Partial** |

Two candid trade-offs explain `NFR-P2` and `NFR-M2` cleanly without masking deficits:

1. **Why `NFR-P2` misses `< 100 ms`:** Vendoring full offline libraries (`ECharts`, `KaTeX`, `jsMind`) eliminates external network failure (`NFR-R1`) at the measurable price of parsing roughly `1 MB` of JavaScript eagerly on cold load (`392 ms`). Rather than relaxing `NFR-P2` silently to hide the regression, we retain it honestly and schedule lazy module loading for Phase 1 post-course evolution (Chapter 7).
2. **Why `NFR-M2` takes `~148 s` despite passing `777 / 777` checks:** Our Cycle 1 latency target (`<= 10 s`) applied solely to the in-memory `189`-case quiz suite. Expanding to `660` Python tests (`29` modules) and `117` Node tests (`6` modules) introduced real temporary `SQLite` database creation per test, `PBKDF2` `260,000`-iteration password hashing inside auth/profile isolation suites (`8` security tests + `58` workspace tests), cross-account `learning_attempts` persistence checks (`23` tests), synthetic `PDF`/`PPTX`/`DOCX` binary extraction, and genuine `@openmaic/generation` Node subprocess spawns. Slowing total execution from `2.5 s` to `~148 s` buys high-confidence defect detection against file-system, cryptographic, and IPC regressions that mocked in-memory stubs cannot catch.

## 2.5 Requirements Validation, Exclusions, and Change Governance

Before locking each cycle's scope, we subjected our specification tables to the five validation checks defined in JC2001 Lecture 5 (Sommerville, 2016): **validity**, **consistency**, **completeness**, **realism**, and **verifiability**. Table 2.4 records concrete defects uncovered and fixed during specification reviews.

**Table 2.4: Requirements validation checks applied across Cycles 1–4 (Sommerville, 2016, Ch. 4).**

| Validation Check | Engineering Question Asked | Concrete Defect Detected & Resolved |
| :--- | :--- | :--- |
| **Validity** | Do requirements reflect real learner needs rather than developer assumptions? | Supervisor & user reviews removed unrequested gamified badges cleanly when radar metrics lacked cross-session backing, then wired `#view-report` strictly to authentic signed-in SQLite attempt history (`learning_attempts`). |
| **Consistency** | Do any two requirements contradict one another across layers? | `NFR-R1` (offline) conflicted with live cloud Neo4j plans under `R10`; resolved by decoupling Neo4j to `graphrag_final/` offline scripts (`ADR-02`). |
| **Completeness** | Are exception paths, boundary inputs, and user roles covered? | Cycle 4 audit found missing `UnicodeDecodeError` handling and dropped optional fields in pack round-trips; logged and fixed as `C4-01` & `C4-02`. |
| **Realism** | Can an 11-member group build and test every requirement within ten weeks? | Excluded R11–R14 (`Won't Have`) upfront rather than shipping half-built cloud tenancy or broken native mobile wrappers. |
| **Verifiability** | Can an automated script objectively pass/fail each requirement? | Replaced subjective wording ("clear math rendering") with testable regex, JSON schema, and HTTP status assertions across `777` checks. |

Our four `Won't Have` exclusions (R11–R14) represent deliberate engineering risk mitigation rather than unfinished stubs: multi-tenant cloud infrastructure (R11) and public user-generated leaderboards (R13) introduce GDPR/moderation duties unsuitable for a local coursework artifact; native Android/iOS binaries (R12) duplicate maintenance compared with a responsive ES6+ web shell; and item-response-theory adaptive test assembly (R14) optimises exam quantity rather than misconception diagnosis quality. All requirement evolutions after Cycle 2 followed interface contract specifications (`reports/final_report/ch*/cycle4/contract.md`) reviewed across module owners and QA before merging into the integration branch.

---

# 3 Use Cases and Requirements Modelling

## 3.1 System Context, Actors, and Boundary Definition

In JC2001 Lecture 6 (Sommerville, 2016, Ch. 5), system modelling begins by fixing the operational boundary separating responsibilities discharged inside software from external actors and external infrastructure. Defining that boundary precisely prevented scope ambiguity during Cycle 4: real student profile data stays inside our local FastAPI/SQLite monolith, whereas optional model endpoints, Node IPC outline generation, and offline MMLU benchmarks cross explicitly documented interfaces.

Five distinct actors interact with **StudyGraph**:

1. **Independent Learner:** Navigates `view-quiz`, `view-tutor`, `view-graph`, and `/retrieval.html` to practise curated questions, inspect five-layer trap diagnoses, explore prerequisite graphs, and test bounded computer architecture concepts.
2. **Returning Learner & Document Owner:** Authenticates via PBKDF2-backed local sessions (`auth_service.py`), creates personal courses in `.local/workspace.sqlite3`, uploads lecture decks, reviews extracted page previews and `jsMind` outlines, initiates progressive bilingual study guides, and saves practice responses.
3. **Content Author:** Uses `scripts/validate_question_pack.py` cleanly at the command line to prepare, verify, and round-trip portable JSON question packs (`question_parser.py`) prior to inclusion.
4. **Public Guest Reader:** Views opt-in published student course summaries read-only (`portal-profiles.js`) without ever reading saved practice answers, mastery flags, or private session credentials.
5. **Reviewer / Module Examiner:** Starts the local process (`python backend/run.py`), probes `/api/health` and `/api/health/llm`, inspects dual-mode `seed_baseline` vs. account-scoped Learning Status provenance (`#view-report`), verifies bounded retrieval refusals on `/retrieval.html`, and runs our `777`-check regression suite.

## 3.2 UML 2.5 Use Case Model (`UC-01` to `UC-12`)

Following Object Management Group UML 2.5.1 notation (OMG, 2017; Cockburn, 2000), Figure 3.1 models all twelve top-level use cases across Cycles 1–4. Consistent with JC2001 Lecture 6 rules on structural stereotypes:

- **`«include»` (mandatory sub-function):** Practising any curated item (`UC-02`) necessarily triggers option-level lookup diagnosis (`UC-01`) upon submission, which in turn binds the local question concept subgraph (`UC-04`); similarly, uploading and parsing a course slide deck (`UC-07`) incorporates core outline and guide generation readiness (`UC-08`).
- **`«extend»` (conditional / optional augmentation):** Opening multi-turn dialogue inside `view-tutor` (`UC-03`) optionally extends `UC-01` only when a learner requests further clarification after seeing a distractor trap; likewise, delegating prerequisite curriculum planning to `@openmaic/generation@0.3.32` (`UC-09`) conditionally extends `UC-08` when Node IPC workers are enabled.

![Figure 3.1: UML 2.5 use case diagram defining the StudyGraph system boundary, five actors, and UC-01 to UC-12 with include and extend stereotypes.](reports/figures/fig_3_1_use_case_diagram.svg)

Table 3.1 catalogues the complete functional scope across all twelve use cases and maps every use case cleanly back to Chapters 2, 4, and Appendix B.

**Table 3.1: Summary catalogue of StudyGraph Cycles 1–4 use cases (`UC-01` to `UC-12`).**

| UC ID | Use Case Title | Primary Actor | Key Stereotype / Boundary | Linked Req. |
| :-: | :--- | :--- | :--- | :-: |
| **UC-01** | Deterministic Option-Level Trap Diagnosis | Independent Learner | Mandatory sub-flow of `UC-02`; $O(1)$ dict lookup | `R02, R03` |
| **UC-02** | Curated Multi-Subject Question Practice | Independent Learner | Filters `17` questions across `9` subjects | `R01, R02` |
| **UC-03** | Socratic AI Tutor Follow-Up | Independent Learner | `«extend»` `UC-01`; local fallback or session API key | `R03, NFR-R1` |
| **UC-04** | Explore Question Concept Subgraph | Independent Learner | `«include»` of `UC-01`; renders core/prereq/trap graph | `R03, R09` |
| **UC-05** | Bounded CS Concept Query & Refusal | Independent Learner | `/retrieval.html` word-boundary + BFS (`12` audit cases) | `R10, R18` |
| **UC-06** | Profile Authentication & Workspace Recovery | Document Owner | `PBKDF2` (`260k` iters) + sample profile `50106070` | `R06, NFR-S1` |
| **UC-07** | Course Creation & Lecture Material Upload | Document Owner | `PDF`, `PPTX`, `DOCX`, `TXT`, `MD` (`<= 12 MB / 150 pp`) | `R15` |
| **UC-08** | Interactive Outline & Progressive Guide Generation | Document Owner | `jsMind` outline + `2N+1` verified study-note synthesis | `R16` |
| **UC-09** | Topological Curriculum Planning (OpenMAIC) | Document Owner | `«extend»` `UC-08`; Node worker IPC + DeepTutor sort | `R17` |
| **UC-10** | Runtime EN/ZH Toggle & Dual Theme Switching | All Actors | `SiteI18n` EN-default toggle + Dark/Light CSS tokens | `R07, R08` |
| **UC-11** | CLI Question-Pack Validation & Round-Trip | Content Author | Enforces schema, encoding (`C4-01`), fields (`C4-02`) | `R03, NFR-M1` |
| **UC-12** | Public Read-Only Profile & Telemetry Audit | Guest / Examiner | Read-only shared guides + dual-mode reports & `#view-report` audit | `R04, R05` |

## 3.3 Structured Tabular Use Case Specifications

Tables 3.2 through 3.4 present structured specifications (Cockburn, 2000) for the three highest-risk system flows: diagnostic misconception resolution (`UC-01`), bounded retrieval refusal (`UC-05`), and course material ingestion plus progressive study-guide synthesis (`UC-07`/`UC-08`).

**Table 3.2: Structured specification for `UC-01` — Deterministic Option-Level Trap Diagnosis.**

| Field | Specification Details |
| :--- | :--- |
| **Actor & Precondition** | Independent Learner inside `view-quiz`; `QuizItem` and `OptionItem[A..D]` rendered locally. |
| **Main Success Flow** | 1. Learner selects option key (e.g. `law_1`, Key `A`). 2. Client cancels any prior controller, increments `reqSeq`, and posts JSON to `POST /api/diagnose`. 3. `DiagnosticService.diagnose_answer()` locates the item, reads `is_correct == False`, resolves `trap_id` into `TrapDetail` (`title`, `desc`, `prereq`, `radar_hit`), attaches local or optional LLM Socratic hint (`LLM_TIMEOUT = 4.0 s`, `score_delta = -5`), and returns HTTP `200 OK`. 4. Client verifies `reqSeq == activeSeq` and opens the inline five-layer Trap Drawer beneath the intact stem while highlighting Key `B`. |
| **Alternative & Exception Flows** | A1 (Correct key): returns verification panel (`score_delta = +5`). E1 (Server unreachable offline): browser deterministically evaluates local authored seed bank (`fallback`). E2 (Missing ID / malformed payload): unknown `question_id` returns safe HTTP `200 OK` (`local-safe-fallback`, `score_delta = -2`), blank keys default to `"A"`, unmapped keys fall back to the first item trap, and HTTP `422` fires strictly on non-object JSON with zero HTTP `500`s. |

**Table 3.3: Structured specification for `UC-05` — Bounded CS Concept Query & Refusal.**

| Field | Specification Details |
| :--- | :--- |
| **Actor & Precondition** | Independent Learner visits `/retrieval.html`; server has loaded `retrieval_graph.json` (`12` nodes, `9` edges). |
| **Main Success Flow** | 1. Learner submits query and subject (`cs`) via `POST /api/retrieval/compare` (`RetrievalService`) or `POST /api/retrieval/learn` (`LearningService`). 2. `RetrievalService.retrieve()` NFKC-normalises text, enforces CS scope (`unsupported_subject`), and matches word-boundary topic aliases across `{tlb, cache, pipeline}`. 3. Exactly one matched topic triggers bounded BFS (`max_hops <= 2`, `top_k <= 5`) returning cited `[node_id]` facts (`generation_mode_used = "template"` or `live_no_key` on `/compare`; authored learning cards on `/learn`). |
| **Refusal & Lexical Guards** | E1 (`unsupported_subject`): non-CS subject returns `evidence: []`. E2 (`out_of_scope` on `/learn` only): `LearningService.outside_learning_scope()` rejects software/sales homonyms (`"sales pipeline"`, `"browser cache"`, `"redis"`, `"devops"`) after retrieval, whereas `/compare` exposes unfiltered lexical behaviour (`1` known `"sales pipeline"` FP). E3 (`ambiguous_query`): `>= 2` topics asks learner cleanly to split queries. E4 (`no_match`): zero alias match returns `evidence: []`. |

**Table 3.4: Structured specification for `UC-07 / UC-08` — Course Upload, Parsing & Progressive Guide Generation.**

| Field | Specification Details |
| :--- | :--- |
| **Actor & Precondition** | Authenticated Returning Learner signed into `view-personal`; owns target `course_id` in `.local/workspace.sqlite3`. |
| **Main Success Flow** | 1. Learner uploads document (`<= 12 MB`, `<= 150` pages); backend computes SHA-256 and stores raw `BLOB` cleanly in `material_files`. 2. Parser extracts structured page blocks (`PDF`, `PPTX`, `DOCX`, `TXT`, `MD`), marking any corrupted glyph symbols `U+FFFD`. 3. Interactive `jsMind` outline displays clickable source-page links. 4. Providing a tested session API endpoint launches progressive `2N+1` study-note synthesis prioritising Chapter 1 and verifying citations before moving sections from `core_sections` / `pending_sections` into verified `sections`. |
| **Guard & Error Flows** | E1 (Unauthorised owner): HTTP `401` / `404`. E2 (File `> 12 MB` or invalid binary): HTTP `413` / `422` without mutating course materials. E3 (`U+FFFD` unresolved symbols): blocks automated exercise solutions cleanly with page preview prompt. E4 (Rate limit `HTTP 429` or mid-run pause): saves completed verified batches safely for single-click resume. |

## 3.4 Event-Driven Question & Race-Safe State Machine

Lecture 6 stresses that interactive web interfaces require explicit event-driven state modelling whenever asynchronous network requests overlap fast user navigation (Sommerville, 2016, Ch. 5). Early Cycle 2 prototypes exhibited a classic race defect: clicking Question 1 Option `A` on a throttled connection and immediately clicking `NEXT ITEM` caused the slow HTTP response from Question 1 to overwrite Question 2's Trap Drawer.

Figure 3.2 specifies our remediated Cycle 4 **UML State Machine**. Before dispatching `POST /api/diagnose`, the client aborts any active `AbortController` (`CancelledRequest` state) and increments a monotonic `reqSeq` counter. Upon response receipt (`VerdictResolved`), the UI checks the guard `[seq == activeSeq]` prior to mutating DOM state—transitioning cleanly into either `CorrectVerdict` or `MisconceptionVerdict` followed by `TrapDrawerOpen`, and resetting deterministically when clicking `RESET` or `NEXT ITEM`. Automated unit verification in `tests/frontend_requests.test.cjs` explicitly proves this guard across abort, body-parse race, and timeout scenarios (22–26).

![Figure 3.2: Event-driven question and AbortController diagnostic lifecycle state machine enforcing stale-response cancellation.](reports/figures/fig_3_2_state_machine.svg)

---

# 4 System Design and Architecture

## 4.1 Architectural Framing: Kruchten's `4+1` View Model

Architectural design translates verified requirements into structural subsystems, execution boundaries, and explicit engineering trade-offs (Lecture 8; Sommerville, 2016, Ch. 6). Following Kruchten (1995), we structured **StudyGraph** across five synchronised architectural viewpoints (Table 4.1), ensuring our runtime topology, domain schema design, and deployment unit remain coherent from code to user manual.

**Table 4.1: Mapping StudyGraph engineering design across Kruchten's (1995) `4+1` architectural view model.**

| Viewpoint | Primary Stakeholders | Architectural Abstractions in StudyGraph | Diagram Anchor |
| :--- | :--- | :--- | :--- |
| **Scenarios (+1)** | Learners, BA, QA | Option-level trap diagnosis, workspace slide synthesis, bounded concept refusal | Figure 3.1, Figure 3.2 |
| **Logical View** | Architects, Developers | `CamelModel`, `QuizItem`, `OptionItem`, `TrapDetail`, `WorkspaceStore`, `RetrievalService` | Figure 4.3 |
| **Process View** | Integration, Backend | Async FastAPI request path, `AbortController` concurrency, `2N+1` guide worker, Node IPC | Figure 4.4, Figure 5.4 |
| **Development View** | Developers, Maintainers | Four-layer modular monolith (`frontend/`, `routers/`, `services/`, `data/`), `777`-check harness | Figure 4.2, Figure 5.1 |
| **Physical View** | Examiners, Deployment | Single OS process (`127.0.0.1:8000`), vendored static files, `.local/workspace.sqlite3`, optional subprocesses | Figure 4.1, Figure 5.3 |

## 4.2 System Context and Four-Layer Modular Monolith

Figure 4.1 establishes our **System Context Model** (Physical & Environment View). Every learner workflow runs inside one localhost ASGI process (`uvicorn backend.app.main:app --port 8000` or `python backend/run.py`) backed by local file persistence (`.local/workspace.sqlite3`) and vendored client bundles (`frontend/vendor/`). External dependencies—user-configured OpenAI-compatible/DashScope HTTPS endpoints, optional local `MinerU`/`Docling` document engines, the local Node `@openmaic/generation@0.3.32` subprocess, and our decoupled `graphrag_final/` MMLU evaluation scripts—sit strictly across narrow, mock-tested interfaces so that unplugging network connectivity or external binaries never breaks core functionality (`NFR-R1`).

![Figure 4.1: System context model delineating the single-origin localhost server boundary, local SQLite storage, and optional external interfaces.](reports/figures/fig_4_1_context_model.svg)

Inside that process boundary, we organised source modules around a strict **Four-Layer Modular Monolith** (Figure 4.2), combining the **Layered Architecture** and **Repository** architectural patterns discussed in Lecture 8 (Fielding, 2000; Sommerville, 2016):

1. **Layer 1 — Presentation Layer (`frontend/`):** Zero-build HTML/CSS/ES6+ SPA mounted via `StaticFiles(directory="frontend", html=True)` with `Cache-Control: no-store` headers (`test_frontend_updates_are_not_kept_in_browser_cache`). Responsible exclusively for UI state transitions, KaTeX/`jsMind`/ECharts rendering, session-scoped API keys, and escaping untrusted strings. Contains zero hardcoded grading keys.
2. **Layer 2 — HTTP Interface Layer (`backend/app/routers/`):** Seven FastAPI routers exposing `48` unique paths and `50` HTTP operations under `/api/*`. Discharges transport-only duties: parsing query/body Pydantic models, enforcing Bearer token sessions (`get_authenticated_owner`), verifying course ownership, and mapping domain exceptions cleanly to HTTP `401`/`404`/`409`/`413`/`422` without ever emitting raw tracebacks.
3. **Layer 3 — Domain Services Layer (`backend/app/services/`):** Transport-agnostic business modules (`quiz_service`, `diagnostic_service`, `auth_service`, `report_service`, `learning_records`, `retrieval_service`, `workspace_guide`, `workspace_ai`, `document_understanding`, `teaching_planner`, `openmaic_runtime`, `question_parser`). Dependency injection (e.g., passing `quiz_repo` into `DiagnosticService`) keeps logic unit-testable directly without spinning up sockets.
4. **Layer 4 — Data & Knowledge Layer (`backend/app/data/`, `models/`, `.local/`):** Immutable authored seed structures (`17` `QuizItem`s, `51` `TrapDetail`s), audited CS retrieval JSON (`12` nodes, `9` edges), `CamelModel` boundary schemas, and relational SQLite persistence (`WorkspaceStore` + `LearningRecordStore`, eight tables).

![Figure 4.2: Four-layer modular monolith architecture illustrating Cycle 4 responsibilities across 50 HTTP operations, domain services, and 8-table SQLite storage.](reports/figures/fig_4_2_four_layer_architecture.svg)

## 4.3 Domain Class Model and Relational Boundaries

Following JC2001 Lecture 7 principles on Object-Oriented Modelling (Sommerville, 2016, Ch. 5; Gamma et al., 1994), we distinguish inheritance (**generalisation**), strong lifecycle ownership (**composition**), and decoupled reference (**association**) explicitly inside Figure 4.3 rather than drawing generic boxes.

- **Generalisation (`CamelModel`):** All domain DTOs (`QuizItem`, `OptionItem`, `TrapDetail`) inherit validation and dual-alias serialisation from an abstract Pydantic v2 base (`CamelModel`). Incoming payloads using either `snake_case` (`selected_option`, `trap_id`, `is_correct`) or `camelCase` (`selectedOption`, `trapId`, `isCorrect`) normalise cleanly before reaching business logic.
- **Composition (`QuizItem` owns `OptionItem[4]` and `GraphData`):** Each curated question owns exactly four options and an embedded local subgraph (`GraphNode` + `GraphEdge`); options cannot exist independently of their parent `QuizItem`.
- **Bijective Association (`OptionItem` to `TrapDetail`):** Every distractor option carries an optional `trap_id` foreign reference resolving directly into its parent question's `traps` map (0–3 distractors per item). A startup/CI invariant verifies `100%` referential closure: zero dangling `trap_id`s and zero orphan `TrapDetail` records exist.
- **Boundary Decoupling (`WorkspaceStore` & `RetrievalService`):** Rather than coupling relational workspace accounts or three-topic retrieval graphs onto `QuizItem`, Cycle 4 isolates them cleanly into dedicated persistence and BFS traversal classes connected only through explicit service signatures (Chapter 5).

![Figure 4.3: UML class diagram showing CamelModel generalisation, composition of QuizItem/OptionItem/GraphData, TrapDetail resolution, and decoupled Workspace/Retrieval boundaries.](reports/figures/fig_4_3_class_diagram.svg)

## 4.4 Runtime Sequence and Concurrency Safety

Figure 4.4 traces an end-to-end distractor submission (`law_1`, Key `A`) across the Learner, browser `AbortController`, `DiagnoseRouter`, and `DiagnosticService`. Notice two architectural guarantees depicted directly on the lifelines: first, there is zero Neo4j or cloud database query anywhere inside the hot diagnostic path (latency stays below `5 ms` locally); second, steps `2` and `9` enforce strict client sequence validation (`reqSeq == activeSeq`), eliminating out-of-order UI corruption when learners browse rapidly across subjects.

![Figure 4.4: Sequence diagram tracing POST /api/diagnose, O(1) trap lookup, optional offline Socratic degradation, and client AbortController guard.](reports/figures/fig_4_4_seq_diagnose.svg)

## 4.5 Component Reuse and COTS Risk Management

In JC2001 Lecture 15 (Sommerville, 2016, Ch. 15), component reuse is framed as an economic trade-off: reusing mature libraries slashes implementation effort and defect rates, yet introduces **vendor lock-in**, **version drift**, **opaque defect propagation**, and **licence compliance obligations**. We balanced these forces consciously across four COTS/open-source reuse decisions summarised in Table 4.2.

**Table 4.2: Software reuse inventory, integration boundary, and mitigation of Lecture 15 reuse risks.**

| Reused Component | Reuse Scope & Purpose | Identified Risk (Lecture 15) | Concrete Mitigation Applied |
| :--- | :--- | :--- | :--- |
| **Apache ECharts, KaTeX, jsMind** (`frontend/vendor/`) | Data charts, LaTeX math typesetting, mind-map rendering. | CDN outages break offline mode (`R09`); CDN script tampering. | Vendored fixed verified bundles directly in `frontend/vendor/`; disabled HTML trust in KaTeX (`trust: false` inside `study-math.js`). |
| **`@openmaic/generation@0.3.32`** (`integrations/openmaic/`) | Curriculum outline staging via Node `worker.mjs`. | Version drift across npm trees; exposing user API keys to external JS dependency graphs. | Pinned package in `integrations/openmaic/package.json`; subprocess uses isolated allowlisted env (`PATH`, `SYSTEMROOT`)—Python keeps all keys and executes LLM callbacks directly. |
| **DeepTutor Topological Sort** (`deeptutor_order.py`) | Module prerequisite dependency sorting (`_topological_sort`). | Permissive upstream helper silently breaks or ignores self-loops/missing fragments. | Kept licence attribution cleanly while wrapping with strict local cycle, missing-ID, duplicate-module, and `1..N` fragment-coverage validators (`teaching_planner.py`). |
| **MinerU 4.2.2 / Docling 2.150.1** (`.local/` optional) | Local slide OCR and LaTeX formula extraction. | Docling spot checks showed dropped minus signs on math slides (`document-understanding.md`). | Flagged standalone Docling formulas automatically as needing verification; isolated runtimes inside optional Python 3.12 virtual environments outside core `.venv`. |

## 4.6 Architecture Decision Records (ADR-01 to ADR-08)

Every consequential structural choice—including candid reversals of earlier Cycle 1–2 assumptions—was documented as an Architecture Decision Record (Table 4.3). Crucially, ADR-02 and ADR-07 reflect empirical honesty: negative MMLU findings (`-1.32 pp` in Physics) convinced us never to inject unguarded graph retrieval into curated quiz grading (ADR-02), while earlier unlinked sidebar widgets led us to strip fabricated radar scores first and later connect `#view-report` exclusively to real account-scoped SQLite attempt records (`learning_attempts`) while keeping unparameterised `/api/reports/*` calls marked `seed_baseline` (ADR-07).

**Table 4.3: Architecture Decision Records (ADR-01 to ADR-08) governing StudyGraph Cycles 1–4.**

| ADR | Architectural Decision | Alternatives Rejected | Empirical Rationale & Observed Consequence |
| :-: | :--- | :--- | :--- |
| **ADR-01** | Single-origin FastAPI + zero-build SPA monolith on `:8000`. | Separate Vite/React dev server + CORS microservice split. | Eliminates build tooling, Node runtime prerequisite for launch, and browser preflight errors; enables single-command startup. |
| **ADR-02** | $O(1)$ curated trap dictionary at runtime; Neo4j/MMLU decoupled offline. | Live Neo4j + LLM RAG generation on every quiz click. | Preserves `< 5 ms` zero-hallucination determinism (`R03`, `R09`) and avoids `Physics -1.32 pp` graph-noise contamination on runtime paths. |
| **ADR-03** | Zero external DB for quiz runtime + local 8-table SQLite for workspace & telemetry. | Mandatory external PostgreSQL / cloud Aura cluster. | Preserves zero-setup air-gapped marking while giving personal courses and account Learning Status durable ACID storage. |
| **ADR-04** | Shared `CamelModel` Pydantic v2 DTO base class. | Manual dictionary unpacking per router. | Immediately cured Cycle 2 `snake_case` vs. `camelCase` field mismatches between Python handlers and browser JavaScript. |
| **ADR-05** | Local optional `MinerU`/`Docling` virtual environments + page previews. | Third-party cloud PDF-to-Markdown SaaS APIs. | Protects user slide privacy and offline compliance (`NFR-S2`), exposing `U+FFFD` glyph warnings transparently. |
| **ADR-06** | Progressive `2N+1` course guide scheduler with bounded concurrency (`<= 4`). | Blocking `3N` synchronous sequential generation requests. | Cut LLM call count per `N`-batch course from `3N` to `2N+1` while allowing chapter switching without aborting in-flight work. |
| **ADR-07** | Dual-mode `/api/reports/*`: SQLite per-account telemetry + legacy `seed_baseline` marker. | Fabricating personal mastery scores or breaking unparameterised consumers. | Prevents users or examiners from mistaking curriculum baselines for personal performance (`test_no_unmeasured_learning_metrics_in_html`, `test_learning_records.py`). |
| **ADR-08** | Subprocess isolation with allowlisted `env` + Python-owned LLM callbacks. | Forwarding raw `os.environ` or API keys to Node child processes. | Prevents leaking secrets to third-party npm packages while running real `@openmaic/generation` cleanly on Windows and macOS. |

---

# 5 Implementation

## 5.1 Repository Packaging and Module Structure

We translated the four-layer architecture of Chapter 4 directly into clean, cohesive source packages (`backend/`, `frontend/`, `integrations/openmaic/`, `scripts/`, `graphrag_final/`, and `tests/`) with zero hidden code generators or bundler toolchains. Figure 5.1 maps the exact package tree across our delivered archive, highlighting how `backend/app/main.py` mounts all seven API routers under `/api/*` alongside static browser directories (`/` and `/retrieval.html`).

![Figure 5.1: Package and directory organisation across StudyGraph backend, zero-build frontend, OpenMAIC Node IPC bridge, scripts, and test suites.](reports/figures/fig_5_1_software_structure.svg)

To enforce strict low-coupling and high-cohesion engineering discipline (Sommerville, 2016), no HTTP router accesses SQLite cursors or file system paths directly, and no storage module imports FastAPI transport objects. Table 5.1 summarises the key Python and ECMAScript runtime modules along with their exact non-empty line-of-code counts (excluding blank and whitespace-only lines via `line.strip() != ""`) and single-responsibility boundaries.

**Table 5.1: Key implemented runtime modules across backend, frontend, and local IPC integrations (exact non-empty LOC counts).**

| Package / Module Group | LOC | Primary Responsibility | Architectural Boundary |
| :--- | :---: | :--- | :--- |
| `backend/app/main.py`, `config.py` | `120` | FastAPI factory (`90`), localhost origin/host guard, `StaticFiles` mounts, settings (`30`). | Top-level ASGI wiring only. |
| `backend/app/routers/` (`7` routers + `__init__`) | `944` | HTTP parsing, Pydantic validation, bearer sessions, status mapping (`935` in `7` routers + `9` init; `50` ops). | Zero direct SQL or LLM SDK imports. |
| `diagnostic_service.py`, `quiz_service.py` | `459` | Curated item filtering (`9` subjects) & $O(1)$ `trap_id` resolution (`diagnose_answer()`). | Pure injected `quiz_repo` domain logic. |
| `question_parser.py`, `validate_question_pack.py` | `675` | Portable authoring pack validation, UTF-8 handling (`C4-01`), field round-trip (`C4-02`). | Standalone CLI + testable service. |
| `workspace_store.py`, `auth_service.py`, `learning_records.py` | `1,030` | Eight-table SQLite persistence (`547` + `386` for `learning_attempts`) & PBKDF2 hashing (`260k` iters, `97`). | Parameterised SQL (`?` bindings) only. |
| `document_understanding.py`, `material_parser.py` | `419` | `PDF`/`PPTX`/`DOCX`/`TXT`/`MD` ingestion (`172`), page-block extraction (`247`), `U+FFFD` quarantine. | Local parsing; optional isolated `.local/` OCR. |
| `workspace_guide.py`, `workspace_ai.py`, `teaching_planner.py`, `openmaic_runtime.py`, `deeptutor_order.py`, `worker.mjs` | `1,676` | `2N+1` progressive guide scheduler, BM25 `/ask` grounding, Node IPC outline call, topological sorting. | Subprocess allowlist (`PATH`, `SYSTEMROOT`); Python owns API keys. |
| `retrieval_service.py`, `learning_service.py` | `332` | Three-topic CS alias matching (`RetrievalService` `/compare`, `228` LOC) + homonym scope gate (`LearningService` `/learn`, `104` LOC). | Static audited `retrieval_graph.json`. |
| `report_service.py` | `210` | Unparameterised summary/trend compatibility structures stamped explicitly `seed_baseline`. | Isolated from real user history in `learning_records.py`. |
| `frontend/` (`2` HTML, `3` CSS, `10` JS modules) | `13,343` | Overview portal, Trap Drawer, `AbortController` guard, `#view-report` Learning Status, dark-default `theme-init.js`, `SiteI18n` (EN default), KaTeX/`jsMind` views. | Browser `sessionStorage` keys only; zero inline grading keys. |

## 5.2 REST Interface Contracts and `CamelModel` Normalisation

Across Cycles 1–4, our public HTTP interface grew deliberately from nine core proof-of-concept operations to `48` unique paths exposing `50` HTTP operations across seven FastAPI routers (Table 5.2). Every endpoint rejects structural errors cleanly via FastAPI schema validation (`HTTP 422`), enforces ownership on personal course assets (`HTTP 401`/`404`), guards conflicting parse/guide runs (`HTTP 409`), and caps file upload sizes (`HTTP 413`).

**Table 5.2: Complete REST API router inventory verified from live FastAPI OpenAPI metadata (`48` paths, `50` operations).**

| Router Group | Ops | Paths Exposed | Verification Coverage |
| :--- | :---: | :--- | :--- |
| **`health`** | `2` | `GET /api/health`, `GET /api/health/llm` | `test_health.py` (`8`), `test_llm_health.py` (`36`) |
| **`quiz`** | `1` | `GET /api/quiz` (subject-filtered curated bank of `17` items across `9` subjects) | `test_quiz.py` (`21`) |
| **`diagnose`** | `1` | `POST /api/diagnose` ($O(1)$ option evaluation, `TrapDetail`, optional Socratic rephrasing) | `test_diagnose.py` (`10`), `test_cycle4_dynamic_quiz_flow.py` (`4`) |
| **`reports`** | `3` | `POST /api/reports/attempts`, `GET /api/reports/summary`, `GET /api/reports/trend` (per-account SQLite when `?account_id=` set; `seed_baseline` otherwise) | `test_reports.py` (`29`), `test_learning_records.py` (`23`) |
| **`auth`** | `3` | `GET /api/auth/demo-users`, `POST /api/auth/login`, `POST /api/auth/register` | `test_auth.py` (`15`), `test_local_security.py` (`8`) |
| **`retrieval`** | `5` | `GET /api/retrieval/corpus`, `/lessons`; `POST /compare`, `/learn`, `/practice` | `test_retrieval.py` (`43`), `test_learning.py` (`42`) |
| **`workspace`** | `35` | Authenticated CRUD across courses, material uploads, page/block/figure binary previews, `jsMind` outlines, progressive study guides (`guide`, `guide/priority`), `/ask`, `/practice`, profile major updates, and public read-only sharing endpoints | `test_workspace.py` (`58`), `test_workspace_guide*.py` (`112`), `test_workspace_visuals.py` (`19`), `test_workspace_practice.py` (`4`), `test_public_profiles.py` (`15`) |

During early Cycle 2 integration, mixed `snake_case` Python attributes (`selected_option`, `trap_id`, `is_correct`) and `camelCase` JavaScript payloads (`selectedOption`, `trapId`, `isCorrect`) triggered subtle HTTP `422` bugs and silent `undefined` drawer renders (Chapter 7). We cured this defect class permanently through our Pydantic v2 `CamelModel` base class paired with `@model_validator(mode="before")` and `@model_validator(mode="after")` normalisation (`models/quiz.py`, `models/common.py`). Both client requests using camelCase and Python/CLI requests using snake_case parse into identical internal attributes cleanly, eliminating translation boilerplate inside routers.

## 5.3 Curated Seed Question Bank and CLI Pack Validator

Our core diagnostic bank (`backend/app/data/seed_questions.py`) grew from `12` items across `4` subjects (`36` traps) in Cycle 2 to `17` audited questions spanning `9` undergraduate disciplines (`law`: 3, `cs`: 3, `econ`: 3, `se`: 3, `or`: 1, `mis`: 1, `prob_stat`: 1, `mkt`: 1, `eng`: 1), `68` `OptionItem` choices, and `51` `TrapDetail` objects in Cycle 3–4. Unlike generic answer explanations that reiterate why the correct letter works, every distractor trap encodes three pedagogically actionable fields (Table 5.3) anchored along our deterministic causal traversal chain (Figure 5.2).

**Table 5.3: Three-part structure of each `TrapDetail` record illustrated with verified seed item `law_1` (`Option A`).**

| `TrapDetail` Field | Concrete Example Payload (`law_1`, `trap_law_1`) | Pedagogical Role in Trap Drawer |
| :--- | :--- | :--- |
| **`title`** | *Classic Distractor Trap: Confusing a 3-Year General Limitation Period with a Statutory Exclusion Period* | Names the specific cognitive fallacy cleanly in under one line so learners recognise the error archetype. |
| **`desc`** | Explains Civil Code Art. 152 (fraud carries a non-extendable `1`-year exclusion period from date of awareness, distinct from general `3`-year claim limitation). | Demonstrates *why* Distractor `A` felt tempting while invalidating its legal premise directly. |
| **`prereq`** | *Prerequisite Distinction: Claim Rights vs. Formative Rights & Preclusive Statutory Timeframes* (`radar_hit`: `trapDefense`) | Anchors remediation to the missing foundational rule inside the question subgraph (`UC-04`). |

![Figure 5.2: Deterministic diagnostic causal chain tracing a distractor click through O(1) lookup to the five-layer Trap Drawer.](reports/figures/fig_5_2_trap_causal_chain.svg)

Because manual growth of Python seed modules risks human copy-paste bugs (omitting a `trap_id` or assigning two correct keys), Cycle 4 delivered an authoring ingestion service (`backend/app/services/question_parser.py`) and CLI validator (`scripts/validate_question_pack.py`). Unified cleanly inside Table 5.4 (Section 5.5), we uncovered and repaired two concrete Cycle 4 defects (`C4-01` and `C4-02`) during cross-module code auditing: previously, non-UTF-8 authoring files crashed unhandled inside `parse_question_pack_file()`, and round-trip exports silently stripped `socratic_prompt` and embedded `graph` subgraphs. Both previously `xfail`-marked tests inside `tests/test_cycle4_integration.py` now pass cleanly without exceptions.

## 5.4 Deterministic Diagnostic Engine and Local LLM Health Guard

The runtime verdict procedure in `DiagnosticService.diagnose_answer()` intentionally separates deterministic truth resolution from optional generative fluency (`ADR-02`):

1. **Lookup Resolution (`< 2 ms`):** Given `question_id` and `selected_option`, the injected `quiz_repo` retrieves the matching `QuizItem`. Crucially, if a lookup misses (`not question`), the engine never raises an unhandled `500` or generic `404` HTML error: instead it returns a graceful deterministic HTTP `200 OK` fallback (`model_used = "local-safe-fallback"`, `trap_id = "trap_fallback"`, `score_delta = -2`), while blank strings default to `"A"` and unmapped option keys resolve deterministically to the item's first distractor trap (HTTP `422` fires strictly when malformed requests fail Pydantic JSON object parsing). No language model is ever asked whether Option `A` or `B` is correct.
2. **Feedback Assembly:** If `is_correct` is true, the response sets `score_delta = +5`, passes the authoritative item explanation (`is_correct = true`, `fallback_mode = false`), and leaves `trap_detail` null. If false, it resolves `option.trap_id` deterministically from `question.traps`, attaches the three-part `TrapDetail` and prereq graph payload, and assigns `score_delta = -5`.
3. **Socratic Conditioning Gate:** Pre-authored non-spoiling Socratic guidance is always attached (`model_used = "local-knowledge-seed"` offline). Only when a non-mock `QWEN_API_KEY` or `DASHSCOPE_API_KEY` is explicitly present does `POST /api/diagnose` attempt an async HTTP call (`httpx`, bounded by `LLM_TIMEOUT = 4.0 s`) strictly to rephrase the *already-selected* trap hint without disclosing correct letters; any timeout, HTTP error, or unconfigured credential logs cleanly and returns the local Socratic fallback deterministically with zero `500` errors. Similarly, `GET /api/health/llm` inspects configuration readiness without echoing API secrets back to clients (`test_llm_health.py`).

Notice a subtle Cycle 4 bug we resolved during service refactoring: legacy stale calls inside `diagnostic_service.py` previously attempted to invoke `report_service.record_attempt(...)` despite `report_service` holding static `seed_baseline` fixtures. Removing that stale couple and injecting `quiz_repo` via constructor dependency injection restored full test isolation (`test_diagnose.py` + `test_reports.py`), while persistent per-account quiz and course telemetry moved cleanly into dedicated `learning_records.py` (`LearningRecordStore`, `learning_attempts` table) invoked explicitly via `POST /api/reports/attempts` and personal workspace practice routes, alongside `WorkspaceStore.save_attempt()`. Figure 5.5 later illustrates the live Practice Console (`#view-quiz`) immediately after selecting distractor Option `A` on `law_1`, expanding the inline five-layer Trap Drawer beneath the intact question stem and highlighting the keyed answer `B` while leaving the Socratic AI Companion sidebar ready for opt-in follow-up.

## 5.5 Personal Course Workspace: SQLite Persistence, Parsing, and Guide Scheduling

Cycle 4's largest functional expansion (`35` REST endpoints in `routers/workspace.py`) provides learners with a persistent multi-course workspace inside `.local/workspace.sqlite3`, sharing that single local database file cleanly with `LearningRecordStore` (`learning_records.py`). Figure 5.3 depicts the complete eight-table relational schema across both modules, where foreign-key constraints tether every course (`courses`), uploaded syllabus/deck metadata (`materials`), SHA-256 deduplicated binary file (`material_files`), staged study guide (`course_guides`), and saved course exercise attempt (`attempts`) cleanly to an authenticated profile (`profiles` and hashed `sessions`), while `learning_attempts` aggregates signed-in quiz and course practice telemetry strictly by `account_id`.

![Figure 5.3: Relational Entity-Relationship Diagram showing the eight SQLite tables implemented across WorkspaceStore and LearningRecordStore.](reports/figures/fig_5_3_workspace_erd.svg)

Security and ingestion pipelines enforce strict quantitative bounds across packaging and workspace storage (Table 5.4):

- **Cryptographic Identity & Session Isolation:** Registered passwords undergo salted `PBKDF2-HMAC-SHA256` derivation (`260,000` iterations, `os.urandom` salts) while session tokens are stored exclusively as cryptographic SHA-256 digests (`token_hash`). Public sharing (`/api/workspace/sharing`) defaults to *private*; toggling public read-only sharing exposes published course structures through separate read-only endpoints that strip credentials, mastery flags, and practice submissions cleanly (`test_public_profiles.py`).
- **Document Parsing & Glyph Integrity Gate:** Files up to `12 MB`, `150` pages, and `180,000` characters across `PDF`, `PPTX`, `DOCX`, `TXT`, and `Markdown` are stored in `material_files` and decomposed into page-indexed content blocks (`document_understanding.py`, `material_parser.py`). Optional isolated `MinerU` and `Docling` virtual environments support local OCR/formula layout extraction; whenever broken font maps yield `U+FFFD` replacement characters, affected pages are quarantined cleanly from AI problem solving with authenticated page-image previews displayed alongside extracted text so errors never become confident wrong formulas.
- **OpenMAIC IPC Bridge & `2N+1` Progressive Guide Scheduler:** When synthesising a multi-module course study guide (`workspace_guide.py`), `teaching_planner.py` constructs a `<= 32`-fragment inventory (refusing silent truncation past `50,000` characters) and spawns `node integrations/openmaic/worker.mjs` with a strictly filtered environment (`PATH`, `LANG`, `SYSTEMROOT` on Windows—no API keys ever cross Node IPC). Returned curriculum modules undergo strict cycle and full-coverage validation (`deeptutor_order.py`) before our scheduler writes early Chapter 1 core previews cleanly alongside full bilingual drafts (moving items from `core_sections` and `pending_sections` into verified `sections`). Limiting shared concurrency (`<= 4` active tasks) while prioritising verification (`1` verification slot per `3` dispatches) reduces batch LLM calls for `N` new batches from `3N` to **`2N + 1`**, while persisting every stage in SQLite so interrupted runs resume without charging duplicate tokens (`docs/guide-generation.md`).

**Table 5.4: Key Cycle 4 domain invariants, bounds, and concrete bug fixes verified by unit and integration suites.**

| Subsystem / Bug Fix | Enforced Bound or Corrected Defect | Verification Anchor |
| :--- | :--- | :--- |
| **Pack Loader (`C4-01`)** | Caught `UnicodeDecodeError` explicitly inside `parse_question_pack_file()`, turning corrupt encodings into structured domain errors (`HTTP 422`/exit `1`). | `test_cycle4_integration.py` |
| **Pack Exporter (`C4-02`)** | Preserved optional `socratic_prompt` and `graph` subgraphs during `export_questions_to_pack()` JSON round-trips. | `test_cycle4_integration.py` |
| **Upload Bounds (`workspace`)** | Hard limits: `<= 12 MB` (`HTTP 413`), `<= 150` pages, `<= 180,000` chars; `U+FFFD` quarantine flags unresolved formulas cleanly. | `test_workspace.py` (`58`) |
| **OpenMAIC Env (`Windows`)** | Subprocess `worker_env` passes minimal system `PATH`/`SYSTEMROOT` (`os.defpath` fallback) for Node Winsock stability with zero secret env leakage. | `test_openmaic_runtime.py` (`7`) |
| **Host Temp / NTFS Guard** | Fixed `huge.txt` pytest temp path overrun on Windows and NTFS `stat().st_mode` bitmask assertions in `test_local_security.py`. | `test_local_security.py` (`8`) |

Figure 5.6 subsequently shows the live Personal Course Workspace (`#view-personal`) signed in under a freshly created SQLite account (`Alex Chen (50109901)`, BSc BMIS), demonstrating private course creation, SHA-256 deduplicated material ingestion (`tlb_notes.md`), and tabbed navigation across uploaded sources, structured outlines, study guides, and course practice.

## 5.6 Bounded Concept Learning (`/retrieval.html`) and Single-Port Packaging

To test grounded retrieval under transparent failure boundaries (`ADR-02`), we implemented a standalone sub-application (`/retrieval.html`, `retrieval.js`, `routers/retrieval.py`, separating `retrieval_service.py` and `learning_service.py`) driven by a version-hashed three-topic Computer Architecture subgraph (`cycle4-cs-three-topics`: `tlb`, `cache`, `pipeline`; `12` `GraphFact` nodes and `9` typed edges; SHA-256 `6f77b66b1c0fa98c...`). Figure 5.4 separates both service layers explicitly: queries arriving at `RetrievalService.retrieve()` (`/api/retrieval/compare`) undergo NFKC normalisation and subject-scope verification (`subject in {"cs", "computer_science", ...}`, returning `unsupported_subject` otherwise), then match configured topic aliases at word boundaries. Zero-match or multi-topic queries halt inside `no_match` or `ambiguous_query` with `evidence = []`, whereas single-topic matches traverse `<= 2` hops (`top_k <= 5`) returning `generation_mode_used = "template"` (or `live_no_key` offline) with cited `[node_id]` anchors—deliberately exposing unfiltered lexical false positives on `/compare` such as `"Our sales pipeline needs more leads."`. Downstream, `LearningService.open()` (`/api/retrieval/learn`) invokes `outside_learning_scope(query, topic)` to catch domain-homonym collisions (`sales`, `leads`, `plumbing`, `redis`, `browser`, `devops`), halting cleanly with **`status = "out_of_scope"`** rather than serving misleading hardware explanations (`tests/test_learning.py`).

![Figure 5.4: Bounded Concept Learning architecture separating RetrievalService lexical retrieval (/compare) from LearningService homonym scope gating (/learn).](reports/figures/fig_5_4_retrieval_refusal_flow.svg)

Across the presentation layer (`frontend/`), our zero-build SPA defaults cleanly to English (`SiteI18n` in `i18n.js`) while retaining instant EN/ZH toggle and Dark/Light theme switching (`theme-init.js`). All static files (`index.html`, `retrieval.html`, `style.css`, `app.js`, `workspace.js`, `vendor/*`) mount from the same FastAPI server with `Cache-Control: no-store` headers and zero hardcoded external Neo4j hosts (`#neo4j-uri-input` initialised empty with placeholder hint). Figures 5.5 through 5.7 provide live Light-theme browser captures of our three primary student workflows—from the expanded inline Trap Drawer on `law_1` (Figure 5.5) and Personal Course Workspace material ingestion (Figure 5.6) to the live `#view-report` (*Learning Status*) dashboard (Figure 5.7) computing real KPIs (`3` attempts, `33.3%` accuracy), daily trend buckets (`12-06`), per-subject mastery bars, and recent answers strictly from `learning_attempts` without uncalibrated radar axes (`ADR-07`). Table 5.5 documents our four-step clean-checkout reproducibility workflow requiring zero external services to demonstrate the live system and run all `777` automated tests.

![Figure 5.5: Live StudyGraph Practice Console (`#view-quiz`, Light theme, EN default) showing item `law_1` after selecting distractor Option `A`, expanding the inline five-layer Trap Drawer beneath the intact stem alongside the Socratic AI Companion card.](reports/figures/fig_5_5_ui_practice_trap.png)

![Figure 5.6: Live Personal Course Workspace (`#view-personal`, Light theme, signed in as personal SQLite account `Alex Chen (50109901)`) showing course overview, drag-and-drop upload bounds, and ingested material card for `tlb_notes.md`.](reports/figures/fig_5_6_ui_workspace.png)

![Figure 5.7: Live per-account Learning Status dashboard (`#view-report`, signed in as `Alex Chen (50109901)`) computing live attempts, accuracy, daily trend bar, per-subject breakdown, and recent attempts directly from SQLite `learning_attempts` without fabricated radar axes.](reports/figures/fig_5_7_ui_learning_status.png)

**Table 5.5: Reproducible clean-checkout installation and runtime verification procedure (`docs/environment.md`).**

| Step | Action Performed From the Repository Root | Expected Verifiable Outcome |
| :-: | :--- | :--- |
| **1** | Create isolated Python 3.12+ virtual environment and install `requirements.txt` (once). | Dependencies verified offline once cached in `.venv`. |
| **2** | Execute `python -m pytest tests/ -q` and `node --test tests/frontend_*.test.cjs`. | `660` Python + `117` Node tests pass (`777 / 777`, `0` warnings). |
| **3** | Optional: run `node worker.mjs --check` in `integrations/openmaic/` & `validate_question_pack.py`. | Prints ready JSON confirming `"@openmaic/generation"` `"0.3.32"`. |
| **4** | Start `uvicorn backend.app.main:app --port 8000` (or `python backend/run.py`) and visit `:8000`. | Serves EN-default `StudyGraph` portal, `Trap Quiz`, `Workspace`, `/retrieval.html`, and `/docs`. |

---

# 6 Testing, Software Quality Assurance and Evaluation

## 6.1 Validation Testing, Defect Testing, and the Four-Tier Testing Pyramid

In JC2001 Lecture 10 (Sommerville, 2016, Ch. 8), **verification and validation** serve two distinct purposes: **validation testing** demonstrates to stakeholders that software performs as expected under representative scenarios, whereas **defect testing** searches aggressively for inputs, boundary conditions, race states, and permission bypasses that expose bugs. Because neither strategy alone suffices—green happy-path tests hide crash vulnerabilities, while pure fuzz tests leave user requirements unproved—we combined both inside a **Four-Tier Automated Testing Pyramid** (Figure 6.1) spanning **`29` Python `pytest` modules (`660` tests)** and **`6` JavaScript Node test suites (`117` tests)** totalling **`777` offline automated checks (`0` failures, `0` skipped, `0` xfailed, `0` warnings)**.

![Figure 6.1: Four-tier automated testing pyramid spanning 660 Python regression cases and 117 Node front-end checks executing completely offline.](reports/figures/fig_6_1_testing_pyramid.svg)

Crucially, every check executes completely air-gapped from external network services: `tests/conftest.py` clears `DASHSCOPE_API_KEY` and `QWEN_API_KEY` automatically, provisions an isolated temporary `SQLite` database (`tmp_path / "workspace.sqlite3"`) per test function so persistent developer state never leaks into assertions, disables local heavy ML parser subprocesses unless explicitly mocked (`parser_status`), and connects an in-memory Starlette `TestClient`. For the two genuine integration bridges tested live—Node `@openmaic/generation@0.3.32` subprocess orchestration and PDF/PPTX archive creation—tests execute the real packaging/binary pipelines locally while feeding deterministic mock responses for model endpoints.

Table 6.1 breaks down all `35` test modules (`29` Python + `6` Node) across our four testing tiers, providing a complete inventory traceable directly to `tests/`.

**Table 6.1: Complete automated verification suite inventory (`660` Python + `117` Node = `777` passing checks).**

| Pyramid Tier | Modules Executed | Cases | Core Quality Gate Enforced |
| :--- | :--- | :---: | :--- |
| **Tier 1: Domain, Seed & Pack Integrity** | `test_quiz` (21), `test_diagnose` (10), `test_question_parser` (49), `test_cycle4_integration` (30), `test_cycle4_dynamic_quiz_flow` (4), `test_auth` (15), `test_health` (8), `test_reports` (29), `test_llm_health` (36), `test_graphrag_prototype` (8), `test_study_outline` (4), `test_teaching_planner` (18) | `232` | `17`-item / `51`-trap bijection invariants, `CamelModel` dual-key aliases, `C4-01` UTF-8 & `C4-02` metadata round-trip, PBKDF2 login/register, legacy `seed_baseline` contract, mask secrets on `/health/llm`. |
| **Tier 2: API, SQLite Workspace, Reports & Frontend UI** | `test_workspace` (58), `test_workspace_guide` (85), `test_workspace_guide_parallel` (13), `test_workspace_guide_progressive` (14), `test_workspace_visuals` (19), `test_workspace_practice` (4), `test_public_profiles` (15), `test_learning_records` (23), `test_retrieval` (43), `test_learning` (42), + `6` `frontend_*.test.cjs` suites (`diagrams` 6, `math` 5, `outline_map` 4, `requests` 30, `visuals` 4, `workspace` 68: `117`) | `433` | Multi-account isolation across `8` SQLite tables (including `learning_attempts` via `POST /api/reports/attempts`), public read-only boundaries, `2N+1` guide scheduling & resume recovery, `12`-case bounded retrieval & refusal states, browser `AbortController` race guards, `SiteI18n` EN default, `theme-init.js` dark default & Dark/Light state preservation, KaTeX & normal-plot escaping. |
| **Tier 3: E2E Static Mount, Parsing & Node IPC** | `test_e2e_frontend` (12), `test_document_understanding` (19), `test_openmaic_runtime` (7), `test_cors` (16) | `54` | Single-port static serving (`/` & `/retrieval.html`), `Cache-Control: no-store`, absence of unmeasured sidebar radar/streak badges paired with `#view-report` containers (`test_no_unmeasured_learning_metrics_in_html`), `U+FFFD` formula quarantine, `@openmaic/generation` IPC worker env isolation, strict localhost CORS. |
| **Tier 4: Adversarial, Security & Empirical Stress** | `test_adversarial_backend` (38), `test_empirical_stress` (12), `test_local_security` (8) | `58` | SQL injection, XSS payloads, type confusion, over-length fields, 50-request concurrency bursts (`0` unhandled `500`s), POSIX/NTFS file permissions & secret redaction. |
| **Total Suite Gate** | **`29` Python Modules + `6` Node CJS Suites (`35` Files)** | **`777`** | **`660` passed (`~120 s`) + `117` passed (`~28 s`) = `777` Passed (`0` Failed, `0` Warnings).** |

## 6.2 Systematic Boundary Testing: Equivalence Partitioning and BVA

Lecture 10 highlights two structured black-box partition techniques—**Equivalence Partitioning (EP)** and **Boundary Value Analysis (BVA)**—to expose off-by-one defects without brute-force exhaustive enumeration (Sommerville, 2016, Ch. 8). Table 6.2 documents exact partition boundaries derived directly from code constraints in `backend/app/` and enforced in our automated tests. Notice how systematic BVA prevented silent failures across upload memory spikes (`12 MB`), syllabus truncation (`50,000` chars / `32` fragments), and major string overflow (`120` characters).

**Table 6.2: Equivalence partitioning and boundary value test matrix verified across StudyGraph inputs.**

| Input Surface | Valid Partition (`Accept`) | Boundary Values (`Below / Exact / Above`) | Invalid Partitions & Verified Outcome |
| :--- | :--- | :--- | :--- |
| **Quiz Selection** (`POST /api/diagnose`) | Object JSON with valid `question_id` and `A`–`D` (`selected_key` / `selected_option`) | `key=""`, `key="A"`, `key="E"`, `question_id="unknown"`, non-object body (`[]` / `"str"`) | Missing ID triggers HTTP `200 OK` (`local-safe-fallback`, `score_delta = -2`); `""` defaults to `"A"` and `"E"` resolves item's first trap cleanly; non-object JSON returns HTTP `422` (`0` HTTP `500`s). |
| **Upload File Size** (`workspace.py`) | Binary `<= 12 MB` (`PDF`, `PPTX`, `DOCX`, `TXT`, `MD`) | `0` bytes, `1 B`, `12 MB`, `12 MB + 1 B` (`huge.txt`) | Over `12 MB` returns HTTP `413` cleanly without writing orphan rows to SQLite `materials`. |
| **Document Length** (`material_parser.py`) | `<= 150` pages and `<= 180,000` chars | `150` pages / `151` pages; `180,000` / `180,001` chars | Exceeding bounds rejects cleanly (`HTTP 422`) or stops silent truncation; `U+FFFD` blocks auto-solving. |
| **Major Profile Title** (`workspace.py`) | Non-blank trimmed string `1..120` chars | `""` (empty), `"   "` (spaces), `120` chars, `121` chars, `123` (`int`) | Empty / `> 120` / non-string rejected cleanly (`HTTP 422`) without rolling back saved course state (`frontend_requests`). |
| **Curriculum Window** (`teaching_planner.py`) | `1..32` fragments, prompt text `<= 50,000` chars | `32` frags OK; `33` frags / `50,001` chars split or refused | Refuses silent truncation; checks cycle, duplicate ID, and full `1..N` fragment coverage. |

## 6.3 Interface Testing Across Component Boundaries

Complex defects cluster disproportionately at subsystem interfaces rather than inside single functions (Sommerville, 2016, Ch. 8). Following Lecture 10's interface taxonomy across four interface mechanisms (**parameter**, **shared-memory/database**, **procedural**, and **message-passing/IPC**) and three canonical interface error classes (**interface misuse**, **interface misunderstanding**, and **timing/race errors**), Table 6.3 records the exact boundary failures our test suite exposed and permanently closed.

**Table 6.3: Interface testing coverage mapped across Lecture 10 interface types and three interface error classes.**

| Interface Type | Subsystem Pair | Error Class Triggered (Lecture 10) | Concrete Regression Guard (`tests/`) |
| :--- | :--- | :--- | :--- |
| **Parameter Interface** | Browser JSON -> FastAPI `QuizItem` / `DiagnoseRequest` | *Misunderstanding*: client posted `camelCase` while early Cycle 2 handlers expected `snake_case`. | Fixed via bidirectional `CamelModel` validators; asserted both key forms identically across `test_diagnose.py` & `frontend_requests.test.cjs`. |
| **Shared-Memory / DB** | `WorkspaceStore` (SQLite) <-> Concurrent User Profiles | *Misuse & Leakage*: stale course polling or old account response overwriting newer signed-in UI state. | Sequence guards inside `workspace.js` + ownership checks in SQLite queries verified by `test_workspace.py` (`58`) & `frontend_workspace.test.cjs`. |
| **Procedural Interface** | `question_parser.py` <-> Authoring JSON Pack | *Misuse & Omission*: non-UTF-8 files crashed parser (`C4-01`); export omitted `socratic_prompt` / `graph` (`C4-02`). | Both fixed in `question_parser.py`; verified cleanly with removed `xfail` markers in `test_cycle4_integration.py` (`30`). |
| **Message-Passing / Async** | SPA `AbortController` <-> FastAPI `:8000` & Node IPC Worker | *Timing / Race Error*: fast item navigation displayed prior question's delayed diagnosis; Node IPC lacked Windows `PATH` / `SYSTEMROOT`. | `AbortController` + monotonic `reqSeq` checks verified in `frontend_requests.test.cjs`; allowlisted `worker_env` verified in `test_openmaic_runtime.py` (`7`). |

## 6.4 Software Quality Assurance Governance and Metrics Discipline

Following Week 11 Software Quality Assurance standards (Sommerville, 2016, Ch. 24), we separated **product standards** (enforceable artifact structures: Pydantic schema contracts, `CamelModel` field conventions, parameterised SQLite queries, `0` hardcoded credentials, `build_final_report.py` typographic compliance gates) from **process standards** (mandatory branch pull-request reviews in Cycle 4, isolated `.local/` environments, reproducible zero-key test fixtures, and contract freeze documents before cross-module implementation).

We also observed Lecture 11's crucial distinction between **control metrics** (tracking process health across sprints) and **predictor metrics** (using structural measurements to forecast runtime quality—often brittle when treated blindly). Specifically, we avoided chasing misleading vanity metrics such as raw line-count targets or synthetic frontend radar scores (`#view-report` stripped unmeasured badges ahead of account-scoped SQLite persistence in `ADR-07`). Instead, when Cycle 3's 10-second wall-clock target (`NFR-M2`) collided with slower genuine PDF/SQLite/PBKDF2 integration tests (`~120 s` Python + `~28 s` Node), we prioritised genuine defect detection power over artificially mocking out disk or cryptographic operations just to buy speed.

## 6.5 Empirical Evaluation: MMLU GraphRAG Benchmark (`n = 1,991`) and Bounded Retrieval Audit

To test empirically whether injecting structured knowledge-graph facts improves university-level reasoning accuracy—rather than assuming retrieval always helps (Lewis et al., 2020; Edge et al., 2024)—we evaluated baseline LLM prompting (`Base`) against one-hop graph-augmented prompting (`Ours`) across `12` MMLU subjects (Hendrycks et al., 2021) using our decoupled offline harness (`graphrag_final/systematic_eval_engine.py`). Across `12` headerless subject CSVs containing **`4,457` stored questions**, the evaluation engine samples `df_raw.head(200)` per subject (`line 228`), producing **`n = 1,991` total evaluated items**. Table 6.4 and Figure 6.2 report exact subject counts, Baseline vs. GraphRAG accuracy, and net percentage-point deltas.

![Figure 6.2: Accuracy delta (percentage points) comparing Baseline vs. Graph-Augmented LLM prompting across 12 MMLU subjects (n = 1,991 evaluated items).](reports/figures/fig_6_2_mmlu_delta.svg)

**Table 6.4: Subject-by-subject MMLU empirical evaluation results (`graphrag_final/final_systematic_report.csv`, `n = 1,991` evaluated from `4,457` stored items).**

| MMLU Subject | Stored Items | Evaluated (`n`) | Base Correct (`%`) | GraphRAG Correct (`%`) | Delta (`pp`) | Outcome Category |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Professional Law** | 1,534 | 200 | 122 (`61.00%`) | 127 (`63.50%`) | **`+2.50`** | Gain (Rule boundary disambiguation) |
| **High School Computer Science** | 100 | 100 | 86 (`86.00%`) | 88 (`88.00%`) | **`+2.00`** | Gain (Concept dependency clarity) |
| **Public Relations** | 110 | 110 | 80 (`72.73%`) | 82 (`74.55%`) | **`+1.82`** | Gain (Definitional precision) |
| **Econometrics** | 114 | 114 | 74 (`64.91%`) | 76 (`66.67%`) | **`+1.75`** | Gain (Estimator contrast) |
| **Miscellaneous** | 783 | 200 | 177 (`88.50%`) | 178 (`89.00%`) | `+0.50` | Marginal gain |
| **High School Biology** | 310 | 200 | 184 (`92.00%`) | 185 (`92.50%`) | `+0.50` | Marginal gain |
| **Professional Psychology** | 612 | 200 | 155 (`77.50%`) | 156 (`78.00%`) | `+0.50` | Marginal gain |
| **Electrical Engineering** | 145 | 145 | 115 (`79.31%`) | 115 (`79.31%`) | `0.00` | Tie |
| **Human Aging** | 223 | 200 | 145 (`72.50%`) | 145 (`72.50%`) | `0.00` | Tie |
| **World Religions** | 171 | 171 | 146 (`85.38%`) | 146 (`85.38%`) | `0.00` | Tie |
| **High School US History** | 204 | 200 | 177 (`88.50%`) | 175 (`87.50%`) | **`-1.00`** | **Regression (Narrative distraction)** |
| **High School Physics** | 151 | 151 | 91 (`60.26%`) | 89 (`58.94%`) | **`-1.32`** | **Regression (Symbolic formula noise)** |
| **Aggregate Totals (`12` CSVs)** | **4,457** | **1,991** | **1,552 (`77.95%`)** | **1,562 (`78.45%`)** | **`+0.50`** | **Macro avg: `77.38% -> 77.99%` (`+0.60 pp`)** |

Three engineering findings emerge directly from Table 6.4:

1. **Rule-intensive subjects benefit substantially:** Legal statutes (`Professional Law +2.50 pp`), discrete computing axioms (`HS Computer Science +2.00 pp`), and statistical estimator assumptions (`Econometrics +1.75 pp`) respond strongly when retrieved graph edges surface the exact legal or assumption boundary separating two close options.
2. **Formula-dense and chronological subjects can regress (`-1.32 pp` and `-1.00 pp`):** In High School Physics, injecting lexically related equations or peripheral neighbour concepts (`noise_ingestion` inside `systematic_eval_engine.py`) distracted baseline algebraic substitution, dropping accuracy by `2` questions (`91 -> 89` out of `151`). Similar extraneous entity noise occurred in US History (`177 -> 175`).
3. **Why these negative results justify `ADR-02` and Bounded Retrieval:** Had we shipped unguarded RAG inside `/api/diagnose`, real learners could receive misleading context exactly when strict determinism matters most. Instead, `/retrieval.html` enforces explicit corpus and scope boundaries audited across `12` fixed behavioural scenarios in `evaluation_cases.json` (Table 6.5 — yielding **`6` True Positives, `4` True Negatives, `1` disclosed False Positive** alias collision `"Our sales pipeline needs more leads."` inside `RetrievalService`, **and `1` disclosed False Negative** unseen paraphrase), proving both where lexical retrieval fails candidly on `/compare` and how `LearningService.outside_learning_scope()` catches domain homonyms cleanly with `out_of_scope` on `/learn`.

**Table 6.5: Audited twelve-case confusion matrix (`evaluation_cases.json`) for `RetrievalService` (`/compare`) and downstream scope gating (`LearningService` `/learn`).**

| Audit Class (`12` Fixed Cases) | Count | Representative Query Payload(s) | System Verdict & Verified Output Contract |
| :--- | :---: | :--- | :--- |
| **True Positive (CS Matched)** | `6` | *"Why is forwarding useful...?"*, *"Does a TLB miss always mean...?"* (EN & ZH) | `matched`: returns `<= 4` cited `[node_id]` facts via BFS (`<= 2` hops) + template/live-no-key explanation. |
| **True Negative (Refused / Held)** | `4` | *"stellar nucleosynthesis"*, *"Draw...wallpaper"*, `subject="law"`, *"Compare cache and TLB"* | `no_match` (`2`: zero substitution / word boundary against `RAW`), `unsupported_subject` (`1`), `ambiguous_query` (`1`); `evidence = []`. |
| **False Positive (Known Alias Collision)** | `1` | *"Our sales pipeline needs more leads."* | `RetrievalService` returns `matched` (known lexical collision); `LearningService` (`outside_learning_scope()`) intercepts and halts with `out_of_scope`. |
| **False Negative (Unseen Paraphrase)** | `1` | *"Why does a missing address-translation entry not force a disk read?"* | `no_match`: `evidence = []`; explicitly documented rather than guessing outside configured `TLB` aliases. |

## 6.6 Threats to Validity

Consistent with strict empirical reporting standards, Table 6.6 discloses four explicit validity threats bounding how our measurements should be interpreted.

**Table 6.6: Explicit threats to internal, construct, external, and statistical conclusion validity.**

| Validity Dimension | Identified Limitation or Confounder | Practical Engineering Scope & Mitigation |
| :--- | :--- | :--- |
| **Construct Validity** | Automated tests and MMLU accuracy deltas measure system invariants and single-turn context retrieval—not real student learning gains. | Avoided pedagogical efficacy claims in Section 1.6; scheduled longitudinal ethics-approved student trials for Phase 3 (Chapter 7). |
| **Internal Validity (Sampling)** | `systematic_eval_engine.py` evaluates `head(200)` (`1,991` items) rather than all `4,457` stored rows, and runs single-seed inference. | Reported both stored (`4,457`) and evaluated (`1,991`) denominators transparently; multi-seed variance confidence intervals queued for future work. |
| **External Validity (Scale)** | Curated bank covers `17` items across `9` subjects, and `RetrievalService` covers `3` CS topics (`12` nodes). | Delivered `validate_question_pack.py` CLI (`C4-01`/`C4-02` fixed) cleanly so faculty/authors can scale vetted packs safely without code edits. |
| **Statistical Conclusion** | Small per-subject improvements (`+0.50 pp` micro / `+0.60 pp` macro; `+2` to `+5` items per subject) lie near finite-sample noise thresholds. | Refused to overclaim statistical significance (`p`-values absent on single pass); clearly highlighted regressions (`-1.32 pp`, `-1.00 pp`). |


---

# 7 Conclusions and Future Work

## 7.1 Attainment Against Project Objectives (Objectives 1–5)

At project initiation in Chapter 1 (Section 1.4), we defined **Five Project Objectives (Objectives 1–5)** grounded in measurable software engineering targets rather than open-ended aspirations. Table 7.1 audits each objective honestly against our verified Cycle 4 archive in the repository root, identifying both full attainment and candid partial fulfilments where architectural trade-offs (`ADR-02`, `ADR-07`) constrained runtime behaviour intentionally.

**Table 7.1: Final audit of StudyGraph Cycles 1–4 against Project Objectives 1–5 (Table 1.1).**

| Objective | Measurable Goal (`Ch 1`) | Delivered Cycle 4 Evidence (Ch 5–6) | Verification Anchor | Verdict |
| :--- | :--- | :--- | :--- | :---: |
| **Objective 1: Option-Level Attribution** | Bind every distractor `1:1` to an audited `TrapDetail` returned in `< 5 ms` via `POST /api/diagnose`. | `17` `QuizItem`s, `68` `OptionItem`s, `51` `TrapDetail` records resolved via $O(1)$ lookup (~1.5–4 ms local round-trip); CLI pack validator shipped (`C4-01`/`C4-02` fixed). | `tests/test_quiz.py` (`21`), `tests/test_diagnose.py` (`10`) | **Achieved** |
| **Objective 2: Non-Spoiling Context** | Render misconception diagnosis beside the intact stem and highlighted correct choice without answer leaks. | Inline five-layer **Trap Drawer** preserving stem text; prompt-isolated Socratic dialogue (`view-tutor`) with local deterministic fallback offline. | `tests/test_e2e_frontend.py` (`12`), `frontend_requests.test.cjs` | **Achieved** |
| **Objective 3: Offline-First Workspace** | Operate all quiz, concept-retrieval, and persistent SQLite workspace flows offline without CDN calls or API keys. | Single-origin FastAPI monolith (`48` paths, `50` ops), vendored JS bundles (`ECharts`, `KaTeX`, `jsMind`), `8`-table `.local/workspace.sqlite3`, EN-default UI. | `tests/test_workspace*.py` (`193`), `tests/test_health.py` (`8`) | **Achieved** (FCP `392 ms`) |
| **Objective 4: GraphRAG Grounding & Honesty** | Quantify where graph context helps/harms (`12` MMLU subjects) and enforce explicit scope refusal on narrow corpora. | `graphrag_final/` offline pipeline (`4,457` stored, `n = 1,991` evaluated: `+0.50 pp` micro / `+0.60 pp` macro; Physics `-1.32 pp`); `/retrieval.html` `/compare` (`12` cases: `6 TP, 4 TN, 1 FP, 1 FN`) + `/learn` `out_of_scope` guard. | `tests/test_retrieval.py` (`43`), `tests/test_learning.py` (`42`), `final_systematic_report.csv` | **Achieved** (scope gate) |
| **Objective 5: Engineering Rigour & Clarity** | Maintain green offline regression suites (`0` `500`s), trace R01–R18, and enforce authentic client telemetry provenance. | `660` Python + `117` Node checks (`777` passed, `0` warnings, `0` skips); `#view-report` driven by per-account `learning_attempts` with legacy `seed_baseline` isolated (`ADR-07`); EN User Manual & report delivered. | `pytest` (`660`), `node --test` (`117`), `scripts/build_final_report.py` | **Achieved** (R04 partial) |

Three partial qualifications are recorded transparently alongside Table 7.1 rather than masked behind pass labels. First, `R04` remains **Partial** because daily practice accuracy trend buckets (`points`) compute live from SQLite `learning_attempts` per account, whereas five-axis competency radar dimensions (`dimensions`/`scores`) and `trap_distribution` return `[]` in account mode and keep `seed_baseline` on unparameterised `GET /api/reports/trend` (`ADR-07`). Second, cold first contentful paint (`NFR-P2`) sits at `~392 ms` rather than `< 100 ms` because offline resilience (`NFR-R1`) requires bundling vendored visual libraries locally without network CDNs. Third, full-suite wall execution takes `~148 s` (`~120 s` Python + `~28 s` Node) rather than the Cycle 1 `10 s` goal (`NFR-M2`) because we chose genuine disk SQLite, PBKDF2 `260,000`-iteration cryptography, binary document parsing, and Node subprocess checks over brittle mocked stubs.

## 7.2 Software Configuration Management, Git Audit, and Eleven-Member Governance

Under JC2001 Lecture 14 (Sommerville, 2016, Ch. 25), software configuration management (SCM) encompasses four operational pillars: **version management**, **system building**, **change management**, and **release management**. Across our ten-week module timeline, enforcing rigorous SCM discipline across an academic student repository proved as decisive for software quality as writing application code itself.

### Candid Attribution Audit of Repository Commit History

Inspecting `git shortlog -sn --all` across the delivered repository reveals an uneven distribution of commit metadata (`131` total commits across integration history, with lead accounts `Yuxuan Wu` (`56`), `u02yx25` (`23`), `yhdmcst` (`20`), and `xin-315` (`15`) appearing alongside `Siqin Dong` (`4`), `Cindy` (`3`), `viewhome087-` (`3`), `Jimmyanovice` (`2`), `Sijian Wang` (`2`), `Zhang Zijian` (`1`), `viewhome087-sketch` (`1`), and `wingwing66` (`1`)). We report the root engineering cause candidly rather than sanitising history:

- **Cycles 1–2 Shared Workstation & Lead-Push Bottleneck:** During Weeks 1–5 rapid prototyping and schema unification, we paired synchronously on shared developer laptops or handed over completed code patches, test drafts, and Markdown modules directly to sub-group coordinators (`Wu Yuxuan` and `Xie Weixin`) for local verification before push. Because early commits omitted Git `Co-authored-by` trailers, native Git author attribution credited the pushing machine rather than the original pair author.
- **Cycles 3–4 Branch-Isolated Pull Request Remediation:** Recognising that distorted Git attribution weakens traceability and code ownership (Lecture 14), we restructured Cycle 3 and Cycle 4 workflows around explicit feature branches and pull-request integration (`PR #9 Jimmyanovice`, `PR #10 lovetonygigiman`, `PR #12 viewhome087-sketch`, `PR #13/#15 YuxuanWuCN`, `PR #14 sloweybret`, `PR #16 lovetonygigiman`, `PR #17 xin-315`, `PR #18 wingwing66`, `PR #20 u02yx25`, `PR #22/#23 sync/cycle3-final`). Every Cycle 4 runtime subsystem—personal workspace persistence, PDF/PPTX/DOCX parsing, progressive `2N+1` synthesis, OpenMAIC IPC, and `/retrieval.html`—passed contract review prior to merge into `main`.

### Group Growth (10 to 11 Members) and Release Hygiene Remediations

Group 5 opened Cycle 1 with `10` core members (`Wu Yuxuan 50106070` through `Yang Mingjie 50106061`) divided into Requirements/Modelling, Architecture/Backend, Frontend/Deployment, and Testing units. As feature volume expanded across `17` curated questions, `51` distractor traps, `4,457` stored MMLU CSV items, and Cycle 4 SQLite workspaces, cross-checking numerical consistency inside the same test author cohort risked confirmation bias. In Cycle 3, **Luo Wenxi (`50106012`)** formally joined Group 5 as dedicated **Independent QA & Data Verification Lead**, bringing our permanent roster to **11 members**. That eleventh independent verifier uncovered crucial denominator discrepancies—distinguishing stored MMLU CSV items (`4,457`) from evaluated items under `head(200)` (`n = 1,991`), reconciling Econometrics accuracy deltas (`+1.75 pp`), verifying SQLite table isolation (`8` tables across `WorkspaceStore` and `learning_attempts`), and preventing stale draft metrics from surviving into Cycle 4 deliverables (Appendix A).

On release management, final clean-checkout audits (`git log` commits `e9ae9b0` and `6cf2686`) purged legacy archive blobs (`.zip`), eliminated hardcoded database hosts from client HTML, gitignored runtime SQLite artifacts (`.local/`, `__pycache__/`, `node_modules/`), and verified reproducible builds from a clean clone via deterministic validation gates (`pytest`, `node --test`, `node worker.mjs --check`, and `scripts/build_final_report.py`).

## 7.3 Software Evolution Analysis Under Lehman's Laws

In JC2001 Lecture 12, Lehman's Empirical Laws of Software Evolution explain why real-world **E-type systems**---software embedded in an evolving human environment rather than fixed closed mathematical proofs---inevitably accumulate structural strain unless active architectural remediation offsets new features (Lehman, 1996; Sommerville, 2016, Ch. 9). Reviewing **StudyGraph** from Week 1 to Week 12 reveals concrete empirical evidence for four of Lehman's laws:

1. **Law I — Continuing Change:** A static `12`-question quiz prototype satisfied Cycle 2 demonstration criteria but proved insufficient once learners needed personal lecture slide ingestion, prerequisite outlines, per-account Learning Status history, and grounded retrieval checks. Extending the system cleanly to `48` HTTP routes (`50` operations) and SQLite persistence kept **StudyGraph** relevant to real student workflows.
2. **Law II — Increasing Complexity:** Feature growth directly amplified coupling and interface entropy: without intervention, `snake_case`/`camelCase` drift broke early JSON bindings, mixed UTF-8 files crashed pack loading (`C4-01`), stale `record_attempt()` references stalled router refactors, and unguarded Node IPC subprocesses risked credential leakage (`ADR-08`). Complexity decreased *only* because we invested explicit maintenance sprints into `CamelModel` unification (`ADR-04`), dependency injection inside `DiagnosticService`, isolated `learning_records.py` persistence, allowlisted `worker_env` boundaries, and strict router-to-service layering (Figure 4.2).
3. **Laws III & IV — Self-Regulation and Conservation of Organisational Stability:** Even after staffing scaled from `10` to `11` members and test counts rose over fourfold from `189` (Cycle 3) to `777` (Cycle 4), our strict `offline-first` invariant (`NFR-R1`) and interface contracts (Section 2.5) bounded per-cycle change velocity cleanly—preventing uncoordinated dependency explosion such as cloud queues or bundler pipelines.
4. **Laws VI & VII — Continuing Growth and Declining Quality Risk Unless Adapted:** Ingesting arbitrary binary documents (`PDF`, `PPTX`, `DOCX`) introduced new failure modes—broken math glyphs (`U+FFFD`), giant payloads (`> 12 MB`), path traversal risks, and LLM timeout races. Only matching every feature addition with targeted defect suites (`38` adversarial checks, `12` empirical stress tests, `8` local security assertions) and honest telemetry pruning (`ADR-07`) kept net software defect rates at zero.

To sustain this balance beyond JC2001 submission without succumbing to technical debt, Figure 7.1 and Table 7.2 chart our staged post-course evolution across Sommerville's three maintenance categories (**fault repair**, **environmental adaptation**, and **functionality addition**).

![Figure 7.1: Staged post-submission evolution roadmap aligning Phase 1 fault repair, Phase 2 workspace persistence, and Phase 3 ethical classroom trials with Lehman's evolution laws.](reports/figures/fig_7_1_roadmap.svg)

**Table 7.2: Post-submission maintenance and evolution roadmap aligned with Sommerville (2016, Ch. 9).**

| Phase & Horizon | Maintenance Classification | Planned Engineering & Empirical Tasks | Target Metric / Risk Retired |
| :--- | :--- | :--- | :--- |
| **Phase 1 (Weeks 1–4 Post-Submission)** | **Fault Repair & Adaptation** | Defer parsing `ECharts`/`jsMind`/`KaTeX` via dynamic ES module imports so initial quiz paint skips unused charts; add pytest markers (`-m "not slow"`) separating fast CI unit checks (`< 8 s`) from heavy IPC/SQLite suites; strip `is_correct` from unsubmitted `GET /api/quiz` payloads prior to proctored hosting; calibrate 5-axis radar dimensions and trap-history series from `learning_attempts` inside `#view-report`; add local context summarisation and prompt caching ahead of optional cloud LLM calls. | Closes `NFR-P2` (`< 100 ms` FCP), cuts repeated cloud LLM token overhead, restores fast loop `NFR-M2`, removes client answer key exposure, and completes `R04`. |
| **Phase 2 (Months 2–4)** | **Functionality Addition & Reuse** | Add vector/BM25 relevance thresholds ahead of one-hop graph injection in `graphrag_final/` to prune off-formula neighbours; introduce pluggable PostgreSQL + Alembic schema migrations behind `WorkspaceStore` per `docs/learning-data-workflow.md`; expand curated `QuestionPack` suites across Business Analytics & Econometrics using `validate_question_pack.py`. | Eliminates `HS Physics -1.32 pp` distraction, removes SQLite single-writer bottleneck, and scales curated item coverage safely. |
| **Phase 3 (Semester 2 Academic Study)** | **System Evolution & Clinical Validation** | Obtain Joint Institute institutional ethics approval for a two-arm randomised controlled study comparing option-level `TrapDetail` feedback against binary correctness controls across longitudinal delayed post-tests. | Resolves Section 1.6 & 6.6 construct-validity gap with peer-reviewed educational outcome measurements. |

## 7.4 Candid Project Limitations and Risk Retrospective

Delivering working academic software demands equal precision about boundaries that remain uncrossed. Looking back across Cycles 1–4, four concrete constraints bound any external adoption of our Cycle 4 build:

1. **Authoring Labour vs. Curated Safety:** Guaranteeing zero hallucination inside `POST /api/diagnose` (`ADR-02`) requires human domain experts to author `3` plausible misconceptions, `TrapDetail` explanations, and prerequisite subgraphs per item (`17` items / `51` traps currently shipped). Our Cycle 4 CLI pack validator removes formatting fragility (`C4-01`/`C4-02`), yet domain-expert authoring time remains the primary scaling bottleneck.
2. **Pre-Loaded Answer Flags on Offline Curated Payloads:** As disclosed in `docs/User_Manual.tex`, `GET /api/quiz` currently serialises `is_correct` attributes inside client payloads so the browser can render graceful deterministic verdicts even if a learner stops the Python server mid-session. While entirely appropriate for self-directed local study (`NFR-R1`), any future summative or proctored deployment must decouple a strict server-only grading endpoint.
3. **Unproven Classroom Learning Transfer:** All `777` software verification tests and `n = 1,991` MMLU trials establish software correctness, robustness, and single-turn retrieval behaviour—not human retention gains over weeks of university coursework (Section 1.6).
4. **Local SQLite, Cloud LLM Token Overhead & Cold-Load Ceiling:** Single-file `.local/workspace.sqlite3` simplicity enabled zero-config local persistence (`ADR-03`) and keeps chat history and study files private on the learner's machine via local FastAPI, yet concurrent classroom writes remain bounded (`docs/learning-data-workflow.md`) and optional stateless cloud LLM calls must re-transmit local document context per request, increasing token consumption unless mitigated by Phase 1 local summarisation and prompt caching. Meanwhile, synchronous bundling of offline `ECharts`/`KaTeX`/`jsMind` scripts kept cold first paint at `392 ms` (`NFR-P2`); all three boundaries sit cleanly behind repository, LLM-client, and static seams without rewriting domain core logic.

---

# References

- Apache Software Foundation (2024) *Apache ECharts* (Version 5.5.1) [JavaScript visualisation library]. Available at: https://echarts.apache.org/ (Accessed: 1 December 2026).
- Cockburn, A. (2000) *Writing Effective Use Cases*. Boston: Addison-Wesley Professional.
- Colvin, S., Jolibois, E., Ramezani, H., Badaracco, A.G., Dorsey, T., Montague, D., Matveenko, S., Trylesinski, M., Runkle, S., Hewitt, D. and Hall, A. (2024) *Pydantic* (Version 2) [Python data validation library]. Available at: https://docs.pydantic.dev/ (Accessed: 1 December 2026).
- Edge, D., Trinh, H., Cheng, N., Bradley, J., Chao, A., Mody, A., Truitt, S. and Larson, J. (2024) 'From local to global: A Graph RAG approach to query-focused summarization', *arXiv preprint* arXiv:2404.16130. Available at: https://arxiv.org/abs/2404.16130 (Accessed: 1 December 2026).
- Fielding, R.T. (2000) *Architectural Styles and the Design of Network-based Software Architectures*. PhD thesis. University of California, Irvine.
- Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994) *Design Patterns: Elements of Reusable Object-Oriented Software*. Reading, MA: Addison-Wesley.
- Haladyna, T.M., Downing, S.M. and Rodriguez, M.C. (2002) 'A review of multiple-choice item-writing guidelines for classroom assessment', *Applied Measurement in Education*, 15(3), pp. 309–333.
- Hattie, J. and Timperley, H. (2007) 'The power of feedback', *Review of Educational Research*, 77(1), pp. 81–112.
- Hendrycks, D., Burns, C., Basart, S., Zou, A., Mazeika, M., Song, D. and Steinhardt, J. (2021) 'Measuring massive multitask language understanding', in *Proceedings of the 9th International Conference on Learning Representations (ICLR 2021)*. Available at: https://openreview.net/forum?id=d7KBjmI3GmQ (Accessed: 1 December 2026).
- Hipp, D.R. (2024) *SQLite* [Embedded relational database engine]. Available at: https://www.sqlite.org/ (Accessed: 1 December 2026).
- HKUDS (2025) *DeepTutor* [Open-source AI tutoring framework]. Available at: https://github.com/HKUDS/DeepTutor (Accessed: 1 December 2026).
- IBM Research (2024) *Docling* [Document layout and formula extraction toolkit]. Available at: https://github.com/DS4SD/docling (Accessed: 1 December 2026).
- ISO/IEC/IEEE (2018) *ISO/IEC/IEEE 29148:2018 Systems and software engineering — Life cycle processes — Requirements engineering*. Geneva: ISO.
- KaTeX Contributors (2024) *KaTeX* [Fast math typesetting library for the web]. Available at: https://katex.org/ (Accessed: 1 December 2026).
- Kruchten, P.B. (1995) 'The 4+1 View Model of architecture', *IEEE Software*, 12(6), pp. 42–50.
- Lehman, M.M. (1996) 'Laws of software evolution revisited', in Montangero, C. (ed.) *Software Process Technology (EWSPT 1996)*, Lecture Notes in Computer Science, vol. 1149. Berlin: Springer, pp. 108–124.
- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.T., Rocktäschel, T., Riedel, S. and Kiela, D. (2020) 'Retrieval-augmented generation for knowledge-intensive NLP tasks', in Larochelle, H., Ranzato, M., Hadsell, R., Balcan, M.F. and Lin, H. (eds.) *Advances in Neural Information Processing Systems*, vol. 33. Red Hook, NY: Curran Associates, pp. 9459–9474.
- Neo4j, Inc. (2024) *Neo4j Graph Database* [Property graph database platform]. Available at: https://neo4j.com/ (Accessed: 1 December 2026).
- Object Management Group (OMG) (2017) *OMG Unified Modeling Language (OMG UML), Version 2.5.1*. Needham, MA: OMG.
- OpenDataLab (2024) *MinerU* [PDF-to-Markdown scientific document parser]. Available at: https://github.com/opendatalab/MinerU (Accessed: 1 December 2026).
- OpenMAIC Team (2026) *@openmaic/generation* (Version 0.3.32) [Node.js curriculum synthesis package]. Available at: https://www.npmjs.com/package/@openmaic/generation (Accessed: 1 December 2026).
- Osterwalder, A., Pigneur, Y., Bernarda, G. and Smith, A. (2014) *Value Proposition Design*. Hoboken, NJ: John Wiley & Sons.
- Ramírez, S. (2024) *FastAPI* [Asynchronous Python web API framework]. Available at: https://fastapi.tiangolo.com/ (Accessed: 1 December 2026).
- Roediger, H.L. and Karpicke, J.D. (2006) 'Test-enhanced learning: Taking memory tests improves long-term retention', *Psychological Science*, 17(3), pp. 249–255.
- Sommerville, I. (2016) *Software Engineering*. 10th edn. Harlow: Pearson Education.
- VanLehn, K. (2011) 'The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems', *Educational Psychologist*, 46(4), pp. 197–221.
- Zhang, Z. (2024) *jsMind* [HTML5 Canvas and SVG JavaScript mind-mapping library]. Available at: https://github.com/hizzgdev/jsmind (Accessed: 1 December 2026).

---

# Appendix A: Group Workload Profile

In accordance with the official **JC2001 Group Project Description and Requirements** (relative effort scale: `0%` = equal contribution across all group members; signed off on the official template prior to submission), Table A.1 records each member's verified software engineering modules and report chapters across all **11 members of Group 5**.

Notice on group expansion (10 to 11): Group 5 operated with `10` founding members during Cycles 1–2 (`50106070` through `50106061`). Ahead of Cycle 3 data auditing and Cycle 4 workspace verification, **Luo Wenxi (`50106012`)** joined Group 5 as dedicated Independent QA & Data Verification Lead (Section 7.2), reconciling stored vs. evaluated benchmark counts (`4,457` vs. `1,991`), verifying SQLite table isolation, and co-auditing all final deliverables equally (`0%`).

**Table A.1: JC2001 Group 5 official relative-effort workload profile (`0%` = equal contribution across all 11 members).**

| # | Member Name | Student ID | Role | Verified Engineering & Report Deliverables | Effort | Signature | Date |
| :-: | :--- | :---: | :--- | :--- | :-: | :--- | :---: |
| **1** | **Wu Yuxuan** | `50106070` | PM & Group Lead | Git governance, PR integration, `CamelModel` contracts, SCM & Evolution (Ch 7), App A, final assembly & PDF checks. | **0%** | `_________` | `__/12/26` |
| **2** | **Lin Yongtong** | `50106038` | Lead BA | Competitor audit, Personas A–B, Objectives 1–5 (Ch 1, Fig 1.1–1.2), Cycle 1–4 claims & scope framing. | **0%** | `_________` | `__/12/26` |
| **3** | **Zhang Zijian** | `50106035` | BA | Requirements elicitation, MoSCoW (R01–R18), NFR taxonomy (NFR-U1–M2), PR triage, Ch 2, Fig 2.1, App B co-author. | **0%** | `_________` | `__/12/26` |
| **4** | **Xie Weixin** | `50106034` | QA & Report | UML 2.5 use cases (UC-01–12), `AbortController` state machine, Ch 3, Fig 3.1–3.2, editorial QC & App B RTM. | **0%** | `_________` | `__/12/26` |
| **5** | **Wang Sijian** | `50106045` | Architect | 4+1 views, 4-layer monolith, domain class model, reuse risk & ADR-01–08 (Ch 4, Fig 4.1–4.4). | **0%** | `_________` | `__/12/26` |
| **6** | **Jiang Hao** | `50106065` | PoC Lead | FastAPI app (`48` paths / `50` ops), router contracts, bounded `/retrieval.html` (`RetrievalService` & `LearningService`) (Ch 5.1, 5.2, 5.6). | **0%** | `_________` | `__/12/26` |
| **7** | **Dong Siqin** | `50106060` | Logic & Data | `17`-item / `51`-trap seed bank, `DiagnosticService`, `question_parser.py` (`C4-01`/`C4-02`), offline MMLU runner (Ch 5.3–5.4). | **0%** | `_________` | `__/12/26` |
| **8** | **Xi Yusai** | `50105989` | UI/UX Lead | Zero-build SPA (`index.html`, `app.js`, `style.css`), Trap Drawer, `#view-report` Learning Status UI, EN-default `SiteI18n`, dual theme, `117` Node tests (Ch 5.6). | **0%** | `_________` | `__/12/26` |
| **9** | **Liang Zixuan** | `50106037` | Deploy & Docs | `.local` SQLite (`8`-table Workspace + `learning_attempts`), parser pipeline, `2N+1` guide scheduler & OpenMAIC IPC, Ch 5.5 & `User_Manual.pdf`. | **0%** | `_________` | `__/12/26` |
| **10** | **Yang Mingjie** | `50106061` | Testing Lead | `29`-module `pytest` suite (`660` cases), EP/BVA matrices, adversarial & stress tests, MMLU analysis & Ch 6, Fig 6.1–6.2. | **0%** | `_________` | `__/12/26` |
| **11** | **Luo Wenxi** | `50106012` | Indep. QA | Cycle 3 onboarding; independent seed, SQLite (`8` tables), MMLU (`4,457` vs `1,991`) & retrieval audit verification, EN QA (Ch 6–7 QA). | **0%** | `_________` | `__/12/26` |

---

# Appendix B: Complete Bidirectional Requirements Traceability Matrix

Tables B.1 through B.3 establish complete bidirectional traceability across all `18` functional requirements (R01–R18) and `10` non-functional requirements (NFR-U1 through NFR-M2) connecting Chapter 2 specifications cleanly to Chapter 3 use cases, Chapter 4 architecture decisions, Chapter 5 runtime modules, and Chapter 6 automated test suites (`660` Python + `117` Node checks).

**Table B.1: Bidirectional traceability matrix for baseline core functional requirements (R01–R10).**

| Req ID | Requirement Summary | Priority | Use Case | Architecture / ADR | Code Module(s) | Automated Verification Anchor |
| :-: | :--- | :---: | :---: | :--- | :--- | :--- |
| **R01** | Browse & filter questions across `9` subjects (`HTTP 200 []` on unknown subject) | Must | `UC-02` | `ADR-01`, `ADR-03` | `routers/quiz.py`, `quiz_service.py`, `seed_questions.py` | `test_quiz.py` (`21`) |
| **R02** | Submit MCQ answer with race-safe cancellation | Must | `UC-01`, `UC-02` | `ADR-04`, Fig 3.2 | `routers/diagnose.py`, `frontend/app.js` (`AbortController`) | `test_diagnose.py` (`10`), `frontend_requests.test.cjs` |
| **R03** | Option-level trap attribution (`51` traps) & Socratic cue | Must | `UC-01`, `UC-03`, `UC-11` | `ADR-02`, `ADR-04` | `diagnostic_service.py`, `question_parser.py` | `test_diagnose.py` (`10`), `test_cycle4_dynamic_quiz_flow.py` (`4`) |
| **R04** | Daily accuracy trend & competency radar *(Partial)* | Must | `UC-12` | `ADR-07` | `routers/reports.py`, `learning_records.py`, `report_service.py` | `test_reports.py` (`29`, `seed_baseline`), `test_learning_records.py` (`23`, daily trend) |
| **R05** | Per-account Learning Status summary & zero state | Must | `UC-12` | `ADR-07` | `routers/reports.py`, `learning_records.py`, `frontend/index.html` (`#view-report`) | `test_learning_records.py` (`23`), `test_e2e_frontend.py` (`no_unmeasured_metrics`) |
| **R06** | Authenticated local profile & `50106070` demo | Must | `UC-06` | `ADR-03` | `routers/auth.py`, `auth_service.py`, `workspace_store.py` | `test_auth.py` (`15`), `test_local_security.py` (`8`) |
| **R07** | English-default SPA & runtime EN/ZH toggle | Should | `UC-10` | `ADR-01` | `frontend/i18n.js` (`SiteI18n`), `frontend/*.html` | `test_e2e_frontend.py` (`12`), `frontend_*.test.cjs` (`117`) |
| **R08** | Dark-default & Light CSS theme switcher | Should | `UC-10` | `ADR-01` | `frontend/theme-init.js`, `frontend/app.js` (`initTheme()`), `frontend/style.css` | `frontend_requests.test.cjs` (`2` theme specs: dark default & toggle persistence), `test_e2e_frontend.py` |
| **R09** | Zero-build single-origin offline execution (`:8000`) | Must | UC-01 to UC-10 | `ADR-01`, `ADR-03` | `backend/app/main.py`, `frontend/vendor/*` | `test_health.py` (`8`), `test_cors.py` (`16`), air-gapped CI |
| **R10** | GraphRAG eval & bounded CS gate *(Partial)* | Should | `UC-05` | `ADR-02` | `retrieval_service.py`, `learning_service.py`, `graphrag_final/` | `test_retrieval.py` (`43`), `final_systematic_report.csv` |

**Table B.2: Bidirectional traceability matrix for excluded baseline scope (R11–R14) and Cycle 4 extensions (R15–R18).**

| Req ID | Requirement Summary | Priority | Use Case | Architecture / ADR | Code Module(s) | Automated Verification Anchor |
| :-: | :--- | :---: | :---: | :--- | :--- | :--- |
| **R11** | Multi-tenant institutional cloud SSO server | Won't | Excluded | Section 2.5 scope gate | Out of scope (local `.local/workspace.sqlite3` per host) | Scope boundary audit (Ch 2.5) |
| **R12** | Native iOS / Android mobile binaries | Won't | Excluded | `ADR-01` | Out of scope (responsive ES6+ browser shell) | Responsive viewport CSS (`style.css`) |
| **R13** | Competitive social leaderboards & UGC feeds | Won't | Excluded | Section 2.5 privacy | Replaced by opt-in read-only sharing (`/api/workspace/sharing`) | `test_public_profiles.py` (`15`) |
| **R14** | Psychometric item-response adaptive testing | Won't | Excluded | Section 2.5 scope gate | Replaced by topological outlines (`deeptutor_order.py`) | `test_teaching_planner.py` (`18`) |
| **R15** | Multi-format lecture upload & `U+FFFD` parse guard | Must | `UC-07` | `ADR-03`, `ADR-05` | `routers/workspace.py`, `material_parser.py`, `document_understanding.py` | `test_workspace.py` (`58`), `test_document_understanding.py` (`19`) |
| **R16** | `jsMind` outlines, page thumbnails & `2N+1` guides | Must | `UC-08` | `ADR-06` | `workspace_guide.py`, `workspace_ai.py`, `frontend/workspace.js` | `test_workspace_guide*.py` (`112`), `test_workspace_visuals.py` (`19`) |
| **R17** | OpenMAIC curriculum IPC & CLI pack tools | Must | `UC-09`, `UC-11` | `ADR-08` | `openmaic_runtime.py`, `integrations/openmaic/worker.mjs`, `scripts/validate_question_pack.py` | `test_openmaic_runtime.py` (`7`), `test_cycle4_integration.py` (`30`) |
| **R18** | Reproducible bounded CS refusal & MMLU harness | Should | `UC-05` | `ADR-02` | `retrieval_service.py`, `learning_service.py`, `graphrag_final/systematic_eval_engine.py` | `test_learning.py` (`42`), `test_graphrag_prototype.py` (`8`) |

**Table B.3: Bidirectional traceability matrix for all ten non-functional requirements (NFR-U1 through NFR-M2).**

| NFR ID | Classification | Quantified Target Threshold | Architecture / Mechanism | Verification Method & Observed Cycle 4 Evidence |
| :-: | :--- | :--- | :--- | :--- |
| **NFR-U1** | Product (Usability) | Reach distractor Trap Drawer in `<= 3` clicks | Flat `#view-quiz` entry + inline Trap Drawer (`ADR-01`) | `2` clicks verified in `test_e2e_frontend.py` (`12`) & User Manual |
| **NFR-U2** | Product (Accessibility) | Instant `EN`/`ZH` + `Dark`/`Light` toggle preserving state | `SiteI18n` (`i18n.js`), `theme-init.js`, `initTheme()` | `117` Node assertions (`frontend_*.test.cjs` incl. `2` theme specs, `0` failed) |
| **NFR-P1** | Product (Latency) | Local `POST /api/diagnose` P95 `< 100 ms` | $O(1)$ curated dict lookup, zero DB/LLM block (`ADR-02`) | ~1.5–4 ms observed; stress bursts in `test_empirical_stress.py` (`12`) |
| **NFR-P2** | Product (Load Time) | Cold first contentful paint `< 100 ms` *(Unmet)* | Vendored `ECharts`, `KaTeX`, `jsMind` offline (`NFR-R1`) | `~392 ms` measured eagerly; Phase 1 dynamic import queued (Table 7.2) |
| **NFR-R1** | Product (Availability) | `100%` core execution without internet or API keys | Local static bundles, SQLite, deterministic fallbacks | Full `777`-check suite passes with `QWEN`/`DASHSCOPE` cleared |
| **NFR-R2** | Product (Safety) | Zero unhandled HTTP `500`s on malformed/burst input | Global exception handlers + Pydantic v2 validation | `test_adversarial_backend.py` (`38` cases, `0` HTTP `500`s) |
| **NFR-S1** | Organisational (Security) | `?` SQL bindings, PBKDF2 `260k` hashes, `trust: false` KaTeX | `WorkspaceStore` + `LearningRecordStore` + `auth_service.py` + `study-math.js` | `test_local_security.py` (`8`), `test_auth.py` (`15`), `test_learning_records.py` (`23`), `frontend_math.test.cjs` |
| **NFR-S2** | External (Privacy) | Zero committed API secrets, Aura hosts, or SQLite blobs | `.gitignore` `.local/`, env allowlist (`ADR-08`), `e9ae9b0` | `test_llm_health.py` (`36`), `test_openmaic_runtime.py` (`7`) |
| **NFR-M1** | Organisational (Modularity) | Clean separation across SPA, `7` routers, services, data | Four-layer monolith + `CamelModel` adapter (`ADR-04`) | Codebase dependency review + `6` Node / `29` Python test modules |
| **NFR-M2** | Organisational (Testability) | Automated gate green (`>= 140` checks); fast baseline *(Partial)* | Air-gapped `conftest.py` SQLite fixtures + Node runner | **`777 / 777` passed** (`0` warnings); `~148 s` wall time (Section 2.4) |
