/* SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0 */
/* ============================================================================
 * Math-Physics Atlas (v1.0.0-rc.4, PolyForm-Noncommercial-1.0.0)
 * Module 1: Pure Mathematical & Physical Kernels (DOM-free, Node/Browser dual-ready)
 * Includes 12 core kernels (M01–M12) + 4 primer kernels (PR01–PR04)
 * ============================================================================ */

const CODATA = {
  hbar: 1.0545718176461565e-34, // J*s (exact h/2pi, 2019 SI)
  e: 1.602176634e-19,           // C (exact, 2019 SI)
  me: 9.1093837139e-31,         // kg (CODATA 2022)
  kB: 1.380649e-23,             // J/K (exact, 2019 SI)
  R: 8.31446261815324,          // J/(mol*K) (exact, 2019 SI)
  gn: 9.80665                   // m/s^2 (standard gravity)
};

function erfcApprox(x) {
  // Abramowitz & Stegun 7.1.26, max error 1.5e-7
  const sign = x >= 0 ? 1 : -1;
  const ax = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * ax);
  const poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))));
  const erfcPos = poly * Math.exp(-ax * ax);
  return sign >= 0 ? erfcPos : 2 - erfcPos;
}

function completeEllipticK(m) {
  // Complete elliptic integral of the first kind K(m) with parameter m = k^2 in [0, 1)
  // Arithmetic-Geometric Mean (AGM): K(m) = pi / (2 * AGM(1, sqrt(1-m)))
  if (m < 0 || m >= 1) return NaN;
  let a = 1.0;
  let b = Math.sqrt(1.0 - m);
  for (let i = 0; i < 32; i++) {
    const an = 0.5 * (a + b);
    const bn = Math.sqrt(a * b);
    if (Math.abs(an - bn) < 1e-15) { a = an; break; }
    a = an; b = bn;
  }
  return Math.PI / (2.0 * a);
}

function studentT975(df) {
  // Two-sided 95% Student-t critical value t_{0.975, df}
  const exactTable = {
    1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764, 5: 2.5706,
    6: 2.4469, 7: 2.3646, 8: 2.3060, 9: 2.2622, 10: 2.2281,
    11: 2.2010, 12: 2.1788, 13: 2.1604, 14: 2.1448, 15: 2.1314,
    16: 2.1199, 17: 2.1098, 18: 2.1009, 19: 2.0930, 20: 2.0860,
    25: 2.0595, 30: 2.0423
  };
  const d = Math.max(1, Math.round(df));
  if (exactTable[d] !== undefined) return exactTable[d];
  // Cornish-Fisher expansion for z = 1.95996398454 (accurate to < 5e-4 for df > 20)
  const z = 1.959963984540054;
  const z3 = z * z * z;
  const z5 = z3 * z * z;
  const z7 = z5 * z * z;
  return z + (z3 + z) / (4 * d) + (5 * z5 + 16 * z3 + 3 * z) / (96 * d * d) + (3 * z7 + 19 * z5 + 17 * z3 - 15 * z) / (384 * d * d * d);
}

function mulberry32(seed) {
  let s = seed >>> 0;
  return function() {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const ATLAS_KERNELS = {
  CODATA,
  erfcApprox,
  completeEllipticK,
  studentT975,

  /* ---------------- 4 BUILT-IN PRIMER KERNELS (PR01–PR04) ---------------- */

  // PR01: Dimensional Scaling & Catastrophic Cancellation (1 - cos x vs 2 sin^2(x/2))
  primerScaling(xExp = -6, L_m = 1.0, g = CODATA.gn) {
    const x = Math.pow(10, xExp);
    const evalPoint = (xv) => {
      const naive = 1 - Math.cos(xv);
      const half = Math.sin(0.5 * xv);
      const stable = 2 * half * half;
      // High-precision 5-term Taylor reference for |x| <= 0.2; stable formula for larger x
      const x2 = xv * xv;
      const exact = Math.abs(xv) <= 0.2
        ? x2 * (0.5 - x2 * (1 / 24 - x2 * (1 / 720 - x2 * (1 / 40320 - x2 / 3628800))))
        : stable;
      const relErrNaive = exact > 0 ? Math.abs(naive - exact) / exact : 0;
      const relErrStable = exact > 0 ? Math.abs(stable - exact) / exact : 0;
      return { x: xv, naive, stable, exact, relErrNaive, relErrStable };
    };
    const current = evalPoint(x);
    const sweep = [];
    for (let k = 1; k <= 8; k++) {
      const pt = evalPoint(Math.pow(10, -k));
      sweep.push({ k, ...pt });
    }
    const safeL = Math.max(1e-6, L_m);
    const safeG = Math.max(1e-6, g);
    const T = 2 * Math.PI * Math.sqrt(safeL / safeG);
    const T_earth = 2 * Math.PI * Math.sqrt(safeL / CODATA.gn);
    const piGroup = T * Math.sqrt(safeG / safeL);
    return {
      xExp,
      ...current,
      sweep,
      L_m: safeL,
      g: safeG,
      T,
      T_earth,
      piGroup
    };
  },

  // PR02: Finite-Difference Truncation/Roundoff U-Curve & Strict 3-State Nyquist Aliasing
  primerSampling(log10h = -6, fSig = 7.0, fSample = 10.0) {
    const x0 = 1.0;
    const exactDeriv = Math.cos(x0);
    const safeFs = (!isFinite(fSample) || fSample <= 0) ? 1e-9 : fSample;
    const safeFsig = isFinite(fSig) ? Math.abs(fSig) : 0;
    const safeLogH = isFinite(log10h) ? Math.max(-16, Math.min(0, log10h)) : -6;
    const evalFD = (h) => {
      const safeH = (!isFinite(h) || h <= 0) ? 1e-300 : h;
      const fwd = (Math.sin(x0 + safeH) - Math.sin(x0)) / safeH;
      const cen = (Math.sin(x0 + safeH) - Math.sin(x0 - safeH)) / (2 * safeH);
      return {
        h: safeH,
        fwd,
        cen,
        errFwd: Math.abs(fwd - exactDeriv),
        errCen: Math.abs(cen - exactDeriv)
      };
    };
    const hCur = Math.max(1e-300, Math.pow(10, safeLogH));
    const currentFD = evalFD(hCur);
    const uCurve = [];
    for (let e = -1; e >= -15; e -= 0.5) {
      const pt = evalFD(Math.pow(10, e));
      uCurve.push({ log10h: e, ...pt });
    }
    const fNyquist = 0.5 * safeFs;
    const isAliased = safeFsig > fNyquist + 1e-12;
    const isCriticalNyquist = Math.abs(safeFsig - fNyquist) <= 1e-12;
    const isSafe = safeFsig < fNyquist - 1e-12;
    const kFold = Math.round(safeFsig / safeFs);
    const fAliasSigned = safeFsig - kFold * safeFs;
    const fAlias = Math.abs(fAliasSigned);
    // General scale eps_mach^(1/3) ≈ 6.06e-6 vs specific sin(x) at x0=1: (3*eps_mach*tan(1))^(1/3) ≈ 1.01e-5
    const hOptScale = Math.cbrt(Number.EPSILON);
    const hOptCen = Math.cbrt(3 * Number.EPSILON * Math.abs(Math.sin(x0)) / Math.max(1e-12, Math.abs(Math.cos(x0))));
    return {
      x0,
      exactDeriv,
      log10h: safeLogH,
      ...currentFD,
      hOptFwd: Math.sqrt(4 * Number.EPSILON),
      hOptScale,
      hOptCen,
      uCurve,
      fSig: safeFsig,
      fSample: safeFs,
      fNyquist,
      isAliased,
      isCriticalNyquist,
      isSafe,
      fAlias,
      fAliasSigned
    };
  },

  // PR03: Independent GUM Propagation (P = V^2 / R) & SD vs SEM vs 95% CI
  primerGumBasic(V = 12.0, uV = 0.12, R = 100.0, uR = 1.0, N = 16, sigmaPop = 1.0) {
    const safeV = Math.max(1e-6, V);
    const safeR = Math.max(1e-6, R);
    const safeN = Math.max(2, Math.round(N));
    const P = (safeV * safeV) / safeR;
    const cV = (2 * safeV) / safeR;
    const cR = -(safeV * safeV) / (safeR * safeR);
    const varV = (cV * uV) * (cV * uV);
    const varR = (cR * uR) * (cR * uR);
    const totalVar = varV + varR;
    const ucP = Math.sqrt(totalVar);
    const relUcP = P > 0 ? ucP / P : 0;
    const U95 = 2 * ucP;
    const shareV = totalVar > 0 ? varV / totalVar : 0;
    const shareR = totalVar > 0 ? varR / totalVar : 0;

    const sd = Math.max(0, sigmaPop);
    const sem = sd / Math.sqrt(safeN);
    const tCrit = studentT975(safeN - 1);
    const ci95Half = tCrit * sem;
    return {
      V: safeV, uV, R: safeR, uR, P, cV, cR, ucP, relUcP, U95,
      shareV, shareR,
      N: safeN, sd, sem, tCrit, ci95Half
    };
  },

  // PR04: Multiple-Testing FWER & Base-Rate Positive Predictive Value (PPV)
  primerMultipleTesting(alpha = 0.05, m = 20, prev = 0.10, power = 0.80) {
    const a = Math.min(0.5, Math.max(1e-6, alpha));
    const tests = Math.max(1, Math.round(m));
    const p = Math.min(0.999, Math.max(1e-4, prev));
    const pwr = Math.min(0.999, Math.max(0.05, power));
    const fwer = 1 - Math.pow(1 - a, tests);
    const expectedFalsePos = tests * a;
    const alphaBonf = a / tests;
    const fwerBonf = 1 - Math.pow(1 - alphaBonf, tests);
    const denom = p * pwr + (1 - p) * a;
    const ppv = denom > 0 ? (p * pwr) / denom : 0;
    const fprp = 1 - ppv;
    const fdr = fprp; // compatibility alias
    const denomBonf = p * pwr + (1 - p) * alphaBonf;
    const ppvBonfFixedPower = denomBonf > 0 ? (p * pwr) / denomBonf : 0;
    return {
      alpha: a, m: tests, prev: p, power: pwr,
      fwer, expectedFalsePos, alphaBonf, fwerBonf,
      ppv, fprp, fdr, ppvBonfFixedPower
    };
  },

  /* ---------------- 12 CORE MODULE KERNELS (M01–M12) ---------------- */

  // M01: 2x2 Matrix Analysis (Scale-Invariant SVD, Orthogonal Symmetric Eigendecomposition & Scalar-Identity Guard)
  analyzeMatrix2x2(a, b, c, d) {
    const tr = a + d;
    const det = a * d - b * c;
    const diff = a - d;
    // Cancellation-free discriminant: (a + d)^2 - 4(ad - bc) = (a - d)^2 + 4bc
    const disc = diff * diff + 4 * b * c;
    const frob = Math.hypot(a, b, c, d);
    const frobSq = frob * frob;
    const isScalarId = frob === 0 || Math.hypot(diff, b, c) <= 1e-12 * frob;
    const isSym = frob === 0 || Math.abs(b - c) <= 1e-12 * frob;

    let eigType = 'real';
    let lam1, lam2, eigVecs = [];
    if (isScalarId) {
      eigType = 'repeated';
      lam1 = 0.5 * tr;
      lam2 = 0.5 * tr;
      eigVecs = [{ lam: lam1, vec: [1, 0] }, { lam: lam2, vec: [0, 1] }];
    } else if (isSym) {
      // Every real symmetric 2x2 matrix is orthogonally diagonalizable (never defective)
      const symB = 0.5 * (b + c);
      const eigRad = Math.hypot(diff, 2 * symB);
      const isRepeated = eigRad <= 1e-12 * frob;
      lam1 = 0.5 * (tr + (isRepeated ? 0 : eigRad));
      lam2 = 0.5 * (tr - (isRepeated ? 0 : eigRad));
      eigType = isRepeated ? 'repeated' : 'real';
      const theta = 0.5 * Math.atan2(2 * symB, diff);
      const ct = Math.cos(theta);
      const st = Math.sin(theta);
      eigVecs = [
        { lam: lam1, vec: [ct, st] },
        { lam: lam2, vec: [-st, ct] }
      ];
    } else if (disc >= -1e-14 * frobSq) {
      const isRepeated = Math.abs(disc) <= 1e-14 * frobSq;
      const sd = isRepeated ? 0 : Math.sqrt(Math.max(0, disc));
      lam1 = 0.5 * (tr + sd);
      lam2 = 0.5 * (tr - sd);
      if (isRepeated) eigType = 'repeated';
      const getVec = (lam) => {
        const r1x = a - lam, r1y = b;
        const r2x = c, r2y = d - lam;
        let vx, vy;
        if (Math.hypot(r1x, r1y) >= Math.hypot(r2x, r2y)) {
          vx = -r1y; vy = r1x;
        } else {
          vx = -r2y; vy = r2x;
        }
        const n = Math.hypot(vx, vy);
        return n > 1e-14 * frob ? [vx / n, vy / n] : null;
      };
      const v1 = getVec(lam1);
      const v2 = getVec(lam2);
      if (v1) eigVecs.push({ lam: lam1, vec: v1 });
      if (v2 && (!v1 || Math.abs(v1[0] * v2[1] - v1[1] * v2[0]) > 1e-12)) {
        eigVecs.push({ lam: lam2, vec: v2 });
      }
    } else {
      eigType = 'complex';
      lam1 = { re: 0.5 * tr, im: 0.5 * Math.sqrt(-disc) };
      lam2 = { re: 0.5 * tr, im: -0.5 * Math.sqrt(-disc) };
    }

    // Exact 2x2 SVD via A^T A symmetric eigendecomposition
    const g11 = a * a + c * c;
    const g12 = a * b + c * d;
    const g22 = b * b + d * d;
    const gTr = g11 + g22;
    const gDiff = g11 - g22;
    const gRad = Math.hypot(gDiff, 2 * g12);
    const s1Sq = Math.max(0, 0.5 * (gTr + gRad));
    const sigma1 = Math.sqrt(s1Sq);
    const sigma2 = sigma1 > 0 ? Math.abs(det) / sigma1 : 0;
    const phi = 0.5 * Math.atan2(2 * g12, gDiff); // right singular angle
    const v1 = [Math.cos(phi), Math.sin(phi)];
    const v2 = [-Math.sin(phi), Math.cos(phi)];
    const Av1 = [a * v1[0] + b * v1[1], c * v1[0] + d * v1[1]];
    const u1 = sigma1 > 0 ? [Av1[0] / sigma1, Av1[1] / sigma1] : [1, 0];
    const u2 = det >= 0 ? [-u1[1], u1[0]] : [u1[1], -u1[0]];
    // Scale-invariant condition number
    const kappa = sigma1 === 0 ? Infinity : (sigma2 > 1e-14 * sigma1 ? sigma1 / sigma2 : Infinity);
    const isDefective = (!isScalarId && !isSym && eigType === 'repeated' && eigVecs.length < 2);
    return { tr, det, disc, eigType, lam1, lam2, eigVecs, sigma1, sigma2, kappa, v1, v2, u1, u2, isSym, isDefective };
  },

  // M02: 2D Scalar Field, Gradient, Hessian & Circle-Constrained Optimum
  analyzeScalar2D(preset, x, y, cVal) {
    let f, gx, gy, h11, h12, h22;
    if (preset === 'double_well') {
      f = 0.25 * Math.pow(x, 4) - 0.5 * x * x + 0.5 * y * y;
      gx = x * x * x - x;
      gy = y;
      h11 = 3 * x * x - 1; h12 = 0; h22 = 1;
    } else if (preset === 'monkey') {
      f = x * x * x - 3 * x * y * y;
      gx = 3 * x * x - 3 * y * y;
      gy = -6 * x * y;
      h11 = 6 * x; h12 = -6 * y; h22 = -6 * x;
    } else {
      // quadratic_constrained: f(x,y) = 3x^2 + 2xy + 3y^2 on x^2 + y^2 = cVal
      f = 3 * x * x + 2 * x * y + 3 * y * y;
      gx = 6 * x + 2 * y;
      gy = 2 * x + 6 * y;
      h11 = 6; h12 = 2; h22 = 6;
    }
    const hTr = h11 + h22;
    const hDet = h11 * h22 - h12 * h12;
    const rad = Math.sqrt(Math.max(0, hTr * hTr - 4 * hDet));
    const mu1 = 0.5 * (hTr + rad);
    const mu2 = 0.5 * (hTr - rad);
    const gradNorm = Math.hypot(gx, gy);
    let nature = '一般正则点 (∇f ≠ 0)';
    if (gradNorm < 1e-3) {
      if (mu1 > 1e-6 && mu2 > 1e-6) nature = '局部极小值点（海森正定）';
      else if (mu1 < -1e-6 && mu2 < -1e-6) nature = '局部极大值点（海森负定）';
      else if (mu1 * mu2 < -1e-6) nature = '非退化鞍点（海森不定）';
      else nature = '退化临界点（det H = 0，须查高阶项）';
    }
    const c = (cVal === undefined || cVal === null) ? 1.0 : cVal;
    return {
      f, gx, gy, gradNorm, h11, h12, h22, hDet, mu1, mu2, nature,
      constrainedMax: 4 * c, constrainedMin: 2 * c, envelopeSensitivity: 4
    };
  },

  // M03: 2D Vector Field, Local Div/Curl & Closed-Loop Circulation / Flux
  vectorFieldEval(preset, x, y) {
    if (preset === 'point_vortex') {
      const r2 = x * x + y * y;
      if (r2 < 1e-10) return { fx: 0, fy: 0, div: NaN, curl: NaN };
      return { fx: -y / r2, fy: x / r2, div: 0, curl: 0 };
    }
    if (preset === 'rigid_vortex') return { fx: -y, fy: x, div: 0, curl: 2 };
    if (preset === 'source') return { fx: x, fy: y, div: 2, curl: 0 };
    if (preset === 'saddle') return { fx: x, fy: -y, div: 0, curl: 0 };
    return { fx: y, fy: 0, div: 0, curl: -1 }; // shear
  },
  integrateLoop2D(preset, cx, cy, R, nPts = 512) {
    let circ = 0, flux = 0;
    const dth = (2 * Math.PI) / nPts;
    for (let i = 0; i < nPts; i++) {
      const th = (i + 0.5) * dth;
      const x = cx + R * Math.cos(th);
      const y = cy + R * Math.sin(th);
      const { fx, fy } = this.vectorFieldEval(preset, x, y);
      const tx = -R * Math.sin(th), ty = R * Math.cos(th);
      const nx = R * Math.cos(th), ny = R * Math.sin(th);
      circ += (fx * tx + fy * ty) * dth;
      flux += (fx * nx + fy * ny) * dth;
    }
    const dist = Math.hypot(cx, cy);
    const onOrigin = Math.abs(dist - R) < 1e-3;
    const enclosesOrigin = !onOrigin && dist < R;
    const centerInfo = this.vectorFieldEval(preset, cx, cy);
    return { circ, flux, enclosesOrigin, onOrigin, centerDiv: centerInfo.div, centerCurl: centerInfo.curl };
  },

  // M04: Complex Phasor RLC & Complex Exponential (with input & denominator guards)
  rlcPhasor(R, L, C_uF, omega, V0) {
    const safeR = (!isFinite(R) || R < 0) ? 0 : R;
    const safeL = (!isFinite(L) || L <= 0) ? 1e-9 : L;
    const safeC = (!isFinite(C_uF) || C_uF <= 0) ? 1e-12 : C_uF * 1e-6;
    const safeOmega = (!isFinite(omega) || omega <= 0) ? 1e-9 : omega;
    const safeV0 = isFinite(V0) ? V0 : 0;
    const XL = safeOmega * safeL;
    const XC = 1 / (safeOmega * safeC);
    const X = XL - XC;
    const Zmag = Math.hypot(safeR, X);
    const phiRad = Math.atan2(X, safeR);
    const phiDeg = phiRad * 180 / Math.PI;
    const Z2 = Zmag * Zmag;
    const Ire = Z2 > 1e-30 ? (safeV0 * safeR) / Z2 : 0;
    const Iim = Z2 > 1e-30 ? (-safeV0 * X) / Z2 : 0;
    const Imag = Zmag > 1e-15 ? Math.abs(safeV0) / Zmag : Infinity;
    const Pavg = 0.5 * safeV0 * Ire; // 1/2 Re(V * conj(I))
    const omega0 = 1 / Math.sqrt(safeL * safeC);
    return { R: safeR, X, XL, XC, Zmag, phiRad, phiDeg, Ire, Iim, Imag, Pavg, omega0, pf: Math.cos(phiRad) };
  },

  // M05: Bayes Base-Rate & CLT vs Cauchy Monte Carlo
  bayesUpdate(prev, sens, fpr) {
    const pPos = prev * sens + (1 - prev) * fpr;
    const post1 = pPos > 0 ? (prev * sens) / pPos : 0;
    const pPos2 = prev * sens * sens + (1 - prev) * fpr * fpr;
    const post2 = pPos2 > 0 ? (prev * sens * sens) / pPos2 : 0;
    return { pPos, post1, post2 };
  },
  cltSampleMeans(dist, N, nTrials = 1200, seed = 42) {
    const rng = mulberry32(seed);
    const means = new Float64Array(nTrials);
    for (let t = 0; t < nTrials; t++) {
      let s = 0;
      for (let k = 0; k < N; k++) {
        const u = Math.min(1 - 1e-12, Math.max(1e-12, rng()));
        if (dist === 'uniform') s += u;
        else if (dist === 'exp') s += -Math.log(u);
        else if (dist === 'bimodal') s += (u < 0.5 ? -1.5 : 1.5) + (rng() - 0.5) * 0.6;
        else s += Math.tan(Math.PI * (u - 0.5)); // standard Cauchy(0,1)
      }
      means[t] = s / N;
    }
    const sorted = Array.from(means).sort((a, b) => a - b);
    const q25 = sorted[Math.floor(0.25 * nTrials)];
    const med = sorted[Math.floor(0.50 * nTrials)];
    const q75 = sorted[Math.floor(0.75 * nTrials)];
    const iqr = q75 - q25;
    let sum = 0;
    for (let i = 0; i < nTrials; i++) sum += means[i];
    const mean = sum / nTrials;
    let vsum = 0;
    for (let i = 0; i < nTrials; i++) vsum += (means[i] - mean) ** 2;
    const sd = Math.sqrt(vsum / Math.max(1, nTrials - 1));
    const maxAbs = Math.max(Math.abs(sorted[0]), Math.abs(sorted[nTrials - 1]));
    let theoryMean = null, theorySd = null;
    if (dist === 'uniform') { theoryMean = 0.5; theorySd = Math.sqrt(1 / 12) / Math.sqrt(N); }
    else if (dist === 'exp') { theoryMean = 1.0; theorySd = 1.0 / Math.sqrt(N); }
    else if (dist === 'bimodal') { theoryMean = 0.0; theorySd = Math.sqrt(2.25 + 0.03) / Math.sqrt(N); }
    return { means, mean, sd, med, iqr, maxAbs, theoryMean, theorySd };
  },

  // M06: Fourier Series & Gibbs Overshoot + CFT Time-Frequency Uncertainty (Gaussian width sigma)
  fourierSeriesEval(wave, M, nPts = 400) {
    const xs = [], ys = [], exact = [];
    let peakVal = -Infinity;
    for (let i = 0; i <= nPts; i++) {
      const x = -Math.PI + (2 * Math.PI * i) / nPts;
      xs.push(x);
      let s = 0;
      if (wave === 'square') {
        for (let k = 0; k < M; k++) {
          const n = 2 * k + 1;
          s += (4 / (Math.PI * n)) * Math.sin(n * x);
        }
        exact.push(x >= 0 ? 1 : -1);
      } else if (wave === 'sawtooth') {
        for (let n = 1; n <= M; n++) {
          s += (2 / Math.PI) * (n % 2 === 1 ? 1 : -1) * Math.sin(n * x) / n;
        }
        exact.push(x / Math.PI);
      } else {
        for (let k = 0; k < M; k++) {
          const n = 2 * k + 1;
          s += (8 / (Math.PI * Math.PI)) * (k % 2 === 0 ? 1 : -1) * Math.sin(n * x) / (n * n);
        }
        const ax = Math.abs(x);
        const tri = ax <= Math.PI / 2 ? (2 * x / Math.PI) : (x > 0 ? 2 - 2 * x / Math.PI : -2 - 2 * x / Math.PI);
        exact.push(tri);
      }
      ys.push(s);
      if (x > 0 && x < Math.PI && s > peakVal) peakVal = s;
    }
    const evalSaw = (t) => { let v = 0; for (let n = 1; n <= M; n++) v += (2 / Math.PI) * (n % 2 === 1 ? 1 : -1) * Math.sin(n * t) / n; return v; };
    let gibbsPct = 0;
    let parsevalRatio = 0;
    let maxPeak = 1;
    let absOvershoot = 0;
    let plateauPct = 0;
    if (wave === 'square') {
      let maxS = 1;
      for (let j = 1; j <= 400; j++) {
        const t = (Math.PI / M) * (j / 200);
        let val = 0;
        for (let k = 0; k < M; k++) { const n = 2 * k + 1; val += (4 / (Math.PI * n)) * Math.sin(n * t); }
        if (val > maxS) maxS = val;
      }
      maxPeak = maxS;
      absOvershoot = Math.max(0, maxS - 1);
      plateauPct = absOvershoot * 100;
      gibbsPct = Math.max(0, ((maxS - 1) / 2) * 100);
      let eSum = 0;
      for (let k = 0; k < M; k++) eSum += 1 / ((2 * k + 1) ** 2);
      parsevalRatio = eSum / (Math.PI * Math.PI / 8);
    } else if (wave === 'sawtooth') {
      let maxS = 1;
      const span = Math.min(Math.PI, (3 * Math.PI) / (M + 1));
      for (let j = 1; j <= 400; j++) maxS = Math.max(maxS, evalSaw(Math.PI - span * (j / 400)));
      maxPeak = maxS;
      absOvershoot = Math.max(0, maxS - 1);
      plateauPct = absOvershoot * 100;
      gibbsPct = Math.max(0, ((maxS - 1) / 2) * 100);
      let eSum = 0;
      for (let n = 1; n <= M; n++) eSum += 1 / (n * n);
      parsevalRatio = eSum / (Math.PI * Math.PI / 6);
    } else {
      let eSum = 0;
      for (let k = 0; k < M; k++) eSum += 1 / Math.pow(2 * k + 1, 4);
      parsevalRatio = eSum / (Math.pow(Math.PI, 4) / 96);
      gibbsPct = 0;
      maxPeak = 1;
      absOvershoot = 0;
      plateauPct = 0;
    }
    return { xs, ys, exact, gibbsPct, maxPeak, absOvershoot, plateauPct, parsevalRatio, maxHarmonic: wave === 'sawtooth' ? M : 2 * M - 1 };
  },
  cftUncertainty(kind, sigma, beta = 0) {
    // Textbook M06 Gaussian parameterization: psi(t) = exp(-(1 + i*beta)*t^2 / (2*sigma^2))
    const s = (!isFinite(sigma) || sigma <= 0) ? 1e-6 : sigma;
    const b = isFinite(beta) ? beta : 0;
    if (kind === 'gaussian') {
      const dt = s / Math.SQRT2;
      const dw = Math.sqrt(1 + b * b) / (Math.SQRT2 * s);
      return { sigma: s, beta: b, dt, dw, product: dt * dw, exactFormula: '½√(1 + β²)' };
    }
    // Double-exponential f(t) = exp(-|t| / sigma): time width sigma -> Delta_t = sigma/sqrt(2), Delta_w = 1/sigma
    const dt = s / Math.SQRT2;
    const dw = 1 / s;
    return { sigma: s, beta: b, dt, dw, product: dt * dw, exactFormula: '1/√2 ≈ 0.7071' };
  },

  // M07: 2D Linear Phase Classifier & Driven Damped Oscillator (with guards)
  linearPhaseClassify(tau, delta) {
    const disc = tau * tau - 4 * delta;
    let label = '';
    if (delta < -1e-6) label = '鞍点（Saddle，不稳定）';
    else if (Math.abs(delta) <= 1e-6) label = '退化直线平衡点（det A = 0）';
    else if (disc < -1e-6) {
      if (Math.abs(tau) < 1e-6) label = '线性中心（Center，非双曲临界）';
      else label = tau < 0 ? '稳定焦点 / 收敛螺旋（Stable Spiral）' : '不稳定焦点 / 发散螺旋（Unstable Spiral）';
    } else if (Math.abs(disc) <= 1e-6) {
      label = tau < 0 ? '稳定退化节点' : '不稳定退化节点';
    } else {
      label = tau < 0 ? '稳定节点（Stable Node）' : '不稳定节点（Unstable Node）';
    }
    return { tau, delta, disc, label };
  },
  drivenOscillator(omega0, zeta, omega) {
    const safeW0 = (!isFinite(omega0) || omega0 <= 0) ? 1e-6 : omega0;
    const safeZ = (!isFinite(zeta) || zeta < 0) ? 0 : zeta;
    const safeW = (!isFinite(omega) || omega < 0) ? 0 : omega;
    const r = safeW / safeW0;
    // Scale-invariant dimensionless denominator: (1 - r^2) + i (2 zeta r)
    const dimRe = 1 - r * r;
    const dimIm = 2 * safeZ * r;
    const dimMag = Math.hypot(dimRe, dimIm);
    const Mmag = dimMag > 1e-15 ? 1 / dimMag : Infinity;
    const Hmag = isFinite(Mmag) ? Mmag / (safeW0 * safeW0) : Infinity;
    const phiRad = Math.atan2(dimIm, dimRe);
    const phiDeg = phiRad * 180 / Math.PI;
    const hasPeak = safeZ < Math.SQRT1_2;
    const omegaR = hasPeak ? safeW0 * Math.sqrt(1 - 2 * safeZ * safeZ) : null;
    const peakM = hasPeak ? (safeZ > 1e-12 ? 1 / (2 * safeZ * Math.sqrt(1 - safeZ * safeZ)) : Infinity) : 1.0;
    const omegaDamped = safeZ < 1 ? safeW0 * Math.sqrt(1 - safeZ * safeZ) : 0;
    return { r, Hmag, Mmag, phiRad, phiDeg, hasPeak, omegaR, peakM, omegaDamped };
  },

  // M08: Kepler Effective Potential & Sundman Time-Regularized Symplectic Leapfrog (Mikkola-Tanikawa)
  keplerOrbit(L, e) {
    const safeL = (!isFinite(L) || L <= 0) ? 1.0 : L;
    const safeE = (!isFinite(e) || e < 0) ? 0 : e;
    const r0 = safeL * safeL;
    const Emin = -1 / (2 * r0);
    const E = Emin * (1 - safeE * safeE);
    const isBound = safeE < 1 - 1e-9;
    const rMin = r0 / (1 + safeE);
    const rMax = isBound ? r0 / (1 - safeE) : Infinity;
    const orbitType = safeE < 1e-4
      ? '圆轨道 (e = 0)'
      : (isBound ? '束缚椭圆轨道 (0 < e < 1)'
        : (Math.abs(safeE - 1) < 1e-4 ? '抛物线逃逸 (e = 1)' : '双曲线散射 (e > 1)'));

    const xInit = rMin, yInit = 0, vxInit = 0, vyInit = safeL / rMin;
    const energy = (px, py, qx, qy) => 0.5 * (qx * qx + qy * qy) - 1 / Math.hypot(px, py);
    const E0 = energy(xInit, yInit, vxInit, vyInit);
    const L0 = xInit * vyInit - yInit * vxInit;
    let maxRelE = 0, maxRelL = 0;

    // Mikkola-Tanikawa logarithmic Hamiltonian symplectic leapfrog (dt = r * dtau):
    // Drift: dt1 = (h/2) / (0.5*v^2 - E0); Kick: dt2 = h * r; Drift: dt3 = (h/2) / (0.5*v^2 - E0)
    const runSymplectic = (hStep, maxSteps, targetTime = null, rEscapeLimit = null) => {
      let bx = xInit, by = yInit, bvx = vxInit, bvy = vyInit;
      let t = 0;
      const bpts = [];
      for (let i = 0; i < maxSteps; i++) {
        const w1 = 0.5 * (bvx * bvx + bvy * bvy) - E0;
        if (w1 <= 1e-15) break;
        const dt1 = (0.5 * hStep) / w1;
        bx += dt1 * bvx;
        by += dt1 * bvy;
        t += dt1;

        const br = Math.hypot(bx, by);
        if (rEscapeLimit && br > rEscapeLimit) break;
        const dt2 = hStep * br;
        const invR3 = 1 / (br * br * br);
        bvx -= dt2 * bx * invR3;
        bvy -= dt2 * by * invR3;

        const w2 = 0.5 * (bvx * bvx + bvy * bvy) - E0;
        if (w2 <= 1e-15) break;
        const dt3 = (0.5 * hStep) / w2;
        bx += dt3 * bvx;
        by += dt3 * bvy;
        t += dt3;

        const brEnd = Math.hypot(bx, by);
        if (rEscapeLimit && brEnd > rEscapeLimit) break;
        bpts.push([bx, by]);

        const Ei = energy(bx, by, bvx, bvy);
        const Li = bx * bvy - by * bvx;
        const relE = Math.abs(E0) > 1e-9 ? Math.abs((Ei - E0) / E0) : Math.abs(Ei - E0);
        const relL = Math.abs((Li - L0) / L0);
        if (relE > maxRelE) maxRelE = relE;
        if (relL > maxRelL) maxRelL = relL;

        if (targetTime !== null && t >= targetTime) break;
      }
      return { pts: bpts, t };
    };

    let pts;
    let completedOrbit = false;
    let periodT = Infinity;
    let elapsedT = 0;
    if (isBound) {
      const a = r0 / (1 - safeE * safeE);
      periodT = 2 * Math.PI * Math.pow(a, 1.5);
      const tauOrb = 2 * Math.PI * Math.sqrt(a);
      const h = tauOrb / 600;
      const targetT = 1.02 * periodT;
      const run = runSymplectic(h, 1800, targetT, null);
      pts = [[xInit, yInit], ...run.pts];
      elapsedT = run.t;
      completedOrbit = elapsedT >= 0.995 * periodT;
    } else {
      const h = 0.03 * safeL;
      const rCap = 18 * r0;
      const inc = runSymplectic(-h, 400, null, rCap).pts.reverse();
      const out = runSymplectic(h, 400, null, rCap).pts;
      pts = [...inc, [xInit, yInit], ...out];
    }
    return {
      r0, Emin, E, rMin, rMax, orbitType, pts,
      maxRelE, maxRelL, completedOrbit, periodT, elapsedT
    };
  },

  // M09: Carnot Cycle (1 mol monatomic ideal gas) & Maxwell-Boltzmann
  carnotCycle(TH, TC, vRatio) {
    if (!(TH > 0) || !(TC > 0) || TC >= TH || !(vRatio > 1)) {
      return { eta: NaN, QH: NaN, QC: NaN, W: NaN, dS_isotherm: NaN, v3OverV2: NaN, jouleDS: NaN, invalid: true };
    }
    const R = CODATA.R;
    const eta = 1 - TC / TH;
    const lnR = Math.log(vRatio);
    const QH = R * TH * lnR;
    const QC = R * TC * lnR;
    const W = QH - QC;
    const dS_isotherm = R * lnR;
    const v3OverV2 = Math.pow(TH / TC, 1.5);
    const jouleDS = R * lnR;
    return { eta, QH, QC, W, dS_isotherm, v3OverV2, jouleDS };
  },
  maxwellBoltzmann(T, M_gmol) {
    const R = CODATA.R;
    const M = M_gmol * 1e-3;
    const vp = Math.sqrt(2 * R * T / M);
    const vmean = Math.sqrt(8 * R * T / (Math.PI * M));
    const vrms = Math.sqrt(3 * R * T / M);
    const tailAboveRms = erfcApprox(Math.sqrt(1.5)) + Math.sqrt(6 / Math.PI) * Math.exp(-1.5);
    return { vp, vmean, vrms, tailAboveRms };
  },

  // M10: 1D Infinite Well Superposition (normalized in physical length) & Rectangular Barrier Tunneling
  wellEnergies(L_nm) {
    const safeLnm = Math.max(1e-6, L_nm);
    const L = safeLnm * 1e-9;
    const E1_J = (Math.PI * Math.PI * CODATA.hbar * CODATA.hbar) / (2 * CODATA.me * L * L);
    const E1 = E1_J / CODATA.e;
    return { E1, E2: 4 * E1, E3: 9 * E1, T21_fs: ((2 * Math.PI * CODATA.hbar) / (3 * E1_J)) * 1e15 };
  },
  wellSuperposition(c1, c2, c3, L_nm, t_fs) {
    const safeLnm = Math.max(1e-6, L_nm);
    const rawNorm = Math.hypot(c1, c2, c3);
    if (rawNorm < 1e-12) {
      const xs = [], prob = [];
      for (let i = 0; i <= 200; i++) { xs.push((i / 200) * safeLnm); prob.push(0); }
      return { a1: 0, a2: 0, a3: 0, meanX_nm: NaN, xs, prob, energies: this.wellEnergies(safeLnm), isZeroState: true };
    }
    const a1 = c1 / rawNorm, a2 = c2 / rawNorm, a3 = c3 / rawNorm;
    const L = safeLnm * 1e-9;
    const E1_J = (Math.PI * Math.PI * CODATA.hbar * CODATA.hbar) / (2 * CODATA.me * L * L);
    const w1 = E1_J / CODATA.hbar;
    const t = t_fs * 1e-15;
    const x12 = -16 / (9 * Math.PI * Math.PI);
    const x23 = -48 / (25 * Math.PI * Math.PI);
    const meanXFrac = 0.5 + 2 * a1 * a2 * x12 * Math.cos(3 * w1 * t) + 2 * a2 * a3 * x23 * Math.cos(5 * w1 * t);
    const meanX_nm = meanXFrac * safeLnm;
    const xs = [], prob = [];
    for (let i = 0; i <= 200; i++) {
      const u = i / 200;
      const p1 = Math.SQRT2 * Math.sin(Math.PI * u);
      const p2 = Math.SQRT2 * Math.sin(2 * Math.PI * u);
      const p3 = Math.SQRT2 * Math.sin(3 * Math.PI * u);
      const re = a1 * p1 * Math.cos(-w1 * t) + a2 * p2 * Math.cos(-4 * w1 * t) + a3 * p3 * Math.cos(-9 * w1 * t);
      const im = a1 * p1 * Math.sin(-w1 * t) + a2 * p2 * Math.sin(-4 * w1 * t) + a3 * p3 * Math.sin(-9 * w1 * t);
      xs.push(u * safeLnm);
      // Normalized probability density in nm^-1 so integral_0^{L_nm} |Psi(x,t)|^2 dx = 1
      prob.push((re * re + im * im) / safeLnm);
    }
    return { a1, a2, a3, meanX_nm, xs, prob, energies: this.wellEnergies(safeLnm), isZeroState: false };
  },
  barrierTunneling(E_eV, V0_eV, a_nm) {
    const E = E_eV * CODATA.e;
    const V0 = Math.max(0, V0_eV) * CODATA.e;
    const a = Math.max(1e-9, a_nm) * 1e-9;
    let T;
    if (E <= 0) T = 0;
    else if (V0 <= 0) T = 1;
    else if (Math.abs(E - V0) / Math.max(V0, 1e-30) < 1e-9) {
      const g = (CODATA.me * V0 * a * a) / (2 * CODATA.hbar * CODATA.hbar);
      T = 1 / (1 + g);
    } else if (E < V0) {
      const kappa = Math.sqrt(2 * CODATA.me * (V0 - E)) / CODATA.hbar;
      const ka = kappa * a;
      if (ka > 350) {
        T = 0;
      } else {
        const sh = Math.sinh(ka);
        const factor = (V0 * V0) / (4 * E * (V0 - E));
        T = 1 / (1 + factor * sh * sh);
      }
    } else {
      const q = Math.sqrt(2 * CODATA.me * (E - V0)) / CODATA.hbar;
      const s = Math.sin(q * a);
      const factor = (V0 * V0) / (4 * E * (E - V0));
      T = 1 / (1 + factor * s * s);
    }
    const R = 1 - T;
    const firstRes_eV = V0_eV + ((Math.PI * Math.PI * CODATA.hbar * CODATA.hbar) / (2 * CODATA.me * a * a)) / CODATA.e;
    return { T, R, unitaritySum: R + T, firstRes_eV };
  },

  // M11: Pendulum Large-Angle Model Mismatch & Correlated Uncertainty Propagation (exact GUM operating point gNaive)
  pendulumMismatchAndCov(theta0_deg, L_m, sigma_L_mm, sigma_T_ms, rho) {
    const th = (theta0_deg * Math.PI) / 180;
    const m = Math.pow(Math.sin(0.5 * th), 2);
    const ratioExact = (2 / Math.PI) * completeEllipticK(m);
    const ratio2nd = 1 + (th * th) / 16;
    const T0 = 2 * Math.PI * Math.sqrt(L_m / CODATA.gn);
    const Texact = T0 * ratioExact;
    const gNaive = (4 * Math.PI * Math.PI * L_m) / (Texact * Texact);
    const biasPct = ((gNaive - CODATA.gn) / CODATA.gn) * 100;
    const rL = (sigma_L_mm * 1e-3) / L_m;
    const rT = (sigma_T_ms * 1e-3) / Texact;
    const varUncorr = rL * rL + 4 * rT * rT;
    const varCorr = Math.max(0, varUncorr - 4 * rho * rL * rT);
    const ucUncorr = gNaive * Math.sqrt(varUncorr);
    const ucCorr = gNaive * Math.sqrt(varCorr);
    const ucNominalUncorr = CODATA.gn * Math.sqrt(varUncorr);
    const ucNominalCorr = CODATA.gn * Math.sqrt(varCorr);
    return {
      m, ratioExact, ratio2nd, T0, Texact, gNaive, biasPct,
      ucUncorr, ucCorr, ucNominalUncorr, ucNominalCorr
    };
  },

  // M12: N-Oscillator Chain Continuum Limit & Rayleigh-Ritz Variational Principle
  oscillatorChainModes(N, modeK) {
    const k = Math.min(Math.max(1, modeK), N);
    const omegaK = 2 * Math.sin((k * Math.PI) / (2 * (N + 1)));
    const scaledOmega = (N + 1) * omegaK;
    const continuumOmega = k * Math.PI;
    const relErrPct = ((scaledOmega - continuumOmega) / continuumOmega) * 100;
    const xs = [], discreteAmp = [], contAmp = [];
    for (let j = 0; j <= N + 1; j++) {
      const u = j / (N + 1);
      xs.push(u);
      discreteAmp.push(Math.sin((j * k * Math.PI) / (N + 1)));
    }
    for (let i = 0; i <= 200; i++) {
      const u = i / 200;
      contAmp.push([u, Math.sin(k * Math.PI * u)]);
    }
    return { k, omegaK, scaledOmega, continuumOmega, relErrPct, xs, discreteAmp, contAmp };
  },
  variationalBox(alpha) {
    const alphaOpt = 0.5 + Math.sqrt(6) / 4;
    const minRatio = (2 * alphaOpt * (4 * alphaOpt + 1)) / (Math.PI * Math.PI * (2 * alphaOpt - 1));
    if (alpha <= 0.5 || !isFinite(alpha)) {
      return { ratio: Infinity, excessPct: Infinity, alphaOpt, minRatio, invalid: true };
    }
    const ratio = (2 * alpha * (4 * alpha + 1)) / (Math.PI * Math.PI * (2 * alpha - 1));
    const excessPct = (ratio - 1) * 100;
    return { ratio, excessPct, alphaOpt, minRatio };
  }
};

if (typeof window !== 'undefined') {
  window.ATLAS_KERNELS = ATLAS_KERNELS;
}
if (typeof module !== 'undefined' && module.exports) {
  module.exports = ATLAS_KERNELS;
}

/* ============================================================================
 * Module 1B: Accessible Canvas Helpers & 16 Interactive Lab Renderers (PR01–PR04, M01–M12)
 * - Cached theme palette (no per-frame DOM thrashing)
 * - Okabe-Ito colorblind-safe colors + Cividis LUT + WCAG AA Canvas text tokens
 * - Responsive single/dual-panel stacking + PageUp/PageDown coarse slider stepping
 * - Debounced ARIA live announcements + preset chip synchronization
 * ============================================================================ */
const SYS_FONT = '12px -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif';
const MONO_FONT = '11.5px "JetBrains Mono", "SFMono-Regular", Consolas, monospace';

const CIVIDIS_LUT = [
  [0, 32, 76],
  [31, 58, 108],
  [65, 77, 107],
  [95, 98, 110],
  [124, 123, 120],
  [155, 147, 119],
  [189, 175, 111],
  [224, 203, 94],
  [255, 234, 70]
];

function cividisRgba(t, alpha = 0.36) {
  const u = Math.max(0, Math.min(1, t)) * (CIVIDIS_LUT.length - 1);
  const idx = Math.min(CIVIDIS_LUT.length - 2, Math.floor(u));
  const frac = u - idx;
  const c0 = CIVIDIS_LUT[idx], c1 = CIVIDIS_LUT[idx + 1];
  const r = Math.round(c0[0] + (c1[0] - c0[0]) * frac);
  const g = Math.round(c0[1] + (c1[1] - c0[1]) * frac);
  const b = Math.round(c0[2] + (c1[2] - c0[2]) * frac);
  return `rgba(${r},${g},${b},${alpha})`;
}

const SUP_MAP = {
  '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
  '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
  '-': '⁻', '+': '⁺', '.': '·'
};
function toSuperscript(str) {
  return String(str).replace(/[0-9\-+.]/g, ch => SUP_MAP[ch] || ch);
}
function fmtPow10(exp, digits = 2) {
  const s = digits === 0 ? String(Math.round(exp)) : Number(exp).toFixed(digits);
  return '10' + toSuperscript(s);
}

let _cachedThemePalette = null;
function invalidateThemePalette() {
  _cachedThemePalette = null;
}
if (typeof window !== 'undefined') {
  window.invalidateThemePalette = invalidateThemePalette;
}

function getThemePalette() {
  if (_cachedThemePalette) return _cachedThemePalette;
  const cs = getComputedStyle(document.documentElement);
  const v = (k, fb = '#333333') => cs.getPropertyValue(k).trim() || fb;
  _cachedThemePalette = {
    bg: v('--color-bg', '#ffffff'),
    surface: v('--color-surface', '#ffffff'),
    subtle: v('--color-surface-subtle', '#f8fafc'),
    text: v('--color-text-primary', '#18181b'),
    textSec: v('--color-text-secondary', '#3f3f46'),
    muted: v('--color-text-muted', '#52525b'),
    primary: v('--color-primary', '#4338ca'),
    border: v('--color-border', '#dbe2ea'),
    outline: v('--color-outline', '#64748b'),
    primer: v('--dom-primer', '#6d28d9'),
    math: v('--dom-math', '#4338ca'),
    physics: v('--dom-physics', '#0369a1'),
    meas: v('--dom-measurement', '#15803d'),
    bridge: v('--dom-bridge', '#b45309'),
    ok: v('--ok', '#15803d'),
    warn: v('--warn', '#b45309'),
    err: v('--err', '#b91c1c'),
    plotBlue: v('--plot-blue', '#0072b2'),
    plotOrange: v('--plot-orange', '#d55e00'),
    plotGreen: v('--plot-green', '#009e73'),
    plotPurple: v('--plot-purple', '#882255'),
    plotSky: v('--plot-sky', '#0284c7'),
    plotVermilion: v('--plot-vermilion', '#b91c1c'),
    plotFillPrimary: v('--plot-fill-primary', 'rgba(0,114,178,0.22)'),
    plotFillWarn: v('--plot-fill-warn', 'rgba(213,94,0,0.24)'),
    plotFillOk: v('--plot-fill-ok', 'rgba(0,158,115,0.20)')
  };
  return _cachedThemePalette;
}

function prepCanvas(canvas, dualPanel = false) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(220, Math.round(rect.width || 640));
  const stacked = Boolean(dualPanel && w < 560);
  const targetH = stacked ? 540 : 360;
  if (dualPanel) {
    canvas.style.height = stacked ? '540px' : '';
  }
  const h = stacked ? targetH : Math.max(240, Math.round(rect.height || 360));
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const pal = getThemePalette();
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, w, h);
  return { ctx, w, h, pal, stacked };
}

function getDualPanels(w, h, stacked, splitRatio = 0.5) {
  if (stacked) {
    const halfH = Math.floor((h - 14) / 2);
    return {
      left:  { x: 46, y: 28, w: Math.max(120, w - 64), h: Math.max(120, halfH - 58), titleY: 18, xLabelY: halfH - 8 },
      right: { x: 46, y: halfH + 34, w: Math.max(120, w - 64), h: Math.max(120, h - halfH - 64), titleY: halfH + 22, xLabelY: h - 8 }
    };
  }
  const split = Math.round(w * splitRatio);
  const padL = 46, padT = 28, padB = 34, ph = h - padT - padB;
  const rx0 = split + 34;
  return {
    left:  { x: padL, y: padT, w: Math.max(100, split - padL - 18), h: ph, titleY: 18, xLabelY: h - 10 },
    right: { x: rx0,  y: padT, w: Math.max(100, w - rx0 - 16),     h: ph, titleY: 18, xLabelY: h - 10 }
  };
}

function drawArrow(ctx, x1, y1, x2, y2, color, lw = 2) {
  const ang = Math.atan2(y2 - y1, x2 - x1);
  const len = Math.hypot(x2 - x1, y2 - y1);
  if (len < 2) return;
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = lw;
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
  const hl = Math.min(9, len * 0.35);
  ctx.beginPath();
  ctx.moveTo(x2, y2);
  ctx.lineTo(x2 - hl * Math.cos(ang - 0.42), y2 - hl * Math.sin(ang - 0.42));
  ctx.lineTo(x2 - hl * Math.cos(ang + 0.42), y2 - hl * Math.sin(ang + 0.42));
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawMarker(ctx, x, y, shape, r, fill, stroke) {
  ctx.save();
  ctx.fillStyle = fill;
  ctx.strokeStyle = stroke || fill;
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  if (shape === 'square') {
    ctx.rect(x - r, y - r, 2 * r, 2 * r);
  } else if (shape === 'triangle') {
    ctx.moveTo(x, y - r * 1.25);
    ctx.lineTo(x + r * 1.15, y + r);
    ctx.lineTo(x - r * 1.15, y + r);
    ctx.closePath();
  } else if (shape === 'diamond') {
    ctx.moveTo(x, y - r * 1.25);
    ctx.lineTo(x + r * 1.25, y);
    ctx.lineTo(x, y + r * 1.25);
    ctx.lineTo(x - r * 1.25, y);
    ctx.closePath();
  } else {
    ctx.arc(x, y, r, 0, Math.PI * 2);
  }
  ctx.fill();
  if (stroke) ctx.stroke();
  ctx.restore();
}

function sliderHtml(id, label, min, max, step, val, unit = '') {
  return `<div class="ctrl-row">
    <label class="ctrl-label" for="${id}"><span>${label}</span><span class="ctrl-val" id="${id}-val">${val}${unit}</span></label>
    <input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}">
  </div>`;
}

function enhanceLabControls(container, drawFn, presetSelector = null) {
  let fbTimer = null;
  const setFeedback = (clsName, text, immediate = false) => {
    const fb = container.querySelector('#lab-feedback');
    if (!fb) return;
    if (container.dataset && container.dataset.poePredicted === '0') {
      fb.className = 'feedback-banner';
      if (fbTimer) clearTimeout(fbTimer);
      fb.textContent = '🔒 请先在上方 Step 1 提交预测（或点击“跳过预测”），此处将实时解锁实验规律解读与定量结论。';
      return;
    }
    fb.className = clsName;
    if (fbTimer) clearTimeout(fbTimer);
    if (immediate) {
      fb.textContent = text;
    } else {
      fbTimer = setTimeout(() => {
        fb.textContent = text;
      }, 200);
    }
  };

  const clearPoePresets = () => {
    if (container.dataset && container.dataset.applyingPoePreset === '1') return;
    const poeHost = document.getElementById('poe-presets-host');
    if (poeHost) {
      poeHost.querySelectorAll('.poe-preset-btn').forEach(b => {
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      });
    }
  };

  container.querySelectorAll('input[type="range"]').forEach(el => {
    // Support PageUp / PageDown coarse stepping (10x-50x) on dense sliders
    el.addEventListener('keydown', (e) => {
      if (e.key !== 'PageUp' && e.key !== 'PageDown') return;
      e.preventDefault();
      const step = parseFloat(el.step) || 1;
      const min = parseFloat(el.min);
      const max = parseFloat(el.max);
      const totalSteps = (max - min) / step;
      const mult = totalSteps > 1000 ? 50 : (totalSteps > 200 ? 25 : 10);
      const delta = (e.key === 'PageUp' ? 1 : -1) * step * mult;
      const next = Math.max(min, Math.min(max, parseFloat(el.value) + delta));
      const decimals = (String(step).split('.')[1] || '').length;
      el.value = next.toFixed(decimals);
      el.dispatchEvent(new Event('input', { bubbles: true }));
    });
    el.addEventListener('input', () => {
      if (presetSelector) {
        container.querySelectorAll(presetSelector).forEach(b => {
          b.classList.remove('selected');
          b.setAttribute('aria-pressed', 'false');
        });
      }
      clearPoePresets();
      drawFn(false);
    });
  });

  container.querySelectorAll('.chip').forEach(chip => {
    chip.addEventListener('click', () => {
      clearPoePresets();
    });
  });

  return { setFeedback };
}

function renderLabForModule(modId, container) {
  const K = ATLAS_KERNELS;

  /* ==================== PR01: SCALING & CATASTROPHIC CANCELLATION ==================== */
  if (modId === 'PR01' || modId === 'pr01_scaling') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">灾难性抵消 (1 − cos x) & 单摆量纲标度</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-pr1="-6,1.0,9.81">地球 g=9.81, x=10⁻⁶</button>
          <button type="button" class="chip" aria-pressed="false" data-pr1="-8,1.0,9.81">极小角 x=10⁻⁸</button>
          <button type="button" class="chip" aria-pressed="false" data-pr1="-5,1.0,1.62">月球 g=1.62</button>
          <button type="button" class="chip" aria-pressed="false" data-pr1="-5,2.5,3.72">火星 g=3.72</button>
        </div>
        ${sliderHtml('pr1-xexp', '小角指数 log₁₀(x) (rad)', -8, -1, 0.25, -6)}
        ${sliderHtml('pr1-l', '单摆摆长 L (m)', 0.2, 4.0, 0.1, 1.0, ' m')}
        ${sliderHtml('pr1-g', '重力加速度 g (m/s²)', 1.5, 25.0, 0.01, 9.81, ' m/s²')}
        <div style="font-size:12px;color:var(--color-text-muted);">左图对比 IEEE 754 双精度下朴素公式 1−cos x（橙圆实线）与等价变形 2sin²(x/2)（蓝方虚线）的相对误差；右图展示 T = 2π√(L/g) 量纲标度曲线（PageUp/PageDown 可粗调滑块）。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="PR01 灾难性抵消相对误差与单摆周期量纲标度对比图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const xExp = +container.querySelector('#pr1-xexp').value;
      const L = +container.querySelector('#pr1-l').value;
      const g = +container.querySelector('#pr1-g').value;
      container.querySelector('#pr1-xexp-val').textContent = fmtPow10(xExp, 2);
      container.querySelector('#pr1-l-val').textContent = L.toFixed(1) + ' m';
      container.querySelector('#pr1-g-val').textContent = g.toFixed(2) + ' m/s²';
      const res = K.primerScaling(xExp, L, g);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.52);

      // Left: log10 relative error vs k = -log10(x) in [1, 8]
      const toX1 = k => left.x + ((k - 1) / 7) * left.w;
      const clampLog = e => Math.max(-16.5, Math.min(0.5, Math.log10(Math.max(e, 1e-17))));
      const toY1 = le => left.y + ((0.5 - le) / 17.0) * left.h;
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.lineTo(left.x + left.w, left.y + left.h); ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(left.x, toY1(0)); ctx.lineTo(left.x + left.w, toY1(0)); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotOrange; ctx.lineWidth = 2.4; ctx.beginPath();
      res.sweep.forEach((pt, idx) => {
        const px = toX1(pt.k), py = toY1(clampLog(pt.relErrNaive));
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      res.sweep.forEach(pt => drawMarker(ctx, toX1(pt.k), toY1(clampLog(pt.relErrNaive)), 'circle', 3.6, pal.plotOrange));
      ctx.strokeStyle = pal.plotBlue; ctx.setLineDash([6, 3]); ctx.lineWidth = 2.2; ctx.beginPath();
      res.sweep.forEach((pt, idx) => {
        const px = toX1(pt.k), py = toY1(clampLog(pt.relErrStable));
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke(); ctx.setLineDash([]);
      res.sweep.forEach(pt => drawMarker(ctx, toX1(pt.k), toY1(clampLog(pt.relErrStable)), 'square', 3.2, pal.plotBlue));
      drawMarker(ctx, toX1(-xExp), toY1(clampLog(res.relErrNaive)), 'diamond', 5.5, pal.plotVermilion, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('相对误差 log₁₀(ε) vs −log₁₀(x)（橙圆:1−cos x / 蓝方:2sin²）', left.x + 2, left.titleY, left.w);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('x=10⁻¹', left.x, left.xLabelY, 64); ctx.fillText('x=10⁻⁸', left.x + left.w - 44, left.xLabelY, 64);
      ctx.fillText('10⁰', 8, toY1(0) + 4, 34); ctx.fillText('10⁻¹⁶', 4, toY1(-16) + 4, 38);

      // Right: Pendulum period T(L) = 2pi sqrt(L/g)
      const tMax = Math.max(5.5, res.T * 1.25);
      const toX2 = lv => right.x + (lv / 4.0) * right.w;
      const toY2 = tv => right.y + right.h - (Math.min(tv, tMax) / tMax) * right.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(right.x, right.y); ctx.lineTo(right.x, right.y + right.h); ctx.lineTo(right.x + right.w, right.y + right.h); ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([5, 3]); ctx.lineWidth = 1.6; ctx.beginPath();
      for (let i = 1; i <= 120; i++) {
        const lv = (4.0 * i) / 120;
        const tv = 2 * Math.PI * Math.sqrt(lv / CODATA.gn);
        if (i === 1) ctx.moveTo(toX2(lv), toY2(tv)); else ctx.lineTo(toX2(lv), toY2(tv));
      }
      ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotGreen; ctx.lineWidth = 2.5; ctx.beginPath();
      for (let i = 1; i <= 120; i++) {
        const lv = (4.0 * i) / 120;
        const tv = 2 * Math.PI * Math.sqrt(lv / g);
        if (i === 1) ctx.moveTo(toX2(lv), toY2(tv)); else ctx.lineTo(toX2(lv), toY2(tv));
      }
      ctx.stroke();
      drawMarker(ctx, toX2(L), toY2(res.T), 'triangle', 6, pal.plotOrange, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('单摆量纲标度 T(L)（绿实线:当前 g / 灰虚线:地球）', right.x + 2, right.titleY, right.w);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('L=0', right.x, right.xLabelY, 44); ctx.fillText('L=4.0 m', right.x + right.w - 48, right.xLabelY, 56);

      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">朴素 1−cos(x) 相对误差</div><div class="readout-v">${(res.relErrNaive * 100).toExponential(2)}%</div></div>
        <div class="readout-box"><div class="readout-k">改写 2sin²(x/2) 相对误差</div><div class="readout-v">${(res.relErrStable * 100).toExponential(2)}%</div></div>
        <div class="readout-box"><div class="readout-k">单摆周期 T (当前 / 地球)</div><div class="readout-v">${res.T.toFixed(3)} / ${res.T_earth.toFixed(3)} s</div></div>
        <div class="readout-box"><div class="readout-k">无量纲数 Π = T√(g/L)</div><div class="readout-v">${res.piGroup.toFixed(5)} (≡ 2π)</div></div>`;
      if (res.relErrNaive >= 0.5) {
        ctrl.setFeedback('feedback-banner err',
          `灾难性抵消完全失真！在 x = ${fmtPow10(xExp, 2)} 时，1−cos(x) 相对误差高达 ${(res.relErrNaive * 100).toFixed(1)}%（cos x 已被双精度舍入为 1.0），而恒等变形 2sin²(x/2) 仍保持约 16 位有效数字！`, immediate);
      } else if (res.relErrNaive > 1e-4) {
        ctrl.setFeedback('feedback-banner warn',
          `有效数字快速流失：1−cos(x) 相对误差已升至 ${res.relErrNaive.toExponential(2)}，丢失约 ${Math.round(Math.log10(res.relErrNaive / Number.EPSILON))} 位十进制精度；单摆无量纲群 Π = T√(g/L) 恒等于 2π ≈ 6.28319。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner ok',
          `x 较大时两者均准确；继续把 log₁₀(x) 向 −7 至 −8 拖动，即可亲眼见证双精度浮点的灾难性抵消悬崖！`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw, '[data-pr1]');
    container.querySelectorAll('[data-pr1]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-pr1]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const [xe, l, g] = btn.dataset.pr1.split(',').map(Number);
      container.querySelector('#pr1-xexp').value = xe;
      container.querySelector('#pr1-l').value = l;
      container.querySelector('#pr1-g').value = g;
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== PR02: FINITE DIFFERENCE U-CURVE & NYQUIST ALIASING ==================== */
  if (modId === 'PR02' || modId === 'pr02_sampling') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">有限差分截断-舍入 U 型曲线 & 奈奎斯特混叠</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-pr2="-5.5,7,10">f=7 Hz, f_s=10 Hz</button>
          <button type="button" class="chip" aria-pressed="false" data-pr2="-5,5,10">f=5 Hz, f_s=10 Hz</button>
          <button type="button" class="chip" aria-pressed="false" data-pr2="-5,3,10">f=3 Hz, f_s=10 Hz</button>
          <button type="button" class="chip" aria-pressed="false" data-pr2="-13,3,10">h=10⁻¹³, f=3 Hz</button>
        </div>
        ${sliderHtml('pr2-h', '差分步长 log₁₀(h)', -15, -1, 0.5, -5.5)}
        ${sliderHtml('pr2-fsig', '真实信号频率 f_sig (Hz)', 1, 14, 0.5, 7, ' Hz')}
        ${sliderHtml('pr2-fs', '采样频率 f_s (Hz)', 4, 24, 1, 10, ' Hz')}
        <div style="font-size:12px;color:var(--color-text-muted);">左图显示 sin(x) 在 x₀=1 处前向差分（橙）与中心差分（蓝）误差的 U 型权衡；右图对比真波（蓝实线）、采样点（绿圆）与混叠假波（橙虚线）。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="PR02 有限差分 U 型误差曲线与奈奎斯特采样混叠示意图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const logh = +container.querySelector('#pr2-h').value;
      const fSig = +container.querySelector('#pr2-fsig').value;
      const fS = +container.querySelector('#pr2-fs').value;
      container.querySelector('#pr2-h-val').textContent = fmtPow10(logh, 1);
      container.querySelector('#pr2-fsig-val').textContent = fSig.toFixed(1) + ' Hz';
      container.querySelector('#pr2-fs-val').textContent = fS.toFixed(0) + ' Hz';
      const res = K.primerSampling(logh, fSig, fS);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.48);

      const toX1 = e => left.x + ((e + 15) / 14) * left.w;
      const toY1 = le => left.y + ((0 - Math.max(-13, Math.min(0, le))) / 13) * left.h;
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.lineTo(left.x + left.w, left.y + left.h); ctx.stroke();
      ctx.strokeStyle = pal.plotOrange; ctx.lineWidth = 2.2; ctx.beginPath();
      res.uCurve.forEach((pt, idx) => {
        const px = toX1(pt.log10h), py = toY1(Math.log10(Math.max(pt.errFwd, 1e-13)));
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.setLineDash([6, 3]); ctx.lineWidth = 2.2; ctx.beginPath();
      res.uCurve.forEach((pt, idx) => {
        const px = toX1(pt.log10h), py = toY1(Math.log10(Math.max(pt.errCen, 1e-13)));
        if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke(); ctx.setLineDash([]);
      drawMarker(ctx, toX1(logh), toY1(Math.log10(Math.max(res.errFwd, 1e-13))), 'circle', 4.8, pal.plotOrange, pal.bg);
      drawMarker(ctx, toX1(logh), toY1(Math.log10(Math.max(res.errCen, 1e-13))), 'square', 4.5, pal.plotBlue, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('差分误差 log₁₀|Δf′|（橙实:前向 / 蓝虚:中心）', left.x + 2, left.titleY, left.w);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('10⁻¹⁵', left.x, left.xLabelY, 44); ctx.fillText('10⁻¹', left.x + left.w - 30, left.xLabelY, 40);

      // Right: Nyquist sampling over t in [0, 1] s
      const midY = right.y + right.h * 0.5, amp = right.h * 0.40;
      const toX2 = t => right.x + t * right.w;
      const toY2 = y => midY - y * amp;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(right.x, midY); ctx.lineTo(right.x + right.w, midY); ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.0; ctx.beginPath();
      for (let i = 0; i <= 240; i++) {
        const t = i / 240;
        const y = Math.cos(2 * Math.PI * fSig * t);
        if (i === 0) ctx.moveTo(toX2(t), toY2(y)); else ctx.lineTo(toX2(t), toY2(y));
      }
      ctx.stroke();
      if (res.isAliased) {
        ctx.strokeStyle = pal.plotOrange; ctx.setLineDash([6, 4]); ctx.lineWidth = 2.4; ctx.beginPath();
        for (let i = 0; i <= 240; i++) {
          const t = i / 240;
          const y = Math.cos(2 * Math.PI * res.fAlias * t);
          if (i === 0) ctx.moveTo(toX2(t), toY2(y)); else ctx.lineTo(toX2(t), toY2(y));
        }
        ctx.stroke(); ctx.setLineDash([]);
      }
      for (let k = 0; k <= fS; k++) {
        const t = k / fS;
        if (t > 1 + 1e-9) break;
        const y = Math.cos(2 * Math.PI * fSig * t);
        drawMarker(ctx, toX2(t), toY2(y), 'circle', 4.2, pal.plotGreen, pal.bg);
      }
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      const rightTitle = res.isAliased
        ? `混叠 f_sig > f_Nyq：真波 ${fSig.toFixed(1)}Hz → ${res.fAlias.toFixed(1)}Hz`
        : (res.isCriticalNyquist
          ? `临界 f_sig = f_Nyq = ${res.fNyquist.toFixed(1)}Hz（边界退化）`
          : `安全采样 f_sig < f_Nyq = ${res.fNyquist.toFixed(1)}Hz`);
      ctx.fillText(rightTitle, right.x + 2, right.titleY, right.w);

      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">前向差分误差 (O(h))</div><div class="readout-v">${res.errFwd.toExponential(2)}</div></div>
        <div class="readout-box"><div class="readout-k">中心差分误差 (O(h²))</div><div class="readout-v">${res.errCen.toExponential(2)}</div></div>
        <div class="readout-box"><div class="readout-k">奈奎斯特上限 f_s/2</div><div class="readout-v">${res.fNyquist.toFixed(1)} Hz</div></div>
        <div class="readout-box"><div class="readout-k">重建表观频率 f_alias</div><div class="readout-v">${res.fAlias.toFixed(2)} Hz</div></div>`;

      const warnings = [];
      if (res.isAliased) {
        warnings.push(`混叠警报！信号频率 ${fSig.toFixed(1)} Hz 超过奈奎斯特极限 ${res.fNyquist.toFixed(1)} Hz，离散采样点（绿点）完全落在 ${res.fAlias.toFixed(2)} Hz 假低频波（橙虚线）上，事后软件滤波无法挽回`);
      } else if (res.isCriticalNyquist) {
        warnings.push(`奈奎斯特临界警告！当前恰好位于 f_sig = f_Nyq = ${res.fNyquist.toFixed(1)} Hz，不满足严格不等式 f_s > 2 f_max：若信号为 sin(2π f_sig t) 且采样时刻落在零点，全部样本将塌缩恒为零`);
      }
      if (logh < -11) {
        warnings.push(`浮点舍入主导警报！差分步长 h = ${fmtPow10(logh, 1)} 过小，误差按 ε_mach/h 反向飙升至 ${res.errCen.toExponential(2)}，并非步长越小越准`);
      }
      const hNote = `通用最优尺度 ε_mach^(1/3) ≈ 6.06×10⁻⁶，本例 sin(x) 在 x₀=1 处中心差分谷底 h*_cen ≈ ${res.hOptCen.toExponential(2)}`;
      if (warnings.length) {
        ctrl.setFeedback(res.isAliased ? 'feedback-banner err' : 'feedback-banner warn',
          warnings.join('；同时，') + '；' + hNote + '。', immediate);
      } else {
        ctrl.setFeedback('feedback-banner ok',
          `采样率满足严格不等式 f_s > 2 f_sig 无混叠；左图 U 型谷底显示中心差分 O(h²) 显著优于前向差分 O(h)（${hNote}）。`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw, '[data-pr2]');
    container.querySelectorAll('[data-pr2]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-pr2]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const [lh, fsig, fs] = btn.dataset.pr2.split(',').map(Number);
      container.querySelector('#pr2-h').value = lh;
      container.querySelector('#pr2-fsig').value = fsig;
      container.querySelector('#pr2-fs').value = fs;
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== PR03: GUM PROPAGATION & SD/SEM/CI COMPARATOR ==================== */
  if (modId === 'PR03' || modId === 'pr03_gum_basic') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">GUM 独立误差传播 (P = V²/R) & SD / SEM / 95% CI</div>
        ${sliderHtml('pr3-v', '电压 V (V)', 2, 24, 0.5, 12, ' V')}
        ${sliderHtml('pr3-uv', '电压标准不确定度 u(V) (V)', 0.02, 0.60, 0.02, 0.12, ' V')}
        ${sliderHtml('pr3-r', '电阻 R (Ω)', 20, 200, 5, 100, ' Ω')}
        ${sliderHtml('pr3-ur', '电阻标准不确定度 u(R) (Ω)', 0.2, 6.0, 0.2, 1.0, ' Ω')}
        <hr style="border:none;border-top:1px solid var(--color-border);margin:2px 0;">
        ${sliderHtml('pr3-n', '重复测量样本量 N', 3, 120, 1, 16)}
        <div style="font-size:12px;color:var(--color-text-muted);">观察：在 P=V²/R 中电压相对误差权重被平方放大 4 倍；右图展示随 N 增大，SD 保持不变而 SEM 与 95% CI 按 1/√N 收缩。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="PR03 GUM 方差预算占比柱状图与 SD/SEM/95% CI 随样本量变化曲线" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const V = +container.querySelector('#pr3-v').value;
      const uV = +container.querySelector('#pr3-uv').value;
      const R = +container.querySelector('#pr3-r').value;
      const uR = +container.querySelector('#pr3-ur').value;
      const N = +container.querySelector('#pr3-n').value;
      container.querySelector('#pr3-v-val').textContent = V.toFixed(1) + ' V';
      container.querySelector('#pr3-uv-val').textContent = uV.toFixed(2) + ' V';
      container.querySelector('#pr3-r-val').textContent = R.toFixed(0) + ' Ω';
      container.querySelector('#pr3-ur-val').textContent = uR.toFixed(1) + ' Ω';
      container.querySelector('#pr3-n-val').textContent = N;
      const res = K.primerGumBasic(V, uV, R, uR, N, 1.0);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.44);

      // Left: Variance share bar chart
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.lineTo(left.x + left.w, left.y + left.h); ctx.stroke();
      const bw = left.w * 0.28;
      const hV = res.shareV * left.h * 0.90;
      const hR = res.shareR * left.h * 0.90;
      ctx.fillStyle = pal.plotBlue;
      ctx.fillRect(left.x + left.w * 0.14, left.y + left.h - hV, bw, hV);
      ctx.fillStyle = pal.plotOrange;
      ctx.fillRect(left.x + left.w * 0.56, left.y + left.h - hR, bw, hR);
      ctx.fillStyle = pal.text; ctx.font = MONO_FONT;
      ctx.fillText((res.shareV * 100).toFixed(1) + '%', left.x + left.w * 0.14 + 2, left.y + left.h - hV - 6, bw + 20);
      ctx.fillText((res.shareR * 100).toFixed(1) + '%', left.x + left.w * 0.56 + 2, left.y + left.h - hR - 6, bw + 20);
      ctx.fillStyle = pal.muted; ctx.font = SYS_FONT;
      ctx.fillText('电压 4(uV/V)²', left.x + left.w * 0.08, left.xLabelY, left.w * 0.42);
      ctx.fillText('电阻 (uR/R)²', left.x + left.w * 0.52, left.xLabelY, left.w * 0.42);
      ctx.fillStyle = pal.text;
      ctx.fillText('P = V²/R 方差预算占比', left.x + 2, left.titleY, left.w);

      // Right: SD vs SEM vs 95% CI
      const yMax = 2.6;
      const toX2 = nv => right.x + ((nv - 3) / 117) * right.w;
      const toY2 = y => right.y + right.h - (Math.min(y, yMax) / yMax) * right.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(right.x, right.y); ctx.lineTo(right.x, right.y + right.h); ctx.lineTo(right.x + right.w, right.y + right.h); ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([5, 4]); ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.moveTo(right.x, toY2(1.0)); ctx.lineTo(right.x + right.w, toY2(1.0)); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotOrange; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let nv = 3; nv <= 120; nv++) {
        const y = K.studentT975(nv - 1) / Math.sqrt(nv);
        if (nv === 3) ctx.moveTo(toX2(nv), toY2(y)); else ctx.lineTo(toX2(nv), toY2(y));
      }
      ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let nv = 3; nv <= 120; nv++) {
        const y = 1 / Math.sqrt(nv);
        if (nv === 3) ctx.moveTo(toX2(nv), toY2(y)); else ctx.lineTo(toX2(nv), toY2(y));
      }
      ctx.stroke();
      drawMarker(ctx, toX2(N), toY2(res.ci95Half), 'triangle', 5.2, pal.plotOrange, pal.bg);
      drawMarker(ctx, toX2(N), toY2(res.sem), 'circle', 4.8, pal.plotBlue, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('误差棒尺度对比（灰虚:SD / 橙三角:95%CI / 蓝圆:SEM）', right.x + 2, right.titleY, right.w);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('N=3', right.x, right.xLabelY, 40); ctx.fillText('N=120', right.x + right.w - 40, right.xLabelY, 48);

      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">功率 P ± u_c(P)</div><div class="readout-v">${res.P.toFixed(3)} ± ${res.ucP.toFixed(4)} W</div></div>
        <div class="readout-box"><div class="readout-k">相对合成不确定度 u_c/P</div><div class="readout-v">${(res.relUcP * 100).toFixed(2)}% (k=2: ${(2 * res.relUcP * 100).toFixed(2)}%)</div></div>
        <div class="readout-box"><div class="readout-k">SEM (N=${N})</div><div class="readout-v">${res.sem.toFixed(3)} σ</div></div>
        <div class="readout-box"><div class="readout-k">95% CI 半宽 (t=${res.tCrit.toFixed(2)})</div><div class="readout-v">${res.ci95Half.toFixed(3)} σ</div></div>`;
      const domAdvice = res.shareV >= 0.5
        ? `电压项占总方差 ${(res.shareV * 100).toFixed(1)}%（因 P ∝ V² 带来灵敏度因子 2²=4），优先降 u(V) 收益最大`
        : `电阻项占总方差 ${((1 - res.shareV) * 100).toFixed(1)}%（当前超过电压项 ${(res.shareV * 100).toFixed(1)}%），此时优先降 u(R) 收益更大`;
      ctrl.setFeedback('feedback-banner ok',
        `${domAdvice}；当 N=${N} 时，SEM 仅为 SD 的 ${(res.sem * 100).toFixed(1)}%，论文作图必须显式注明误差棒究竟是 SD、SEM 还是 95% CI！`, immediate);
    };
    ctrl = enhanceLabControls(container, draw);
    draw(true); return () => draw(true);
  }

  /* ==================== PR04: MULTIPLE TESTING FWER & BASE-RATE PPV ==================== */
  if (modId === 'PR04' || modId === 'pr04_bayes_p') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">多重检验假阳性膨胀 & 基础率阳性预测值 (PPV)</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-pr4="0.05,20,0.10,0.80">探索筛查 (20项, 先验10%)</button>
          <button type="button" class="chip" aria-pressed="false" data-pr4="0.05,1,0.50,0.80">验证实验 (1项, 先验50%)</button>
          <button type="button" class="chip" aria-pressed="false" data-pr4="0.005,20,0.10,0.80">严格阈值 α=0.005</button>
        </div>
        ${sliderHtml('pr4-a', '单次显著性水平 α', 0.005, 0.10, 0.005, 0.05)}
        ${sliderHtml('pr4-m', '独立假设检验个数 m', 1, 60, 1, 20)}
        ${sliderHtml('pr4-prev', '真效应先验概率 P(H₁) (%)', 1, 80, 1, 10, '%')}
        ${sliderHtml('pr4-pwr', '统计功效 Power = 1−β (%)', 20, 95, 5, 80, '%')}
        <div style="font-size:12px;color:var(--color-text-muted);">左图展示全局原假设下至少出现 1 次假阳性的概率 1−(1−α)ᵐ；右图展示固定统计功效下，单次显著结果的阳性预测值 PPV 随先验 P(H₁) 变化。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="PR04 多重检验假阳性膨胀曲线与贝叶斯阳性预测值 PPV 曲线" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const alpha = +container.querySelector('#pr4-a').value;
      const m = +container.querySelector('#pr4-m').value;
      const prev = +container.querySelector('#pr4-prev').value / 100;
      const power = +container.querySelector('#pr4-pwr').value / 100;
      container.querySelector('#pr4-a-val').textContent = alpha.toFixed(3);
      container.querySelector('#pr4-m-val').textContent = m;
      container.querySelector('#pr4-prev-val').textContent = (prev * 100).toFixed(0) + '%';
      container.querySelector('#pr4-pwr-val').textContent = (power * 100).toFixed(0) + '%';
      const res = K.primerMultipleTesting(alpha, m, prev, power);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.48);

      const toX1 = mv => left.x + ((mv - 1) / 59) * left.w;
      const toY1 = p => left.y + left.h - p * left.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.lineTo(left.x + left.w, left.y + left.h); ctx.stroke();
      ctx.strokeStyle = pal.plotGreen; ctx.setLineDash([5, 3]); ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(left.x, toY1(alpha)); ctx.lineTo(left.x + left.w, toY1(alpha)); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotOrange; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let mv = 1; mv <= 60; mv++) {
        const fw = 1 - Math.pow(1 - alpha, mv);
        if (mv === 1) ctx.moveTo(toX1(mv), toY1(fw)); else ctx.lineTo(toX1(mv), toY1(fw));
      }
      ctx.stroke();
      drawMarker(ctx, toX1(m), toY1(res.fwer), 'circle', 5.5, pal.plotVermilion, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('族误率 FWER = 1−(1−α)ᵐ（绿虚:名义 α）', left.x + 2, left.titleY, left.w);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('m=1', left.x, left.xLabelY, 36); ctx.fillText('m=60', left.x + left.w - 32, left.xLabelY, 40);

      const toX2 = pr => right.x + pr * right.w;
      const toY2 = p => right.y + right.h - p * right.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(right.x, right.y); ctx.lineTo(right.x, right.y + right.h); ctx.lineTo(right.x + right.w, right.y + right.h); ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(right.x, toY2(0.5)); ctx.lineTo(right.x + right.w, toY2(0.5)); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.5; ctx.beginPath();
      for (let i = 0; i <= 100; i++) {
        const pr = i / 100;
        const pv = (pr * power) / Math.max(1e-12, pr * power + (1 - pr) * alpha);
        if (i === 0) ctx.moveTo(toX2(pr), toY2(pv)); else ctx.lineTo(toX2(pr), toY2(pv));
      }
      ctx.stroke();
      drawMarker(ctx, toX2(prev), toY2(res.ppv), 'square', 5.5, pal.plotOrange, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('阳性预测值 PPV = P(H₁ | 显著) vs 先验 P(H₁)', right.x + 2, right.titleY, right.w);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('0%', right.x, right.xLabelY, 32); ctx.fillText('100%', right.x + right.w - 30, right.xLabelY, 40);

      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">未校正 FWER (${m} 次检验)</div><div class="readout-v">${(res.fwer * 100).toFixed(1)}%</div></div>
        <div class="readout-box"><div class="readout-k">Bonferroni 阈值 α/m</div><div class="readout-v">${res.alphaBonf.toExponential(2)}</div></div>
        <div class="readout-box"><div class="readout-k">阳性预测值 PPV</div><div class="readout-v">${(res.ppv * 100).toFixed(1)}%</div></div>
        <div class="readout-box"><div class="readout-k">假阳性报告率 FPRP (1−PPV)</div><div class="readout-v">${(res.fprp * 100).toFixed(1)}%</div></div>`;
      if (res.fwer > 0.3 || res.fprp > 0.3) {
        ctrl.setFeedback('feedback-banner warn',
          `多重检验与低先验双重警示：做 ${m} 次独立检验不校正时至少出现 1 次假阳性的概率达 ${(res.fwer * 100).toFixed(1)}%；在固定功效 ${(power * 100).toFixed(0)}% 与先验 P(H₁)=${(prev * 100).toFixed(0)}% 下，“p < ${alpha}”的假阳性报告率 FPRP 高达 ${(res.fprp * 100).toFixed(1)}%（注意收紧 α 时若样本量不变，统计功效也会同步下降）。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner ok',
          `高先验与严格阈值下（固定功效 ${(power * 100).toFixed(0)}% 假设），显著结果的阳性预测值 PPV = ${(res.ppv * 100).toFixed(1)}%，Bonferroni 阈值 α/m = ${res.alphaBonf.toExponential(2)} 可将 FWER 控在 ${(res.fwerBonf * 100).toFixed(2)}% 以内。`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw, '[data-pr4]');
    container.querySelectorAll('[data-pr4]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-pr4]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const [a, m, pr, pw] = btn.dataset.pr4.split(',').map(Number);
      container.querySelector('#pr4-a').value = a;
      container.querySelector('#pr4-m').value = m;
      container.querySelector('#pr4-prev').value = Math.round(pr * 100);
      container.querySelector('#pr4-pwr').value = Math.round(pw * 100);
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M01: 2x2 MATRIX EIGEN & EXACT SVD ==================== */
  if (modId === 'M01') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">2×2 线性变换矩阵 A = [[a, b], [c, d]]</div>
        <div class="preset-row">
          <button type="button" class="chip" aria-pressed="false" data-p="3,1,1,3">对称 [[3,1],[1,3]]</button>
          <button type="button" class="chip selected" aria-pressed="true" data-p="1,2,0,1">剪切 [[1,2],[0,1]]</button>
          <button type="button" class="chip" aria-pressed="false" data-p="3,-2,-2,3">耦合弹簧 K</button>
          <button type="button" class="chip" aria-pressed="false" data-p="0,-1,1,0">90° 旋转</button>
          <button type="button" class="chip" aria-pressed="false" data-p="1,1,1,1.02">近奇异病态</button>
        </div>
        ${sliderHtml('m1-a', 'a (A₁₁)', -3, 3.5, 0.02, 1)}
        ${sliderHtml('m1-b', 'b (A₁₂)', -3, 3.5, 0.02, 2)}
        ${sliderHtml('m1-c', 'c (A₂₁)', -3, 3.5, 0.02, 0)}
        ${sliderHtml('m1-d', 'd (A₂₂)', -3, 3.5, 0.02, 1)}
        <div style="font-size:12px;color:var(--color-text-muted);">虚线灰圈：输入单位圆；紫箭头：右奇异基 v₁,v₂；蓝椭圆与蓝/橙箭头：像空间与左奇异半轴 σ₁u₁,σ₂u₂；绿虚线：实特征方向</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M01 2x2 矩阵对单位圆的 SVD 几何变换与特征方向图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const a = +container.querySelector('#m1-a').value;
      const b = +container.querySelector('#m1-b').value;
      const c = +container.querySelector('#m1-c').value;
      const d = +container.querySelector('#m1-d').value;
      ['a', 'b', 'c', 'd'].forEach((k, i) => container.querySelector('#m1-' + k + '-val').textContent = [a, b, c, d][i].toFixed(2));
      const res = K.analyzeMatrix2x2(a, b, c, d);
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      const scale = Math.min(w, h) / (2.5 * Math.max(2.6, res.sigma1 + 0.6));
      const ox = w / 2, oy = h / 2;
      const toX = x => ox + x * scale, toY = y => oy - y * scale;
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(w, oy); ctx.moveTo(ox, 0); ctx.lineTo(ox, h); ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([4, 4]); ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(ox, oy, scale, 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (let i = 0; i <= 120; i++) {
        const th = (2 * Math.PI * i) / 120;
        const ux = Math.cos(th), uy = Math.sin(th);
        const px = a * ux + b * uy, py = c * ux + d * uy;
        if (i === 0) ctx.moveTo(toX(px), toY(py)); else ctx.lineTo(toX(px), toY(py));
      }
      ctx.closePath(); ctx.stroke();
      drawArrow(ctx, ox, oy, toX(res.v1[0]), toY(res.v1[1]), pal.plotPurple, 1.8);
      drawArrow(ctx, ox, oy, toX(res.v2[0]), toY(res.v2[1]), pal.plotPurple, 1.2);
      drawArrow(ctx, ox, oy, toX(res.sigma1 * res.u1[0]), toY(res.sigma1 * res.u1[1]), pal.plotBlue, 2.8);
      drawArrow(ctx, ox, oy, toX(res.sigma2 * res.u2[0]), toY(res.sigma2 * res.u2[1]), pal.plotOrange, 2.2);
      res.eigVecs.forEach(ev => {
        ctx.save(); ctx.strokeStyle = pal.plotGreen; ctx.setLineDash([6, 3]); ctx.lineWidth = 1.8;
        ctx.beginPath();
        ctx.moveTo(toX(-2.5 * ev.vec[0]), toY(-2.5 * ev.vec[1]));
        ctx.lineTo(toX(2.5 * ev.vec[0]), toY(2.5 * ev.vec[1]));
        ctx.stroke(); ctx.restore();
      });
      ctx.fillStyle = pal.text; ctx.font = MONO_FONT;
      const lbl1X = Math.max(8, Math.min(w - 110, toX(res.sigma1 * res.u1[0]) + 6));
      const lbl1Y = Math.max(16, Math.min(h - 10, toY(res.sigma1 * res.u1[1]) - 4));
      const lbl2X = Math.max(8, Math.min(w - 110, toX(res.sigma2 * res.u2[0]) + 6));
      const lbl2Y = Math.max(16, Math.min(h - 10, toY(res.sigma2 * res.u2[1]) + 12));
      ctx.fillText('σ₁u₁ (' + res.sigma1.toFixed(2) + ')', lbl1X, lbl1Y, 108);
      ctx.fillText('σ₂u₂ (' + res.sigma2.toFixed(2) + ')', lbl2X, lbl2Y, 108);
      const lamStr = res.eigType === 'complex'
        ? `${res.lam1.re.toFixed(2)} ± ${res.lam1.im.toFixed(2)}i`
        : `${res.lam1.toFixed(3)}, ${res.lam2.toFixed(3)}`;
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">特征值 λ₁, λ₂</div><div class="readout-v">${lamStr}</div></div>
        <div class="readout-box"><div class="readout-k">奇异值 σ₁, σ₂</div><div class="readout-v">${res.sigma1.toFixed(3)}, ${res.sigma2.toFixed(3)}</div></div>
        <div class="readout-box"><div class="readout-k">2-范数条件数 κ₂(A)</div><div class="readout-v">${isFinite(res.kappa) ? res.kappa.toFixed(2) : '∞ (奇异)'}</div></div>
        <div class="readout-box"><div class="readout-k">面积缩放 det(A)</div><div class="readout-v">${res.det.toFixed(3)}</div></div>`;
      if (!isFinite(res.kappa) || res.kappa > 40) {
        ctrl.setFeedback('feedback-banner err',
          `病态/秩亏预警：κ₂ = ${isFinite(res.kappa) ? res.kappa.toFixed(1) : '∞'}。单位圆被压成极扁椭圆，右端微小扰动在解空间最多可被放大约 κ₂ 倍！`, immediate);
      } else if (res.isDefective) {
        ctrl.setFeedback('feedback-banner warn',
          '剪切/亏损矩阵（不可对角化）：实特征方向不足 2 个，但正交 SVD（蓝/橙半轴）依然精确存在且左右奇异旋转不同！', immediate);
      } else if (res.isSym) {
        ctrl.setFeedback('feedback-banner ok',
          '实对称矩阵：正交特征基与奇异基重合，且 σᵢ = |λᵢ|，变换仅沿正交主轴做纯伸缩。', immediate);
      } else if (res.eigType === 'complex') {
        ctrl.setFeedback('feedback-banner ok',
          '共轭复特征值：平面上不存在实不变直线（旋转+缩放复合），但 SVD 仍分解为“正交旋转 → 伸缩 → 正交旋转”。', immediate);
      } else {
        ctrl.setFeedback('feedback-banner',
          '一般非对称矩阵：特征向量非正交，最大拉伸率由最大奇异值 σ₁ 决定，而非谱半径 max|λᵢ|。', immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw, '[data-p]');
    container.querySelectorAll('[data-p]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-p]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const vals = btn.dataset.p.split(',').map(Number);
      ['a', 'b', 'c', 'd'].forEach((k, i) => container.querySelector('#m1-' + k).value = vals[i]);
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M02: 2D SCALAR FIELD, HESSIAN & LAGRANGE ==================== */
  if (modId === 'M02') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">二维势能面与海森 / 乘子探针</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-fn="double_well">双阱势 (极小/鞍点)</button>
          <button type="button" class="chip" aria-pressed="false" data-fn="monkey">猴鞍面 (退化海森)</button>
          <button type="button" class="chip" aria-pressed="false" data-fn="quad">圆约束二次型</button>
        </div>
        ${sliderHtml('m2-x', '探针坐标 x₀', -1.8, 1.8, 0.05, 1.0)}
        ${sliderHtml('m2-y', '探针坐标 y₀', -1.8, 1.8, 0.05, 0.0)}
        ${sliderHtml('m2-c', '约束圆半径平方 c (x²+y²=c)', 0.4, 2.5, 0.1, 1.0)}
        <div style="font-size:12px;color:var(--color-text-muted);">背景热图采用色盲安全 Cividis 色带；在双阱势中分别拖到 (0,0) 与 (±1,0)，或切到猴鞍面查看 (0,0) 处 det H = 0。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M02 二维标量势能面、梯度向量与海森临界点分布图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let fn = 'double_well';
    let ctrl;
    const draw = (immediate = true) => {
      const x0 = +container.querySelector('#m2-x').value;
      const y0 = +container.querySelector('#m2-y').value;
      const cVal = +container.querySelector('#m2-c').value;
      container.querySelector('#m2-x-val').textContent = x0.toFixed(2);
      container.querySelector('#m2-y-val').textContent = y0.toFixed(2);
      container.querySelector('#m2-c-val').textContent = cVal.toFixed(1);
      const res = K.analyzeScalar2D(fn, x0, y0, cVal);
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      const lim = 2.0;
      const cols = 72, rows = 48;
      const cw = w / cols, ch = h / rows;
      for (let i = 0; i < cols; i++) {
        for (let j = 0; j < rows; j++) {
          const x = -lim + (2 * lim * (i + 0.5)) / cols;
          const y = lim - (2 * lim * (j + 0.5)) / rows;
          const val = K.analyzeScalar2D(fn, x, y, cVal).f;
          const norm = Math.max(0, Math.min(1, (val + 1.5) / 6.0));
          ctx.fillStyle = cividisRgba(norm, 0.36);
          ctx.fillRect(i * cw, j * ch, cw + 0.8, ch + 0.8);
        }
      }
      const toX = x => ((x + lim) / (2 * lim)) * w;
      const toY = y => ((lim - y) / (2 * lim)) * h;
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, toY(0)); ctx.lineTo(w, toY(0)); ctx.moveTo(toX(0), 0); ctx.lineTo(toX(0), h); ctx.stroke();
      if (fn === 'quad') {
        const rad = Math.sqrt(cVal);
        ctx.strokeStyle = pal.plotOrange; ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.ellipse(toX(0), toY(0), (rad / (2 * lim)) * w, (rad / (2 * lim)) * h, 0, 0, Math.PI * 2);
        ctx.stroke();
        const opt = rad / Math.SQRT2;
        [[opt, opt], [-opt, -opt]].forEach(([px, py]) => {
          drawMarker(ctx, toX(px), toY(py), 'square', 5.5, pal.plotGreen, pal.bg);
        });
      }
      drawMarker(ctx, toX(x0), toY(y0), 'circle', 6, pal.plotBlue, pal.bg);
      const gScale = 0.25 / Math.max(1, res.gradNorm * 0.4);
      drawArrow(ctx, toX(x0), toY(y0), toX(x0 + res.gx * gScale), toY(y0 + res.gy * gScale), pal.plotVermilion, 2.5);
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">函数值 f(x₀, y₀)</div><div class="readout-v">${res.f.toFixed(3)}</div></div>
        <div class="readout-box"><div class="readout-k">梯度 ∇f</div><div class="readout-v">(${res.gx.toFixed(2)}, ${res.gy.toFixed(2)})</div></div>
        <div class="readout-box"><div class="readout-k">海森特征值 μ₁, μ₂</div><div class="readout-v">${res.mu1.toFixed(2)}, ${res.mu2.toFixed(2)}</div></div>
        <div class="readout-box"><div class="readout-k">临界点判别</div><div class="readout-v" style="font-size:12px;">${res.nature}</div></div>`;
      if (fn === 'quad') {
        ctrl.setFeedback('feedback-banner ok',
          `圆约束 x²+y² = ${cVal.toFixed(1)} 上，极大值 f* = 4c = ${res.constrainedMax.toFixed(2)}（绿方块 ±√(c/2)(1,1)），包络定理给出 df*/dc = λ_max = 4（不随 c 变）。`, immediate);
      } else if (res.nature.includes('退化')) {
        ctrl.setFeedback('feedback-banner warn',
          '海森矩阵退化（det H = 0）：二阶导数判别失效！猴鞍面 f = r³cos(3θ) 沿六个方向正负交替，既非极值也非普通二阶鞍点。', immediate);
      } else {
        ctrl.setFeedback('feedback-banner',
          `当前点梯度模 |∇f| = ${res.gradNorm.toFixed(4)}（红箭头为最速上升方向，驻点判据 |∇f| < 10⁻³）。将探针移至临界点即可直接验证海森特征值符号判别。`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw);
    container.querySelectorAll('[data-fn]').forEach(btn => btn.addEventListener('click', () => {
      fn = btn.dataset.fn;
      container.querySelectorAll('[data-fn]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      if (fn === 'monkey') { container.querySelector('#m2-x').value = 0; container.querySelector('#m2-y').value = 0; }
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M03: 2D VECTOR FIELD & LOOP INTEGRATOR ==================== */
  if (modId === 'M03') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">2D 矢量场与闭环环量 / 通量积分器</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-vf="point_vortex">带孔无旋涡流</button>
          <button type="button" class="chip" aria-pressed="false" data-vf="rigid_vortex">刚体旋转 (-y, x)</button>
          <button type="button" class="chip" aria-pressed="false" data-vf="source">均匀点源 (x, y)</button>
          <button type="button" class="chip" aria-pressed="false" data-vf="saddle">保守鞍场 (x, -y)</button>
        </div>
        ${sliderHtml('m3-cx', '积分圆心 cₓ', -2.0, 2.0, 0.1, 0.0)}
        ${sliderHtml('m3-cy', '积分圆心 cᵧ', -2.0, 2.0, 0.1, 0.0)}
        ${sliderHtml('m3-r', '积分半径 R', 0.3, 1.8, 0.05, 1.0)}
        <div style="font-size:12px;color:var(--color-text-muted);">经典实验：在“带孔无旋涡流”中，把圆心 cₓ 拖过 R（使圆环不再包围原点），观察环量从 2π 瞬间跳变为 0！</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M03 二维矢量场与闭路环量通量积分示意图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let vf = 'point_vortex';
    let ctrl;
    const draw = (immediate = true) => {
      const cx = +container.querySelector('#m3-cx').value;
      const cy = +container.querySelector('#m3-cy').value;
      const R = +container.querySelector('#m3-r').value;
      container.querySelector('#m3-cx-val').textContent = cx.toFixed(1);
      container.querySelector('#m3-cy-val').textContent = cy.toFixed(1);
      container.querySelector('#m3-r-val').textContent = R.toFixed(2);
      const res = K.integrateLoop2D(vf, cx, cy, R, 512);
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      const lim = 3.0;
      const scale = Math.min(w, h) / (2 * lim);
      const toX = x => w / 2 + x * scale, toY = y => h / 2 - y * scale;
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, h / 2); ctx.lineTo(w, h / 2); ctx.moveTo(w / 2, 0); ctx.lineTo(w / 2, h); ctx.stroke();
      for (let gx = -2.5; gx <= 2.5; gx += 0.5) {
        for (let gy = -2.5; gy <= 2.5; gy += 0.5) {
          if (vf === 'point_vortex' && Math.hypot(gx, gy) < 0.25) continue;
          const v = K.vectorFieldEval(vf, gx, gy);
          const mag = Math.hypot(v.fx, v.fy);
          if (mag < 1e-6) continue;
          const len = Math.min(0.36, 0.14 * Math.log1p(mag * 2));
          drawArrow(ctx, toX(gx), toY(gy), toX(gx + (v.fx / mag) * len), toY(gy + (v.fy / mag) * len), pal.muted, 1.2);
        }
      }
      if (vf === 'point_vortex') {
        drawMarker(ctx, toX(0), toY(0), 'diamond', 5.5, pal.plotVermilion);
        ctx.fillStyle = pal.err; ctx.font = MONO_FONT; ctx.fillText('奇点 (0,0)', toX(0) + 8, toY(0) - 6, 90);
      }
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.arc(toX(cx), toY(cy), R * scale, 0, Math.PI * 2); ctx.stroke();
      drawArrow(ctx, toX(cx + R), toY(cy), toX(cx + R), toY(cy + 0.35), pal.plotBlue, 2.5);
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">闭路环量 ∮ F·dr</div><div class="readout-v">${res.circ.toFixed(4)} (${(res.circ / Math.PI).toFixed(2)}π)</div></div>
        <div class="readout-box"><div class="readout-k">向外通量 ∮ F·n ds</div><div class="readout-v">${res.flux.toFixed(4)}</div></div>
        <div class="readout-box"><div class="readout-k">局部旋度 (∇×F)_z</div><div class="readout-v">${isNaN(res.centerCurl) ? '奇点未定义' : res.centerCurl.toFixed(2)}</div></div>
        <div class="readout-box"><div class="readout-k">局部散度 ∇·F</div><div class="readout-v">${isNaN(res.centerDiv) ? '奇点未定义' : res.centerDiv.toFixed(2)}</div></div>`;
      if (vf === 'point_vortex' && res.onOrigin) {
        ctrl.setFeedback('feedback-banner err',
          '积分圆周恰好穿过原点奇点 (0,0)！此处 1/r² 奇异、外法向通量发散且环量退化为柯西主值 π ≈ 3.1416，格林公式条件失效，请微调圆心或半径避开奇点。', immediate);
      } else if (vf === 'point_vortex' && res.enclosesOrigin) {
        ctrl.setFeedback('feedback-banner warn',
          '非单连通拓扑陷阱触发！域 ℝ²\\{0} 上处处 ∇×F = 0，但因积分回路包围了原点奇点，环量恒为 2π ≈ 6.2832 ≠ 0（场不保守）。', immediate);
      } else if (vf === 'point_vortex') {
        ctrl.setFeedback('feedback-banner ok',
          '回路未包围原点奇点，环内单连通且处处无旋，由格林公式环量精确为 0。', immediate);
      } else if (vf === 'rigid_vortex') {
        ctrl.setFeedback('feedback-banner ok',
          `斯托克斯/格林验证：旋度恒为 2，环量 = 2 × πR² = ${(2 * Math.PI * R * R).toFixed(4)}，与数值积分完全吻合。`, immediate);
      } else if (vf === 'source') {
        ctrl.setFeedback('feedback-banner ok',
          `二维高斯散度定理验证：散度恒为 2，外法向通量 = 2 × πR² = ${(2 * Math.PI * R * R).toFixed(4)}。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner ok',
          '无散且无旋的保守场（势函数 φ = ½(x²−y²)）：任意闭路环量与通量均为 0。', immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw);
    container.querySelectorAll('[data-vf]').forEach(btn => btn.addEventListener('click', () => {
      vf = btn.dataset.vf;
      container.querySelectorAll('[data-vf]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M04: RLC COMPLEX PHASOR & POWER ==================== */
  if (modId === 'M04') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">RLC 复阻抗相量与共轭有功功率实验</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-rlc="30,0.08,25,1000,10">ω = 1000 rad/s</button>
          <button type="button" class="chip" aria-pressed="false" data-rlc="30,0.08,25,707.1,10">ω = 707.1 rad/s</button>
          <button type="button" class="chip" aria-pressed="false" data-rlc="30,0.08,25,400,10">ω = 400 rad/s</button>
        </div>
        ${sliderHtml('m4-r', '电阻 R (Ω)', 5, 80, 1, 30, ' Ω')}
        ${sliderHtml('m4-l', '电感 L (H)', 0.01, 0.15, 0.005, 0.08, ' H')}
        ${sliderHtml('m4-c', '电容 C (μF)', 5, 100, 1, 25, ' μF')}
        ${sliderHtml('m4-w', '角频率 ω (rad/s)', 200, 1600, 0.1, 1000, ' rad/s')}
        ${sliderHtml('m4-v', '电压幅值 V₀ (V)', 2, 20, 1, 10, ' V')}
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M04 串联 RLC 复平面相量图与时域稳态波形图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const R = +container.querySelector('#m4-r').value;
      const L = +container.querySelector('#m4-l').value;
      const C = +container.querySelector('#m4-c').value;
      const w0 = +container.querySelector('#m4-w').value;
      const V0 = +container.querySelector('#m4-v').value;
      container.querySelector('#m4-r-val').textContent = R + ' Ω';
      container.querySelector('#m4-l-val').textContent = L.toFixed(3) + ' H';
      container.querySelector('#m4-c-val').textContent = C + ' μF';
      container.querySelector('#m4-w-val').textContent = w0.toFixed(1) + ' rad/s';
      container.querySelector('#m4-v-val').textContent = V0 + ' V';
      const res = K.rlcPhasor(R, L, C, w0, V0);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.42);

      const ox = left.x + left.w * 0.5, oy = left.y + left.h * 0.52;
      const rMax = Math.min(left.w * 0.40, left.h * 0.42);
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(left.x, oy); ctx.lineTo(left.x + left.w, oy);
      ctx.moveTo(ox, left.y); ctx.lineTo(ox, left.y + left.h);
      ctx.stroke();
      ctx.strokeStyle = pal.border; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.arc(ox, oy, rMax, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
      drawArrow(ctx, ox, oy, ox + rMax, oy, pal.plotBlue, 2.6);
      const iScale = rMax * 0.85;
      drawArrow(ctx, ox, oy, ox + iScale * Math.cos(-res.phiRad), oy - iScale * Math.sin(-res.phiRad), pal.plotOrange, 2.6);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('复平面相量（蓝实 Ṽ，橙 Ĩ）', left.x, left.titleY, left.w);
      ctx.fillText('时域稳态波形（蓝实 V(t) / 橙虚 I(t)）', right.x, right.titleY, right.w);

      const ty0 = right.y + right.h * 0.52, amp = right.h * 0.38;
      ctx.strokeStyle = pal.border; ctx.beginPath(); ctx.moveTo(right.x, ty0); ctx.lineTo(right.x + right.w, ty0); ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.2; ctx.beginPath();
      for (let i = 0; i <= 180; i++) {
        const ph = (4 * Math.PI * i) / 180;
        const px = right.x + (right.w * i) / 180, py = ty0 - amp * Math.cos(ph);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.strokeStyle = pal.plotOrange; ctx.setLineDash([6, 3]); ctx.lineWidth = 2.2; ctx.beginPath();
      for (let i = 0; i <= 180; i++) {
        const ph = (4 * Math.PI * i) / 180;
        const px = right.x + (right.w * i) / 180, py = ty0 - amp * 0.82 * Math.cos(ph - res.phiRad);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke(); ctx.setLineDash([]);
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">复阻抗 Z (Ω)</div><div class="readout-v">${R.toFixed(0)} ${res.X >= 0 ? '+' : '−'} ${Math.abs(res.X).toFixed(1)}i</div></div>
        <div class="readout-box"><div class="readout-k">阻抗模 |Z| / 相角 φ</div><div class="readout-v">${res.Zmag.toFixed(2)} Ω / ${res.phiDeg.toFixed(1)}°</div></div>
        <div class="readout-box"><div class="readout-k">电流幅值 |Ĩ| (A)</div><div class="readout-v">${res.Imag.toFixed(4)} A</div></div>
        <div class="readout-box"><div class="readout-k">平均有功功率 P_avg</div><div class="readout-v">${res.Pavg.toFixed(4)} W</div></div>`;
      ctrl.setFeedback(Math.abs(res.X) < 1.5 ? 'feedback-banner ok' : 'feedback-banner',
        `自然谐振频率 ω₀ = 1/√(LC) = ${res.omega0.toFixed(1)} rad/s。当前功率因数 cos φ = ${res.pf.toFixed(3)}，切记平均功率须用共轭公式 P = ½Re(Ṽ·Ĩ*) 而非 Re(Ṽ·Ĩ)！`, immediate);
    };
    ctrl = enhanceLabControls(container, draw, '[data-rlc]');
    container.querySelectorAll('[data-rlc]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-rlc]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const [r, l, c, w, v] = btn.dataset.rlc.split(',').map(Number);
      container.querySelector('#m4-r').value = r; container.querySelector('#m4-l').value = l;
      container.querySelector('#m4-c').value = c; container.querySelector('#m4-w').value = w; container.querySelector('#m4-v').value = v;
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M05: CLT VS CAUCHY + BAYES BASE-RATE ==================== */
  if (modId === 'M05') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">CLT 收敛与柯西反例 + 贝叶斯基础率</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-dist="exp">指数 Exp(1)</button>
          <button type="button" class="chip" aria-pressed="false" data-dist="uniform">均匀 U(0,1)</button>
          <button type="button" class="chip" aria-pressed="false" data-dist="bimodal">双峰分布</button>
          <button type="button" class="chip" aria-pressed="false" data-dist="cauchy">柯西 Cauchy(0,1)</button>
        </div>
        ${sliderHtml('m5-n', '样本量 N (每组均值)', 1, 50, 1, 16)}
        <button type="button" class="btn-tonal btn-sm" id="m5-resample">换随机种子重新抽样 1200 次</button>
        <hr style="border:none;border-top:1px solid var(--color-border);margin:4px 0;">
        <div style="font-size:12.5px;font-weight:600;">贝叶斯基础率快算（筛查悖论）</div>
        ${sliderHtml('m5-prev', '先验患病/故障率 P(D) (%)', 0.1, 20, 0.1, 0.5, '%')}
        ${sliderHtml('m5-fpr', '假阳性率 FPR (%)', 0.5, 15, 0.5, 5.0, '%')}
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M05 样本均值经验直方图与 CLT 正态或柯西理论密度曲线对比" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let dist = 'exp', seed = 42;
    let ctrl;
    const draw = (immediate = true) => {
      const N = +container.querySelector('#m5-n').value;
      const prev = +container.querySelector('#m5-prev').value / 100;
      const fpr = +container.querySelector('#m5-fpr').value / 100;
      container.querySelector('#m5-n-val').textContent = N;
      container.querySelector('#m5-prev-val').textContent = (prev * 100).toFixed(1) + '%';
      container.querySelector('#m5-fpr-val').textContent = (fpr * 100).toFixed(1) + '%';
      const clt = K.cltSampleMeans(dist, N, 1200, seed);
      const bay = K.bayesUpdate(prev, 0.98, fpr);
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      let xmin, xmax;
      if (dist === 'uniform') { xmin = 0; xmax = 1; }
      else if (dist === 'exp') { xmin = 0; xmax = 3.2; }
      else if (dist === 'bimodal') { xmin = -2.5; xmax = 2.5; }
      else { xmin = -10; xmax = 10; }
      const nBins = 40, bins = new Array(nBins).fill(0);
      const bw = (xmax - xmin) / nBins;
      for (let i = 0; i < clt.means.length; i++) {
        const b = Math.floor((clt.means[i] - xmin) / bw);
        if (b >= 0 && b < nBins) bins[b]++;
      }
      const dens = bins.map(c => c / (clt.means.length * bw));
      let maxD = Math.max(...dens, 0.2);
      if (clt.theorySd) maxD = Math.max(maxD, 1 / (Math.sqrt(2 * Math.PI) * clt.theorySd));
      const padL = 44, padR = 18, padT = 26, padB = 34;
      const pw = w - padL - padR, ph = h - padT - padB;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph); ctx.lineTo(padL + pw, padT + ph); ctx.stroke();
      for (let i = 0; i < nBins; i++) {
        const bh = (dens[i] / (maxD * 1.12)) * ph;
        ctx.fillStyle = dist === 'cauchy' ? pal.plotFillWarn : pal.plotFillPrimary;
        ctx.fillRect(padL + (i * pw) / nBins + 1, padT + ph - bh, pw / nBins - 2, bh);
      }
      ctx.strokeStyle = dist === 'cauchy' ? pal.plotOrange : pal.plotGreen;
      if (dist === 'cauchy') ctx.setLineDash([6, 3]);
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const x = xmin + ((xmax - xmin) * i) / 200;
        const pdf = dist === 'cauchy'
          ? 1 / (Math.PI * (1 + x * x))
          : Math.exp(-0.5 * Math.pow((x - clt.theoryMean) / clt.theorySd, 2)) / (Math.sqrt(2 * Math.PI) * clt.theorySd);
        const px = padL + (pw * i) / 200;
        const py = padT + ph - (pdf / (maxD * 1.12)) * ph;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText(`样本均值 X̄_${N} 经验密度 vs ${dist === 'cauchy' ? '柯西理论密度 Cauchy(0,1)（橙虚线，永不收缩）' : 'CLT 正态理论密度 N(μ, σ²/N)（绿实线）'}`, padL + 6, 18, pw - 8);
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">经验 IQR (四分位距)</div><div class="readout-v">${clt.iqr.toFixed(3)}</div></div>
        <div class="readout-box"><div class="readout-k">经验 SD / 极端最大 |X̄|</div><div class="readout-v">${clt.sd.toFixed(3)} / ${clt.maxAbs.toFixed(1)}</div></div>
        <div class="readout-box"><div class="readout-k">贝叶斯单次阳性 P(D|+)</div><div class="readout-v">${(bay.post1 * 100).toFixed(2)}%</div></div>
        <div class="readout-box"><div class="readout-k">两次独立阳性 P(D|++)</div><div class="readout-v">${(bay.post2 * 100).toFixed(2)}%</div></div>`;
      if (dist === 'cauchy') {
        ctrl.setFeedback('feedback-banner err',
          `CLT 与大数定律双失效！柯西分布无有限均值与方差，即使 N=${N}，样本均值依然严格服从 Cauchy(0,1)，理论 IQR 恒为 2.0（实测 ${clt.iqr.toFixed(2)}，极端值达 ${clt.maxAbs.toFixed(1)}）。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner ok',
          `有限方差母体满足 CLT：N=${N} 时理论 SD = ${clt.theorySd.toFixed(4)}（实测 ${clt.sd.toFixed(4)}）；另见贝叶斯筛查（灵敏度 98%）：基础率 ${(prev * 100).toFixed(1)}% 时单次阳性后验仅 ${(bay.post1 * 100).toFixed(1)}%。`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw);
    container.querySelector('#m5-resample').addEventListener('click', () => { seed += 137; draw(true); });
    container.querySelectorAll('[data-dist]').forEach(btn => btn.addEventListener('click', () => {
      dist = btn.dataset.dist;
      container.querySelectorAll('[data-dist]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M06: FOURIER SERIES GIBBS & CFT UNCERTAINTY ==================== */
  if (modId === 'M06') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">傅里叶级数部分和对比实验（固定纵轴 [-1.45, +1.45]）</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-w="square">方波（±1）</button>
          <button type="button" class="chip" aria-pressed="false" data-w="sawtooth">锯齿波</button>
          <button type="button" class="chip" aria-pressed="false" data-w="triangle">三角波</button>
        </div>
        ${sliderHtml('m6-m', '叠加项数 M', 1, 45, 1, 4)}
        <div style="font-size:12px;color:var(--color-text-muted);">纵轴已固定在 [-1.45, +1.45]：切换 M = 4 / 16 / 45 时可直接对比平顶贴合度、尖峰宽度与最高点高度。</div>
        <details class="lab-advanced-details" id="m6-advanced-panel">
          <summary>进阶探究：连续高斯波包时频不确定性（σ, β）</summary>
          <div class="lab-advanced-body">
            <div style="font-size:12px;color:var(--color-text-secondary);">ψ(t) = exp(−(1+iβ)t²/(2σ²))</div>
            ${sliderHtml('m6-sigma', '高斯包络宽度 σ', 0.3, 3.0, 0.05, 1.0)}
            ${sliderHtml('m6-beta', '线性啁啾系数 β', 0.0, 3.0, 0.05, 0.0)}
          </div>
        </details>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M06 傅里叶部分和与目标波形对比图（纵轴固定在 -1.45 到 +1.45）" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let wave = 'square';
    let ctrl;
    const draw = (immediate = true) => {
      const M = +container.querySelector('#m6-m').value;
      const sigma = +container.querySelector('#m6-sigma').value;
      const beta = +container.querySelector('#m6-beta').value;
      container.querySelector('#m6-m-val').textContent = M;
      container.querySelector('#m6-sigma-val').textContent = sigma.toFixed(2);
      container.querySelector('#m6-beta-val').textContent = beta.toFixed(2);
      const fs = K.fourierSeriesEval(wave, M, 360);
      const unc = K.cftUncertainty('gaussian', sigma, beta);
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      const padL = 46, padR = 16, padT = 24, padB = 28;
      const pw = w - padL - padR, ph = h - padT - padB;
      const toX = x => padL + ((x + Math.PI) / (2 * Math.PI)) * pw;
      const toY = y => padT + ((1.45 - y) / 2.9) * ph;
      // Fixed y-axis reference guides (+1, 0, -1) and explicit ticks
      ctx.strokeStyle = pal.border; ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph);
      ctx.moveTo(padL, toY(0)); ctx.lineTo(padL + pw, toY(0));
      ctx.moveTo(toX(0), padT); ctx.lineTo(toX(0), padT + ph);
      ctx.stroke();
      ctx.strokeStyle = pal.border; ctx.setLineDash([2, 4]); ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.moveTo(padL, toY(1)); ctx.lineTo(padL + pw, toY(1));
      ctx.moveTo(padL, toY(-1)); ctx.lineTo(padL + pw, toY(-1));
      ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = pal.muted; ctx.font = MONO_FONT;
      ctx.fillText('+1.45', 4, padT + 8, 40);
      ctx.fillText('+1.0', 10, toY(1) + 4, 34);
      ctx.fillText(' 0.0', 10, toY(0) + 4, 34);
      ctx.fillText('−1.0', 10, toY(-1) + 4, 34);
      ctx.fillText('−1.45', 4, padT + ph, 40);
      ctx.fillText('−π', padL - 6, padT + ph + 16, 26);
      ctx.fillText('0', toX(0) - 3, padT + ph + 16, 16);
      ctx.fillText('+π', padL + pw - 14, padT + ph + 16, 26);
      ctx.strokeStyle = pal.muted; ctx.setLineDash([4, 4]); ctx.lineWidth = 1.6; ctx.beginPath();
      fs.xs.forEach((x, i) => { if (i === 0) ctx.moveTo(toX(x), toY(fs.exact[i])); else ctx.lineTo(toX(x), toY(fs.exact[i])); });
      ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.4; ctx.beginPath();
      fs.xs.forEach((x, i) => { if (i === 0) ctx.moveTo(toX(x), toY(fs.ys[i])); else ctx.lineTo(toX(x), toY(fs.ys[i])); });
      ctx.stroke();
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText(`傅里叶部分和（蓝实线 M=${M} 项，最高谐波 N=${fs.maxHarmonic}；固定纵轴 [-1.45, +1.45]）`, padL + 6, 16, pw - 8);
      const peakStr = wave === 'triangle'
        ? '1.0000 / +0.0000（无过冲）'
        : `${fs.maxPeak.toFixed(4)} / +${fs.absOvershoot.toFixed(4)}（相对平台 +${fs.plateauPct.toFixed(2)}%）`;
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">过冲（相对总跳变 Δy = 2）</div><div class="readout-v">${fs.gibbsPct.toFixed(2)}%</div></div>
        <div class="readout-box"><div class="readout-k">首峰高度 / 高出 +1 平台</div><div class="readout-v">${peakStr}</div></div>
        <div class="readout-box"><div class="readout-k">帕塞瓦尔能量保留率</div><div class="readout-v">${(fs.parsevalRatio * 100).toFixed(2)}%</div></div>
        <div class="readout-box"><div class="readout-k">进阶高斯 Δt / Δω / 乘积</div><div class="readout-v">${unc.dt.toFixed(3)} / ${unc.dw.toFixed(3)} / ${unc.product.toFixed(4)}</div></div>`;
      if (wave === 'square') {
        ctrl.setFeedback('feedback-banner warn',
          `吉布斯现象（当前 M = ${M} 项，最高 ${fs.maxHarmonic} 次谐波，±1 方波总跳变 Δy = 2）：首峰高度 ${fs.maxPeak.toFixed(4)}，高出 +1 平台 +${fs.absOvershoot.toFixed(4)}（相对平台 +${fs.plateauPct.toFixed(2)}%，相对总跳变 Δy = 2 为 ${fs.gibbsPct.toFixed(2)}%），当前帕塞瓦尔能量保留率为 ${(fs.parsevalRatio * 100).toFixed(2)}%。增大 M（如 4 → 16 → 45）时能量保留率单调逼近 100%（L² 误差趋零），但相对总跳变的过冲不会消失，而是稳定趋近 8.95%（最大绝对误差 L^∞ 不趋零）。`, immediate);
      } else if (wave === 'triangle') {
        ctrl.setFeedback('feedback-banner ok',
          `连续分段光滑的三角波系数按 1/n² 快速衰减，无吉布斯过冲，当前 M = ${M} 项能量保留率为 ${(fs.parsevalRatio * 100).toFixed(2)}%；进阶高斯波包 σ=${sigma.toFixed(2)}, β=${beta.toFixed(2)} 时 Δt·Δω = ${unc.product.toFixed(4)}。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner',
          `锯齿波（当前 M = ${M} 项）在 x = ±π 处存在高度 Δy = 2 的跳跃间断：当前相对总跳变过冲为 ${fs.gibbsPct.toFixed(2)}%（随 M 增大趋近 8.95%），当前帕塞瓦尔能量保留率为 ${(fs.parsevalRatio * 100).toFixed(2)}%。`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw);
    container.querySelectorAll('[data-w]').forEach(btn => btn.addEventListener('click', () => {
      wave = btn.dataset.w;
      container.querySelectorAll('[data-w]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M07: DRIVEN DAMPED OSCILLATOR ==================== */
  if (modId === 'M07') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">受迫阻尼振子幅频响应 & 迹-行列式相图</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-ode="0.20,10,9.59">较弱阻尼 ζ=0.20</button>
          <button type="button" class="chip" aria-pressed="false" data-ode="0.71,10,10">较强阻尼 ζ=0.71</button>
          <button type="button" class="chip" aria-pressed="false" data-ode="0.08,10,10">极弱阻尼 ζ=0.08</button>
        </div>
        ${sliderHtml('m7-z', '阻尼比 ζ', 0.05, 1.2, 0.01, 0.20)}
        ${sliderHtml('m7-w0', '固有角频率 ω₀ (rad/s)', 4, 16, 0.5, 10, ' rad/s')}
        ${sliderHtml('m7-wd', '驱动角频率 ω (rad/s)', 1, 22, 0.01, 9.59, ' rad/s')}
        <div class="poe-gated-note" style="font-size:12px;color:var(--color-text-muted);">观察：当 1/√2 ≈ 0.7071 ≤ ζ < 1 时，自由系统虽仍欠阻尼振荡（频率 ω_d），但受迫位移放大倍数 M(r) = M(ω/ω₀) 已单调递减、无共振峰！</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M07 受迫阻尼振子幅频放大倍数与相频滞后响应曲线" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const zeta = +container.querySelector('#m7-z').value;
      const w0 = +container.querySelector('#m7-w0').value;
      const wDrive = +container.querySelector('#m7-wd').value;
      container.querySelector('#m7-z-val').textContent = zeta.toFixed(2);
      container.querySelector('#m7-w0-val').textContent = w0.toFixed(1) + ' rad/s';
      container.querySelector('#m7-wd-val').textContent = wDrive.toFixed(2) + ' rad/s';
      const res = K.drivenOscillator(w0, zeta, wDrive);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.54);

      const rMax = Math.max(2.5, Math.ceil((res.r + 0.2) * 2) / 2);
      const mMax = Math.max(3.5, isFinite(res.peakM) ? res.peakM * 1.15 : 5, isFinite(res.Mmag) ? res.Mmag * 1.15 : 5);
      const toX1 = r => left.x + (r / rMax) * left.w;
      const toY1 = m => left.y + left.h - (Math.min(m, mMax) / mMax) * left.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.lineTo(left.x + left.w, left.y + left.h); ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const r = (rMax * i) / 200;
        const m = 1 / Math.hypot(1 - r * r, 2 * zeta * r);
        if (i === 0) ctx.moveTo(toX1(r), toY1(m)); else ctx.lineTo(toX1(r), toY1(m));
      }
      ctx.stroke();
      drawMarker(ctx, toX1(res.r), toY1(res.Mmag), 'diamond', 5.5, pal.plotOrange, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText(`位移放大倍数 M(ω/ω₀), r∈[0,${rMax.toFixed(1)}]`, left.x + 4, left.titleY, left.w);

      const toX2 = r => right.x + (r / rMax) * right.w;
      const toY2 = deg => right.y + right.h - (deg / 180) * right.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(right.x, right.y); ctx.lineTo(right.x, right.y + right.h); ctx.lineTo(right.x + right.w, right.y + right.h); ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(right.x, toY2(90)); ctx.lineTo(right.x + right.w, toY2(90)); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = pal.plotGreen; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const r = (rMax * i) / 200;
        const deg = Math.atan2(2 * zeta * r, 1 - r * r) * 180 / Math.PI;
        if (i === 0) ctx.moveTo(toX2(r), toY2(deg)); else ctx.lineTo(toX2(r), toY2(deg));
      }
      ctx.stroke();
      drawMarker(ctx, toX2(res.r), toY2(res.phiDeg), 'diamond', 5.5, pal.plotOrange, pal.bg);
      ctx.fillStyle = pal.text;
      ctx.fillText('相位滞后 φ (deg, 虚线为 90°)', right.x + 4, right.titleY, right.w);

      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">位移放大倍数 M(r)</div><div class="readout-v">${res.Mmag.toFixed(3)}×</div></div>
        <div class="readout-box"><div class="readout-k">相位滞后 φ</div><div class="readout-v">${res.phiDeg.toFixed(1)}°</div></div>
        <div class="readout-box"><div class="readout-k">共振峰频率 ω_r</div><div class="readout-v">${res.hasPeak ? res.omegaR.toFixed(2) + ' rad/s' : '无峰值'}</div></div>
        <div class="readout-box"><div class="readout-k">自由阻尼频率 ω_d</div><div class="readout-v">${zeta < 1 ? res.omegaDamped.toFixed(2) + ' rad/s' : '过/临界阻尼'}</div></div>`;
      if (!res.hasPeak && zeta < 1) {
        ctrl.setFeedback('feedback-banner warn',
          `经典误区验证：ζ = ${zeta.toFixed(2)} ∈ [0.7071, 1) 时自由振动仍欠阻尼振荡（ω_d = ${res.omegaDamped.toFixed(2)} rad/s），但位移放大倍数 M(r) 已彻底失去共振峰！`, immediate);
      } else if (res.hasPeak) {
        ctrl.setFeedback('feedback-banner ok',
          `三频率严格排序：位移共振峰 ω_r = ${res.omegaR.toFixed(2)} < 自由阻尼频率 ω_d = ${res.omegaDamped.toFixed(2)} < 固有频率 ω₀ = ${w0.toFixed(1)}；在驱动频率 ω = ω₀ 处相位滞后严格为 90°。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner',
          '过阻尼区（ζ ≥ 1）：特征根全为负实数（稳定节点），系统无振荡亦无共振峰。', immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw, '[data-ode]');
    container.querySelectorAll('[data-ode]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-ode]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const [z, w0, wd] = btn.dataset.ode.split(',').map(Number);
      container.querySelector('#m7-z').value = z; container.querySelector('#m7-w0').value = w0; container.querySelector('#m7-wd').value = wd;
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M08: KEPLER EFFECTIVE POTENTIAL & SUNDMAN SYMPLECTIC ORBIT ==================== */
  if (modId === 'M08') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">开普勒有效势 U_eff(r) 与 Sundman 辛积分轨道</div>
        <div class="preset-row">
          <button type="button" class="chip" aria-pressed="false" data-kep="1.0,0.0">圆轨道 (e=0)</button>
          <button type="button" class="chip selected" aria-pressed="true" data-kep="1.0,0.5">束缚椭圆 (e=0.5)</button>
          <button type="button" class="chip" aria-pressed="false" data-kep="1.0,0.95">极高偏心 (e=0.95)</button>
          <button type="button" class="chip" aria-pressed="false" data-kep="1.0,1.0">抛物线逃逸 (e=1)</button>
          <button type="button" class="chip" aria-pressed="false" data-kep="1.0,1.15">双曲线散射</button>
        </div>
        ${sliderHtml('m8-l', '比角动量 L (无量纲)', 0.6, 1.5, 0.05, 1.0)}
        ${sliderHtml('m8-e', '轨道偏心率 e', 0.0, 1.3, 0.01, 0.5)}
        <div style="font-size:12px;color:var(--color-text-muted);">采用 Mikkola–Tanikawa 时间正则化辛蛙跳算法（dt = r dτ），在 e ∈ [0, 0.99] 极高偏心率下依然机器精度守恒并严格闭合。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M08 开普勒有效势曲线与 Sundman 时间正则化辛积分二维轨道图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const L = +container.querySelector('#m8-l').value;
      const e = +container.querySelector('#m8-e').value;
      container.querySelector('#m8-l-val').textContent = L.toFixed(2);
      container.querySelector('#m8-e-val').textContent = e.toFixed(2);
      const res = K.keplerOrbit(L, e);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.48);

      const rPlotMax = Math.max(4.5, isFinite(res.rMax) ? Math.min(res.rMax * 1.2, 40) : 5.0);
      const uMin = res.Emin * 1.35, uMax = Math.max(0.45, Math.abs(res.Emin) * 0.85);
      const toX1 = r => left.x + (r / rPlotMax) * left.w;
      const toY1 = u => left.y + ((uMax - Math.max(uMin, Math.min(uMax, u))) / (uMax - uMin)) * left.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(left.x, toY1(0)); ctx.lineTo(left.x + left.w, toY1(0));
      ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.4; ctx.beginPath();
      let started = false;
      for (let i = 1; i <= 220; i++) {
        const r = (rPlotMax * i) / 220;
        const u = -1 / r + (L * L) / (2 * r * r);
        if (u > uMax) continue;
        if (!started) { ctx.moveTo(toX1(r), toY1(u)); started = true; } else ctx.lineTo(toX1(r), toY1(u));
      }
      ctx.stroke();
      ctx.strokeStyle = pal.plotOrange; ctx.setLineDash([5, 3]); ctx.lineWidth = 1.9;
      ctx.beginPath(); ctx.moveTo(left.x, toY1(res.E)); ctx.lineTo(left.x + left.w, toY1(res.E)); ctx.stroke(); ctx.setLineDash([]);
      drawMarker(ctx, toX1(res.rMin), toY1(res.E), 'circle', 4.6, pal.plotGreen, pal.bg);
      if (isFinite(res.rMax) && res.rMax <= rPlotMax) drawMarker(ctx, toX1(res.rMax), toY1(res.E), 'circle', 4.6, pal.plotGreen, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('有效势 U_eff(r) 与总能量 E（橙虚线）', left.x + 4, left.titleY, left.w);

      // Right: Orbit plot centered to fit high-eccentricity ellipses cleanly
      let minX = 0, maxX = 0, minY = 0, maxY = 0;
      if (isFinite(res.rMax)) {
        maxX = res.rMin; minX = -res.rMax;
        const bSemi = res.r0 / Math.sqrt(Math.max(1e-6, 1 - e * e));
        minY = -bSemi; maxY = bSemi;
      } else {
        minX = -4.2; maxX = 4.2; minY = -4.2; maxY = 4.2;
      }
      const spanX = Math.max(2.4, (maxX - minX) * 1.15);
      const spanY = Math.max(2.4, (maxY - minY) * 1.15);
      const oScale = Math.min(right.w / spanX, right.h / spanY);
      const cxWorld = 0.5 * (minX + maxX);
      const ox = right.x + right.w * 0.5 - cxWorld * oScale;
      const oy = right.y + right.h * 0.5;

      drawMarker(ctx, ox, oy, 'circle', 5.5, pal.plotOrange);
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.2; ctx.beginPath();
      res.pts.forEach(([px, py], i) => {
        const cx = ox + px * oScale, cy = oy - py * oScale;
        if (i === 0) ctx.moveTo(cx, cy); else ctx.lineTo(cx, cy);
      });
      ctx.stroke();
      ctx.fillStyle = pal.text;
      ctx.fillText('Sundman 辛积分轨道（焦点在橙点）', right.x + 4, right.titleY, right.w);

      const errLabel = Math.abs(res.E) > 1e-9 ? '辛积分守恒误差 |ΔE/E|' : '辛积分绝对误差 |ΔE|';
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">轨道类型</div><div class="readout-v" style="font-size:12px;">${res.orbitType}</div></div>
        <div class="readout-box"><div class="readout-k">近日点 / 远日点</div><div class="readout-v">${res.rMin.toFixed(2)} / ${isFinite(res.rMax) ? res.rMax.toFixed(2) : '∞'}</div></div>
        <div class="readout-box"><div class="readout-k">总能量 E / E_min</div><div class="readout-v">${res.E.toFixed(3)} / ${res.Emin.toFixed(3)}</div></div>
        <div class="readout-box"><div class="readout-k">${errLabel}</div><div class="readout-v">${res.maxRelE.toExponential(1)}</div></div>`;
      if (e >= 1 - 1e-9 || !isFinite(res.rMax)) {
        const eTag = Math.abs(res.E) > 1e-9 ? `|ΔE/E| ≤ ${res.maxRelE.toExponential(1)}` : `|ΔE| ≤ ${res.maxRelE.toExponential(1)}`;
        ctrl.setFeedback('feedback-banner ok',
          `非束缚散射/逃逸轨道（E ≥ 0，e = ${e.toFixed(2)}）：粒子沿入射支抵近近日点 r_min = ${res.rMin.toFixed(2)}，经离心势垒 +L²/(2r²) 偏转后逃逸至无穷远；时间正则化辛积分保持 |ΔL/L| ≤ ${res.maxRelL.toExponential(1)}、${eTag}。`, immediate);
      } else if (res.completedOrbit) {
        ctrl.setFeedback('feedback-banner ok',
          `离心势垒 +L²/(2r²) 阻止粒子落入中心；Sundman 时间正则化辛积分以 ${res.pts.length - 1} 步完整覆盖 ≥ 1.02 周期，保持 |ΔL/L| ≤ ${res.maxRelL.toExponential(1)}、|ΔE/E| ≤ ${res.maxRelE.toExponential(1)}，束缚轨道严格闭合无进动。`, immediate);
      } else {
        ctrl.setFeedback('feedback-banner warn',
          `极端偏心率下步数预算已达上限，轨道仅积分至 ${(res.elapsedT / res.periodT * 100).toFixed(1)}% 周期，尚未完成完整闭合。`, immediate);
      }
    };
    ctrl = enhanceLabControls(container, draw, '[data-kep]');
    container.querySelectorAll('[data-kep]').forEach(btn => btn.addEventListener('click', () => {
      container.querySelectorAll('[data-kep]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      const [l, e] = btn.dataset.kep.split(',').map(Number);
      container.querySelector('#m8-l').value = l; container.querySelector('#m8-e').value = e; draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M09: CARNOT CYCLE & MAXWELL-BOLTZMANN ==================== */
  if (modId === 'M09') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">卡诺循环 (T–S) & 麦克斯韦速率分布</div>
        ${sliderHtml('m9-th', '高温热源 T_H (K)', 400, 900, 10, 600, ' K')}
        ${sliderHtml('m9-tc', '低温热源 T_C (K)', 150, 380, 10, 300, ' K')}
        ${sliderHtml('m9-vr', '等温膨胀比 V₂/V₁', 1.2, 4.0, 0.1, 2.0)}
        ${sliderHtml('m9-m', '气体摩尔质量 M (g/mol)', 2, 44, 1, 28, ' g/mol')}
        <div style="font-size:12px;color:var(--color-text-muted);">右图展示 T_C 下分子速率分布 f(v) 与三特征速率 v_p : v̄ : v_rms = 1 : 1.128 : 1.225。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M09 卡诺循环温熵矩形图与麦克斯韦分子速率分布图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const TH = +container.querySelector('#m9-th').value;
      const TC = Math.min(TH - 20, +container.querySelector('#m9-tc').value);
      if (+container.querySelector('#m9-tc').value !== TC) container.querySelector('#m9-tc').value = String(TC);
      const vr = +container.querySelector('#m9-vr').value;
      const M = +container.querySelector('#m9-m').value;
      container.querySelector('#m9-th-val').textContent = TH + ' K';
      container.querySelector('#m9-tc-val').textContent = TC + ' K';
      container.querySelector('#m9-vr-val').textContent = vr.toFixed(1);
      container.querySelector('#m9-m-val').textContent = M + ' g/mol';
      const car = K.carnotCycle(TH, TC, vr);
      const mb = K.maxwellBoltzmann(TC, M);
      const { ctx, w, h, pal, stacked } = prepCanvas(container.querySelector('#lab-canvas'), true);
      const { left, right } = getDualPanels(w, h, stacked, 0.45);

      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(left.x, left.y); ctx.lineTo(left.x, left.y + left.h); ctx.lineTo(left.x + left.w, left.y + left.h); ctx.stroke();
      const sMax = Math.max(12, car.dS_isotherm * 1.4);
      const tMax = 1000;
      const x1 = left.x + left.w * 0.14, x2 = left.x + left.w * (0.14 + 0.72 * (car.dS_isotherm / sMax));
      const yH = left.y + left.h * (1 - TH / tMax), yC = left.y + left.h * (1 - TC / tMax);
      ctx.fillStyle = pal.plotFillPrimary; ctx.fillRect(x1, yH, x2 - x1, yC - yH);
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.4; ctx.strokeRect(x1, yH, x2 - x1, yC - yH);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('卡诺循环 T–S 矩形（净功 W = 面积）', left.x + 2, left.titleY, left.w);
      ctx.font = MONO_FONT;
      ctx.fillText(`W = ${car.W.toFixed(0)} J`, (x1 + x2) / 2 - 28, (yH + yC) / 2 + 4, Math.max(60, x2 - x1));

      const vMax = mb.vrms * 2.4;
      const aFac = (M * 1e-3) / (2 * CODATA.R * TC);
      const fMB = v => 4 * Math.PI * Math.pow(aFac / Math.PI, 1.5) * v * v * Math.exp(-aFac * v * v);
      const fPeak = fMB(mb.vp);
      const toX2 = v => right.x + (v / vMax) * right.w;
      const toY2 = fv => right.y + right.h - (fv / (fPeak * 1.15)) * right.h;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(right.x, right.y); ctx.lineTo(right.x, right.y + right.h); ctx.lineTo(right.x + right.w, right.y + right.h); ctx.stroke();
      ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let i = 0; i <= 180; i++) {
        const v = (vMax * i) / 180;
        if (i === 0) ctx.moveTo(toX2(v), toY2(fMB(v))); else ctx.lineTo(toX2(v), toY2(fMB(v)));
      }
      ctx.stroke();
      // High-contrast WCAG text colors (pal.ok, pal.warn, pal.plotPurple) for labels
      [
        [mb.vp, 'v_p', pal.plotGreen, pal.ok, [2, 2]],
        [mb.vmean, 'v̄', pal.plotOrange, pal.warn, [6, 3]],
        [mb.vrms, 'v_rms', pal.plotPurple, pal.plotPurple, [8, 2, 2, 2]]
      ].forEach(([val, lbl, lineCol, textCol, dash]) => {
        ctx.strokeStyle = lineCol; ctx.setLineDash(dash); ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(toX2(val), right.y + right.h); ctx.lineTo(toX2(val), toY2(fMB(val))); ctx.stroke();
        ctx.setLineDash([]); ctx.fillStyle = textCol; ctx.font = MONO_FONT;
        ctx.fillText(lbl, toX2(val) - 10, toY2(fMB(val)) - 6, 48);
      });
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText(`麦克斯韦速率分布 (T=${TC}K, M=${M} g/mol)`, right.x + 2, right.titleY, right.w);
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">卡诺效率 η_C</div><div class="readout-v">${(car.eta * 100).toFixed(2)}%</div></div>
        <div class="readout-box"><div class="readout-k">吸热 Q_H / 净功 W</div><div class="readout-v">${car.QH.toFixed(0)} / ${car.W.toFixed(0)} J</div></div>
        <div class="readout-box"><div class="readout-k">焦耳自由膨胀 ΔS_univ</div><div class="readout-v">+${car.jouleDS.toFixed(3)} J/K</div></div>
        <div class="readout-box"><div class="readout-k">v_p / v̄ / v_rms (m/s)</div><div class="readout-v" style="font-size:12px;">${mb.vp.toFixed(0)} / ${mb.vmean.toFixed(0)} / ${mb.vrms.toFixed(0)}</div></div>`;
      ctrl.setFeedback('feedback-banner ok',
        `卡诺循环克劳修斯闭路和 ≡ 0，而同膨胀比焦耳自由膨胀（Q=W=0）不可逆产生熵增 ΔS = R ln(${vr.toFixed(1)}) = ${car.jouleDS.toFixed(3)} J/K；分子超过 v_rms 的高能尾比例恒为 ${(mb.tailAboveRms * 100).toFixed(2)}%。`, immediate);
    };
    ctrl = enhanceLabControls(container, draw);
    draw(true); return () => draw(true);
  }

  /* ==================== M10: INFINITE WELL & BARRIER TUNNELING ==================== */
  if (modId === 'M10') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">一维势阱叠加振荡 & 矩形势垒全能区隧穿</div>
        <div class="preset-row">
          <button type="button" class="chip selected" aria-pressed="true" data-qm="barrier">矩形势垒隧穿与共振</button>
          <button type="button" class="chip" aria-pressed="false" data-qm="well">无限深势阱叠加振荡</button>
        </div>
        <div id="m10-barrier-ctrls">
          ${sliderHtml('m10-e', '电子能量 E (eV)', 0.4, 12.0, 0.1, 2.0, ' eV')}
          ${sliderHtml('m10-v0', '势垒高度 V₀ (eV)', 1.0, 10.0, 0.2, 5.0, ' eV')}
          ${sliderHtml('m10-a', '势垒宽度 a (nm)', 0.2, 1.2, 0.05, 0.5, ' nm')}
        </div>
        <div id="m10-well-ctrls" style="display:none;">
          ${sliderHtml('m10-c1', '基态权重 c₁', 0, 1, 0.1, 1.0)}
          ${sliderHtml('m10-c2', '第一激发态 c₂', 0, 1, 0.1, 1.0)}
          ${sliderHtml('m10-t', '演化时间 t (fs)', 0, 8.0, 0.1, 0.0, ' fs')}
        </div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M10 量子矩形势垒穿透率曲线或无限深势阱概率密度演化图" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let mode = 'barrier';
    let ctrl;
    const draw = (immediate = true) => {
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      const padL = 46, padR = 18, padT = 26, padB = 30, pw = w - padL - padR, ph = h - padT - padB;
      if (mode === 'barrier') {
        const E = +container.querySelector('#m10-e').value;
        const V0 = +container.querySelector('#m10-v0').value;
        const a = +container.querySelector('#m10-a').value;
        container.querySelector('#m10-e-val').textContent = E.toFixed(1) + ' eV';
        container.querySelector('#m10-v0-val').textContent = V0.toFixed(1) + ' eV';
        container.querySelector('#m10-a-val').textContent = a.toFixed(2) + ' nm';
        const res = K.barrierTunneling(E, V0, a);
        const eMax = Math.max(12.5, V0 + 7);
        const toX = ev => padL + (ev / eMax) * pw;
        const toY = T => padT + ph - T * ph;
        ctx.strokeStyle = pal.border; ctx.beginPath();
        ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph); ctx.lineTo(padL + pw, padT + ph); ctx.stroke();
        ctx.strokeStyle = pal.plotOrange; ctx.setLineDash([5, 3]); ctx.lineWidth = 1.7;
        ctx.beginPath(); ctx.moveTo(toX(V0), padT); ctx.lineTo(toX(V0), padT + ph); ctx.stroke(); ctx.setLineDash([]);
        ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.5; ctx.beginPath();
        for (let i = 1; i <= 260; i++) {
          const ev = (eMax * i) / 260;
          const ti = K.barrierTunneling(ev, V0, a).T;
          if (i === 1) ctx.moveTo(toX(ev), toY(ti)); else ctx.lineTo(toX(ev), toY(ti));
        }
        ctx.stroke();
        drawMarker(ctx, toX(E), toY(res.T), 'diamond', 5.8, pal.plotOrange, pal.bg);
        ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
        ctx.fillText(`电子穿透率 T(E) 全能区曲线（橙虚线为垒顶 V₀ = ${V0.toFixed(1)} eV）`, padL + 6, 18, pw - 8);
        container.querySelector('#lab-readouts').innerHTML = `
          <div class="readout-box"><div class="readout-k">透射概率 T(E)</div><div class="readout-v">${res.T < 0.01 ? res.T.toExponential(3) : (res.T * 100).toFixed(2) + '%'}</div></div>
          <div class="readout-box"><div class="readout-k">反射概率 R(E)</div><div class="readout-v">${(res.R * 100).toFixed(2)}%</div></div>
          <div class="readout-box"><div class="readout-k">流守恒 R + T</div><div class="readout-v">${res.unitaritySum.toFixed(6)}</div></div>
          <div class="readout-box"><div class="readout-k">第一超垒共振峰 E_res1</div><div class="readout-v">${res.firstRes_eV.toFixed(2)} eV</div></div>`;
        if (E < V0) {
          ctrl.setFeedback('feedback-banner warn',
            `经典禁戒区 (E < V₀)：电子以指数衰减波穿过势垒，T = ${res.T.toExponential(3)} > 0（非零量子隧穿）。`, immediate);
        } else {
          ctrl.setFeedback('feedback-banner ok',
            `经典允许区 (E ≥ V₀)：量子波动性仍产生部分反射（R = ${(res.R * 100).toFixed(2)}%），仅在 q·a = nπ（首个共振峰 ${res.firstRes_eV.toFixed(2)} eV）处达到 T = 100% 全透射！`, immediate);
        }
      } else {
        const c1 = +container.querySelector('#m10-c1').value;
        const c2 = +container.querySelector('#m10-c2').value;
        const t = +container.querySelector('#m10-t').value;
        container.querySelector('#m10-c1-val').textContent = c1.toFixed(1);
        container.querySelector('#m10-c2-val').textContent = c2.toFixed(1);
        container.querySelector('#m10-t-val').textContent = t.toFixed(1) + ' fs';
        const isZero = (c1 === 0 && c2 === 0);
        const res = K.wellSuperposition(c1, c2, 0, 1.0, t);
        const toX = x => padL + x * pw;
        const toY = p => padT + ph - (p / 4.2) * ph;
        ctx.strokeStyle = pal.border; ctx.beginPath();
        ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph); ctx.lineTo(padL + pw, padT + ph); ctx.stroke();
        if (!isZero && !res.isZeroState) {
          ctx.fillStyle = pal.plotFillPrimary; ctx.beginPath();
          ctx.moveTo(toX(0), toY(0));
          res.xs.forEach((x, i) => ctx.lineTo(toX(x), toY(res.prob[i])));
          ctx.lineTo(toX(1), toY(0)); ctx.closePath(); ctx.fill();
          ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.5; ctx.beginPath();
          res.xs.forEach((x, i) => { if (i === 0) ctx.moveTo(toX(x), toY(res.prob[i])); else ctx.lineTo(toX(x), toY(res.prob[i])); });
          ctx.stroke();
          ctx.strokeStyle = pal.plotOrange; ctx.setLineDash([5, 3]); ctx.lineWidth = 2.0;
          ctx.beginPath(); ctx.moveTo(toX(res.meanX_nm), padT); ctx.lineTo(toX(res.meanX_nm), padT + ph); ctx.stroke(); ctx.setLineDash([]);
        }
        ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
        ctx.fillText('1.0 nm 无限深势阱概率密度 |Ψ(x,t)|² (nm⁻¹) 与期望位置 ⟨x⟩(t)（橙虚线）', padL + 6, 18, pw - 8);
        container.querySelector('#lab-readouts').innerHTML = `
          <div class="readout-box"><div class="readout-k">基态 / 激发态能级</div><div class="readout-v">${res.energies.E1.toFixed(3)} / ${res.energies.E2.toFixed(3)} eV</div></div>
          <div class="readout-box"><div class="readout-k">拍频振荡周期 T₂₁</div><div class="readout-v">${res.energies.T21_fs.toFixed(3)} fs</div></div>
          <div class="readout-box"><div class="readout-k">当前期望位置 ⟨x⟩</div><div class="readout-v">${(isZero || isNaN(res.meanX_nm)) ? '未定义 (零矢量)' : res.meanX_nm.toFixed(4) + ' nm'}</div></div>
          <div class="readout-box"><div class="readout-k">态性质</div><div class="readout-v" style="font-size:12px;">${isZero ? '非物理零矢量 (‖Ψ‖ = 0)' : ((c1 > 0 && c2 > 0) ? '非定态（概率密度振荡）' : '纯能量本征态（定态）')}</div></div>`;
        if (isZero || res.isZeroState) {
          ctrl.setFeedback('feedback-banner warn',
            '系数 c₁ = c₂ = 0 对应希尔伯特空间零矢量（‖Ψ‖ = 0），不可归一化为物理量子态；请至少将 c₁ 或 c₂ 调为非零值。', immediate);
        } else {
          ctrl.setFeedback('feedback-banner ok',
            (c1 > 0 && c2 > 0)
              ? `非零叠加态（c₁ = ${c1.toFixed(1)}, c₂ = ${c2.toFixed(1)}）的交叉干涉项以角频率 (E₂−E₁)/ħ 往返振荡，拖动时间 t 可观察波包以 ${res.energies.T21_fs.toFixed(3)} fs 为周期在阱内左右晃动！`
              : '单一能量本征态的时间相位 exp(−iEₙt/ħ) 在取模平方 |Ψ|² 时完全消去，概率分布静止不动。', immediate);
        }
      }
    };
    ctrl = enhanceLabControls(container, draw);
    container.querySelectorAll('[data-qm]').forEach(btn => btn.addEventListener('click', () => {
      mode = btn.dataset.qm;
      container.querySelectorAll('[data-qm]').forEach(b => {
        const sel = b === btn;
        b.classList.toggle('selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      container.querySelector('#m10-barrier-ctrls').style.display = mode === 'barrier' ? '' : 'none';
      container.querySelector('#m10-well-ctrls').style.display = mode === 'well' ? '' : 'none';
      draw(true);
    }));
    draw(true); return () => draw(true);
  }

  /* ==================== M11: PENDULUM MODEL MISMATCH & CORRELATED GUM ==================== */
  if (modId === 'M11') {
    container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
      <div class="lab-controls">
        <div style="font-size:13px;font-weight:600;">单摆大角模型失配 & 相关不确定度传播</div>
        ${sliderHtml('m11-th', '释放摆角 θ₀ (°)', 2, 60, 1, 30, '°')}
        ${sliderHtml('m11-ul', '摆长不确定度 u_L (mm)', 0.2, 5.0, 0.2, 1.0, ' mm')}
        ${sliderHtml('m11-ut', '周期不确定度 u_T (ms)', 0.2, 5.0, 0.2, 1.0, ' ms')}
        ${sliderHtml('m11-rho', '摆长-周期相关系数 ρ(L, T)', -0.95, 0.95, 0.05, 0.0)}
        <div style="font-size:12px;color:var(--color-text-muted);">设标准摆长 L = 1.000 m，在精确 GUM 操作点 (L, T_exact) 处计算 g_naive 及其合成不确定度 u_c(g_naive)。</div>
      </div>
      <div class="lab-canvas-wrap">
        <canvas id="lab-canvas" role="img" aria-label="M11 单摆小角公式反演 g 的系统偏差随释放角增长曲线" aria-describedby="lab-readouts"></canvas>
        <div class="readout-grid" id="lab-readouts"></div>
        <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
      </div>
    </div></div>`;
    let ctrl;
    const draw = (immediate = true) => {
      const th = +container.querySelector('#m11-th').value;
      const uL = +container.querySelector('#m11-ul').value;
      const uT = +container.querySelector('#m11-ut').value;
      const rho = +container.querySelector('#m11-rho').value;
      container.querySelector('#m11-th-val').textContent = th + '°';
      container.querySelector('#m11-ul-val').textContent = uL.toFixed(1) + ' mm';
      container.querySelector('#m11-ut-val').textContent = uT.toFixed(1) + ' ms';
      container.querySelector('#m11-rho-val').textContent = rho.toFixed(2);
      const res = K.pendulumMismatchAndCov(th, 1.0, uL, uT, rho);
      const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
      const padL = 50, padR = 18, padT = 26, padB = 30, pw = w - padL - padR, ph = h - padT - padB;
      const toX = deg => padL + (deg / 60) * pw;
      const toY = pct => padT + ph - (Math.abs(pct) / 14) * ph;
      ctx.strokeStyle = pal.border; ctx.beginPath();
      ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph); ctx.lineTo(padL + pw, padT + ph); ctx.stroke();
      ctx.strokeStyle = pal.plotOrange; ctx.lineWidth = 2.6; ctx.beginPath();
      for (let d = 1; d <= 60; d++) {
        const b = Math.abs(K.pendulumMismatchAndCov(d, 1.0, uL, uT, rho).biasPct);
        if (d === 1) ctx.moveTo(toX(d), toY(b)); else ctx.lineTo(toX(d), toY(b));
      }
      ctx.stroke();
      ctx.strokeStyle = pal.muted; ctx.setLineDash([5, 3]); ctx.lineWidth = 1.5; ctx.beginPath();
      ctx.moveTo(padL, toY(1)); ctx.lineTo(padL + pw, toY(1)); ctx.stroke(); ctx.setLineDash([]);
      drawMarker(ctx, toX(th), toY(Math.abs(res.biasPct)), 'diamond', 6, pal.plotBlue, pal.bg);
      ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
      ctx.fillText('小角公式反演 g 的系统偏差幅值 |Δg/g| (%) 随摆角 θ₀ 增长（虚线为 1% 警戒线）', padL + 6, 18, pw - 8);
      container.querySelector('#lab-readouts').innerHTML = `
        <div class="readout-box"><div class="readout-k">精确周期比 (2/π)K(m)</div><div class="readout-v">${res.ratioExact.toFixed(6)}</div></div>
        <div class="readout-box"><div class="readout-k">朴素公式系统偏差</div><div class="readout-v">${res.biasPct.toFixed(3)}%</div></div>
        <div class="readout-box"><div class="readout-k">无相关假设 u_c(g_naive)</div><div class="readout-v">${res.ucUncorr.toFixed(4)} m/s²</div></div>
        <div class="readout-box"><div class="readout-k">计入 ρ=${rho.toFixed(2)} 后 u_c(g_naive)</div><div class="readout-v">${res.ucCorr.toFixed(4)} m/s²</div></div>`;
      const ratioSig = Math.abs(res.gNaive - CODATA.gn) / Math.max(res.ucCorr, 1e-9);
      ctrl.setFeedback(ratioSig > 2 ? 'feedback-banner err' : 'feedback-banner ok',
        `在 θ₀=${th}° 时，模型失配导致 g_naive = ${res.gNaive.toFixed(4)} m/s²（系统偏差 ${Math.abs(res.gNaive - CODATA.gn).toFixed(4)} m/s²，约 ${ratioSig.toFixed(1)}σ），单纯增加重复次数无法消除！协方差项 −4ρ(u_L/L)(u_T/T) 在 ρ=${rho.toFixed(2)} 时使不确定度相对独立假设变化 ${(((res.ucCorr / Math.max(res.ucUncorr, 1e-12)) - 1) * 100).toFixed(1)}%。`, immediate);
    };
    ctrl = enhanceLabControls(container, draw);
    draw(true); return () => draw(true);
  }

  /* ==================== M12: OSCILLATOR CHAIN CONTINUUM LIMIT & RAYLEIGH-RITZ ==================== */
  container.innerHTML = `<div class="lab-shell"><div class="lab-grid">
    <div class="lab-controls">
      <div style="font-size:13px;font-weight:600;">跨学科大统一：离散振子链 → 连续波动/量子势阱 & 变分原理</div>
      ${sliderHtml('m12-n', '耦合质点数 N', 2, 24, 1, 6)}
      ${sliderHtml('m12-k', '简正模式序号 k', 1, 6, 1, 2)}
      <hr style="border:none;border-top:1px solid var(--color-border);margin:4px 0;">
      <div style="font-size:12.5px;font-weight:600;">瑞利-里兹变分试探函数 [x(1−x)]^α</div>
      ${sliderHtml('m12-a', '变分指数 α (> 0.5)', 0.6, 3.0, 0.02, 1.0)}
      <div style="font-size:12px;color:var(--color-text-muted);">拖动 α 逼近理论最优值 α* = ½ + √6/4 ≈ 1.1124，验证 E_trial/E₁ 永远 ≥ 1 且最低仅高出 +0.30%！</div>
    </div>
    <div class="lab-canvas-wrap">
      <canvas id="lab-canvas" role="img" aria-label="M12 离散耦合振子简正模与连续驻波本征态同构对比图" aria-describedby="lab-readouts"></canvas>
      <div class="readout-grid" id="lab-readouts"></div>
      <div class="feedback-banner" id="lab-feedback" aria-live="polite"></div>
    </div>
  </div></div>`;
  let ctrl;
  const draw = (immediate = true) => {
    const N = +container.querySelector('#m12-n').value;
    const kEl = container.querySelector('#m12-k');
    kEl.max = String(Math.min(N, 8));
    if (+kEl.value > N) kEl.value = N;
    const k = +kEl.value;
    const alpha = +container.querySelector('#m12-a').value;
    container.querySelector('#m12-n-val').textContent = N;
    container.querySelector('#m12-k-val').textContent = k;
    container.querySelector('#m12-a-val').textContent = alpha.toFixed(2);
    const ch = K.oscillatorChainModes(N, k);
    const vr = K.variationalBox(alpha);
    const { ctx, w, h, pal } = prepCanvas(container.querySelector('#lab-canvas'));
    const padL = 42, padR = 18, padT = 26, padB = 28, pw = w - padL - padR, ph = h - padT - padB;
    const toX = u => padL + u * pw;
    const toY = v => padT + ((1.25 - v) / 2.5) * ph;
    ctx.strokeStyle = pal.border; ctx.beginPath();
    ctx.moveTo(padL, toY(0)); ctx.lineTo(padL + pw, toY(0)); ctx.stroke();
    ctx.strokeStyle = pal.plotOrange; ctx.setLineDash([5, 3]); ctx.lineWidth = 1.9; ctx.beginPath();
    ch.contAmp.forEach(([u, v], i) => { if (i === 0) ctx.moveTo(toX(u), toY(v)); else ctx.lineTo(toX(u), toY(v)); });
    ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = pal.plotBlue; ctx.lineWidth = 2.2; ctx.beginPath();
    ch.xs.forEach((u, i) => { if (i === 0) ctx.moveTo(toX(u), toY(ch.discreteAmp[i])); else ctx.lineTo(toX(u), toY(ch.discreteAmp[i])); });
    ctx.stroke();
    ch.xs.forEach((u, i) => {
      const col = (i === 0 || i === N + 1) ? pal.muted : pal.plotBlue;
      drawMarker(ctx, toX(u), toY(ch.discreteAmp[i]), 'circle', 5, col, pal.bg);
    });
    ctx.fillStyle = pal.text; ctx.font = SYS_FONT;
    ctx.fillText(`离散 ${N} 质点第 ${k} 简正模（蓝圆点）与连续驻波/量子势阱本征态 sin(${k}πx)（橙虚线）严格同构`, padL + 6, 18, pw - 8);
    container.querySelector('#lab-readouts').innerHTML = `
      <div class="readout-box"><div class="readout-k">离散标度频 (N+1)ω_k</div><div class="readout-v">${ch.scaledOmega.toFixed(4)}</div></div>
      <div class="readout-box"><div class="readout-k">连续极限 kπ / 偏差</div><div class="readout-v">${ch.continuumOmega.toFixed(4)} (${ch.relErrPct.toFixed(2)}%)</div></div>
      <div class="readout-box"><div class="readout-k">变分能量比 E_trial/E₁</div><div class="readout-v">${vr.ratio.toFixed(6)}</div></div>
      <div class="readout-box"><div class="readout-k">相对基态真值超额</div><div class="readout-v">+${vr.excessPct.toFixed(3)}%</div></div>`;
    ctrl.setFeedback('feedback-banner ok',
      `同一本征结构贯穿线性代数(对称三对角阵)、经典力学(耦合振子)、傅里叶(正弦基)与量子力学(无限深势阱)；变分原理保证任意试探态满足 E_trial ≥ E₁（α=1 时精确为 10/π² ≈ 1.013212，α*≈1.1124 时达最优 +0.298%）。`, immediate);
  };
  const nEl = container.querySelector('#m12-n');
  const kElInit = container.querySelector('#m12-k');
  if (nEl && kElInit) {
    nEl.addEventListener('input', () => {
      kElInit.max = String(Math.min(+nEl.value, 8));
    });
  }
  ctrl = enhanceLabControls(container, draw);
  draw(true); return () => draw(true);
}
