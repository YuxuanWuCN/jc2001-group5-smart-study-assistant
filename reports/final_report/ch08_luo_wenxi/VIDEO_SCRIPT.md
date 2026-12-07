# Video Recording Script — Luo Wenxi (`50106012`, Independent QA & Data Verification Lead)

- **Clip**: `09_LuoWenxi_S12.mp4` · **Slide 12** · `07:05–07:55` (`50 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `09_LuoWenxi_S12.mp4` (`07:05–07:55`)

### Slide 12 (`07:05–07:55`) — MMLU Evaluation & Independent QA
> *(Pause 1 s -> Slide 12)*
> "As independent QA verifier joining in Cycle 3, I audited all 12 headerless MMLU CSV benchmarks — reconciling 4,457 total stored items versus 1,991 evaluated questions under `head(200)`. Comparing graph-augmented prompting against an identical no-graph LLM baseline lifted micro accuracy by +0.50 percentage points and macro by +0.60 pp across 7 improved subjects, led by Professional Law (+2.50 pp) and Computer Science (+2.00 pp), while exposing -1.32 pp noise distraction in High School Physics — justifying keeping live diagnosis deterministic. Over to Yusai to start our live demonstration."
> *(Pause 1 s before stopping recording)*

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.
