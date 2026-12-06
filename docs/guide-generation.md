# Progressive Knowledge Guide Generation

Updated: 27 November 2026.

By default, our study-guide pipeline runs in progressive mode (`progressive=true`, `core_preview=first`). One background worker coordinates the entire course generation run using the single model configuration supplied by the signed-in student.

1. Once curriculum planning completes, only the first batch of the priority chapter generates an early core explanation preview, while all remaining batches immediately enter full bilingual draft generation in parallel. Resumed runs that already hold readable sections skip unnecessary previews.
2. Once a core preview passes structural, source-coverage, block-citation, and formula-layout validation, learners can read it immediately under an explicit **pending review** notice. If preview validation fails, that batch falls back directly to full bilingual drafting.
3. Each full batch generates English and Chinese explanations, source-grounded diagrams, and worked source-example solutions using complete raw fragments (and any validated core preview as supplementary context). Drafts become readable once citation checks pass.
4. Every draft then undergoes independent LLM verification plus the same citation validation before promotion into verified `sections`. Once every batch is verified, the pipeline builds the course overview and marks the guide complete.

## Scheduling & State Persistence

- Core previews, full drafts, and verification jobs share a bounded concurrency budget of up to **4** concurrent requests (starting at **2** and scaling up after clean validations). No hidden background requests bypass this cap.
- Chapter 1 is prioritised by default; switching chapters in the reader dynamically reorders pending queued batches without aborting in-flight requests.
- At least one out of every three dispatched slots prioritises reviewing an already drafted or core-ready batch when available, keeping end-to-end verification moving.
- Persistence separates stages cleanly: `core_sections` holds early core previews, `pending_sections` holds complete unverified drafts, and `sections` stores verified modules. Resuming continues from the first incomplete stage and preserves unchanged verified batches.
- All state and generated output stay inside SQLite (`workspace.sqlite3`); API keys exist only in active request memory.
- `POST /api/workspace/courses/{id}/guide/priority` requires an authenticated owner session, checks the active task ID and chapter index, and merges priority updates atomically so slow polling cannot overwrite newer selections without resending API credentials.
- Public profiles expose only verified study sections; anonymous visitors cannot alter generation scheduling.

## UI States & Request Reduction

The workspace UI distinguishes four explicit states: **core readable**, **pending English/diagrams/examples**, **draft awaiting review**, and **verified**. When English text for a core batch is not ready yet, the UI displays an explicit status notice alongside available content rather than rendering empty slots or unverified translations. Uncertain formula layouts remain isolated behind source previews.

Run telemetry tracks first core output, first full draft, first verified batch, first completed module, and total wall-clock elapsed time. Modules verified prior to a resume are excluded from current-run first-completion milestones.

For `N` newly uploaded batches, batch request count decreases from `3N` to `2N + 1` (excluding curriculum planning, overview synthesis, and failure retries; resumed runs add no redundant previews). Automated tests verify scheduler fairness, resume integrity, citation checks, and ownership isolation; real throughput depends on the configured model endpoint. Callers may pass `core_preview=all` or `progressive=false` when legacy single-stage generation is explicitly desired.
