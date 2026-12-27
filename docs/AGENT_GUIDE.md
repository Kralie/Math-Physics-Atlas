# Agent 与陪学接口使用指南（Agent-Native Tutoring Guide）

> **设计目标**：让 **Math-Physics Atlas** 不仅是一套供人类离线阅读与交互实验的公开非商业教材（`dist/index.html`，`PolyForm-Noncommercial-1.0.0` + `CC-BY-NC-SA-4.0`，非 OSI 开源），同时也是一套**开箱即用、零外部依赖、默认防剧透（Anti-Spoiler）**的 AI Agent 陪学资源。

---

## 1. 为什么采用四层 Agent 接口？

围绕真实智能辅导系统（ITS）与教学 Agent 的“外循环（课程索引 + 先修 DAG 规划）”与“内循环（分层苏格拉底提示 + 错因诊断 + 先修回溯）”双环结构，本仓库在不破坏任何人类网页体验的前提下，提供四种互补且**共享同一零依赖核心引擎（[`scripts/atlas_core.py`](../scripts/atlas_core.py)）**的接入方式：

| 接入方式 | 入口文件 | 适用场景 | 运行依赖 |
| :--- | :--- | :--- | :--- |
| **1. 机器可读静态索引** | [`dist/llms.txt`](../dist/llms.txt)、[`dist/agent_catalog.json`](../dist/agent_catalog.json)、[`schemas/`](../schemas/agent_catalog.schema.json) | 任何支持文件读取或 RAG 检索的 Agent / 脚手架（严格无剧透） | 无（纯 JSON / TXT） |
| **2. 结构化 CLI** | [`scripts/atlas_cli.py`](../scripts/atlas_cli.py) | 终端编码 Agent（Claude Code、Codex、Gemini CLI、自定义 Python Agent） | 仅 Python 3.9+ 标准库 |
| **3. 零依赖 MCP Stdio 服务** | [`scripts/atlas_mcp.py`](../scripts/atlas_mcp.py) | 原生支持 Model Context Protocol（JSON-RPC 2.0 stdio）的桌面或 IDE Agent | 仅 Python 3.9+ 标准库（无需 `pip install mcp`） |
| **4. 便携式 Agent Skill** | [`skills/math-physics-tutor/SKILL.md`](../skills/math-physics-tutor/SKILL.md) | 直接复制到支持 `SKILL.md` 规范的 Agent 技能目录，约定苏格拉底陪学行为 | 纯 Markdown |

> **内部数据隔离说明**：[`data/atlas_content.json`](../data/atlas_content.json)（含题库标准答案 `answerIndex`）、[`data/tutor_hints.json`](../data/tutor_hints.json)（仅含 3 个错项键，补集即可反推正确项）与 [`textbook/08_分层题库与全解解析.md`](../textbook/08_分层题库与全解解析.md) 的「三、全解解析附录」属于**引擎内部数据源 / 人类自学归档**。陪学 Agent 在教学会话中**禁止直接读取这些原始文件**，必须通过 CLI 或 MCP 接口按需检索，由引擎在协议层强制执行防剧透隔离。

### 教学设计依据（Pedagogical Rationale）

本项目的 Agent 陪学协议与数据结构对齐以下公开教育计算研究范式：

- **DAG 先修规划与分层学习路径**：将知识图谱的先修有向无环图（DAG）与时间预算约束结合，在讲解高阶内容前定位学习者的知识边界并生成拓扑有序的学习序列（Chudziak & Kostka, 2025, `10.48550/arxiv.2507.12484`; Anusooya et al., 2024, `10.5281/zenodo.13756521`; Tang et al., 2025, `10.48550/arxiv.2508.11892`）。
- **习题—概念—误区映射（Misconception Map）**：44 道自测题（`Q01`–`Q44`）在内部提示引擎数据 [`data/tutor_hints.json`](../data/tutor_hints.json) 中逐题绑定目标概念节点、先修回溯节点（`L0` 启蒙题严格限定回溯至 `L0` 先导节点 `PR01`–`PR04`）以及全部 3 个错误干扰项（132 条）对应的具体概念误区与追问句（Zeng, Liu & Zhen, 2025, `10.48550/arxiv.2511.11035`）。
- **防剧透与三阶渐进支架（Fading Scaffolding）**：默认隐藏答案与解析，要求学习者先作答，再按 **Tier 1（概念与几何直觉）→ Tier 2（判据与核心方程）→ Tier 3（关键步骤自检）** 逐阶提示，避免“直接代写答案”（Rus & Ştefănescu, 2016, `10.1186/s40561-016-0025-3`; Bafandkar et al., 2025, `10.48550/arxiv.2508.14109`; Ocheja et al., 2024, `10.48550/arxiv.2412.03856`）。

---

## 2. 防剧透与学术诚信硬约束（Anti-Spoiler Contract）

> **核心原则：陪学不代学（Tutor, Never Solve for the Learner）。**

1. `dist/agent_catalog.json`、`catalog`、`search`、`quizzes` 与默认 `quiz` / `get_quiz_item` **严格不包含 `answerIndex`、`answer_letter` 或 `explanation`**。
2. `chapter 08`（CLI）、`get_textbook_chapter(chapter_ref="08")` 与 MCP 资源 `atlas://chapters/08` **默认自动删节（redact）「三、全解解析附录」**，且拒绝直接检索附录小节（返回 `SOLUTION_REDACTED`）；仅在学习者完成作答并同时传入 `include_solutions=true` 与 `learner_attempted=true` 时才允许解锁。
3. 调用 `quiz Q30 --reveal` 但未同时传入 `--learner-attempted`（或 MCP `get_quiz_item(quiz_id="Q30", reveal_answer=true, learner_attempted=false)`）时，引擎会**拒绝剧透**并返回 `policy_notice`。
4. 调用 `hint Q30 --tier 1|2|3`（或 MCP `get_socratic_hint`）只提供渐进支架，**任何层级均不泄露唯一终态数值、核心闭式答案或正确选项字母**；且传入正确选项时仅返回中性提示 `hint_choice_note`，绝不充当答案预言机（判分仅通过 `check` / `evaluate_learner_attempt` 完成）。
5. 调用 `check Q30 --choice B --attempt 1`（或 MCP `evaluate_learner_attempt`）判错时，返回针对选项 `B` 的 `misconception`、`socratic_probe`、`remediation_nodes` 与 `recommended_hint_tier`，**仍隐藏正确答案**；仅当学习者答对，或在尝试 `attempt >= 3` 且显式指定 `--reveal-on-wrong` 时才解锁完整解析。

---

## 3. 方式一：命令行 CLI 开箱示例

在仓库根目录（`math-physics-atlas/`）直接执行，默认输出结构化 JSON（`--format md`、`--compact`、`--repo-root` 置于子命令前后均可识别）：

```bash
# 1) 获取无剧透课程总目录（4 引桥 / 12 模块 / 48 节点 / 108 边 / 44 题 / 14 章 / 20 参考）
python3 scripts/atlas_cli.py catalog

# 2) 中英双语检索概念、模块、无剧透题干与教材章节（支持 --domain math|physics|measurement|primer|bridge）
python3 scripts/atlas_cli.py search "量子隧穿" --limit 5
python3 scripts/atlas_cli.py search "condition number" --types node,quiz

# 3) 计算目标节点的传递先修 DAG 与拓扑学习顺序（支持跳过已掌握节点）
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01

# 4) 按认知层级分片读取模块/引桥（summary | intuition | derivations | examples | pitfalls | connections | all）
python3 scripts/atlas_cli.py lesson M10 --section intuition
python3 scripts/atlas_cli.py lesson PR03 --section pitfalls --format md

# 5) 按小节与字符预算切片读取原始教材（Chapter 08 默认自动隐藏全解解析附录）
python3 scripts/atlas_cli.py chapter 06 --section "势垒" --max-chars 2500

# 6) 生成尊重先修 DAG 且带时间预算与苏格拉底检查点的自学计划
python3 scripts/atlas_cli.py plan M10-04 --mastered PR01,M01,M04 --max-minutes 90

# 7) 无剧透出题 -> 判错诊断误区 -> 三阶渐进提示 -> 答对解锁解析与迁移追问
python3 scripts/atlas_cli.py quiz Q30
python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1
python3 scripts/atlas_cli.py hint Q30 --tier 1 --choice B
python3 scripts/atlas_cli.py hint Q30 --tier 2
python3 scripts/atlas_cli.py hint Q30 --tier 3
python3 scripts/atlas_cli.py check Q30 --choice D --attempt 2

# 8) 按模块查询已核验公开参考来源
python3 scripts/atlas_cli.py refs --module M11
```

---

## 4. 方式二：接入零依赖 MCP Stdio 服务器

[`scripts/atlas_mcp.py`](../scripts/atlas_mcp.py) 使用纯 Python 3.9+ 标准库实现完整的 MCP JSON-RPC 2.0 `stdio` 协议（同时兼容标准换行分隔 JSON 与 `Content-Length` 帧格式，并内置零依赖严格入参类型/枚举校验），提供 **13 个只读工具**、**19 个静态资源**、**3 个动态 URI 资源模板**（`resources/templates/list`）以及 **3 个苏格拉底 Prompt 模板**。

### 通用 MCP 客户端配置片段

将 `<REPO_DIR>` 替换为你本机解压或克隆的 `math-physics-atlas` 目录路径：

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

- **Tools（13 个，全部标注 `readOnlyHint: true`，强制严格类型校验）**：
  `get_catalog`、`search_atlas`、`get_concept_node`、`get_prerequisites`、`get_concept_lesson`、`get_textbook_chapter`、`list_learning_paths`、`build_study_plan`、`list_quizzes`、`get_quiz_item`、`get_socratic_hint`、`evaluate_learner_attempt`、`get_references`。
- **Static Resources（`resources/list`，19 个）**：
  `atlas://catalog`、`atlas://llms.txt`、`atlas://paths`，以及 16 个单元概览卡片 `atlas://lessons/PR01`–`PR04`、`atlas://lessons/M01`–`M12`。
- **Resource Templates（`resources/templates/list`，3 个）**：
  `atlas://nodes/{node_id}`、`atlas://lessons/{unit_id}`、`atlas://chapters/{chapter_id}`（其中 `atlas://chapters/08` 默认删节全解解析附录）。
- **Prompts（3 个）**：
  `socratic_tutor_session`、`diagnose_and_remediate`、`study_plan_coach`。

---

## 5. 方式三：安装便携式 Agent Skill

将 [`skills/math-physics-tutor/`](../skills/math-physics-tutor/SKILL.md) 目录复制到你的 Agent 技能目录中即可启用标准化 5 步苏格拉底陪学流程（先查先修 → 先讲直觉 → 无剧透出题 → 错因诊断与逐阶提示 → 迁移追问与下步规划）。详细工具映射见 [`skills/math-physics-tutor/references/tool_reference.md`](../skills/math-physics-tutor/references/tool_reference.md)。

---

## 6. 方式四：直接消费静态机器可读文件与 Schema

对于只需要读文件的轻量 Agent 或自定义管线（仅消费无剧透静态产物）：

- 入口清单：[`dist/llms.txt`](../dist/llms.txt)
- 无剧透全量图谱与课程索引：[`dist/agent_catalog.json`](../dist/agent_catalog.json)（JSON Schema：[`schemas/agent_catalog.schema.json`](../schemas/agent_catalog.schema.json)）
- 工具 I/O 契约（覆盖全部 13 个工具响应及防剧透约束）：[`schemas/tool_io.schema.json`](../schemas/tool_io.schema.json)
- （仅供开发者维护与校验使用，陪学阶段勿直接读取）44 题三阶提示与误区引擎数据：[`data/tutor_hints.json`](../data/tutor_hints.json)（JSON Schema：[`schemas/tutor_hints.schema.json`](../schemas/tutor_hints.schema.json)）

---

## 7. 运行端到端演示与自动化验收

```bash
# 运行完整的多轮苏格拉底陪学端到端演示（同时驱动 CLI 与真实 MCP stdio 子进程）
python3 -u examples/05_agent_socratic_tutoring_demo.py

# 运行 Agent 接口专项自动化测试（覆盖 44 题防剧透、CLI 全命令、真实 MCP stdio 握手/工具/资源/Prompt 与 Schema 校验）
python3 -u tests/verify_agent_interfaces.py
```

---

## 8. 人类学习体验零退化保证

所有面向人类的离线能力保持完整不变：直接双击打开 [`dist/index.html`](../dist/index.html) 或运行 `python3 scripts/serve.py` 仍可零 CDN、零安装体验 48 节点交互图谱、16 个实时数值微实验、44 题前端自测与 14 章离线教材。
