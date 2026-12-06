# Video Presentation Script — Liang Zixuan (`50106037`, Deploy & Docs Lead)

- **Segments**: `05:45-06:10` (Slide 9 Part A) & `11:25-12:55` (Live Demo 4: Workspace & Multi-Account Isolation)
- **Total Speaking Time**: `1 min 55 sec`
- **Camera**: PiP camera on over Slide 9, and PiP camera on over Chrome/Edge (`110%` zoom) during Live Demo 4.

---

## Part 1 — Slide 9 Part A (`05:45-06:10`): 8-Table SQLite Workspace

**SAY (EN):**
> "Cycle 4 expanded StudyGraph with 35 workspace endpoints and 3 report routes backed by one 8-table SQLite file shown in Figure 5.3 — separating private courses, SHA-256 deduplicated slide BLOBs up to 12 megabytes, `2N+1` progressive study guides, and per-account `learning_attempts`. Jiang Hao will introduce our bounded retrieval route."

**HANDOFF:** Pause 0.5 s -> Jiang Hao (`50106065`) takes Slide 9 Part B.

---

## Part 2 — Live Demo 4 (`11:25-12:55`): Workspace & Multi-Account Isolation

**PRE-CHECK BEFORE RECORDING:** Ensure `.local/workspace.sqlite3` started clean (no stale test data) so Account B cleanly shows `"No practice records yet"`.

**ON SCREEN (Browser at `110%` zoom):**
1. Sign in as student account `50106070`.
2. Open `#view-report` -> show the live practice attempts just saved from Demo 1-2 in `learning_attempts`.
3. Open `view-personal` -> create a private course -> upload a sample `.md` or `.pdf` -> inspect the jsMind outline + `2N+1` study guides + course practice.
4. Sign out -> register/sign in Account B -> open `#view-report` -> show `"No practice records yet"`.

**SAY (EN):**
> "Now I will sign in with student account `50106070`. Opening `#view-report` immediately reflects the live practice attempts we just ran, persisted inside the `learning_attempts` SQLite table.
> In the Personal Course Workspace, I can create a private course, upload a sample Markdown or PDF lecture note with SHA-256 deduplication, and inspect the generated jsMind knowledge outline alongside `2N+1` study guides and course practice.
> Finally, when I register and sign into a separate Account B and open `#view-report`, it shows 'No practice records yet' — proving strict per-account SQLite isolation on the same machine."

**HANDOFF:** Pause 0.5 s -> Xi Yusai (`50105989`) takes Slide 12 (Demo Recap).
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
