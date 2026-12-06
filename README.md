# StudyGraph — Knowledge-Graph-Augmented Option-Level Misconception Diagnostic & Adaptive Revision System

We built **StudyGraph** for **JC2001 Introduction to Software Engineering (2026–2027)** at the **University of Aberdeen** (BSc Business Management and Information Systems, Group 5, supervised by Dr. Shahzad Mumtaz).

Instead of stopping at binary right/wrong feedback or allowing an unconstrained language model to reveal answers or hallucinate academic boundaries, we pair a single-process **FastAPI + Pydantic v2** service and zero-build **HTML5 / CSS3 / ES6+** interface with an authored misconception bank (`17` questions across `9` subjects and `51` distractor traps), an authenticated `SQLite` personal course workspace (`7` tables), a bounded **GraphRAG** concept-learning prototype (`/retrieval.html`), and an offline multi-subject MMLU evaluation harness.

---

## Verified Cycle 4 Submission Baseline

| Dimension | Verified State | Evidence Anchor |
| :--- | :--- | :--- |
| **Runtime Architecture** | Single-process FastAPI (`47` paths, `49` HTTP operations across `7` routers: `workspace: 35`, `retrieval: 5`, `auth: 3`, `health: 2`, `reports: 2`, `diagnose: 1`, `quiz: 1`) + static SPA on port `8000` | [backend/app/main.py](backend/app/main.py) |
| **Curated Seed Bank** | `17` `QuizItem`s across `9` subjects (`law:3, cs:3, econ:3, se:3, or:1, mis:1, prob_stat:1, mkt:1, eng:1`), `68` options, `51` `TrapDetail`s + CLI pack validator | [backend/app/data/seed_questions.py](backend/app/data/seed_questions.py), [scripts/validate_question_pack.py](scripts/validate_question_pack.py) |
| **Personal Course Workspace** | `7`-table SQLite database (`profiles`, `sessions`, `courses`, `materials`, `material_files`, `course_guides`, `attempts`), PBKDF2-HMAC-SHA256 (`260,000` iterations), `PDF`/`PPTX`/`DOCX`/`TXT`/`MD` ingestion, progressive study notes, jsMind outlines & `@openmaic/generation@0.3.32` bridge | [backend/app/services/workspace_store.py](backend/app/services/workspace_store.py), [integrations/openmaic/](integrations/openmaic/) |
| **Bounded Concept Learning** | Authored 3-topic Computer Architecture graph (`tlb`, `cache`, `pipeline`; `12` nodes, `9` edges; SHA-256 `6f77b66b1c0fa98c...`) with explicit refusal boundaries on `/retrieval.html` | [backend/app/services/retrieval_service.py](backend/app/services/retrieval_service.py), [frontend/retrieval.html](frontend/retrieval.html) |
| **Offline Frontend Assets** | Zero-build ES6+ UI defaulting to English (`SiteI18n`), vendored ECharts `5.5.1`, KaTeX, and jsMind (network-independent rendering) | [frontend/index.html](frontend/index.html), [frontend/vendor/](frontend/vendor/) |
| **Session Telemetry & Auth** | `seed_baseline` explicitly labelled on public `/api/reports/*` endpoints (`#view-report` states unlinked telemetry honestly without fake radar/streak cards) | [backend/app/services/report_service.py](backend/app/services/report_service.py), [backend/app/services/auth_service.py](backend/app/services/auth_service.py) |
| **Automated Regression Suite** | `637` Python `pytest` cases (`28` modules) + `114` Node frontend tests (`6` modules) = `751` offline automated checks (`0` failures, `0` warnings) | [tests/](tests/) |
| **Offline MMLU GraphRAG Study** | `12` headerless subject CSVs (`4,457` stored items; `head(200)` sampling yields `n = 1,991` evaluated items): `77.95% -> 78.45%` micro (`+0.50 pp`), `77.38% -> 77.99%` macro (`+0.60 pp`); `7` gains, `3` ties, `2` regressions (`HS US History -1.00 pp`, `HS Physics -1.32 pp`) | [graphrag_final/final_systematic_report.csv](graphrag_final/final_systematic_report.csv) |

---

## Quick Start (Offline Zero-Config Launch)

We structured the repository so markers and learners can install dependencies once and run the full web workspace and automated suites locally without Neo4j or external LLM API keys:

```bash
# 1. Create virtual environment and install Python dependencies
python -m venv .venv
pip install -r requirements.txt

# 2. Run the full offline Python and Node verification suites (751 tests)
python -m pytest tests/ -q
node --test tests/frontend_*.test.cjs

# 3. Validate authored question packs from the CLI
python scripts/validate_question_pack.py reports/final_report/ch05_dong_siqin/cycle4/samples/valid_pack.json

# 4. Launch the single-process FastAPI + static SPA server (from repository root)
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in a browser (and `/retrieval.html` for Bounded Concept Learning, or `/docs` for the OpenAPI specification). When no model key is configured in **API Settings** or `.env`, diagnostic and tutor endpoints degrade gracefully to authored deterministic templates with zero unhandled `500` errors.

---

## Repository Structure

```text
.
├── backend/
│   ├── run.py                          # Standalone server launch wrapper
│   └── app/
│       ├── config.py                   # Environment configuration & .local paths
│       ├── main.py                     # FastAPI factory & static SPA mounts
│       ├── data/                       # 17 seed items (51 traps) & retrieval_graph.json
│       ├── models/                     # Pydantic v2 CamelModel & workspace schemas
│       ├── routers/                    # 7 API routers (47 paths, 49 operations)
│       └── services/                   # Diagnosis, SQLite store, parsers, guides, retrieval
├── frontend/
│   ├── index.html                      # Landing portal, diagnostic console & workspace UI
│   ├── retrieval.html / retrieval.js   # Bounded Concept Learning UI (/retrieval.html)
│   ├── app.js / workspace.js / i18n.js # Zero-build ES6+ modules (EN default, EN/ZH toggle)
│   ├── outline-map.js / study-*.js     # jsMind outline viewer, KaTeX & visual helpers
│   └── vendor/                         # Vendored ECharts, KaTeX, jsMind (offline safe)
├── integrations/openmaic/              # Node worker bridge for @openmaic/generation@0.3.32
├── graphrag_final/                     # Offline Neo4j/GraphRAG scripts & 12 MMLU CSVs
├── docs/                               # User Manual (.tex/.pdf) & operational documentation
├── reports/                            # Final Technical Report (.md/.tex/.pdf), 16 figures & deliverables
├── scripts/                            # Report PDF compiler, pack validator & evaluation scripts
├── specs/                              # Feature specifications (001–004)
├── tests/                              # 28 pytest modules (637 cases) + 6 Node test modules (114 cases)
├── .env.example                        # Optional environment variable template
└── requirements.txt                    # Python dependencies
```

---

## Group 5 Contributors & Responsibilities

Our 11-member BSc Business Management and Information Systems (BMIS) group collaborated across requirements engineering, UML modelling, backend/frontend architecture, automated verification, and technical reporting (`10` founding members in Cycle 1–2 plus `Luo Wenxi` joining in Cycle 3):

| Member | Student ID | Role | Core Engineering & Final Report Ownership |
| :--- | :---: | :--- | :--- |
| **Wu Yuxuan** | `50106070` | Project Manager & Group Lead | Git governance, PR integration, `CamelModel` contracts, consistency audits, **Ch 7** & **Appendix A** |
| **Lin Yongtong** | `50106038` | Lead Business Analyst | Competitor analysis, persona & educational framing, Objectives 1–5, **Ch 1** |
| **Zhang Zijian** | `50106035` | Business Analyst | MoSCoW (`R01–R18`) & NFR specifications, PR review triage, **Ch 2** & **Appendix B** co-author |
| **Xie Weixin** | `50106034` | QA & Technical Report Lead | Use-case modelling, state machine, **Ch 3**, **Appendix B (RTM)** & editorial QC |
| **Wang Sijian** | `50106045` | Software Architect | Four-layer architecture, Kruchten `4+1` views, class/sequence diagrams, `ADR-01–08`, **Ch 4** |
| **Jiang Hao** | `50106065` | PoC Lead Developer | FastAPI app factory (`47` paths / `49` ops), bounded `/retrieval.html` (`RetrievalService` + `LearningService`), **Ch 5.1, 5.2, 5.6** |
| **Dong Siqin** | `50106060` | PoC Logic & Data Lead | Seed bank & trap taxonomy, `DiagnosticService`, `question_parser.py` (`C4-01`/`C4-02`), offline MMLU runner, **Ch 5.3–5.4** |
| **Xi Yusai** | `50105989` | UI/UX & Frontend Lead | Zero-build SPA, Trap Drawer, dual themes, EN-default `SiteI18n` layer, `114` Node tests, **Ch 5.6** |
| **Liang Zixuan** | `50106037` | Deployment & Docs Lead | `.local` SQLite Workspace integration, document parser & `2N+1` guide/OpenMAIC packaging, **Ch 5.5** & **User Manual** |
| **Yang Mingjie** | `50106061` | Testing & Evaluation Lead | `28`-module `pytest` suites (`637` cases), EP/BVA & adversarial tests, MMLU analysis, **Ch 6** |
| **Luo Wenxi** | `50106012` | Independent QA & Data Verification | Cycle 3–4 trap bank, SQLite isolation, MMLU (`4,457` vs `1,991`) & retrieval audit cross-verification (**Ch 6–7** QA) |
