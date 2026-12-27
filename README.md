# Math-Physics Atlas

> **版本**：`v1.0.0-rc.4` · **维护者**：[Kralie](https://github.com/Kralie) · [English README](README.en.md) · [Agent 接入指南](docs/AGENT_GUIDE.md)

**Math-Physics Atlas** 是一套**零依赖、可 100% 离线运行**的通用数学、基础物理与科学测量思维交互式知识图谱、教材与 **Agent 原生苏格拉底陪学资源**，面向**理工科高年级本科生/研究生**、**对底层科学直觉充满好奇的公众读者**，以及**需要严谨学术课程检索与防剧透陪学协议的 AI 教学 Agent**。

全书采用纯通用学术原型（双质量耦合振子、带孔平面无旋涡流、RLC 相量电路、方波吉布斯现象、开普勒有效势、卡诺循环、一维势垒隧穿、大角单摆模型失配与跨实验室暗不确定度 $\tau$），每个核心模块均采用统一的 **7 要素学习闭环**（**公众直觉引子 → 一句话直觉 → 核心方程与推导 → 可切换独立算例 → 适用条件与失效边界 → 典型误区与反例 → 跨学科同构**），所有数理结论均配有自动化符号与数值验证。

---

## 30 秒离线快速上手（按读者与 Agent 角色直达）

可从 [rc.4 完整归档](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v1.0.0-rc.4-archive) 的 Assets 下载原始 ZIP，或从 [rc.4 正常版本](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v1.0.0-rc.4) 下载源码；解压后即可使用完整教材和 Agent 接口。

无需安装 Node.js、无需构建工具链、无需联网、无任何追踪脚本：

| 角色 | 推荐零门槛入口 | 建议起点 |
| :--- | :--- | :--- |
| **好奇的公众 / 跨学科读者** | 从 [完整归档](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v1.0.0-rc.4-archive) 下载并解压 `math-physics-atlas-v1.0.0-rc.4.zip`，直接双击打开 `dist/index.html`（无需 `git` 或命令行） | 选择 **`P0` 公众直觉导览**（`PR01 → PR02 → PR03 → PR04` + 4 个核心模块直觉导览），开启离线内置章节阅读器与 `L0` 公众自测 |
| **理工科本科生 / 研究生 / 教师** | 克隆仓库后运行 `python3 scripts/serve.py --port 8000` 或直接打开 `dist/index.html`，配合 `examples/` 课堂脚本与 `tests/` 核验套件 | 按 **`P1 → P2/P3/P4`** 顺序精读核心推导，完成 36 道 `L1`–`L3` 诊断题并复现 Python 数值算例 |
| **AI 教学 Agent / 陪学客户端** | 通过零依赖 CLI（`python3 scripts/atlas_cli.py`）、本地 MCP stdio 服务（`python3 scripts/atlas_mcp.py`）、可移植 Skill（`skills/math-physics-tutor/SKILL.md`）或无剧透目录（`dist/agent_catalog.json`、`dist/llms.txt`）直接接入 | 遵循 [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) 与 [`skills/math-physics-tutor/SKILL.md`](skills/math-physics-tutor/SKILL.md)，执行先修图谱定位、苏格拉底 3 级分层提示与干扰项误区诊断（**绝不代替学习者解题**） |

### 方式 A：下载压缩包直接双击打开（零命令，适合所有人类读者）
从 [完整归档](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v1.0.0-rc.4-archive) 下载并解压 `math-physics-atlas-v1.0.0-rc.4.zip` 后，直接用任意现代浏览器（Chrome / Firefox / Safari / Edge）打开编译好的单文件离线应用：

```text
dist/index.html
```

> **纯离线零死链阅读**：`dist/index.html` 内置**离线章节阅读器弹窗**、**URL Hash 路由**与**本地书签**——即使在浏览器直接以 `file://` 打开，所有先导引子与教材章节均可原地展开阅读，无任何 `file://` 死链。

### 方式 B：本地离线预览服务器（Python 3.9+ 标准库）
```bash
git clone https://github.com/Kralie/Math-Physics-Atlas.git
cd Math-Physics-Atlas
python3 scripts/serve.py --port 8000
# 浏览器访问 http://127.0.0.1:8000/
```

### 方式 C：AI 教学 Agent 零依赖接入（CLI / MCP / Skill）
```bash
# 1. 结构化 CLI（13 个只读子命令，支持 --format json|md 与 --compact）
python3 scripts/atlas_cli.py catalog --format md
python3 scripts/atlas_cli.py search "量子隧穿" --limit 5
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01
python3 scripts/atlas_cli.py plan M10-04 --mastered PR01,PR02,M01 --max-minutes 90
python3 scripts/atlas_cli.py lesson M10 --section intuition
python3 scripts/atlas_cli.py quiz Q30                            # 默认防剧透：隐藏答案键与全解
python3 scripts/atlas_cli.py hint Q30 --tier 1 --choice B        # 渐进式苏格拉底 1–3 级提示
python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1    # 错选误区诊断 + 回溯先修节点

# 2. 启动零依赖本地 MCP stdio 服务器（支持 NDJSON 与 Content-Length 帧）
python3 scripts/atlas_mcp.py

# 3. 运行多轮苏格拉底 Agent 端到端陪学演示（实测 CLI + MCP 双通道）
python3 -u examples/05_agent_socratic_tutoring_demo.py
```

详细 MCP 客户端配置、工具清单、JSON Schema 契约与防剧透状态机请见 [docs/AGENT_GUIDE.md](docs/AGENT_GUIDE.md) 与 [skills/math-physics-tutor/SKILL.md](skills/math-physics-tutor/SKILL.md)。

### 从源码一键重新编译与打包（零第三方依赖）
```bash
# 重新编译 5 份离线与 Agent 产物（index.html、atlas_data_bundle.json、textbook_compiled.md、agent_catalog.json、llms.txt）
python3 scripts/build.py

# 自动执行 build --check 并导出确定性发布归档（.tar.gz、.zip 与 SHA256SUMS.txt 至 ./releases/）
python3 scripts/export_release.py
# 如需导出至仓库外目录：python3 scripts/export_release.py --out-dir ../releases
```

---

## 核心特色：人类离线精学 + Agent 原生苏格拉底陪学

- **100% 离线、内置章节阅读器与严格 CSP 安全架构**：零外部 CDN、零远程字体、零后端服务器、零遥测埋点；`dist/index.html` 支持 **URL Hash 路由**、**本地书签**与**嵌入式离线章节阅读器弹窗**，在 `file://` 与本地回环 `scripts/serve.py` 下均可零死链运行。
- **四层零依赖 Agent 原生接口（不替用户完成学习）**：
  - **静态无剧透目录与 Schema 契约**：`dist/agent_catalog.json`、`dist/llms.txt` 与 3 份 Draft 2020-12 `schemas/*.schema.json`；
  - **结构化 CLI（`scripts/atlas_cli.py`）**：13 个只读子命令，支持 JSON/Markdown 切换与结构化错误码；
  - **本地 MCP Stdio 服务器（`scripts/atlas_mcp.py`）**：纯 Python 3.9+ 标准库实现 `tools/*`（13 工具）、`resources/*`（19 静态资源 + 3 动态 URI 模板）与 `prompts/*`（3 套苏格拉底提示模板）；
  - **可移植 Agent Skill（`skills/math-physics-tutor/`）**：配套 `data/tutor_hints.json`（44 题 × 3 级渐进提示 = `132` 条提示、`132` 条干扰项误区诊断与先修回溯、`44` 条掌握后迁移追问），严格执行防剧透门禁（默认不泄答案，第 08 章题解附录默认脱敏，错题仅在 `attempt >= 3` 且显式请求时方可解锁解析）。
- **无障碍友好设计**：语义化 HTML5 地标与跳转链接、完整键盘焦点导航、交互实验实时数值的 ARIA 文本播报、高对比度亮/暗主题切换与 `prefers-reduced-motion` 动效适配。
- **学习进度本地留存与 JSON 导入/导出**：模块完成度、自测记录与书签全部保存在本地 `localStorage`，支持一键导出为纯 JSON 备份或跨设备安全导入。
- **48 节点 / 108 边无环知识图谱（DAG）**：44 个核心概念节点 + 4 个原创先导引子与 108 条有向边，严格校验先修关系无环且零层级单调性违背，支持按数学 / 物理 / 测量 / 跨学科桥梁与层级筛选。
- **44 题心理测量学均衡自测库（8 道 `L0` 公众题 + 36 道 `L1`–`L3` 研究生题）**：交互应用、教材与 Agent 提示库 100% 同步；全库难度分层严格均衡（`L0/L1/L2/L3 = 8/12/12/12`），选项键严格均衡（`A/B/C/D = 11/11/11/11`），通过反“最长项偏倚”审计。

---

## 5 条分级学习路径（`P0`–`P4`，共 29 步）与路径衔接地图

> **两种学习时长说明**：
> - **交互导览阅读时长（约 `1.5–3 h` / 路径）**：在 `dist/index.html` 中浏览公众直觉引子、操作交互实验滑块并完成随堂自测的轻量体验时长；
> - **完整系统自学时长（`12–64 h` / 路径）**：包含手推核心方程、逐章精读教材正文、运行 `examples/` 课堂代码并对照外部公开参考文献延伸阅读的完整训练学时。

| 路径 | 路径名称 | 适用读者 | 步数 / 预计学时（完整自学） | 学习序列 |
| :---: | :--- | :--- | :---: | :--- |
| **P0** | 公众与跨学科直觉导览（无痛入门） | 对科学直觉感兴趣的公众、跨学科读者与低年级本科生（零微积分入口） | 8 步 / 12 h（交互快览约 2.5 h） | `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10`（后 4 步为直觉导览） |
| **P1** | 数学核心与分析底座 | 需系统夯实线代、微积分、复分析与概率底层的理工科学生 | 6 步 / 50 h | `PR01 → M01 → M02 → M03 → M04 → M05` |
| **P2** | 频域变换、动力系统与数值桥梁 | 面向动力学建模、频谱分析与数值仿真的高年级本科生与研究生 | 5 步 / 44 h | `PR02 → M04 → M06 → M07 → M12` |
| **P3** | 经典物理、热学统计、量子与统一视角 | 希望打通分析力学、统计热力学、量子理论与跨学科同构的自学者 | 6 步 / 64 h | `PR01 → M08 → M09 → M06 → M10 → M12` |
| **P4** | 科学测量思维与可复现研究训练 | 开展定量实验、数据分析与可复现研究训练的高年级本科生与研究生 | 4 步 / 38 h | `PR03 → PR04 → M05 → M11` |

### 路径衔接地图（`P0 → P1 → P2 / P3 / P4`）

```text
P0（公众与跨学科零微积分直觉导览：PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10）
  │  建立量纲、误差、概率与物理直觉后进阶
  ▼
P1（数学核心底座：PR01 → M01 线代 → M02/M03 微积分与场论 → M04 复分析 → M05 概率）
  ├──► P2（频域与动力系统：PR02 → M04 → M06 傅里叶 → M07 ODE → M12 同构桥梁）
  ├──► P3（理论物理与统一视角：PR01 → M08 力学 → M09 热统 → M06 傅里叶 → M10 量子 → M12 同构桥梁）
  └──► P4（科学测量与可复现训练：PR03 → PR04 → M05 统计 → M11 测量思维进阶）
```

> **跨路径跳读前提说明**：`P0` 为面向公众与跨学科读者的零微积分直觉导览，先完整打通 4 册先导引子（`PR01`–`PR04`），再体验 `M01/M05/M08/M10` 核心概念；`P2`、`P3` 与 `P4` 则假定读者已具备基础微积分与线性代数准备或已熟悉 `P1` 的核心内容，如需系统补修前置推导可随时跳转 `P1`。

---

## 课程总览：4 册原创先导引子 + 12 个核心模块

### 4 册独立原创先导引子（`PR01`–`PR04`，`L0` 入门桥梁）

| 编号 | 主题 | 核心内容 | 教材章节 |
| :---: | :--- | :--- | :--- |
| **PR01** | 量纲、尺度与数量级思维 | 量纲齐次性、白金汉 $\Pi$ 定理、标度律与比表面积、对数/分贝尺度、费米估算与一维泰勒截断/灾难性抵消 | [PR01_量纲尺度与数量级思维.md](textbook/primers/PR01_量纲尺度与数量级思维.md) |
| **PR02** | 数值误差与离散采样入门 | IEEE 754 浮点精度与机器精度、有限差分截断–舍入 U 型权衡、复合梯形 $O(h^2)$ 与辛普森 $O(h^4)$ 求积、龙格插值振荡与切比雪夫节点、奈奎斯特采样混叠 | [PR02_数值误差与离散采样入门.md](textbook/primers/PR02_数值误差与离散采样入门.md) |
| **PR03** | 测量不确定度与诚实图表入门 | 准确度 vs 精密度、$1/\sqrt{n}$ 收敛、GUM A/B 类合成与 SD/SEM/CI 诚实图表 | [PR03_测量不确定度与诚实图表入门.md](textbook/primers/PR03_测量不确定度与诚实图表入门.md) |
| **PR04** | 科学可复现性与统计直觉防坑 | 重复性 vs 计算/跨实验室复现性、$p$ 值与贝叶斯基率假阳性报告概率（FPRP）、大样本微效应与多重检验 FWER/Bonferroni、相关不等于因果与辛普森悖论、可复现计算清单 | [PR04_科学可复现性与统计直觉防坑.md](textbook/primers/PR04_科学可复现性与统计直觉防坑.md) |

### 12 个核心数理与测量模块（`M01`–`M12`）

| 模块 | 学科域 | 核心主题与关键原型 | 对应核心教材 |
| :---: | :---: | :--- | :--- |
| **M01** | `math` | 线性代数：基变换、实对称/厄米谱定理、SVD 低秩逼近、条件数与耦合振子 | [textbook/01](textbook/01_线性代数_变换谱分解与SVD.md) |
| **M02** | `math` | 多元微积分：雅可比局部线性化、海森定性、猴鞍面、拉格朗日乘子与变分法 | [textbook/02](textbook/02_微积分与矢量分析_局部线性化与三大定理.md) |
| **M03** | `math` | 矢量分析：梯度/散度/旋度、格林/高斯/斯托克斯定理与带孔无旋涡流反例 | [textbook/02](textbook/02_微积分与矢量分析_局部线性化与三大定理.md) |
| **M04** | `math` | 复数与复分析：欧拉公式、RLC 复阻抗相量与共轭功率、C–R 方程与留数定理 | [textbook/03](textbook/03_复数与傅里叶数学_相量频域与不确定性.md) |
| **M05** | `math` | 概率与统计基础：贝叶斯更新、协方差矩阵、LLN/CLT 与柯西反例、MLE 边界 | [textbook/04](textbook/04_概率统计与常微分方程_随机收敛与动力系统.md) |
| **M06** | `math` | 傅里叶数学：傅里叶级数、8.949% 吉布斯过冲、帕塞瓦尔能量与时频不确定性 | [textbook/03](textbook/03_复数与傅里叶数学_相量频域与不确定性.md) |
| **M07** | `math` | 常微分方程与动力系统：$\tau$–$\Delta$ 相图、$\zeta<1/\sqrt{2}$ 共振峰与刚性 ODE 稳定域 | [textbook/04](textbook/04_概率统计与常微分方程_随机收敛与动力系统.md) |
| **M08** | `physics` | 经典力学：最小作用量、诺特定理、开普勒有效势与辛积分、刚体中间轴定理 | [textbook/05](textbook/05_经典力学与热学统计基础.md) |
| **M09** | `physics` | 热学与统计物理：热力学定律、卡诺极限、焦耳自由膨胀熵增、配分函数与麦克斯韦速率 | [textbook/05](textbook/05_经典力学与热学统计基础.md) |
| **M10** | `physics` | 基础量子理论：希尔伯特态空间、不对易不确定性、势阱叠加振荡与全能区势垒隧穿 | [textbook/06](textbook/06_基础量子理论与跨学科同构.md) |
| **M11** | `measurement` | 科学测量思维进阶：大角单摆模型失配、相关 GUM 协方差传播、实验室间比对 $E_n$ 与暗不确定度 $\tau$ | [textbook/07](textbook/07_科学测量思维进阶.md) |
| **M12** | `bridge` | 跨学科大统一桥梁：厄米本征谱 $O(1/N^2)$ 收敛、格林/传递函数对偶与变分原理统一 | [textbook/06](textbook/06_基础量子理论与跨学科同构.md) |

> 全书另配 [textbook/00](textbook/00_前言与全书符号约定.md)（前言与统一符号约定）、[textbook/08](textbook/08_分层题库与全解解析.md)（44 题分层题库与全解解析：8 道 `L0` + 36 道 `L1`–`L3`）与 [textbook/09](textbook/09_原始公开参考来源与延伸阅读.md)（20 条经核验的外部公开原始教材与计量标准索引 `R01`–`R20`）。

---

## 仓库目录结构

```text
Math-Physics-Atlas/
├── VERSION                      # 单一语义化版本号来源（1.0.0-rc.4）
├── .gitattributes               # 跨平台统一 LF 换行与二进制规则（确保归档逐字节一致）
├── README.md / README.en.md     # 中英文主文档
├── CHANGELOG.md                 # 版本变更日志（v1.0.0-rc.4）
├── CONTRIBUTING.md              # 贡献指南、勘误流程与题库公平性规范
├── CODE_OF_CONDUCT.md           # 社区行为准则（改编自 Contributor Covenant v2.1，保留原 CC-BY-4.0）
├── SECURITY.md                  # 安全策略（离线 CSP / XSS / serve.py 白名单 / 只读 MCP / 数学勘误）
├── Makefile                     # 跨平台构建、预览、Agent CLI/MCP、验证、算例与发布快捷命令
├── pyproject.toml               # PEP 621/639 项目元数据（零运行时依赖、非 PyPI 库说明）
├── requirements-dev.txt         # 可选科研验证依赖（NumPy / SciPy / SymPy）
├── LICENSES/                    # PolyForm-Noncommercial-1.0.0.txt 与 CC-BY-NC-SA-4.0.txt（官方逐字原文）
├── data/                        # 单一结构化数据源（atlas_content.json、tutor_hints.json + 4 张 CSV 表）
├── schemas/                     # Draft 2020-12 JSON Schemas（tutor_hints / agent_catalog / tool_io）
├── skills/                      # 可移植 Agent Skill（skills/math-physics-tutor/SKILL.md + references/）
├── textbook/                    # 10 册核心教材（00-09）+ 4 册先导引子（primers/PR01-PR04）
├── src/                         # 模块化静态前端源码（templates/ styles/ js/）
├── scripts/                     # build.py / serve.py / export_release.py / atlas_core.py / atlas_cli.py / atlas_mcp.py
├── dist/                        # 5 份离线与 Agent 产物（index.html / atlas_data_bundle.json / textbook_compiled.md / agent_catalog.json / llms.txt）
├── examples/                    # 5 个独立可运行的通用课堂与 Agent 陪学脚本（01-05）+ README.md
├── tests/                       # 5 套自动化核验脚本（数理、图谱、交互应用、Agent 接口 E2E、发布与许可合规）
└── docs/                        # ARCHITECTURE.md、VERIFICATION.md、AUDIT_REPORT.md 与 AGENT_GUIDE.md
```

---

## 本地自动化验证与课堂/陪学算例

核心构建、Agent 接口测试与全部 5 个课堂/陪学示例均可在**纯 Python 3.9+ 标准库**环境下运行；安装 `requirements-dev.txt` 后可运行完整的 SymPy / SciPy / NumPy 独立验证套件：

```bash
# 安装可选验证依赖（numpy, scipy, sympy）
python3 -m pip install -r requirements-dev.txt

# 1. 校验 5 份构建产物可复现性（不改写文件）
python3 scripts/build.py --check

# 2. 运行全部 5 套自动化验证套件
python3 -u tests/verify_math_physics.py
python3 -u tests/verify_atlas_graph.py
python3 -u tests/verify_html_app.py
python3 -u tests/verify_agent_interfaces.py
python3 -u tests/verify_release_hygiene.py

# 3. 运行全部 5 个课堂数值与 Agent 陪学脚本
make examples
```

详细接入指南见 [docs/AGENT_GUIDE.md](docs/AGENT_GUIDE.md)；验证容差与门禁见 [docs/VERIFICATION.md](docs/VERIFICATION.md)；系统架构见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)；独立审计与缺陷闭环记录见 [docs/AUDIT_REPORT.md](docs/AUDIT_REPORT.md)；算例说明见 [examples/README.md](examples/README.md)。

---

## 许可证与第三方归属

本项目由 **Kralie**（<https://github.com/Kralie/Math-Physics-Atlas>）在洁净室规范下公开维护，采用清晰的**路径级双重非商业许可**（完整 77 文件清单见 [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) 与 [LICENSE](LICENSE)）：

- **原创软件、脚本、测试与仓库配置**（`scripts/`、`src/`、`tests/`、`examples/*.py`、`Makefile`、`pyproject.toml`、`requirements-dev.txt`、`VERSION`、`.gitattributes`、`.gitignore`、`.editorconfig` 与 `.github/**`）：采用官方 **[PolyForm Noncommercial License 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt)**（`PolyForm-Noncommercial-1.0.0`，禁止商业获利）。
- **原创教材、图示、练习、分层提示、Agent Skill、Schema 与结构化数据**（`textbook/`、`data/`、`schemas/`、`skills/`、`docs/`、`examples/README.md`、`README.md`、`README.en.md` 等）：采用官方 **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](LICENSES/CC-BY-NC-SA-4.0.txt)**（`CC-BY-NC-SA-4.0`）。编译后的单文件离线应用 `dist/index.html` 为复合产物（内嵌前端程序代码适用 `PolyForm-Noncommercial-1.0.0`，内嵌原创教材与结构化数据适用 `CC-BY-NC-SA-4.0`）；`dist/atlas_data_bundle.json`、`dist/textbook_compiled.md`、`dist/agent_catalog.json` 与 `dist/llms.txt` 适用 `CC-BY-NC-SA-4.0`。
- **第三方文本与外部参考文献（逐项保留原许可与署名，不重新许可）**：
  - `CODE_OF_CONDUCT.md` 改编自 Contributor Covenant v2.1，完整保留其原著作权署名与上游 `CC-BY-4.0` 许可；
  - `LICENSES/` 中的两份官方许可全文分别由 PolyForm Project 与 Creative Commons Corporation 发布，逐字附带不做修改；
  - 外部参考文献（`R01`–`R20`，如 MIT OCW、OpenStax、NIST DLMF、JCGM GUM、JCGM VIM、NIST TN 1900、IUPAC 2024 等）仅保留经核验的书目元数据与官方外链，**不复制也不再分发**任何第三方受版权保护的教材正文或插图。

## 引用方式（Citation）

如果你在非商业教学、研讨班或学术笔记中使用了本项目，请按如下方式引用：

```bibtex
@software{math_physics_atlas_2026,
  title   = {Math & Physics Knowledge Atlas: Standalone Offline Interactive Knowledge Atlas, Textbook, and Agent-Native Socratic Tutoring Resource for Foundational Mathematics, Physics, and Scientific Measurement},
  author  = {Kralie},
  version = {1.0.0-rc.4},
  year    = {2026},
  license = {PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0},
  url     = {https://github.com/Kralie/Math-Physics-Atlas}
}
```
