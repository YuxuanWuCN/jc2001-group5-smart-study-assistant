# Video Presentation Script — Wu Yuxuan (`50106070`, PM & Group Lead)

- **Segments**: `00:00-00:50` (Slide 1 Opening) & `13:15-14:35` (Slides 13-15 Conclusions, Governance, Limits & Closing)
- **Total Speaking Time**: `2 min 10 sec`
- **Camera**: Open with a brief 8-10 s 11-member grid/greeting if available, then keep PiP camera on in the corner over Slides 1, 13, 14, and 15.

---

## Part 1 — Opening (`00:00-00:50`, Slide 1)

**SAY (EN):**
> "Hello Dr. Mumtaz and examiners. We are Group 5 from BSc BMIS presenting StudyGraph, our offline-capable, option-level misconception diagnostic and adaptive revision system.
> Unlike conventional quiz banks that only tell you 'Right or Wrong', or cloud AI chatbots that risk spoiling answers or hallucinating rules, StudyGraph combines deterministic O(1) trap diagnosis across 17 curated questions and 51 distractor traps, an 8-table local SQLite workspace with per-account Learning Status tracking, and bounded concept retrieval behind a single localhost server — verified by 777 offline automated checks with zero failures.
> I will now pass to Yongtong to introduce the problem and our competitive positioning."

**HANDOFF:** Pause 0.5 s -> Lin Yongtong (`50106038`) takes Slide 2.

---

## Part 2 — Conclusions, Governance, Limits & Closing (`13:15-14:35`, Slides 13-15)

### Slide 13 (`13:15-13:50`) — Conclusions & 11-Member Governance
**SAY (EN):**
> "To conclude, all five project objectives achieved their engineering goals completely offline — from sub-5-millisecond trap resolution and per-account SQLite telemetry to 777 passing automated checks.
> In Chapter 7.2, we also report our team governance candidly: explaining Cycle 1-2 shared workstation commits, resolving them via Cycle 3-4 pull requests, onboarding our 11th independent QA verifier, and purging legacy artifacts so clean checkouts verify deterministically."

### Slide 14 (`13:50-14:15`) — Candid Scope Boundaries
**SAY (EN):**
> "Alongside what works, Chapter 7.4 discloses four explicit boundaries. First, curated safety carries domain-expert authoring cost. Second, offline quiz payloads include answer keys for air-gapped resilience, meaning proctored tests require server-only grading. Third, software checks and single-turn MMLU experiments do not substitute for a clinical classroom study. Fourth, SQLite concurrency and ~392 millisecond eager JS parsing reflect deliberate local-first trade-offs."

### Slide 15 (`14:15-14:35`) — Roadmap & Closing
**SAY (EN):**
> "Our three-phase roadmap turns each limitation into concrete next steps: Phase 1 adds dynamic ES imports for under-100-millisecond first paint, splits slow test markers, strips client answer keys for proctoring, and calibrates 5-axis radar dimensions onto `#view-report`, completing R04. Phase 2 introduces BM25 relevance filtering to stop Physics -1.32 percentage point graph distraction, and Phase 3 seeks institutional ethics approval for controlled classroom evaluation.
> Thank you for watching our Group 5 presentation. All code, tests, our 12-page User Manual, and our 54-page technical report body are fully aligned and ready for inspection."
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
