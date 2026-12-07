# Video Recording Script — Jiang Hao (`50106065`, PoC Lead)

- **Clip**: `11_JiangHao_Demo2_Retrieval.mp4` · **Live Browser Demo 2 (`/retrieval.html` & `/docs`)** · `09:45–11:05` (`1 min 20 sec`)
- **Mode**: Webcam PiP (top-right) + Chrome/Edge `110%` zoom (`http://127.0.0.1:8000/retrieval.html` & `/docs`)

---

## Clip — `11_JiangHao_Demo2_Retrieval.mp4` (`09:45–11:05`)

**ON SCREEN (Chrome/Edge at `110%` zoom):**
1. Open `http://127.0.0.1:8000/retrieval.html`.
2. Enter `"What is a TLB?"` -> show `matched` grounded answer citing `[tlb.*]` nodes and `live_no_key -> template`.
3. Enter `"Our sales pipeline needs more leads."` -> show `/compare` lexical false positive vs `/learn` returning **`out_of_scope`** refusal.
4. Enter `"How does stellar nucleosynthesis work?"` -> show **`no_match`** refusal.
5. Briefly switch to `http://127.0.0.1:8000/docs` showing the `48` OpenAPI paths / `50` HTTP operations.

**SAY (EN):**
> *(Pause 1 s -> `/retrieval.html`)*
> "Now on `/retrieval.html`, let's test how StudyGraph bounds concept retrieval over a 12-node Computer Architecture graph.
> First, asking 'What is a TLB?' returns a `matched` answer with `[tlb.*]` node citations using our offline deterministic template fallback.
> Second, for the domain homonym 'Our sales pipeline needs more leads,' `/compare` exposes a naive lexical false positive against CPU pipelines, whereas `/learn` triggers our scope gate and explicitly halts with `out_of_scope`.
> Third, an unrelated query like 'How does stellar nucleosynthesis work?' cleanly returns `no_match`. Finally, `/docs` documents all 48 paths and 50 HTTP operations on one local origin. Over to Zixuan for personal SQLite workspaces."
> *(Pause 1 s before stopping recording)*

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.
