# 01｜线性代数：线性变换、谱分解与奇异值分解（SVD）

> **覆盖模块**：M01（线性代数：变换、谱分解与 SVD）  
> **适用对象**：理工科研究生，以及希望通过“公众直觉引子 + 典型误区”理解概念的感兴趣公众  
> **模块定位**：研究生核心基础（Tier L1）｜**预计阅读**：15 分钟｜**配套示例脚本**：`examples/01_svd_coupled_oscillator.py`  
> **核心主线**：从“矩阵即几何变换”出发，沿“基变换与相似不变量 → 实对称矩阵正交谱分解 → 一般矩阵奇异值分解（SVD）→ 条件数与病态线性系统”展开，打通耦合力学振动与数值线性代数的统一语言。

---

## 模块 M01：线性代数——线性变换、谱分解与奇异值分解（SVD）

### 0. 公众直觉引子

修图软件如何一键压缩一张千万像素的照片而不失真？两根连在一起的秋千为什么会交替传递摆动？矩阵就像一台几何变形机，而特征分解与 SVD 负责找出它最干净的“主轴方向”。

---

### 1. 一句话直觉

矩阵不是静态的数字表格，而是把空间网格做“旋转 + 沿正交轴拉伸 + 再旋转”的几何算子：实对称矩阵只需在同一组正交主轴上完成纯拉伸（谱定理），一般矩阵则允许输入空间与输出空间各自拥有一组正交主轴（SVD），而最大与最小拉伸率之比（条件数）直接决定了反演求解对噪声的放大上限。

---

### 2. 核心定义与关键推导

#### 2.1 线性变换、基变换与相似矩阵

设线性算子 $\mathcal{T}: \mathbb{R}^n \to \mathbb{R}^n$ 在标准基下的矩阵为 $A$。若引入可逆列基矩阵 $P = [\mathbf{p}_1, \dots, \mathbf{p}_n]$（满足 $\mathbf{x} = P\mathbf{c}$），则同一算子在新基下的坐标矩阵为：

$$B = P^{-1} A P$$

称 $B$ 与 $A$ **相似（similar）**。相似矩阵代表同一个几何变换在不同坐标系下的“投影视图”，因此共享全部固有几何不变量：
- 特征多项式 $\det(B - \lambda I) = \det(P^{-1}(A-\lambda I)P) = \det(A - \lambda I)$；
- 迹 $\operatorname{tr}(B) = \operatorname{tr}(A) = \sum_i \lambda_i$ 与行列式 $\det(B) = \det(A) = \prod_i \lambda_i$（有向体积缩放因子）；
- 秩 $\operatorname{rank}(B) = \operatorname{rank}(A)$。

#### 2.2 特征分解与实对称矩阵谱定理

若非零向量 $\mathbf{v}$ 满足 $A\mathbf{v} = \lambda \mathbf{v}$，则 $\mathbf{v}$ 在变换下仅做纯缩放而不改方向。当 $A \in \mathbb{R}^{n\times n}$ 拥有 $n$ 个线性无关特征向量时，可做**特征分解**：

$$A = P \Lambda P^{-1}, \quad \Lambda = \operatorname{diag}(\lambda_1, \dots, \lambda_n)$$

**实对称矩阵谱定理（Spectral Theorem）**：若 $A = A^T \in \mathbb{R}^{n\times n}$，则：
1. **特征值全为实数**：对任意复特征对 $A\mathbf{v}=\lambda\mathbf{v}$，由 $\mathbf{v}^\dagger A\mathbf{v} = \lambda \|\mathbf{v}\|_2^2$ 且 $(\mathbf{v}^\dagger A\mathbf{v})^* = \mathbf{v}^\dagger A^T \mathbf{v} = \mathbf{v}^\dagger A\mathbf{v}$，得 $\lambda = \lambda^* \in \mathbb{R}$。
2. **不同特征值的特征向量正交**：若 $\lambda_i \ne \lambda_j$，则 $\lambda_i (\mathbf{v}_i^T \mathbf{v}_j) = (A\mathbf{v}_i)^T \mathbf{v}_j = \mathbf{v}_i^T A \mathbf{v}_j = \lambda_j (\mathbf{v}_i^T \mathbf{v}_j)$，故 $\mathbf{v}_i^T \mathbf{v}_j = 0$。
3. **必可正交对角化**：存在正交矩阵 $Q$（$Q^T Q = I$）使：

$$A = Q \Lambda Q^T = \sum_{i=1}^n \lambda_i \mathbf{q}_i \mathbf{q}_i^T$$

> **物理含义**：在物理系统中，实对称矩阵通常对应无耗散二次型（如刚度矩阵、惯量张量、哈密顿算符）。正交变换 $Q^T$ 把耦合坐标切换为互相解耦的**简正坐标**，且保持欧氏长度与内积（动能形式）不变。

#### 2.3 奇异值分解（SVD）

对**任意**矩阵 $A \in \mathbb{R}^{m\times n}$（不必方阵、不必对称、甚至不必可对角化），构造实对称半正定矩阵 $A^T A \in \mathbb{R}^{n\times n}$。由谱定理，$A^T A$ 必有非负特征值 $\sigma_1^2 \ge \sigma_2^2 \ge \dots \ge \sigma_r^2 > 0 = \sigma_{r+1}^2 = \dots$ 与标准正交特征基 $\{\mathbf{v}_i\}$。对 $i \le r$ 定义左奇异向量 $\mathbf{u}_i = A\mathbf{v}_i / \sigma_i$，验证正交性：

$$\mathbf{u}_i^T \mathbf{u}_j = \frac{1}{\sigma_i\sigma_j} \mathbf{v}_i^T (A^T A) \mathbf{v}_j = \frac{\sigma_j^2}{\sigma_i\sigma_j}\delta_{ij} = \delta_{ij}$$

补全为正交基后即得**奇异值分解（SVD）**：

$$A = U \Sigma V^T = \sum_{i=1}^{r} \sigma_i \mathbf{u}_i \mathbf{v}_i^T$$

其中 $U \in \mathbb{R}^{m\times m}, V \in \mathbb{R}^{n\times n}$ 为正交矩阵，$\Sigma$ 仅在主对角线含奇异值 $\sigma_1 \ge \dots \ge \sigma_r > 0$。SVD 给出三个关键不变量：
- 谱范数（最大拉伸率）：$\|A\|_2 = \max_{\|\mathbf{x}\|_2=1}\|A\mathbf{x}\|_2 = \sigma_1$；
- 伪逆与最小二乘解：$A^+ = V \Sigma^+ U^T$；
- Eckart–Young 最佳秩-$k$ 近似：截断前 $k$ 项 $A_k = \sum_{i=1}^k \sigma_i \mathbf{u}_i \mathbf{v}_i^T$ 在 2-范数和 Frobenius 范数下均为最优低秩逼近，误差分别为 $\sigma_{k+1}$ 与 $\sqrt{\sum_{i>k}\sigma_i^2}$。

#### 2.4 条件数与病态线性方程组

考虑可逆系统 $A\mathbf{x} = \mathbf{b}$ 在右端存在扰动 $\delta\mathbf{b}$ 时的扰动方程 $A(\mathbf{x}+\delta\mathbf{x}) = \mathbf{b}+\delta\mathbf{b}$。由 $\delta\mathbf{x} = A^{-1}\delta\mathbf{b}$ 与 $\|\mathbf{b}\|_2 \le \|A\|_2 \|\mathbf{x}\|_2$，得相对误差上界：

$$\frac{\|\delta\mathbf{x}\|_2}{\|\mathbf{x}\|_2} \le \|A\|_2 \|A^{-1}\|_2 \frac{\|\delta\mathbf{b}\|_2}{\|\mathbf{b}\|_2} = \kappa_2(A) \frac{\|\delta\mathbf{b}\|_2}{\|\mathbf{b}\|_2}, \quad \kappa_2(A) = \frac{\sigma_{\max}(A)}{\sigma_{\min}(A)} \ge 1$$

几何解释：$A$ 把单位球压成半轴比为 $\sigma_{\max}/\sigma_{\min}$ 的扁椭球；求逆 $A^{-1}$ 时，沿最扁方向 $\mathbf{u}_n$ 的微小测量误差会被放大 $1/\sigma_{\min}$ 倍，而若真实信号 $\mathbf{b}$ 主要沿 $\mathbf{u}_1$ 方向，则相对误差放大倍数严格达到 $\kappa_2(A)$。

---

### 3. 课堂标准算例（含精确验算数值）

#### 算例 1：2×2 对称、非正规与不可对角化剪切矩阵对比

对比以下三个 $2\times 2$ 实矩阵（所有数值已由符号与数值计算双重验算）：

| 矩阵类型 | 矩阵表达式 | 特征值 $\lambda$ | 可否对角化 | 奇异值 $(\sigma_1, \sigma_2)$ | 条件数 $\kappa_2$ | 核心几何特征 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 实对称 | $A=\begin{pmatrix}3&1\\1&3\end{pmatrix}$ | $4,\;2$ | 是（正交） | $(4,\;2)$ | $2$ | 特征基正交，$\sigma_i = |\lambda_i|$ |
| 非对称可对角化 | $B=\begin{pmatrix}2&1\\0&3\end{pmatrix}$ | $2,\;3$ | 是（非正交） | $(\sqrt{7+\sqrt{13}},\;\sqrt{7-\sqrt{13}})\approx(3.2566,\;1.8424)$ | $1.7676$ | 特征向量夹角 $45^\circ$，谱半径 $\rho(B)=3 < \sigma_1$ |
| 不可对角化剪切 | $S=\begin{pmatrix}1&2\\0&1\end{pmatrix}$ | $1$（二重） | **否** | $(\sqrt{2}+1,\;\sqrt{2}-1)\approx(2.4142,\;0.4142)$ | $3+2\sqrt{2}\approx 5.8284$ | 仅 1 个特征方向 $(1,0)^T$，但仍有完整正交 SVD |

**关键推导细节**：
- 对对称矩阵 $A$：$\mathbf{q}_1 = \frac{1}{\sqrt{2}}(1,1)^T$，$\mathbf{q}_2 = \frac{1}{\sqrt{2}}(-1,1)^T$，满足 $Q\operatorname{diag}(4,2)Q^T = A$。
- 对非正规矩阵 $B$：取基矩阵 $P=\begin{pmatrix}1&1\\0&1\end{pmatrix}$，有相似变换 $P^{-1}BP = \operatorname{diag}(2,3)$，保持 $\operatorname{tr}=5, \det=6$；但其最大拉伸率 $\sigma_1 \approx 3.2566 > \max|\lambda_i| = 3$，说明非正规算子的瞬态放大不能只看特征值。
- 对剪切矩阵 $S$：$S^TS = \begin{pmatrix}1&2\\2&5\end{pmatrix}$，特征值 $3\pm 2\sqrt{2} = (\sqrt{2}\pm 1)^2$。尽管 $S$ 不可对角化，其 SVD 精确存在，且 $\sigma_1\sigma_2 = 1 = |\det S|$。记二维逆时针旋转阵 $R(\theta)=\begin{pmatrix}\cos\theta & -\sin\theta \\ \sin\theta & \cos\theta\end{pmatrix}$，则左奇异基 $U = R(22.5^\circ)$（$\pi/8$）与右奇异基 $V = R(67.5^\circ)$（$3\pi/8$）的旋转角**并不相同**（相差 $45^\circ$，正因为 $S$ 非对称；其元素均由 $\cos 22.5^\circ = \sin 67.5^\circ \approx 0.9239,\; \sin 22.5^\circ = \cos 67.5^\circ \approx 0.3827$ 构成）。直接重构核实 $\|U\Sigma V^T - S\|_F \approx 4.97\times 10^{-16} \approx 0$（若误令 $U=V=R(22.5^\circ)$，乘积退化为实对称矩阵，Frobenius 误差高达 $1.8748$）。

#### 算例 2：双质量-三弹簧耦合简正模（正交对角化的物理原型）

**设定**：光滑水平导轨上两个相同质点（质量 $m$）通过三根轻弹簧与两侧刚性墙壁相连，两侧弹簧刚度为 $k$，中间耦合弹簧刚度为 $k_c$。令 $x_1(t), x_2(t)$ 为两质点相对平衡位置的位移，无阻尼牛顿方程为：

$$m\begin{pmatrix}\ddot{x}_1\\\ddot{x}_2\end{pmatrix} = -\underbrace{\begin{pmatrix}k+k_c & -k_c \\ -k_c & k+k_c\end{pmatrix}}_{K}\begin{pmatrix}x_1\\x_2\end{pmatrix}$$

**代入课堂标准参数**：$m=1\text{ kg},\; k=1\text{ N/m},\; k_c=2\text{ N/m}$，得实对称刚度矩阵 $K = \begin{pmatrix}3&-2\\-2&3\end{pmatrix}$。

1. **正交对角化**：求 $\det(K-\lambda I) = (3-\lambda)^2 - 4 = 0$，得特征值与单位正交特征向量：
   - **同相模（质心同向振动）**：$\lambda_1 = k = 1\text{ N/m}$，$\omega_1 = \sqrt{k/m} = 1\text{ rad/s}$，$\mathbf{q}_1 = \frac{1}{\sqrt{2}}(1,1)^T$。两质点同步运动，中间弹簧长度不变，故频率与 $k_c$ 无关。
   - **反相模（相对伸缩振动）**：$\lambda_2 = k+2k_c = 5\text{ N/m}$，$\omega_2 = \sqrt{(k+2k_c)/m} = \sqrt{5} \approx 2.2361\text{ rad/s}$，$\mathbf{q}_2 = \frac{1}{\sqrt{2}}(1,-1)^T$。中间弹簧承受双倍相对位移，恢复力显著增强。
2. **解耦与时间演化**：令简正坐标 $\boldsymbol{\eta} = Q^T\mathbf{x} = \frac{1}{\sqrt{2}}(x_1+x_2,\; x_1-x_2)^T$，系统化为两独立简谐振子 $\ddot{\eta}_1 + \eta_1 = 0,\; \ddot{\eta}_2 + 5\eta_2 = 0$。若初态为单侧拨动 $\mathbf{x}(0)=(1,0)^T,\; \dot{\mathbf{x}}(0)=\mathbf{0}$，则精确解析解为：

$$x_1(t) = \frac{1}{2}\big(\cos t + \cos(\sqrt{5}\,t)\big), \qquad x_2(t) = \frac{1}{2}\big(\cos t - \cos(\sqrt{5}\,t)\big)$$

直接求二阶导并代入原方程验证：$\ddot{\mathbf{x}} + K\mathbf{x} \equiv \mathbf{0}$，能量在两质点间以差频往复交换。

#### 算例 3：病态 2×2 线性方程组与条件数放大效应

考虑近奇异线性系统 $A\mathbf{x} = \mathbf{b}$：

$$A = \begin{pmatrix}1 & 1 \\ 1 & 1.0001\end{pmatrix}, \qquad \mathbf{b} = \begin{pmatrix}2 \\ 2.0001\end{pmatrix}$$

1. **精确解**：$\mathbf{x} = (1,\;1)^T$。
2. **微小扰动测试**：若右端观测值出现 $10^{-4}$ 量级误差 $\delta\mathbf{b} = (0,\; 0.0001)^T$，其相对误差仅为：
   $$\frac{\|\delta\mathbf{b}\|_2}{\|\mathbf{b}\|_2} = \frac{10^{-4}}{\sqrt{2^2 + 2.0001^2}} \approx 3.5354 \times 10^{-5} \quad (0.0035\%)$$
   但扰动系统的精确解跳变为 $\tilde{\mathbf{x}} = (0,\;2)^T$，解的相对误差高达：
   $$\frac{\|\delta\mathbf{x}\|_2}{\|\mathbf{x}\|_2} = \frac{\|(-1,1)^T\|_2}{\|(1,1)^T\|_2} = 1.0000 \quad (100\%)$$
   实际误差放大倍数为 $2.8285 \times 10^4$ 倍。
3. **SVD 与条件数诊断**：计算得 $\det A = 10^{-4}$，奇异值 $\sigma_1 \approx 2.000050$，$\sigma_2 \approx 4.999875 \times 10^{-5}$，故 2-范数条件数为：
   $$\kappa_2(A) = \frac{\sigma_1}{\sigma_2} \approx 4.000200 \times 10^4$$
   可见实际放大倍数 $2.8285\times 10^4 \le \kappa_2(A)$；若扰动方向严格对齐最小左奇异向量 $\mathbf{u}_2$ 且右端对齐 $\mathbf{u}_1$，放大倍数精确达到上界 $4.000200 \times 10^4$。

---

### 4. 适用条件与失效边界

| 工具 / 定理 | 严格适用条件 | 失效边界与替代手段 |
| :--- | :--- | :--- |
| 特征分解 $A=P\Lambda P^{-1}$ | 方阵且每个特征值的几何重数等于代数重数 | 亏损矩阵（如剪切矩阵 $S$）不可对角化；须改用 **Schur 分解**、**Jordan 标准形**（数值不稳定）或 **SVD** |
| 正交谱分解 $A=Q\Lambda Q^T$（复数域推广为酉谱分解 $A=U\Lambda U^\dagger$） | 实对称矩阵（$A=A^T$）可实正交对角化 $Q\Lambda Q^T$；复数域上正规矩阵（$A^\dagger A = AA^\dagger$，含厄米与酉矩阵）可**酉对角化** $A=U\Lambda U^\dagger$（特征值一般为复数，厄米矩阵为实数） | 非正规矩阵的特征向量一般不正交；用 $Q^T$ 或 $U^\dagger$ 替代 $P^{-1}$ 会引入严重交叉项误差 |
| 奇异值分解 $A=U\Sigma V^T$ | 任意实/复 $m\times n$ 矩阵（无条件存在；复矩阵写作 $U\Sigma V^\dagger$） | 仅针对线性算子；大规模稀疏矩阵全 SVD 复杂度 $O(\min(m^2n, mn^2))$ 过高，需改用截断 Krylov / 随机化 SVD |
| 条件数界 $\frac{\|\delta\mathbf{x}\|}{\|\mathbf{x}\|} \le \kappa_2 \frac{\|\delta\mathbf{b}\|}{\|\mathbf{b}\|}$ | 非奇异方阵、扰动仅在 $\mathbf{b}$（若 $A$ 也有扰动需满足 $\|A^{-1}\|\|\delta A\| < 1$） | 仅给出**最坏情况上界**；当 $\kappa_2(A)$ 接近机器精度倒数（双精度约 $10^{16}$）时，直接求逆完全丧失有效数字，须引入 **Tikhonov 正则化**或截断 SVD（TSVD） |

---

### 5. 典型误区与反例

1. **误区 1：行列式 $|\det A|$ 很小就意味着矩阵病态。**
   - **真相**：行列式受矩阵整体缩放因子 $c^n$ 影响，而条件数 $\kappa_2(cA) = \kappa_2(A)$ 是**尺度不变**的。
   - **反例**：$A_1 = 10^{-5} I_2$ 的行列式 $\det A_1 = 10^{-10} \ll \det A_2 = 10^{-4}$（算例 3 矩阵），但 $A_1$ 的奇异值均为 $10^{-5}$，条件数 $\kappa_2(A_1) = 1$（完美良态），任何右端相对误差完全不放大。
2. **误区 2：矩阵的奇异值就是特征值的绝对值（$\sigma_i = |\lambda_i|$）。**
   - **真相**：该等式仅对**正规矩阵**（如实对称、反对称、正交、厄米矩阵）成立。对一般非正规矩阵，仅有谱半径 $\rho(A) = \max|\lambda_i| \le \sigma_{\max}(A)$。
   - **反例**：算例 1 中 $B = \begin{pmatrix}2&1\\0&3\end{pmatrix}$ 的特征值为 $2,3$，但最大奇异值 $\sigma_1 = \sqrt{7+\sqrt{13}} \approx 3.2566 > 3$；剪切矩阵 $S$ 的特征值全为 $1$，最大奇异值却达 $\sqrt{2}+1 \approx 2.4142$。
3. **误区 3：用正规方程 $A^T A \mathbf{x} = A^T \mathbf{b}$ 求解病态最小二乘问题与直接用 SVD 等价。**
   - **真相**：虽然数学精确解相同，但形成 $A^T A$ 会使条件数**平方恶化**：$\kappa_2(A^T A) = [\kappa_2(A)]^2$。当 $\kappa_2(A) \sim 10^8$ 时，$A^T A$ 在双精度浮点下条件数达 $10^{16}$ 直接丢失全部精度，应改用 QR 分解或 SVD。

---

### 6. 跨模块衔接

- **承接前导模块**：本模块的条件数与浮点精度流失定量规律，直接承接前导模块 **[PR01 量纲、尺度与数量级思维](primers/PR01_量纲尺度与数量级思维.md)** 中的灾难性抵消分析（双精度下 $\kappa_2 \sim 10^k$ 约损失 $k$ 位有效数字）。
- **向 M02（多元微积分）衔接**：多元函数二阶泰勒展开中的**海森矩阵 $H_f$** 是实对称矩阵，其极值/鞍点判别完全依赖本模块的**实对称谱定理**；在球面约束下最大化二次型（瑞利商）用拉格朗日乘子法会直接还原出特征值方程 $A\mathbf{x} = \lambda\mathbf{x}$。
- **向常微分方程与数值计算衔接**：线性自治动力系统 $\dot{\mathbf{x}} = A\mathbf{x}$（**M07**）的稳定性与简正模解耦（**M12**）直接由 $A$ 的谱决定；高维离散偏微分方程与数据反演中的正则化求解，均以本模块的 SVD 与条件数理论为基石。
- **动手数值复现**：运行配套脚本 `examples/01_svd_coupled_oscillator.py`，可一键复现剪切矩阵 SVD 分解、双质量耦合振子简正模演化与病态系统条件数放大测试。
