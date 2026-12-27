# Classroom Python Examples (`examples/`)

This directory contains **five self-contained, runnable Python scripts** pairing directly with the primers (`PR01`–`PR04`), core modules (`M01`–`M12`), and Agent-Native Socratic tutoring interfaces (`atlas_cli.py` + `atlas_mcp.py`) of `math-physics-atlas`.

Every script runs cleanly on **Python 3.9+ standard library alone** (zero required third-party dependencies); scripts `01`–`04` automatically perform independent double-precision cross-checks against `numpy` and/or `scipy` whenever those optional packages are installed.

---

## Example Catalog

| Script | Linked Modules | Physical / Mathematical Prototypes | Key Quantities & Assertions Verified |
| :--- | :---: | :--- | :--- |
| `01_svd_coupled_oscillator.py` | **M01 + M12** | 2-mass coupled harmonic oscillator ($m=1, k=1, k_c=2$), defective $2\times 2$ shear matrix $A(\gamma)$, and $N$-body fixed-end oscillator chain | Exact normal modes $\omega_1 = 1.000000, \omega_2 = \sqrt{5} \approx 2.236068\text{ rad/s}$, spectral orthogonality & energy conservation ($E_0 = 1.500000\text{ J}$); exact shear SVD ($\gamma=2 \implies \sigma_1 = 2.414214, \kappa_2 = 5.8284$); $N$-body continuum convergence order $p = 1.999995 \to 2.000$ ($O(1/N^2)$) |
| `02_fourier_gibbs_uncertainty.py` | **M06 + PR02** | Unit square-wave Fourier partial sums, chirped Gaussian wavepacket, and undersampled sinusoid | Wilbraham–Gibbs overshoot $\operatorname{Si}(\pi)/\pi - \frac{1}{2} \approx 8.948987\%$ of jump height ($\Delta=2$), Parseval $O(1/M)$ $L^2$ convergence; chirped uncertainty $\Delta t \Delta\omega = \frac{1}{2}\sqrt{1+\beta^2}$ ($\beta=1 \implies 0.7071067812$); $9.0\text{ Hz}$ sine wave aliased to $-1.0\text{ Hz}$ at $f_s = 10.0\text{ Hz}$ (plus general cosine folding $9\to 1\text{ Hz}$ and $17\to 3\text{ Hz}$) |
| `03_kepler_verlet_quantum_tunneling.py` | **M08 + M10** | Planar Kepler orbit ($e = 0.5$) via Velocity-Verlet vs Explicit Euler, and 1D rectangular quantum barrier ($V_0 = 5\text{ eV}, a = 0.5\text{ nm}$, CODATA 2022) | Bounded symplectic energy error ($O(\Delta t^2)$, halving ratios $4.003, 4.001$) & machine-precision $L_z = 0.8660254038$ conservation vs Euler secular blow-up; exact CODATA 2022 constants ($m_e = 9.1093837139\times 10^{-31}\text{ kg}$, $\hbar = h/2\pi$), continuous critical limit $T(V_0) = 0.1086703952$, resonances $E_{\text{res},1} = 6.504121\text{ eV}, E_{\text{res},2} = 11.016483\text{ eV}$ ($T = 1$), and $2\times 2$ transfer-matrix unitarity $|T + R - 1| \le 2.22\times 10^{-16}$ |
| `04_pendulum_mismatch_dark_uncertainty.py` | **PR03 + M11** | Large-angle nonlinear pendulum ($K(m)$ via Gauss's AGM), correlated GUM propagation ($d=x-y, S=x+y, R=x/y$ & $g = 4\pi^2 L/T^2$), and 5-lab intercomparison | Small-angle bias at $\theta_0 = 30^\circ$ ($g_{\text{lin}} = 9.473920\text{ m/s}^2$, $-3.393\%$, $-30.35\sigma$ vs $u_{g,\text{rand}} = 0.010964\text{ m/s}^2$) and $45^\circ$ ($9.067264\text{ m/s}^2$, $-7.540\%$); correlated cancellation/amplification at $\rho = +0.9$ ($u_d = 0.2236\text{ mm}, u_S = 0.9747\text{ mm}, u_R/R = 0.8944\%$) and $\rho_{LT} \in [-0.8, +0.8]$; 5-lab dataset ($Q = 59.4312$, $R_B = 3.8546$, $I^2 = 93.3\%$, $\tau_{\text{DL}} = 0.5312\text{ mg/kg}$, $\tau_{\text{PM}} = 0.5515\text{ mg/kg}$, signed $E_n = [-1.664, -0.480, +0.436, +1.192, +2.496]$) |
| `05_agent_socratic_tutoring_demo.py` | **Agent CLI + MCP (`M10-04` / `Q30`)** | Multi-turn Socratic AI tutoring workflow for 1D quantum tunneling across both live `atlas_cli.py` and live `atlas_mcp.py` stdio subprocesses | Verifies bilingual search (`M10-04`), transitive prerequisite DAG & 90-min study plan (`--mastered PR01,PR02,M01`), layered intuition-first lesson (`M10`), zero-spoiler quiz delivery (`Q30`) with premature `--reveal` guard, wrong-attempt (`B`) distractor misconception diagnosis + prerequisite backtracking, progressive Tier 1 → 2 → 3 Socratic hints, correct-choice (`D`) mastery unlock + transfer probe, and live MCP JSON-RPC tool/resource/prompt calls |

---

## How to Run

### Run All Five Examples

From the repository root:

```bash
make examples
```

Or directly with `python3`:

```bash
python3 -u examples/01_svd_coupled_oscillator.py
python3 -u examples/02_fourier_gibbs_uncertainty.py
python3 -u examples/03_kepler_verlet_quantum_tunneling.py
python3 -u examples/04_pendulum_mismatch_dark_uncertainty.py
python3 -u examples/05_agent_socratic_tutoring_demo.py
```

### Optional Scientific Cross-Checks

If `numpy` and `scipy` are installed (`python3 -m pip install -r requirements-dev.txt`), scripts `01`–`04` print `[stdlib + NumPy/SciPy cross-checks]` and independently verify their pure-Python solvers against `numpy.linalg.eigh`, `numpy.linalg.svd`, `numpy.fft`, `scipy.special.sici`, and `scipy.special.ellipk`. Without them, every script runs seamlessly in `[pure Python stdlib]` mode and exits with status `0`.
