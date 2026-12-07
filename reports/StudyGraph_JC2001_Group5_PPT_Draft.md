# StudyGraph (JC2001 Group 5) — 21 页 PPT 结构总览（蓝白精修终版）

- **对应 PPTX**：`reports/StudyGraph_JC2001_Group5_Presentation.pptx`（21 页，16:9，保留谢唯信/林咏彤蓝白原版设计并对齐 Cycle 4 终稿数据）
- **11 人分镜与逐字稿**：`reports/StudyGraph_JC2001_Group5_Video_Script.md`（13 个独立片段 `01_`–`13_`，总计 `14:30` <= `15:00`）
- **核心统一口径**：`48` OpenAPI paths / `50` HTTP ops · `8` SQLite tables · `17` 题 / `51` traps · `777` 全离线通过（`660` pytest + `117` Node，`0` 失败/`0` 警告）· `n = 1,991 / 4,457` MMLU（micro `+0.50 pp`，macro `+0.60 pp`，Physics `-1.32 pp`）· `R05 Met` / `R04 & R10 Partial` · 技术报告 `58` 正文 / `73` 总页 · 用户手册 `12` 页

| 页码 | 所属板块 | 页面主题 | 对应主讲人 |
| :-: | :--- | :--- | :--- |
| `P01` | 封面 | **StudyGraph** — Option-Level Misconception Diagnostic System | Wu Yuxuan |
| `P02` | Part 01 过渡 | Project Introduction | Wu Yuxuan |
| `P03` | Introduction | Helping Students Understand Their Mistakes + **Fig. 1.1** | Lin Yongtong |
| `P04` | Introduction | Choosing What StudyGraph Should Help With + **Fig. 1.2** + 五大目标 | Lin Yongtong |
| `P05` | Part 02 过渡 | Project Approach and Key Outcomes | Zhang Zijian |
| `P06` | Approach | Developing the System in Four Cycles (`Cycles 1–4`) | Zhang Zijian |
| `P07` | Design | Turning Requirements into a Practice Workflow（UML 用例 + 状态机） | Xie Weixin |
| `P08` | Architecture | Four-Layer Monolith（`48/50` ops + `8` SQLite 表）与架构权衡 | Wang Sijian |
| `P09` | Implementation | Explaining Why a Student's Answer Is Wrong（O(1) 51 Traps + 五层抽屉实拍） | Dong Siqin |
| `P10` | Implementation | Helping Students Learn from Their Own Materials（`2N+1` 5 步学习流） | Liang Zixuan |
| `P11` | Verification | Testing Behaviour（**660 Python + 117 Node = 777 全绿进度条**） | Yang Mingjie |
| `P12` | Evaluation | MMLU Graph-Augmented LLM vs Baseline（`n = 1,991 / 4,457` 柱状图） | Luo Wenxi |
| `P13` | Part 03 过渡 | Main Demonstration | Xi Yusai |
| `P14` | Demo 1 Preview | Practice & Feedback Preview（嵌入实机图 `fig_5_5` + `/retrieval.html` 要点） | Xi Yusai & Jiang Hao |
| `P15` | Demo 2 Preview | Course Materials & Isolation Preview（双实机图 `fig_5_6` + `fig_5_7`） | Liang Zixuan |
| `P16` | Part 04 过渡 | Conclusions & Future Work | Wu Yuxuan |
| `P17` | Conclusions | What Students Can Now Do（两条主线 + `777` / `8` 表 / `1,991` 证据带） | Wu Yuxuan |
| `P18` | Limitations | What Still Needs Work（本地 FastAPI 隐私 vs 云端 Token 成本、`R04` 雷达图与监考边界） | Wu Yuxuan |
| `P19` | Future Work | Three-Phase Roadmap（Phase 1 本地摘要+缓存降 Token、雷达与 `<100 ms` -> Phase 2 BM25/PG -> Phase 3 RCT） | Wu Yuxuan |
| `P20` | Team Governance | Who Contributed to StudyGraph（11 人均等 `0% deviation` 与 Table A.1 分工） | Wu Yuxuan |
| `P21` | Closing | Thank You for Listening | Wu Yuxuan |
