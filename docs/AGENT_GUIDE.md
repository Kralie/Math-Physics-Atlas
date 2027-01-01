# Agent 与陪学接口使用指南（Agent-Native Tutoring & Template Guide，`v3.0.0-rc.1`）

> **设计目标**：让 **Math-Physics Atlas (`v3.0.0-rc.1`)** 既是一套面向高中过渡到研究生阶段的离线阅读与交互实验公开非商业教材（`dist/index.html`，`PolyForm-Noncommercial-1.0.0` + `CC-BY-NC-SA-4.0`，非 OSI 开源，内嵌 38 张保留原始 PD/CC0/CC BY 许可的 Wikimedia Commons 配图与 13 张原创 SVG 示意图），也是一套**开箱即用、零外部依赖、默认防剧透、支持四支柱主干与自适应降载脚手架**的 AI Agent 陪学知识库与**可跨学科复用的四层教学模板**（[`template_manifest.json`](../template_manifest.json) + [`docs/TEMPLATE_ARCHITECTURE.md`](TEMPLATE_ARCHITECTURE.md)）。

---

## 1. 为什么采用四层 Agent 接口与四层模板契约？

围绕真实智能辅导系统（ITS）与学习科学中的“**认知减负外循环**（四支柱知识主干 + 原子级最小充分先修集 MSMS 个性化路线 + Just-in-Time 桥接短课）”与“**反厌学探究内循环**（好奇火花高可知性入口 + 三层渐进深度 + POE 预测-操作-观察-解释 + UCO `l0`–`l4` 认知支架 + 情绪降载协议）”双环结构，本仓库在不破坏任何人类网页离线体验的前提下，提供四种互补且**共享同一零依赖核心引擎（[`scripts/atlas_core.py`](../scripts/atlas_core.py)）**的接入方式：

| 接入方式 | 入口文件 | 适用场景 | 运行依赖 |
| :--- | :--- | :--- | :--- |
| **1. 机器可读静态索引与模板清单** | [`template_manifest.json`](../template_manifest.json)、[`dist/llms.txt`](../dist/llms.txt)、[`dist/agent_catalog.json`](../dist/agent_catalog.json)、[`schemas/`](../schemas/) | 任何支持文件读取或 RAG 检索的 Agent / 跨学科复用脚手架（严格无剧透） | 无（纯 JSON / TXT） |
| **2. 结构化 CLI（20 个子命令）** | [`scripts/atlas_cli.py`](../scripts/atlas_cli.py) | 终端编码 Agent（Claude Code、Codex、Gemini CLI、自定义 Python Agent） | 仅 Python 3.9+ 标准库 |
| **3. 零依赖 MCP Stdio 服务（20 工具 / 29 静态资源 / 5 Prompt）** | [`scripts/atlas_mcp.py`](../scripts/atlas_mcp.py) | 原生支持 Model Context Protocol（JSON-RPC 2.0 stdio）的桌面或 IDE Agent | 仅 Python 3.9+ 标准库（无需 `pip install mcp`） |
| **4. 便携式 Agent Skill** | [`skills/math-physics-tutor/SKILL.md`](../skills/math-physics-tutor/SKILL.md) | 直接复制到支持 `SKILL.md` 规范的 Agent 技能目录，约定好奇驱动的苏格拉底陪学行为 | 纯 Markdown |

> **内部数据隔离说明**：[`data/atlas_content.json`](../data/atlas_content.json)（含 44 题标准答案 `answerIndex`）、[`data/bridge_courses.json`](../data/bridge_courses.json)（含 6 门桥接短课 `selfCheckQuiz` 的 `answerIndex`）、[`data/lesson_guides.json`](../data/lesson_guides.json)（含 16 个单元 `poeLab` 的 `predictAnswerIndex` / `checkAnswerIndex`）、[`data/tutor_hints.json`](../data/tutor_hints.json)（仅含 3 个错项键，补集即可反推正确项）、[`data/curriculum_architecture.json`](../data/curriculum_architecture.json)（含 `textbookBlindSpot` 实测后揭示结论）与 [`textbook/08_分层题库与全解解析.md`](../textbook/08_分层题库与全解解析.md) 的「三、全解解析附录」属于**引擎内部数据源 / 人类自学归档**。陪学 Agent 在教学会话中**禁止直接读取这些原始文件**，必须通过 CLI 或 MCP 接口按需检索，由引擎在协议层强制执行防剧透隔离。

### 学习科学与教学设计依据（Pedagogical Rationale）

本项目的 `v3.0` 架构升级对齐以下公开学习科学与教育计算研究：

- **认知负荷理论与组块主干化（CLT & Schema Chunking）**：将 `22` 单元 / `54` 细粒度节点折叠为 `4` 个符合工作记忆容量的**知识主干支柱（`PL1`–`PL4`）**，将 `5` 个深度分支移入可选进阶抽屉，并将 `149` 条边中的 `51` 条传递捷径边默认折叠，显著降低外在碎片化负荷而不删除任何底层严谨推导（Sweller, 2023; van Nooijen et al., 2024; Schreiber, Andaloussi & Weber, 2024）。
- **原子级最小充分先修集（MSMS）与按需桥接（JIT）**：`personalize_route` 在 `54` 节点有向无环图上按目标与时间预算动态计算最小充分先修集，并仅对直接依赖缺口按需注入高中桥接短课（`B01`–`B06`），避免在未建立动机前强塞 90 分钟前置课表（Zeng, Liu & Zhen, 2025; Tang et al., 2025）。
- **好奇心驱动与自我决定理论（IAMEC & SDT）**：拒绝廉价积分/连胜打卡，以 `16` 个高可知性「3 分钟好奇火花（`get_curiosity_sparks`）」激发认知好奇心，并以三层渐进深度（`Spark -> Rigor -> Horizon`）与无羞耻按需桥接保护学习者自主感与胜任感（Erdemli, Audrin & Sander, 2025; Recht & Yeung, 2026; Evans et al., 2024）。
- **五阶 UCO 认知脚手架与情绪降载（Affective De-escalation）**：单一冷冰冰的苏格拉底反问容易加剧受挫感；`adaptive_scaffold` 实现 `l0`（元认知）到 `l4`（同单元平行类比例题，严禁泄露目标题答案）五级连续脚手架，并在检测到 `stuck` / `frustrated` 时主动触发降载与情绪支持（Wei et al., 2025; Degen & Asanov, 2025）。

---

## 2. 防剧透与学术诚信硬约束（Anti-Spoiler Contract）

> **核心原则：陪学不代学（Tutor, Never Solve for the Learner）。**

1. `dist/agent_catalog.json`、`catalog`、`backbone`、`route`、`sparks`、`search`、`quizzes` 与默认 `quiz` / `get_quiz_item` **严格不包含 `answerIndex`、`answer_letter`、`explanation` 或实测后 `textbookBlindSpot` 数值剧透**。
2. `lesson` / `get_concept_lesson` 默认剥离 `poeLab` 答案、`explainSynthesis` 与 `presets[].hint`；传入 `--strict-predict-first` / `strict_predict_first=true` 时进一步隐藏实验前数值剧透（如 `M06` 的 `8.95%` / `0.1790` / `17.90%`）、暂缓返回实测后 `textbook_blind_spot` 并将 `real_world_lens` 机制折叠为无剧透领域预告，直到学习者完成预测解锁。
3. `scaffold` / `adaptive_scaffold` 在全部五级（`l0`–`l4`）均强制 `answer_revealed: false`，且若同时传入 `--unit` 与 `--quiz` 会校验归属一致性（错配返回 `UNIT_QUIZ_MISMATCH`）；即使在最高支持级别 `l4`，引擎也会过滤与目标题存在数值/词组重叠的例题，必要时生成零剧透**平行类比例题（worked analog）**而非泄露目标题答案。
4. `bridge` / `atlas_get_bridge` 默认剥离 `selfCheckQuiz` 答案与解析；`chapter 08` 与 `chapter B01`–`B06` 默认自动删节答案附录与 `<details>` 解析块（需同时传入 `include_solutions=true` 与 `learner_attempted=true` 方可解锁）。
5. `hint` / `get_socratic_hint` 严格保持非预言机模式，绝不借错误/正确反馈泄露正确字母；`check` / `evaluate_learner_attempt` 在判错时仅当 `attempt >= 3` 且显式指定 `--reveal-on-wrong` 时才解锁全解。

---

## 3. 方式一：命令行 CLI 开箱示例（20 个子命令）

在仓库根目录（`Math-Physics-Atlas/`）直接执行，默认输出结构化 JSON（`--format md`、`--compact`、`--repo-root` 置于子命令前后均可识别）：

```bash
# 1) 查看 4 大知识支柱主干（11 主干 / 5 可选进阶分支 / 6 JIT 桥接 / 3 级语义缩放）
python3 scripts/atlas_cli.py backbone --format md
python3 scripts/atlas_cli.py backbone --pillar PL2 --include-atoms

# 2) 按背景、模式与时间预算生成低负荷个性化路线（MSMS + 按需 JIT 桥接）
python3 scripts/atlas_cli.py route --goal M06 --background high_school --mode 2h_sprint --budget 90
python3 scripts/atlas_cli.py route --pillar PL4 --mode 15m_spark --budget 30 --format md

# 3) 获取无剧透「3 分钟好奇火花」高可知性入口
python3 scripts/atlas_cli.py sparks --featured --limit 4
python3 scripts/atlas_cli.py sparks --pillar PL2

# 4) UCO l0-l4 自适应脚手架 + 受挫情绪降载 + 无剧透平行类比例题（l4）
python3 scripts/atlas_cli.py scaffold --unit M06 --quiz Q16 --level l2 --state frustrated --choice B --attempt 2
python3 scripts/atlas_cli.py scaffold --unit M06 --quiz Q16 --level l4 --state stuck

# 5) 获取无剧透总目录、双语检索（支持 --domain bridge 命中 B01..B06）、桥接短课与核验配图
python3 scripts/atlas_cli.py catalog
python3 scripts/atlas_cli.py search "微积分" --domain bridge --limit 6
python3 scripts/atlas_cli.py bridges
python3 scripts/atlas_cli.py bridge B01
python3 scripts/atlas_cli.py media --unit M06

# 6) 严格先预测模式读取课程（自动隐藏 M06 实验前数值剧透与 post-lab blind spot）
python3 scripts/atlas_cli.py lesson M06 --section all --strict-predict-first

# 7) 经典先修 DAG、教材切片、历史路径、无剧透出题与判分闭环
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01
python3 scripts/atlas_cli.py chapter 06 --section "势垒" --max-chars 2500
python3 scripts/atlas_cli.py path P5
python3 scripts/atlas_cli.py plan M10-04 --mastered PR01,M01,M04 --max-minutes 90
python3 scripts/atlas_cli.py quiz Q30
python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1
python3 scripts/atlas_cli.py hint Q30 --tier 1 --choice B
python3 scripts/atlas_cli.py refs --module M11
```

---

## 4. 方式二：接入零依赖 MCP Stdio 服务器

[`scripts/atlas_mcp.py`](../scripts/atlas_mcp.py) 使用纯 Python 3.9+ 标准库实现完整的 MCP JSON-RPC 2.0 `stdio` 协议（同时兼容换行分隔 JSON 与 `Content-Length` 帧格式，并内置零依赖严格入参类型/枚举校验；`serverInfo.name` 自动由 `template_manifest.json` 驱动），在 `v3.0.0-rc.1` 中提供 **20 个只读工具**、**29 项静态资源**、**3 类动态 URI 模板**与 **5 个苏格拉底/降载 Prompt 模板**。

### 通用 MCP 客户端配置片段

```json
{
  "mcpServers": {
    "math-physics-atlas": {
      "command": "python3",
      "args": ["-B", "<REPO_DIR>/scripts/atlas_mcp.py"],
      "cwd": "<REPO_DIR>"
    }
  }
}
```

### MCP 暴露能力清单

- **Tools（20 个，全部标注 `readOnlyHint: true`，严格 JSON Schema 校验）**：
  - `v3.0` 主干、路线、好奇火花与自适应脚手架：`get_curriculum_backbone`、`personalize_route`、`get_curiosity_sparks`、`adaptive_scaffold`
  - 核心与图谱：`get_catalog`、`search_atlas`、`get_concept_node`、`get_prerequisites`、`get_concept_lesson`、`get_textbook_chapter`、`list_learning_paths`、`build_study_plan`
  - 题库、提示与参考：`list_quizzes`、`get_quiz_item`、`get_socratic_hint`、`evaluate_learner_attempt`、`get_references`
  - 桥接与视觉媒体：`atlas_list_bridges`、`atlas_get_bridge`、`atlas_list_media`
- **Static Resources（`resources/list`，共 29 项）**：
  `atlas://catalog`、`atlas://llms.txt`、`atlas://backbone`、`atlas://sparks`、`atlas://paths`、`atlas://bridges`、`atlas://media`，以及全部 22 个单元概览卡片（`B01`–`B06`、`PR01`–`PR04`、`M01`–`M12`）。
- **Resource Templates（`resources/templates/list`，3 类）**：
  `atlas://nodes/{node_id}`、`atlas://lessons/{unit_id}`、`atlas://chapters/{chapter_id}`。
- **Prompts（5 个）**：
  `socratic_tutor_session`、`diagnose_and_remediate`、`study_plan_coach`、`curiosity_spark_onboarding`、`adaptive_deescalation_coach`。

---

## 5. 方式三：安装便携式 Agent Skill 与跨学科模板复用

1. **安装陪学 Skill**：将 [`skills/math-physics-tutor/`](../skills/math-physics-tutor/SKILL.md) 复制到你的 Agent 技能目录，即可启用 7 步好奇驱动苏格拉底陪学流程（见 [`skills/math-physics-tutor/references/tool_reference.md`](../skills/math-physics-tutor/references/tool_reference.md)）。
2. **复用为任意 STEM 学科互动教学模板**：阅读 [`docs/TEMPLATE_ARCHITECTURE.md`](TEMPLATE_ARCHITECTURE.md) 与 [`template_manifest.json`](../template_manifest.json)，只需替换声明式数据层（`data/*.json` + `textbook/*.md`），即可零改动引擎复用全套 CLI、MCP、防剧透测试与单文件离线前端。

---

## 6. 方式四：直接消费静态机器可读文件与 Schema

- 模板声明契约：[`template_manifest.json`](../template_manifest.json)（Schema：[`schemas/template_manifest.schema.json`](../schemas/template_manifest.schema.json)）
- 入口清单与无剧透全量索引：[`dist/llms.txt`](../dist/llms.txt)、[`dist/agent_catalog.json`](../dist/agent_catalog.json)（Schema：[`schemas/agent_catalog.schema.json`](../schemas/agent_catalog.schema.json)）
- 工具 I/O 契约（全部 20 个工具响应 Schema）：[`schemas/tool_io.schema.json`](../schemas/tool_io.schema.json)
- 四支柱主干架构 Schema：[`schemas/curriculum_architecture.schema.json`](../schemas/curriculum_architecture.schema.json)
- 51 项已核验配图元数据：[`data/media_manifest.json`](../data/media_manifest.json)

---

## 7. 运行端到端演示与自动化验收

```bash
# 运行完整的多轮苏格拉底陪学端到端演示（CLI + MCP stdio）
python3 -u examples/05_agent_socratic_tutoring_demo.py

# 运行 Agent 接口与模板契约专项自动化测试
python3 -u tests/verify_agent_interfaces.py
python3 -u tests/verify_template_contract.py
```

---

## 8. 人类离线体验升级与零退化保证

直接双击打开 [`dist/index.html`](../dist/index.html) 或运行 `python3 scripts/serve.py`，即可 100% 离线零 CDN 体验：`3 分钟好奇火花`、`个性化低负荷路线构建器`、`4 支柱知识主干`、`三层渐进深度切换（与 🔒 严格先预测 / 📖 自由自学浏览正交共存）`、`无羞耻 JIT 桥接抽屉`、`Aha! 发现笔记`、`三层语义缩放知识图谱（默认折叠 51 条传递捷径边）`、`题库三阶苏格拉底即时提示抽屉`、`16 个 POE 交互微实验`、`51 张离线配图`与 `20 章离线教材`。
