# StudyGraph Runtime Environment Declaration

Our main application runs as a single local FastAPI process that serves both the static web interface (`HTML5` / `CSS3` / ES6+ JavaScript) and the REST API on the same port. Persistent personal data is stored locally in Python's built-in `SQLite` engine.

## Launching the Main Application

Create an isolated **Python 3.12+** virtual environment (verified up to Python 3.13 on Windows 11 and macOS). Package installation requires PyPI access once; afterwards, accounts, course management, slide reading, handwritten outlines, deterministic trap diagnosis, and bounded concept cards run completely offline.

On **macOS / Linux**, run from the repository root:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python backend/run.py
```

On **Windows PowerShell**, run from the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe backend/run.py
```

Open <http://127.0.0.1:8000/> in a modern browser. Visiting <http://127.0.0.1:8000/api/health> returns `"status": "ok"` once the backend is ready.

## Feature-by-Feature Runtime Requirements

| Capability | Runtime Dependencies |
| :--- | :--- |
| **Main Portal, Auth, Quiz & Courses** | Python + [requirements.txt](../requirements.txt). SQLite ships with Python; FastAPI serves the static SPA directly. |
| **Mind-Map Auto Generation & Translation** | Local Ollama service (`127.0.0.1:11434`) with `ollama pull qwen3:8b`, or set `SMARTSTUDY_OUTLINE_MODEL` for another local model. |
| **PDF & PPTX Source Previews** | PDF rendering uses `pypdfium2`; PPTX slide rendering additionally uses LibreOffice `soffice` (override path with `SMARTSTUDY_SOFFICE`). |
| **OCR, Formula & Layout Extraction** | MinerU or Docling installed in isolated Python 3.12 virtual environments with local model weights. See [Document Understanding](document-understanding.md). |
| **Structured Course Study Notes** | Node.js `>=22`, `pnpm` / `npm`, `@openmaic/generation` installed in [`integrations/openmaic/`](../integrations/openmaic/README.md), and a user-supplied LLM endpoint/key in API Settings. |
| **Page Explanations** | Configure endpoint URL, model identifier, and session API key inside the in-app **API Settings** modal. |
| **Frontend Unit & Regression Tests** | Node.js `>=18`; execute `node --test tests/frontend_*.test.cjs` from the repository root. |
| **Legacy PPTX Notes Sub-Service (External)** | Standalone Docker Compose sub-service archived outside this Cycle 4 repository (PostgreSQL 16 with `pgvector`, Redis/RQ on `http://127.0.0.1:8010/`; excluded from offline main-app evaluation). |

## Environment Variables & Local Storage

| Setting | Default & Purpose |
| :--- | :--- |
| `HOST` / `PORT` | `127.0.0.1` / `8000` for localhost-bound serving. |
| `SMARTSTUDY_DB_PATH` | `.local/workspace.sqlite3` relative to repo root; stores accounts, sessions, courses, uploaded files, notes, and saved answers. |
| `SMARTSTUDY_OUTLINE_MODEL` | `qwen3:8b` for local Ollama outline synthesis and translation. |
| `SMARTSTUDY_SOFFICE` / `SMARTSTUDY_NODE` | Optional explicit executable paths for LibreOffice (`soffice`) and Node.js. |
| `QWEN_API_KEY` / `DASHSCOPE_API_KEY` | Optional backend DashScope key for `/api/diagnose` Socratic rephrasing (copy `.env.example` to `.env`; omit unused placeholders). |

User profiles and courses remain inside the local SQLite database (`.local/` is gitignored), while source code is synchronised through Git. The runtime server restricts host/origin bindings to `localhost` / `127.0.0.1` by design; multi-machine deployment steps are documented in [Learning Records and Shared Testing](learning-data-workflow.md).

## Verification

After starting the service or modifying backend logic, verify SQLite isolation, workspace ownership, and public profile read routes via:

```sh
python -m pytest tests/test_workspace.py tests/test_public_profiles.py -q
```
