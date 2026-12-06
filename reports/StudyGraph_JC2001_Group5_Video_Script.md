# StudyGraph (JC2001 Group 5) — 11-Member Video Presentation Script & Recording Runbook

- **Aligned Deck**: `reports/StudyGraph_JC2001_Group5_Presentation.pptx` (15 slides, 16:9)
- **Target Duration**: **14:35** (strictly within the official **15:00** limit, leaving ~25 s buffer)
- **Official Submission Package**: 1 `.zip` file containing:
  1. `StudyGraph_JC2001_Group5_Presentation.pptx`
  2. One stitched `.mp4` recording (**every speaker must appear on camera while delivering**, plus screen-recorded PoC live demo)
- **Verified Cycle 4 Numbers (Read Exactly as Written — Do Not Improvise)**:
  - API: `48` OpenAPI paths / `50` HTTP operations across `7` FastAPI routers on `127.0.0.1:8000`
  - Storage: `8` SQLite tables in `.local/workspace.sqlite3` (including `learning_attempts`)
  - Seed Bank: `17` curated questions, `68` options, `51` distractor traps (`O(1)` lookup `< 4 ms`)
  - Tests: `777` offline checks (`660` pytest across `29` modules + `117` Node UI across `6` suites), `0` failures, `0` warnings
  - MMLU Eval: `12` subjects, `1,991` evaluated (`head(200)` per subject out of `4,457` stored rows), `+0.50 pp` micro (`+0.60 pp` macro), Professional Law `+2.50 pp`, Computer Science `+2.00 pp`, Econometrics `+1.75 pp`, High School Physics `-1.32 pp`
  - Requirements Honesty: `R05` = **Met** (`#view-report` live SQLite per-account); `R04` = **Partial** (daily trend live, 5-axis radar pending); `NFR-P2` cold FCP `~392 ms`; `NFR-M2` full suite `~149 s`

---

## Master Timeline (00:00 – 14:35)

| Time | Segment | Slide / View | Speaker (ID) | Role | Camera Mode |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `00:00–00:50` | Opening & Overview | Slide 1 | **1. Wu Yuxuan** (`50106070`) | PM & Group Lead | 11-person grid (8 s) -> Speaker PiP + Slide 1 |
| `00:50–01:55` | Problem & Positioning | Slides 2–3 | **2. Lin Yongtong** (`50106038`) | Lead BA | Speaker PiP + Slides 2–3 |
| `01:55–02:45` | Requirements & MoSCoW | Slide 4 | **3. Zhang Zijian** (`50106035`) | Business Analyst | Speaker PiP + Slide 4 |
| `02:45–03:45` | Use Cases & Race Safety | Slide 5 | **4. Xie Weixin** (`50106034`) | QA & Report Lead | Speaker PiP + Slide 5 |
| `03:45–04:55` | Architecture & ADRs | Slides 6–7 | **5. Wang Sijian** (`50106045`) | Software Architect | Speaker PiP + Slides 6–7 |
| `04:55–05:45` | Seed Bank & Trap Engine | Slide 8 | **6. Dong Siqin** (`50106060`) | Logic & Data Lead | Speaker PiP + Slide 8 |
| `05:45–06:10` | SQLite Workspace | Slide 9 (Part A) | **7. Liang Zixuan** (`50106037`) | Deploy & Docs | Speaker PiP + Slide 9 |
| `06:10–06:35` | Bounded `/retrieval.html` | Slide 9 (Part B) | **8. Jiang Hao** (`50106065`) | PoC Lead | Speaker PiP + Slide 9 |
| `06:35–07:15` | Testing Pyramid & MMLU | Slide 10 (Part A) | **9. Yang Mingjie** (`50106061`) | Testing Lead | Speaker PiP + Slide 10 |
| `07:15–07:55` | Independent QA Audit | Slide 10 (Part B) | **10. Luo Wenxi** (`50106012`) | Independent QA | Speaker PiP + Slide 10 |
| `07:55–08:55` | **Live Demo 1**: Portal & i18n | Slide 11 -> Browser | **11. Xi Yusai** (`50105989`) | UI/UX Lead | Speaker PiP + Browser (`110%` zoom) |
| `08:55–10:05` | **Live Demo 2**: Trap Diagnosis | Browser | **6. Dong Siqin** (`50106060`) | Logic & Data Lead | Speaker PiP + Browser (`110%` zoom) |
| `10:05–11:25` | **Live Demo 3**: Bounded Retrieval & `/docs` | Browser | **8. Jiang Hao** (`50106065`) | PoC Lead | Speaker PiP + Browser (`110%` zoom) |
| `11:25–12:55` | **Live Demo 4**: Workspace & Account Isolation | Browser | **7. Liang Zixuan** (`50106037`) | Deploy & Docs | Speaker PiP + Browser (`110%` zoom) |
| `12:55–13:15` | Demo Recap Bridge | Slide 12 | **11. Xi Yusai** (`50105989`) | UI/UX Lead | Speaker PiP + Slide 12 |
| `13:15–14:35` | Conclusions, Governance, Limits & Closing | Slides 13–15 | **1. Wu Yuxuan** (`50106070`) | PM & Group Lead | Speaker PiP + Slides 13–15 |

---

## Per-Member Speaking Scripts & Recording Instructions

### 1. Wu Yuxuan (`50106070`) — PM & Group Lead
- **Segments**: `00:00–00:50` (Slide 1) and `13:15–14:35` (Slides 13–15)
- **Camera**: Open with a brief 8–10 s 11-member grid/greeting if available, then keep PiP camera on in top-right/bottom-right corner over the slides.

#### Part A — Slide 1 (`00:00–00:50`)
> "Hello Dr. Mumtaz and examiners. We are Group 5 from BSc BMIS presenting StudyGraph, our offline-capable, option-level misconception diagnostic and adaptive revision system.
> Unlike conventional quiz banks that only tell you 'Right or Wrong', or cloud AI chatbots that risk spoiling answers or hallucinating rules, StudyGraph combines deterministic O(1) trap diagnosis across 17 curated questions and 51 distractor traps, an 8-table local SQLite workspace with per-account Learning Status tracking, and bounded concept retrieval behind a single localhost server — verified by 777 offline automated checks with zero failures.
> I will now pass to Yongtong to introduce the problem and our competitive positioning."

#### Part B — Slides 13–15 (`13:15–14:35`)
- **Slide 13 (`13:15–13:50`)**:
> "To conclude, all five project objectives achieved their engineering goals completely offline — from sub-5-millisecond trap resolution and per-account SQLite telemetry to 777 passing automated checks.
> In Chapter 7.2, we also report our team governance candidly: explaining Cycle 1–2 shared workstation commits, resolving them via Cycle 3–4 pull requests, onboarding our 11th independent QA verifier, and purging legacy artifacts so clean checkouts verify deterministically."

- **Slide 14 (`13:50–14:15`)**:
> "Alongside what works, Chapter 7.4 discloses four explicit boundaries. First, curated safety carries domain-expert authoring cost. Second, offline quiz payloads include answer keys for air-gapped resilience, meaning proctored tests require server-only grading. Third, software checks and single-turn MMLU experiments do not substitute for a clinical classroom study. Fourth, SQLite concurrency and ~392 millisecond eager JS parsing reflect deliberate local-first trade-offs."

- **Slide 15 (`14:15–14:35`)**:
> "Our three-phase roadmap turns each limitation into concrete next steps: Phase 1 adds dynamic ES imports for under-100-millisecond first paint, splits slow test markers, strips client answer keys for proctoring, and calibrates 5-axis radar dimensions onto `#view-report`, completing R04. Phase 2 introduces BM25 relevance filtering to stop Physics -1.32 percentage point graph distraction, and Phase 3 seeks institutional ethics approval for controlled classroom evaluation.
> Thank you for watching our Group 5 presentation. All code, tests, our 12-page User Manual, and our 58-page technical report body are fully aligned and ready for inspection."

---

### 2. Lin Yongtong (`50106038`) — Lead Business Analyst
- **Segments**: `00:50–01:55` (Slides 2–3)
- **Camera**: PiP camera on over Slides 2 and 3.

- **Slide 2 (`00:50–01:25`)**:
> "In rule-dense subjects like civil law, computer architecture, and econometrics, multiple-choice distractors exploit specific boundary confusions. On item `law_1`, picking Option A confuses a 3-year limitation period with a 1-year statutory exclusion period starting from fraud awareness.
> Conventional quiz banks only flash 'Incorrect — Answer is B', leaving that mental bug intact. On the other hand, pasting questions into consumer chatbots creates answer spoiling and statutory hallucination, and relies on paid cloud connectivity.
> As shown in Figure 1.1, our Value Proposition targets two core personas: independent exam revisers needing instant offline diagnosis, and returning students organizing personal course materials."

- **Slide 3 (`01:25–01:55`)**:
> "Our competitor audit in Figure 1.2 exposes an empty top-right quadrant: flashcards like Anki run completely offline without misconception diagnosis, whereas cloud AI tutors offer Socratic dialogue only with internet keys and subscription cost.
> StudyGraph fills that exact gap — pre-audited O(1) distractor attribution paired with an 8-table SQLite personal workspace and strict refusal gates — governed by five measurable objectives across performance, usability, offline resilience, GraphRAG honesty, and verification quality. Zijian will now explain our requirements baseline."

---

### 3. Zhang Zijian (`50106035`) — Business Analyst
- **Segments**: `01:55–02:45` (Slide 4)
- **Camera**: PiP camera on over Slide 4.

> "We separated user requirements from verifiable system requirements across 14 Cycle 1 baseline items and 4 Cycle 4 workspace extensions, R15 to R18.
> Saying no early kept scope realistic: Figure 2.1 highlights four deliberate Won't Haves — cloud multi-tenant SSO, native mobile apps, social feeds, and psychometric CAT.
> Two key honesty points define Table 2.1 and Table 2.3. First, R05 is now Met because `#view-report` records real per-account attempts to SQLite, while R04 stays candidly Partial because daily trend buckets work live whereas 5-axis radar weights still await calibration. Second, rather than masking shortfalls, we report NFR-P2 cold load at ~392 milliseconds from offline JS bundles and NFR-M2 at ~149 seconds for genuine SQLite and PBKDF2 test fidelity. Over to Weixin for modeling and race safety."

---

### 4. Xie Weixin (`50106034`) — QA & Report Lead
- **Segments**: `02:45–03:45` (Slide 5)
- **Camera**: PiP camera on over Slide 5.

> "Chapter 3 models five actors across twelve UML 2.5 use cases in Figure 3.1. Using strict stereotypes, practicing a question mandatorily includes O(1) trap lookup, UC-01, and subgraph exploration, UC-04, whereas Socratic tutoring, UC-03, and OpenMAIC curriculum planning, UC-09, extend core flows conditionally.
> On the right, Figure 3.2 specifies our event-driven state machine that eliminated a real Cycle 2 concurrency bug: when learners clicked fast between items, an earlier delayed HTTP diagnosis could overwrite the newer screen. Arming a browser `AbortController` alongside a monotonic `reqSeq` guard discards stale responses before any DOM update.
> Next, Sijian will present our four-layer architecture and key design decisions."

---

### 5. Wang Sijian (`50106045`) — Software Architect
- **Segments**: `03:45–04:55` (Slides 6–7)
- **Camera**: PiP camera on over Slides 6 and 7.

- **Slide 6 (`03:45–04:20`)**:
> "Structured across Kruchten's 4+1 views, StudyGraph is built as a four-layer modular monolith running on one origin, `127.0.0.1:8000`.
> Layer 1 serves zero-build HTML and ES6 JavaScript with local ECharts, KaTeX, and jsMind bundles. Layer 2 exposes 48 paths and 50 HTTP operations across seven FastAPI routers with structured 4xx status handling and zero unhandled 500s. Layer 3 isolates pure domain logic — including dependency-injected diagnostic services, the `2N+1` workspace guide scheduler, and `learning_records` — so every service unit-tests without sockets. Layer 4 stores authored JSON assets and our 8-table SQLite database."

- **Slide 7 (`04:20–04:55`)**:
> "Figure 4.3 defines our domain boundary: `Question`, `Option`, and `TrapDetail` remain read-only JSON blueprints, completely decoupled from mutable `Workspace` state such as `Course`, `Material`, `StudyGuide`, and per-account `LearningAttempt`.
> Across ADR-01 to ADR-08, three decisions anchor this stability: zero-build frontend ES modules eliminate Node bundler drift; `CamelModel` Pydantic serialization enforces camelCase API parity; and SQLite WAL mode with `2N+1` single-transaction persistence prevents stale cross-account writes. Dong Siqin will now walk through our diagnostic engine."

---

### 6. Dong Siqin (`50106060`) — PoC Logic & Data Lead
- **Segments**: `04:55–05:45` (Slide 8) + `08:55–10:05` (Live Demo 2)
- **Camera**: PiP camera on over Slide 8, then PiP camera over browser during Live Demo 2.

- **Slide 8 (`04:55–05:45`)**:
> "Inside `DiagnosticService`, `POST /api/diagnose` first resolves a deterministic O(1) lookup across 17 curated questions and 51 distractor traps across Law, Computer Science, and Econometrics, returning exact error tags, five-layer Trap Drawer anatomy, and a 3-to-5-node knowledge subgraph in under 4 milliseconds.
> If a learner selects the correct option, the system branches to positive reinforcement rather than fabricating a trap. Our Cycle 4 CLI pack validator checks 68 options and required `TrapDetail` fields before commit, while `POST /api/tutor` keeps the question stem visible and isolates Socratic hints when an optional local LLM is online."

- **Live Demo 2 (`08:55–10:05` | Browser Screen Recording)**:
  - **On Screen**: Select `[LAW] law_1` -> click Option A (`3-year limitation`) -> inspect the 5-layer Trap Drawer (Error Tag + Misconception Summary + Knowledge Subgraph + Stem still visible) -> switch to `[CS] cs_1` -> click Option C -> click Jump to `view-tutor` (show Socratic prompt / offline fallback) -> click Jump to `view-graph`.
  - **SAY (EN)**:
> "Let's test the deterministic diagnostic engine live on item `law_1`. When I select distractor Option A, StudyGraph immediately opens the five-layer Trap Drawer in milliseconds without touching any external API — keeping the question stem visible, naming the exact confusion between statutory exclusion and limitation periods, and rendering the prerequisite knowledge subgraph.
> Switching to Computer Science item `cs_1` and picking Option C triggers the corresponding pipeline hazard diagnosis, and from here learners can jump straight into the isolated Socratic Tutor or inspect the full knowledge graph."

---

### 7. Liang Zixuan (`50106037`) — Deploy & Docs Lead
- **Segments**: `05:45–06:10` (Slide 9 Part A) + `11:25–12:55` (Live Demo 4)
- **Camera**: PiP camera on over Slide 9, then PiP camera over browser during Live Demo 4.

- **Slide 9 Part A (`05:45–06:10`)**:
> "Cycle 4 expanded StudyGraph with 35 workspace endpoints and 3 report routes backed by one 8-table SQLite file shown in Figure 5.3 — separating private courses, SHA-256 deduplicated slide BLOBs up to 12 megabytes, `2N+1` progressive study guides, and per-account `learning_attempts`. Jiang Hao will introduce our bounded retrieval route."

- **Live Demo 4 (`11:25–12:55` | Browser Screen Recording)**:
  - **Pre-check**: Clean `.local/workspace.sqlite3` or fresh demo accounts ready (`50106070` and Account B).
  - **On Screen**: Sign in as `50106070` -> open `#view-report` (show the live quiz attempts just saved from Demo 1–2!) -> open `view-personal` -> create a course -> upload a sample `.md` or `.pdf` -> inspect the jsMind outline + course practice -> sign out -> register/sign in Account B -> open `#view-report` showing `"No practice records yet"` (strict multi-account isolation!).
  - **SAY (EN)**:
> "Now I will sign in with student account `50106070`. Opening `#view-report` immediately reflects the live practice attempts we just ran, persisted inside the `learning_attempts` SQLite table.
> In the Personal Course Workspace, I can create a private course, upload a sample Markdown or PDF lecture note with SHA-256 deduplication, and inspect the generated jsMind knowledge outline alongside `2N+1` study guides and course practice.
> Finally, when I register and sign into a separate Account B and open `#view-report`, it shows 'No practice records yet' — proving strict per-account SQLite isolation on the same machine."

---

### 8. Jiang Hao (`50106065`) — PoC Lead
- **Segments**: `06:10–06:35` (Slide 9 Part B) + `10:05–11:25` (Live Demo 3)
- **Camera**: PiP camera on over Slide 9, then PiP camera over browser during Live Demo 3.

- **Slide 9 Part B (`06:10–06:35`)**:
> "Alongside the workspace, `/retrieval.html` isolates GraphRAG behind Figure 5.4's lexical and scope gates over a 12-node Computer Architecture graph — returning cited facts when matched, exposing unfiltered lexical matching on `/compare`, and explicitly halting domain homonyms like 'sales pipeline' as `out_of_scope` on `/learn`. Yang Mingjie will present our verification results."

- **Live Demo 3 (`10:05–11:25` | Browser Screen Recording)**:
  - **On Screen**: Open `http://127.0.0.1:8000/retrieval.html` ->
    1. Query: `"What is a TLB?"` -> show `matched`, node citation `[tlb.*]`, and `live_no_key -> template` deterministic fallback.
    2. Query: `"Our sales pipeline needs more leads."` -> show `/compare` naive lexical false positive vs `/learn` `out_of_scope` refusal.
    3. Query: `"How does stellar nucleosynthesis work?"` -> show `no_match` refusal.
    4. Briefly open `http://127.0.0.1:8000/docs` showing the `48` paths / `50` operations.
  - **SAY (EN)**:
> "Opening `/retrieval.html`, let's test three queries against our 12-node Computer Architecture graph. First, 'What is a TLB?' returns a `matched` grounded answer citing `[tlb.*]` nodes via deterministic template mode with zero external API keys.
> Second, for the homonym 'Our sales pipeline needs more leads,' `/compare` reveals how naive lexical overlap triggers a false positive on CPU pipelines, whereas `/learn` enforces our scope gate and returns `out_of_scope`.
> Third, an unrelated query like 'How does stellar nucleosynthesis work?' cleanly halts as `no_match`. And here on `/docs`, all 48 paths and 50 HTTP operations are documented cleanly on one origin."

---

### 9. Yang Mingjie (`50106061`) — Testing & Evaluation Lead
- **Segments**: `06:35–07:15` (Slide 10 Part A)
- **Camera**: PiP camera on over Slide 10.

> "Our verification follows a four-tier testing pyramid running completely air-gapped with zero external API keys: 660 pytest cases across 29 Python modules plus 117 Node UI checks across 6 suites — 777 checks total with zero failures or warnings, including EP and BVA upload boundaries and 50-request bursts with zero HTTP 500s.
> On the right, evaluating 12 MMLU subjects improved micro accuracy by +0.50 percentage points and +0.60 macro, led by Professional Law at +2.50 pp and Computer Science at +2.00 pp, while exposing -1.32 pp noise regression in High School Physics. Over to Wenxi for our independent QA audit."

---

### 10. Luo Wenxi (`50106012`) — Independent QA & Data Verification Lead
- **Segments**: `07:15–07:55` (Slide 10 Part B)
- **Camera**: PiP camera on over Slide 10.

> "As Cycle 3's 11th member and Independent QA Lead, I audited numbers across team boundaries to prevent confirmation bias: reconciling 4,457 total CSV rows versus 1,991 `head(200)` evaluated questions, verifying Econometrics at +1.75 pp and 12 bounded-retrieval scenarios, checking our 8-table SQLite schema isolation, and removing stale metrics across deliverables. Now let's move to the live software demonstration with Yusai."

---

### 11. Xi Yusai (`50105989`) — UI/UX Lead
- **Segments**: `07:55–08:55` (Live Demo 1) + `12:55–13:15` (Slide 12 Demo Recap)
- **Camera**: PiP camera on over Browser (`110%` zoom) during Live Demo 1, then PiP camera over Slide 12.

- **Live Demo 1 (`07:55–08:55` | Browser Screen Recording)**:
  - **On Screen**: Open `http://127.0.0.1:8000` -> show Landing Portal (English default) -> toggle Dark/Light theme -> toggle EN/ZH -> click Enter Practice -> click rapidly across Law / CS / Econometrics questions to show smooth `AbortController` responsiveness.
  - **SAY (EN)**:
> "We start on StudyGraph's landing portal served locally from `127.0.0.1:8000` with English as the default language. Learners can switch cleanly between Dark and Light modes, or toggle between English and Chinese using our zero-build `SiteI18n` dictionary.
> Entering the Practice Console, rapid switching across Law, Computer Science, and Econometrics remains flicker-free thanks to the `AbortController` and `reqSeq` guard Weixin presented earlier. Dong Siqin will now demonstrate a live trap diagnosis."

- **Slide 12 (`12:55–13:15` | Demo Recap Bridge)**:
> "To recap what the live demonstration just showed across Figure 5.1's delivered codebase: every diagnostic verdict executed locally without external keys, bounded retrieval explicitly halted homonym and out-of-corpus queries instead of hallucinating, and `#view-report` persisted real practice attempts strictly isolated per signed-in SQLite account. I will now hand back to Yuxuan for conclusions and governance."

---

## Pre-Recording Anti-Failure Checklist (Before Pressing Record)

1. **Clean Server & Database State**:
   - Run `python backend/run.py` from `d:\jc2001` so `http://127.0.0.1:8000` is live.
   - Ensure `.local/workspace.sqlite3` starts clean (0 leftover test accounts) before Demo 4 so `#view-report` only shows the demo's real actions and Account B shows `"No practice records yet"`.
2. **Browser Setup**:
   - Use Chrome or Edge at **110% zoom**, hide personal bookmarks bar and unrelated tabs.
   - Do **not** expose any local file paths or API keys on screen.
3. **Camera & Audio**:
   - Every speaker's face must be clearly visible on camera (PiP window in corner; avoid covering slide titles or bottom footers).
   - Keep speaking pace ~130–145 words/min; pause 0.5 s at speaker handoffs for clean video splicing.
4. **Final Export & Packaging**:
   - Stitch all clips into one `.mp4` (`1080p`, `< 15:00`, check audio volume consistency).
   - Package `StudyGraph_JC2001_Group5_Presentation.pptx` + the `.mp4` into a single `.zip` for MyAberdeen submission.
