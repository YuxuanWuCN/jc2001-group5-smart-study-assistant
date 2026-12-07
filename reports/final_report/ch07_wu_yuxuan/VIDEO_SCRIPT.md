# Video Recording Script — Wu Yuxuan (`50106070`, PM & Group Lead)

- **Clip A**: `01_WuYuxuan_Open.mp4` · **Slides 1–2** · `00:00–00:45` (`45 sec`)
- **Clip B**: `13_WuYuxuan_Close_S16-21.mp4` · **Slides 16–21** · `12:45–14:45` (`2 min 00 sec`)
- **Mode**: Webcam PiP (top-right) + Full-screen PPT Slideshow

---

## Clip A — `01_WuYuxuan_Open.mp4` (`00:00–00:45` | Slides 1–2)

### Slide 1 (`00:00–00:35`) — Cover & Core Claim
> *(Pause 1 s after starting recording)*
> "Hello Dr. Mumtaz and examiners. We are Group 5. When I practise quiz questions before exams, I often pick a wrong option, check the key, and then forget why it was wrong a few days later. Online AI chatbots do not really fix this — they often give away the answer too fast or make up facts.
> So we built **StudyGraph** — a local study app that explains *why* a wrong answer is wrong. Running on one local server, it gives instant, pre-checked explanations for 17 questions and 51 wrong options, saves your courses and practice history in a local SQLite database so you do not repeat the same mistakes, and passes all 777 offline tests with zero errors."

### Slide 2 (`00:35–00:45`) — Part 01 Divider
> *(Advance to Slide 2)*
> "Today we will cover four parts: our goal, how we built it, a live demo, and our next steps. First, Yongtong will introduce the problem."
> *(Pause 1 s before stopping recording)*

---

## Clip B — `13_WuYuxuan_Close_S16-21.mp4` (`12:45–14:45` | Slides 16–21)

### Slide 16–17 (`12:45–13:30`) — Part 04 Divider & Key Outcomes
> *(Pause 1 s -> start on Slide 16, advance right away to Slide 17)*
> "To sum up what you just saw in our live demo, StudyGraph gives students two clear ways to study offline: understanding every wrong option across 51 built-in traps, and turning their own slides into saved study plans with per-account progress — backed by 777 passing tests and an MMLU benchmark of 1,991 questions.
> For example, when our own team tried StudyGraph for revision, instead of forgetting why we missed a question a few days later, the trap drawer showed the exact rule we mixed up and saved our weak spots locally. And uploading our own lecture slides gave us a clear offline study outline we could pause and resume anytime, without sending private notes to public servers."

### Slide 18 (`13:30–14:05`) — Candid Limitations (Local FastAPI & Cloud Tokens)
> *(Advance to Slide 18)*
> "We are also honest about three clear limits. First, writing good wrong-option traps still takes human effort.
> Second, as Dr. Mumtaz rightly noted during supervision, our local FastAPI backend keeps chat history and notes safely on the student's laptop, **but** calling a cloud AI means re-sending document text each time, which uses more tokens. Also, our five-axis radar chart and strict exam mode are still pending.
> Third, when our own team tested StudyGraph like students — even on offline Wi-Fi — we caught and fixed real bugs like blocked chart scripts and mixed languages. Still, our own team experience is not a formal study, so software tests alone cannot prove real exam gains without a student trial."

### Slide 19 (`14:05–14:25`) — Future Evolution Roadmap
> *(Advance to Slide 19)*
> "So our next steps are clear:
> Step one: add local summaries and prompt caching to cut token costs, finish the five-axis radar chart, and speed up first page load.
> Step two: filter noisy graph links in Physics, move to PostgreSQL for larger classes, and add more subjects.
> Step three: run a real classroom study with ethics approval."

### Slide 20–21 (`14:25–14:45`) — Team Contributions & Closing
> *(Advance to Slide 20, hold 6 s, then advance to Slide 21)*
> "Here is the equal contribution table for all 11 members of Group 5.
> *(Advance to Slide 21)* Our code, 12-page User Manual, and 58-page report body all match cleanly. Thank you for listening."
> *(Pause 1 s before stopping recording)*

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.
