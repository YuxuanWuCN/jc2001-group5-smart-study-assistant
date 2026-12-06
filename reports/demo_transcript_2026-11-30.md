# Demo transcript — "how the system runs"

Prepared 2026-11-30 for the supervisor briefing. Every response below was captured from the
running server on 30 November 2026 (00:25), from `D:\jc2001-cycle4-master` @ `24a4178`,
`python backend/run.py` on `http://127.0.0.1:8000`.

Use this file as the fallback: if the live demo fails, the same outputs are already here, in
the same order as the talk.

## 1. Corpus metadata

| Field | Value |
| --- | --- |
| corpus id | `cycle4-cs-three-topics` |
| SHA-256 | `6f77b66b1c0fa98c8463983a950b6d53b50d88d09deb0144d1355aaaadbb93f7` |
| topics | 3 (`cache`, `pipeline`, `tlb`) |
| facts (nodes) | 12 |
| edges | 9 |
| live model key configured | `false` (this build runs on authored templates) |

## 2. The cases

| # | Request | `status` | Evidence facts | Notes |
| --- | --- | --- | --- | --- |
| 1 | "What is a TLB?" | `matched` | 4 | citations `tlb.core`, `tlb.restart`, `tlb.trap`, `tlb.walk` |
| 2 | "quantum chromodynamics" | `no_match` | 0 | no evidence substituted |
| 3 | "cache and TLB" | `ambiguous_query` | 0 | two topics matched |
| 4 | subject `law`, "What is a TLB?" | `unsupported_subject` | 0 | outside the declared corpus |
| 5 | same as 1, `generation_mode: live`, no key | `matched` | 4 | fell back to template, `live_no_key` |
| 6 | diagnosis, wrong option `A` (law) | — | — | trap lookup, −5, `local-knowledge-seed` |
| 7 | diagnosis, correct option `B` | — | — | +5, `rule-evaluation` |
| 8 | learning page, "How do I optimise a sales pipeline?" | `out_of_scope` | — | boundary guard; refusal sentence is authored in the UI strings |

## 3. Quoted output — matched query

> **query:** What is a TLB?
> **status:** `matched`
> **message:** Alias match followed by bounded breadth-first graph traversal.
> **generation_mode_used:** `template`
> **generation_note:** Deterministic templates; no external model request was made.
> **citations:** `tlb.core`, `tlb.restart`, `tlb.trap`, `tlb.walk`

First two evidence facts as returned:

- "A TLB caches virtual-to-physical translations. A TLB miss alone does not establish that the
  referenced page is absent from physical memory. [tlb.core]"
- "After a recoverable demand-page fault is resolved, the faulting memory instruction must be
  retried. Simply skipping it leaves its memory operation incomplete. [tlb.restart]"

The response carries its own limitation:

> "This three-topic authored corpus and lexical matcher are a retrieval prototype. Template
> comparisons do not measure LLM accuracy or learning gains. Matching an alias does not prove
> relevance; unseen paraphrases may be missed. Live citation validation checks identifiers, not
> the truth of generated statements."

## 4. Quoted output — the three refusals

| Case | `status` | `message` |
| --- | --- | --- |
| nonsense query | `no_match` | "No configured topic alias matched; no evidence was substituted." |
| two topics at once | `ambiguous_query` | "Several topics matched. Ask about one topic at a time." |
| subject `law` | `unsupported_subject` | "This corpus supports computer architecture only." |

All three return `evidence: []`. None of them silently substitutes a neighbouring topic.

On the **learning page** the same boundaries appear as authored sentences rather than raw status codes. Case 8 returns `status: out_of_scope` and the page renders:

> "The term appears in a sales, software-service or other context; the current course discusses processor architecture, so a shared keyword cannot substitute for the relevant knowledge."

That sentence is written by hand in the frontend strings, not generated at runtime — which is the point: the refusal is a designed output, not an error state.

## 5. Quoted output — live requested without a key

> **generation_mode_requested:** `live`
> **generation_mode_used:** `template`
> **generation_note:** `live_no_key: both arms use templates; no external model request was made.`

This is the honest-failure rule in one line: the request is not rejected, it is answered at the
level the machine can actually support, and the downgrade is named in the payload.

## 6. Quoted output — diagnosis, wrong answer

| Field | Value |
| --- | --- |
| selected / correct | `A` / `B` |
| `is_correct` | `false` |
| `trap_id` | `trap_law_1` |
| `trap_title` | Typical Distractor Confusion: Applying the 3-Year Ordinary Limitation Period to a Formative Rescission Right |
| `concept_name` | Prerequisite Concept: Claim Rights vs. Formative Rights & Statutory Exclusion Periods |
| `radar_dimension` | `trapDefense` |
| `score_delta` | `-5` |
| `fallback_mode` | `true` |
| `model_used` | `local-knowledge-seed` |

Socratic guidance returned with it:

> "Pause and ask yourself: in civil law doctrine, when a party acts unilaterally to annul a voidable contract, are they exercising a claim right against the counterparty or a formative right governed by a non-extendable statutory exclusion period?"

Correct answer returns `score_delta: +5`, `model_used: rule-evaluation`, `fallback_mode: false`.

## 7. Reproduce any of it

From `D:\jc2001-cycle4-master`, with the server running:

```powershell
# matched
curl.exe -s -X POST http://127.0.0.1:8000/api/retrieval/compare `
  -H "Content-Type: application/json" `
  -d '{\"subject\":\"cs\",\"query\":\"What is a TLB?\",\"max_hops\":2,\"top_k\":5}'

# refusal
curl.exe -s -X POST http://127.0.0.1:8000/api/retrieval/compare `
  -H "Content-Type: application/json" `
  -d '{\"subject\":\"cs\",\"query\":\"quantum chromodynamics\"}'
```

On Windows PowerShell 5.1 the inline `-d` quoting is unreliable; write the body to a UTF-8
file and post it:

```powershell
$body = '{"question_id":"law_1","selected_key":"A"}'
[IO.File]::WriteAllText('D:\tmp\req.json', $body, (New-Object System.Text.UTF8Encoding($false)))
curl.exe -s -X POST http://127.0.0.1:8000/api/diagnose -H "Content-Type: application/json" `
  --data-binary "@D:/tmp/req.json"
```
