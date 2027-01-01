# Atlas 可复用教学模板四层架构规范（Template Architecture Contract）

> **版本**：`v3.0.0-rc.1` · **模板契约版本**：`1.0.0`  
> **许可**：框架代码采用 `PolyForm-Noncommercial-1.0.0`；原创文档与内容采用 `CC-BY-NC-SA-4.0`。

Math-Physics Atlas 从 `v3.0.0-rc.1` 起将**领域无关的教学基础设施**与**数理课程内容包**显式解耦，使研究者、教师与非商业教育社区可以直接以本仓库为模板，构建面向其他学科（例如：计算生物学、控制工程、机器学习数学、有机化学、计量经济学）的离线互动知识图谱与 Agent 原生陪学系统，而**无需修改任何核心引擎或协议代码**。

---

## 一、四层架构边界

| 层级 | 名称 | 核心文件 | 是否领域无关 | 说明 |
| :--- | :--- | :--- | :---: | :--- |
| **Layer 1** | **核心引擎与离线编译器** | `scripts/atlas_core.py`, `scripts/build.py` | ✅ 完全通用 | 由 `template_manifest.json` 驱动加载数据、拓扑排序、MSMS 路由、零剧透门控与单文件编译 |
| **Layer 2** | **Agent 协议与技能层** | `scripts/atlas_cli.py`, `scripts/atlas_mcp.py`, `skills/*/SKILL.md` | ✅ 完全通用 | 零依赖 Python 3.9+ 标准库 CLI（20 命令）与 MCP JSON-RPC 2.0（20 工具 / 29 资源 / 5 提示词） |
| **Layer 3** | **反厌学离线前端壳层** | `src/templates/index.html.tmpl`, `src/js/app.js`, `src/styles/atlas.css` | ✅ 通用框架 | 四支柱主页、三层渐进深度切换、零羞耻即时桥接抽屉、语义缩放图谱、POE 严防剧透沙盒 |
| **Layer 4** | **学科内容与实验核包** | `template_manifest.json`, `data/*.json`, `data/*.csv`, `textbook/`, `src/js/kernels.js`, `assets/` | 学科专属 | 替换本层即可克隆成任意新学科的 Atlas 产品，并由 `tests/verify_template_contract.py` 自动验收 |

---

## 二、`template_manifest.json` 声明式入口

根目录 `template_manifest.json`（受 `schemas/template_manifest.schema.json` 校验）声明一个学科包的所有结构化配置：

1. **身份与双许可**（`domainSlug`, `title`, `version`, `maintainer`, `repository`, `licenses`）：自动注入 CLI/MCP 元数据与 `dist/agent_catalog.json`。
2. **学科分类法**（`taxonomy.domains`, `taxonomy.domainAliases`, `taxonomy.tiers`, `taxonomy.prereqEdgeTypes`）：
   - 统一规范领域枚举，同时兼容历史中文别名（如 `"桥接短课" -> "bridge"`），消除中英混写导致的检索漏召回。
3. **数据文件映射**（`dataFiles`）：显式指向 `atlas_content.json`、`bridge_courses.json`、`lesson_guides.json`、`curriculum_architecture.json`、`tutor_hints.json`、`media_manifest.json` 及 4 份图谱/路径/文献 CSV。
4. **教材排版与反剧透策略**（`textbookLayout`, `antiSpoilerRules`）：声明教材根目录（`rootDir`）、哪些章节组采用 `<details>` 折叠块脱敏、哪些章节按标题截断附录、答错解锁答案的最少尝试次数（默认 `3` 次），以及 `dist/agent_catalog.json` 严禁出现的答案字段黑名单。
5. **前端默认体验与 Agent 运行时命名**（`uiTheme`, `agentRuntime`）：控制默认深度层（`spark`）、默认严防剧透模式（`true`）以及 MCP 服务器名称。

---

## 三、`data/curriculum_architecture.json` 认知骨架契约

`data/curriculum_architecture.json`（受 `schemas/curriculum_architecture.schema.json` 校验）是解决“知识点太细太杂、学习者产生认知过载与厌学心理”的单一真相源，同时驱动 Web 界面、知识图谱语义缩放与 Agent 工具：

- **`pillars`（知识主干支柱，建议 ≤ 4 根）**：将大量课程单元收敛为工作记忆容量内（≤ 4 块）的宏观问题域，每个支柱明确区分：
  - `backboneUnits`（必经主脊，相互之间无伪阻塞）；
  - `branchUnits`（选修进阶分支，并附 `branchReason`）；
  - `primaryBridges`（默认隐藏、遇到卡点时按需弹出的即时桥接短课）。
- **`unitRegistry`（单元与细粒度原子分级）**：将每个单元的细粒度概念原子拆为 `coreAtoms`（主线核心）与 `deepeningAtoms`（进阶深化），避免某一进阶原子的先修依赖错误阻塞整个单元入口（例如在本仓库中，`M04` 核心原子 `M04-01/02` 不再被 `M03` 场论阻塞）。
- **`jitBridgeRules`（零羞耻即时桥接规则）**：每门桥接短课绑定 `selfCheckPrompt`、`triggerSymptom` 与 `directTriggerUnits/Atoms`，仅在对应主干单元出现卡点时按需触发，彻底替代“入门先连补 6 门前置课”的高挫败路径。
- **`curiositySparks`（好奇心引子 + 盲区 + 真实世界透镜）**：
  - `paradox`、`stakes`、`thinkingMethod`、`spoilerSafeBlindSpot` 与 `realWorldLens` 应用领域索引严格零剧透，可供首页 3 分钟好奇心入口与严防剧透模式直接展示；
  - `textbookBlindSpot`（含具体数值/反例细节）与 `realWorldLens` 的完整物理机制解析仅在预测解锁或自由浏览模式下展示。
- **`transitiveShortcuts`（传递捷径边清单）**：保留图谱完整语义（如 `149` 条边），但在默认图谱视图中可一键折叠 `51` 条传递捷径边，将视觉杂乱度降低超过三分之一。

---

## 四、30 分钟克隆新学科 Atlas 检查清单

1. 复制仓库并修改 `template_manifest.json`（更新 `domainSlug`、`title`、`taxonomy.domains`、`agentRuntime.serverName`）。
2. 在 `data/` 中替换为新学科的内容 JSON、知识图谱 CSV、分层提示 `tutor_hints.json` 及 `curriculum_architecture.json`（确保 ≤ 4 个支柱）。
3. 在 `src/js/kernels.js` 中注册对应学科的离线交互微实验内核（POE 预测-操作-观察-解释闭环）。
4. 运行 `python3 scripts/build.py` 编译全新零网络依赖的 `dist/index.html`、`dist/agent_catalog.json` 与 `dist/llms.txt`。
5. 运行 `python3 tests/verify_template_contract.py` 验证新学科内容包通过全部契约检查（含合成最小学科烟雾测试，证实引擎零硬编码依赖）。
