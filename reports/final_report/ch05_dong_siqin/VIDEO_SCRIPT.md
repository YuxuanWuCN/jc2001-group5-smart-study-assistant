# Video Presentation Script — Dong Siqin (`50106060`, PoC Logic & Data Lead)

- **Segments**: `04:55-05:45` (Slide 8) & `08:55-10:05` (Live Demo 2: Deterministic Trap Diagnosis)
- **Total Speaking Time**: `2 min 00 sec`
- **Camera**: PiP camera on over Slide 8, and PiP camera on over Chrome/Edge (`110%` zoom) during Live Demo 2.

---

## Part 1 — Slide 8 (`04:55-05:45`): Deterministic Diagnostic Engine

**SAY (EN):**
> "Inside `DiagnosticService`, `POST /api/diagnose` first resolves a deterministic O(1) lookup across 17 curated questions and 51 distractor traps across Law, Computer Science, and Econometrics, returning exact error tags, five-layer Trap Drawer anatomy, and a 3-to-5-node knowledge subgraph in under 4 milliseconds.
> If a learner selects the correct option, the system branches to positive reinforcement rather than fabricating a trap. Our Cycle 4 CLI pack validator checks 68 options and required `TrapDetail` fields before commit, while `POST /api/tutor` keeps the question stem visible and isolates Socratic hints when an optional local LLM is online."

**HANDOFF:** Pause 0.5 s -> Liang Zixuan (`50106037`) takes Slide 9 Part A.

---

## Part 2 — Live Demo 2 (`08:55-10:05`): Trap Diagnosis Walkthrough

**ON SCREEN (Browser at `110%` zoom):**
1. Select `[LAW] law_1` -> click Option A (`3-year limitation`).
2. Inspect the 5-layer Trap Drawer (Error Tag + Misconception Summary + Knowledge Subgraph + stem still visible).
3. Switch to `[CS] cs_1` -> click Option C.
4. Click Jump to `view-tutor` (show Socratic drawer / offline fallback) -> click Jump to `view-graph`.

**SAY (EN):**
> "Let's test the deterministic diagnostic engine live on item `law_1`. When I select distractor Option A, StudyGraph immediately opens the five-layer Trap Drawer in milliseconds without touching any external API — keeping the question stem visible, naming the exact confusion between statutory exclusion and limitation periods, and rendering the prerequisite knowledge subgraph.
> Switching to Computer Science item `cs_1` and picking Option C triggers the corresponding pipeline hazard diagnosis, and from here learners can jump straight into the isolated Socratic Tutor or inspect the full knowledge graph."

**HANDOFF:** Pause 0.5 s -> Jiang Hao (`50106065`) takes Live Demo 3 (`/retrieval.html`).
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
