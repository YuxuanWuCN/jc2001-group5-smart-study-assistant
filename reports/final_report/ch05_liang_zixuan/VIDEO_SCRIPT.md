# Video Recording Script — Liang Zixuan (`50106037`, Deployment & Docs Lead)

- **Clip A**: `07_LiangZixuan_S10.mp4` · **Slide 10** · `05:35–06:20` (`45 sec`)
- **Clip B**: `12_LiangZixuan_Demo3_S15.mp4` · **Slide 15 + Live Browser Demo 3** · `11:05–12:45` (`1 min 40 sec`)
- **Mode**: Clip A = PiP + PPT Slide 10 · Clip B = PiP + Slide 15 (10 s) then Chrome/Edge `110%` zoom (`http://127.0.0.1:8000`)

---

## Clip A — `07_LiangZixuan_S10.mp4` (`05:35–06:20` | Slide 10)

### Slide 10 (`05:35–06:20`) — Personal Course Material Flow
> *(Pause 1 s -> Slide 10)*
> "Beyond built-in questions, StudyGraph lets learners upload up to 12-megabyte PDF, PPTX, DOCX, or Markdown slides into an 8-table `.local` SQLite workspace with SHA-256 deduplication and broken-math quarantine. Across five stages, the system extracts topics, builds a prerequisite outline, schedules `2N+1` progressive guides over an allowlisted OpenMAIC Node IPC bridge, and persists study progress and per-account `learning_attempts` so students resume right where they stopped. Mingjie will now present our test results."
> *(Pause 1 s before stopping recording)*

---

## Clip B — `12_LiangZixuan_Demo3_S15.mp4` (`11:05–12:45` | Slide 15 + Live Browser)

**PRE-CHECK:** Start `python backend/run.py` on a clean `.local/workspace.sqlite3` (0 rows). Have a small sample `.md` or `.pdf` file ready to upload.

1. **Intro (`11:05–11:15`, Slide 15)**: Brief overview of the 3 workspace demo steps.
2. **Screen Capture (`11:15–12:45`, Chrome/Edge `110%`)**:
   - Register/sign in personal Account A -> click **04 Learning Status** (`#view-report`) to show live SQLite `learning_attempts`.
   - Click `+ Add course` (`#view-personal`), create a course, upload sample `.md`/`.pdf`, open **Study outline** / `Materials`.
   - Sign out -> register Account B -> open **04 Learning Status** to prove Account B shows `"No practice records yet"` (strict multi-account isolation).

**SAY (EN):**
> *(Start 10 s on Slide 15, then cut to live browser)*
> "Now let's test personal workspaces and multi-account isolation live on Slide 15's workflow. First, signed into Account A, opening **Learning Status** (`#view-report`) displays real attempts and daily trends straight from SQLite `learning_attempts`.
> In the Personal Course Workspace, I create a private course, upload a sample lecture note with instant text extraction and outline navigation, and verify source preview controls.
> Finally, signing out and creating a second Account B opens an empty **Learning Status** dashboard — 'No practice records yet' — proving strict per-account SQLite isolation on one localhost machine. Back to Yuxuan for conclusions."
> *(Pause 1 s before stopping recording)*

---

## Dorm Recording Rules (Read Before Pressing Record)

1. **Camera On (Mandatory)**: Open OBS, PowerPoint *Record*, or a solo Tencent Meeting recording with your webcam PiP pinned in the **top-right corner** (never cover slide titles or bottom-right page numbers). Sit facing a lamp so your face is clearly lit.
2. **Video Spec**: **1920x1080 (1080p), 30 fps, landscape `.mp4`**. Present the latest `xin/master` deck (`reports/StudyGraph_JC2001_Group5_Presentation.pptx`) in full-screen slideshow mode; for Live Demos, use Chrome/Edge at **110% zoom** with bookmarks bar hidden.
3. **Audio & Splicing Buffer**: Use an earphone/headset mic in a quiet dorm, **pause 1 full second before speaking and 1 full second after finishing** so clips stitch cleanly without cutting off words.
4. **Clip Filename**: Name your exported file with the exact clip ID (`01_WuYuxuan_Open.mp4` ... `13_WuYuxuan_Close_S16-21.mp4`) and send it to Wu Yuxuan for stitching (`14:30` total target, strictly `<= 15:00`).
5. **Exact Cycle 4 Numbers (Do Not Improvise)**: `48` OpenAPI paths / `50` HTTP ops (`7` routers) · `8` SQLite tables (including `learning_attempts`) · `17` curated items (`68` options, `51` traps, `< 4 ms`) · `777` offline checks (`660` pytest + `117` Node, `0` warnings) · `n = 1,991` / `4,457` MMLU (`+0.50 pp` micro, `+0.60 pp` macro, `-1.32 pp` Physics) · `R05` Met / `R04 & R10` Partial · Report `58` body / `73` total pp. · User Manual `12` pp.
