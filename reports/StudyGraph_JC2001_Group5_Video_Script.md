# StudyGraph (JC2001 Group 5) — 11-Member Distributed Dorm Recording Runbook (21-Slide Deck)

- **Aligned PPTX**: `reports/StudyGraph_JC2001_Group5_Presentation.pptx` (**21 slides**, blue-and-white template, commit `52d0d4b`)
- **Target Duration**: **14:45** (`13` cleanly bounded clips across all `11` members, zero mid-slide cuts, strictly under `15:00`)
- **Official Submission Package**: 1 `.zip` file containing `StudyGraph_JC2001_Group5_Presentation.pptx` + 1 stitched `.mp4` video (**every presenter visible on webcam**).

---

## Master Stitch Order (`01` to `13`, `00:00 – 14:45`)

| Clip Filename | Slides / Demo | Time | Length | Speaker (ID) | Individual Script |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `01_WuYuxuan_Open.mp4` | Slides 1–2 | `00:00–00:45` | `45s` | **Wu Yuxuan** (`50106070`) | [VIDEO_SCRIPT.md](final_report/ch07_wu_yuxuan/VIDEO_SCRIPT.md) |
| `02_LinYongtong_S03-04.mp4` | Slides 3–4 | `00:45–01:55` | `70s` | **Lin Yongtong** (`50106038`) | [VIDEO_SCRIPT.md](final_report/ch01_lin_yongtong/VIDEO_SCRIPT.md) |
| `03_ZhangZijian_S05-06.mp4` | Slides 5–6 | `01:55–02:45` | `50s` | **Zhang Zijian** (`50106035`) | [VIDEO_SCRIPT.md](final_report/ch02_zhang_zijian/VIDEO_SCRIPT.md) |
| `04_XieWeixin_S07.mp4` | Slide 7 | `02:45–03:45` | `60s` | **Xie Weixin** (`50106034`) | [VIDEO_SCRIPT.md](final_report/ch03_xie_weixin/VIDEO_SCRIPT.md) |
| `05_WangSijian_S08.mp4` | Slide 8 | `03:45–04:45` | `60s` | **Wang Sijian** (`50106045`) | [VIDEO_SCRIPT.md](final_report/ch04_wang_sijian/VIDEO_SCRIPT.md) |
| `06_DongSiqin_S09.mp4` | Slide 9 | `04:45–05:35` | `50s` | **Dong Siqin** (`50106060`) | [VIDEO_SCRIPT.md](final_report/ch05_dong_siqin/VIDEO_SCRIPT.md) |
| `07_LiangZixuan_S10.mp4` | Slide 10 | `05:35–06:20` | `45s` | **Liang Zixuan** (`50106037`) | [VIDEO_SCRIPT.md](final_report/ch05_liang_zixuan/VIDEO_SCRIPT.md) |
| `08_YangMingjie_S11.mp4` | Slide 11 | `06:20–07:05` | `45s` | **Yang Mingjie** (`50106061`) | [VIDEO_SCRIPT.md](final_report/ch06_yang_mingjie/VIDEO_SCRIPT.md) |
| `09_LuoWenxi_S12.mp4` | Slide 12 | `07:05–07:55` | `50s` | **Luo Wenxi** (`50106012`) | [VIDEO_SCRIPT.md](final_report/ch08_luo_wenxi/VIDEO_SCRIPT.md) |
| `10_XiYusai_Demo1_S13-14.mp4` | Slides 13–14 + **Demo 1** | `07:55–09:45` | `110s` | **Xi Yusai** (`50105989`) | [VIDEO_SCRIPT.md](final_report/ch05_xi_yusai/VIDEO_SCRIPT.md) |
| `11_JiangHao_Demo2_Retrieval.mp4` | **Demo 2** (`/retrieval.html` & `/docs`) | `09:45–11:05` | `80s` | **Jiang Hao** (`50106065`) | [VIDEO_SCRIPT.md](final_report/ch05_jiang_hao/VIDEO_SCRIPT.md) |
| `12_LiangZixuan_Demo3_S15.mp4` | Slide 15 + **Demo 3** | `11:05–12:45` | `100s` | **Liang Zixuan** (`50106037`) | [VIDEO_SCRIPT.md](final_report/ch05_liang_zixuan/VIDEO_SCRIPT.md) |
| `13_WuYuxuan_Close_S16-21.mp4` | Slides 16–21 | `12:45–14:45` | `120s` | **Wu Yuxuan** (`50106070`) | [VIDEO_SCRIPT.md](final_report/ch07_wu_yuxuan/VIDEO_SCRIPT.md) |

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.

---

# Video Recording Script — Wu Yuxuan (`50106070`, PM & Group Lead)

- **Clip A**: `01_WuYuxuan_Open.mp4` · **Slides 1–2** · `00:00–00:45` (`45 sec`)
- **Clip B**: `13_WuYuxuan_Close_S16-21.mp4` · **Slides 16–21** · `12:45–14:45` (`2 min 00 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip A — `01_WuYuxuan_Open.mp4` (`00:00–00:45` | Slides 1–2)

### Slide 1 (`00:00–00:38`) — Cover & Core Claim
> *(Pause 1 s after starting recording)*
> "Hello Dr. Mumtaz and examiners. We are Group 5. When I practise quiz questions before exams, I often pick a wrong option, check the key, and then forget why it was wrong a few days later. Online AI chatbots do not really fix this — they often give away the answer too fast or make up facts.
> So we built **StudyGraph** — a local study app that explains *why* a wrong answer is wrong. Running on one local server, it gives instant, pre-checked explanations for 17 questions and 51 wrong options, saves your courses and practice history in a local SQLite database so you do not repeat the same mistakes, and passes all 777 offline tests with zero errors. Today we will walk through the problem, how we built it, a live demo, and what comes next."

### Slide 2 (`00:38–00:45`) — Part 01 Divider
> *(Advance to Slide 2)*
> "Let's start with Part 1, Project Introduction. First, Yongtong will introduce the learning problem."
> *(Pause 1 s before stopping recording)*

---

## Clip B — `13_WuYuxuan_Close_S16-21.mp4` (`12:45–14:45` | Slides 16–21)

### Slide 16 (`12:45–12:50`) — Part 04 Divider
> *(Pause 1 s on Slide 16)*
> "Now let's move to Part 4, Conclusions and Future Work."

### Slide 17 (`12:50–13:30`) — Key Outcomes & Self-Use Examples
> *(Advance to Slide 17)*
> "To sum up what you just saw in our live demo, StudyGraph gives students two clear ways to study offline: understanding every wrong option across 51 built-in traps, and turning their own slides into saved study plans with per-account progress — backed by 777 passing tests and an MMLU benchmark of 1,991 questions.
> For example, when our own team tried StudyGraph for revision, instead of forgetting why we missed a question a few days later, the trap drawer showed the exact rule we mixed up and saved our weak spots locally. And uploading our own lecture slides gave us a clear offline study outline we could pause and resume anytime, without sending private notes to public servers."

### Slide 18 (`13:30–14:05`) — Candid Limitations (Local FastAPI & Cloud Tokens)
> *(Advance to Slide 18)*
> "We are also honest about three clear limits. First, writing good wrong-option traps still takes human effort.
> Second, as Dr. Mumtaz rightly noted during supervision, our local FastAPI backend keeps chat history and notes safely on the student's laptop, **but** calling a cloud AI means re-sending document text each time, which uses more tokens. Also, our five-axis radar chart and strict exam mode are still pending.
> Third, when our own team tested StudyGraph like students — even on offline Wi-Fi — we caught and fixed real bugs like blocked chart scripts and mixed languages. Still, our own team experience is not a formal study, so software tests alone cannot prove real exam gains without a student trial."

### Slide 19 (`14:05–14:25`) — Future Evolution Roadmap
> *(Advance to Slide 19)*
> "So our next steps are clear:
> Step one: add local summaries and prompt caching to cut token costs, finish the five-axis radar chart, and speed up first page load.
> Step two: filter noisy graph links in Physics, move to PostgreSQL for larger classes, and add more subjects.
> Step three: run a real classroom study with ethics approval."

### Slide 20 (`14:25–14:33`) — Team Contributions
> *(Advance to Slide 20)*
> "Here is the equal contribution table for all 11 members of Group 5."

### Slide 21 (`14:33–14:45`) — Closing
> *(Advance to Slide 21)*
> "Our code, 12-page User Manual, and 58-page report body all match cleanly. Thank you for listening."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Lin Yongtong (`50106038`, Lead Business Analyst)

- **Clip**: `02_LinYongtong_S03-04.mp4` · **Slides 3–4** · `00:45–01:55` (`1 min 10 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `02_LinYongtong_S03-04.mp4` (`00:45–01:55`)

### Slide 3 (`00:45–01:20`) — Student Needs & Value Proposition (Fig. 1.1)
> *(Pause 1 s -> Slide 3)*
> "In rule-dense subjects such as contract law, computer architecture, and econometrics, a simple right-or-wrong mark leaves a student's underlying misconception intact. After picking a wrong option, learners need three things: understanding why that specific distractor misled them, identifying which prerequisite concept to revise next, and keeping built-in feedback available offline. Figure 1.1 maps those pains directly for both independent exam revisers and returning workspace users."

### Slide 4 (`01:20–01:55`) — Competitive Gap & Five Goals (Fig. 1.2)
> *(Advance to Slide 4)*
> "Our review in Figure 1.2 exposes an empty top-right quadrant: flashcards aid recall without distractor diagnosis, quiz banks focus on binary scores, and cloud AI tutors require connectivity and risk premature answer spoiling. StudyGraph fills that gap through five measurable engineering goals — culminating in offline MMLU graph benchmarking and 777 automated checks. Zijian will now explain how we structured our four iterative cycles."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Zhang Zijian (`50106035`, Business Analyst)

- **Clip**: `03_ZhangZijian_S05-06.mp4` · **Slides 5–6** · `01:55–02:45` (`50 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `03_ZhangZijian_S05-06.mp4` (`01:55–02:45`)

### Slide 5–6 (`01:55–02:45`) — Part 02 Divider & Four Iterative Cycles
> *(Pause 1 s -> Brief 3 s on Slide 5, then advance to Slide 6)*
> "We delivered StudyGraph across four disciplined cycles separated into User versus System Requirements and MoSCoW priorities across R01 to R18, including four deliberate Won't Haves such as cloud SSO and social feeds.
> Cycles 1 and 2 defined distractor attribution and built our working diagnostic prototype. Cycle 3 tested adversarial boundaries and ran our n = 1,991 MMLU graph benchmark, while Cycle 4 added SQLite personal workspaces and progressive `2N+1` study plans. Over to Weixin for workflow modelling."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Xie Weixin (`50106034`, QA & Report Lead)

- **Clip**: `04_XieWeixin_S07.mp4` · **Slide 7** · `02:45–03:45` (`1 min 00 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `04_XieWeixin_S07.mp4` (`02:45–03:45`)

### Slide 7 (`02:45–03:45`) — Use Cases & Race-Safe State Machine
> *(Pause 1 s -> Slide 7)*
> "Figure 3.1 on the left defines what students can do across UML 2.5 use cases: practising a question mandatorily triggers `«include»` option-level diagnosis, whereas exploring prerequisites and summoning guiding prompts conditionally `«extend»` after feedback.
> On the right, our state machine solved a real Cycle 2 concurrency race where rapid clicks let a slow Question 1 HTTP reply overwrite Question 2's drawer. Arming a browser `AbortController` and monotonic `reqSeq` guard discards stale verdicts cleanly before saving attempts. Sijian will now present the system architecture."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Wang Sijian (`50106045`, Software Architect)

- **Clip**: `05_WangSijian_S08.mp4` · **Slide 8** · `03:45–04:45` (`1 min 00 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `05_WangSijian_S08.mp4` (`03:45–04:45`)

### Slide 8 (`03:45–04:45`) — Four-Layer Modular Monolith & Trade-Offs
> *(Pause 1 s -> Slide 8)*
> "Guided by Kruchten's 4+1 views, StudyGraph runs as a single-origin modular monolith on `127.0.0.1:8000` across four layers: a zero-build ES6+ frontend with vendored visual assets, 7 FastAPI routers exposing 48 paths and 50 HTTP operations, isolated domain services running O(1) lookup, `2N+1` guides, and `learning_records`, and a clean data boundary separating 8 local SQLite tables from our 17 curated JSON questions. Choosing one local process plus SQLite removes cloud install friction cleanly for self-study. Next, Siqin explains misconception lookup."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Dong Siqin (`50106060`, PoC Logic & Data Lead)

- **Clip**: `06_DongSiqin_S09.mp4` · **Slide 9** · `04:45–05:35` (`50 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `06_DongSiqin_S09.mp4` (`04:45–05:35`)

### Slide 9 (`04:45–05:35`) — O(1) Trap Attribution & Five-Part Feedback
> *(Pause 1 s -> Slide 9)*
> "Inside `DiagnosticService`, picking any distractor resolves an exact, pre-audited misconception record in under 4 milliseconds, completely offline — guaranteeing zero LLM hallucination about which rule applies. Even if optional Socratic AI rephrasing runs, it can never alter the saved verdict or reveal the answer prematurely.
> Beneath the intact stem, our inline Trap Drawer presents five progressive parts: what was misunderstood, why it made that option plausible, the missing prerequisite, connected concepts, and the next guiding prompt. Zixuan will explain personal materials next."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Liang Zixuan (`50106037`, Deployment & Docs Lead)

- **Clip A**: `07_LiangZixuan_S10.mp4` · **Slide 10** · `05:35–06:20` (`45 sec`)
- **Clip B**: `12_LiangZixuan_Demo3_S15.mp4` · **Slide 15 + Live Browser Demo 3** · `11:05–12:45` (`1 min 40 sec`)
- **Mode**: Clip A = PiP + PPT Slide 10 · Clip B = PiP + Slide 15 (10 s) then Chrome/Edge `110%` zoom (`http://127.0.0.1:8000`)

---

## Clip A — `07_LiangZixuan_S10.mp4` (`05:35–06:20` | Slide 10)

### Slide 10 (`05:35–06:20`) — Personal Course Material Flow
> *(Pause 1 s -> Slide 10)*
> "Beyond built-in questions, StudyGraph lets learners upload up to 12-megabyte PDF, PPTX, DOCX, or Markdown slides into an 8-table `.local` SQLite workspace with SHA-256 deduplication and broken-math quarantine. Across five stages, the system extracts topics, builds a prerequisite outline, schedules `2N+1` progressive guides over an allowlisted OpenMAIC Node IPC bridge, and persists study progress and per-account `learning_attempts` so students resume right where they stopped. Mingjie will now present our test results."
> *(Pause 1 s before stopping recording)*

---

## Clip B — `12_LiangZixuan_Demo3_S15.mp4` (`11:05–12:45` | Slide 15 + Live Browser)

**PRE-CHECK:** Start `python backend/run.py` on a clean `.local/workspace.sqlite3` (0 rows). Have a small sample `.md` or `.pdf` file ready to upload.

1. **Intro (`11:05–11:15`, Slide 15)**: Brief overview of the 3 workspace demo steps.
2. **Screen Capture (`11:15–12:45`, Chrome/Edge `110%`)**:
   - Register/sign in personal Account A -> click **04 Learning Status** (`#view-report`) to show live SQLite `learning_attempts`.
   - Click `+ Add course` (`#view-personal`), create a course, upload sample `.md`/`.pdf`, open **Study outline** / `Materials`.
   - Sign out -> register Account B -> open **04 Learning Status** to prove Account B shows `"No practice records yet"` (strict multi-account isolation).

**SAY (EN):**
> *(Start 10 s on Slide 15, then cut to live browser)*
> "Now let's test personal workspaces and multi-account isolation live on Slide 15's workflow. First, signed into Account A, opening **Learning Status** (`#view-report`) displays real attempts and daily trends straight from SQLite `learning_attempts`.
> In the Personal Course Workspace, I create a private course, upload a sample lecture note with instant text extraction and outline navigation, and verify source preview controls.
> Finally, signing out and creating a second Account B opens an empty **Learning Status** dashboard — 'No practice records yet' — proving strict per-account SQLite isolation on one localhost machine. Back to Yuxuan for conclusions."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Yang Mingjie (`50106061`, Testing & Evaluation Lead)

- **Clip**: `08_YangMingjie_S11.mp4` · **Slide 11** · `06:20–07:05` (`45 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `08_YangMingjie_S11.mp4` (`06:20–07:05`)

### Slide 11 (`06:20–07:05`) — Four-Tier Testing & 777 Offline Checks
> *(Pause 1 s -> Slide 11)*
> "We structured quality assurance across four automated test categories — unit distractor invariants, OpenAPI contract parity, adversarial malformed or burst payloads returning zero HTTP 500s, and SQLite workspace persistence workflows.
> Running completely offline without API keys, all **660 Python pytest tests across 29 modules passed with 0 failures and 0 errors**, alongside **all 117 front-end JavaScript assertions across 6 Node CJS suites** — achieving **777 out of 777 passing checks** with zero warnings. Wenxi will now present our independent MMLU evaluation."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Luo Wenxi (`50106012`, Independent QA & Data Verification Lead)

- **Clip**: `09_LuoWenxi_S12.mp4` · **Slide 12** · `07:05–07:55` (`50 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `09_LuoWenxi_S12.mp4` (`07:05–07:55`)

### Slide 12 (`07:05–07:55`) — MMLU Evaluation & Independent QA
> *(Pause 1 s -> Slide 12)*
> "As independent QA verifier joining in Cycle 3, I audited all 12 headerless MMLU CSV benchmarks — reconciling 4,457 total stored items versus 1,991 evaluated questions under `head(200)`. Comparing graph-augmented prompting against an identical no-graph LLM baseline lifted micro accuracy by +0.50 percentage points and macro by +0.60 pp across 7 improved subjects, led by Professional Law (+2.50 pp) and Computer Science (+2.00 pp), while exposing -1.32 pp noise distraction in High School Physics — justifying keeping live diagnosis deterministic. Over to Yusai to start our live demonstration."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Xi Yusai (`50105989`, UI/UX Lead)

- **Clip**: `10_XiYusai_Demo1_S13-14.mp4` · **Slides 13–14 + Live Browser Demo 1** · `07:55–09:45` (`1 min 50 sec`)
- **Mode**: Webcam PiP (top-right) + Slides 13–14 (15 s) then Chrome/Edge `110%` zoom (`http://127.0.0.1:8000`)

---

## Clip — `10_XiYusai_Demo1_S13-14.mp4` (`07:55–09:45`)

**ON SCREEN:**
1. Show Slide 13 briefly (3 s) -> Slide 14 (12 s), then cut to `http://127.0.0.1:8000` in Chrome/Edge (`110%` zoom).
2. Toggle Dark/Light theme and EN/ZH language cleanly -> click **Enter Practice**.
3. Switch subjects rapidly (demonstrating smooth `AbortController` cancellation).
4. Select `[LAW]` (`law_1`) -> click Option `A` -> show red Option `A`, green Option `B`, intact stem, and the 5-layer Trap Drawer -> click **Summon Socratic Tutor** / inspect `view-graph`.

**SAY (EN):**
> *(Pause 1 s -> Slides 13–14, then browser)*
> "Welcome to Part 3, our live demonstration of the delivered PoC running locally on `127.0.0.1:8000`. Starting on the English-default landing portal, learners can switch Dark and Light themes or toggle English and Chinese instantly using our zero-build dictionary.
> Entering Practice, rapid switching across subjects stays flicker-free thanks to `AbortController`. Selecting Law item `law_1` and choosing distractor Option A opens the five-layer Trap Drawer in milliseconds completely offline — keeping the stem visible, naming the exclusion-vs-limitation confusion, and linking straight into the Socratic Tutor and Knowledge Graph. Jiang Hao will demonstrate bounded retrieval next."
> *(Pause 1 s before stopping recording)*

---

# Video Recording Script — Jiang Hao (`50106065`, PoC Lead)

- **Clip**: `11_JiangHao_Demo2_Retrieval.mp4` · **Live Browser Demo 2 (`/retrieval.html` & `/docs`)** · `09:45–11:05` (`1 min 20 sec`)
- **Mode**: Webcam PiP (top-right) + Chrome/Edge `110%` zoom (`http://127.0.0.1:8000/retrieval.html` & `/docs`)

---

## Clip — `11_JiangHao_Demo2_Retrieval.mp4` (`09:45–11:05`)

**ON SCREEN (Chrome/Edge at `110%` zoom):**
1. Open `http://127.0.0.1:8000/retrieval.html`.
2. Enter `"What is a TLB?"` -> show `matched` grounded answer citing `[tlb.*]` nodes and `live_no_key -> template`.
3. Enter `"Our sales pipeline needs more leads."` -> show `/compare` lexical false positive vs `/learn` returning **`out_of_scope`** refusal.
4. Enter `"How does stellar nucleosynthesis work?"` -> show **`no_match`** refusal.
5. Briefly switch to `http://127.0.0.1:8000/docs` showing the `48` OpenAPI paths / `50` HTTP operations.

**SAY (EN):**
> *(Pause 1 s -> `/retrieval.html`)*
> "Now on `/retrieval.html`, let's test how StudyGraph bounds concept retrieval over a 12-node Computer Architecture graph.
> First, asking 'What is a TLB?' returns a `matched` answer with `[tlb.*]` node citations using our offline deterministic template fallback.
> Second, for the domain homonym 'Our sales pipeline needs more leads,' `/compare` exposes a naive lexical false positive against CPU pipelines, whereas `/learn` triggers our scope gate and explicitly halts with `out_of_scope`.
> Third, an unrelated query like 'How does stellar nucleosynthesis work?' cleanly returns `no_match`. Finally, `/docs` documents all 48 paths and 50 HTTP operations on one local origin. Over to Zixuan for personal SQLite workspaces."
> *(Pause 1 s before stopping recording)*
