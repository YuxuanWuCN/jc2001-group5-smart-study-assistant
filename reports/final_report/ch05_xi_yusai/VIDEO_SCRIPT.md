# Video Recording Script — Xi Yusai (`50105989`, UI/UX Lead)

- **Clip**: `10_XiYusai_Demo1_S13-14.mp4` · **Slides 13–14 + Live Browser Demo 1** · `07:55–09:45` (`1 min 50 sec`)
- **Mode**: Webcam PiP (top-right) + Slides 13–14 (15 s) then Chrome/Edge `110%` zoom (`http://127.0.0.1:8000`)

---

## Clip — `10_XiYusai_Demo1_S13-14.mp4` (`07:55–09:45`)

**ON SCREEN:**
1. Show Slide 13 briefly (3 s) -> Slide 14 (12 s), then cut to `http://127.0.0.1:8000` in Chrome/Edge (`110%` zoom).
2. Toggle Dark/Light theme and EN/ZH language cleanly -> click **Enter Practice**.
3. Switch subjects rapidly (demonstrating smooth `AbortController` cancellation).
4. Select `[LAW]` (`law_1`) -> click Option `A` -> show red Option `A`, green Option `B`, intact stem, and the 5-layer Trap Drawer -> click **Summon Socratic Tutor** / inspect `view-graph`.

**SAY (EN):**
> *(Pause 1 s -> Slides 13–14, then browser)*
> "Welcome to Part 3, our live demonstration of the delivered PoC running locally on `127.0.0.1:8000`. Starting on the English-default landing portal, learners can switch Dark and Light themes or toggle English and Chinese instantly using our zero-build dictionary.
> Entering Practice, rapid switching across subjects stays flicker-free thanks to `AbortController`. Selecting Law item `law_1` and choosing distractor Option A opens the five-layer Trap Drawer in milliseconds completely offline — keeping the stem visible, naming the exclusion-vs-limitation confusion, and linking straight into the Socratic Tutor and Knowledge Graph. Jiang Hao will demonstrate bounded retrieval next."
> *(Pause 1 s before stopping recording)*

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.
