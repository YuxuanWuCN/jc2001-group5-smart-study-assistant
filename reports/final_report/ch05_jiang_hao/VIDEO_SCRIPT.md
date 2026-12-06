# Video Presentation Script — Jiang Hao (`50106065`, PoC Lead)

- **Segments**: `06:10-06:35` (Slide 9 Part B) & `10:05-11:25` (Live Demo 3: Bounded `/retrieval.html` & `/docs`)
- **Total Speaking Time**: `1 min 45 sec`
- **Camera**: PiP camera on over Slide 9, and PiP camera on over Chrome/Edge (`110%` zoom) during Live Demo 3.

---

## Part 1 — Slide 9 Part B (`06:10-06:35`): Bounded Retrieval Gates

**SAY (EN):**
> "Alongside the workspace, `/retrieval.html` isolates GraphRAG behind Figure 5.4's lexical and scope gates over a 12-node Computer Architecture graph — returning cited facts when matched, exposing unfiltered lexical matching on `/compare`, and explicitly halting domain homonyms like 'sales pipeline' as `out_of_scope` on `/learn`. Yang Mingjie will present our verification results."

**HANDOFF:** Pause 0.5 s -> Yang Mingjie (`50106061`) takes Slide 10 Part A.

---

## Part 2 — Live Demo 3 (`10:05-11:25`): `/retrieval.html` & OpenAPI `/docs`

**ON SCREEN (Browser at `110%` zoom):**
1. Open `http://127.0.0.1:8000/retrieval.html`.
2. Query `"What is a TLB?"` -> point to `matched`, node citation `[tlb.*]`, and `live_no_key -> template`.
3. Query `"Our sales pipeline needs more leads."` -> show `/compare` naive false positive vs `/learn` `out_of_scope` refusal.
4. Query `"How does stellar nucleosynthesis work?"` -> show `no_match` refusal.
5. Briefly open `http://127.0.0.1:8000/docs` showing `48` paths / `50` operations.

**SAY (EN):**
> "Opening `/retrieval.html`, let's test three queries against our 12-node Computer Architecture graph. First, 'What is a TLB?' returns a `matched` grounded answer citing `[tlb.*]` nodes via deterministic template mode with zero external API keys.
> Second, for the homonym 'Our sales pipeline needs more leads,' `/compare` reveals how naive lexical overlap triggers a false positive on CPU pipelines, whereas `/learn` enforces our scope gate and returns `out_of_scope`.
> Third, an unrelated query like 'How does stellar nucleosynthesis work?' cleanly halts as `no_match`. And here on `/docs`, all 48 paths and 50 HTTP operations are documented cleanly on one origin."

**HANDOFF:** Pause 0.5 s -> Liang Zixuan (`50106037`) takes Live Demo 4.
---

## Recording & Submission Rules (JC2001 Official Section 4)

- **Camera On (Mandatory)**: Your face must appear on camera while delivering (use PiP corner window; do not cover slide headers or bottom footers).
- **Language & Pacing**: Deliver in clear English at ~130-145 wpm. Pause ~0.5 s before and after your segment for clean splicing.
- **Strict Consistency**: Read numbers exactly as written (`48` paths / `50` ops, `8` SQLite tables, `17` items / `51` traps, `777` offline checks, `1,991` MMLU evaluated, `R05` Met, `R04` Partial).
- **Master Runbook**: See `reports/StudyGraph_JC2001_Group5_Video_Script.md` for the full 11-member timeline (`00:00-14:35`, under the `15:00` limit).
