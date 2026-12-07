# Video Recording Script — Xie Weixin (`50106034`, QA & Report Lead)

- **Clip**: `04_XieWeixin_S07.mp4` · **Slide 7** · `02:45–03:45` (`1 min 00 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip — `04_XieWeixin_S07.mp4` (`02:45–03:45`)

### Slide 7 (`02:45–03:45`) — Use Cases & Race-Safe State Machine
> *(Pause 1 s -> Slide 7)*
> "Figure 3.1 on the left defines what students can do across UML 2.5 use cases: practising a question mandatorily triggers `«include»` option-level diagnosis, whereas exploring prerequisites and summoning guiding prompts conditionally `«extend»` after feedback.
> On the right, our state machine solved a real Cycle 2 concurrency race where rapid clicks let a slow Question 1 HTTP reply overwrite Question 2's drawer. Arming a browser `AbortController` and monotonic `reqSeq` guard discards stale verdicts cleanly before saving attempts. Sijian will now present the system architecture."
> *(Pause 1 s before stopping recording)*

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.
