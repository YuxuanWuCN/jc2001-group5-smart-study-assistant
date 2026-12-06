# Video Presentation Script — Xi Yusai (`50105989`, UI/UX Lead)

- **Segments**: `07:55-08:55` (Live Demo 1: Portal, Themes & i18n) & `12:55-13:15` (Slide 12 Demo Recap)
- **Total Speaking Time**: `1 min 20 sec`
- **Camera**: PiP camera on over Chrome/Edge (`110%` zoom) during Live Demo 1, then PiP camera over Slide 12.

---

## Part 1 — Live Demo 1 (`07:55-08:55`): Landing Portal & Race-Safe Console

**ON SCREEN (Browser at `110%` zoom):**
1. Open `http://127.0.0.1:8000` (show English-default Landing Portal).
2. Toggle Dark/Light mode -> toggle EN/ZH via `SiteI18n`.
3. Click Enter Practice -> switch rapidly across Law / CS / Econometrics questions.

**SAY (EN):**
> "We start on StudyGraph's landing portal served locally from `127.0.0.1:8000` with English as the default language. Learners can switch cleanly between Dark and Light modes, or toggle between English and Chinese using our zero-build `SiteI18n` dictionary.
> Entering the Practice Console, rapid switching across Law, Computer Science, and Econometrics remains flicker-free thanks to the `AbortController` and `reqSeq` guard Weixin presented earlier. Dong Siqin will now demonstrate a live trap diagnosis."

**HANDOFF:** Pause 0.5 s -> Dong Siqin (`50106060`) takes Live Demo 2.

---

## Part 2 — Slide 12 (`12:55-13:15`): Live Demo Recap Bridge

**SAY (EN):**
> "To recap what the live demonstration just showed across Figure 5.1's delivered codebase: every diagnostic verdict executed locally without external keys, bounded retrieval explicitly halted homonym and out-of-corpus queries instead of hallucinating, and `#view-report` persisted real practice attempts strictly isolated per signed-in SQLite account. I will now hand back to Yuxuan for conclusions and governance."

**HANDOFF:** Pause 0.5 s -> Wu Yuxuan (`50106070`) takes Slide 13.
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
