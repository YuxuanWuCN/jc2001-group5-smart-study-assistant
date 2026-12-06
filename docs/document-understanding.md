# Local Document Understanding & Course Teaching Engine

## Implemented Pipeline

Uploaded `PDF` and `PPTX` files are saved locally first and processed asynchronously by an isolated background document parser. The workspace polls task status (`queued`, `running`, `ready`, or `failed`) without blocking browser interaction. After clean extraction, learners can launch bilingual guide generation using their configured LLM endpoint; failed parses retain the uploaded file, halt automatic guide generation, and allow manual retry.

- **MinerU 4.2.2 (default)**: Runs locally with the `basic` CPU ONNX tier (layout detection, PP-OCR, and PP-FormulaNet). PDFs rasterise directly from original page pixels to avoid corrupted PDF font mappings. `image_analysis` is disabled and no external VLM endpoint is contacted.
- **Docling 2.150.1 (alternative)**: Runs with full OCR and remote plugins disabled. Spot audits on course slides observed cases where formula enrichment dropped minus signs, so standalone Docling formulas are systematically flagged for manual review until verified against source previews. Users can switch engines inside the course library panel.
- **Source-Grounded Study Notes**: Preserves stable block IDs and normalised bounding-box coordinates for headings, paragraphs, formulas, and figures. Explanations must cite real block IDs; formula expressions may only use verified structured transcriptions or linked source crops. Explicit course exercises require cited stems and conditions before generating an AI solution, and problems depending on unprovided figures remain paused. AI solutions are marked clearly and do not claim equivalence with lecturer answer keys or formal proofs.
- **Ask Your Slides (`/ask`)**: Computes per-course BM25 retrieval over extracted content blocks, enriched with section headings and adjacent context, preserving page and block provenance. No external vector database or RAGFlow service is introduced so course ownership isolation stays inside a single SQLite store.

## Isolated Parser Runtime Setup

The main FastAPI backend runs in `.venv` while MinerU and Docling run inside dedicated Python 3.12 sub-environments (requiring several GB of local storage for weights):

```sh
python3.12 -m venv .local/document-runtime
.local/document-runtime/bin/python -m pip install -r requirements-documents.txt
.local/document-runtime/bin/python scripts/prepare_document_models.py

python3.12 -m venv .local/mineru-runtime
.local/mineru-runtime/bin/python -m pip install -r requirements-mineru.txt
mkdir -p .local/documents/mineru
```

Configure `.local/documents/mineru/config.yaml` for offline CPU ONNX execution:

```json
{"model":{"source":"local","small_backend":"onnx","onnx_device":"cpu"}}
```

Download public MinerU weights into `.local/documents/mineru`:

```sh
MINERU_HOME="$PWD/.local/documents/mineru" .local/mineru-runtime/bin/mineru-kit models download --tier basic --small-backend onnx --source modelscope
```

Docling pulls public model assets from Hugging Face (or `HF_ENDPOINT=https://hf-mirror.com` during offline setup only; application subprocesses run offline with an allowlisted environment). Before enabling an engine, run the verification probe against a sample PDF:

```sh
python3 scripts/check_document_runtime.py --engine docling --source /path/to/course.pdf --first-page 3 --last-page 4 --enable
python3 scripts/check_document_runtime.py --engine mineru --source /path/to/course.pdf --first-page 3 --last-page 4 --enable
```

The last verified engine becomes the active default recorded in `.local/documents/runtime.json` (`default_engine`). Model weights, logs, and temporary files reside strictly inside gitignored `.local/`, temporary input paths are cleaned after each task, and host file paths are never returned to the browser.

## Provenance, Versioning & Safety Guarantees

`material.understanding` records the parser engine, task ID, state, duration, block/formula counts, and parser warnings. Each `pages[].blocks[]` item stores its block type, text, normalised page coordinates, verification status, and stable identifier while preserving originals for authenticated page, formula, and figure previews.

Module guides organise teaching points (`points[]`) with zero-based `formula_indices` pointing to module `formulas[]` so equations render right after the paragraph explaining them. Backend checks verify both index bounds and source ownership; pending formulas never render as verified symbolic math. Legacy notes without paragraph links are deterministically placed once against the narrowest matching concept without rewriting saved explanations.

Concurrency guards forbid re-parsing while guide generation runs (and vice versa). Database commits verify task ID, course owner, and material content revision to block stale overwrites and late writes after deletion. Server restarts move interrupted parse tasks cleanly into a retryable state. Re-parsing preserves existing paid study notes while flagging the course revision as updated until the learner triggers regeneration.

Structured transcriptions record what the OCR/parser detected—not ground-truth correctness. Zero replacement characters (`U+FFFD`) do not guarantee formula perfection, and source-ID validation checks citation existence rather than mathematical truth. Original page images are sent to an external VLM only when explicitly enabled in API Settings.

## Verification & Recorded Parser Benchmark

```sh
SMARTSTUDY_DB_PATH=/tmp/smartstudy-test.sqlite3 python3 -m pytest tests/ -q
node --test tests/frontend*.test.cjs
```

All tests isolate persistent databases and mock remote model calls. On a 2026-11-15 local benchmark over a 45-page normal-distribution slide deck (stored outside Git in `.local/benchmarks/document-understanding/`), MinerU CPU ONNX finished in `111.0 s`, producing `324` blocks, `129` formula spans (including inline symbol spans), and `18` figure regions with zero `U+FFFD` errors.

## Upstream Attributions

- Docling: <https://github.com/docling-project/docling>
- MinerU: <https://github.com/opendatalab/MinerU>
- PaddleOCR: <https://github.com/PaddlePaddle/PaddleOCR>
- RAGFlow: <https://github.com/infiniflow/ragflow>

Upstream Python packages are pinned by version rather than vendored inside source control; redistribute or commercialise only under the upstream licences.

## Curriculum Teaching Integration (OpenMAIC & DeepTutor)

`integrations/openmaic/` packages `@openmaic/generation@0.3.32` cleanly with pinned dependencies. When invoked by the backend planner, a localhost-isolated Node worker runs `generateSceneOutlinesFromRequirements`, while Python handles all LLM callbacks using the learner's session configuration—never passing API keys to Node.js and never silently degrading to prompt-only planning if the worker package is missing.

Our `deeptutor_order.py` helper reuses DeepTutor's permissive `_topological_sort` algorithm over module prerequisites, followed by strict local validation checking cycles, missing references, duplicate module IDs, and exact fragment partition coverage (`1..N`):

1. Build an inventory of all extracted fragments (title, stable citation ID, and explicit 600-character preview).
2. Generate prerequisite-linked outlines containing bilingual objectives, core concepts, and fragment indices.
3. Topologically sort and validate coverage before re-grouping **complete raw fragments** per module for draft generation and verification.
4. Anchor every explanation to concepts, formulas, diagrams, and source pages while routing worked exercises into the dedicated practice panel.
5. Render chapter navigation with prerequisite jumps, course-wide search, and `EN` / `ZH` / bilingual view toggling, keeping up to `32` fragments per planning window (refusing silent truncation beyond `50,000` characters).

Integration tests execute the genuine `@openmaic/generation` npm package and local worker IPC with reproducible mock LLM responses—verifying citations, topological ordering, retry/abort cancellation, credential isolation, formula rendering, and navigation without claiming live cloud LLM accuracy.
