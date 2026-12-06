# Video Presentation Script — Wang Sijian (`50106045`, Software Architect)

- **Segments**: `03:45-04:55` (Slides 6-7: 4+1 Architecture, Domain Class Model & ADRs)
- **Total Speaking Time**: `1 min 10 sec`
- **Camera**: PiP camera on in corner over Slides 6 and 7.

---

## Slide 6 (`03:45-04:20`) — Four-Layer Modular Monolith

**SAY (EN):**
> "Structured across Kruchten's 4+1 views, StudyGraph is built as a four-layer modular monolith running on one origin, `127.0.0.1:8000`.
> Layer 1 serves zero-build HTML and ES6 JavaScript with local ECharts, KaTeX, and jsMind bundles. Layer 2 exposes 48 paths and 50 HTTP operations across seven FastAPI routers with structured 4xx status handling and zero unhandled 500s. Layer 3 isolates pure domain logic — including dependency-injected diagnostic services, the `2N+1` workspace guide scheduler, and `learning_records` — so every service unit-tests without sockets. Layer 4 stores authored JSON assets and our 8-table SQLite database."

---

## Slide 7 (`04:20-04:55`) — Domain Class Boundaries & ADRs

**SAY (EN):**
> "Figure 4.3 defines our domain boundary: `Question`, `Option`, and `TrapDetail` remain read-only JSON blueprints, completely decoupled from mutable `Workspace` state such as `Course`, `Material`, `StudyGuide`, and per-account `LearningAttempt`.
> Across ADR-01 to ADR-08, three decisions anchor this stability: zero-build frontend ES modules eliminate Node bundler drift; `CamelModel` Pydantic serialization enforces camelCase API parity; and SQLite WAL mode with `2N+1` single-transaction persistence prevents stale cross-account writes. Dong Siqin will now walk through our diagnostic engine."

**HANDOFF:** Pause 0.5 s -> Dong Siqin (`50106060`) takes Slide 8.
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
