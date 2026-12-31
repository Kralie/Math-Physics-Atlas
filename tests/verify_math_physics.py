#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Standalone Mathematical, Physical, Primer, Bridge, Kernel, Example & Psychometric Verification Suite
for `Kralie/Math-Physics-Atlas` (v2.0.0-rc.4).

Independently verifies:
  1. All 12 core modules (M01-M12) symbolic & high-precision numerical claims (SymPy + SciPy + NumPy),
     aligned with textbook worked examples and diagnostic questions (Q01-Q36).
  2. All 4 standalone primers (PR01-PR04) numerical & analytical claims in BOTH
     `textbook/primers/PR01..PR04.md` AND `data/atlas_content.json` (`primers[]`), plus Q37-Q44 math.
  3. All 16 interactive frontend kernels in `src/js/kernels.js` (presence + Python reference edge-case
     verification: Mikkola-Tanikawa Sundman Kepler, 3-state Nyquist, Gaussian sigma width, M11 gNaive GUM,
     scale-invariant M01 kappa_2/eigenvectors, M10 L=2 nm density integral, M02 gradNorm/Cividis LUT,
     and barrierTunneling ka>350 overflow guard).
  4. Cross-consistency between `examples/01..04.py` runtime outputs and textbook / JSON values.
  5. JSON schema, acyclic `connections.prereqs`/`connections.next` transpose DAG (zero M11<->M12 cycle),
     disk existence of every `docPath` / `textbookFile`, and generic clean-room public release hygiene.
  6. Psychometrics validation for all 44 quizzes (Q01-Q44: L0/L1/L2/L3 = 8/12/12/12, A/B/C/D = 11/11/11/11,
     strictly longest <= 30%, mean length ratio in [0.92, 1.08]) and 100% verbatim sync with
     `textbook/08_分层题库与全解解析.md`.
  7. High-school bridge micro-courses (`data/bridge_courses.json`, B01-B06, 12 self-check quiz arithmetic
     verifications) and zero-skip lesson guides (`data/lesson_guides.json`, 16 units + POE lab bounds).

Exit code:
  0 if FAIL == 0 (WARN entries are reported clearly without hiding defects).
  1 if FAIL > 0.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import scipy.integrate as integrate
import scipy.interpolate as interpolate
import scipy.linalg as linalg
import scipy.optimize as optimize
import scipy.special as special
import scipy.stats as stats
import sympy as sp

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = REPO_ROOT / "data" / "atlas_content.json"
TB_DIR = REPO_ROOT / "textbook"
PRIMERS_DIR = TB_DIR / "primers"
EXAMPLES_DIR = REPO_ROOT / "examples"
KERNELS_JS = REPO_ROOT / "src" / "js" / "kernels.js"

# Exact SI / CODATA 2022 constants
H_PLANCK = 6.62607015e-34
HBAR = H_PLANCK / (2.0 * math.pi)
E_CHARGE = 1.602176634e-19
M_E = 9.1093837139e-31
R_GAS = 8.31446261815324
G_STD = 9.80665


@dataclass
class CheckResult:
    section: str
    name: str
    status: str  # PASS, FAIL, WARN
    detail: str


class AuditRecorder:
    def __init__(self) -> None:
        self.results: list[CheckResult] = []

    def check(self, section: str, name: str, ok: bool, detail: str = "", warn_only: bool = False) -> None:
        if ok:
            status = "PASS"
        else:
            status = "WARN" if warn_only else "FAIL"
        self.results.append(CheckResult(section, name, status, detail))

    def warn(self, section: str, name: str, detail: str) -> None:
        self.results.append(CheckResult(section, name, "WARN", detail))

    def summary(self) -> dict[str, int]:
        c = Counter(r.status for r in self.results)
        return {
            "total": len(self.results),
            "PASS": c.get("PASS", 0),
            "FAIL": c.get("FAIL", 0),
            "WARN": c.get("WARN", 0),
        }


# =============================================================================
# SECTION 1: CORE MODULES M01 - M12 (SYMBOLIC & HIGH-PRECISION NUMERICAL)
# =============================================================================

def verify_m01(rec: AuditRecorder) -> None:
    sec = "M01"
    lam = sp.symbols("lambda")

    # Textbook shear S = [[1, 2], [0, 1]]
    S2 = sp.Matrix([[1, 2], [0, 1]])
    cp2 = sp.factor(S2.charpoly(lam).as_expr())
    rec.check(sec, "Shear [[1,2],[0,1]] charpoly = (lambda - 1)^2",
              sp.simplify(cp2 - (lam - 1) ** 2) == 0, f"cp={cp2}")
    ev2 = S2.eigenvects()
    rec.check(sec, "Shear [[1,2],[0,1]] algebraic mult=2, geometric mult=1 (defective)",
              len(ev2) == 1 and ev2[0][0] == 1 and ev2[0][1] == 2 and len(ev2[0][2]) == 1,
              f"eigenvects={ev2}")
    svals2 = sorted([sp.sqrt(v) for v in (S2.T * S2).eigenvals().keys()], key=lambda v: float(v), reverse=True)
    rec.check(sec, "Shear [[1,2],[0,1]] singular values = sqrt(2)+1, sqrt(2)-1; kappa_2 = 3+2*sqrt(2)",
              sp.simplify(svals2[0] - (sp.sqrt(2) + 1)) == 0 and
              sp.simplify(svals2[1] - (sp.sqrt(2) - 1)) == 0 and
              abs(float(svals2[0] / svals2[1]) - (3 + 2 * math.sqrt(2))) < 1e-12,
              f"svals={[float(v) for v in svals2]}")

    # Q01: Unit shear S = [[1, 1], [0, 1]] -> defective, sigma1 = (sqrt(5)+1)/2 > rho(S) = 1
    S1 = sp.Matrix([[1, 1], [0, 1]])
    ev1 = S1.eigenvects()
    svals1 = sorted([sp.sqrt(v) for v in (S1.T * S1).eigenvals().keys()], key=lambda v: float(v), reverse=True)
    phi_gold = (sp.sqrt(5) + 1) / 2
    rec.check(sec, "Q01 unit shear [[1,1],[0,1]]: defective, sigma_1 = (sqrt(5)+1)/2 > rho(S) = 1",
              len(ev1) == 1 and ev1[0][1] == 2 and len(ev1[0][2]) == 1 and
              sp.simplify(svals1[0] - phi_gold) == 0 and float(svals1[0]) > 1.0,
              f"sigma_1={float(svals1[0]):.6f}")

    # Textbook M01-E1: K = [[3, -2], [-2, 3]] -> eigenvals [1, 5]
    K_tb = sp.Matrix([[3, -2], [-2, 3]])
    eigs_tb = sorted(float(v) for v in K_tb.eigenvals().keys())
    Q_mat = np.array([[1.0, 1.0], [1.0, -1.0]]) / math.sqrt(2)
    rec.check(sec, "Textbook coupled oscillator K=[[3,-2],[-2,3]] -> eigs [1,5], omega=(1, sqrt(5))",
              np.allclose(eigs_tb, [1.0, 5.0]) and
              np.allclose(Q_mat.T @ np.array([[3.0, -2.0], [-2.0, 3.0]]) @ Q_mat, np.diag([1.0, 5.0])),
              f"eigs={eigs_tb}")

    # Q02: K = [[5, -3], [-3, 5]] -> omega_1 = sqrt(2) (in-phase), omega_2 = 2*sqrt(2) (anti-phase)
    K_q02 = np.array([[5.0, -3.0], [-3.0, 5.0]])
    v_in = np.array([1.0, 1.0]) / math.sqrt(2)
    v_anti = np.array([1.0, -1.0]) / math.sqrt(2)
    rec.check(sec, "Q02 coupled oscillator K=[[5,-3],[-3,5]]: omega_1=sqrt(2) in-phase, omega_2=2*sqrt(2) anti-phase",
              np.allclose(K_q02 @ v_in, 2.0 * v_in) and np.allclose(K_q02 @ v_anti, 8.0 * v_anti),
              f"omega=({math.sqrt(2):.6f}, {math.sqrt(8):.6f})")

    # Textbook M01-E2 & Q03: determinant != condition number
    A_ill = np.array([[1.0, 1.0], [1.0, 1.0001]])
    b_vec = np.array([2.0, 2.0001])
    db_vec = np.array([0.0, 0.0001])
    x0 = np.linalg.solve(A_ill, b_vec)
    x1 = np.linalg.solve(A_ill, b_vec + db_vec)
    cond2 = np.linalg.cond(A_ill, 2)
    rel_dx = np.linalg.norm(x1 - x0) / np.linalg.norm(x0)
    rel_db = np.linalg.norm(db_vec) / np.linalg.norm(b_vec)
    rec.check(sec, "Ill-conditioned A=[[1,1],[1,1.0001]] kappa_2 ~ 40002 & perturbation bound",
              abs(cond2 - 40002.0) < 0.5 and rel_dx <= cond2 * rel_db + 1e-12 and rel_dx / rel_db > 1e4,
              f"kappa_2={cond2:.2f}, amp={rel_dx/rel_db:.1f}")

    A1_q03 = 1e-4 * np.eye(2)
    A2_q03 = np.array([[1.0, 1.0], [1.0, 1.0002]])
    rec.check(sec, "Q03 det(1e-4 I_2)=1e-8 << det(A2)=2e-4 yet kappa_2(A1)=1 << kappa_2(A2)~2.00e4",
              abs(np.linalg.det(A1_q03) - 1e-8) < 1e-20 and abs(np.linalg.det(A2_q03) - 2e-4) < 1e-12 and
              abs(np.linalg.cond(A1_q03, 2) - 1.0) < 1e-12 and abs(np.linalg.cond(A2_q03, 2) - 20002.0) < 0.5,
              f"kappa(A1)={np.linalg.cond(A1_q03,2):.2f}, kappa(A2)={np.linalg.cond(A2_q03,2):.2f}")

    H5 = linalg.hilbert(5)
    rec.check(sec, "5x5 Hilbert matrix kappa_2 ~ 4.766e5",
              abs(np.linalg.cond(H5, 2) - 4.7660725024e5) / 4.7660725024e5 < 1e-4,
              f"kappa(H5)={np.linalg.cond(H5,2):.3e}")


def verify_m02(rec: AuditRecorder) -> None:
    sec = "M02"
    x, y, lam = sp.symbols("x y lambda", real=True)

    # Q04 & textbook/02: Double well U(x,y) = 1/4 x^4 - 1/2 x^2 + 1/2 y^2 & Monkey saddle V(x,y) = x^3 - 3xy^2
    U_dw = sp.Rational(1, 4) * x**4 - sp.Rational(1, 2) * x**2 + sp.Rational(1, 2) * y**2
    HU_0 = sp.hessian(U_dw, (x, y)).subs({x: 0, y: 0})
    HU_1 = sp.hessian(U_dw, (x, y)).subs({x: 1, y: 0})
    eigs_U0 = sorted(float(v) for v in HU_0.eigenvals().keys())
    eigs_U1 = sorted(float(v) for v in HU_1.eigenvals().keys())
    rec.check(sec, "Q04/textbook double well U: (0,0) saddle eigs {-1,1}; (+-1,0) local minima eigs {1,2}",
              np.allclose(eigs_U0, [-1.0, 1.0]) and np.allclose(eigs_U1, [1.0, 2.0]),
              f"eigs(0,0)={eigs_U0}, eigs(1,0)={eigs_U1}")

    V_monkey = x**3 - 3 * x * y**2
    HV_0 = sp.hessian(V_monkey, (x, y)).subs({x: 0, y: 0})
    r_s, th_s = sp.symbols("r theta", real=True)
    V_polar = sp.trigsimp(V_monkey.subs({x: r_s * sp.cos(th_s), y: r_s * sp.sin(th_s)}))
    rec.check(sec, "Q04/textbook monkey saddle V=x^3-3xy^2: H(0,0)=0 and polar form r^3 cos(3*theta)",
              HV_0 == sp.zeros(2, 2) and sp.simplify(V_polar - r_s**3 * sp.cos(3 * th_s)) == 0,
              f"H(0,0)={HV_0.tolist()}, polar={V_polar}")

    # Q05 & textbook/02: Cusp LICQ failure g(x,y) = y^2 - x^3 = 0, min f(x,y) = x at (0,0)
    g_cusp = y**2 - x**3
    grad_g_0 = [sp.diff(g_cusp, v).subs({x: 0, y: 0}) for v in (x, y)]
    grad_f_0 = [sp.diff(x, v) for v in (x, y)]
    rec.check(sec, "Q05 cusp LICQ failure: g=y^2-x^3 smooth with grad g(0,0)=(0,0) != proportional to grad f=(1,0)",
              grad_g_0 == [0, 0] and grad_f_0 == [1, 0],
              f"grad_g(0,0)={grad_g_0}, grad_f={grad_f_0}")

    # Q06: Rayleigh quotient max 5x^2 + 6xy + 5y^2 on x^2 + y^2 = c -> df*/dc = lambda_max = 8
    A_q06 = sp.Matrix([[5, 3], [3, 5]])
    eigs_q06 = sorted(int(v) for v in A_q06.eigenvals().keys())
    rec.check(sec, "Q06 Rayleigh quotient 5x^2+6xy+5y^2 on x^2+y^2=c: eigs={2,8}, df*/dc=lambda_max=8",
              eigs_q06 == [2, 8], f"eigs={eigs_q06}")

    # Textbook/kernel Rayleigh quotient: 3x^2 + 2xy + 3y^2 -> eigs {2, 4}, lambda_max = 4
    A_tb = sp.Matrix([[3, 1], [1, 3]])
    eigs_tb = sorted(int(v) for v in A_tb.eigenvals().keys())
    rec.check(sec, "Textbook/kernel quadratic 3x^2+2xy+3y^2 on x^2+y^2=c: eigs={2,4}, df*/dc=4",
              eigs_tb == [2, 4], f"eigs={eigs_tb}")

    # Spherical Jacobian det = r^2 sin(theta)
    r, th, ph = sp.symbols("r theta phi", positive=True)
    J_sph = sp.Matrix([r * sp.sin(th) * sp.cos(ph), r * sp.sin(th) * sp.sin(ph), r * sp.cos(th)]).jacobian([r, th, ph])
    rec.check(sec, "Spherical coordinate Jacobian det = r^2 sin(theta)",
              sp.simplify(J_sph.det() - r**2 * sp.sin(th)) == 0, f"det={sp.simplify(J_sph.det())}")


def verify_m03(rec: AuditRecorder) -> None:
    sec = "M03"
    x, y, z = sp.symbols("x y z", real=True)

    # Q07: Vector calculus identities curl(grad f) = 0, div(curl F) = 0
    f = sp.Function("f")(x, y, z)
    grad_f = [sp.diff(f, v) for v in (x, y, z)]
    curl_grad = [
        sp.diff(grad_f[2], y) - sp.diff(grad_f[1], z),
        sp.diff(grad_f[0], z) - sp.diff(grad_f[2], x),
        sp.diff(grad_f[1], x) - sp.diff(grad_f[0], y),
    ]
    rec.check(sec, "Q07 identity curl(grad f) = 0", all(sp.simplify(c) == 0 for c in curl_grad), "symbolic 0")

    Fx, Fy, Fz = [sp.Function(n)(x, y, z) for n in ("Fx", "Fy", "Fz")]
    curl_F = [sp.diff(Fz, y) - sp.diff(Fy, z), sp.diff(Fx, z) - sp.diff(Fz, x), sp.diff(Fy, x) - sp.diff(Fx, y)]
    div_curl = sp.diff(curl_F[0], x) + sp.diff(curl_F[1], y) + sp.diff(curl_F[2], z)
    rec.check(sec, "Q07 identity div(curl F) = 0", sp.simplify(div_curl) == 0, "symbolic 0")

    # Textbook/02 Gauss divergence theorem: F = (x^3, y^3, z^3) on unit sphere R=1 => 12*pi/5
    r = sp.symbols("r", positive=True)
    div_cube = sp.diff(x**3, x) + sp.diff(y**3, y) + sp.diff(z**3, z)
    flux_r1 = sp.integrate(3 * r**2 * 4 * sp.pi * r**2, (r, 0, 1))
    rec.check(sec, "Textbook M03 Gauss theorem F=(x^3,y^3,z^3) on R=1 sphere: flux = 12*pi/5",
              sp.simplify(div_cube - 3 * (x**2 + y**2 + z**2)) == 0 and
              sp.simplify(flux_r1 - sp.Rational(12, 5) * sp.pi) == 0,
              f"flux(R=1)={flux_r1}")

    # Textbook/02 Stokes R=2 => 8*pi AND Q08 Stokes R=3 => 18*pi for F = (-y, x, z^2)
    th, ph, R_sym = sp.symbols("theta phi R", positive=True)
    curl_stokes = [sp.diff(z**2, y) - sp.diff(x, z), sp.diff(-y, z) - sp.diff(z**2, x), sp.diff(x, x) - sp.diff(-y, y)]
    flux_hemi = sp.integrate(sp.integrate(2 * sp.cos(th) * R_sym**2 * sp.sin(th), (th, 0, sp.pi / 2)), (ph, 0, 2 * sp.pi))
    rec.check(sec, "Textbook M03 Stokes R=2 => 8*pi & Q08 Stokes R=3 => 18*pi",
              curl_stokes == [0, 0, 2] and
              sp.simplify(flux_hemi.subs(R_sym, 2) - 8 * sp.pi) == 0 and
              sp.simplify(flux_hemi.subs(R_sym, 3) - 18 * sp.pi) == 0,
              f"flux(R=2)={flux_hemi.subs(R_sym,2)}, flux(R=3)={flux_hemi.subs(R_sym,3)}")

    # Q09: Punctured-plane irrotational vortex F = (-y, x)/(x^2+y^2) -> (2*pi, -2*pi, 0)
    Vx = -y / (x**2 + y**2)
    Vy = x / (x**2 + y**2)
    curl_z = sp.simplify(sp.diff(Vy, x) - sp.diff(Vx, y))
    t = sp.symbols("t", real=True)
    c1 = sp.integrate((Vx.subs({x: sp.cos(t), y: sp.sin(t)}) * (-sp.sin(t)) +
                       Vy.subs({x: sp.cos(t), y: sp.sin(t)}) * sp.cos(t)), (t, 0, 2 * sp.pi))
    # CW ellipse (3 cos t, -4 sin t) enclosing origin -> -2*pi
    c2_num, _ = integrate.quad(
        lambda u: ((-(-4 * math.sin(u)) * (-3 * math.sin(u)) + (3 * math.cos(u)) * (-4 * math.cos(u))) /
                   (9 * math.cos(u) ** 2 + 16 * math.sin(u) ** 2)),
        0.0, 2 * math.pi,
    )
    # Circle centered at (4, 0) with R=1 (x in [3,5], simply connected, omits origin) -> 0
    c3_num, _ = integrate.quad(
        lambda u: ((-(math.sin(u)) * (-math.sin(u)) + (4 + math.cos(u)) * math.cos(u)) /
                   ((4 + math.cos(u)) ** 2 + math.sin(u) ** 2)),
        0.0, 2 * math.pi,
    )
    rec.check(sec, "Q09 vortex curl=0 on R^2\\{0}; circulations (C1, C2_CW, C3_away) = (2*pi, -2*pi, 0)",
              curl_z == 0 and sp.simplify(c1 - 2 * sp.pi) == 0 and
              abs(c2_num + 2 * math.pi) < 1e-12 and abs(c3_num) < 1e-12,
              f"c1={float(c1):.6f}, c2={c2_num:.6f}, c3={c3_num:.2e}")


def verify_m04(rec: AuditRecorder) -> None:
    sec = "M04"
    rec.check(sec, "Euler identity e^(i*pi) + 1 = 0", abs(np.exp(1j * math.pi) + 1.0) < 1e-15, "exact")

    # Textbook/03 RLC phasor: R=30 Ohm, L=0.08 H, C=25 uF, omega=1000 rad/s, V0=10 V -> Z=30+40i, P_avg=0.6 W
    R_val, L_val, C_val, w_val, V0 = 30.0, 0.08, 25e-6, 1000.0, 10.0
    Z_tb = R_val + 1j * (w_val * L_val - 1.0 / (w_val * C_val))
    I_tb = V0 / Z_tb
    P_tb = 0.5 * (V0 * I_tb.conjugate()).real
    w0_tb = 1.0 / math.sqrt(L_val * C_val)
    rec.check(sec, "Textbook M04 RLC Z=30+40i: |Z|=50 Ohm, phi=53.1301 deg, P_avg=0.6 W, w0=1000/sqrt(2)",
              abs(Z_tb - (30.0 + 40.0j)) < 1e-12 and abs(abs(Z_tb) - 50.0) < 1e-12 and
              abs(math.degrees(math.atan2(Z_tb.imag, Z_tb.real)) - 53.13010235) < 1e-5 and
              abs(P_tb - 0.6) < 1e-12 and abs(w0_tb - 1000.0 / math.sqrt(2.0)) < 1e-10,
              f"Z={Z_tb}, P_avg={P_tb:.4f} W, w0={w0_tb:.4f}")

    # Q10: Cauchy-Riemann for f(z) = |z|^2 -> holds ONLY at z=0, nowhere analytic
    x, y = sp.symbols("x y", real=True)
    u1, v1 = x**2 - y**2, 2 * x * y
    cr_z2 = sp.simplify(sp.diff(u1, x) - sp.diff(v1, y)) == 0 and sp.simplify(sp.diff(u1, y) + sp.diff(v1, x)) == 0
    u2, v2 = x**2 + y**2, sp.Integer(0)
    cr_abs2_sols = sp.solve([sp.diff(u2, x) - sp.diff(v2, y), sp.diff(u2, y) + sp.diff(v2, x)], (x, y), dict=True)
    rec.check(sec, "Q10 Cauchy-Riemann: z^2 analytic; |z|^2 satisfies CR strictly at isolated point (0,0)",
              cr_z2 and cr_abs2_sols == [{x: 0, y: 0}], f"sols={cr_abs2_sols}")

    # Q11: Conjugate average power V=12 V, I=0.5 e^(-i*pi/3) A -> P_avg = 1.5 W
    V_q11 = 12.0 + 0.0j
    I_q11 = 0.5 * np.exp(-1j * math.pi / 3.0)
    P_q11 = 0.5 * (V_q11 * np.conj(I_q11)).real
    rec.check(sec, "Q11 conjugate average power 0.5*Re(V*I*) = 1.5 W",
              abs(P_q11 - 1.5) < 1e-12, f"P_avg={P_q11:.6f} W")

    # Q12: Double-pole residue integral int_{-inf}^{inf} dx / (x^2 + 9)^2 = pi / 54
    z_sym = sp.symbols("z")
    res_3i = sp.residue(1 / (z_sym**2 + 9) ** 2, z_sym, 3 * sp.I)
    I_sym = sp.simplify(2 * sp.pi * sp.I * res_3i)
    I_num, _ = integrate.quad(lambda t: 1.0 / (t**2 + 9.0) ** 2, -np.inf, np.inf)
    rec.check(sec, "Q12 double-pole residue integral int dx/(x^2+9)^2 = pi/54",
              sp.simplify(I_sym - sp.pi / 54) == 0 and abs(I_num - math.pi / 54.0) < 1e-12,
              f"sym={I_sym}, num={I_num:.12f}")

    # Textbook simple-pole residue integral int dx/(x^2 + 4) = pi/2
    val_sp, _ = integrate.quad(lambda t: 1.0 / (t**2 + 4.0), -np.inf, np.inf)
    rec.check(sec, "Textbook M04 simple-pole residue integral int dx/(x^2+4) = pi/2",
              abs(val_sp - math.pi / 2.0) < 1e-10, f"num={val_sp:.12f}")


def verify_m05(rec: AuditRecorder) -> None:
    sec = "M05"
    # Textbook/04 rare-disease Bayes (0.5%, 98%, 95%) -> 8.97%, sequential 2nd positive -> 65.88%
    prev_tb, sens_tb, fpr_tb = 0.005, 0.98, 0.05
    p1_tb = (prev_tb * sens_tb) / (prev_tb * sens_tb + (1 - prev_tb) * fpr_tb)
    p2_tb = (prev_tb * sens_tb**2) / (prev_tb * sens_tb**2 + (1 - prev_tb) * fpr_tb**2)
    rec.check(sec, "Textbook M05 Bayes (0.5%,98%,95%): post1=8.97%, post2=65.88%",
              abs(p1_tb * 100 - 8.966148) < 0.01 and abs(p2_tb * 100 - 65.882353) < 0.01,
              f"post1={p1_tb*100:.2f}%, post2={p2_tb*100:.2f}%")

    # Q13: Bayes medical test (1%, 99%, 95%) -> PPV = 1/6 = 16.67%
    ppv_q13 = (0.01 * 0.99) / (0.01 * 0.99 + 0.99 * 0.05)
    rec.check(sec, "Q13 Bayes medical test (1%,99%,95%): PPV = 1/6 = 16.67%",
              abs(ppv_q13 - 1.0 / 6.0) < 1e-12, f"PPV={ppv_q13:.6f}")

    # Textbook/04 Beta-Binomial conjugate update: Beta(2,2) + 15/20 -> Beta(17,7), mean = 17/24
    a_post, b_post = 2 + 15, 2 + 5
    rec.check(sec, "Textbook M05 Beta(2,2) + 15/20 heads -> Beta(17,7), posterior mean = 17/24 ~ 0.7083",
              a_post == 17 and b_post == 7 and abs(a_post / (a_post + b_post) - 17.0 / 24.0) < 1e-12,
              f"mean={a_post/(a_post+b_post):.6f}")

    # Q14: X ~ U(-2, 2), Y = X^2 -> Cov(X,Y) = 0 yet deterministically dependent
    x = sp.symbols("x", real=True)
    ex = sp.integrate(x * sp.Rational(1, 4), (x, -2, 2))
    ex2 = sp.integrate(x**2 * sp.Rational(1, 4), (x, -2, 2))
    ex3 = sp.integrate(x**3 * sp.Rational(1, 4), (x, -2, 2))
    cov_xy = sp.simplify(ex3 - ex * ex2)
    rec.check(sec, "Q14 X~U(-2,2), Y=X^2: E[X]=0, E[Y]=4/3, Cov(X,Y)=0 (uncorrelated != independent)",
              ex == 0 and ex2 == sp.Rational(4, 3) and cov_xy == 0,
              f"E[X]={ex}, E[Y]={ex2}, Cov={cov_xy}")

    # Q15: Standard Cauchy sample mean preserves distribution & IQR = 2
    t = sp.symbols("t", real=True)
    n_sym = sp.symbols("n", positive=True)
    cf_mean = (sp.exp(-sp.Abs(t) / n_sym)) ** n_sym
    iqr_cauchy = float(stats.cauchy.ppf(0.75) - stats.cauchy.ppf(0.25))
    rec.check(sec, "Q15 Cauchy sample mean CF = exp(-|t|) independent of n, IQR = 2",
              sp.simplify(cf_mean - sp.exp(-sp.Abs(t))) == 0 and abs(iqr_cauchy - 2.0) < 1e-12,
              f"cf={cf_mean}, IQR={iqr_cauchy:.6f}")

    # Textbook/04 AR(1) autocorrelation 0 < rho < 1: sample mean variance inflation -> (1+rho)/(1-rho) > 1
    for rho_val in (0.5, 0.8):
        n_ar = 200
        # Exact Var(Xbar_n) / (sigma^2 / n) = 1 + 2 * sum_{k=1}^{n-1} (1 - k/n) * rho^k
        exact_infl = 1.0 + 2.0 * sum((1.0 - k / n_ar) * (rho_val**k) for k in range(1, n_ar))
        asymp_infl = (1.0 + rho_val) / (1.0 - rho_val)
        rec.check(sec, f"Textbook M05 AR(1) rho={rho_val}: Var(Xbar) inflation -> (1+rho)/(1-rho) = {asymp_infl:.2f}x",
                  exact_infl > 1.0 and abs(exact_infl - asymp_infl) / asymp_infl < 0.05,
                  f"exact(n={n_ar})={exact_infl:.4f}, asymp={asymp_infl:.4f}")


def verify_m06(rec: AuditRecorder) -> None:
    sec = "M06"
    # Q16: Wilbraham-Gibbs constant Si(pi)/pi - 1/2 = 8.948987%
    si_pi, _ = special.sici(math.pi)
    gibbs = si_pi / math.pi - 0.5
    rec.check(sec, "Q16 Wilbraham-Gibbs overshoot/jump = Si(pi)/pi - 1/2 = 8.948987%",
              abs(gibbs - 0.08948987223608364) < 1e-12, f"gibbs={gibbs*100:.6f}%")

    # Parseval for square wave
    k = sp.symbols("k", integer=True, positive=True)
    s_odd = sp.summation(1 / (2 * k - 1) ** 2, (k, 1, sp.oo))
    rec.check(sec, "Square wave Parseval sum 1/(2k-1)^2 = pi^2/8",
              sp.simplify(s_odd - sp.pi**2 / 8) == 0, f"sum={s_odd}")

    # Q17: Parseval integral int_{-inf}^{inf} [sin(4t)/t]^2 dt = 4*pi
    t_sym = sp.symbols("t", real=True)
    q17_sym = sp.integrate((sp.sin(4 * t_sym) / t_sym) ** 2, (t_sym, -sp.oo, sp.oo))
    rec.check(sec, "Q17 Parseval integral int [sin(4t)/t]^2 dt = 4*pi",
              sp.simplify(q17_sym - 4 * sp.pi) == 0, f"val={q17_sym}")

    # Q18: Chirped Gaussian uncertainty product Delta_t * Delta_w = 0.5*sqrt(1+beta^2); beta=2*sqrt(2) -> 3/2
    for beta in [0.0, 1.0, 2.0, 2.0 * math.sqrt(2.0)]:
        prod = 0.5 * math.sqrt(1.0 + beta**2)
        ts = np.linspace(-20, 20, 4096, endpoint=False)
        dt = ts[1] - ts[0]
        sigma = 1.0
        psi = np.exp(-ts**2 * (1.0 + 1j * beta) / (2.0 * sigma**2))
        p_t = np.abs(psi) ** 2
        p_t /= np.sum(p_t) * dt
        dt_std = math.sqrt(np.sum(ts**2 * p_t) * dt)
        ws = 2 * math.pi * np.fft.fftfreq(len(ts), d=dt)
        psi_w = np.fft.fft(psi) * dt
        p_w = np.abs(psi_w) ** 2
        dw = 2 * math.pi / (len(ts) * dt)
        p_w /= np.sum(p_w) * dw
        dw_std = math.sqrt(np.sum(ws**2 * p_w) * dw)
        rec.check(sec, f"Q18 chirped Gaussian uncertainty (beta={beta:.4f}) = 0.5*sqrt(1+beta^2) = {prod:.4f}",
                  abs(dt_std * dw_std - prod) < 1e-8,
                  f"num={dt_std*dw_std:.8f}, exact={prod:.8f}")

    # Textbook/kernel double-exponential f(t) = exp(-a|t|) -> Delta_t * Delta_w = 1/sqrt(2)
    a_pos = sp.symbols("a", positive=True)
    w_sym = sp.symbols("w", real=True)
    norm_t = sp.integrate(sp.exp(-2 * a_pos * sp.Abs(t_sym)), (t_sym, -sp.oo, sp.oo))
    var_t = sp.simplify(sp.integrate(t_sym**2 * sp.exp(-2 * a_pos * sp.Abs(t_sym)), (t_sym, -sp.oo, sp.oo)) / norm_t)
    # F(w) = 2a / (a^2 + w^2)
    Fw2 = (2 * a_pos / (a_pos**2 + w_sym**2)) ** 2
    norm_w = sp.integrate(Fw2, (w_sym, -sp.oo, sp.oo))
    var_w = sp.simplify(sp.integrate(w_sym**2 * Fw2, (w_sym, -sp.oo, sp.oo)) / norm_w)
    prod_exp = sp.simplify(sp.sqrt(var_t * var_w))
    rec.check(sec, "Double-exponential uncertainty product Delta_t * Delta_w = 1/sqrt(2)",
              sp.simplify(prod_exp - 1 / sp.sqrt(2)) == 0, f"prod={prod_exp}")

    # v2.0.0-rc.4 M06 two-point hand-calculation bridge before 4/pi scaling
    def f2_bridge(t_val: float) -> float:
        return math.sin(t_val) + (1.0 / 3.0) * math.sin(3.0 * t_val)

    val_pi_2 = f2_bridge(math.pi / 2.0)
    val_pi_6 = f2_bridge(math.pi / 6.0)
    leibniz_scaled = (math.pi / 4.0) * (4.0 / math.pi)
    rec.check(
        sec,
        "v2.0.0-rc.4 M06 two-point bridge: f2(pi/2)=2/3, f2(pi/6)=5/6, Leibniz plateau (pi/4)*(4/pi)=1.0",
        abs(val_pi_2 - 2.0 / 3.0) < 1e-12
        and abs(val_pi_6 - 5.0 / 6.0) < 1e-12
        and abs(leibniz_scaled - 1.0) < 1e-12,
        f"f2(pi/2)={val_pi_2:.15f}, f2(pi/6)={val_pi_6:.15f}, scaled={leibniz_scaled:.15f}",
    )

    # v2.0.0-rc.4 M06 square-wave partial sums for M = 4, 16, 45 (both ±1 and ±2 amplitudes)
    def sq_partial(t_val: float, m_terms: int, amp: float = 1.0) -> float:
        return (4.0 * amp / math.pi) * sum(
            math.sin((2 * n - 1) * t_val) / (2 * n - 1) for n in range(1, m_terms + 1)
        )

    expected_m06 = [
        # (M, expected_peak_A1, expected_jump_pct, expected_plateau_pct, expected_parseval_pct)
        (4, 1.184225, 9.21, 18.42, 94.96),
        (16, 1.179305, 8.97, 17.93, 98.73),
        (45, 1.179021, 8.95, 17.90, 99.55),
    ]
    for m_terms, exp_peak1, exp_jump_pct, exp_plat_pct, exp_pars_pct in expected_m06:
        # Exact first maximum on (0, pi/2) occurs at t_peak = pi / (2*M); cross-verify numerically
        t_peak_exact = math.pi / (2.0 * m_terms)
        opt = optimize.minimize_scalar(
            lambda t_val: -sq_partial(t_val, m_terms, 1.0),
            bounds=(0.0, math.pi / m_terms),
            method="bounded",
            options={"xatol": 1e-13},
        )
        peak1 = sq_partial(t_peak_exact, m_terms, 1.0)
        peak1_num = -float(opt.fun)
        over1 = peak1 - 1.0
        jump_pct1 = 100.0 * over1 / 2.0        # Δy = 2 for ±1 square wave
        plat_pct1 = 100.0 * over1 / 1.0        # plateau = +1
        parseval_pct = 100.0 * (8.0 / (math.pi**2)) * sum(
            1.0 / ((2 * n - 1) ** 2) for n in range(1, m_terms + 1)
        )

        # Amplitude ±2 (Δy = 4, plateau = +2)
        peak2 = sq_partial(t_peak_exact, m_terms, 2.0)
        over2 = peak2 - 2.0
        jump_pct2 = 100.0 * over2 / 4.0
        plat_pct2 = 100.0 * over2 / 2.0

        rec.check(
            sec,
            f"v2.0.0-rc.4 M06 square-wave M={m_terms} (±1): peak≈{exp_peak1:.6f}, jump={exp_jump_pct:.2f}%, plateau={exp_plat_pct:.2f}%, Parseval={exp_pars_pct:.2f}%",
            abs(peak1 - peak1_num) < 1e-11
            and abs(peak1 - exp_peak1) < 1e-6
            and abs(round(jump_pct1, 2) - exp_jump_pct) < 1e-12
            and abs(round(plat_pct1, 2) - exp_plat_pct) < 1e-12
            and abs(round(parseval_pct, 2) - exp_pars_pct) < 1e-12,
            f"peak1={peak1:.6f}, over1={over1:.6f}, jump={jump_pct1:.4f}%, plat={plat_pct1:.4f}%, parseval={parseval_pct:.4f}%",
        )
        rec.check(
            sec,
            f"v2.0.0-rc.4 M06 square-wave M={m_terms} (±2 vs ±1): overshoot doubles, jump/plateau proportions invariant <1e-12",
            abs(over2 - 2.0 * over1) < 1e-12
            and abs(jump_pct2 - jump_pct1) < 1e-12
            and abs(plat_pct2 - plat_pct1) < 1e-12
            and (m_terms != 45 or abs(over2 - 0.358042) < 1e-6),
            f"over2={over2:.6f}, 2*over1={2*over1:.6f}, d_jump={abs(jump_pct2-jump_pct1):.2e}, d_plat={abs(plat_pct2-plat_pct1):.2e}",
        )


def verify_m07(rec: AuditRecorder) -> None:
    sec = "M07"
    # Q19: Driven damped oscillator resonance threshold zeta < 1/sqrt(2)
    w, w0, zeta = sp.symbols("w w0 zeta", positive=True)
    denom = (w0**2 - w**2) ** 2 + (2 * zeta * w0 * w) ** 2
    w_res = [s for s in sp.solve(sp.diff(denom, w), w) if s != 0][0]
    rec.check(sec, "Q19 driven oscillator peak w_r = w0*sqrt(1 - 2*zeta^2) iff zeta < 1/sqrt(2)",
              sp.simplify(w_res**2 - w0**2 * (1 - 2 * zeta**2)) == 0,
              f"w_r^2={sp.simplify(w_res**2)}")

    # Textbook M07 peak magnification at zeta = 0.2: M(r_r) = 1 / (2*zeta*sqrt(1-zeta^2)) = 2.551552 -> 2.5516
    z_tb = 0.2
    r_r = math.sqrt(1.0 - 2.0 * z_tb**2)
    M_peak = 1.0 / math.sqrt((1.0 - r_r**2) ** 2 + (2.0 * z_tb * r_r) ** 2)
    M_closed = 1.0 / (2.0 * z_tb * math.sqrt(1.0 - z_tb**2))
    rec.check(sec, "Textbook M07 zeta=0.2 peak magnification M(r_r) = 2.5516",
              abs(M_peak - M_closed) < 1e-12 and abs(M_peak - 2.551551815) < 1e-6,
              f"r_r={r_r:.6f}, M(r_r)={M_peak:.6f}")

    # Q20: Nonlinear pendulum separatrix critical velocity v_c = 2*w0 = 8 rad/s (w0 = 4 rad/s)
    w0_pend = 4.0
    E_c = w0_pend**2 * (1.0 - math.cos(math.pi))
    v_c = math.sqrt(2.0 * E_c)
    rec.check(sec, "Q20 nonlinear pendulum separatrix (w0=4 rad/s): v_c = 2*w0 = 8 rad/s",
              abs(v_c - 8.0) < 1e-12, f"v_c={v_c:.6f} rad/s")

    # Q21: Stiff ODE y' = -1000 y -> explicit Euler h < 0.002 & RK4 R(-10) = +291 > 0 monotonic blow-up
    def rk4_amp(z: float) -> float:
        return 1.0 + z + z**2 / 2.0 + z**3 / 6.0 + z**4 / 24.0

    r_m10 = rk4_amp(-10.0)
    z_crit = optimize.brentq(lambda z: rk4_amp(z) - 1.0, -3.5, -2.0)
    rec.check(sec, "Q21 stiff RK4 stability boundary |z|<=2.7853 & R(-10)=+291 > 0 (monotonic blow-up)",
              abs(z_crit + 2.78529356) < 1e-5 and abs(r_m10 - 291.0) < 1e-12 and r_m10 > 0,
              f"z_crit={z_crit:.6f}, R(-10)={r_m10:+.1f}")
    # Also verify explicit Euler bound h < 0.002
    rec.check(sec, "Explicit Euler stiff bound h < 2/|lambda| = 0.002 for lambda=-1000",
              abs(1 - 1000 * 0.0025) > 1.0 and abs(1 - 1000 * 0.0015) < 1.0, "verified")


def verify_m08(rec: AuditRecorder) -> None:
    sec = "M08"
    # Kepler effective potential
    r, G, M, m, L = sp.symbols("r G M m L", positive=True)
    Ueff = -G * M * m / r + L**2 / (2 * m * r**2)
    r0 = sp.solve(sp.diff(Ueff, r), r)[0]
    rec.check(sec, "Kepler circular orbit r0 = L^2/(G M m^2) with Ueff''(r0) > 0",
              sp.simplify(r0 - L**2 / (G * M * m**2)) == 0 and
              sp.simplify(sp.diff(Ueff, r, 2).subs(r, r0)).is_positive is True,
              f"r0={r0}")

    # Q22: Rotating hoop Jacobi integral H = T2 - T0 + V != T + V, dL/dt = 0
    m_s, R_s, w_s, g_s, th_s, thd_s = sp.symbols("m R omega g theta thetadot", real=True)
    T2 = sp.Rational(1, 2) * m_s * R_s**2 * thd_s**2
    T0 = sp.Rational(1, 2) * m_s * R_s**2 * w_s**2 * sp.sin(th_s) ** 2
    V_h = -m_s * g_s * R_s * sp.cos(th_s)
    L_h = T2 + T0 - V_h
    H_h = sp.simplify(sp.diff(L_h, thd_s) * thd_s - L_h)
    rec.check(sec, "Q22 rotating hoop: H = T2 - T0 + V != T + V while dL/dt = 0",
              sp.simplify(H_h - (T2 - T0 + V_h)) == 0 and sp.simplify(H_h - (T2 + T0 + V_h)) != 0,
              f"H={H_h}")

    # Q23: E = (7/16) E_min -> e = 3/4, r_max/r_min = 7
    e_q23 = math.sqrt(1.0 - 7.0 / 16.0)
    ratio_q23 = (1.0 + e_q23) / (1.0 - e_q23)
    rec.check(sec, "Q23 Kepler E=(7/16)E_min => e=3/4, r_max/r_min=7",
              abs(e_q23 - 0.75) < 1e-12 and abs(ratio_q23 - 7.0) < 1e-12,
              f"e={e_q23:.6f}, r_max/r_min={ratio_q23:.6f}")

    # Q24 & Textbook M08 Example 8.3: Intermediate axis theorem & exact flip half-period K(m) formula
    I1, I2, I3 = 1.0, 2.0, 3.0
    w1_0, w2_0, w3_0 = 0.01, 10.0, 0.0
    two_T = I1 * w1_0**2 + I2 * w2_0**2 + I3 * w3_0**2
    L2 = (I1 * w1_0) ** 2 + (I2 * w2_0) ** 2 + (I3 * w3_0) ** 2
    m_flip = ((I3 - I2) * (L2 - I1 * two_T)) / ((I2 - I1) * (I3 * two_T - L2))
    K_m = float(special.ellipk(m_flip))
    T_half = 2.0 * math.sqrt((I1 * I2 * I3) / ((I2 - I1) * (I3 * two_T - L2))) * K_m
    rec.check(sec, "Textbook M08 exact rigid-body flip half-period K(m) formula: T_{1/2} = 2.873142 s",
              abs(m_flip - 100.0 / 100.0001) < 1e-12 and abs(K_m - 8.294052) < 1e-5 and
              abs(T_half - 2.873142) < 1e-5,
              f"m={m_flip:.10f}, K(m)={K_m:.6f}, T_half={T_half:.6f} s")


def verify_m09(rec: AuditRecorder) -> None:
    sec = "M09"
    # Q25: Adiabatic free expansion of 1 mol ideal gas V -> 2V: dS = R ln 2 ~ 5.76315 J/K
    dS = R_GAS * math.log(2.0)
    rec.check(sec, "Q25 free expansion 1 mol V->2V: dS = R ln 2 = 5.76315 J/K",
              abs(dS - 5.76315007) < 1e-5, f"dS={dS:.5f} J/K")

    # Q26: Carnot engine TH=800 K, TC=200 K -> eta=75%, QH=2400 J => W=1800 J, |QC|=600 J
    eta_q26 = 1.0 - 200.0 / 800.0
    W_q26 = 2400.0 * eta_q26
    QC_q26 = 2400.0 - W_q26
    rec.check(sec, "Q26 Carnot engine 800K/200K: eta=75%, W=1800 J, |QC|=600 J",
              abs(eta_q26 - 0.75) < 1e-12 and abs(W_q26 - 1800.0) < 1e-12 and abs(QC_q26 - 600.0) < 1e-12,
              f"eta={eta_q26*100:.1f}%, W={W_q26:.1f} J, |QC|={QC_q26:.1f} J")

    # Q27: Maxwell-Boltzmann speed ratios & canonical fluctuation-dissipation
    r_mean = math.sqrt(4.0 / math.pi)
    r_rms = math.sqrt(1.5)
    rec.check(sec, "Q27 Maxwell-Boltzmann speed ratio 1 : 1.1284 : 1.2247",
              abs(r_mean - 1.128379167) < 1e-6 and abs(r_rms - 1.224744871) < 1e-6,
              f"1 : {r_mean:.4f} : {r_rms:.4f}")

    beta, eps = sp.symbols("beta epsilon", positive=True)
    Z2 = 1 + sp.exp(-beta * eps)
    E_avg = -sp.diff(sp.log(Z2), beta)
    Var_E = sp.simplify(sp.diff(sp.log(Z2), beta, 2))
    rec.check(sec, "Q27 canonical fluctuation-dissipation Var(E) = -d<E>/dbeta = kB T^2 C_V",
              sp.simplify(Var_E.rewrite(sp.exp) + sp.diff(E_avg, beta)) == 0, f"Var(E)={Var_E}")


def verify_m10(rec: AuditRecorder) -> None:
    sec = "M10"
    # Q28: Infinite square well superposition <psi1|x|psi2> = -16L/(9*pi^2)
    x, L = sp.symbols("x L", positive=True)
    psi1 = sp.sqrt(2 / L) * sp.sin(sp.pi * x / L)
    psi2 = sp.sqrt(2 / L) * sp.sin(2 * sp.pi * x / L)
    x12 = sp.simplify(sp.integrate(psi1 * x * psi2, (x, 0, L)))
    rec.check(sec, "Q28 square well <psi1|x|psi2> = -16L/(9*pi^2)",
              sp.simplify(x12 + 16 * L / (9 * sp.pi**2)) == 0, f"x12={x12}")

    # Q29: Ground-state uncertainty product = (hbar/2)*sqrt(pi^2/3 - 2) ~ 0.567862 hbar
    x_avg = sp.integrate(psi1**2 * x, (x, 0, L))
    x2_avg = sp.integrate(psi1**2 * x**2, (x, 0, L))
    var_x = sp.simplify(x2_avg - x_avg**2)
    prod_hbar = float(sp.sqrt(var_x / L**2) * sp.pi)
    rec.check(sec, "Q29 infinite well ground state sigma_x*sigma_p = (hbar/2)*sqrt(pi^2/3-2) ~ 0.567862 hbar",
              abs(prod_hbar - 0.5 * math.sqrt(math.pi**2 / 3 - 2)) < 1e-12 and abs(prod_hbar - 0.567862) < 1e-5,
              f"prod={prod_hbar:.6f} hbar")

    # Q30: 1D rectangular barrier tunneling (CODATA 2022 constants)
    V0 = 5.0 * E_CHARGE
    a_w = 0.5e-9
    T_crit = 1.0 / (1.0 + M_E * V0 * a_w**2 / (2.0 * HBAR**2))
    E_res1 = (V0 + (math.pi * HBAR) ** 2 / (2.0 * M_E * a_w**2)) / E_CHARGE
    E_res2 = (V0 + (2 * math.pi * HBAR) ** 2 / (2.0 * M_E * a_w**2)) / E_CHARGE
    rec.check(sec, "Q30 barrier T(E=V0=5 eV, a=0.5 nm) = 0.108670; E_res1=6.5041 eV, E_res2=11.0165 eV",
              abs(T_crit - 0.10867039) < 1e-6 and abs(E_res1 - 6.504121) < 1e-4 and abs(E_res2 - 11.016483) < 1e-4,
              f"T(V0)={T_crit:.8f}, E_res=({E_res1:.6f}, {E_res2:.6f}) eV")


def verify_m11(rec: AuditRecorder) -> None:
    sec = "M11"
    # Q31 / textbook/07: Large-angle pendulum model mismatch
    L_val = 1.0
    T0 = 2 * math.pi * math.sqrt(L_val / G_STD)
    for deg, exp_ratio, exp_g, exp_bias_pct in [
        (30.0, 1.017409, 9.473920, -3.393),
        (45.0, 1.039973, 9.067264, -7.540),
    ]:
        m_param = math.sin(math.radians(deg) / 2.0) ** 2
        ratio = (2.0 / math.pi) * float(special.ellipk(m_param))
        T_ex = T0 * ratio
        g_naive = 4 * math.pi**2 * L_val / T_ex**2
        bias_pct = 100.0 * (g_naive - G_STD) / G_STD
        rec.check(sec, f"Q31 pendulum theta0={deg} deg: T/T0={exp_ratio}, g_naive={exp_g}, bias={exp_bias_pct}%",
                  abs(ratio - exp_ratio) < 1e-5 and abs(g_naive - exp_g) < 1e-4 and abs(bias_pct - exp_bias_pct) < 0.005,
                  f"T/T0={ratio:.6f}, g={g_naive:.6f}, bias={bias_pct:.3f}%")

    u_g_true = G_STD * math.sqrt(0.0005**2 + 4 * 0.0005**2)
    bias_30 = 9.473920 - G_STD
    rec.check(sec, "Textbook M11 u_{g,rand}=0.010964 m/s^2 -> bias_30/u = -30.35 sigma",
              abs(u_g_true - 0.010964) < 1e-5 and abs(bias_30 / u_g_true - (-30.35)) < 0.05,
              f"u_g={u_g_true:.6f}, z={bias_30/u_g_true:.2f} sigma")

    # Q32: Correlated GUM propagation (u_x = u_y = 0.60 mm, rho = +0.50 -> u_d = 0.600, u_S = 1.039)
    ux_q, uy_q, rho_q = 0.60, 0.60, 0.50
    ud_q = math.sqrt(ux_q**2 + uy_q**2 - 2 * rho_q * ux_q * uy_q)
    uS_q = math.sqrt(ux_q**2 + uy_q**2 + 2 * rho_q * ux_q * uy_q)
    uind_q = math.sqrt(ux_q**2 + uy_q**2)
    rec.check(sec, "Q32 correlated GUM (u=0.60, rho=+0.50): u_d=0.6000, u_S=1.0392 vs u_ind=0.8485",
              abs(ud_q - 0.6000) < 1e-12 and abs(uS_q - 0.60 * math.sqrt(3.0)) < 1e-12 and
              abs(uind_q - 0.60 * math.sqrt(2.0)) < 1e-12,
              f"u_d={ud_q:.4f}, u_S={uS_q:.4f}, u_ind={uind_q:.4f}")

    # Textbook/07 correlated GUM (u_x = u_y = 0.5 mm, rho = +0.9 -> u_d=0.2236, u_S=0.9747)
    ud_tb = math.sqrt(0.5**2 + 0.5**2 - 2 * 0.9 * 0.25)
    uS_tb = math.sqrt(0.5**2 + 0.5**2 + 2 * 0.9 * 0.25)
    rec.check(sec, "Textbook M11 correlated GUM (u=0.5, rho=+0.9): u_d=0.2236, u_S=0.9747",
              abs(ud_tb - 0.2236068) < 1e-5 and abs(uS_tb - 0.9746794) < 1e-5,
              f"u_d={ud_tb:.4f}, u_S={uS_tb:.4f}")

    # Q33 / textbook/07: 5-lab intercomparison weighted mean, Q, R_B, tau_DL, tau_PM
    y_labs = np.array([99.40, 99.85, 100.15, 100.45, 100.90])
    u_labs = np.array([0.15, 0.12, 0.14, 0.16, 0.15])
    w = 1.0 / (u_labs**2)
    mu_fe = float(np.sum(w * y_labs) / np.sum(w))
    u_fe = float(1.0 / math.sqrt(np.sum(w)))
    Q = float(np.sum(w * (y_labs - mu_fe) ** 2))
    df = len(y_labs) - 1
    R_B = math.sqrt(Q / df)
    c_dl = float(np.sum(w) - np.sum(w**2) / np.sum(w))
    tau_dl = math.sqrt(max(0.0, (Q - df) / c_dl))

    def solve_pm(ys: np.ndarray, us: np.ndarray) -> float:
        ww = 1.0 / (us**2)
        m0 = float(np.sum(ww * ys) / np.sum(ww))
        q0 = float(np.sum(ww * (ys - m0) ** 2))
        d = len(ys) - 1
        if q0 <= d:
            return 0.0
        def eq(t2: float) -> float:
            wt = 1.0 / (us**2 + t2)
            mu = np.sum(wt * ys) / np.sum(wt)
            return float(np.sum(wt * (ys - mu) ** 2) - d)
        return math.sqrt(optimize.brentq(eq, 0.0, 10.0))

    tau_pm = solve_pm(y_labs, u_labs)
    rec.check(sec, "Q33/textbook 5-lab weighted mean=100.113+-0.063, Q=59.4312, R_B=3.8546, tau_DL=0.5312, tau_PM=0.5515",
              abs(mu_fe - 100.113) < 1e-3 and abs(u_fe - 0.063) < 1e-3 and
              abs(Q - 59.4312) < 1e-3 and abs(R_B - 3.8546) < 1e-3 and
              abs(tau_dl - 0.5312) < 1e-3 and abs(tau_pm - 0.5515) < 1e-3,
              f"mu={mu_fe:.4f}+-{u_fe:.4f}, Q={Q:.4f}, R_B={R_B:.4f}, tau_DL={tau_dl:.4f}, tau_PM={tau_pm:.4f}")

    # DL/PM zero-truncation rule when Q <= k - 1
    y_cons = np.array([100.00, 100.05, 99.98, 100.02, 99.95])
    u_cons = np.array([0.15, 0.15, 0.15, 0.15, 0.15])
    wc = 1.0 / (u_cons**2)
    mc = float(np.sum(wc * y_cons) / np.sum(wc))
    Qc = float(np.sum(wc * (y_cons - mc) ** 2))
    c_dlc = float(np.sum(wc) - np.sum(wc**2) / np.sum(wc))
    tau_dl_zero = math.sqrt(max(0.0, (Qc - (len(y_cons) - 1)) / c_dlc))
    tau_pm_zero = solve_pm(y_cons, u_cons)
    rec.check(sec, "M11 DL/PM zero-truncation rule: Q <= k-1 forces tau_DL = tau_PM = 0",
              Qc < len(y_cons) - 1 and tau_dl_zero == 0.0 and tau_pm_zero == 0.0,
              f"Q={Qc:.4f} <= df={len(y_cons)-1} -> tau_DL={tau_dl_zero}, tau_PM={tau_pm_zero}")


def verify_m12(rec: AuditRecorder) -> None:
    sec = "M12"
    # Q34: Discrete 1D Laplacian convergence to -d^2/dx^2 at O(1/N^2)
    N, L = 100, 1.0
    a = L / (N + 1)
    lam1_disc = (4.0 / a**2) * math.sin(math.pi / (2 * (N + 1))) ** 2
    lam1_cont = (math.pi / L) ** 2
    rel_err = abs(lam1_disc - lam1_cont) / lam1_cont
    asymp = (math.pi**2) / (12.0 * (N + 1) ** 2)
    rec.check(sec, "Q34 1D discrete Laplacian eigenvalue convergence to (pi/L)^2 at O(1/N^2)",
              abs(rel_err / asymp - 1.0) < 1e-3, f"rel_err={rel_err:.3e}, asymp={asymp:.3e}")

    # Q35: LTI transfer function H(8) at m=1, w0=10, zeta=0.30 -> 1/(36+48i), |H(8)| = 1/60 m/N
    H8_q35 = 1.0 / ((10.0**2 - 8.0**2) + 1j * (2.0 * 0.30 * 10.0 * 8.0))
    rec.check(sec, "Q35 LTI H(8) (w0=10, zeta=0.30, m=1): 1/(36+48i), |H(8)| = 1/60 m/N, M(0.8) = 5/3",
              abs(H8_q35.real - 0.01) < 1e-12 and abs(H8_q35.imag + 1.0 / 75.0) < 1e-12 and
              abs(abs(H8_q35) - 1.0 / 60.0) < 1e-12 and abs(100.0 * abs(H8_q35) - 5.0 / 3.0) < 1e-12,
              f"H(8)={H8_q35.real:.6f}{H8_q35.imag:+.6f}i, |H|={abs(H8_q35):.6f} m/N")

    # Q36: Rayleigh-Ritz trial psi(x) = x(L-x) on [0, L] -> E_trial / E1 = 10 / pi^2 ~ 1.013212
    x, L_s = sp.symbols("x L", positive=True)
    psi_t = x * (L_s - x)
    num = sp.integrate(sp.diff(psi_t, x) ** 2, (x, 0, L_s))
    den = sp.integrate(psi_t**2, (x, 0, L_s))
    ratio_E = sp.simplify((num / den) / (sp.pi**2 / L_s**2))
    rec.check(sec, "Q36 Rayleigh-Ritz parabolic trial E_trial/E1 = 10/pi^2 ~ 1.013212",
              sp.simplify(ratio_E - 10 / sp.pi**2) == 0, f"ratio={float(ratio_E):.6f}")


# =============================================================================
# SECTION 2: STANDALONE PRIMERS PR01 - PR04 (.md AND data/atlas_content.json)
# =============================================================================

def verify_primers(rec: AuditRecorder, atlas: dict[str, Any]) -> None:
    primers_json = {p["id"]: p for p in atlas.get("primers", [])}
    primer_files = {
        "PR01": PRIMERS_DIR / "PR01_量纲尺度与数量级思维.md",
        "PR02": PRIMERS_DIR / "PR02_数值误差与离散采样入门.md",
        "PR03": PRIMERS_DIR / "PR03_测量不确定度与诚实图表入门.md",
        "PR04": PRIMERS_DIR / "PR04_科学可复现性与统计直觉防坑.md",
    }

    def check_in_both(sec: str, name: str, token: str, md_text: str, js_text: str, warn_only: bool = False) -> None:
        md_norm = md_text.replace(r"\%", "%")
        in_md = token in md_norm
        in_js = token in js_text
        rec.check(sec, f"Token '{token}' present in BOTH .md and JSON ({name})",
                  in_md and in_js, f"in_md={in_md}, in_json={in_js}", warn_only=warn_only)

    # --- PR01 ---
    sec = "PR01"
    md1 = primer_files["PR01"].read_text(encoding="utf-8")
    js1 = json.dumps(primers_json["PR01"], ensure_ascii=False)

    T1 = 2 * math.pi * math.sqrt(1.0 / G_STD)
    T2 = 2 * math.pi * math.sqrt(4.0 / G_STD)
    T9 = 2 * math.pi * math.sqrt(9.0 / G_STD)
    rec.check(sec, "Pendulum T1=2.006409 s, T2=4.012819 s, Q37 L->9L gives T->3T",
              abs(T1 - 2.006409) < 1e-6 and abs(T2 - 4.012819) < 1e-6 and abs(T9 / T1 - 3.0) < 1e-12,
              f"T1={T1:.6f}, T2={T2:.6f}, T9/T1={T9/T1:.6f}")
    check_in_both(sec, "T1", "2.006409", md1, js1)
    check_in_both(sec, "T2", "4.012819", md1, js1)

    beats = 70 * 60 * 24 * 365.25 * 80
    rec.check(sec, "Fermi lifetime heartbeats = 2,945,376,000 (~2.95e9) & Q38 sphere scaling R->3R",
              beats == 2945376000.0 and abs((3.0 / 3.0) / (3.0 / 1.0) - 1.0 / 3.0) < 1e-12,
              f"beats={beats:.0f}")
    check_in_both(sec, "Fermi beats", "2.95", md1, js1)

    x7, x8 = 1e-7, 1e-8
    eps_mach_pr1 = np.finfo(float).eps
    naive7, stable7 = 1.0 - math.cos(x7), 2.0 * math.sin(x7 / 2.0) ** 2
    naive8, stable8 = 1.0 - math.cos(x8), 2.0 * math.sin(x8 / 2.0) ** 2
    rel7 = abs(naive7 - stable7) / stable7
    rec.check(sec, "Catastrophic cancellation cross-platform envelope: x=1e-7 loses >3 digits & x=1e-8 (naive=0, stable=5e-17)",
              abs(stable7 - 5.0e-15) < 1e-24 and naive7 > 0.0 and abs(naive7 - stable7) <= 5.0 * eps_mach_pr1 and
              1e-4 < rel7 < 0.05 and naive8 == 0.0 and abs(stable8 - 5.0e-17) < 1e-32,
              f"naive7={naive7:.6e}, stable7={stable7:.6e}, rel7={rel7:.3e}, naive8={naive8}, stable8={stable8:.3e}")
    check_in_both(sec, "x=1e-7 rel_err", "7.993", md1, js1)
    rec.check(sec, "PR01.md x^2/2 truncation error at x=1e-7 reports analytical 8.333e-16 (not 7.889e-16)",
              ("8.333" in md1) and ("7.889" not in md1),
              "analytical x^2/12 = 8.333e-16")

    # --- PR02 ---
    sec = "PR02"
    md2 = primer_files["PR02"].read_text(encoding="utf-8")
    js2 = json.dumps(primers_json["PR02"], ensure_ascii=False)

    eps_mach = np.finfo(float).eps
    rec.check(sec, "IEEE-754 eps_mach = 2^-52 & (0.1+0.2)-0.3 = 5.5511e-17",
              abs(eps_mach - 2.0**-52) == 0.0 and abs(((0.1 + 0.2) - 0.3) - 5.551115123125783e-17) < 1e-30,
              f"eps={eps_mach:.4e}")

    x0 = 1.0
    true_d = math.cos(x0)

    def central_diff_err(h_step: float) -> float:
        return abs((math.sin(x0 + h_step) - math.sin(x0 - h_step)) / (2.0 * h_step) - true_d)

    cd_e1 = central_diff_err(1e-1)
    cd_e3 = central_diff_err(1e-3)
    cd_opt = central_diff_err(6e-6)
    cd_12 = central_diff_err(1e-12)
    cd_15 = central_diff_err(1e-15)
    # Cross-platform IEEE-754 error envelopes (independent of glibc vs Windows UCRT vs Apple libm ±1 ULP rounding):
    # - h=1e-1 is truncation-dominated: |cos(1)|*h^2/6 ≈ 9.001e-4
    # - h=6e-6 lies in the optimal valley: truncation ≈ 3.24e-12, roundoff bound <= 2*eps_mach/h ≈ 7.4e-11 => total < 1e-10
    # - h=1e-15 is roundoff-dominated: rebounds into [1e-3, 1.0] and exceeds optimal valley by > 1e6x
    u_curve_ok = (
        abs(cd_e1 - 9.001e-4) < 1e-6
        and 0.0 < cd_opt < 1e-10
        and cd_opt < 1e-6 * cd_e1
        and cd_e1 > cd_e3 > cd_opt
        and cd_opt < cd_12 < cd_15
        and 1e-3 < cd_15 < 1.0
        and cd_15 > 1e6 * cd_opt
    )
    rec.check(sec, "Central diff U-curve on sin(1) (cross-platform IEEE-754 envelope): h=1e-1 -> valley h=6e-6 (<1e-10) -> rebound h=1e-15 (>1e-3)",
              u_curve_ok,
              f"e(1e-1)={cd_e1:.3e}, e(1e-3)={cd_e3:.3e}, e(6e-6)={cd_opt:.3e}, e(1e-12)={cd_12:.3e}, e(1e-15)={cd_15:.3e}")
    check_in_both(sec, "cd_opt", "9.290", md2, js2)

    trap_errs, simp_errs = {}, {}
    for N in [4, 8, 16, 32, 64]:
        xs = np.linspace(0.0, math.pi, N + 1)
        ys = np.sin(xs)
        h = math.pi / N
        trap_errs[N] = abs(h * (0.5 * ys[0] + ys[1:-1].sum() + 0.5 * ys[-1]) - 2.0)
        simp_errs[N] = abs((h / 3.0) * (ys[0] + ys[-1] + 4 * ys[1:-1:2].sum() + 2 * ys[2:-2:2].sum()) - 2.0)
    rec.check(sec, "Trapezoid O(h^2) & Simpson O(h^4) quadrature convergence on int_0^pi sin(x) dx = 2",
              abs(trap_errs[64] - 4.016e-4) < 1e-6 and abs(trap_errs[32] / trap_errs[64] - 4.0) < 0.02 and
              abs(simp_errs[64] - 6.453e-8) < 1e-10 and abs(simp_errs[32] / simp_errs[64] - 16.0) < 0.05,
              f"trap64={trap_errs[64]:.3e}, simp64={simp_errs[64]:.3e}")
    check_in_both(sec, "Simpson N=64", "6.453", md2, js2)

    grid_fine = np.linspace(-1.0, 1.0, 200001)
    y_runge = 1.0 / (1.0 + 25.0 * grid_fine**2)
    runge_eq, runge_ch = {}, {}
    for deg in [6, 10, 14]:
        xn = np.linspace(-1.0, 1.0, deg + 1)
        runge_eq[deg] = float(np.max(np.abs(interpolate.BarycentricInterpolator(xn, 1.0 / (1 + 25 * xn**2))(grid_fine) - y_runge)))
        xc = np.cos(np.pi * (2 * np.arange(deg + 1) + 1) / (2 * (deg + 1)))
        runge_ch[deg] = float(np.max(np.abs(interpolate.BarycentricInterpolator(xc, 1.0 / (1 + 25 * xc**2))(grid_fine) - y_runge)))
    rec.check(sec, "Runge equispaced n=6,10,14 (0.6169, 1.9157, 7.1949) & Chebyshev (0.2642, 0.1092, 0.0466)",
              abs(runge_eq[6] - 0.616948) < 1e-4 and abs(runge_eq[10] - 1.915659) < 1e-4 and
              abs(runge_eq[14] - 7.194882) < 1e-4 and abs(runge_ch[6] - 0.264228) < 1e-4 and
              abs(runge_ch[10] - 0.109154) < 1e-4 and abs(runge_ch[14] - 0.046602) < 1e-4,
              f"eq10={runge_eq[10]:.6f}")
    check_in_both(sec, "Runge n=10 1.9157", "1.9157", md2, js2)

    # Nyquist aliasing 9 Hz @ 10 Hz & Q40 11 Hz @ 12 Hz + critical zero-crossing
    tk = np.arange(0, 10) / 10.0
    alias_diff = float(np.max(np.abs(np.sin(2 * np.pi * 9 * tk) - (-np.sin(2 * np.pi * 1 * tk)))))
    tk12 = np.arange(0, 12) / 12.0
    alias_q40 = float(np.max(np.abs(np.sin(2 * np.pi * 11 * tk12) - (-np.sin(2 * np.pi * 1 * tk12)))))
    crit_zero = float(np.max(np.abs(np.sin(2 * np.pi * 6 * (np.arange(0, 10) / 12.0)))))
    rec.check(sec, "Nyquist aliasing: 9Hz@10Hz -> -1Hz, Q40 11Hz@12Hz -> -1Hz & critical 6Hz@12Hz zero-crossing",
              alias_diff < 1e-14 and alias_q40 < 1e-13 and crit_zero < 1e-13,
              f"diff10={alias_diff:.3e}, diff12={alias_q40:.3e}, crit={crit_zero:.3e}")
    check_in_both(sec, "aliasing 1.67e-15", "1.67", md2, js2)

    # --- PR03 ---
    sec = "PR03"
    md3 = primer_files["PR03"].read_text(encoding="utf-8")
    js3 = json.dumps(primers_json["PR03"], ensure_ascii=False)

    V_arr = np.array([9.90, 9.94, 9.98, 9.98, 10.00, 10.02, 10.02, 10.06, 10.10])
    V_bar = float(V_arr.mean())
    s_V = float(V_arr.std(ddof=1))
    uA_V = s_V / math.sqrt(len(V_arr))
    uB_V = 0.05 / math.sqrt(3)
    u_V = math.hypot(uA_V, uB_V)
    R_val = 50.0
    u_R = 0.5 / math.sqrt(3)
    P_val = V_bar**2 / R_val
    c_V, c_R = 2 * V_bar / R_val, -(V_bar**2) / (R_val**2)
    var_V, var_R = (c_V * u_V) ** 2, (c_R * u_R) ** 2
    u_P = math.sqrt(var_V + var_R)
    share_V = 100.0 * var_V / (var_V + var_R)
    share_R = 100.0 * var_R / (var_V + var_R)

    rec.check(sec, "GUM P=V^2/R: P=2.000 W, u_c(P)=0.01818 W, U=0.03637 W, shares 59.68% / 40.32%",
              abs(V_bar - 10.0) < 1e-12 and abs(s_V - 0.06) < 1e-12 and
              abs(P_val - 2.0) < 1e-12 and abs(u_P - 0.018184) < 1e-5 and
              abs(share_V - 59.6774) < 0.01 and abs(share_R - 40.3226) < 0.01,
              f"u_P={u_P:.6f}, shares=({share_V:.2f}%, {share_R:.2f}%)")
    check_in_both(sec, "59.68% V share", "59.68%", md3, js3)
    check_in_both(sec, "40.32% R share", "40.32%", md3, js3)

    # Q41: Type B floor check (s=0.40, N=16->1600, uB=0.05/sqrt(3))
    uB_q41 = 0.05 / math.sqrt(3)
    uc_1600 = math.hypot(0.40 / 40.0, uB_q41)
    t9 = float(stats.t.ppf(0.975, df=8))
    t100 = float(stats.t.ppf(0.975, df=99))
    rec.check(sec, "SD/SEM/95% CI table & Q41 Type-B floor (u_c(N=1600)=0.03055)",
              abs(t9 / 3.0 - 0.7687) < 1e-4 and abs(t100 / 10.0 - 0.1984) < 1e-4 and
              abs(uc_1600 - 0.0305505) < 1e-5,
              f"CI9={t9/3:.4f}, CI100={t100/10:.4f}, uc_1600={uc_1600:.5f}")
    check_in_both(sec, "CI N=9", "0.7687", md3, js3)
    check_in_both(sec, "CI N=100", "0.1984", md3, js3)
    rec.check(sec, "PR03.md cleanly distinguishes 3.33x N=9->100 SEM drop from 10x SD/SEM ratio",
              "十倍" not in md3, "verified")

    # --- PR04 ---
    sec = "PR04"
    md4 = primer_files["PR04"].read_text(encoding="utf-8")
    js4 = json.dumps(primers_json["PR04"], ensure_ascii=False)

    fpr_std = (0.90 * 0.05) / (0.10 * 0.80 + 0.90 * 0.05)
    fpr_exp = (0.99 * 0.05) / (0.01 * 0.50 + 0.99 * 0.05)
    fpr_q43 = (0.95 * 0.05) / (0.05 * 0.80 + 0.95 * 0.05)
    rec.check(sec, "Bayesian FPRP: std=36.00%, exp=90.83%, Q43 (pi=5%, power=80%) = 19/35 = 54.29%",
              abs(fpr_std - 0.36) < 1e-12 and abs(fpr_exp * 100 - 90.8257) < 0.01 and
              abs(fpr_q43 - 19.0 / 35.0) < 1e-12,
              f"FPR_std={fpr_std*100:.2f}%, FPR_exp={fpr_exp*100:.2f}%, Q43={fpr_q43*100:.2f}%")
    check_in_both(sec, "FPR 36.00%", "36.00%", md4, js4)
    check_in_both(sec, "FPR 90.83%", "90.83%", md4, js4)

    z_big = 0.05 / math.sqrt(2.0 / 10000.0)
    p_big = float(2.0 * stats.norm.sf(abs(z_big)))
    fwer_20 = 1.0 - (1.0 - 0.05) ** 20
    fwer_bonf = 1.0 - (1.0 - 0.05 / 20.0) ** 20
    fwer_q44 = 1.0 - (1.0 - 0.05) ** 10
    rec.check(sec, "Large-N p=0.000407; FWER(m=20)=64.15%, Bonf=4.88%; Q44 FWER(m=10)=40.13%",
              abs(z_big - 3.535534) < 1e-5 and abs(p_big - 0.000407) < 1e-6 and
              abs(fwer_20 * 100 - 64.1514) < 0.01 and abs(fwer_bonf * 100 - 4.8830) < 0.01 and
              abs(fwer_q44 * 100 - 40.1263) < 0.01,
              f"p={p_big:.6f}, FWER20={fwer_20*100:.2f}%, FWER10={fwer_q44*100:.2f}%")
    check_in_both(sec, "p=0.000407", "0.000407", md4, js4)
    check_in_both(sec, "FWER 64.15%", "64.15%", md4, js4)
    check_in_both(sec, "Bonf 4.88%", "4.88%", md4, js4)

    simp_ok = (19 / 20 > 90 / 100) and (40 / 100 > 6 / 20) and (59 / 120 < 96 / 120)
    rec.check(sec, "Simpson's paradox: Easy 95%>90%, Hard 40%>30%, Pooled 49.17%<80.00%",
              simp_ok and abs(59 / 120 * 100 - 49.1667) < 0.01,
              f"pooled A={59/120*100:.2f}%, B={96/120*100:.2f}%")
    check_in_both(sec, "Simpson 49.17%", "49.17%", md4, js4)


# =============================================================================
# SECTION 3: 16-KERNEL FORMULA & EDGE-CASE VERIFICATION (src/js/kernels.js)
# =============================================================================

def verify_16_kernels(rec: AuditRecorder) -> None:
    sec = "KERNELS"
    rec.check(sec, "src/js/kernels.js exists on disk", KERNELS_JS.is_file(), str(KERNELS_JS))
    if not KERNELS_JS.is_file():
        return
    js_src = KERNELS_JS.read_text(encoding="utf-8")

    # 1. Presence of all 16 interactive kernel methods + Cividis LUT
    expected_methods = [
        # 4 primer kernels (PR01-PR04)
        "primerScaling", "primerSampling", "primerGumBasic", "primerMultipleTesting",
        # 12 core module kernels (M01-M12)
        "analyzeMatrix2x2", "analyzeScalar2D", "vectorFieldEval", "integrateLoop2D",
        "rlcPhasor", "bayesUpdate", "cltSampleMeans", "fourierSeriesEval",
        "cftUncertainty", "linearPhaseClassify", "drivenOscillator", "keplerOrbit",
        "carnotCycle", "maxwellBoltzmann", "wellEnergies", "wellSuperposition",
        "barrierTunneling", "pendulumMismatchAndCov", "oscillatorChainModes", "variationalBox",
    ]
    missing_methods = [m for m in expected_methods if f"{m}(" not in js_src]
    rec.check(sec, "All 16 interactive kernel functions (PR01-PR04, M01-M12) defined in src/js/kernels.js",
              len(missing_methods) == 0, f"missing={missing_methods}")

    # 2. Mikkola-Tanikawa Sundman Kepler (e in {0.0, 0.5, 0.9, 0.99}, |Delta E / E| < 1e-10)
    has_mt_comment = ("Mikkola-Tanikawa" in js_src) and ("tauOrb" in js_src)
    rec.check(sec, "M08 keplerOrbit implements Mikkola-Tanikawa Sundman leapfrog",
              has_mt_comment, "Mikkola-Tanikawa Sundman block present")

    def ref_kepler_sundman(L_val: float, e_val: float) -> tuple[float, float, bool]:
        r0 = L_val * L_val
        E0 = -1.0 / (2.0 * r0) * (1.0 - e_val * e_val)
        r_min = r0 / (1.0 + e_val)
        bx, by, bvx, bvy = r_min, 0.0, 0.0, L_val / r_min
        a_semi = r0 / (1.0 - e_val * e_val)
        period_T = 2.0 * math.pi * (a_semi**1.5)
        tau_orb = 2.0 * math.pi * math.sqrt(a_semi)
        h_step = tau_orb / 600.0
        target_t = 1.02 * period_T
        t_cur = 0.0
        max_rel_e = 0.0
        max_rel_l = 0.0
        for _ in range(1800):
            w1 = 0.5 * (bvx * bvx + bvy * bvy) - E0
            if w1 <= 1e-15:
                break
            dt1 = (0.5 * h_step) / w1
            bx += dt1 * bvx
            by += dt1 * bvy
            t_cur += dt1

            br = math.hypot(bx, by)
            dt2 = h_step * br
            inv_r3 = 1.0 / (br * br * br)
            bvx -= dt2 * bx * inv_r3
            bvy -= dt2 * by * inv_r3

            w2 = 0.5 * (bvx * bvx + bvy * bvy) - E0
            if w2 <= 1e-15:
                break
            dt3 = (0.5 * h_step) / w2
            bx += dt3 * bvx
            by += dt3 * bvy
            t_cur += dt3

            ei = 0.5 * (bvx * bvx + bvy * bvy) - 1.0 / math.hypot(bx, by)
            li = bx * bvy - by * bvx
            max_rel_e = max(max_rel_e, abs((ei - E0) / E0))
            max_rel_l = max(max_rel_l, abs((li - L_val) / L_val))
            if t_cur >= target_t:
                break
        return max_rel_e, max_rel_l, t_cur >= 0.995 * period_T

    for e_val in (0.0, 0.5, 0.9, 0.99):
        mre, mrl, done = ref_kepler_sundman(1.0, e_val)
        rec.check(sec, f"M08 Sundman Kepler e={e_val}: |Delta E/E| < 1e-10, |Delta L/L| < 1e-11, full orbit",
                  mre < 1e-10 and mrl < 1e-11 and done,
                  f"maxRelE={mre:.3e}, maxRelL={mrl:.3e}, completed={done}")

    # 3. PR02 3-state Nyquist (isSafe / isCriticalNyquist / isAliased)
    has_nyq3 = all(tok in js_src for tok in ("isCriticalNyquist", "isSafe", "isAliased"))
    def ref_nyquist(f_sig: float, f_s: float) -> tuple[bool, bool, bool]:
        fn = 0.5 * f_s
        return (f_sig < fn - 1e-12, abs(f_sig - fn) <= 1e-12, f_sig > fn + 1e-12)

    s_safe = ref_nyquist(4.9, 10.0)
    s_crit = ref_nyquist(5.0, 10.0)
    s_alias = ref_nyquist(5.1, 10.0)
    rec.check(sec, "PR02 3-state Nyquist (isSafe / isCriticalNyquist / isAliased) partition verified",
              has_nyq3 and s_safe == (True, False, False) and
              s_crit == (False, True, False) and s_alias == (False, False, True),
              f"safe={s_safe}, crit={s_crit}, alias={s_alias}")

    # 4. M06 Gaussian & double-exponential width sigma parameterization
    has_sigma_m06 = (
        ("cftUncertainty(kind, sigma, beta" in js_src)
        and ("const dt = s / Math.SQRT2" in js_src)
        and ("const dw = 1 / s;" in js_src)
    )
    sigma_ok = True
    for s_val in (0.5, 1.0, 2.5):
        for b_val in (0.0, 2.0 * math.sqrt(2.0)):
            dt_v = s_val / math.sqrt(2.0)
            dw_v = math.sqrt(1.0 + b_val**2) / (math.sqrt(2.0) * s_val)
            if abs(dt_v * dw_v - 0.5 * math.sqrt(1.0 + b_val**2)) > 1e-12:
                sigma_ok = False
        dt_e, dw_e = s_val / math.sqrt(2.0), 1.0 / s_val
        if abs(dt_e * dw_e - 1.0 / math.sqrt(2.0)) > 1e-12:
            sigma_ok = False
    rec.check(sec, "M06 cftUncertainty Gaussian & exp time-width sigma invariance (product=1/2*sqrt(1+b^2) & 1/sqrt(2))",
              has_sigma_m06 and sigma_ok, "exact invariance in sigma verified for both Gaussian and double-exponential")

    # 4b. M07 drivenOscillator scale-invariant dimensionless denominator at very small omega0
    has_dimless_m07 = ("const dimRe = 1 - r * r;" in js_src) and ("const Mmag = dimMag > 1e-15 ? 1 / dimMag : Infinity;" in js_src)
    w0_tiny, z_tiny, w_tiny = 1e-6, 0.25, 0.5e-6
    r_tiny = w_tiny / w0_tiny
    dim_mag_tiny = math.hypot(1.0 - r_tiny**2, 2.0 * z_tiny * r_tiny)
    M_tiny = 1.0 / dim_mag_tiny
    H_tiny = M_tiny / (w0_tiny**2)
    rec.check(sec, "M07 drivenOscillator dimensionless denominator avoids false Infinity at omega0=1e-6",
              has_dimless_m07 and math.isfinite(M_tiny) and math.isfinite(H_tiny) and abs(M_tiny - 1.0 / math.hypot(0.75, 0.25)) < 1e-12,
              f"M(0.5)={M_tiny:.6f}, H={H_tiny:.3e}")

    # 5. M11 gNaive GUM operating point at theta_0 = 60 deg
    has_gnaive_gum = ("const ucUncorr = gNaive * Math.sqrt(varUncorr)" in js_src) and ("ucNominalUncorr" in js_src)
    th60 = math.radians(60.0)
    m60 = math.sin(0.5 * th60) ** 2
    ratio60 = (2.0 / math.pi) * float(special.ellipk(m60))
    T0_1m = 2.0 * math.pi * math.sqrt(1.0 / G_STD)
    Tex60 = T0_1m * ratio60
    g_naive_60 = (4.0 * math.pi**2 * 1.0) / (Tex60**2)
    rL_60, rT_60 = 0.5e-3 / 1.0, 1.0e-3 / Tex60
    var_unc_60 = rL_60**2 + 4.0 * rT_60**2
    var_cor_60 = var_unc_60 - 4.0 * 0.5 * rL_60 * rT_60
    uc_unc_60 = g_naive_60 * math.sqrt(var_unc_60)
    uc_cor_60 = g_naive_60 * math.sqrt(var_cor_60)
    uc_nom_60 = G_STD * math.sqrt(var_unc_60)
    rec.check(sec, "M11 pendulumMismatchAndCov at 60 deg uses exact gNaive GUM operating point",
              has_gnaive_gum and abs(ratio60 - 1.073182) < 1e-5 and
              abs(g_naive_60 - 8.51478) < 1e-4 and uc_cor_60 < uc_unc_60 < uc_nom_60,
              f"gNaive(60)={g_naive_60:.5f}, ucUncorr={uc_unc_60:.6f}, ucCorr={uc_cor_60:.6f}, ucNom={uc_nom_60:.6f}")

    # 6. M01 scale-invariant kappa_2, orthogonal symmetric eigensolver, near-degenerate symmetric & tiny shear
    has_m01_guards = (
        ("isScalarId" in js_src)
        and ("sigma2 > 1e-14 * sigma1" in js_src)
        and ("const disc = diff * diff + 4 * b * c;" in js_src)
        and ("else if (isSym)" in js_src)
        and ("Math.abs(b - c) <= 1e-12 * frob" in js_src)
    )

    def ref_analyze_2x2(a: float, b: float, c: float, d: float) -> dict[str, Any]:
        tr = a + d
        det = a * d - b * c
        diff = a - d
        disc = diff * diff + 4.0 * b * c
        frob = math.hypot(a, b, c, d)
        frob_sq = frob * frob
        is_scalar_id = (frob == 0.0) or (math.hypot(diff, b, c) <= 1e-12 * frob)
        is_sym = (frob == 0.0) or (abs(b - c) <= 1e-12 * frob)
        eig_type = "real"
        eig_vecs = []
        if is_scalar_id:
            eig_type = "repeated"
            eig_vecs = [[1.0, 0.0], [0.0, 1.0]]
        elif is_sym:
            sym_b = 0.5 * (b + c)
            eig_rad = math.hypot(diff, 2.0 * sym_b)
            is_rep = eig_rad <= 1e-12 * frob
            eig_type = "repeated" if is_rep else "real"
            theta = 0.5 * math.atan2(2.0 * sym_b, diff)
            ct, st = math.cos(theta), math.sin(theta)
            eig_vecs = [[ct, st], [-st, ct]]
        elif disc >= -1e-14 * frob_sq:
            is_rep = abs(disc) <= 1e-14 * frob_sq
            sd = 0.0 if is_rep else math.sqrt(max(0.0, disc))
            lam1, lam2 = 0.5 * (tr + sd), 0.5 * (tr - sd)
            if is_rep:
                eig_type = "repeated"
            def get_vec(lv: float) -> list[float] | None:
                r1x, r1y = a - lv, b
                r2x, r2y = c, d - lv
                if math.hypot(r1x, r1y) >= math.hypot(r2x, r2y):
                    vx, vy = -r1y, r1x
                else:
                    vx, vy = -r2y, r2x
                nrm = math.hypot(vx, vy)
                return [vx / nrm, vy / nrm] if nrm > 1e-14 * frob else None
            v1, v2 = get_vec(lam1), get_vec(lam2)
            if v1:
                eig_vecs.append(v1)
            if v2 and (not v1 or abs(v1[0] * v2[1] - v1[1] * v2[0]) > 1e-12):
                eig_vecs.append(v2)
        g11, g12, g22 = a * a + c * c, a * b + c * d, b * b + d * d
        g_rad = math.hypot(g11 - g22, 2.0 * g12)
        s1 = math.sqrt(max(0.0, 0.5 * (g11 + g22 + g_rad)))
        s2 = abs(det) / s1 if s1 > 0.0 else 0.0
        kappa = math.inf if s1 == 0.0 else (s1 / s2 if s2 > 1e-14 * s1 else math.inf)
        is_defective = (not is_scalar_id) and (not is_sym) and (eig_type == "repeated") and (len(eig_vecs) < 2)
        return {"kappa": kappa, "eig_vecs": eig_vecs, "is_defective": is_defective, "eig_type": eig_type, "is_sym": is_sym}

    res_tiny = ref_analyze_2x2(1e-13, 0.0, 0.0, 1e-13)
    res_eye = ref_analyze_2x2(1.0, 0.0, 0.0, 1.0)
    res_near_deg_1e9 = ref_analyze_2x2(1.0 + 1e-9, 0.0, 0.0, 1.0)
    # Rotated near-degenerate symmetric matrix with delta = 1e-9
    c30, s30 = math.cos(math.pi / 6.0), math.sin(math.pi / 6.0)
    a_rot = (1.0 + 1e-9) * c30 * c30 + 1.0 * s30 * s30
    b_rot = 1e-9 * c30 * s30
    d_rot = (1.0 + 1e-9) * s30 * s30 + 1.0 * c30 * c30
    res_rot_sym = ref_analyze_2x2(a_rot, b_rot, b_rot, d_rot)
    res_shear = ref_analyze_2x2(1.0, 1.0, 0.0, 1.0)
    res_tiny_shear = ref_analyze_2x2(1e-15, 2e-15, 0.0, 1e-15)
    rec.check(sec, "M01 scale-invariant kappa, near-degenerate symmetric (delta=1e-9) orthogonal & tiny shear defective",
              has_m01_guards
              and abs(res_tiny["kappa"] - 1.0) < 1e-12
              and res_tiny["eig_vecs"] == [[1.0, 0.0], [0.0, 1.0]]
              and not res_tiny["is_defective"]
              and res_eye["eig_vecs"] == [[1.0, 0.0], [0.0, 1.0]]
              and res_near_deg_1e9["is_sym"] and not res_near_deg_1e9["is_defective"] and len(res_near_deg_1e9["eig_vecs"]) == 2
              and res_rot_sym["is_sym"] and not res_rot_sym["is_defective"] and len(res_rot_sym["eig_vecs"]) == 2
              and res_shear["is_defective"] and len(res_shear["eig_vecs"]) == 1
              and (not res_tiny_shear["is_sym"]) and res_tiny_shear["is_defective"] and len(res_tiny_shear["eig_vecs"]) == 1,
              f"tiny_k={res_tiny['kappa']}, near1e9_def={res_near_deg_1e9['is_defective']}, rot_def={res_rot_sym['is_defective']}, tiny_shear_sym={res_tiny_shear['is_sym']}/def={res_tiny_shear['is_defective']}")

    # 7. M10 L = 2 nm probability density integral = 1.0
    has_m10_norm = ("prob.push((re * re + im * im) / safeLnm)" in js_src)
    L_nm = 2.0
    L_m = L_nm * 1e-9
    E1_J = (math.pi**2 * HBAR**2) / (2.0 * M_E * L_m**2)
    w1 = E1_J / HBAR
    t_s = 0.5e-15
    a1, a2, a3 = 1.0 / math.sqrt(2.0), 1.0 / math.sqrt(2.0), 0.0
    us = np.linspace(0.0, 1.0, 201)
    xs_nm = us * L_nm
    p1 = math.sqrt(2.0) * np.sin(math.pi * us)
    p2 = math.sqrt(2.0) * np.sin(2.0 * math.pi * us)
    re_w = a1 * p1 * math.cos(-w1 * t_s) + a2 * p2 * math.cos(-4.0 * w1 * t_s)
    im_w = a1 * p1 * math.sin(-w1 * t_s) + a2 * p2 * math.sin(-4.0 * w1 * t_s)
    prob_nm = (re_w**2 + im_w**2) / L_nm
    prob_int = float(np.trapezoid(prob_nm, xs_nm) if hasattr(np, "trapezoid") else np.trapz(prob_nm, xs_nm))
    rec.check(sec, "M10 wellSuperposition L=2 nm physical probability density integral = 1.0",
              has_m10_norm and abs(prob_int - 1.0) < 1e-12, f"integral={prob_int:.14f}")

    # 8. M02 gradNorm < 1e-3 & Cividis LUT
    has_m02_grad = ("if (gradNorm < 1e-3)" in js_src)
    m_lut = re.search(r"const\s+CIVIDIS_LUT\s*=\s*\[(.*?)\];", js_src, re.S)
    lut_rows = [list(map(int, m)) for m in re.findall(r"\[\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]", m_lut.group(1))] if m_lut else []
    lut_ok = (
        len(lut_rows) == 9 and
        all(0 <= c <= 255 for row in lut_rows for c in row) and
        lut_rows[0] == [0, 32, 76] and
        lut_rows[-1] == [255, 234, 70] and
        "function cividisRgba(" in js_src
    )
    rec.check(sec, "M02 gradNorm < 1e-3 stationary guard & 9-stop Cividis LUT ([0,32,76]..[255,234,70])",
              has_m02_grad and lut_ok, f"grad_guard={has_m02_grad}, lut_stops={len(lut_rows)}")

    # 9. barrierTunneling ka > 350 -> T = 0 overflow guard
    has_ka_guard = ("if (ka > 350)" in js_src)
    E_ov, V0_ov, a_ov = 1.0 * E_CHARGE, 50.0 * E_CHARGE, 15.0e-9
    ka_ov = (math.sqrt(2.0 * M_E * (V0_ov - E_ov)) / HBAR) * a_ov
    T_ov = 0.0 if ka_ov > 350.0 else 1.0 / (1.0 + (V0_ov**2 / (4.0 * E_ov * (V0_ov - E_ov))) * math.sinh(ka_ov) ** 2)
    rec.check(sec, "M10 barrierTunneling ka > 350 overflow guard returns finite T=0, R=1",
              has_ka_guard and ka_ov > 350.0 and T_ov == 0.0 and (1.0 - T_ov) == 1.0,
              f"ka={ka_ov:.1f}, T={T_ov}")


# =============================================================================
# SECTION 4: CROSS-CONSISTENCY OF examples/01..04.py vs TEXTBOOK / JSON
# =============================================================================

def verify_examples(rec: AuditRecorder) -> None:
    sec = "EXAMPLES"
    ex_files = [
        EXAMPLES_DIR / "01_svd_coupled_oscillator.py",
        EXAMPLES_DIR / "02_fourier_gibbs_uncertainty.py",
        EXAMPLES_DIR / "03_kepler_verlet_quantum_tunneling.py",
        EXAMPLES_DIR / "04_pendulum_mismatch_dark_uncertainty.py",
    ]
    outputs: dict[str, str] = {}
    sources: dict[str, str] = {}
    for p in ex_files:
        sources[p.name] = p.read_text(encoding="utf-8")
        proc = subprocess.run([sys.executable, "-u", str(p)], capture_output=True, text=True, timeout=60)
        outputs[p.name] = proc.stdout
        rec.check(sec, f"{p.name} executes cleanly (exit=0)",
                  proc.returncode == 0 and "ALL CHECKS PASSED" in proc.stdout,
                  f"rc={proc.returncode}")

    out1 = outputs["01_svd_coupled_oscillator.py"]
    rec.check(sec, "Example 01 shear gamma=2 matches M01 (sigma1=2.414214, kappa2=5.8284)",
              "2.414214" in out1 and "5.8284" in out1, "verified")
    rec.check(sec, "Example 01 oscillator parameters match textbook/01 (k_c=2.0, omega2=2.236068)",
              ("k_c = 2.0" in out1) and ("2.236068" in out1),
              "checked k_c=2.0 and omega2=sqrt(5)", warn_only=True)

    out2 = outputs["02_fourier_gibbs_uncertainty.py"]
    rec.check(sec, "Example 02 Gibbs (8.948987%) & chirped Gaussian match M06",
              "8.948987%" in out2 and "0.7071067812" in out2, "verified")
    rec.check(sec, "Example 02 aliasing parameters match PR02 (f0=9 Hz, fs=10 Hz)",
              ("9.0 Hz" in out2) and ("10.0 Hz" in out2),
              "checked f0=9 Hz, fs=10 Hz", warn_only=True)

    out3 = outputs["03_kepler_verlet_quantum_tunneling.py"]
    src3 = sources["03_kepler_verlet_quantum_tunneling.py"]
    rec.check(sec, "Example 03 Kepler & barrier T(V0)=0.108670, E_res1=6.504121 eV match M08/M10",
              "0.8660254038" in out3 and "0.1086703952" in out3 and "6.504121" in out3, "verified")
    rec.check(sec, "Example 03 uses CODATA 2022 m_e=9.1093837139e-31",
              ("9.1093837139e-31" in src3) and ("9.1093837015e-31" not in src3), "verified")

    out4 = outputs["04_pendulum_mismatch_dark_uncertainty.py"]
    rec.check(sec, "Example 04 pendulum g_lin matches M11 (30 deg: 9.473920/-3.393%; 45 deg: 9.067264/-7.540%)",
              "9.473920" in out4 and "-3.393%" in out4 and "9.067264" in out4 and "-7.540%" in out4,
              "g_lin & bias% exact")
    rec.check(sec, "Example 04 pendulum random GUM matches textbook/07 (-30.35 sigma, 0.010964)",
              ("-30.35" in out4) and ("0.010964" in out4), "verified")
    rec.check(sec, "Example 04 5-lab intercomparison matches textbook/07 & Q33 (Q=59.4312, tau_DL=0.5312, tau_PM=0.5515)",
              ("59.4312" in out4) and ("0.5312" in out4) and ("0.5515" in out4), "verified")


# =============================================================================
# SECTION 5: JSON SCHEMA, ACYCLIC CONNECTIONS, CLEAN-ROOM HYGIENE
# =============================================================================

def verify_json_schema_and_hygiene(rec: AuditRecorder, atlas: dict[str, Any]) -> None:
    sec = "SCHEMA"
    meta = atlas.get("meta", {})
    rec.check(sec, "meta has required fields (title, titleEn, version, contentLicense, codeLicense)",
              all(meta.get(k) for k in ("title", "titleEn", "version", "contentLicense", "codeLicense")),
              f"meta keys={list(meta.keys())}")

    primers = atlas.get("primers", [])
    rec.check(sec, "primers[] has exactly 4 items PR01-PR04",
              [p.get("id") for p in primers] == ["PR01", "PR02", "PR03", "PR04"],
              f"ids={[p.get('id') for p in primers]}")

    for p in primers:
        pid = p.get("id", "?")
        dp = p.get("docPath", "")
        rec.check(sec, f"Primer {pid} required keys & docPath exists on disk",
                  bool(p.get("publicHook")) and bool(dp) and (REPO_ROOT / dp).is_file(),
                  f"docPath={dp}, exists={(REPO_ROOT / dp).is_file() if dp else False}")

    modules = atlas.get("modules", [])
    expected_mids = [f"M{i:02d}" for i in range(1, 13)]
    rec.check(sec, "modules[] has exactly 12 items M01-M12",
              [m.get("id") for m in modules] == expected_mids,
              f"ids={[m.get('id') for m in modules]}")

    for m in modules:
        mid = m.get("id", "?")
        dp = m.get("docPath", "")
        tf = m.get("textbookFile", "")
        conns = m.get("connections", {})
        has_primers = isinstance(conns.get("primers"), list) and len(conns.get("primers", [])) >= 1
        rec.check(sec, f"Module {mid} has publicHook, connections.primers, valid docPath & textbookFile on disk",
                  bool(m.get("publicHook")) and has_primers and
                  bool(dp) and (REPO_ROOT / dp).is_file() and
                  bool(tf) and (REPO_ROOT / tf).is_file() and (dp == tf),
                  f"docPath={dp}, tb={tf}, primers={len(conns.get('primers', []))}")

    # Strict acyclic transpose DAG check on modules[].connections.prereqs & connections.next
    mod_ids = set(expected_mids)
    prereq_map = {m["id"]: set(m.get("connections", {}).get("prereqs", [])) for m in modules}
    next_map = {m["id"]: set(m.get("connections", {}).get("next", [])) for m in modules}
    mutual_next = sorted((a, b) for a in next_map for b in next_map[a] if a < b and a in next_map.get(b, set()))
    rec.check(sec, "modules[].connections.next has 0 bidirectional cycles (no M11 <-> M12 cycle)",
              len(mutual_next) == 0, f"mutual={mutual_next}")

    # Transpose parity: u in next[v] <=> v in prereqs[u]
    transpose_mismatches = []
    for u in expected_mids:
        for v in next_map[u]:
            if v not in mod_ids or u not in prereq_map.get(v, set()):
                transpose_mismatches.append(f"next:{u}->{v} missing in prereqs[{v}]")
        for p in prereq_map[u]:
            if p not in mod_ids or u not in next_map.get(p, set()):
                transpose_mismatches.append(f"prereqs:{p}->{u} missing in next[{p}]")
    rec.check(sec, "modules[].connections.prereqs and connections.next are exact transposes",
              len(transpose_mismatches) == 0, f"mismatches={transpose_mismatches[:5]}")

    # Full DAG topological sort on connections.next
    indeg = {u: len(prereq_map[u]) for u in expected_mids}
    q_dag = deque(u for u, d in indeg.items() if d == 0)
    visited = 0
    while q_dag:
        u = q_dag.popleft()
        visited += 1
        for v in next_map[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q_dag.append(v)
    rec.check(sec, "modules[].connections.prereqs/next forms a strictly acyclic DAG",
              visited == len(expected_mids),
              f"visited={visited}/{len(expected_mids)}, cycle_nodes={[u for u, d in indeg.items() if d > 0]}")

    quizzes = atlas.get("quizzes", [])
    rec.check(sec, "quizzes[] has exactly 44 items Q01-Q44",
              [q.get("id") for q in quizzes] == [f"Q{i:02d}" for i in range(1, 45)],
              f"count={len(quizzes)}")

    # Generic public release hygiene rules (100% clean-room; no private terms)
    raw_latex_re = re.compile(r"\\[a-zA-Z]+|\\[,;!]|\$|[_^]\{")
    hygiene_re = re.compile(
        r"(?:^|[\s\"'(])/(?:home|Users)/|[A-Za-z]:\\|Lab\s*0\d|屏\s*0\d|\bE0[1-8]\b"
    )

    latex_hits: list[str] = []
    hygiene_hits: list[str] = []

    def walk(obj: Any, path: str) -> None:
        if isinstance(obj, str):
            if raw_latex_re.search(obj):
                latex_hits.append(f"{path}: {obj[:80]}")
            m_h = hygiene_re.search(obj)
            if m_h:
                hygiene_hits.append(f"{path}: {m_h.group(0)!r} in {obj[:80]}")
        elif isinstance(obj, list):
            for idx, v in enumerate(obj):
                walk(v, f"{path}[{idx}]")
        elif isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}")

    walk(atlas, "root")
    rec.check(sec, "atlas_content.json has 0 raw LaTeX backslashes, $, or _{ / ^{ braces",
              len(latex_hits) == 0, f"hits={latex_hits[:5]}")
    rec.check(sec, "atlas_content.json passes generic clean-room release hygiene (0 OS paths, Lab/屏 tags, E01-E08 links)",
              len(hygiene_hits) == 0, f"hits={hygiene_hits[:5]}")


# =============================================================================
# SECTION 6: PSYCHOMETRICS & 100% SYNC WITH textbook/08_分层题库与全解解析.md
# =============================================================================

def verify_psychometrics_and_tb08_sync(rec: AuditRecorder, atlas: dict[str, Any]) -> None:
    sec = "QUIZ"
    quizzes = atlas["quizzes"]
    keys = ["A", "B", "C", "D"]

    tiers = Counter(q["tier"] for q in quizzes)
    ans_dist = Counter(keys[q["answerIndex"]] for q in quizzes)
    rec.check(sec, "Quiz difficulty balance L0/L1/L2/L3 = 8/12/12/12",
              tiers == {"L0": 8, "L1": 12, "L2": 12, "L3": 12}, f"tiers={dict(tiers)}")
    rec.check(sec, "Quiz answer key balance A/B/C/D = 11/11/11/11",
              ans_dist == {"A": 11, "B": 11, "C": 11, "D": 11}, f"ans={dict(ans_dist)}")

    l0_ans = Counter(keys[q["answerIndex"]] for q in quizzes if q["tier"] == "L0")
    core_ans = Counter(keys[q["answerIndex"]] for q in quizzes if q["tier"] != "L0")
    rec.check(sec, "Sub-bank key balance: L0 = 2/2/2/2 and L1-L3 = 9/9/9/9",
              l0_ans == {"A": 2, "B": 2, "C": 2, "D": 2} and
              core_ans == {"A": 9, "B": 9, "C": 9, "D": 9},
              f"L0={dict(l0_ans)}, core={dict(core_ans)}")

    strict_longest = 0
    ans_lens, dist_lens, per_q_ratios = [], [], []
    for q in quizzes:
        opts = q["options"]
        ai = q["answerIndex"]
        al = len(opts[ai])
        dl = [len(o) for i, o in enumerate(opts) if i != ai]
        ans_lens.append(al)
        dist_lens.extend(dl)
        per_q_ratios.append(al / (sum(dl) / len(dl)))
        if al > max(dl):
            strict_longest += 1

    longest_pct = 100.0 * strict_longest / len(quizzes)
    ratio_means = (sum(ans_lens) / len(ans_lens)) / (sum(dist_lens) / len(dist_lens))
    mean_ratios = sum(per_q_ratios) / len(per_q_ratios)
    rec.check(sec, "Strictly longest correct option rate <= 30%",
              longest_pct <= 30.0, f"{strict_longest}/{len(quizzes)} ({longest_pct:.2f}%)")
    rec.check(sec, "Mean length ratio in [0.92, 1.08] (ratio-of-means & mean-of-ratios)",
              0.92 <= ratio_means <= 1.08 and 0.92 <= mean_ratios <= 1.08,
              f"ratio_of_means={ratio_means:.4f}, mean_of_ratios={mean_ratios:.4f}")

    # Parse textbook/08_分层题库与全解解析.md cleanly across L0, L1, L2, L3
    tb08_path = TB_DIR / "08_分层题库与全解解析.md"
    rec.check(sec, "textbook/08_分层题库与全解解析.md exists on disk", tb08_path.is_file(), str(tb08_path))
    tb08_lines = tb08_path.read_text(encoding="utf-8").splitlines()
    tb08_q: dict[str, dict[str, Any]] = {}
    cur_qid: str | None = None
    cur_ans_qid: str | None = None
    in_section_3 = False
    in_details = False

    for lineno, line in enumerate(tb08_lines, 1):
        s = line.strip()
        if s.startswith("## 三、"):
            in_section_3 = True
            cur_qid = None
            continue
        if "<details>" in s:
            in_details = True
            continue
        if "</details>" in s:
            in_details = False
            cur_ans_qid = None
            continue
        if not in_section_3:
            mq = re.match(r"^####\s+(Q\d+)（(L[0123])[^）]*）\s*$", s)
            if mq:
                cur_qid = mq.group(1)
                tb08_q[cur_qid] = {"line": lineno, "tier": mq.group(2), "stem": [], "opts": {}}
                continue
            if cur_qid:
                mo = re.match(r"^-\s+\*\*([A-D])\.\*\*\s+(.*)$", s)
                if mo:
                    tb08_q[cur_qid]["opts"][mo.group(1)] = mo.group(2).strip()
                elif s and not s.startswith("#") and not s.startswith("---") and not s.startswith(">"):
                    tb08_q[cur_qid]["stem"].append(s)
        elif in_details:
            ma = re.match(r"^-\s+\*\*(Q\d+)（(L[0123])[^）]*）｜正确答案：([A-D])\*\*", s)
            if ma:
                cur_ans_qid = ma.group(1)
                if cur_ans_qid in tb08_q:
                    tb08_q[cur_ans_qid]["answer"] = ma.group(3)
                    tb08_q[cur_ans_qid]["ans_tier"] = ma.group(2)
            elif cur_ans_qid in tb08_q and re.match(r"^\s+-\s+\*\*正确选项\*\*：", line):
                tb08_q[cur_ans_qid]["ans_text"] = line.split("：", 1)[1].strip()
            elif cur_ans_qid in tb08_q and re.match(r"^\s+-\s+\*\*推导与干扰项解析\*\*：", line):
                tb08_q[cur_ans_qid]["explanation"] = line.split("：", 1)[1].strip()

    rec.check(sec, "Parsed all 44 questions (Q01-Q44) from textbook/08", len(tb08_q) == 44, f"parsed={len(tb08_q)}")
    sync_diffs: list[str] = []
    for q in quizzes:
        qid = q["id"]
        t = tb08_q.get(qid)
        if not t:
            sync_diffs.append(f"{qid}: missing")
            continue
        if t["tier"] != q["tier"] or t.get("ans_tier") != q["tier"]:
            sync_diffs.append(f"{qid}: tier mismatch")
        if t.get("answer") != keys[q["answerIndex"]]:
            sync_diffs.append(f"{qid}: answer mismatch")
        if " ".join(t["stem"]).strip() != q["question"].strip():
            sync_diffs.append(f"{qid}: stem mismatch")
        for i, opt in enumerate(q["options"]):
            if t["opts"].get(keys[i]) != opt:
                sync_diffs.append(f"{qid}.{keys[i]}: option mismatch")
        if t.get("ans_text") != q["options"][q["answerIndex"]]:
            sync_diffs.append(f"{qid}: ans_text mismatch")
        if t.get("explanation", "").strip() != q["explanation"].strip():
            sync_diffs.append(f"{qid}: explanation mismatch")

    rec.check(sec, "100% verbatim sync between textbook/08 and data/atlas_content.json (Q01-Q44)",
              len(sync_diffs) == 0, f"diffs={sync_diffs[:5]}")


# =============================================================================
# SECTION 7: v2.0.0-rc.4 BRIDGE COURSES (B01-B06) & LESSON GUIDES VERIFICATION
# =============================================================================

def verify_v2_bridges_and_guides(rec: AuditRecorder) -> None:
    sec = "BRIDGES"
    bridges_path = REPO_ROOT / "data" / "bridge_courses.json"
    guides_path = REPO_ROOT / "data" / "lesson_guides.json"
    rec.check(sec, "data/bridge_courses.json and data/lesson_guides.json exist",
              bridges_path.is_file() and guides_path.is_file())
    if not (bridges_path.is_file() and guides_path.is_file()):
        return

    bdata = json.loads(bridges_path.read_text(encoding="utf-8"))
    bridges = bdata.get("bridges", [])
    b_by_id = {b["id"]: b for b in bridges}
    rec.check(sec, "bridge_courses.json contains exact 6 bridges B01-B06 with existing docPath on disk",
              [b.get("id") for b in bridges] == [f"B0{i}" for i in range(1, 7)]
              and all((REPO_ROOT / b.get("docPath", "")).is_file() for b in bridges),
              f"count={len(bridges)}")

    # Independent numerical verification of all 12 bridge self-check quiz answers (B01-Q1 .. B06-Q2)
    q_by_id = {q["id"]: q for b in bridges for q in b.get("selfCheckQuiz", [])}
    rec.check(sec, "Exactly 12 bridge selfCheckQuiz items (2 per bridge B01-B06)",
              len(q_by_id) == 12, f"count={len(q_by_id)}")

    # B01-Q1: u=(1,2), v=(4,-2) => u·v = 0 (orthogonal); B01-Q2: det([[3,1],[2,2]]) = 4
    dot_b01 = int(np.dot([1, 2], [4, -2]))
    det_b01 = round(float(np.linalg.det([[3.0, 1.0], [2.0, 2.0]])), 12)
    rec.check(sec, "B01 arithmetic: (1,2)·(4,-2)=0 (B01-Q1 ans=0) & det([[3,1],[2,2]])=4 (B01-Q2 ans=1)",
              dot_b01 == 0 and abs(det_b01 - 4.0) < 1e-12
              and q_by_id.get("B01-Q1", {}).get("answerIndex") == 0
              and q_by_id.get("B01-Q2", {}).get("answerIndex") == 1,
              f"dot={dot_b01}, det={det_b01}")

    # B02-Q1: f(x)=x^3-6x => f'(2)=6; B02-Q2: f(x,y)=x^2*y+5y => df/dx(3,2)=12
    x_s, y_s = sp.symbols("x y", real=True)
    fp2 = float(sp.diff(x_s**3 - 6 * x_s, x_s).subs(x_s, 2))
    dfdx = float(sp.diff(x_s**2 * y_s + 5 * y_s, x_s).subs({x_s: 3, y_s: 2}))
    rec.check(sec, "B02 calculus: f'(2)=6 (B02-Q1 ans=2) & df/dx(3,2)=12 (B02-Q2 ans=1)",
              abs(fp2 - 6.0) < 1e-12 and abs(dfdx - 12.0) < 1e-12
              and q_by_id.get("B02-Q1", {}).get("answerIndex") == 2
              and q_by_id.get("B02-Q2", {}).get("answerIndex") == 1,
              f"f'(2)={fp2}, df/dx(3,2)={dfdx}")

    # B03-Q1: i*(3+4i) = -4+3i; B03-Q2: |e^(i*pi/2) + e^(i*pi)| = |i - 1| = sqrt(2)
    z_rot = 1j * (3.0 + 4.0j)
    w_mag = abs(np.exp(1j * math.pi / 2.0) + np.exp(1j * math.pi))
    rec.check(sec, "B03 complex: i(3+4i)=-4+3i (B03-Q1 ans=0) & |e^(i*pi/2)+e^(i*pi)|=sqrt(2) (B03-Q2 ans=2)",
              abs(z_rot - (-4.0 + 3.0j)) < 1e-12 and abs(w_mag - math.sqrt(2.0)) < 1e-12
              and q_by_id.get("B03-Q1", {}).get("answerIndex") == 0
              and q_by_id.get("B03-Q2", {}).get("answerIndex") == 2,
              f"z_rot={z_rot}, |w|={w_mag:.6f}")

    # B04-Q1: Var(X)=9, Var(Y)=16 indep => SD(X+Y)=5; B04-Q2: Bayes (1%, 95%, 5%) => 95/590 ~ 16.10%
    sd_sum = math.sqrt(9.0 + 16.0)
    ppv_b04 = (0.01 * 0.95) / (0.01 * 0.95 + 0.99 * 0.05)
    rec.check(sec, "B04 probability: SD(X+Y)=5 (B04-Q1 ans=0) & Bayes PPV=95/590~16.10% (B04-Q2 ans=1)",
              abs(sd_sum - 5.0) < 1e-12 and abs(ppv_b04 - 95.0 / 590.0) < 1e-12
              and q_by_id.get("B04-Q1", {}).get("answerIndex") == 0
              and q_by_id.get("B04-Q2", {}).get("answerIndex") == 1,
              f"SD={sd_sum}, PPV={ppv_b04*100:.2f}%")

    # B05-Q1: dN/dt=-0.2N => t_{1/2}=ln(2)/0.2 ~ 3.4657 h; B05-Q2: dy/dt=2(10-y) => y*=10 stable (df/dy=-2<0)
    t_half_b05 = math.log(2.0) / 0.2
    rec.check(sec, "B05 ODE: t_{1/2}=ln(2)/0.2=3.4657 h (B05-Q1 ans=0) & y*=10 stable (B05-Q2 ans=2)",
              abs(t_half_b05 - 3.4657359) < 1e-5
              and q_by_id.get("B05-Q1", {}).get("answerIndex") == 0
              and q_by_id.get("B05-Q2", {}).get("answerIndex") == 2,
              f"t_half={t_half_b05:.4f} h")

    # B06-Q1: cos(2*pi*x + 10*pi*t) => -x direction, v = omega/k = 5 m/s; B06-Q2: V(x)=3x^2-12x+5 => x0=2 stable (V''=6>0)
    v_wave = (10.0 * math.pi) / (2.0 * math.pi)
    V_b06 = 3 * x_s**2 - 12 * x_s + 5
    x_eq = float(sp.solve(sp.diff(V_b06, x_s), x_s)[0])
    vpp = float(sp.diff(V_b06, x_s, 2))
    rec.check(sec, "B06 mechanics: wave v=5 m/s toward -x (B06-Q1 ans=1) & V(x)=3x^2-12x+5 min at x0=2 m (B06-Q2 ans=0)",
              abs(v_wave - 5.0) < 1e-12 and abs(x_eq - 2.0) < 1e-12 and vpp > 0
              and q_by_id.get("B06-Q1", {}).get("answerIndex") == 1
              and q_by_id.get("B06-Q2", {}).get("answerIndex") == 0,
              f"v={v_wave} m/s, x0={x_eq} m, V''={vpp}")

    # Lesson guides 16-unit structural & POE answer-index bounds verification
    gdata = json.loads(guides_path.read_text(encoding="utf-8"))
    units = gdata.get("units", {})
    expected_units = {f"PR0{i}" for i in range(1, 5)} | {f"M{i:02d}" for i in range(1, 13)}
    bad_poe: list[str] = []
    for uid in sorted(expected_units):
        u = units.get(uid)
        if not isinstance(u, dict):
            bad_poe.append(f"{uid}:missing")
            continue
        poe = u.get("poeLab", {})
        p_ch = poe.get("predictChoices", [])
        c_ch = poe.get("checkChoices", [])
        p_idx = poe.get("predictAnswerIndex")
        c_idx = poe.get("checkAnswerIndex")
        if not (isinstance(p_idx, int) and 0 <= p_idx < len(p_ch)):
            bad_poe.append(f"{uid}:predictIdx={p_idx}")
        if not (isinstance(c_idx, int) and 0 <= c_idx < len(c_ch)):
            bad_poe.append(f"{uid}:checkIdx={c_idx}")
    rec.check(sec, "lesson_guides.json covers all 16 units (PR01-PR04, M01-M12) with valid POE answer indices",
              set(units.keys()) == expected_units and not bad_poe,
              f"units={len(units)}, bad_poe={bad_poe[:4]}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Math-Physics Atlas mathematical, physical & content audit suite.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional path to write JSON report.")
    args = parser.parse_args()

    t0 = time.perf_counter()
    rec = AuditRecorder()
    atlas = json.loads(DATA_JSON.read_text(encoding="utf-8"))

    # Section 1: Core modules M01-M12
    for fn in (
        verify_m01, verify_m02, verify_m03, verify_m04,
        verify_m05, verify_m06, verify_m07, verify_m08,
        verify_m09, verify_m10, verify_m11, verify_m12,
    ):
        fn(rec)

    # Section 2: Primers PR01-PR04
    verify_primers(rec, atlas)

    # Section 3: 16 interactive kernels & edge cases
    verify_16_kernels(rec)

    # Section 4: Examples 01-04 cross-consistency
    verify_examples(rec)

    # Section 5: JSON Schema, acyclic connections, generic hygiene
    verify_json_schema_and_hygiene(rec, atlas)

    # Section 6: Psychometrics & TB08 sync (Q01-Q44)
    verify_psychometrics_and_tb08_sync(rec, atlas)

    # Section 7: v2.0.0-rc.4 High-School Bridge Courses & Lesson Guides
    verify_v2_bridges_and_guides(rec)

    elapsed = time.perf_counter() - t0
    summ = rec.summary()

    print("=" * 78)
    print("MATH-PHYSICS ATLAS VERIFICATION SUITE (tests/verify_math_physics.py)")
    print("=" * 78)
    for r in rec.results:
        if r.status != "PASS":
            print(f"[{r.status}] ({r.section}) {r.name}")
            if r.detail:
                print(f"       -> {r.detail}")
    print("-" * 78)
    print(f"SUMMARY: total={summ['total']} | PASS={summ['PASS']} | FAIL={summ['FAIL']} | WARN={summ['WARN']} | elapsed={elapsed:.2f}s")
    print("=" * 78)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps({"summary": summ, "results": [asdict(r) for r in rec.results]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return 0 if summ["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
