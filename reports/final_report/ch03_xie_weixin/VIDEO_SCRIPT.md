# Video Presentation Script — Xie Weixin (`50106034`, QA & Report Lead)

- **Segments**: `02:45-03:45` (Slide 5: UML 2.5 Use Cases & Race-Safe State Machine)
- **Total Speaking Time**: `1 min 00 sec`
- **Camera**: PiP camera on in corner over Slide 5.

---

## Slide 5 (`02:45-03:45`) — Use Cases & Concurrency Safety

**SAY (EN):**
> "Chapter 3 models five actors across twelve UML 2.5 use cases in Figure 3.1. Using strict stereotypes, practicing a question mandatorily includes O(1) trap lookup, UC-01, and subgraph exploration, UC-04, whereas Socratic tutoring, UC-03, and OpenMAIC curriculum planning, UC-09, extend core flows conditionally.
> On the right, Figure 3.2 specifies our event-driven state machine that eliminated a real Cycle 2 concurrency bug: when learners clicked fast between items, an earlier delayed HTTP diagnosis could overwrite the newer screen. Arming a browser `AbortController` alongside a monotonic `reqSeq` guard discards stale responses before any DOM update.
> Next, Sijian will present our four-layer architecture and key design decisions."

**HANDOFF:** Pause 0.5 s -> Wang Sijian (`50106045`) takes Slide 6.
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
