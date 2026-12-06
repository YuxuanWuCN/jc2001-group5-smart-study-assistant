# StudyGraph Project Overview

**StudyGraph** is our offline-first, graph-grounded diagnostic study assistant developed by **Group 5 (BSc Business Management and Information Systems)** for **JC2001 Introduction to Software Engineering (2026–27)** at the University of Aberdeen. Students can manage personal courses, upload slide decks or readings, inspect original pages with coordinate-linked previews, organise knowledge into expandable bilingual outlines and mind maps, and save diagnostic practice progress inside their own profile.

## What Learners Can Do

| Capability | Workflow in This Build |
| :--- | :--- |
| **Personal Learning Workspace** | Register or sign in to create courses, upload `PDF`, `PPTX`, `DOCX`, `TXT`, or `Markdown` files, and manage source materials per course. |
| **Slide & Document Reader** | Search source pages by keyword from the outline and navigate page by page; `PDF` and `PPTX` materials render authenticated page previews. |
| **Study Outlines & Mind Maps** | Start from extracted candidate headings, add custom concepts, attach prerequisite hierarchy nodes, or generate structured bilingual study maps that trace back to source pages. |
| **Bilingual Support (`EN` / `ZH`)** | English-default interface (`SiteI18n`) with synchronised runtime toggling (`en` / `zh`) across normal view, zoomed mind map, and public read-only profiles; original source images stay untouched. |
| **Mastery & Public Profiles** | Track mastered nodes, save practice submissions with source-linked feedback, and optionally toggle public read-only sharing while keeping credentials, drafts, and private mastery isolated. |
| **Bounded Concept Learning** | Explore built-in Computer Architecture units (`tlb`, `cache`, `pipeline`) via `/retrieval.html` with worked examples, practice questions, and explicit refusal boundaries. |

## Architecture & Directory Map

```mermaid
flowchart LR
    Browser["Browser · Zero-Build SPA"] --> API["FastAPI · Pages & REST API"]
    API --> Services["Workspace, Parser, Guide, Diagnostic & Retrieval Services"]
    Services --> DB[("SQLite · Accounts, Courses & Saved Answers")]
    Services --> Models["Optional · MinerU/Docling, Ollama, LLM Endpoint, OpenMAIC Bridge"]
```

| Directory | Purpose |
| :--- | :--- |
| [`frontend/`](../frontend/) | Overview portal, diagnostic quiz & Trap Drawer console, workspace course reader, jsMind outline map, language switcher, and `/retrieval.html` concept learning UI. |
| [`backend/`](../backend/) | Single-process FastAPI entry point mounting static assets, validating authenticated sessions and course ownership, and delegating to domain services and SQLite storage. |
| [`integrations/openmaic/`](../integrations/openmaic/) | Node.js bridge calling `@openmaic/generation` for prerequisite-aware curriculum outlines when invoked on demand by the backend planner. |
| [`graphrag_final/`](../graphrag_final/) | Offline GraphRAG retrieval corpora (`tlb`, `cache`, `pipeline`), deterministic traps, and evaluation artefacts (external legacy `pptx-notes/` Docker sub-service omitted from Cycle 4 archive). |
| [`tests/`](../tests/) · [`scripts/`](../scripts/) | Automated Python (`pytest`) and JavaScript (`node --test`) regression suites, runtime checks, report compiler, and GraphRAG evaluation utilities. |
| [`docs/`](./) · [`reports/`](../reports/) · [`specs/`](../specs/) | Operational manuals, Cycle 1–4 deliverables, architecture records, and feature specifications. |

Our core study loop covers material upload, page inspection, outline synthesis or guided study notes, and practice saving. Previously generated mind maps and translations persist per course for reuse. Telemetry displays only persisted workspace items or explicitly labelled `seed_baseline` demonstration data; unmeasured duration and streak heuristics remain gated until backed by an authenticated event contract.

For local startup instructions, optional model runtimes, and configuration paths, see [Environment Declaration](environment.md).
