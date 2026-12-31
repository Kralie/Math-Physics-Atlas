# Math-Physics Atlas (`Kralie/Math-Physics-Atlas`)

> **版本**：`v2.0.0-rc.4` · **公开维护者**：[Kralie](https://github.com/Kralie) · **软件许可**：[PolyForm-Noncommercial-1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt) · **原创教材/桥接课/原创图示/练习与数据许可**：[CC-BY-NC-SA-4.0](LICENSES/CC-BY-NC-SA-4.0.txt) · **第三方视觉素材**：保留原 Wikimedia Commons `PD`/`CC0`/`CC BY` 许可 · **非商业源可用（非 OSI 开源）** · [English README](README.en.md) · [Agent 接入指南](docs/AGENT_GUIDE.md)

**Math-Physics Atlas** 是一套**面向非商业学习的公开免费、零依赖、可 100% 离线运行**的通用数学、基础物理与科学测量思维交互式知识图谱、教材、**高中零跳跃桥接体系**与 **Agent 原生苏格拉底陪学资源**，面向**具备高中数理基础的自学者**、**理工科本科生/研究生与教师**，以及**需要严谨学术课程检索与防剧透陪学协议的 AI 教学 Agent**。

> **非商业使用边界声明（非 OSI 开源）**：本项目公开源码与教材供个人自学、学术研究及非营利教学免费使用，但**明确限制商业获利**——原创程序代码适用官方 **PolyForm Noncommercial License 1.0.0**，原创教材、桥接短课、精讲指南、原创 SVG 示意图（`assets/diagrams/*.svg`）、练习、分层提示与结构化数据适用 **CC BY-NC-SA 4.0**。因此本项目属于**公开非商业源可用（Source-Available Noncommercial）教学项目，不属于 OSI 认证开源软件**。随库附带的 `38` 项 Wikimedia Commons 视觉素材（`assets/media/*`）与 `CODE_OF_CONDUCT.md` 均逐项保留其原始许可与署名，**绝不重新许可**。

全书采用纯通用学术原型（双质量耦合振子、带孔平面无旋涡流、RLC 相量电路、方波吉布斯现象、开普勒有效势、卡诺循环、一维势垒隧穿、大角单摆模型失配与跨实验室暗不确定度 $\tau$）。在 `v2.0.0-rc.4` 中，每个核心与先导单元在完整 **7 要素学习闭环**、高中切入故事、白话符号表、零跳步推导与 **51 项离线嵌入视觉素材**的基础上，进一步完成聚焦式教学法修订：`M06` 增补两点手算过渡桥（先用 $f_2(\pi/2)=2/3$、$f_2(\pi/6)=5/6$ 建立直观，再引入 $4/\pi$ 缩放）、固定纵轴 `[-1.45, +1.45]` 的中性 $M=4/16/45$ 对比、`±2` 与 `±1` 跳变 vs 平台比例（`8.95%` vs `17.90%`）核验，并将高斯/帕塞瓦尔内容收纳进可折叠进阶面板；同时在全部 16 单元上线三层 POE 防剧透门控。**透明边界说明**：当前所有数理公式与界面行为均已通过自动化符号/数值验证，但**尚未开展真实高中生群体实测**（实测反馈将在后续版本中收集与迭代）。

---

## v2.0.0-rc.4 · 预发布候选

**这次更新解决了什么？** 16 个交互学习单元现在提供两种模式：严格先预测（默认）先保留直觉、手算和预测题，提交预测后再展开实验、公式、推导与例题；自由自学浏览允许直接查看完整内容。无需安装 Python，即可在现代浏览器离线打开 `dist/index.html` 学习。

- M06 傅里叶方波：补齐高中水平的两点手算桥，使用统一坐标比较不同项数并清楚区分两种过冲比例。
- 严格模式不强迫学习者作答：可显式跳过当前单元的预测，或随时切换回自由浏览。
- Agent CLI 与 MCP 同步提供严格预测参数，默认调用兼容旧版本。

此版本经过独立 Windows / Edge 离线验证；尚未开展真实高中生群体验证，不能将工具测试等同于教学成效研究。[版本记录](CHANGELOG.md) · [预发布下载](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v2.0.0-rc.4)

---

## 30 秒离线快速上手（按读者与 Agent 角色直达）

无需安装 Node.js、无需构建工具链、无需联网、无任何追踪脚本：

| 角色 | 推荐零门槛入口 | 建议起点 |
| :--- | :--- | :--- |
| **高中起点 / 零跳跃跨学科读者** | 从 GitHub Releases 下载并解压最新 `math-physics-atlas-v2.0.0-rc.4.zip`，直接双击打开 `dist/index.html`（无需 `git` 或命令行） | 选择 **`P5` 高中零跳跃完整启航路径**（`PR01 → B01 → B02 → B03 → B04 → B05 → B06 → M01 → M02 → M07`）或 **`P0` 公众直觉导览**，配合 6 门 `L0` 桥接短课、POE 互动微实验与离线章节阅读器 |
| **理工科本科生 / 研究生 / 教师** | 克隆仓库后运行 `python3 scripts/serve.py --port 8000` 或直接打开 `dist/index.html`，配合 `examples/` 课堂脚本与 `tests/` 核验套件 | 按 **`P1 → P2/P3/P4`** 顺序精读核心推导，完成 44 道均衡诊断题（`8` `L0` + `36` `L1`–`L3`）并复现 Python 数值算例 |
| **AI 教学 Agent / 陪学客户端** | 通过零依赖 CLI（`python3 scripts/atlas_cli.py`）、本地 MCP stdio 服务（`python3 scripts/atlas_mcp.py`）、可移植 Skill（`skills/math-physics-tutor/SKILL.md`）或无剧透目录（`dist/agent_catalog.json`、`dist/llms.txt`）直接接入 | 遵循 [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) 与 [`skills/math-physics-tutor/SKILL.md`](skills/math-physics-tutor/SKILL.md)，检索桥接短课、精讲指南、配图索引与先修 DAG，执行苏格拉底 3 级分层提示与错因诊断（**绝不代替学习者解题**） |

### 方式 A：下载压缩包直接双击打开（零命令，适合所有人类读者）
从 GitHub Releases 下载并解压 `math-physics-atlas-v2.0.0-rc.4.zip` 后，直接用任意现代浏览器（Chrome / Firefox / Safari / Edge）打开编译好的单文件离线应用：

```text
dist/index.html
```

> **纯离线零死链阅读与零外链图片**：`dist/index.html` 内置**现代编辑级界面**、**20 章离线章节阅读器弹窗**、**51 项 Base64 离线配图与灯箱缩放**、**桥接短课视图**、**POE 互动实验卡**、**URL Hash 路由**与**本地书签**——即使在断网环境下以 `file://` 直接打开，也零外部图片请求、零死链。

### 方式 B：本地离线预览服务器（Python 3.9+ 标准库）
```bash
git clone https://github.com/Kralie/Math-Physics-Atlas.git
cd Math-Physics-Atlas
python3 scripts/serve.py --port 8000
# 浏览器访问 http://127.0.0.1:8000/
```

### 方式 C：AI 教学 Agent 零依赖接入（CLI / MCP / Skill）
```bash
# 1. 结构化 CLI（支持 --format json|md 与 --compact；v2 新增桥接短课与配图检索）
python3 scripts/atlas_cli.py catalog --format md
python3 scripts/atlas_cli.py bridges
python3 scripts/atlas_cli.py bridge B01                          # 默认防剧透：隐藏自测 answerIndex
python3 scripts/atlas_cli.py media --unit M06
python3 scripts/atlas_cli.py search "量子隧穿" --limit 5
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01
python3 scripts/atlas_cli.py plan M10-04 --mastered PR01,PR02,M01 --max-minutes 90
python3 scripts/atlas_cli.py lesson M01 --section all            # 含 lesson_guide（符号表与无剧透 POE 实验）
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

## 核心特色：高中零跳跃桥接 + 视觉离线精学 + Agent 原生苏格拉底陪学

- **6 门高中零跳跃桥接短课（`B01`–`B06`，`L0`）**：直击从高中数学/物理跃迁到大学核心课程的 6 道断层（向量与矩阵、极限微积分与偏导、复平面与欧拉公式、随机变量与贝叶斯、常微分方程与斜率场、简谐波/相量与势能场），每门桥接课均配独立教材章节（`textbook/bridges/B01`–`B06`）、零跳步推导、配图与 2 道随堂自测（共 12 题）。
- **16 套结构化零跳步精讲与 POE 互动微实验（`data/lesson_guides.json`）**：覆盖全部 `PR01`–`PR04` 与 `M01`–`M12`，将原本的数值滑块实验升级为 **Predict（预测）→ Observe（观察）→ Explain（解释）** 三阶段主动学习闭环，并附白话符号表与零跳步分步推导。
- **51 项经逐项核验的离线视觉素材（`data/media_manifest.json`）**：包含 **38 项 Wikimedia Commons 公有领域/CC0/CC BY 科学图示与动图**（`assets/media/*`，零 SA/NC/ND/GFDL/Fair Use，完整保留原署名与原许可）与 **13 项原创教学 SVG 原理图**（`assets/diagrams/*.svg`，`CC-BY-NC-SA-4.0`），构建时全部以 Base64 嵌入 `dist/index.html`，配合可缩放灯箱弹窗，实现 100% 离线零外链体验。
- **现代编辑级离线界面、内置 20 章阅读器与严格 CSP 安全架构**：零外部 CDN、零远程字体、零远程 `<img src="http(s)://...">`、零后端服务器、零遥测；支持 **URL Hash 路由**、**本地书签**、**高对比度亮/暗主题**与 **WCAG 2.1 AA 无障碍键盘导航**。
- **54 节点 / 149 边无环知识图谱（DAG）**：`44` 核心概念节点 + `4` 先导引子 + `6` 桥接节点（`B01-01`..`B06-01`，`L0`），由 `149` 条有向边连接（含 `41` 条与 `bridge_courses.json` `unlocksModules` 严格对齐的 `bridge_for` 边），在 `prerequisite ∪ primer_for ∪ bridge_for` 上严格无环且零层级单调性违背。
- **44 题心理测量学均衡诊断库（`8` `L0` + `36` `L1`–`L3`）+ 12 道桥接自测**：主诊断库在交互应用、教材第 08 章与 `data/tutor_hints.json` 间 100% 同步（`L0/L1/L2/L3 = 8/12/12/12`，`A/B/C/D = 11/11/11/11`），配套 `132` 条三阶渐进提示、`132` 条错因诊断与 `44` 条迁移追问。
- **四层零依赖 Agent 原生接口（严格防剧透）**：静态无剧透目录（`dist/agent_catalog.json`、`dist/llms.txt`、`schemas/*.schema.json`）、结构化 CLI（`scripts/atlas_cli.py`，含 `bridges`/`bridge`/`media`）、零依赖本地 MCP Stdio 服务（`scripts/atlas_mcp.py`，含 `atlas_list_bridges`/`atlas_get_bridge`/`atlas_list_media`）与可移植 Agent Skill（`skills/math-physics-tutor/`），默认隐藏主测答案键、第 08 章全解、POE 预测/检验答案键与桥接自测答案键。

---

## 6 条分级学习路径（`P0`–`P5`，共 39 步）与路径衔接地图

> **两种学习时长说明**：
> - **交互导览阅读时长（约 `1.5–4 h` / 路径）**：在 `dist/index.html` 中浏览直觉引子与图示、完成 POE 互动微实验并做随堂自测的轻量体验时长；
> - **完整系统自学时长（`12–64 h` / 路径）**：包含手推核心方程、逐章精读教材正文、运行 `examples/` 课堂代码并对照外部公开参考文献延伸阅读的完整训练学时。

| 路径 | 路径名称 | 适用读者 | 步数 / 预计学时（完整自学） | 学习序列 |
| :---: | :--- | :--- | :---: | :--- |
| **P5** | 高中零跳跃完整启航路径 | 具备高中数理基础、希望无断层衔接大学核心数学与物理的自学者 | 10 步 / 36 h | `PR01 → B01 → B02 → B03 → B04 → B05 → B06 → M01 → M02 → M07` |
| **P0** | 公众与跨学科直觉导览（无痛入门） | 对科学直觉感兴趣的公众、跨学科读者与低年级本科生（零微积分入口） | 8 步 / 12 h（交互快览约 2.5 h） | `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10`（后 4 步为直觉导览） |
| **P1** | 数学核心与分析底座 | 需系统夯实线代、微积分、复分析与概率底层的理工科学生 | 6 步 / 50 h | `PR01 → M01 → M02 → M03 → M04 → M05` |
| **P2** | 频域变换、动力系统与数值桥梁 | 面向动力学建模、频谱分析与数值仿真的高年级本科生与研究生 | 5 步 / 44 h | `PR02 → M04 → M06 → M07 → M12` |
| **P3** | 经典物理、热学统计、量子与统一视角 | 希望打通分析力学、统计热力学、量子理论与跨学科同构的自学者 | 6 步 / 64 h | `PR01 → M08 → M09 → M06 → M10 → M12` |
| **P4** | 科学测量思维与可复现研究训练 | 开展定量实验、数据分析与可复现研究训练的高年级本科生与研究生 | 4 步 / 38 h | `PR03 → PR04 → M05 → M11` |

### 路径衔接地图（`P5 / P0 → P1 → P2 / P3 / P4`）

```text
P5（高中零跳跃启航：PR01 → B01..B06 桥接短课 → M01 → M02 → M07）
   或 P0（公众零微积分直觉导览：PR01..PR04 → M01/M05/M08/M10）
  │  夯实高中到大学的符号、微积分、复数、概率与波场基础
  ▼
P1（数学核心底座：PR01 → M01 线代 → M02/M03 微积分与场论 → M04 复分析 → M05 概率）
  ├──► P2（频域与动力系统：PR02 → M04 → M06 傅里叶 → M07 ODE → M12 同构桥梁）
  ├──► P3（理论物理与统一视角：PR01 → M08 力学 → M09 热统 → M06 傅里叶 → M10 量子 → M12 同构桥梁）
  └──► P4（科学测量与可复现训练：PR03 → PR04 → M05 统计 → M11 测量思维进阶）
```

---

## 课程总览：6 门桥接短课 + 4 册先导引子 + 12 个核心模块（20 章离线教材）

### 6 门高中零跳跃桥接短课（`B01`–`B06`，`L0`）

| 编号 | 主题 | 解锁目标单元 | 桥接教材章节 |
| :---: | :--- | :--- | :--- |
| **B01** | 向量点积与矩阵乘法入门 | `M01`, `M02`, `M03`, `M08`, `M12` | [B01_向量点积与矩阵乘法入门.md](textbook/bridges/B01_向量点积与矩阵乘法入门.md) |
| **B02** | 极限、导数、定积分与偏导数入门 | `PR02`, `M02`, `M03`, `M07`, `M08`, `M09` | [B02_极限导数定积分与偏导数入门.md](textbook/bridges/B02_极限导数定积分与偏导数入门.md) |
| **B03** | 虚数、复平面与欧拉公式入门 | `M04`, `M06`, `M07`, `M10` | [B03_虚数复平面与欧拉公式入门.md](textbook/bridges/B03_虚数复平面与欧拉公式入门.md) |
| **B04** | 随机变量、期望、方差与贝叶斯入门 | `PR03`, `PR04`, `M05`, `M09`, `M11` | [B04_随机变量期望方差与贝叶斯入门.md](textbook/bridges/B04_随机变量期望方差与贝叶斯入门.md) |
| **B05** | 常微分方程与解曲线入门 | `M07`, `M08`, `M09`, `M10` | [B05_常微分方程与解曲线入门.md](textbook/bridges/B05_常微分方程与解曲线入门.md) |
| **B06** | 简谐波、相量、势能与场入门 | `M03`, `M06`, `M08`, `M10`, `M12` | [B06_简谐波相量势能与场入门.md](textbook/bridges/B06_简谐波相量势能与场入门.md) |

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

> 全书另配 [textbook/00](textbook/00_前言与全书符号约定.md)（前言与统一符号约定）、[textbook/08](textbook/08_分层题库与全解解析.md)（44 题分层题库与全解解析：8 道 `L0` + 36 道 `L1`–`L3`）与 [textbook/09](textbook/09_原始公开参考来源与延伸阅读.md)（20 条经核验的外部公开原始教材与计量标准索引 `R01`–`R20`），总计 **20 章离线教材**。

---

## 仓库目录结构

```text
Math-Physics-Atlas/
├── VERSION                      # 单一语义化版本号来源（2.0.0-rc.4）
├── .gitattributes               # 跨平台统一 LF 换行与二进制规则（确保归档逐字节一致）
├── README.md / README.en.md     # 中英文主文档
├── CHANGELOG.md                 # 版本变更日志（v2.0.0-rc.4）
├── CONTRIBUTING.md              # 贡献指南、勘误流程与题库公平性规范
├── CODE_OF_CONDUCT.md           # 社区行为准则（改编自 Contributor Covenant v2.1，保留原 CC-BY-4.0）
├── SECURITY.md                  # 安全策略（离线 CSP / XSS / serve.py 白名单 / 只读 MCP / 数学勘误）
├── Makefile                     # 跨平台构建、预览、Agent CLI/MCP、验证、算例与发布快捷命令
├── pyproject.toml               # PEP 621/639 项目元数据（2.0.0rc4，零运行时依赖、非 PyPI 库说明）
├── requirements-dev.txt         # 可选科研验证依赖（NumPy / SciPy / SymPy）
├── LICENSES/                    # PolyForm-Noncommercial-1.0.0.txt 与 CC-BY-NC-SA-4.0.txt（官方逐字原文）
├── assets/                      # 51 项离线视觉素材：media/（38 项 Wikimedia PD/CC0/CC BY）+ diagrams/（13 项原创 SVG）
├── data/                        # 结构化数据源（atlas_content / bridge_courses / lesson_guides / media_manifest / tutor_hints + 4 CSV）
├── schemas/                     # Draft 2020-12 JSON Schemas（tutor_hints / agent_catalog / tool_io）
├── skills/                      # 可移植 Agent Skill（skills/math-physics-tutor/SKILL.md + references/）
├── textbook/                    # 20 章教材：10 册核心（00-09）+ 4 册先导引子（primers/）+ 6 门桥接短课（bridges/）
├── src/                         # 模块化静态前端源码（templates/ styles/ js/）
├── scripts/                     # build.py / serve.py / export_release.py / atlas_core.py / atlas_cli.py / atlas_mcp.py
├── dist/                        # 5 份离线与 Agent 产物（index.html / atlas_data_bundle.json / textbook_compiled.md / agent_catalog.json / llms.txt）
├── examples/                    # 5 个独立可运行的通用课堂与 Agent 陪学脚本（01-05）+ README.md
├── tests/                       # 5 套自动化核验脚本（数理、图谱、交互应用、Agent 接口 E2E、发布与素材许可合规）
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

## 双重非商业许可与第三方归属边界（非 OSI 开源）

本项目由 **Kralie**（<https://github.com/Kralie/Math-Physics-Atlas>）在洁净室规范下公开维护，采用清晰的**路径级双重非商业许可**（完整文件清单及 51 项视觉素材溯源表见 [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) 与 [LICENSE](LICENSE)）：

- **原创软件、脚本、测试与仓库配置**（`scripts/`、`src/`、`tests/`、`examples/*.py`、`Makefile`、`pyproject.toml`、`requirements-dev.txt`、`VERSION`、`.gitattributes`、`.gitignore`、`.editorconfig` 与 `.github/**`）：采用官方 **[PolyForm Noncommercial License 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt)**（`PolyForm-Noncommercial-1.0.0`，禁止商业获利）。
- **原创教材、桥接短课、精讲指南、原创 SVG 示意图、练习、分层提示、Agent Skill、Schema 与结构化数据**（`textbook/`、`assets/diagrams/*.svg`、`data/`、`schemas/`、`skills/`、`docs/`、`examples/README.md`、`README.md`、`README.en.md` 等）：采用官方 **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](LICENSES/CC-BY-NC-SA-4.0.txt)**（`CC-BY-NC-SA-4.0`）。编译后的单文件离线应用 `dist/index.html` 为复合产物（内嵌前端程序代码适用 `PolyForm-Noncommercial-1.0.0`，内嵌原创内容与结构化数据适用 `CC-BY-NC-SA-4.0`，内嵌第三方 Wikimedia Commons 视觉素材逐项保留其原始 `Public domain` / `CC0` / `CC BY` 许可）；`dist/atlas_data_bundle.json`、`dist/textbook_compiled.md`、`dist/agent_catalog.json` 与 `dist/llms.txt` 适用 `CC-BY-NC-SA-4.0`。
- **第三方视觉素材、治理文本与外部参考文献（逐项保留原许可与署名，绝不重新许可）**：
  - `assets/media/*`（`38` 项 Wikimedia Commons 科学图示与动图）：经严格核验仅含 `Public domain`、`CC0` 与 `CC BY 2.5 / 3.0 / 4.0`，每项文件的原作者、原许可、来源页面 URL 与 SHA-256 校验前缀完整列于 [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) §2.1 与 [NOTICE](NOTICE)；
  - `CODE_OF_CONDUCT.md` 改编自 Contributor Covenant v2.1，完整保留其原著作权署名与上游 `CC-BY-4.0` 许可；
  - `LICENSES/` 中的两份官方许可全文分别由 PolyForm Project 与 Creative Commons Corporation 发布，逐字附带不做修改；
  - 外部参考文献（`R01`–`R20`，如 MIT OCW、OpenStax、NIST DLMF、JCGM GUM、JCGM VIM、NIST TN 1900、IUPAC 2024 等）仅保留经核验的书目元数据与官方外链，**不复制也不再分发**任何第三方受版权保护的教材正文。

## 引用方式（Citation）

如果你在非商业教学、研讨班或学术笔记中使用了本项目，请按如下方式引用：

```bibtex
@software{math_physics_atlas_2026,
  title   = {Math & Physics Knowledge Atlas: Standalone Offline Interactive Knowledge Atlas, High-School Bridge Curriculum, Textbook, Visual POE Lab Suite, and Agent-Native Socratic Tutoring Resource for Foundational Mathematics, Physics, and Scientific Measurement},
  author  = {Kralie},
  version = {2.0.0-rc.4},
  year    = {2026},
  license = {PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0},
  url     = {https://github.com/Kralie/Math-Physics-Atlas}
}
```
