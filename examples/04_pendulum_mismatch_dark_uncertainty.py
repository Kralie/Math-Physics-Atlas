#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Example 04 (PR03 + M11): Nonlinear Pendulum Small-Angle Model Mismatch (AGM K(m)),
Correlated GUM Uncertainty Propagation (rho_LT in [-0.8, +0.8]), and 5-Lab
Intercomparison (ISO 13528 Signed E_n + Paule-Mandel / DerSimonian-Laird tau).

Pure Python 3.9+ standard library implementation with optional SciPy cross-checks.
Usage:
    python3 examples/04_pendulum_mismatch_dark_uncertainty.py
"""

from __future__ import annotations

import math
from typing import List, Tuple

try:
    from scipy.special import ellipk

    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False


def complete_elliptic_k(m: float) -> float:
    """Complete elliptic integral of the first kind K(m) via Gauss's AGM.

    Convention: K(m) = integral_0^{pi/2} dphi / sqrt(1 - m sin^2(phi)), 0 <= m < 1.
    Relation  : K(m) = pi / (2 * AGM(1, sqrt(1 - m))).
    """
    if not (0.0 <= m < 1.0):
        raise ValueError(f"Parameter m must lie in [0, 1), got {m}")
    a = 1.0
    b = math.sqrt(1.0 - m)
    while abs(a - b) > 1e-15 * a:
        a, b = 0.5 * (a + b), math.sqrt(a * b)
    return math.pi / (2.0 * a)


def part_a_pendulum_model_mismatch() -> None:
    """PR03 + M11: Small-angle linearized model bias vs exact nonlinear pendulum period."""
    print("=" * 80)
    print("PART A (PR03 + M11): Large-Angle Pendulum Model Mismatch via AGM K(m)")
    print("=" * 80)

    L = 1.0000  # m
    rel_u_L = 0.0005  # 0.05% relative standard uncertainty (aligned with textbook/07)
    rel_u_T = 0.0005  # 0.05% relative standard uncertainty (aligned with textbook/07)
    g_true = 9.80665  # m/s^2 (standard gravity)
    T0 = 2.0 * math.pi * math.sqrt(L / g_true)
    # Nominal uncorrelated GUM random uncertainty for g = 4 pi^2 L / T^2:
    # u_{g,rand} / g = sqrt((u_L/L)^2 + 4(u_T/T)^2) = sqrt(5) * 0.05% = 0.111803%
    rel_u_g = math.hypot(rel_u_L, 2.0 * rel_u_T)
    u_g_rand = g_true * rel_u_g  # 0.010964 m/s^2

    print(
        f"Setup: L = {L:.4f} m (u_L/L = {100.0*rel_u_L:.2f}%), u_T/T = {100.0*rel_u_T:.2f}%, "
        f"g_true = {g_true:.5f} m/s^2, T_0 = {T0:.6f} s."
    )
    print(
        f"Nominal random GUM uncertainty: u_{{g,rand}}/g = {100.0*rel_u_g:.4f}% "
        f"=> u_{{g,rand}} = {u_g_rand:.6f} m/s^2."
    )
    print("Exact period: T(theta_0) = T_0 * (2/pi) * K(sin^2(theta_0 / 2))")
    print("Naive small-angle estimate: g_lin = 4 pi^2 L / T(theta_0)^2\n")

    header = (
        f"{'theta_0 (deg)':>13} | {'K(m)':>10} | {'T_exact (s)':>11} | "
        f"{'g_lin (m/s^2)':>13} | {'Bias (%)':>9} | {'u_rand (m/s^2)':>14} | {'Bias/u_rand':>11}"
    )
    print(header)
    print("-" * len(header))

    z_30 = 0.0
    for deg in (2.0, 5.0, 10.0, 20.0, 30.0, 45.0, 60.0):
        rad = math.radians(deg)
        m = math.sin(0.5 * rad) ** 2
        K_m = complete_elliptic_k(m)
        if HAS_SCIPY:
            assert abs(K_m - float(ellipk(m))) < 1e-14

        T_exact = T0 * (2.0 / math.pi) * K_m
        g_lin = 4.0 * math.pi * math.pi * L / (T_exact * T_exact)
        bias_pct = 100.0 * (g_lin - g_true) / g_true
        z_bias = (g_lin - g_true) / u_g_rand
        if deg == 30.0:
            z_30 = z_bias

        print(
            f"{deg:13.1f} | {K_m:10.7f} | {T_exact:11.6f} | "
            f"{g_lin:13.6f} | {bias_pct:8.3f}% | {u_g_rand:14.6f} | {z_bias:10.2f}s"
        )

    assert abs(u_g_rand - 0.0109641677) < 1e-7
    assert abs(z_30 - (-30.347)) < 0.01
    print(
        "\nTakeaway: At theta_0 = 30 deg, the small-angle model underestimates g by -3.393%"
    )
    print(
        f"          ({z_30:.2f} sigma vs u_{{g,rand}} = {u_g_rand:.6f} m/s^2!), showing that tiny error bars"
    )
    print("          do not protect against systematic model mismatch.\n")


def part_b_correlated_gum() -> None:
    """M11: Correlated GUM propagation for textbook/07 canonical (d, S, R) & pendulum g."""
    print("=" * 80)
    print("PART B (M11): Correlated GUM Uncertainty Propagation (d=x-y, S=x+y, R=x/y & g)")
    print("=" * 80)

    # B.1 Canonical textbook/07 & Q32 pair: d = x - y, S = x + y, and R = x / y
    x_len, y_len = 100.0, 98.0  # mm
    u_x, u_y = 0.50, 0.50  # mm
    print("B.1 Canonical textbook/07 & Q32 pair: d = x - y, S = x + y (x=100.0, y=98.0, u=0.50 mm)")
    print("    and ratio R = x / y (x=10.0, y=5.0, relative u_x/x = u_y/y = 2.0%)\n")

    hdr_b1 = (
        f"{'rho':>6} | {'u(d=x-y) (mm)':>13} | {'u(S=x+y) (mm)':>13} | "
        f"{'u(R=x/y)/R (%)':>14}"
    )
    print(hdr_b1)
    print("-" * len(hdr_b1))

    rel_xy = 0.02
    for rho in (-0.9, 0.0, 0.9):
        u_d = math.sqrt(u_x**2 + u_y**2 - 2.0 * rho * u_x * u_y)
        u_s = math.sqrt(u_x**2 + u_y**2 + 2.0 * rho * u_x * u_y)
        rel_r = math.sqrt(rel_xy**2 + rel_xy**2 - 2.0 * rho * rel_xy * rel_xy)
        print(f"{rho:+6.1f} | {u_d:13.4f} | {u_s:13.4f} | {100.0 * rel_r:13.4f}%")
        if rho == 0.9:
            assert abs(u_d - math.sqrt(0.05)) < 1e-12
            assert abs(u_s - math.sqrt(0.95)) < 1e-12
            assert abs(rel_r - 0.02 * math.sqrt(0.2)) < 1e-12

    print()

    # B.2 Nonlinear pendulum formula g = 4 pi^2 L / T^2 across rho_LT in [-0.8, +0.8]
    L = 1.0000  # m
    T = 2.006409  # s
    u_L = 0.0010  # m (0.10% relative)
    u_T = 0.0010  # s (~0.05% relative => 2*u_T/T ~ 0.10%, equal contributions)
    g_est = 4.0 * math.pi * math.pi * L / (T * T)

    rel_L = u_L / L
    rel_T = u_T / T
    rel_u0 = math.sqrt(rel_L**2 + 4.0 * rel_T**2)
    u0 = g_est * rel_u0

    print("B.2 Pendulum g = 4 pi^2 L / T^2 across rho_LT in [-0.8, +0.8]:")
    print("    (u_c(g)/g)^2 = (u_L/L)^2 + 4(u_T/T)^2 - 4 * rho_LT * (u_L/L) * (u_T/T)")
    print(f"    Inputs: L = {L:.4f} +/- {u_L:.4f} m, T = {T:.6f} +/- {u_T:.4f} s, g = {g_est:.5f} m/s^2\n")

    header = f"{'rho_LT':>8} | {'u_c(g) (m/s^2)':>14} | {'Rel u_c (%)':>11} | {'Ratio u_c / u_c(0)':>18}"
    print(header)
    print("-" * len(header))

    u_neg = 0.0
    u_pos = 0.0
    for rho in (-0.8, -0.4, 0.0, 0.4, 0.8):
        rel_var = rel_L**2 + 4.0 * rel_T**2 - 4.0 * rho * rel_L * rel_T
        assert rel_var > 0.0
        rel_u = math.sqrt(rel_var)
        u_c = g_est * rel_u
        ratio = u_c / u0
        if rho == -0.8:
            u_neg = u_c
        if rho == 0.8:
            u_pos = u_c
        print(f"{rho:+8.2f} | {u_c:14.6f} | {100.0 * rel_u:10.4f}% | {ratio:18.4f}")

    assert u_neg > u0 > u_pos
    print(
        "\nTakeaway: Opposite sensitivity signs (d=x-y, R=x/y, g=4pi^2 L/T^2) cause positive"
    )
    print(
        "          correlation to cancel uncertainty, whereas same-sign sums (S=x+y) inflate it.\n"
    )


def solve_paule_mandel(ys: List[float], us: List[float]) -> Tuple[float, float, float]:
    """Compute Paule-Mandel dark uncertainty tau_PM, consensus mean, and its std uncertainty."""
    n = len(ys)
    df = float(n - 1)

    def q_of_tau2(tau2: float) -> Tuple[float, float, float]:
        ws = [1.0 / (u * u + tau2) for u in us]
        sum_w = sum(ws)
        mu = sum(w * y for w, y in zip(ws, ys)) / sum_w
        q_val = sum(w * (y - mu) ** 2 for w, y in zip(ws, ys))
        return q_val, mu, math.sqrt(1.0 / sum_w)

    q0, mu0, u_mu0 = q_of_tau2(0.0)
    if q0 <= df:
        return 0.0, mu0, u_mu0

    # Bisection on strictly decreasing Q(tau^2) - (n - 1) = 0
    lo = 0.0
    hi = max((y - mu0) ** 2 for y in ys) + max(u * u for u in us)
    while q_of_tau2(hi)[0] > df:
        hi *= 2.0

    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if q_of_tau2(mid)[0] > df:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 1e-16 * max(1.0, hi):
            break

    tau2_pm = 0.5 * (lo + hi)
    _, mu_pm, u_mu_pm = q_of_tau2(tau2_pm)
    return math.sqrt(tau2_pm), mu_pm, u_mu_pm


def part_c_intercomparison_dark_uncertainty() -> None:
    """M11: 5-lab intercomparison (textbook/07 & Q33) with signed E_n and DL/PM dark uncertainty."""
    print("=" * 80)
    print("PART C (M11): 5-Lab Intercomparison — ISO 13528 Signed E_n & Dark Uncertainty tau")
    print("=" * 80)

    # Canonical 5-laboratory intercomparison dataset from textbook/07 & Q33 (mg/kg)
    labs: List[Tuple[str, float, float]] = [
        ("Lab 1", 99.40, 0.15),
        ("Lab 2", 99.85, 0.12),
        ("Lab 3", 100.15, 0.14),
        ("Lab 4", 100.45, 0.16),
        ("Lab 5", 100.90, 0.15),
    ]
    x_ref = 100.00  # mg/kg certified reference material (CRM)
    u_ref = 0.10  # mg/kg standard uncertainty of CRM (U_CRM = 0.20 mg/kg at k = 2)
    k_cov = 2.0

    ys = [row[1] for row in labs]
    us = [row[2] for row in labs]
    n = len(labs)
    df = n - 1

    # 1. Fixed-effect inverse-variance weighted mean & Cochran Q
    ws = [1.0 / (u * u) for u in us]
    sum_w = sum(ws)
    sum_w2 = sum(w * w for w in ws)
    mu_fe = sum(w * y for w, y in zip(ws, ys)) / sum_w
    u_fe = math.sqrt(1.0 / sum_w)
    Q = sum(w * (y - mu_fe) ** 2 for w, y in zip(ws, ys))
    birge = math.sqrt(Q / df)
    i2_pct = 100.0 * max(0.0, (Q - df) / Q)

    # 2. DerSimonian-Laird dark uncertainty tau_DL
    c_dl = sum_w - sum_w2 / sum_w
    tau2_dl = max(0.0, (Q - df) / c_dl)
    tau_dl = math.sqrt(tau2_dl)
    ws_dl = [1.0 / (u * u + tau2_dl) for u in us]
    mu_dl = sum(w * y for w, y in zip(ws_dl, ys)) / sum(ws_dl)
    u_dl = math.sqrt(1.0 / sum(ws_dl))

    # 3. Paule-Mandel dark uncertainty tau_PM
    tau_pm, mu_pm, u_pm = solve_paule_mandel(ys, us)
    q_pm_check = sum(((y - mu_pm) ** 2) / (u * u + tau_pm**2) for y, u in zip(ys, us))
    assert abs(q_pm_check - df) < 1e-10

    print(
        f"Certified Reference Material: x_CRM = {x_ref:.2f} +/- {k_cov*u_ref:.2f} mg/kg "
        f"(u_CRM = {u_ref:.2f} mg/kg, k = {k_cov:.0f})\n"
    )
    header = f"{'Lab':<7} | {'y_i (mg/kg)':>11} | {'u_i (mg/kg)':>11} | {'U_i (k=2)':>10} | {'Signed E_n':>10} | {'ISO 13528':>14}"
    print(header)
    print("-" * len(header))

    U_ref = k_cov * u_ref
    en_values: List[float] = []
    for name, y_i, u_i in labs:
        U_i = k_cov * u_i
        en = (y_i - x_ref) / math.hypot(U_i, U_ref)
        en_values.append(en)
        status = "Satisfactory" if abs(en) <= 1.0 else "Unsatisfactory"
        print(f"{name:<7} | {y_i:11.2f} | {u_i:11.2f} | {U_i:10.2f} | {en:+10.3f} | {status:>14}")

    print("\nInter-laboratory Heterogeneity & Dark Uncertainty Summary:")
    print(f"  Cochran Q = {Q:.4f} (df = {df}), Birge ratio R_B = {birge:.4f}, I^2 = {i2_pct:.1f}%")
    print(f"  Fixed-effect mean      : {mu_fe:.4f} +/- {u_fe:.4f} mg/kg (ignores excess scatter)")
    print(f"  DerSimonian-Laird (DL) : tau_DL = {tau_dl:.4f} mg/kg, consensus = {mu_dl:.4f} +/- {u_dl:.4f} mg/kg")
    print(f"  Paule-Mandel (PM)      : tau_PM = {tau_pm:.4f} mg/kg, consensus = {mu_pm:.4f} +/- {u_pm:.4f} mg/kg")
    print(f"  PM secular check Q(tau_PM^2) = {q_pm_check:.10f} (exact target df = {df:.1f})")

    assert abs(Q - 59.4312) < 1e-3
    assert abs(birge - 3.8546) < 1e-3
    assert abs(tau_dl - 0.5312) < 1e-3
    assert abs(tau_pm - 0.5515) < 1e-3
    assert u_pm > u_fe and u_dl > u_fe
    print()


def main() -> None:
    mode_tag = "stdlib + SciPy cross-checks" if HAS_SCIPY else "pure Python stdlib"
    print(f"Example 04 running in [{mode_tag}] mode.\n")
    part_a_pendulum_model_mismatch()
    part_b_correlated_gum()
    part_c_intercomparison_dark_uncertainty()
    print("ALL CHECKS PASSED (Example 04).")


if __name__ == "__main__":
    main()
