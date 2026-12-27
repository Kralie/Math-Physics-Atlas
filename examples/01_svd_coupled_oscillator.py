#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Example 01 (M01 + M12): Coupled Oscillator Normal Modes, Exact 2x2 SVD,
Condition Number of a Shear Matrix, and N-Body Chain O(1/N^2) Convergence.

Pure Python 3.9+ standard library implementation with optional NumPy cross-checks.
Usage:
    python3 examples/01_svd_coupled_oscillator.py
"""

from __future__ import annotations

import math
from typing import List, Tuple

try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


def mat_mul_2x2(
    a: Tuple[Tuple[float, float], Tuple[float, float]],
    b: Tuple[Tuple[float, float], Tuple[float, float]],
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    return (
        (a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]),
        (a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]),
    )


def frobenius_diff_2x2(
    a: Tuple[Tuple[float, float], Tuple[float, float]],
    b: Tuple[Tuple[float, float], Tuple[float, float]],
) -> float:
    return math.sqrt(
        sum((a[i][j] - b[i][j]) ** 2 for i in range(2) for j in range(2))
    )


def part_a_coupled_oscillator() -> None:
    """M01: 2-mass symmetric coupled oscillator normal-mode decomposition."""
    print("=" * 74)
    print("PART A (M01): 2-Mass Coupled Oscillator Normal Modes & Energy Conservation")
    print("=" * 74)

    m = 1.0  # kg (equal masses)
    k = 1.0  # N/m (wall springs)
    kc = 2.0  # N/m (coupling spring, aligned with textbook/01 M01-E1 & Q02)

    # Stiffness matrix K = [[k + kc, -kc], [-kc, k + kc]]
    K = ((k + kc, -kc), (-kc, k + kc))
    inv_sqrt2 = 1.0 / math.sqrt(2.0)

    # Orthonormal eigenvectors Q (columns: q1 in-phase, q2 out-of-phase)
    Q = ((inv_sqrt2, inv_sqrt2), (inv_sqrt2, -inv_sqrt2))
    QT = ((Q[0][0], Q[1][0]), (Q[0][1], Q[1][1]))

    lam1 = k / m
    lam2 = (k + 2.0 * kc) / m
    omega1 = math.sqrt(lam1)
    omega2 = math.sqrt(lam2)
    Lam = ((lam1, 0.0), (0.0, lam2))

    reconstructed = mat_mul_2x2(mat_mul_2x2(Q, Lam), QT)
    ortho = mat_mul_2x2(QT, Q)
    eye2 = ((1.0, 0.0), (0.0, 1.0))

    rec_err = frobenius_diff_2x2(K, reconstructed)
    ortho_err = frobenius_diff_2x2(ortho, eye2)

    print(f"Parameters : m = {m:.1f} kg, k = {k:.1f} N/m, k_c = {kc:.1f} N/m")
    print(f"Mode 1 (in-phase)     : omega_1 = {omega1:.10f} rad/s (= 1.000000), q_1 = [1,  1]^T / sqrt(2)")
    print(f"Mode 2 (out-of-phase) : omega_2 = {omega2:.10f} rad/s (= sqrt(5) = {omega2:.6f}), q_2 = [1, -1]^T / sqrt(2)")
    print(f"Orthonormality ||Q^T Q - I||_F  = {ortho_err:.3e}")
    print(f"Spectral recon ||K - Q L Q^T||_F = {rec_err:.3e}")

    # Initial condition x(0) = [1, 0]^T m, v(0) = [0, 0]^T m/s -> beats between masses
    e_init = 0.5 * (K[0][0] * 1.0**2)
    max_e_err = 0.0
    for step in range(101):
        t = step * 0.25
        x1 = 0.5 * (math.cos(omega1 * t) + math.cos(omega2 * t))
        x2 = 0.5 * (math.cos(omega1 * t) - math.cos(omega2 * t))
        v1 = -0.5 * (omega1 * math.sin(omega1 * t) + omega2 * math.sin(omega2 * t))
        v2 = -0.5 * (omega1 * math.sin(omega1 * t) - omega2 * math.sin(omega2 * t))
        kinetic = 0.5 * m * (v1 * v1 + v2 * v2)
        potential = 0.5 * (k * x1 * x1 + k * x2 * x2 + kc * (x1 - x2) ** 2)
        max_e_err = max(max_e_err, abs((kinetic + potential) - e_init))

    print(f"Exact total energy E_0 = {e_init:.6f} J; max |E(t) - E_0| over [0, 25 s] = {max_e_err:.3e} J")

    if HAS_NUMPY:
        w_np, _ = np.linalg.eigh(np.array(K, dtype=float) / m)
        np_err = float(np.max(np.abs(np.sqrt(w_np) - np.array([omega1, omega2]))))
        print(f"NumPy eigh cross-check max |Delta omega| = {np_err:.3e} rad/s")

    assert ortho_err < 1e-14
    assert rec_err < 1e-14
    assert max_e_err < 1e-14
    print()


def exact_shear_svd(
    gamma: float,
) -> Tuple[
    Tuple[Tuple[float, float], Tuple[float, float]],
    Tuple[float, float],
    Tuple[Tuple[float, float], Tuple[float, float]],
]:
    """Closed-form SVD A = U Sigma V^T for the 2x2 shear matrix [[1, gamma], [0, 1]]."""
    if gamma == 0.0:
        eye = ((1.0, 0.0), (0.0, 1.0))
        return eye, (1.0, 1.0), eye

    # Eigenvalues of A^T A = [[1, gamma], [gamma, 1 + gamma^2]]
    s = math.hypot(gamma, 2.0)  # sqrt(gamma^2 + 4)
    sigma1 = 0.5 * (s + abs(gamma))
    sigma2 = 0.5 * (s - abs(gamma))

    # First right singular vector v1 satisfies (A^T A - sigma1^2 I) v1 = 0
    # Row 1: (1 - sigma1^2) v1_x + gamma v1_y = 0 => v1 proportional to (gamma, sigma1^2 - 1)
    vx, vy = gamma, sigma1 * sigma1 - 1.0
    nv = math.hypot(vx, vy)
    v1 = (vx / nv, vy / nv)
    v2 = (-v1[1], v1[0])
    V = ((v1[0], v2[0]), (v1[1], v2[1]))
    VT = ((V[0][0], V[1][0]), (V[0][1], V[1][1]))

    # Left singular vectors u_i = (A v_i) / sigma_i
    u1 = ((v1[0] + gamma * v1[1]) / sigma1, v1[1] / sigma1)
    u2 = ((v2[0] + gamma * v2[1]) / sigma2, v2[1] / sigma2)
    U = ((u1[0], u2[0]), (u1[1], u2[1]))
    return U, (sigma1, sigma2), VT


def part_b_shear_svd() -> None:
    """M01: Exact SVD and 2-norm condition number of defective 2x2 shear matrices."""
    print("=" * 74)
    print("PART B (M01): Exact SVD & Condition Number of Shear Matrix A(gamma)")
    print("=" * 74)
    print("Note: For gamma != 0, A(gamma) = [[1, gamma], [0, 1]] is defective")
    print("      (eigenvalues lambda_1 = lambda_2 = 1, only one eigenvector),")
    print("      yet its SVD A = U Sigma V^T always exists and quantifies stretching.\n")

    header = f"{'gamma':>7} | {'sigma_1':>12} | {'sigma_2':>12} | {'kappa_2':>12} | {'log10(k)':>8} | {'||A-USV^T||_F':>13}"
    print(header)
    print("-" * len(header))

    for gamma in (0.0, 1.0, 2.0, 5.0, 10.0, 100.0):
        A = ((1.0, gamma), (0.0, 1.0))
        U, (s1, s2), VT = exact_shear_svd(gamma)
        Sig = ((s1, 0.0), (0.0, s2))
        rec = mat_mul_2x2(mat_mul_2x2(U, Sig), VT)
        err = frobenius_diff_2x2(A, rec)
        kappa = s1 / s2
        digits_lost = math.log10(kappa)
        print(
            f"{gamma:7.1f} | {s1:12.6f} | {s2:12.6f} | {kappa:12.4f} | {digits_lost:8.3f} | {err:13.3e}"
        )
        assert abs(s1 * s2 - 1.0) < 1e-12  # det(A) = 1
        assert err < 1e-12

        if HAS_NUMPY:
            sv_np = np.linalg.svd(np.array(A, dtype=float), compute_uv=False)
            assert abs(sv_np[0] - s1) < 1e-12
            assert abs(sv_np[1] - s2) < 1e-12

    if HAS_NUMPY:
        print("\nNumPy svd cross-check: exact match (< 1e-12) across all shear values.")
    print()


def part_c_chain_convergence() -> None:
    """M12: N-body fixed-end oscillator chain convergence to continuum wave/quantum spectrum."""
    print("=" * 74)
    print("PART C (M12): N-Body Oscillator Chain -> Continuum Spectrum O(1/N^2)")
    print("=" * 74)
    print("Fixed length L = 1.0 m, wave speed c = 1.0 m/s, lattice spacing a = L/(N+1).")
    print("Exact discrete dispersion : omega_{N,n} = 2(N+1)(c/L) sin(n pi / (2(N+1)))")
    print("Continuum limit           : omega_{inf,n} = n pi c / L")
    print("Asymptotic relative error : 1 - omega_{N,n}/omega_{inf,n} ~ (n pi)^2 / (24 (N+1)^2)\n")

    L = 1.0
    c = 1.0
    ns = [10, 20, 40, 80, 160, 320]
    mode = 1
    omega_inf = mode * math.pi * c / L

    header = f"{'N':>5} | {'omega_{N,1} (rad/s)':>19} | {'rel_err':>12} | {'asymp_err':>12} | {'obs_order p':>11}"
    print(header)
    print("-" * len(header))

    prev_n_plus_1: float = 0.0
    prev_err: float = 0.0
    orders: List[float] = []

    for N in ns:
        omega_disc = 2.0 * (N + 1) * (c / L) * math.sin(mode * math.pi / (2.0 * (N + 1)))
        rel_err = (omega_inf - omega_disc) / omega_inf
        asymp_err = (mode * math.pi) ** 2 / (24.0 * (N + 1) ** 2)

        if prev_err > 0.0:
            order = math.log(prev_err / rel_err) / math.log((N + 1) / prev_n_plus_1)
            orders.append(order)
            order_str = f"{order:11.6f}"
        else:
            order_str = f"{'--':>11}"

        print(f"{N:5d} | {omega_disc:19.10f} | {rel_err:12.4e} | {asymp_err:12.4e} | {order_str}")
        prev_n_plus_1 = float(N + 1)
        prev_err = rel_err

    # Verify observed convergence order approaches 2.00
    assert abs(orders[-1] - 2.0) < 1e-3

    # Cross-check tridiagonal stiffness matrix eigenvalues for N = 20 if NumPy available
    if HAS_NUMPY:
        N_check = 20
        scale = ((N_check + 1) * c / L) ** 2
        mat = np.zeros((N_check, N_check), dtype=float)
        np.fill_diagonal(mat, 2.0 * scale)
        np.fill_diagonal(mat[1:, :], -1.0 * scale)
        np.fill_diagonal(mat[:, 1:], -1.0 * scale)
        eigs = np.sqrt(np.linalg.eigvalsh(mat))
        analytic = np.array(
            [
                2.0 * (N_check + 1) * (c / L) * math.sin(k_mode * math.pi / (2.0 * (N_check + 1)))
                for k_mode in range(1, N_check + 1)
            ]
        )
        max_spec_err = float(np.max(np.abs(eigs - analytic)))
        print(
            f"\nNumPy tridiagonal eigvalsh check (N = {N_check}, all {N_check} modes): "
            f"max |Delta omega| = {max_spec_err:.3e} rad/s"
        )
        assert max_spec_err < 1e-11
    print()


def main() -> None:
    mode_tag = "stdlib + NumPy cross-checks" if HAS_NUMPY else "pure Python stdlib"
    print(f"Example 01 running in [{mode_tag}] mode.\n")
    part_a_coupled_oscillator()
    part_b_shear_svd()
    part_c_chain_convergence()
    print("ALL CHECKS PASSED (Example 01).")


if __name__ == "__main__":
    main()
