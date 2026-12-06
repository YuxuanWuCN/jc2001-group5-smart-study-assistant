# StudyGraph (JC2001 Group 5) — 15 页 PPT 逐页文稿大纲

- **对应 PPTX 底稿**：`reports/StudyGraph_JC2001_Group5_Presentation.pptx`（15 页，16:9，全英文展示，可直接二次排版）
- **配图与口播素材索引**：
  - 全套 16 张高清矢量图与 3 张最新实机运行截图（`fig_5_5_ui_practice_trap.png`、`fig_5_6_ui_workspace.png`、`fig_5_7_ui_learning_status.png`）统一存放在 `reports/figures/`（高清 PNG 渲染版位于 `reports/final_report/figures_png/`）
  - 11 人全员分镜英语口播稿总表：`reports/StudyGraph_JC2001_Group5_Video_Script.md`（各人目录亦有独立 `VIDEO_SCRIPT.md`）
- **官方结构对齐**：Introduction（P1–3） -> Project Approach & Key Outcomes（P4–10） -> Main Demonstration（P11–12） -> Conclusions & Future Work（P13–15）
- **核心统一口径**：`48` OpenAPI paths / `50` HTTP ops · `8` SQLite tables · `17` 题 / `68` 选项 / `51` traps · `777` 项全离线测试通过（`660 pytest` + `117 Node`）· `n = 1,991` MMLU 评测（`+0.50 pp` micro / `+0.60 pp` macro / `-1.32 pp` Physics）· `R05 Met` / `R04 & R10 Partial` · 技术报告 `58` 页正文（总 `73` 页）· 用户手册 `12` 页

---

## 第一部分：Introduction（P1–P3）

### Slide 1 · 封面与项目总览（Wu Yuxuan · `00:00–00:50`）
- **页面定位**：项目名、团队归属与四大核心量化名片
- **页面核心文案**：
  - 主标题：`StudyGraph — An Offline-Capable Option-Level Misconception Diagnostic and Adaptive Revision System`
  - 副信息：`University of Aberdeen & SCNU · JC2001 Software Engineering (2026–2027) · Group 5 (11 Members, BSc BMIS)`
  - 一句话价值：用零外网、零 API Key 的确定性 $O(1)$ 选项级错因诊断 + 本地工作区，替代“只判对错”或“直接剧透/幻觉”的传统方案。
  - 底部 4 张 KPI 卡片：`17 / 51`（精选题目/错因陷阱）、`48 / 50`（REST 路径/HTTP 操作，7 路由）、`8 Tables`（SQLite 工作区与 `learning_attempts`）、`777 Pass`（`660 pytest + 117 Node` 全离线零失败）。
- **视觉元素**：深海蓝封面背景 + 4 张指标卡片。

### Slide 2 · 痛点与价值主张（Lin Yongtong · `00:50–01:25`）
- **页面定位**：为什么传统刷题与通用大模型都解决不了“诊断盲区”
- **页面核心文案**：
  - 主标题：`Binary Grading Leaves Conceptual Misconceptions Intact`
  - 左上案例（`law_1`）：选错 A 项混淆了“3 年诉讼时效”与民法典第 152 条“1 年除斥期间”；只给 `Incorrect - Answer is B` 无法纠正认知偏差。
  - 左下痛点（通用 AI 聊天机器人两大风险）：`Answer Spoiling`（直接剧透答案）与 `Plausible Hallucination`（编造法条/规律且依赖付费联网）。
- **视觉元素**：右侧嵌入 `Figure 1.1`（Value Proposition Canvas，对齐 Persona A/B）。

### Slide 3 · 竞品空白与五大目标（Lin Yongtong · `01:25–01:55`）
- **页面定位**：说明 StudyGraph 在市场中的唯一象限与 5 个可度量目标
- **页面核心文案**：
  - 主标题：`Deterministic Option Attribution Paired with Offline Reliability`
  - 右侧 5 个项目目标摘要：
    1. `Option-Level Attribution`：`< 5 ms` O(1) 精准定位 `TrapDetail`
    2. `Non-Spoiling Context`：题干常驻 + 苏格拉底启发隔离
    3. `Offline-First Workspace`：`:8000` 单端口 + 8 表 SQLite + 本地静态资源
    4. `GraphRAG & Scope Honesty`：MMLU 实证 + `/retrieval.html` 越界拒答
    5. `Rigour & Telemetry Truth`：777 项自动化验证 + `learning_attempts` 真实入库
- **视觉元素**：左侧嵌入 `Figure 1.2`（竞品象限图：Anki 离线无诊断 vs 云端 AI 联网不可控）。

---

## 第二部分：Project Approach & Key Outcomes（P4–P10）

### Slide 4 · 需求工程与诚实范围（Zhang Zijian · `01:55–02:45`）
- **页面定位**：MoSCoW 优先级裁剪与诚实非功能指标披露
- **页面核心文案**：
  - 主标题：`Lean MoSCoW Scoping Across R01–R18 and Candid NFR Audit`
  - 需求统计：`10 Must · 4 Should · 0 Could · 4 Won't Have`（R01–R14 基线 + R15–R18 Cycle 4 扩展）
  - 两个诚实状态更新：
    - `R05 -> MET`：`#view-report` 已真实写入并按账号读取 SQLite `learning_attempts`
    - `R04 & R10 -> PARTIAL`：每日练习趋势真实可用，5 维雷达图权重待校准；AI 辅助解析保留边界说明
  - NFR 实测披露：`NFR-P2` 冷启动首屏 `~392 ms`（因离线打包 ECharts/KaTeX/jsMind）；`NFR-M2` 全量验证 `~149 s`（真实 SQLite + PBKDF2 校验）。
- **视觉元素**：`Figure 2.1`（MoSCoW 与 4 项明确不做的 `Won't Have`）。

### Slide 5 · 用例建模与防竞态状态机（Xie Weixin · `02:45–03:45`）
- **页面定位**：UML 2.5 用例边界 + 解决 Cycle 2 异步覆盖 Bug 的客户端状态机
- **页面核心文案**：
  - 主标题：`Twelve UML 2.5 Use Cases and Race-Safe Diagnostic Lifecycle`
  - 左图说明：`5` 类参与者、`12` 个用例，严格区分 `«include»`（必选 `UC-01` 陷阱诊断、`UC-04` 子图浏览）与 `«extend»`（可选 `UC-03` 苏格拉底辅导、`UC-09` OpenMAIC 规划）。
  - 右图说明：浏览器 `AbortController` + 单调递增 `reqSeq` 序号，快速切题时自动作废滞后的旧 HTTP 响应，防止 Q1 覆盖 Q2 抽屉。
- **视觉元素**：`Figure 3.1`（UML 用例图）+ `Figure 3.2`（事件驱动状态机）。

### Slide 6 · 四层单体架构（Wang Sijian · `03:45–04:20`）
- **页面定位**：Kruchten `4+1` 视图与 `127.0.0.1:8000` 单源四层架构
- **页面核心文案**：
  - 主标题：`Single-Origin Four-Layer Modular Monolith on 127.0.0.1:8000`
  - 右侧四层拆解：
    - `Layer 1 · Presentation (frontend/)`：零构建 ES6+ SPA、EN 默认 `SiteI18n`、Dark/Light 主题、本地 `vendor/`
    - `Layer 2 · HTTP Routers (routers/)`：`7` 个路由模块、`48` 路径 / `50` 操作、Bearer 鉴权与标准 `4xx` 响应
    - `Layer 3 · Domain Services (services/)`：`DiagnosticService`、`2N+1` 导学调度、`learning_records`（无 Socket 纯单测）
    - `Layer 4 · Persistence (data/ & .local/)`：只读 JSON 题库与 `8` 表 SQLite
- **视觉元素**：左侧嵌入 `Figure 4.2`（四层架构图）。

### Slide 7 · 领域边界与关键架构决策（Wang Sijian · `04:20–04:55`）
- **页面定位**：只读题库模型与可变个人工作区的解耦 + 核心 ADR
- **页面核心文案**：
  - 主标题：`CamelModel Contracts & Five Defining ADRs Guided by Evidence`
  - 关键 ADR 摘要：零构建 ES 模块（防前端工具链漂移）、`CamelModel` 自动大小写转换、SQLite WAL 模式 + `2N+1` 单事务提交。
  - COTS 复用风控：`frontend/vendor/` 切断外网依赖；Docling 隔离与 `worker_env` 白名单防止环境变量泄露。
- **视觉元素**：`Figure 4.3`（领域类图）。

### Slide 8 · 确定性陷阱诊断引擎与 CLI 校验门禁（Dong Siqin · `04:55–05:45`）
- **页面定位**：5 层渐进式 Trap Drawer 与 Cycle 4 题库校验脚本
- **页面核心文案**：
  - 主标题：`17 Curated Items, 51 Audited Traps & Validated Authoring Packs`
  - 引擎特性：`17` 题（9 学科、`68` 选项、`51` 陷阱），`< 4 ms` 本地查表；未知 ID 安全降级，零 HTTP 500。
  - 5 层抽屉结构：1-2. 错误标签与机制对比 -> 3. 前置概念锚点（跳转 `#view-graph`）-> 4. 防御规则 -> 5. 本地知识子图（题干全程可见）。
  - Cycle 4 CLI 门禁：`validate_question_pack.py` 在入库前拦截缺失陷阱字段或非法学科代码（已修 `C4-01`/`C4-02`）。

### Slide 9 · 个人工作区持久化与有界检索门控（Liang Zixuan & Jiang Hao · `05:45–06:35`）
- **页面定位**：8 表 SQLite 个人工作区 + `/retrieval.html` 防幻觉拒答机制
- **页面核心文案**：
  - 左半（Liang Zixuan）：`35` 工作区接口 + `3` 报告接口，写入 `.local/workspace.sqlite3`（`8` 张表），支持 `<=12 MB` SHA-256 去重课件上传、`2N+1` 渐进导学与按账号隔离的 `learning_attempts`。
  - 右半（Jiang Hao）：`/retrieval.html` 基于 12 节点计组图谱（`<=2` 跳 BFS），对照 `/compare` 暴露词面误匹配，在 `/learn` 对 `"sales pipeline"` 等跨领域同形词返回 `out_of_scope` 拒答。
- **视觉元素**：`Figure 5.3`（8 表 ERD）。

### Slide 10 · 777 项离线验证、独立 QA 与 MMLU 实证（Yang Mingjie & Luo Wenxi · `06:35–07:55`）
- **页面定位**：测试金字塔结果、第 11 人独立审计口径与 MMLU 正反实证
- **页面核心文案**：
  - 顶部 3 大 KPI：`660` pytest（29 模块，`121.7 s`）+ `117` Node UI（6 套件，`27.6 s`）= `777 / 777` 全通过（0 失败 / 0 警告）。
  - MMLU 评测（`n = 1,991` / 总库 `4,457` 行）：Micro `+0.50 pp`（Macro `+0.60 pp`）；法学 `+2.50 pp`、计科 `+2.00 pp`、计量 `+1.75 pp`，同时诚实披露高中物理 `-1.32 pp` 噪声退化。
  - 独立 QA（Luo Wenxi）：跨团队核对 `4,457` vs `1,991` 口径、验证 `8` 表隔离与 12 组检索拒答用例。

---

## 第三部分：Main Proof-of-Concept Demonstration（P11–P12）

### Slide 11 · 实机演示总览与四段切换路标（`07:55–12:55` 切至浏览器实机录屏）
- **页面定位**：在切入实机录屏前给考官清晰展示 4 段演示路线图
- **页面核心文案**：
  - `01 · Portal, UI & Quiz`（Xi Yusai，`07:55–08:55`）：`127.0.0.1:8000` 门户 -> 暗亮/中英切换 -> 连续切题防竞态。
  - `02 · 5-Layer Trap Drawer`（Dong Siqin，`08:55–10:05`）：`law_1:A` 触发 5 层诊断抽屉 -> `cs_1:C` -> 跳转 `view-tutor` 与 `view-graph`。
  - `03 · Bounded Retrieval & /docs`（Jiang Hao，`10:05–11:25`）：`/retrieval.html` 演示 TLB 命中、`"sales pipeline"` 拒答、天体物理 `no_match`、OpenAPI `48/50` 文档。
  - `04 · Workspace & Account Isolation`（Liang Zixuan，`11:25–12:55`）：登录 `50106070` 看 `#view-report` 实时入库 -> 创建课程上传课件看 jsMind -> 切换 Account B 证明 `"No practice records yet"` 账号隔离。

### Slide 12 · 演示收口与代码模块映射（Xi Yusai · `12:55–13:15`）
- **页面定位**：实机录屏切回 PPT 后的 20 秒过渡总结页
- **页面核心文案**：
  - 主标题：`Deterministic Outputs Verified Live Across All Delivered Modules`
  - 3 点收口：零外网密钥本地诊断、跨领域同形词显式拒答、`#view-report` 与 SQLite 严格按登录账号隔离。
- **视觉元素**：`Figure 5.1`（代码包与目录结构图）。

---

## 第四部分：Conclusions & Future Work（P13–P15）

### Slide 13 · 目标达成总表与 11 人团队治理（Wu Yuxuan · `13:15–13:50`）
- **页面定位**：Objectives 1–5 闭环验收表 + 第 7.2 节团队治理说明
- **页面核心文案**：
  - 左侧 5 行总表：`O1–O5` 全部标记 `Achieved`（O5 标注 `R04 Partial`），每项对应具体测试文件与指标。
  - 右侧治理卡片：Cycle 3 扩编至 11 人（新增独立 QA Luo Wenxi `50106012`）、诚实说明 Cycle 1–2 共用工作站提交与 Cycle 3–4 PR 规范、密钥/缓存清理（`e9ae9b0`, `6cf2686`）、Appendix A 全员 `0%` 等权重签名。

### Slide 14 · 四项明确局限性与边界声明（Wu Yuxuan · `13:50–14:15`）
- **页面定位**：坦诚交代软件工程边界，体现严谨学术态度
- **页面核心文案**：
  - `01 · Expert Authoring Bottleneck`：高质量零幻觉依赖专家人工撰写陷阱与子图。
  - `02 · Client Answer Flags for Offline Mode`：为支持离线容错，`/api/quiz` 下发了 `is_correct`；正式监考场景需切换纯服务端判分。
  - `03 · No Clinical Efficacy Claim Yet`：`777` 项测试与 `1,991` 题基准证明软件鲁棒性与单轮上下文精度，不替代课堂对照实验（RCT）。
  - `04 · Single-Writer SQLite & Cold Load`：单机课堂适用，多班并发需迁 PostgreSQL；离线包体带来 `~392 ms` 冷启动折中。

### Slide 15 · 三阶段演进路线与复现指南（Wu Yuxuan · `14:15–14:35`）
- **页面定位**：Lehman 定律指导下的后续演进 + 3 行命令一键复现 + 致谢收尾
- **页面核心文案**：
  - 左侧：`Figure 7.1`（Phase 1 性能/R04 雷达图修复 -> Phase 2 BM25 相关性过滤防物理负迁移 -> Phase 3 伦理审批课堂实验）。
  - 右侧复现命令框：`python backend/run.py` / `python -m pytest -q` / `node --test tests/frontend_*.test.cjs`；列明伴随交付物（58 页正文报告 / 总 73 页 + 12 页用户手册 + PoC 源码）。
  - 致谢卡片：`Thank You for Watching · JC2001 Group 5 (11 Members) · Supervised by Dr. Shahzad Mumtaz`。
