#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Example 02 (M06 + PR02): Square-Wave Wilbraham-Gibbs Overshoot (~8.949%),
Parseval Energy Convergence, Chirped Gaussian Time-Frequency Uncertainty,
and Nyquist-Shannon Aliasing Demonstration.

Pure Python 3.9+ standard library implementation with optional NumPy/SciPy cross-checks.
Usage:
    python3 examples/02_fourier_gibbs_uncertainty.py
"""

from __future__ import annotations

import cmath
import math
from typing import List

try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    from scipy.special import sici

    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False


def sine_integral_series(x: float, terms: int = 30) -> float:
    """High-precision Si(x) = integral_0^x (sin t / t) dt via alternating Taylor series."""
    total = 0.0
    term = x
    for k in range(terms):
        total += term / (2 * k + 1)
        term *= -(x * x) / ((2 * k + 2) * (2 * k + 3))
    return total


def part_a_gibbs_and_parseval() -> None:
    """M06: Square-wave partial sums, Wilbraham-Gibbs overshoot, and Parseval energy."""
    print("=" * 76)
    print("PART A (M06): Square-Wave Wilbraham-Gibbs Overshoot & Parseval Convergence")
    print("=" * 76)
    print("Unit square wave f(x) = sgn(sin x) on (-pi, pi), jump Delta = 2.")
    print("Partial sum: S_M(x) = (4/pi) sum_{k=1}^M sin((2k-1)x) / (2k-1)")
    print("First overshoot peak occurs exactly at x* = pi / (2M).\n")

    si_pi = sine_integral_series(math.pi)
    exact_gibbs_jump_frac = si_pi / math.pi - 0.5  # ~0.089489872236 (8.949% of jump Delta=2)
    exact_peak_val = 2.0 * si_pi / math.pi  # ~1.178979744472

    if HAS_SCIPY:
        si_scipy, _ = sici(math.pi)
        assert abs(si_pi - float(si_scipy)) < 1e-15

    header = (
        f"{'M':>5} | {'S_M(pi/2M)':>12} | {'Overshoot/Jump (%)':>18} | "
        f"{'Parseval P_M':>12} | {'L2 Residual (1-P_M)':>19}"
    )
    print(header)
    print("-" * len(header))

    for M in (5, 10, 25, 50, 100, 500, 2000):
        x_star = math.pi / (2.0 * M)
        s_peak = (4.0 / math.pi) * sum(
            math.sin((2 * k - 1) * x_star) / (2 * k - 1) for k in range(1, M + 1)
        )
        overshoot_jump_pct = 100.0 * (s_peak - 1.0) / 2.0
        parseval_power = (8.0 / (math.pi * math.pi)) * sum(
            1.0 / ((2 * k - 1) ** 2) for k in range(1, M + 1)
        )
        l2_residual = 1.0 - parseval_power
        print(
            f"{M:5d} | {s_peak:12.8f} | {overshoot_jump_pct:17.5f}% | "
            f"{parseval_power:12.8f} | {l2_residual:19.6e}"
        )

    print(
        f"\nExact asymptotic limit (M -> inf): peak = {exact_peak_val:.8f}, "
        f"overshoot / jump = {100.0 * exact_gibbs_jump_frac:.6f}% (Si(pi)/pi - 1/2)."
    )
    print("Takeaway: L2 residual decays as O(1/M) -> 0, while the L_inf Gibbs overshoot")
    print("          persists at ~8.949% of the jump height (17.898% above plateau +1).\n")

    # Verify M=2000 matches theoretical limit closely
    x_2000 = math.pi / 4000.0
    s_2000 = (4.0 / math.pi) * sum(
        math.sin((2 * k - 1) * x_2000) / (2 * k - 1) for k in range(1, 2001)
    )
    assert abs((s_2000 - 1.0) / 2.0 - exact_gibbs_jump_frac) < 1e-6


def part_b_chirped_gaussian_uncertainty() -> None:
    """M06: Numerical verification of Delta_t * Delta_omega = (1/2) sqrt(1 + beta^2)."""
    print("=" * 76)
    print("PART B (M06): Chirped Gaussian Time-Frequency Uncertainty Product")
    print("=" * 76)
    print("Wavepacket: psi(t) = (2 pi a^2)^(-1/4) exp(-t^2 (1 - i beta) / (4 a^2))")
    # Parameter mapping to textbook M06 Ex 6B (psi(t) ~ exp(-(1 + i*beta) * t^2 / (2 * sigma^2))):
    # setting sigma = sqrt(2) * a gives 2 * sigma^2 = 4 * a^2, so Delta_t = a = sigma / sqrt(2),
    # and Delta_omega = sqrt(1 + beta^2) / (2a) = sqrt(1 + beta^2) / (sqrt(2) * sigma).
    # (Flipping the sign of beta reverses chirp direction without changing |psi'(t)|^2 or Delta_t * Delta_omega.)
    print("Textbook M06 mapping: sigma = sqrt(2)*a  =>  4*a^2 = 2*sigma^2, Delta_t = a = sigma/sqrt(2)")
    print("Exact relation: Delta_t = a, Delta_omega = sqrt(1 + beta^2) / (2a)")
    print("                Delta_t * Delta_omega = (1/2) * sqrt(1 + beta^2) >= 1/2.\n")

    a = 1.0  # s (equivalently textbook M06 sigma = sqrt(2) * a = 1.414214 s)
    N = 1024
    T_span = 40.0  # s, symmetric window [-20, 20)
    dt = T_span / N
    dw = 2.0 * math.pi / T_span

    header = (
        f"{'beta':>6} | {'Delta_t (s)':>11} | {'Delta_w (rad/s)':>15} | "
        f"{'Numeric Product':>15} | {'Exact 0.5*sqrt(1+b^2)':>21} | {'Abs Error':>10}"
    )
    print(header)
    print("-" * len(header))

    norm_factor = (2.0 * math.pi * a * a) ** (-0.25)

    for beta in (0.0, 0.5, 1.0, 2.0, 4.0):
        ts = [-0.5 * T_span + n * dt for n in range(N)]
        psi = [
            norm_factor * cmath.exp(-(t * t) / (4.0 * a * a) * complex(1.0, -beta))
            for t in ts
        ]

        # Time-domain variance
        p_t = [abs(z) ** 2 for z in psi]
        norm_t = sum(p_t) * dt
        var_t = sum((t * t) * p for t, p in zip(ts, p_t)) * dt / norm_t
        sigma_t = math.sqrt(var_t)

        # Frequency-domain variance via FFT (NumPy) or radix-2 Cooley-Tukey / exact grid
        if HAS_NUMPY:
            psi_arr = np.array(psi, dtype=np.complex128)
            # Shift origin to index 0 before FFT so phase is centered
            spec = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(psi_arr)))
            freqs = np.fft.fftshift(np.fft.fftfreq(N, d=dt)) * 2.0 * math.pi
            p_w = np.abs(spec) ** 2
            var_w = float(np.sum((freqs**2) * p_w) / np.sum(p_w))
            sigma_w = math.sqrt(var_w)
        else:
            # Pure-Python radix-2 iterative Cooley-Tukey FFT
            def fft_radix2(x: List[complex]) -> List[complex]:
                n = len(x)
                out = list(x)
                j = 0
                for i in range(1, n):
                    bit = n >> 1
                    while j & bit:
                        j ^= bit
                        bit >>= 1
                    j ^= bit
                    if i < j:
                        out[i], out[j] = out[j], out[i]
                length = 2
                while length <= n:
                    angle = -2.0 * math.pi / length
                    wlen = complex(math.cos(angle), math.sin(angle))
                    for i in range(0, n, length):
                        w = 1.0 + 0.0j
                        half = length // 2
                        for k in range(half):
                            u = out[i + k]
                            v = out[i + k + half] * w
                            out[i + k] = u + v
                            out[i + k + half] = u - v
                            w *= wlen
                    length <<= 1
                return out

            half_n = N // 2
            psi_shifted = psi[half_n:] + psi[:half_n]
            spec_raw = fft_radix2(psi_shifted)
            spec_centered = spec_raw[half_n:] + spec_raw[:half_n]
            freqs_list = [(k - half_n) * dw for k in range(N)]
            p_w_list = [abs(z) ** 2 for z in spec_centered]
            norm_w = sum(p_w_list)
            var_w = sum((w * w) * p for w, p in zip(freqs_list, p_w_list)) / norm_w
            sigma_w = math.sqrt(var_w)

        prod_num = sigma_t * sigma_w
        prod_exact = 0.5 * math.sqrt(1.0 + beta * beta)
        err = abs(prod_num - prod_exact)
        print(
            f"{beta:6.1f} | {sigma_t:11.6f} | {sigma_w:15.6f} | "
            f"{prod_num:15.10f} | {prod_exact:21.10f} | {err:10.2e}"
        )
        assert err < 1e-8
    print()


def part_c_nyquist_aliasing() -> None:
    """PR02: Discrete sampling and Nyquist aliasing (9 Hz @ f_s = 10 Hz -> -1 Hz sine wave)."""
    print("=" * 76)
    print("PART C (PR02): Nyquist-Shannon Sampling & Aliasing Demonstration")
    print("=" * 76)

    f_true = 9.0  # Hz (aligned with PR02)
    fs_good = 100.0  # Hz (Nyquist = 50 Hz > 9 Hz)
    fs_alias = 10.0  # Hz (Nyquist = 5 Hz < 9 Hz)
    f_alias_signed = f_true - round(f_true / fs_alias) * fs_alias  # 9 - 10 = -1 Hz
    f_alias_abs = abs(f_alias_signed)  # 1 Hz

    # Sample-by-sample identity on t_n = n / fs_alias for sine wave (signed phase reversal!)
    n_samples = 20  # 2.0 s observation window -> Delta_f = 0.5 Hz
    samples_true = [math.sin(2.0 * math.pi * f_true * n / fs_alias) for n in range(n_samples)]
    samples_alias = [math.sin(2.0 * math.pi * f_alias_signed * n / fs_alias) for n in range(n_samples)]
    max_sample_diff = max(abs(a - b) for a, b in zip(samples_true, samples_alias))

    # General cosine folding identity: cos(2*pi*f_0*t_n) == cos(2*pi*|f_0 - k*f_s|*t_n)
    cos_true = [math.cos(2.0 * math.pi * f_true * n / fs_alias) for n in range(n_samples)]
    cos_alias = [math.cos(2.0 * math.pi * f_alias_abs * n / fs_alias) for n in range(n_samples)]
    max_cos_diff = max(abs(a - b) for a, b in zip(cos_true, cos_alias))

    def dominant_dft_frequency(signal: List[float], fs: float) -> float:
        n = len(signal)
        best_f = 0.0
        best_mag = -1.0
        for k in range(1, n // 2):
            re = sum(signal[m] * math.cos(2.0 * math.pi * k * m / n) for m in range(n))
            im = -sum(signal[m] * math.sin(2.0 * math.pi * k * m / n) for m in range(n))
            mag = math.hypot(re, im)
            if mag > best_mag:
                best_mag = mag
                best_f = k * fs / n
        return best_f

    n_good = 200  # 2.0 s window at 100 Hz -> Delta_f = 0.5 Hz
    sig_good = [math.sin(2.0 * math.pi * f_true * n / fs_good) for n in range(n_good)]
    f_peak_good = dominant_dft_frequency(sig_good, fs_good)
    f_peak_alias = dominant_dft_frequency(samples_true, fs_alias)

    print(f"True continuous sine tone    : f_0 = {f_true:.1f} Hz (PR02 benchmark)")
    print(f"Oversampled (f_s = {fs_good:.1f} Hz, f_N = {fs_good/2:.1f} Hz) -> DFT peak = {f_peak_good:.1f} Hz")
    print(f"Undersampled (f_s = {fs_alias:.1f} Hz, f_N = {fs_alias/2:.1f} Hz) -> DFT peak = {f_peak_alias:.1f} Hz")
    print(
        f"Signed aliased frequency     : f_0 - round(f_0/f_s)*f_s = {f_alias_signed:+.1f} Hz "
        f"(phase-inverted: sin(2pi*9*t_n) = -sin(2pi*1*t_n))"
    )
    print(f"Max pointwise sine diff   |sin(2pi*9*t_n) - sin(2pi*(-1)*t_n)| = {max_sample_diff:.3e}")
    print(f"General cosine folding    |cos(2pi*9*t_n) - cos(2pi*1*t_n)|    = {max_cos_diff:.3e}")

    # Secondary cosine-folding check (17 Hz @ 20 Hz -> 3 Hz)
    f_cos2, fs_cos2 = 17.0, 20.0
    f_fold2 = abs(f_cos2 - round(f_cos2 / fs_cos2) * fs_cos2)
    diff_cos2 = max(
        abs(math.cos(2.0 * math.pi * f_cos2 * n / fs_cos2) - math.cos(2.0 * math.pi * f_fold2 * n / fs_cos2))
        for n in range(40)
    )
    print(
        f"Secondary cosine check    : {f_cos2:.1f} Hz @ f_s = {fs_cos2:.1f} Hz -> "
        f"|f_0 - k*f_s| = {f_fold2:.1f} Hz (max diff = {diff_cos2:.3e})"
    )

    assert abs(f_peak_good - f_true) < 1e-12
    assert abs(f_peak_alias - f_alias_abs) < 1e-12
    assert max_sample_diff < 1e-12
    assert max_cos_diff < 1e-12
    assert diff_cos2 < 1e-12
    print()


def main() -> None:
    backends = ["stdlib"]
    if HAS_NUMPY:
        backends.append("NumPy")
    if HAS_SCIPY:
        backends.append("SciPy")
    print(f"Example 02 running with [{' + '.join(backends)}].\n")
    part_a_gibbs_and_parseval()
    part_b_chirped_gaussian_uncertainty()
    part_c_nyquist_aliasing()
    print("ALL CHECKS PASSED (Example 02).")


if __name__ == "__main__":
    main()
