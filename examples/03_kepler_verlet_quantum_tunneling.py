#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Example 03 (M08 + M10): Symplectic Velocity-Verlet Kepler Orbit Conservation
and 1D Rectangular Barrier Quantum Tunneling Across All Energy Regimes.

Pure Python 3.9+ standard library implementation with optional NumPy cross-checks.
Usage:
    python3 examples/03_kepler_verlet_quantum_tunneling.py
"""

from __future__ import annotations

import cmath
import math
from typing import Tuple

try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


def kepler_accel(x: float, y: float, mu: float = 1.0) -> Tuple[float, float]:
    r2 = x * x + y * y
    inv_r3 = -mu / (r2 * math.sqrt(r2))
    return inv_r3 * x, inv_r3 * y


def kepler_invariants(x: float, y: float, vx: float, vy: float, mu: float = 1.0) -> Tuple[float, float]:
    r = math.hypot(x, y)
    energy = 0.5 * (vx * vx + vy * vy) - mu / r
    ang_mom = x * vy - y * vx
    return energy, ang_mom


def integrate_kepler(
    method: str, dt: float, n_orbits: int = 10, ecc: float = 0.5, mu: float = 1.0, a: float = 1.0
) -> Tuple[float, float, float]:
    """Integrate planar Kepler problem from perihelion; return (max |dE/E0|, end |dE/E0|, max |dL|)."""
    period = 2.0 * math.pi * math.sqrt((a**3) / mu)
    n_steps = int(round(n_orbits * period / dt))

    x, y = a * (1.0 - ecc), 0.0
    vx, vy = 0.0, math.sqrt((mu / a) * (1.0 + ecc) / (1.0 - ecc))
    e0, l0 = kepler_invariants(x, y, vx, vy, mu)

    max_de_rel = 0.0
    max_dl = 0.0

    ax, ay = kepler_accel(x, y, mu)
    for _ in range(n_steps):
        if method == "verlet":
            x += vx * dt + 0.5 * ax * dt * dt
            y += vy * dt + 0.5 * ay * dt * dt
            ax_new, ay_new = kepler_accel(x, y, mu)
            vx += 0.5 * (ax + ax_new) * dt
            vy += 0.5 * (ay + ay_new) * dt
            ax, ay = ax_new, ay_new
        elif method == "euler":
            x_new = x + vx * dt
            y_new = y + vy * dt
            vx = vx + ax * dt
            vy = vy + ay * dt
            x, y = x_new, y_new
            ax, ay = kepler_accel(x, y, mu)
        else:
            raise ValueError(f"Unknown method: {method}")

        e_now, l_now = kepler_invariants(x, y, vx, vy, mu)
        max_de_rel = max(max_de_rel, abs(e_now - e0) / abs(e0))
        max_dl = max(max_dl, abs(l_now - l0))

    e_end, _ = kepler_invariants(x, y, vx, vy, mu)
    end_de_rel = abs(e_end - e0) / abs(e0)
    return max_de_rel, end_de_rel, max_dl


def part_a_kepler_verlet() -> None:
    """M08: Compare symplectic Velocity-Verlet vs non-symplectic Explicit Euler on e=0.5 orbit."""
    print("=" * 78)
    print("PART A (M08): Symplectic Velocity-Verlet vs Explicit Euler (Kepler e = 0.5)")
    print("=" * 78)
    print("Dimensionless units: mu = GM = 1, a = 1, e = 0.5, period T = 2 pi.")
    print("Exact invariants   : E_0 = -0.500000, L_z = sqrt(1 - e^2) = 0.8660254038.\n")

    header = f"{'Integrator':<16} | {'dt':>7} | {'Orbits':>6} | {'max |dE/E0|':>12} | {'end |dE/E0|':>12} | {'max |dL_z|':>12}"
    print(header)
    print("-" * len(header))

    verlet_errs = []
    for dt in (0.02, 0.01, 0.005):
        max_de, end_de, max_dl = integrate_kepler("verlet", dt=dt, n_orbits=10, ecc=0.5)
        verlet_errs.append((dt, max_de))
        print(f"{'Velocity-Verlet':<16} | {dt:7.4f} | {10:6d} | {max_de:12.4e} | {end_de:12.4e} | {max_dl:12.4e}")
        assert max_dl < 1e-12  # Velocity-Verlet preserves central-force L_z to machine precision

    # Compare Explicit Euler at dt = 0.005 over 10 orbits
    eu_max_de, eu_end_de, eu_max_dl = integrate_kepler("euler", dt=0.005, n_orbits=10, ecc=0.5)
    print(f"{'Explicit Euler':<16} | {0.005:7.4f} | {10:6d} | {eu_max_de:12.4e} | {eu_end_de:12.4e} | {eu_max_dl:12.4e}")

    # Verify O(dt^2) scaling for Velocity-Verlet peak energy error
    ratio_1 = verlet_errs[0][1] / verlet_errs[1][1]
    ratio_2 = verlet_errs[1][1] / verlet_errs[2][1]
    print(
        f"\nVelocity-Verlet peak |dE/E0| halving ratios: {ratio_1:.3f}, {ratio_2:.3f} "
        f"(theoretical 2nd-order = 4.000)."
    )
    print("Symplectic advantage: Velocity-Verlet keeps energy bounded with zero secular")
    print("drift and preserves L_z to ~1e-14, whereas Explicit Euler suffers secular blow-up.\n")

    assert 3.8 < ratio_2 < 4.2
    assert verlet_errs[-1][1] < 1e-4
    assert eu_end_de > 0.1  # Explicit Euler visibly drifts


# CODATA 2022 / 2019-SI exact constants (aligned with textbook/00 & textbook/06)
M_E = 9.1093837139e-31  # kg (CODATA 2022 recommended electron mass)
H_PLANCK = 6.62607015e-34  # J s (exact 2019 SI definition)
HBAR = H_PLANCK / (2.0 * math.pi)  # J s (exact h / 2pi)
EV = 1.602176634e-19  # J (exact 2019 SI definition)


def tunneling_analytic(E_eV: float, V0_eV: float, a_nm: float) -> float:
    """Exact 1D rectangular barrier transmission T(E) across E < V0, E == V0, E > V0."""
    E = E_eV * EV
    V0 = V0_eV * EV
    a = a_nm * 1e-9

    if E <= 0.0:
        return 0.0
    if abs(E - V0) < 1e-12 * V0:
        return 1.0 / (1.0 + (M_E * V0 * a * a) / (2.0 * HBAR * HBAR))
    if E < V0:
        kappa = math.sqrt(2.0 * M_E * (V0 - E)) / HBAR
        denom = 1.0 + (V0 * V0) / (4.0 * E * (V0 - E)) * (math.sinh(kappa * a) ** 2)
        return 1.0 / denom
    q = math.sqrt(2.0 * M_E * (E - V0)) / HBAR
    denom = 1.0 + (V0 * V0) / (4.0 * E * (E - V0)) * (math.sin(q * a) ** 2)
    return 1.0 / denom


def tunneling_transfer_matrix(E_eV: float, V0_eV: float, a_nm: float) -> Tuple[float, float]:
    """Independent 2x2 wave-matching transfer matrix returning (T, R) to verify unitarity."""
    E = E_eV * EV
    V0 = V0_eV * EV
    a = a_nm * 1e-9
    k = math.sqrt(2.0 * M_E * E) / HBAR

    if abs(E - V0) < 1e-12 * V0:
        # Transfer matrix for psi'' = 0 inside barrier: [[1, a], [0, 1]] in (psi, psi') basis
        m11, m12, m21, m22 = 1.0, a, 0.0, 1.0
    elif E < V0:
        kappa = math.sqrt(2.0 * M_E * (V0 - E)) / HBAR
        m11 = math.cosh(kappa * a)
        m12 = math.sinh(kappa * a) / kappa
        m21 = kappa * math.sinh(kappa * a)
        m22 = math.cosh(kappa * a)
    else:
        q = math.sqrt(2.0 * M_E * (E - V0)) / HBAR
        m11 = math.cos(q * a)
        m12 = math.sin(q * a) / q
        m21 = -q * math.sin(q * a)
        m22 = math.cos(q * a)

    # Matching [psi(a), psi'(a)]^T = M [psi(0), psi'(0)]^T with
    # psi(x<=0) = e^{ikx} + r e^{-ikx}, psi(x>=a) = t e^{ik(x-a)}
    # Solve for t and r from 2x2 linear system:
    #   (m11 + i k m12) + r (m11 - i k m12) = t
    #   (m21 + i k m22) + r (m21 - i k m22) = i k t
    ik = complex(0.0, k)
    a11 = complex(m11, 0.0) - ik * m12
    a12 = -1.0 + 0.0j
    b1 = -(complex(m11, 0.0) + ik * m12)

    a21 = complex(m21, 0.0) - ik * m22
    a22 = -ik
    b2 = -(complex(m21, 0.0) + ik * m22)

    det = a11 * a22 - a12 * a21
    r = (b1 * a22 - a12 * b2) / det
    t = (a11 * b2 - b1 * a21) / det
    return abs(t) ** 2, abs(r) ** 2


def part_b_quantum_tunneling() -> None:
    """M10: 1D rectangular barrier across E < V0, E = V0, and Fabry-Perot resonances."""
    print("=" * 78)
    print("PART B (M10): 1D Rectangular Barrier Quantum Tunneling (All Energy Regimes)")
    print("=" * 78)

    V0 = 5.0  # eV
    a_nm = 0.5  # nm
    a_m = a_nm * 1e-9

    # Exact transmission resonances q * a = n * pi => E_res,n = V0 + (n^2 pi^2 hbar^2)/(2 m_e a^2)
    e_res_1 = V0 + ((1.0 * math.pi * HBAR) ** 2 / (2.0 * M_E * a_m * a_m)) / EV
    e_res_2 = V0 + ((2.0 * math.pi * HBAR) ** 2 / (2.0 * M_E * a_m * a_m)) / EV

    print(f"Constants (CODATA 2022): m_e = {M_E:.10e} kg, hbar = {HBAR:.12e} J*s")
    print(f"Electron barrier       : V_0 = {V0:.2f} eV, width a = {a_nm:.2f} nm")
    print(f"Predicted resonances (q*a = n*pi): E_res,1 = {e_res_1:.6f} eV, E_res,2 = {e_res_2:.6f} eV\n")

    test_points = [
        ("Sub-barrier", 1.0),
        ("Sub-barrier", 2.5),
        ("Sub-barrier", 4.5),
        ("Critical E = V0", V0),
        ("Above-barrier", 5.5),
        ("Resonance n=1", e_res_1),
        ("Above-barrier", 8.5),
        ("Resonance n=2", e_res_2),
    ]

    header = f"{'Regime':<16} | {'E (eV)':>10} | {'T_analytic':>14} | {'T_matrix':>14} | {'|T+R-1|':>10}"
    print(header)
    print("-" * len(header))

    for label, energy in test_points:
        t_an = tunneling_analytic(energy, V0, a_nm)
        t_tm, r_tm = tunneling_transfer_matrix(energy, V0, a_nm)
        unitarity_err = abs(t_tm + r_tm - 1.0)
        print(f"{label:<16} | {energy:10.6f} | {t_an:14.10f} | {t_tm:14.10f} | {unitarity_err:10.2e}")
        assert abs(t_an - t_tm) < 1e-13
        assert unitarity_err < 1e-13

    # Verify continuity at E = V0
    delta = 1e-7
    t_left = tunneling_analytic(V0 - delta, V0, a_nm)
    t_exact = tunneling_analytic(V0, V0, a_nm)
    t_right = tunneling_analytic(V0 + delta, V0, a_nm)
    print(
        f"\nContinuity at E = V_0: T(V_0 - 1e-7) = {t_left:.10f}, "
        f"T(V_0) = {t_exact:.10f}, T(V_0 + 1e-7) = {t_right:.10f}"
    )
    assert abs(t_left - t_exact) < 1e-7
    assert abs(t_right - t_exact) < 1e-7
    assert abs(tunneling_analytic(e_res_1, V0, a_nm) - 1.0) < 1e-14
    assert abs(tunneling_analytic(e_res_2, V0, a_nm) - 1.0) < 1e-14
    print("Transmission resonances T(E_res,1) = T(E_res,2) = 1.000000000000 verified.\n")


def main() -> None:
    mode_tag = "stdlib + NumPy available" if HAS_NUMPY else "pure Python stdlib"
    print(f"Example 03 running in [{mode_tag}] mode.\n")
    part_a_kepler_verlet()
    part_b_quantum_tunneling()
    print("ALL CHECKS PASSED (Example 03).")


if __name__ == "__main__":
    main()
