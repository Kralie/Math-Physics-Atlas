/* SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0 */
/* ============================================================================
 * Math-Physics Atlas
 * Module 2: Accessible Offline SPA Controller
 * - Zero network, localStorage key: mpa_oss_state_v1 (with graceful fallback)
 * - Dual Reading Depth Mode: public (直觉导读) vs graduate (完整推导)
 * - Built-in Primers (PR01-PR04) + 12 Core Modules (M01-M12) + 5 Paths (P0-P4)
 * - Keyboard & Screen-Reader Accessible 48-Node SVG Knowledge Graph
 * - Zero-Dead-End Offline Markdown Chapter Reader Modal Drawer
 * - URL Hash Routing, Bookmarks, Multi-Token Search & Offline Export/Backup
 * ============================================================================ */

const STORAGE_KEY = 'mpa_oss_state_v1';
const FORBIDDEN_KEYS = new Set(['__proto__', 'constructor', 'prototype']);
let storageUnavailable = false;
let storageNoticeDismissed = false;

function getAppVersion() {
  if (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.buildVersion) {
    return String(ATLAS_DATA.buildVersion);
  }
  return 'v1.0.0-rc.4';
}

function loadState() {
  const defaults = {
    checkedSteps: {},
    quizAnswers: {},
    bookmarks: [],
    theme: 'auto',
    readingMode: 'public'
  };
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === 'object') {
        if (parsed.checkedSteps && typeof parsed.checkedSteps === 'object') {
          Object.keys(parsed.checkedSteps).forEach(k => {
            if (!FORBIDDEN_KEYS.has(k) && typeof parsed.checkedSteps[k] === 'boolean') {
              defaults.checkedSteps[k] = parsed.checkedSteps[k];
            }
          });
        }
        if (parsed.quizAnswers && typeof parsed.quizAnswers === 'object') {
          Object.keys(parsed.quizAnswers).forEach(k => {
            const v = parsed.quizAnswers[k];
            if (!FORBIDDEN_KEYS.has(k) && Number.isInteger(v) && v >= 0 && v <= 3) {
              defaults.quizAnswers[k] = v;
            }
          });
        }
        if (Array.isArray(parsed.bookmarks)) {
          const seen = new Set();
          parsed.bookmarks.forEach(item => {
            if (typeof item === 'string' && item.trim() && !FORBIDDEN_KEYS.has(item) && !seen.has(item)) {
              seen.add(item);
              defaults.bookmarks.push(item.trim());
            }
          });
        }
        if (parsed.theme === 'light' || parsed.theme === 'dark' || parsed.theme === 'auto') {
          defaults.theme = parsed.theme;
        }
        if (parsed.readingMode === 'public' || parsed.readingMode === 'graduate') {
          defaults.readingMode = parsed.readingMode;
        }
      }
    }
  } catch (e) {
    storageUnavailable = true;
  }
  return defaults;
}

function renderStorageNotice() {
  const host = document.getElementById('storage-notice-host');
  if (!host) return;
  if (!storageUnavailable || storageNoticeDismissed) {
    host.innerHTML = '';
    return;
  }
  host.innerHTML = `<div class="storage-banner" role="status" aria-live="polite">
    <div><strong>本地存储当前受限（如无痕模式或禁用 localStorage）：</strong>本次会话的打卡、书签与答题进度仅保存在内存中，关闭页面前请使用「备份进度 (JSON)」导出保存。</div>
    <button type="button" class="btn-outlined btn-sm" id="btn-dismiss-storage-notice">知道了</button>
  </div>`;
  const dismissBtn = document.getElementById('btn-dismiss-storage-notice');
  if (dismissBtn) {
    dismissBtn.addEventListener('click', () => {
      storageNoticeDismissed = true;
      renderStorageNotice();
    });
  }
}

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(APP_STATE));
  } catch (e) {
    if (!storageUnavailable) {
      storageUnavailable = true;
      renderStorageNotice();
    }
  }
}

const APP_STATE = loadState();

const DOMAIN_META = {
  primer:      { label: '前导热身',      badge: 'badge-primer',      colorVar: '--dom-primer',      row: 0 },
  math:        { label: '数学基础',      badge: 'badge-math',        colorVar: '--dom-math',        row: 1 },
  physics:     { label: '经典与量子物理', badge: 'badge-physics',     colorVar: '--dom-physics',     row: 2 },
  measurement: { label: '科学测量进阶',  badge: 'badge-measurement', colorVar: '--dom-measurement', row: 3 },
  bridge:      { label: '跨学科大统一',  badge: 'badge-bridge',      colorVar: '--dom-bridge',      row: 4 }
};

function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function cssEscape(s) {
  if (typeof CSS !== 'undefined' && typeof CSS.escape === 'function') {
    return CSS.escape(String(s));
  }
  return String(s).replace(/["\\]/g, '\\$&');
}

/**
 * XSS-safe mathematical superscript/subscript formatter.
 * Always HTML-escapes the raw string first, then formats brace/parenthesized
 * math scripts and unambiguous single-symbol math subscripts without mangling
 * file paths, URLs, or snake_case identifiers.
 */
function replaceBalancedMathScript(str, marker, tag) {
  let out = '';
  let i = 0;
  const n = str.length;
  const openSeq = marker + '{';
  while (i < n) {
    if (str.startsWith(openSeq, i)) {
      let depth = 1;
      let j = i + 2;
      while (j < n && depth > 0) {
        if (str[j] === '{') depth++;
        else if (str[j] === '}') depth--;
        j++;
      }
      if (depth === 0) {
        const inner = str.slice(i + 2, j - 1);
        const formattedInner = replaceBalancedMathScript(
          replaceBalancedMathScript(inner, '_', 'sub'),
          '^',
          'sup'
        );
        out += `<${tag}>${formattedInner}</${tag}>`;
        i = j;
        continue;
      }
    }
    out += str[i];
    i++;
  }
  return out;
}

function unwrapLatexCommand(str, cmdRegex, mapper) {
  let out = str;
  for (let pass = 0; pass < 4; pass++) {
    let changed = false;
    out = out.replace(cmdRegex, (...args) => {
      changed = true;
      return mapper(...args);
    });
    if (!changed) break;
  }
  return out;
}

function formatMathHtml(str) {
  let out = esc(str);
  // 0) Clean common LaTeX formatting macros & operators inside math text
  out = out.replace(/\\(?:left|right)\b/g, '');
  out = out.replace(/\\(?:,|;|!|quad|qquad)\b/g, ' ');
  out = unwrapLatexCommand(
    out,
    /\\(?:text|mathrm|textrm|mathbf|boldsymbol|operatorname|mathcal|mathbb|hat|bar|vec|tilde)\{([^{}]+)\}/g,
    (_m, inner) => inner
  );
  out = unwrapLatexCommand(out, /\\sqrt\{([^{}]+)\}/g, (_m, inner) => `√(${inner})`);
  out = unwrapLatexCommand(out, /\\frac\{([^{}]+)\}\{([^{}]+)\}/g, (_m, num, den) => `(${num})/(${den})`);
  const symMap = {
    times: '×', cdot: '·', le: '≤', leq: '≤', ge: '≥', geq: '≥',
    neq: '≠', ne: '≠', approx: '≈', pm: '±', mp: '∓', infty: '∞',
    to: '→', rightarrow: '→', Rightarrow: '⇒', iff: '⇔', Leftrightarrow: '⇔',
    partial: '∂', nabla: '∇', sum: '∑', int: '∫', prod: '∏', propto: '∝',
    sim: '∼', equiv: '≡', in: '∈', notin: '∉', subset: '⊂', forall: '∀', exists: '∃',
    hbar: 'ℏ', ell: 'ℓ', alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ',
    epsilon: 'ε', varepsilon: 'ε', zeta: 'ζ', eta: 'η', theta: 'θ',
    kappa: 'κ', lambda: 'λ', mu: 'μ', nu: 'ν', xi: 'ξ', pi: 'π', rho: 'ρ',
    sigma: 'σ', tau: 'τ', phi: 'φ', varphi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω',
    Gamma: 'Γ', Delta: 'Δ', Theta: 'Θ', Lambda: 'Λ', Xi: 'Ξ', Pi: 'Π',
    Sigma: 'Σ', Phi: 'Φ', Psi: 'Ψ', Omega: 'Ω'
  };
  out = out.replace(/\\([A-Za-z]+)\b/g, (m, name) => (Object.prototype.hasOwnProperty.call(symMap, name) ? symMap[name] : m));
  // 1) Balanced braced subscripts & superscripts: _{...}, ^{...}
  out = replaceBalancedMathScript(out, '_', 'sub');
  out = replaceBalancedMathScript(out, '^', 'sup');
  // 2) Integral bounds like ∫₀^(2π) or ∫_0^(2π)
  out = out.replace(/∫₀\^\(([^)]+)\)/g, '∫<sub>0</sub><sup>$1</sup>');
  out = out.replace(/∫_0\^\(([^)]+)\)/g, '∫<sub>0</sub><sup>$1</sup>');
  // 3) Parenthesized exponents: 10^(-6), ε_mach^(1/3), (x)^(n)
  out = out.replace(/(\d+)\^\(([^)]+)\)/g, '$1<sup>$2</sup>');
  out = out.replace(/([A-Za-zα-ωΑ-ΩεωθσλΔΠ√∫)\]])\^\(([^)]+)\)/g, '$1<sup>$2</sup>');
  // 4) Compact exponents after digit, symbol, or closing delimiter: 10^-6, (1 − α)^m, x^2, h^2
  out = out.replace(/([0-9A-Za-zα-ωΑ-ΩεωθσλΔΠ√∫)\]])\^([−\-+]?[0-9a-zA-Z]+)/g, '$1<sup>$2</sup>');
  // 5) Unambiguous single-symbol math subscripts (avoids snake_case like tool_for or filenames)
  out = out.replace(
    /(^|[^A-Za-z0-9_/-])([A-Za-zα-ωΑ-ΩεωθσλΔΠ])_([0-9]+|max|min|sig|Nyq|alias|mach|cen|fwd|opt|eff|orb|naive|ref|crit|rms|eq|tot|th|in|out|d|s|c|p|v|x|y|z|n|m|k|i|j|V|R|E|M|L|T|B|F)(?![A-Za-z0-9_/-])/g,
    '$1$2<sub>$3</sub>'
  );
  return out;
}

function matchesTokens(haystack, rawQuery) {
  const q = String(rawQuery || '').trim().toLowerCase();
  if (!q) return true;
  const tokens = q.split(/\s+/).filter(Boolean);
  if (!tokens.length) return true;
  const hay = String(haystack || '').toLowerCase();
  return tokens.every(tok => hay.includes(tok));
}

function isHttpOrigin() {
  return typeof window !== 'undefined' && window.location &&
    (window.location.protocol === 'http:' || window.location.protocol === 'https:');
}

function normalizeDocPath(rawPath) {
  return String(rawPath || '').replace(/^\.?\//, '').trim();
}

function buildRawDocHref(norm) {
  const encoded = norm.split('/').map(seg => encodeURIComponent(seg)).join('/');
  const pathname = (typeof window !== 'undefined' && window.location && window.location.pathname) || '/';
  return /\/dist\/(?:index\.html)?$/i.test(pathname) ? '../' + encoded : encoded;
}

function lookupChapterEntry(docPath) {
  const norm = normalizeDocPath(docPath);
  if (!norm) return null;
  const map = (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.textbookChapters) || {};
  if (map[norm]) return { path: norm, ...map[norm] };
  const keys = Object.keys(map);
  const foundKey = keys.find(k => normalizeDocPath(k) === norm);
  return foundKey ? { path: foundKey, ...map[foundKey] } : null;
}

function renderChapterActions(docPath, compact = false) {
  const norm = normalizeDocPath(docPath);
  if (!norm) return '';
  const hasEmbedded = !!lookupChapterEntry(norm);
  const rawHref = buildRawDocHref(norm);
  const readBtn = hasEmbedded
    ? `<button type="button" class="btn-tonal btn-sm" data-open-chapter="${esc(norm)}">离线阅读本章</button>`
    : '';
  const rawLink = isHttpOrigin()
    ? `<a class="btn-outlined btn-sm" href="${esc(rawHref)}" target="_blank" rel="noopener noreferrer">原始 Markdown ↗</a>`
    : '';
  if (compact) {
    return `<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">${readBtn}${rawLink}</div>`;
  }
  return `<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:6px;">
    ${readBtn}${rawLink}
    <code class="path-code">${esc(norm)}</code>
  </div>`;
}

let toastTimer = null;
function showToast(message, tone = 'ok') {
  const el = document.getElementById('atlas-toast');
  if (!el) return;
  el.textContent = message;
  el.className = 'atlas-toast visible ' + (tone === 'err' ? 'err' : 'ok');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.classList.remove('visible');
  }, 4200);
}

/* ---------------- BUILT-IN FALLBACK METADATA FOR PRIMERS & TEXTBOOK INDEX ---------------- */
const FALLBACK_PRIMERS = [
  {
    id: 'PR01',
    title: '量纲分析、尺度律与浮点灾难性抵消',
    enTitle: 'Dimensional Analysis, Scaling Laws & Catastrophic Cancellation',
    domain: 'primer',
    tier: 'L0',
    readMinutes: 10,
    publicHook: '为什么只看单位就能猜出单摆周期与摆长平方根成正比？又为什么计算机算 1 − cos(10⁻⁸) 会直接给出错误的 0？',
    intuition: '量纲齐次性与无量纲群（Buckingham Π）在解方程之前就锁定了物理标度律；而在双精度计算中，两个相近大数相减会瞬间抹掉十余位有效数字，必须用代数恒等变形规避。',
    coreEquations: [
      { label: '单摆无量纲群', expr: 'Π = T · √(g / L) = 2π  ⇒  T = 2π√(L / g)', meaning: '摆锤质量因量纲独立自动消去，周期只由 L/g 的平方根决定。' },
      { label: '三角恒等防抵消改写', expr: '1 − cos(x) = 2 sin²(x / 2)', meaning: '避免 x ≪ 1 时 cos(x) ≈ 1 导致的双精度有效数字灾难性丢失。' }
    ],
    derivationSteps: [
      '列出控制变量 (T, L, m, g) 的量纲矩阵 [T], [L], [M]，发现质量 M 仅出现一次，故周期必与质量无关。',
      '令 T ∝ Lᵃ gᵇ 解得 a = 1/2, b = −1/2，无量纲系数 2π 由小角简谐运动确定。',
      '对 x = 10⁻⁸，cos(x) ≈ 1 − 5×10⁻¹⁷，小于双精度机器精度 ε_mach/2 ≈ 1.11×10⁻¹⁶，故 1 − cos(x) 精确舍入为 0，相对误差 100%；而 2 sin²(x/2) 保持近 16 位精度。'
    ],
    workedExamples: [
      {
        id: 'PR01-E1',
        title: '月球单摆周期与小角浮点误差验算',
        setup: '设 L = 1.0 m，地球 g = 9.80665 m/s²，月球 g_M = 1.62 m/s²；并比较 x = 10⁻⁷ rad 时 1−cos(x) 与 2sin²(x/2)。',
        steps: [
          '地球周期 T_E = 2π√(1/9.80665) ≈ 2.006 s；月球周期 T_M = T_E × √(9.80665/1.62) ≈ 4.937 s（慢约 2.46 倍）。',
          'x = 10⁻⁷ 时真值 ≈ 5.000×10⁻¹⁵；双精度计算 1−cos(10⁻⁷) 产生约 10⁻² 量级相对误差，而 2sin²(5×10⁻⁸) 相对误差 < 10⁻¹⁵。'
        ],
        result: '量纲标度迅速给出跨星球周期比；恒等变形彻底消除小角数值抵消。'
      }
    ],
    applicability: [
      '量纲分析能锁定幂律指数，但无量纲常数（如 2π）和大角非谐修正须依赖动力学方程（见 M11）。',
      'IEEE 754 双精度约有 53 bit 尾数（~15.95 位十进制数字），任何相近数相减都应检查有效数字损失。'
    ],
    pitfalls: [
      { myth: '双精度浮点数有 16 位精度，日常小角公式直接写 1 − cos x 不会出问题。', truth: '当 x ≈ 10⁻⁸ 时，cos x 在双精度下已被舍入为严格的 1.0，导致 1 − cos x 直接返回 0（100% 相对误差）。', counterexample: '在本微实验中拖动 log₁₀(x) 到 −8，橙色曲线相对误差直接触顶 100%。' }
    ],
    connections: { prereqs: ['基础初等函数'], next: ['M01', 'M02', 'M11'] },
    textbookFile: 'textbook/primers/PR01_量纲尺度与数量级思维.md'
  },
  {
    id: 'PR02',
    title: '数值差分 U 型误差与奈奎斯特采样混叠',
    enTitle: 'Finite-Difference U-Curve & Nyquist Aliasing',
    domain: 'primer',
    tier: 'L0',
    readMinutes: 10,
    publicHook: '为什么电影里高速旋转的车轮有时看起来在“倒转”？为什么算导数时把步长 h 缩到 10⁻¹⁴ 反而误差爆炸？',
    intuition: '离散世界有两条不可逾越的硬边界：数值求导受“截断误差 vs 浮点舍入”U 型谷底约束，而离散采样受严格奈奎斯特不等式 f_s > 2 f_max 约束，高频欠采样会不可逆地伪装成低频假信号。',
    coreEquations: [
      { label: '中心差分误差权衡', expr: 'ε_cen(h) ≈ (h²/6)|f‴(x)| + ε_mach |f(x)| / h', meaning: '一般尺度 h* ~ ε_mach^(1/3) ≈ 6.06×10⁻⁶；sin(x) 在 x₀=1 处最优步长 h*_cen ≈ 1.01×10⁻⁵。' },
      { label: '奈奎斯特采样定理', expr: 'f_s > 2 f_max,  f_alias = |f_sig − round(f_sig / f_s)·f_s|', meaning: '高于 f_s/2 的频率将折叠进基带 [0, f_s/2] 产生混叠假频率；临界 f_s = 2 f_sig 时正弦波可能全落零点。' }
    ],
    derivationSteps: [
      '由泰勒展开 sin(x±h) 得前向差分截断误差 O(h)，中心差分对称抵消偶次项得 O(h²)。',
      '计入函数值浮点舍入 ε_mach，除 h 产生 O(ε_mach / h) 误差，对 h 求导令其为零即得最优步长谷底。',
      '由于 cos(2π(f_sig − k f_s)·n/f_s) ≡ cos(2π f_sig·n/f_s) 对所有整数样本 n 严格相等，采样后无法区分真频与折叠频。'
    ],
    workedExamples: [
      {
        id: 'PR02-E1',
        title: '10 Hz 采样 7 Hz 正弦波的混叠折叠',
        setup: '真实信号 f_sig = 7 Hz，采样率 f_s = 10 Hz（奈奎斯特上限 5 Hz）。',
        steps: [
          '计算最近折叠整数 k = round(7 / 10) = 1。',
          '表观混叠频率 f_alias = |7 − 1×10| = 3 Hz。'
        ],
        result: '所有 10 Hz 离散采样点精确落在 3 Hz 假正弦波上，必须采样前加硬件抗混叠低通滤波。'
      }
    ],
    applicability: [
      '奈奎斯特判据适用于带限连续信号，严格不等式 f_s > 2 f_max 不可放宽为等号；采样前抗混叠滤波无法由事后数字滤波替代。',
      '需要超高精度导数且解析式已知时，应优先使用自动微分（AD）或复步长差分而非极小实步长。'
    ],
    pitfalls: [
      { myth: '只要数值差分步长 h 越接近 0，求导结果就越精确。', truth: '在有限精度浮点下，h 小于最优谷底后分子发生相近数抵消，误差按 1/h 急剧发散。', counterexample: '对 sin(x) 在 x=1 处取 h=10⁻¹⁴，中心差分误差退化至 ~10⁻²。' }
    ],
    connections: { prereqs: ['PR01'], next: ['M06', 'M07'] },
    textbookFile: 'textbook/primers/PR02_数值误差与离散采样入门.md'
  },
  {
    id: 'PR03',
    title: 'GUM 基础误差传播与 SD / SEM / 95% CI 辨析',
    enTitle: 'GUM Uncertainty Propagation & SD vs SEM vs 95% CI',
    domain: 'primer',
    tier: 'L0',
    readMinutes: 10,
    publicHook: '论文图里一根误差棒到底代表样本离散度还是均值精度？多测 100 次能把仪器校准偏差消灭吗？',
    intuition: '独立输入的不确定度按灵敏度平方加权求和（GUM）；SD 刻画个体数据的自然离散（不随样本量缩小），SEM 与 95% CI 刻画样本均值估计精度（按 1/√N 收缩）。',
    coreEquations: [
      { label: '功率 P = V²/R 独立合成不确定度', expr: 'u_c(P)/P = √[ (2 u_V / V)² + (u_R / R)² ]', meaning: '二次方指数使电压相对不确定度的方差权重放大为 4 倍。' },
      { label: 'SD、SEM 与 95% CI', expr: 'SEM = SD / √N,  CI_{95} = x̄ ± t_{0.975, N−1} · SEM', meaning: '三者物理含义截然不同，绘图必须显式标注类型与样本量 N。' }
    ],
    derivationSteps: [
      '对 P = V²/R 求偏导得灵敏度系数 c_V = 2V/R、c_R = −V²/R²。',
      '在独立输入假设下合成方差 u_c²(P) = (c_V u_V)² + (c_R u_R)²，两边除以 P² 得相对形式。',
      '由独立同分布样本均值方差 Var(x̄) = σ²/N 导出 SEM = SD/√N，并结合 Student-t 分位数构造 95% 置信区间。'
    ],
    workedExamples: [
      {
        id: 'PR03-E1',
        title: 'V = 12.0 ± 0.12 V、R = 100 ± 1 Ω 的功率误差预算',
        setup: '两者相对不确定度均为 1.0%，求功率 P 及各输入方差占比。',
        steps: [
          '名义功率 P = 144 / 100 = 1.440 W。',
          '相对合成不确定度 u_c/P = √(4×1%² + 1%²) = √5 % ≈ 2.236%，即 u_c(P) ≈ 0.0322 W。',
          '电压项占总方差 4/5 = 80%，电阻项仅占 20%。'
        ],
        result: 'P = 1.440 ± 0.064 W (k=2, ~95%)；改进电压表精度收益远高于换更贵电阻。'
      }
    ],
    applicability: [
      '本独立合成公式假设输入量不相关（ρ = 0）；当存在共同校准源或模型失配时，必须进入 M11 计入协方差项。',
      'Student-t 置信区间假定抽样独立且误差近似正态（大样本依赖有限方差下的 CLT）。'
    ],
    pitfalls: [
      { myth: '为了图表看起来“更漂亮”，把 SD 误差棒偷偷换成 SEM 误差棒且不说明。', truth: 'SEM 随 √N 人为缩小，不标注类型会严重误导读者低估数据本身的自然波动。', counterexample: 'N=100 时 SEM 仅为 SD 的 1/10，即使两组数据高度重叠，SEM 棒也可能毫无交集。' }
    ],
    connections: { prereqs: ['PR01'], next: ['M05', 'M11'] },
    textbookFile: 'textbook/primers/PR03_测量不确定度与诚实图表入门.md'
  },
  {
    id: 'PR04',
    title: '多重检验假阳性膨胀与贝叶斯阳性预测值',
    enTitle: 'Multiple Testing Inflation & Bayesian PPV',
    domain: 'primer',
    tier: 'L0',
    readMinutes: 10,
    publicHook: '如果同时检验 20 种毫无效果的假设，哪怕全部是纯噪音，出现至少一个“p < 0.05 显著结果”的概率竟然高达 64%！',
    intuition: 'p 值是在“原假设为真”条件下看到极端数据的概率，而不是“原假设为真的概率”；在低先验探索与多重检验中，忽略基础率与校正会导致大量假阳性发现。',
    coreEquations: [
      { label: '族误率膨胀（FWER）', expr: 'P(至少 1 次假阳性 | 全 H₀) = 1 − (1 − α)^m', meaning: 'α=0.05 下做 m=20 次独立检验，假阳性风险飙升至 64.2%。' },
      { label: '阳性预测值（PPV）与假阳性报告概率（FPRP）', expr: 'PPV = [π(1−β)] / [π(1−β) + (1−π)α],  FPRP = 1 − PPV', meaning: '显著结果的真实可靠性强烈依赖真效应先验 π = P(H₁) 与统计功效 1−β。' }
    ],
    derivationSteps: [
      '在全部 m 个独立原假设均为真时，全部不犯第一类错误的概率为 (1−α)^m，其补集即 FWER。',
      'Bonferroni 校正令单次阈值 α′ = α/m，由 Boole 不等式保证 FWER ≤ m·(α/m) = α。',
      '由贝叶斯公式计算显著事件中真阳性的占比 PPV，可见当先验 π 很低时，即使 p < 0.05，假阳性报告概率 FPRP = 1−PPV 仍可能过半。'
    ],
    workedExamples: [
      {
        id: 'PR04-E1',
        title: '探索性筛查（π=10%, Power=80%, α=0.05）的 PPV',
        setup: '候选假设中仅 10% 为真效应，单次检验 α=0.05、功效 80%。',
        steps: [
          '真阳性率 = 0.10 × 0.80 = 0.080；假阳性率 = 0.90 × 0.05 = 0.045。',
          'PPV = 0.080 / (0.080 + 0.045) = 64.0%，即假阳性报告概率 FPRP = 36.0%。'
        ],
        result: '探索研究必须预注册、做多重检验校正并在独立样本中复现。'
      }
    ],
    applicability: [
      'FWER = 1−(1−α)^m 假定 m 次检验相互独立；检验相关时可用 Holm-Bonferroni 或 Benjamini-Hochberg (FDR) 控制。',
      'PPV / FPRP 属于固定功效假设下的贝叶斯后验评估，须结合效应量与置信区间综合判断。'
    ],
    pitfalls: [
      { myth: 'p = 0.04 说明这个发现有 96% 的概率是真的。', truth: 'p 值是 P(数据≥极端 | H₀)，绝不等于 P(H₀ | 数据)；在低先验筛查中 p < 0.05 的 FPRP 可超过 35%–80%。', counterexample: '在微实验中将先验设为 5%、α=0.05、功效 80%，此时 PPV 仅 45.7%（过半显著为假！）。' }
    ],
    connections: { prereqs: ['PR03'], next: ['M05', 'M11'] },
    textbookFile: 'textbook/primers/PR04_科学可复现性与统计直觉防坑.md'
  }
];

const FALLBACK_TEXTBOOK_FILES = [
  { ch: '00', title: '前言与全书符号、SI 单位及阅读深度导航约定', path: 'textbook/00_前言与全书符号约定.md', mods: '全局约定' },
  { ch: 'PR01', title: '前导热身 01：量纲、尺度与数量级思维', path: 'textbook/primers/PR01_量纲尺度与数量级思维.md', mods: 'PR01' },
  { ch: 'PR02', title: '前导热身 02：数值误差与离散采样入门', path: 'textbook/primers/PR02_数值误差与离散采样入门.md', mods: 'PR02' },
  { ch: 'PR03', title: '前导热身 03：测量不确定度与诚实图表入门', path: 'textbook/primers/PR03_测量不确定度与诚实图表入门.md', mods: 'PR03' },
  { ch: 'PR04', title: '前导热身 04：科学可复现性与统计直觉防坑', path: 'textbook/primers/PR04_科学可复现性与统计直觉防坑.md', mods: 'PR04' },
  { ch: '01', title: '线性代数：线性变换、谱分解与 SVD', path: 'textbook/01_线性代数_变换谱分解与SVD.md', mods: 'M01' },
  { ch: '02', title: '微积分与矢量分析：局部线性化与三大积分定理', path: 'textbook/02_微积分与矢量分析_局部线性化与三大定理.md', mods: 'M02, M03' },
  { ch: '03', title: '复数与傅里叶数学：相量、留数、频域与不确定性', path: 'textbook/03_复数与傅里叶数学_相量频域与不确定性.md', mods: 'M04, M06' },
  { ch: '04', title: '概率统计与常微分方程：随机收敛与动力系统', path: 'textbook/04_概率统计与常微分方程_随机收敛与动力系统.md', mods: 'M05, M07' },
  { ch: '05', title: '经典力学与热学统计基础', path: 'textbook/05_经典力学与热学统计基础.md', mods: 'M08, M09' },
  { ch: '06', title: '基础量子理论与跨学科大统一同构', path: 'textbook/06_基础量子理论与跨学科同构.md', mods: 'M10, M12' },
  { ch: '07', title: '科学测量思维进阶与前导热身衔接', path: 'textbook/07_科学测量思维进阶.md', mods: 'M11, PR01–PR04' },
  { ch: '08', title: '分层诊断题库与全解解析（全量同步）', path: 'textbook/08_分层题库与全解解析.md', mods: 'Q01–Q44' },
  { ch: '09', title: '原始公开参考来源与延伸阅读指南（许可核验）', path: 'textbook/09_原始公开参考来源与延伸阅读.md', mods: 'R01–R20' }
];

function getPrimers() {
  const dataPrimers = (ATLAS_DATA && ATLAS_DATA.content && Array.isArray(ATLAS_DATA.content.primers) && ATLAS_DATA.content.primers.length)
    ? ATLAS_DATA.content.primers
    : [];
  if (!dataPrimers.length) return FALLBACK_PRIMERS;
  return dataPrimers.map(p => {
    const fb = FALLBACK_PRIMERS.find(x => x.id === p.id) || {};
    const rawEqs = (Array.isArray(p.coreEquations) && p.coreEquations.length)
      ? p.coreEquations
      : ((Array.isArray(p.keyFormulas) && p.keyFormulas.length) ? p.keyFormulas : (fb.coreEquations || []));
    const coreEquations = rawEqs.map(eq => ({
      label: eq.label || eq.name || eq.title || '',
      expr: eq.expr || eq.formula || '',
      meaning: eq.meaning || eq.note || ''
    }));
    const rawExamples = (Array.isArray(p.workedExamples) && p.workedExamples.length)
      ? p.workedExamples
      : (p.workedExample ? [p.workedExample] : (fb.workedExamples || []));
    const workedExamples = rawExamples.map((ex, idx) => ({
      id: ex.id || `${p.id}-E${idx + 1}`,
      title: ex.title || '',
      setup: ex.setup || '',
      steps: Array.isArray(ex.steps) ? ex.steps : (ex.steps ? [String(ex.steps)] : []),
      result: ex.result || ''
    }));
    const rawPitfalls = (Array.isArray(p.pitfalls) && p.pitfalls.length) ? p.pitfalls : (fb.pitfalls || []);
    const pitfalls = rawPitfalls.map(pit => ({
      myth: pit.myth || (pit.title ? pit.title + '：' + (pit.wrong || '') : (pit.wrong || '')),
      truth: pit.truth || pit.fix || '',
      counterexample: pit.counterexample || pit.why || ''
    }));
    const connections = p.connections || (Array.isArray(p.bridgesTo)
      ? { prereqs: (fb.connections && fb.connections.prereqs) || [], next: p.bridgesTo }
      : (fb.connections || { prereqs: [], next: [] }));
    return {
      ...fb,
      ...p,
      enTitle: p.enTitle || p.titleEn || fb.enTitle || '',
      domain: p.domain || 'primer',
      tier: p.tier || fb.tier || 'L0',
      readMinutes: p.readMinutes || fb.readMinutes || 10,
      publicHook: p.publicHook || p.public_hook || fb.publicHook || '',
      intuition: p.intuition || p.summary || p.oneLiner || fb.intuition || '',
      coreEquations,
      derivationSteps: Array.isArray(p.derivationSteps) && p.derivationSteps.length ? p.derivationSteps : (fb.derivationSteps || []),
      workedExamples,
      applicability: Array.isArray(p.applicability) && p.applicability.length ? p.applicability : (fb.applicability || []),
      pitfalls,
      connections,
      textbookFile: p.textbookFile || p.docPath || p.doc_path || fb.textbookFile || ''
    };
  });
}

function getAllStudioItems() {
  const primers = getPrimers();
  const mods = (ATLAS_DATA && ATLAS_DATA.content && Array.isArray(ATLAS_DATA.content.modules)) ? ATLAS_DATA.content.modules : [];
  return [...primers, ...mods];
}

function getTextbookFiles() {
  if (ATLAS_DATA && Array.isArray(ATLAS_DATA.textbookFiles) && ATLAS_DATA.textbookFiles.length) {
    return ATLAS_DATA.textbookFiles;
  }
  return FALLBACK_TEXTBOOK_FILES;
}

/* ---------------- BOOKMARKS ---------------- */
function isBookmarked(id) {
  return Array.isArray(APP_STATE.bookmarks) && APP_STATE.bookmarks.includes(id);
}

function toggleBookmark(id, restoreFocusSelector = null) {
  if (!id || FORBIDDEN_KEYS.has(id)) return;
  if (!Array.isArray(APP_STATE.bookmarks)) APP_STATE.bookmarks = [];
  const idx = APP_STATE.bookmarks.indexOf(id);
  let added = false;
  if (idx >= 0) {
    APP_STATE.bookmarks.splice(idx, 1);
  } else {
    APP_STATE.bookmarks.push(id);
    added = true;
  }
  saveState();
  renderHub();
  if (currentView === 'graph') renderGraphInspector();
  if (currentView === 'modules') renderModuleWorkspace();
  showToast(added ? `已收藏书签：${id}` : `已取消收藏：${id}`);
  if (restoreFocusSelector) {
    const el = document.querySelector(restoreFocusSelector);
    if (el) el.focus();
  }
}
window.toggleBookmark = toggleBookmark;

function openBookmarkedTarget(id) {
  const studio = getAllStudioItems().find(x => x.id === id);
  if (studio) {
    openModule(studio.id, 'lab');
    return;
  }
  const node = (ATLAS_DATA.nodes || []).find(n => n.node_id === id);
  if (node) {
    GRAPH_STATE.selectedNodeId = node.node_id;
    switchView('graph');
    return;
  }
  showToast(`未找到对应书签目标：${id}`, 'err');
}
window.openBookmarkedTarget = openBookmarkedTarget;

/* ---------------- OFFLINE MARKDOWN CHAPTER READER MODAL ---------------- */
let lastChapterTrigger = null;

function resolveRelativeChapterPath(baseDocPath, targetHref) {
  if (!targetHref) return null;
  const cleanTarget = targetHref.split('#')[0].trim();
  if (!cleanTarget || /^(?:https?:|mailto:|data:|javascript:)/i.test(cleanTarget)) return null;
  let decoded = cleanTarget;
  try { decoded = decodeURIComponent(cleanTarget); } catch (e) {}
  if (lookupChapterEntry(decoded)) return normalizeDocPath(decoded);
  const baseParts = normalizeDocPath(baseDocPath).split('/');
  baseParts.pop();
  const relParts = decoded.split('/');
  const stack = [...baseParts];
  for (const part of relParts) {
    if (!part || part === '.') continue;
    if (part === '..') {
      if (stack.length) stack.pop();
    } else {
      stack.push(part);
    }
  }
  const resolved = stack.join('/');
  return lookupChapterEntry(resolved) ? resolved : null;
}

function isLikelyMarkdownHref(href) {
  if (!href) return false;
  if (/^(?:https?:|mailto:|#)/i.test(href)) return true;
  if (href.includes('/')) return true;
  if (/\.(?:md|markdown|py|csv|tsv|json|html|htm|txt|cff|pdf)$/i.test(href)) return true;
  return false;
}

function renderInlineMarkdown(rawText, currentDocPath) {
  const tokens = [];
  const stash = (html) => {
    const idx = tokens.length;
    tokens.push(html);
    return `\u0000TOK${idx}\u0000`;
  };
  const restoreTokens = (str) => {
    let out = str;
    for (let pass = 0; pass < 8 && out.includes('\u0000TOK'); pass++) {
      out = out.replace(/\u0000TOK(\d+)\u0000/g, (_m, idx) => tokens[Number(idx)] ?? '');
    }
    return out;
  };

  let s = String(rawText || '');
  // 1) Inline code spans first (kept literal, XSS-escaped)
  s = s.replace(/`([^`]+)`/g, (_m, code) => stash(`<code>${esc(code)}</code>`));
  // 2) Inline math $...$ protected via lookbehind-free scanner (Safari 15/16 safe; protects conjugate * and intervals)
  s = (() => {
    let out = '';
    let idx = 0;
    const len = s.length;
    while (idx < len) {
      if (s[idx] === '$' && (idx === 0 || s[idx - 1] !== '\\') && s[idx + 1] !== '$' && s[idx + 1] && !/\s/.test(s[idx + 1])) {
        let j = idx + 1;
        while (j < len) {
          if (s[j] === '\\' && j + 1 < len) {
            j += 2;
            continue;
          }
          if (s[j] === '$') break;
          j++;
        }
        if (j < len && s[j] === '$' && j > idx + 1 && !/\s/.test(s[j - 1])) {
          const math = s.slice(idx + 1, j).replace(/\\\$/g, '$');
          out += stash(`<span class="md-inline-math">${formatMathHtml(math)}</span>`);
          idx = j + 1;
          continue;
        }
      }
      out += s[idx];
      idx++;
    }
    return out;
  })();
  // 3) Allowlisted inline <br> line break tags only
  s = s.replace(/<br\s*\/?>/gi, () => stash('<br>'));
  // 4) Inline links [label](href) — only when href is a real URL, embedded chapter, or file path
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (fullMatch, label, href) => {
    const chapterTarget = resolveRelativeChapterPath(currentDocPath, href);
    const renderedLabel = restoreTokens(formatMathHtml(label));
    if (chapterTarget) {
      return stash(`<button type="button" class="btn-outlined btn-sm" style="padding:1px 7px;font-size:12px;" data-open-chapter="${esc(chapterTarget)}">${renderedLabel}</button>`);
    }
    if (/^(?:https?:|mailto:)/i.test(href)) {
      return stash(`<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${renderedLabel}</a>`);
    }
    if (isLikelyMarkdownHref(href)) {
      return stash(`<span>${renderedLabel}</span>`);
    }
    // Non-link mathematical bracket notation such as 1_[−4, 4](ω): preserve verbatim
    return fullMatch;
  });
  // 5) Math & XSS escape on remaining plain text
  s = formatMathHtml(s);
  // 6) Bold and italic (avoid treating stray math conjugate * as italic)
  s = s.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[^*A-Za-z0-9_])\*([^*\n]+?)\*(?![*A-Za-z0-9_])/g, (_m, pre, body) => {
    if (/^\s|\s$/.test(body)) return _m;
    return `${pre}<em>${body}</em>`;
  });
  // 7) Multi-pass restore for nested stashed HTML tokens (e.g., [`code`](url))
  return restoreTokens(s);
}

function splitMarkdownTableRow(line) {
  let trimmed = String(line || '').trim();
  if (trimmed.startsWith('|')) trimmed = trimmed.slice(1);
  if (trimmed.endsWith('|') && !trimmed.endsWith('\\|')) trimmed = trimmed.slice(0, -1);
  const cells = [];
  let cur = '';
  let inCode = false;
  let inMath = false;
  for (let idx = 0; idx < trimmed.length; idx++) {
    const ch = trimmed[idx];
    if (ch === '\\' && idx + 1 < trimmed.length) {
      const nxt = trimmed[idx + 1];
      if (nxt === '|' && !inCode && !inMath) {
        cur += '|';
      } else {
        cur += ch + nxt;
      }
      idx++;
      continue;
    }
    if (ch === '`' && !inMath) {
      inCode = !inCode;
      cur += ch;
      continue;
    }
    if (ch === '$' && !inCode) {
      inMath = !inMath;
      cur += ch;
      continue;
    }
    if (ch === '|' && !inCode && !inMath) {
      cells.push(cur.trim());
      cur = '';
      continue;
    }
    cur += ch;
  }
  cells.push(cur.trim());
  return cells;
}

function renderMarkdownToHtml(mdText, currentDocPath) {
  const lines = String(mdText || '').replace(/\r\n/g, '\n').split('\n');
  const html = [];
  let i = 0;
  const n = lines.length;

  const isTableSep = (line) => /^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$/.test(line);
  const splitTableRow = splitMarkdownTableRow;
  const isBlockBoundary = (trimmedLine) => {
    return /^(#{1,4}\s+|```|\$\$|>|[-*+]\s+|\d+\.\s+|(-{3,}|\*{3,}|_{3,})$|<details(?:\s+open)?>|<\/details>|<summary>)/i.test(trimmedLine);
  };

  while (i < n) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i++;
      continue;
    }

    // Allowlisted collapsible <details> / </details> / <summary>...</summary> blocks
    const detailsOpenMatch = trimmed.match(/^<details(\s+open)?>$/i);
    if (detailsOpenMatch) {
      html.push(detailsOpenMatch[1] ? '<details class="md-details" open>' : '<details class="md-details">');
      i++;
      continue;
    }
    if (/^<\/details>$/i.test(trimmed)) {
      html.push('</details>');
      i++;
      continue;
    }
    const summaryMatch = trimmed.match(/^<summary>([\s\S]*)<\/summary>$/i);
    if (summaryMatch) {
      const summaryMd = summaryMatch[1].replace(/<\/?strong>/gi, '**');
      html.push(`<summary>${renderInlineMarkdown(summaryMd, currentDocPath)}</summary>`);
      i++;
      continue;
    }

    // Fenced code blocks
    if (/^```/.test(trimmed)) {
      const codeLines = [];
      i++;
      while (i < n && !/^```/.test(lines[i].trim())) {
        codeLines.push(lines[i]);
        i++;
      }
      if (i < n) i++;
      html.push(`<pre><code>${esc(codeLines.join('\n'))}</code></pre>`);
      continue;
    }

    // Display math blocks $$ ... $$
    if (/^\$\$/.test(trimmed)) {
      const mathLines = [];
      if (trimmed.length > 2 && trimmed.endsWith('$$') && trimmed !== '$$') {
        mathLines.push(trimmed.slice(2, -2).trim());
        i++;
      } else {
        if (trimmed.length > 2) mathLines.push(trimmed.slice(2));
        i++;
        while (i < n && !lines[i].trim().endsWith('$$')) {
          mathLines.push(lines[i]);
          i++;
        }
        if (i < n) {
          const last = lines[i].trim();
          if (last.length > 2) mathLines.push(last.slice(0, -2));
          i++;
        }
      }
      html.push(`<div class="md-math-block">${formatMathHtml(mathLines.join('\n').trim())}</div>`);
      continue;
    }

    // Headings
    const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (hMatch) {
      const lvl = hMatch[1].length;
      html.push(`<h${lvl}>${renderInlineMarkdown(hMatch[2], currentDocPath)}</h${lvl}>`);
      i++;
      continue;
    }

    // Horizontal rule
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
      html.push('<hr>');
      i++;
      continue;
    }

    // Blockquote
    if (trimmed.startsWith('>')) {
      const bq = [];
      while (i < n && lines[i].trim().startsWith('>')) {
        bq.push(lines[i].trim().replace(/^>\s?/, ''));
        i++;
      }
      html.push(`<blockquote>${bq.map(l => renderInlineMarkdown(l, currentDocPath)).join('<br>')}</blockquote>`);
      continue;
    }

    // Pipe table
    if (trimmed.includes('|') && i + 1 < n && isTableSep(lines[i + 1])) {
      const headers = splitTableRow(lines[i]);
      i += 2;
      const bodyRows = [];
      while (i < n && lines[i].trim() && lines[i].includes('|')) {
        bodyRows.push(splitTableRow(lines[i]));
        i++;
      }
      html.push(`<div class="table-wrap"><table class="atlas-table"><thead><tr>${headers.map(h => `<th>${renderInlineMarkdown(h, currentDocPath)}</th>`).join('')}</tr></thead><tbody>${bodyRows.map(r => `<tr>${r.map(c => `<td>${renderInlineMarkdown(c, currentDocPath)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`);
      continue;
    }

    // Unordered list
    if (/^[-*+]\s+/.test(trimmed)) {
      const items = [];
      while (i < n && /^\s*[-*+]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*[-*+]\s+/, ''));
        i++;
      }
      html.push(`<ul>${items.map(it => `<li>${renderInlineMarkdown(it, currentDocPath)}</li>`).join('')}</ul>`);
      continue;
    }

    // Ordered list
    if (/^\d+\.\s+/.test(trimmed)) {
      const items = [];
      while (i < n && /^\s*\d+\.\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*\d+\.\s+/, ''));
        i++;
      }
      html.push(`<ol>${items.map(it => `<li>${renderInlineMarkdown(it, currentDocPath)}</li>`).join('')}</ol>`);
      continue;
    }

    // Paragraph
    const para = [];
    while (
      i < n &&
      lines[i].trim() &&
      !isBlockBoundary(lines[i].trim())
    ) {
      if (lines[i].includes('|') && i + 1 < n && isTableSep(lines[i + 1])) break;
      para.push(lines[i].trim());
      i++;
    }
    html.push(`<p>${renderInlineMarkdown(para.join(' '), currentDocPath)}</p>`);
  }

  return html.join('\n');
}

function getFocusableIn(container) {
  if (!container) return [];
  return Array.from(container.querySelectorAll(
    'a[href]:not([hidden]), button:not([disabled]):not([hidden]), summary:not([hidden]), input:not([disabled]):not([hidden]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
  )).filter(el => el.offsetParent !== null);
}

function openChapterReader(docPath, triggerEl = null) {
  const entry = lookupChapterEntry(docPath);
  const backdrop = document.getElementById('chapter-modal-backdrop');
  const modal = document.getElementById('chapter-modal');
  const titleEl = document.getElementById('chapter-modal-title');
  const pathEl = document.getElementById('chapter-modal-path');
  const badgesEl = document.getElementById('chapter-modal-badges');
  const rawLink = document.getElementById('chapter-modal-raw-link');
  const bodyEl = document.getElementById('chapter-modal-body');

  if (!backdrop || !modal || !bodyEl) return;
  if (!entry) {
    showToast(`未找到内置离线章节：${docPath}`, 'err');
    return;
  }

  if (backdrop.hidden) {
    lastChapterTrigger = triggerEl || document.activeElement;
  }

  const isPrimerCh = String(entry.ch || '').startsWith('PR');
  badgesEl.innerHTML = `
    <span class="badge ${isPrimerCh ? 'badge-primer' : 'badge-math'}">章节 ${esc(entry.ch || '')}</span>
    <span class="badge">${esc(entry.mods || '')}</span>
    <span class="badge badge-ok">100% 离线内置全文</span>`;
  titleEl.textContent = entry.title || entry.path;
  pathEl.innerHTML = `仓库路径：<code class="path-code">${esc(entry.path)}</code>`;

  if (rawLink) {
    if (isHttpOrigin()) {
      rawLink.href = buildRawDocHref(entry.path);
      rawLink.hidden = false;
    } else {
      rawLink.href = '#';
      rawLink.hidden = true;
    }
  }

  bodyEl.innerHTML = renderMarkdownToHtml(entry.markdown || '', entry.path);
  bodyEl.scrollTop = 0;

  backdrop.hidden = false;
  document.body.style.overflow = 'hidden';
  const closeBtn = document.getElementById('btn-chapter-modal-close');
  if (closeBtn) closeBtn.focus();
  else modal.focus();
}
window.openChapterReader = openChapterReader;

function closeChapterReader() {
  const backdrop = document.getElementById('chapter-modal-backdrop');
  if (!backdrop || backdrop.hidden) return;
  backdrop.hidden = true;
  document.body.style.overflow = '';
  if (lastChapterTrigger && typeof lastChapterTrigger.focus === 'function' && document.contains(lastChapterTrigger)) {
    lastChapterTrigger.focus();
  }
  lastChapterTrigger = null;
}
window.closeChapterReader = closeChapterReader;

/* ---------------- RUNTIME UI STATE & URL HASH ROUTING ---------------- */
let currentView = 'hub';
let activeModuleId = 'M01';
let activeSubTab = 'lab';
let activeLabRedraw = null;
let isApplyingHash = false;

const GRAPH_STATE = {
  query: '',
  domain: 'ALL',
  tier: 'ALL',
  edges: { prerequisite: true, tool_for: true, analogy: true, primer_for: true },
  selectedNodeId: null,
  zoom: 1.0
};

const QUIZ_STATE = { moduleId: 'ALL', tier: 'ALL' };

function buildCurrentHash() {
  if (currentView === 'graph') {
    return GRAPH_STATE.selectedNodeId ? `#graph/${encodeURIComponent(GRAPH_STATE.selectedNodeId)}` : '#graph';
  }
  if (currentView === 'modules') {
    const tabPart = activeSubTab && activeSubTab !== 'lab' ? `/${encodeURIComponent(activeSubTab)}` : '';
    return `#modules/${encodeURIComponent(activeModuleId)}${tabPart}`;
  }
  if (currentView === 'quiz') {
    if (QUIZ_STATE.moduleId !== 'ALL') {
      const tierPart = QUIZ_STATE.tier !== 'ALL' ? `/${encodeURIComponent(QUIZ_STATE.tier)}` : '';
      return `#quiz/${encodeURIComponent(QUIZ_STATE.moduleId)}${tierPart}`;
    }
    return QUIZ_STATE.tier !== 'ALL' ? `#quiz/ALL/${encodeURIComponent(QUIZ_STATE.tier)}` : '#quiz';
  }
  if (currentView === 'refs') return '#refs';
  return '#hub';
}

function syncUrlHash() {
  if (isApplyingHash || typeof window === 'undefined') return;
  const target = buildCurrentHash();
  if (window.location.hash === target) return;
  try {
    if (window.history && typeof window.history.replaceState === 'function') {
      window.history.replaceState(null, '', target);
    } else {
      window.location.hash = target;
    }
  } catch (e) {
    try { window.location.hash = target; } catch (_err) {}
  }
}

function applyHashRoute() {
  const raw = (typeof window !== 'undefined' && window.location && window.location.hash) ? window.location.hash.replace(/^#/, '') : '';
  if (!raw) return false;
  const parts = raw.split('/').map(p => {
    try { return decodeURIComponent(p); } catch (e) { return p; }
  }).filter(Boolean);
  if (!parts.length) return false;

  const view = parts[0];
  if (!['hub', 'graph', 'modules', 'quiz', 'refs'].includes(view)) return false;

  isApplyingHash = true;
  try {
    if (view === 'graph') {
      const nid = parts[1] || null;
      const validNode = nid && (ATLAS_DATA.nodes || []).some(n => n.node_id === nid);
      GRAPH_STATE.selectedNodeId = validNode ? nid : null;
      switchView('graph', false);
    } else if (view === 'modules') {
      const reqMod = parts[1] || activeModuleId;
      const validMod = getAllStudioItems().some(x => x.id === reqMod);
      if (validMod) activeModuleId = reqMod;
      const reqTab = parts[2] || 'lab';
      activeSubTab = ['lab', 'theory', 'examples', 'pitfalls'].includes(reqTab) ? reqTab : 'lab';
      switchView('modules', false);
    } else if (view === 'quiz') {
      const quizzes = ATLAS_DATA.content.quizzes || [];
      const validMods = new Set(['ALL', ...quizzes.map(q => q.moduleId)]);
      const reqMod = parts[1] || 'ALL';
      QUIZ_STATE.moduleId = validMods.has(reqMod) ? reqMod : 'ALL';
      const reqTier = parts[2] || 'ALL';
      QUIZ_STATE.tier = ['ALL', 'L0', 'L1', 'L2', 'L3'].includes(reqTier) ? reqTier : 'ALL';
      switchView('quiz', false);
    } else {
      switchView(view, false);
    }
  } finally {
    isApplyingHash = false;
  }
  return true;
}

/* ---------------- THEME & READING DEPTH MODE ---------------- */
function applyTheme(theme) {
  APP_STATE.theme = theme;
  if (theme === 'light' || theme === 'dark') {
    document.documentElement.dataset.theme = theme;
  } else {
    delete document.documentElement.dataset.theme;
  }
  if (typeof invalidateThemePalette === 'function') invalidateThemePalette();
  saveState();
  const btn = document.getElementById('btn-theme-toggle');
  if (btn) {
    const isDark = theme === 'dark' || (theme === 'auto' && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    btn.textContent = isDark ? '切换浅色' : '切换深色';
    btn.setAttribute('aria-pressed', isDark ? 'true' : 'false');
  }
  if (currentView === 'graph') renderGraph();
  if (currentView === 'modules' && typeof activeLabRedraw === 'function') activeLabRedraw();
}

function setReadingMode(mode, announce = false, restoreFocusSelector = null) {
  APP_STATE.readingMode = mode === 'graduate' ? 'graduate' : 'public';
  saveState();
  const pubBtn = document.getElementById('btn-depth-public');
  const gradBtn = document.getElementById('btn-depth-graduate');
  if (pubBtn) pubBtn.setAttribute('aria-pressed', APP_STATE.readingMode === 'public' ? 'true' : 'false');
  if (gradBtn) gradBtn.setAttribute('aria-pressed', APP_STATE.readingMode === 'graduate' ? 'true' : 'false');
  if (currentView === 'modules') renderModuleWorkspace();
  if (currentView === 'hub') renderHub();
  if (restoreFocusSelector) {
    const el = document.querySelector(restoreFocusSelector);
    if (el) el.focus();
  }
  if (announce) {
    showToast(APP_STATE.readingMode === 'public'
      ? '已切换为「直觉导读（公众友好）」：突出生活引子与交互实验，完整推导折叠按需展开。'
      : '已切换为「完整推导（研究生深度）」：全部推导步骤与误区反例默认展开。');
  }
}
window.setReadingMode = setReadingMode;

/* ---------------- NAVIGATION ---------------- */
function switchView(viewId, updateHash = true) {
  currentView = viewId;
  document.querySelectorAll('.nav-tab').forEach(b => {
    const isAct = b.dataset.view === viewId;
    b.classList.toggle('active', isAct);
    b.setAttribute('aria-selected', isAct ? 'true' : 'false');
    b.setAttribute('tabindex', isAct ? '0' : '-1');
  });
  document.querySelectorAll('.view-section').forEach(s => {
    const isAct = s.id === 'view-' + viewId;
    s.classList.toggle('active', isAct);
    s.hidden = !isAct;
  });
  if (viewId === 'hub') renderHub();
  if (viewId === 'graph') renderGraph();
  if (viewId === 'modules') renderModuleWorkspace();
  if (viewId === 'quiz') renderQuizView();
  if (viewId === 'refs') renderRefsView();
  if (updateHash) syncUrlHash();
}
window.switchView = switchView;

function openModule(modId, subTab = 'lab', focusSidebar = false) {
  activeModuleId = modId;
  activeSubTab = subTab;
  switchView('modules');
  if (focusSidebar) {
    const activeBtn = document.querySelector(`.mod-nav-btn[data-mod-nav="${cssEscape(modId)}"]`);
    if (activeBtn) activeBtn.focus();
  } else {
    const prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: prefersReduced ? 'auto' : 'smooth' });
  }
}
window.openModule = openModule;

function openPrimer(primerId, subTab = 'lab') {
  openModule(primerId, subTab);
}
window.openPrimer = openPrimer;

/* ---------------- VIEW 1: HUB & LEARNING PATHS ---------------- */
function renderHubBookmarks() {
  const card = document.getElementById('hub-bookmarks-card');
  const tiles = document.getElementById('hub-bookmark-tiles');
  const countEl = document.getElementById('hub-bookmarks-count');
  if (!card || !tiles) return;

  const list = Array.isArray(APP_STATE.bookmarks) ? APP_STATE.bookmarks : [];
  if (!list.length) {
    card.hidden = true;
    tiles.innerHTML = '';
    return;
  }

  const studioItems = getAllStudioItems();
  const nodes = ATLAS_DATA.nodes || [];
  const validEntries = [];
  list.forEach(id => {
    const mod = studioItems.find(x => x.id === id);
    if (mod) {
      validEntries.push({
        id: mod.id,
        kind: mod.id.startsWith('PR') ? '前导热身' : '交互模块',
        domain: mod.domain || 'math',
        tier: mod.tier || 'L1',
        title: mod.title || mod.id,
        desc: mod.intuition || ''
      });
      return;
    }
    const node = nodes.find(n => n.node_id === id);
    if (node) {
      validEntries.push({
        id: node.node_id,
        kind: '图谱节点',
        domain: node.domain || 'math',
        tier: node.tier || 'L1',
        title: node.label_zh || node.node_id,
        desc: node.one_liner || ''
      });
    }
  });

  if (!validEntries.length) {
    card.hidden = true;
    tiles.innerHTML = '';
    return;
  }

  card.hidden = false;
  if (countEl) countEl.textContent = `${validEntries.length} 项`;
  tiles.innerHTML = validEntries.map(item => {
    const dm = DOMAIN_META[item.domain] || DOMAIN_META.math;
    return `<button type="button" class="tile-card" onclick="openBookmarkedTarget('${esc(item.id)}')">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;">
        <span class="badge ${dm.badge}">★ ${esc(item.id)} · ${esc(item.kind)}</span>
        <span class="badge badge-${esc(item.tier)}">${esc(item.tier)}</span>
      </div>
      <div style="font-size:13.5px;font-weight:600;color:var(--color-text-primary);">${esc(item.title)}</div>
      <div style="font-size:12px;color:var(--color-text-muted);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">${formatMathHtml(item.desc)}</div>
      <div style="margin-top:auto;display:flex;justify-content:flex-end;width:100%;font-size:11.5px;color:var(--color-primary);font-family:var(--font-mono);font-weight:600;padding-top:4px;">直达内容 →</div>
    </button>`;
  }).join('');
}

function renderHub() {
  const primers = getPrimers();
  const mods = ATLAS_DATA.content.modules || [];
  const nodes = ATLAS_DATA.nodes || [];
  const edges = ATLAS_DATA.edges || [];
  const quizzes = ATLAS_DATA.content.quizzes || [];
  const refs = ATLAS_DATA.references || [];

  const pathIds = Array.from(new Set((ATLAS_DATA.paths || []).map(r => r.path_id)));

  document.getElementById('hub-kpis').innerHTML = `
    <div class="kpi-item"><div class="kpi-value">${primers.length} + ${mods.length}</div><div class="kpi-label">前导热身 (PR01–04) + 核心模块 (M01–12)</div></div>
    <div class="kpi-item"><div class="kpi-value">${nodes.length}</div><div class="kpi-label">知识图谱概念节点（键盘可导航）</div></div>
    <div class="kpi-item"><div class="kpi-value">${edges.length}</div><div class="kpi-label">先修 / 工具 / 同构 / 前导关系边</div></div>
    <div class="kpi-item"><div class="kpi-value">${quizzes.length}</div><div class="kpi-label">分层诊断题（含即时解析与验证跳转）</div></div>
    <div class="kpi-item"><div class="kpi-value">${pathIds.length} / ${refs.length}</div><div class="kpi-label">分级路径 (P0–P4) / 许可核验来源</div></div>`;

  renderHubBookmarks();

  // 4 Built-in Standalone Primers
  document.getElementById('hub-primer-tiles').innerHTML = primers.map(p => {
    const hookText = APP_STATE.readingMode === 'public' && p.publicHook ? p.publicHook : p.intuition;
    const pQs = quizzes.filter(q => q.moduleId === p.id);
    const pOk = pQs.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
    const rightLabel = pQs.length ? `自测 ${pOk}/${pQs.length} →` : '进入微实验 →';
    return `<button type="button" class="tile-card primer-tile" onclick="openPrimer('${esc(p.id)}')">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;">
        <span class="badge badge-primer">${isBookmarked(p.id) ? '★ ' : ''}${esc(p.id)} · 前导热身</span>
        <span class="badge badge-${esc(p.tier || 'L0')}">${esc(p.tier || 'L0')}</span>
      </div>
      <div style="font-size:13.5px;font-weight:600;color:var(--color-text-primary);">${esc(p.title)}</div>
      <div style="font-size:12px;color:var(--color-text-muted);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">${formatMathHtml(hookText)}</div>
      <div style="margin-top:auto;display:flex;justify-content:space-between;width:100%;font-size:11.5px;color:var(--color-text-muted);padding-top:4px;">
        <span>约 ${p.readMinutes || 10} 分钟</span>
        <span style="color:var(--dom-primer);font-family:var(--font-mono);font-weight:600;">${rightLabel}</span>
      </div>
    </button>`;
  }).join('');

  // 12 Core Modules quick-launch tiles
  document.getElementById('hub-module-tiles').innerHTML = mods.map(m => {
    const dm = DOMAIN_META[m.domain] || DOMAIN_META.math;
    const modQs = quizzes.filter(q => q.moduleId === m.id);
    const okCount = modQs.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
    const preview = (APP_STATE.readingMode === 'public' && (m.publicHook || m.public_hook))
      ? (m.publicHook || m.public_hook)
      : m.intuition;
    return `<button type="button" class="tile-card" onclick="openModule('${esc(m.id)}')">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;">
        <span class="badge ${dm.badge}">${isBookmarked(m.id) ? '★ ' : ''}${esc(m.id)} · ${dm.label}</span>
        <span class="badge badge-${esc(m.tier)}">${esc(m.tier)}</span>
      </div>
      <div style="font-size:13.5px;font-weight:600;color:var(--color-text-primary);">${esc(m.title)}</div>
      <div style="font-size:12px;color:var(--color-text-muted);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">${formatMathHtml(preview)}</div>
      <div style="margin-top:auto;display:flex;justify-content:space-between;width:100%;font-size:11.5px;color:var(--color-text-muted);padding-top:4px;">
        <span>约 ${m.readMinutes} 分钟</span>
        <span style="color:var(--color-primary);font-family:var(--font-mono);font-weight:600;">自测 ${okCount}/${modQs.length} →</span>
      </div>
    </button>`;
  }).join('');

  // 5 Tiered Learning Paths (P0-P4) grouped by path_id
  const pathMap = {};
  (ATLAS_DATA.paths || []).forEach(row => {
    if (!pathMap[row.path_id]) pathMap[row.path_id] = { meta: row, steps: [] };
    pathMap[row.path_id].steps.push(row);
  });
  const sortedPaths = Object.values(pathMap).sort((a, b) => String(a.meta.path_id).localeCompare(String(b.meta.path_id)));
  document.getElementById('hub-paths-grid').innerHTML = sortedPaths.map(p => {
    const steps = p.steps.sort((a, b) => Number(a.step_order) - Number(b.step_order));
    const done = steps.filter(s => APP_STATE.checkedSteps[s.path_id + '_' + s.step_order]).length;
    const pct = steps.length ? Math.round((done / steps.length) * 100) : 0;
    return `<div class="path-card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
        <div>
          <div style="font-size:15px;font-weight:600;">${esc(p.meta.path_id)}｜${esc(p.meta.path_name)}</div>
          <div style="font-size:12px;color:var(--color-text-muted);margin-top:2px;">适用：${esc(p.meta.target_audience)} · 建议 ${esc(p.meta.estimated_hours)} 学时</div>
        </div>
        <span class="badge" style="color:var(--color-primary);">${done}/${steps.length} (${pct}%)</span>
      </div>
      <div class="progress-track" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100" aria-label="${esc(p.meta.path_name)}完成进度">
        <div class="progress-fill" style="width:${pct}%;"></div>
      </div>
      <div style="display:flex;flex-direction:column;gap:6px;">
        ${steps.map(s => {
          const key = s.path_id + '_' + s.step_order;
          const tid = s.target_id || s.module_or_companion_id || '';
          const isPrimer = tid.startsWith('PR');
          const isMod = tid.startsWith('M');
          const checked = !!APP_STATE.checkedSteps[key];
          const badgeCls = isPrimer ? 'badge-primer' : (isMod ? 'badge-math' : 'badge');
          const cbId = 'step-cb-' + key.replace(/[^a-zA-Z0-9_-]/g, '_');
          return `<div class="path-step">
            <input type="checkbox" id="${esc(cbId)}" ${checked ? 'checked' : ''} data-step-key="${esc(key)}">
            <div class="path-step-body">
              <div class="path-step-title">
                <label for="${esc(cbId)}" style="cursor:pointer;display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;">
                  <span class="badge ${badgeCls}">${esc(tid)}</span>
                  <span>${esc(s.step_title)}</span>
                </label>
                ${isPrimer ? `<button type="button" class="btn-outlined btn-sm" style="margin-left:auto;padding:2px 9px;font-size:11px;" onclick="openPrimer('${esc(tid)}')">进入热身</button>` : ''}
                ${isMod ? `<button type="button" class="btn-outlined btn-sm" style="margin-left:auto;padding:2px 9px;font-size:11px;" onclick="openModule('${esc(tid)}')">进入实验</button>` : ''}
              </div>
              <div class="path-step-meta">目标：${esc(s.goal)} · 里程碑：${esc(s.check_milestone)}</div>
            </div>
          </div>`;
        }).join('')}
      </div>
    </div>`;
  }).join('');

  document.querySelectorAll('[data-step-key]').forEach(cb => {
    cb.addEventListener('change', () => {
      const cbId = cb.id;
      APP_STATE.checkedSteps[cb.dataset.stepKey] = cb.checked;
      saveState();
      renderHub();
      const el = document.getElementById(cbId);
      if (el) el.focus();
    });
  });
}

/* ---------------- VIEW 2: SEARCHABLE & KEYBOARD-NAVIGABLE SVG KNOWLEDGE GRAPH ---------------- */
function computeGraphLayout(nodes, edges) {
  const idSet = new Set(nodes.map(n => n.node_id));
  const depth = {};
  nodes.forEach(n => { depth[n.node_id] = 0; });
  const prereqEdges = edges.filter(e => e.relation_type === 'prerequisite' && idSet.has(e.source_id) && idSet.has(e.target_id));
  for (let pass = 0; pass < nodes.length; pass++) {
    let changed = false;
    prereqEdges.forEach(e => {
      if (depth[e.target_id] < depth[e.source_id] + 1) {
        depth[e.target_id] = depth[e.source_id] + 1;
        changed = true;
      }
    });
    if (!changed) break;
  }

  const domainOrder = ['primer', 'math', 'physics', 'measurement', 'bridge'];
  const maxCoreDepth = Math.max(6, ...Object.values(depth));
  const groups = {};
  const primerNodes = nodes.filter(n => n.domain === 'primer');

  nodes.forEach(n => {
    const dom = domainOrder.includes(n.domain) ? n.domain : 'math';
    let d = depth[n.node_id] || 0;
    if (dom === 'primer') {
      const idx = Math.max(0, primerNodes.findIndex(x => x.node_id === n.node_id));
      d = Math.min(maxCoreDepth, idx * 2);
    }
    const key = dom + ':' + d;
    if (!groups[key]) groups[key] = [];
    groups[key].push(n);
  });

  const colW = 196, baseRowH = 148, padX = 96, padY = 48;
  const pos = {};
  const laneHeights = {};
  domainOrder.forEach(dom => {
    let maxStack = 1;
    for (let d = 0; d <= maxCoreDepth; d++) {
      const g = groups[dom + ':' + d];
      if (g && g.length > maxStack) maxStack = g.length;
    }
    laneHeights[dom] = dom === 'primer' ? 108 : Math.max(baseRowH, maxStack * 54 + 34);
  });

  const laneTop = {};
  let curY = padY;
  domainOrder.forEach(dom => { laneTop[dom] = curY; curY += laneHeights[dom]; });

  Object.entries(groups).forEach(([key, arr]) => {
    const [dom, dStr] = key.split(':');
    const col = Number(dStr);
    const laneH = laneHeights[dom];
    const top = laneTop[dom];
    const stepY = laneH / (arr.length + 1);
    arr.forEach((n, idx) => {
      pos[n.node_id] = { x: padX + col * colW, y: top + stepY * (idx + 1) };
    });
  });

  return { pos, width: padX * 2 + maxCoreDepth * colW + 120, height: curY + 30, laneTop, laneHeights, domainOrder };
}

let GRAPH_LAYOUT = null;

function resetGraphFilters() {
  GRAPH_STATE.selectedNodeId = null;
  GRAPH_STATE.query = '';
  GRAPH_STATE.domain = 'ALL';
  GRAPH_STATE.tier = 'ALL';
  GRAPH_STATE.edges = { prerequisite: true, tool_for: true, analogy: true, primer_for: true };
  GRAPH_STATE.zoom = 1.0;
  const searchEl = document.getElementById('graph-search');
  if (searchEl) searchEl.value = '';
  document.querySelectorAll('#graph-domain-chips [data-gdom]').forEach(b => {
    const sel = b.dataset.gdom === 'ALL';
    b.classList.toggle('selected', sel);
    b.setAttribute('aria-pressed', sel ? 'true' : 'false');
  });
  document.querySelectorAll('#graph-tier-chips .chip').forEach(b => {
    const sel = b.dataset.gtier === 'ALL';
    b.classList.toggle('selected', sel);
    b.setAttribute('aria-pressed', sel ? 'true' : 'false');
  });
  document.querySelectorAll('.edge-toggle').forEach(cb => { cb.checked = true; });
  renderGraph();
  syncUrlHash();
}
window.resetGraphFilters = resetGraphFilters;

function initGraphControls() {
  // Default selectedNodeId remains null on initial load so all 48 nodes render at full contrast
  const domEl = document.getElementById('graph-domain-chips');
  const doms = [
    ['ALL', '全部学科'],
    ['primer', '前导热身'],
    ['math', '数学基础'],
    ['physics', '经典与量子'],
    ['measurement', '科学测量'],
    ['bridge', '跨学科桥梁']
  ];
  domEl.innerHTML = doms.map(([k, l]) =>
    `<button type="button" class="chip ${k === 'ALL' ? 'selected' : ''}" aria-pressed="${k === 'ALL' ? 'true' : 'false'}" data-gdom="${k}">${l}</button>`
  ).join('');
  domEl.querySelectorAll('[data-gdom]').forEach(btn => btn.addEventListener('click', () => {
    GRAPH_STATE.domain = btn.dataset.gdom;
    domEl.querySelectorAll('[data-gdom]').forEach(b => {
      const sel = b === btn;
      b.classList.toggle('selected', sel);
      b.setAttribute('aria-pressed', sel ? 'true' : 'false');
    });
    renderGraph();
  }));

  const tierEl = document.getElementById('graph-tier-chips');
  [['ALL', '全层级'], ['L0', 'L0 热身'], ['L1', 'L1 基础'], ['L2', 'L2 核心'], ['L3', 'L3 深入']].forEach(([k, l]) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'chip' + (k === 'ALL' ? ' selected' : '');
    b.dataset.gtier = k;
    b.setAttribute('aria-pressed', k === 'ALL' ? 'true' : 'false');
    b.textContent = l;
    b.addEventListener('click', () => {
      GRAPH_STATE.tier = k;
      tierEl.querySelectorAll('.chip').forEach(x => {
        const sel = x === b;
        x.classList.toggle('selected', sel);
        x.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });
      renderGraph();
    });
    tierEl.appendChild(b);
  });

  document.getElementById('graph-search').addEventListener('input', (e) => {
    GRAPH_STATE.query = e.target.value.trim();
    renderGraph();
  });

  document.querySelectorAll('.edge-toggle').forEach(cb => cb.addEventListener('change', () => {
    GRAPH_STATE.edges[cb.value] = cb.checked;
    renderGraph();
  }));

  document.getElementById('btn-zoom-in').addEventListener('click', () => {
    GRAPH_STATE.zoom = Math.min(1.6, +(GRAPH_STATE.zoom + 0.15).toFixed(2));
    renderGraph();
  });
  document.getElementById('btn-zoom-out').addEventListener('click', () => {
    GRAPH_STATE.zoom = Math.max(0.55, +(GRAPH_STATE.zoom - 0.15).toFixed(2));
    renderGraph();
  });
  document.getElementById('btn-graph-reset').addEventListener('click', resetGraphFilters);
}

function renderGraph(restoreFocusNodeId = null) {
  const nodes = ATLAS_DATA.nodes || [];
  const edges = ATLAS_DATA.edges || [];
  if (!GRAPH_LAYOUT) GRAPH_LAYOUT = computeGraphLayout(nodes, edges);
  const pal = getThemePalette();
  const matchedIds = new Set();

  nodes.forEach(n => {
    const domOk = GRAPH_STATE.domain === 'ALL' || n.domain === GRAPH_STATE.domain;
    const tierOk = GRAPH_STATE.tier === 'ALL' || n.tier === GRAPH_STATE.tier;
    const dm = DOMAIN_META[n.domain] || DOMAIN_META.math;
    const hay = [
      n.node_id, n.label_zh, n.label_en, n.module_id,
      n.one_liner, n.core_formula, n.applicability, n.pitfall,
      n.doc_path, n.companion_path, n.domain, dm.label, n.tier
    ].join(' ');
    const qOk = matchesTokens(hay, GRAPH_STATE.query);
    if (domOk && tierOk && qOk) matchedIds.add(n.node_id);
  });

  document.getElementById('graph-match-count').textContent = `匹配 ${matchedIds.size} / ${nodes.length} 个概念节点`;
  document.getElementById('graph-zoom-label').textContent = Math.round(GRAPH_STATE.zoom * 100) + '%';

  const wrap = document.getElementById('graph-svg-wrap');
  if (matchedIds.size === 0) {
    wrap.innerHTML = `<div class="empty-state">
      <div class="empty-state-title">未匹配到任何概念节点</div>
      <div style="font-size:13px;margin-bottom:12px;">请尝试减少关键词、放宽学科/层级筛选，或一键重置图谱筛选条件。</div>
      <button type="button" class="btn-filled btn-sm" onclick="resetGraphFilters()">重置筛选</button>
    </div>`;
    renderGraphInspector();
    return;
  }

  const sel = GRAPH_STATE.selectedNodeId;
  const neighborIds = new Set();
  const incidentEdges = new Set();
  if (sel) {
    neighborIds.add(sel);
    edges.forEach((e, idx) => {
      if (!GRAPH_STATE.edges[e.relation_type]) return;
      if (e.source_id === sel || e.target_id === sel) {
        neighborIds.add(e.source_id);
        neighborIds.add(e.target_id);
        incidentEdges.add(idx);
      }
    });
  }

  const W = GRAPH_LAYOUT.width, H = GRAPH_LAYOUT.height;
  const edgeColors = {
    prerequisite: pal.outline,
    tool_for: pal.plotBlue,
    analogy: pal.plotOrange,
    primer_for: pal.primer
  };
  const domColors = {
    primer: pal.primer,
    math: pal.math,
    physics: pal.physics,
    measurement: pal.meas,
    bridge: pal.bridge
  };

  const svgParts = [];
  svgParts.push(`<svg xmlns="http://www.w3.org/2000/svg" role="region" aria-label="数学物理知识图谱（共 ${nodes.length} 个概念节点，当前匹配 ${matchedIds.size} 个）" width="${Math.round(W * GRAPH_STATE.zoom)}" height="${Math.round(H * GRAPH_STATE.zoom)}" viewBox="0 0 ${W} ${H}">`);
  svgParts.push(`<title>数学物理知识图谱（共 ${nodes.length} 个概念节点，当前匹配 ${matchedIds.size} 个）</title>`);
  svgParts.push(`<defs>
    <marker id="arr-def" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="${pal.outline}"/></marker>
    <marker id="arr-hi" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="${pal.primary}"/></marker>
  </defs>`);

  // Swimlane backgrounds & labels
  GRAPH_LAYOUT.domainOrder.forEach((dom, idx) => {
    const top = GRAPH_LAYOUT.laneTop[dom], lh = GRAPH_LAYOUT.laneHeights[dom];
    const dm = DOMAIN_META[dom] || DOMAIN_META.math;
    svgParts.push(`<rect x="8" y="${top}" width="${W - 16}" height="${lh - 6}" rx="10" fill="${idx % 2 === 0 ? pal.subtle : 'transparent'}" stroke="${pal.border}" stroke-width="1"/>`);
    svgParts.push(`<text x="18" y="${top + 20}" fill="${domColors[dom]}" font-size="12" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, sans-serif">${esc(dm.label)}</text>`);
  });

  // Direction-aware SVG edges (forward, backward, and same-column vertical)
  edges.forEach((e, idx) => {
    if (!GRAPH_STATE.edges[e.relation_type]) return;
    const p1 = GRAPH_LAYOUT.pos[e.source_id], p2 = GRAPH_LAYOUT.pos[e.target_id];
    if (!p1 || !p2) return;
    const isHi = sel && incidentEdges.has(idx);
    const bothMatch = matchedIds.has(e.source_id) && matchedIds.has(e.target_id);
    const opacity = sel ? (isHi ? 0.95 : 0.14) : (bothMatch ? 0.52 : 0.08);
    const stroke = isHi ? pal.primary : (edgeColors[e.relation_type] || pal.outline);
    const dash = e.relation_type === 'analogy' ? '6,4' : (e.relation_type === 'primer_for' ? '3,3' : '');
    const dx = p2.x - p1.x, dy = p2.y - p1.y;
    let x1, y1, x2, y2, cx, cy;
    if (Math.abs(dx) < 20) {
      const sgn = dy >= 0 ? 1 : -1;
      x1 = p1.x; y1 = p1.y + sgn * 20;
      x2 = p2.x; y2 = p2.y - sgn * 22;
      cx = p1.x + (idx % 2 === 0 ? 36 : -36);
      cy = (y1 + y2) / 2;
    } else if (dx > 0) {
      x1 = p1.x + 70; y1 = p1.y;
      x2 = p2.x - 72; y2 = p2.y;
      cx = (x1 + x2) / 2;
      cy = (y1 + y2) / 2 - (Math.abs(dy) < 15 ? 26 : 0);
    } else {
      x1 = p1.x - 70; y1 = p1.y;
      x2 = p2.x + 72; y2 = p2.y;
      cx = (x1 + x2) / 2;
      cy = (y1 + y2) / 2 + (Math.abs(dy) < 15 ? 32 : (dy >= 0 ? -18 : 18));
    }
    svgParts.push(`<path d="M${x1},${y1} Q${cx},${cy} ${x2},${y2}" fill="none" stroke="${stroke}" stroke-width="${isHi ? 2.3 : 1.25}" stroke-opacity="${opacity}" ${dash ? `stroke-dasharray="${dash}"` : ''} marker-end="url(#${isHi ? 'arr-hi' : 'arr-def'})"/>`);
  });

  // Keyboard & Screen-Reader Accessible SVG Nodes (<g class="g-node">)
  nodes.forEach(n => {
    const p = GRAPH_LAYOUT.pos[n.node_id];
    if (!p) return;
    const isMatch = matchedIds.has(n.node_id);
    const isSel = sel === n.node_id;
    const isNb = !sel || neighborIds.has(n.node_id);
    // Keep non-neighbor matched nodes clearly legible at 0.65 when a node is selected
    const op = isSel ? 1 : (isMatch && isNb ? 1 : (isMatch ? 0.65 : 0.14));
    const col = domColors[n.domain] || pal.primary;
    const dm = DOMAIN_META[n.domain] || DOMAIN_META.math;
    const shortLbl = (n.label_zh || '').length > 11 ? n.label_zh.slice(0, 10) + '…' : (n.label_zh || '');
    const fullTitle = `${n.node_id} · ${n.label_zh}${n.label_en ? ' (' + n.label_en + ')' : ''} [${dm.label} · ${n.tier}]`;
    const tabAttr = isMatch ? 'tabindex="0"' : 'tabindex="-1" aria-hidden="true"';
    svgParts.push(`<g class="g-node" data-nid="${esc(n.node_id)}" ${tabAttr} role="button" aria-label="${esc(fullTitle)}" aria-pressed="${isSel ? 'true' : 'false'}" style="opacity:${op};" transform="translate(${p.x - 70},${p.y - 20})">
      <title>${esc(fullTitle)}</title>
      <rect class="g-focus-ring" x="-4" y="-4" width="148" height="48" rx="11" fill="none" stroke="${pal.primary}" stroke-width="2" stroke-dasharray="4,2"/>
      <rect class="g-node-box" width="140" height="40" rx="8" fill="${pal.surface}" stroke="${isSel ? pal.primary : col}" stroke-width="${isSel ? 2.6 : 1.4}"/>
      <rect width="5" height="40" rx="2" fill="${col}"/>
      <text x="12" y="15" font-size="10" font-family="JetBrains Mono, Consolas, monospace" fill="${col}" font-weight="600">${esc(n.node_id)} · ${esc(n.tier)}</text>
      <text x="12" y="31" font-size="11.5" font-family="-apple-system, BlinkMacSystemFont, sans-serif" fill="${pal.text}" font-weight="500">${esc(shortLbl)}</text>
    </g>`);
  });
  svgParts.push('</svg>');

  wrap.innerHTML = svgParts.join('');
  wrap.querySelectorAll('.g-node').forEach(g => {
    const activate = (fromKeyboard) => {
      const nid = g.dataset.nid;
      GRAPH_STATE.selectedNodeId = nid;
      renderGraph(fromKeyboard ? nid : null);
      syncUrlHash();
    };
    g.addEventListener('click', () => activate(false));
    g.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        activate(true);
      }
    });
  });

  if (restoreFocusNodeId) {
    const escId = (typeof CSS !== 'undefined' && CSS.escape) ? CSS.escape(restoreFocusNodeId) : restoreFocusNodeId;
    const target = wrap.querySelector(`.g-node[data-nid="${escId}"]`);
    if (target) target.focus();
  }

  renderGraphInspector();
}

function renderGraphInspector() {
  const box = document.getElementById('graph-inspector');
  const nodes = ATLAS_DATA.nodes || [];
  const edges = ATLAS_DATA.edges || [];
  const quizzes = ATLAS_DATA.content.quizzes || [];
  const n = nodes.find(x => x.node_id === GRAPH_STATE.selectedNodeId);
  if (!n) {
    box.innerHTML = `<div style="font-size:14px;font-weight:600;margin-bottom:8px;">概念节点检视器</div>
      <p style="font-size:13px;color:var(--color-text-secondary);">当前全部 ${nodes.length} 个概念节点均以全对比度展示。点击左侧图谱任意节点（或使用 Tab 键移动焦点后按 Enter / Space），即可查看一句话直觉、核心公式、适用条件、典型误区以及上下游先修/应用关系，并一键离线阅读配套教材或进入交互实验台。</p>`;
    return;
  }
  const dm = DOMAIN_META[n.domain] || DOMAIN_META.math;
  const incoming = edges.filter(e => e.target_id === n.node_id);
  const outgoing = edges.filter(e => e.source_id === n.node_id);
  const modId = n.module_id || '';
  const isCoreMod = modId.startsWith('M');
  const isPrimer = modId.startsWith('PR');
  const hasModQuiz = quizzes.some(q => q.moduleId === modId);
  const docPath = n.doc_path || n.companion_path || '';
  const bookmarked = isBookmarked(n.node_id);
  const nodeName = id => { const x = nodes.find(k => k.node_id === id); return x ? `${id} ${x.label_zh}` : id; };

  box.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <span class="badge ${dm.badge}">${esc(n.node_id)} · ${dm.label}</span>
        <span class="badge badge-${esc(n.tier)}">${esc(n.tier)}</span>
        <span class="badge">${esc(modId)}</span>
      </div>
      <button type="button" class="bookmark-btn" data-bookmark-id="${esc(n.node_id)}" aria-pressed="${bookmarked ? 'true' : 'false'}" onclick="toggleBookmark('${esc(n.node_id)}', '#graph-inspector [data-bookmark-id]')">${bookmarked ? '★ 已收藏' : '☆ 收藏'}</button>
    </div>
    <h3 id="inspector-node-title" tabindex="-1" style="margin:0 0 2px 0;font-size:17px;">${esc(n.label_zh)}</h3>
    <div style="font-size:12px;color:var(--color-text-muted);margin-bottom:10px;">${esc(n.label_en)}</div>
    <div style="font-size:13px;margin-bottom:8px;"><strong>直觉：</strong>${formatMathHtml(n.one_liner)}</div>
    <div class="formula-box">${formatMathHtml(n.core_formula)}</div>
    <div style="font-size:12.5px;color:var(--color-text-secondary);margin-top:8px;"><strong>适用条件：</strong>${formatMathHtml(n.applicability)}</div>
    <div style="font-size:12.5px;color:var(--err);margin-top:8px;"><strong>典型误区：</strong>${formatMathHtml(n.pitfall)}</div>
    ${docPath ? `<div style="margin-top:10px;font-size:12px;"><strong>配套教材章节：</strong>${renderChapterActions(docPath)}</div>` : ''}
    <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
      ${isPrimer ? `<button type="button" class="btn-filled btn-sm" onclick="openPrimer('${esc(modId)}')">打开 ${esc(modId)} 前导微实验 →</button>` : ''}
      ${isCoreMod ? `<button type="button" class="btn-filled btn-sm" onclick="openModule('${esc(modId)}')">打开 ${esc(modId)} 交互实验 →</button>` : ''}
      ${hasModQuiz ? `<button type="button" class="btn-outlined btn-sm" onclick="openModuleQuiz('${esc(modId)}')">做该模块自测</button>` : ''}
      <button type="button" class="btn-outlined btn-sm" onclick="selectGraphNode(null)">清除选中</button>
    </div>
    <hr style="border:none;border-top:1px solid var(--color-border);margin:14px 0;">
    <div style="font-size:12px;font-weight:600;margin-bottom:4px;">上游依赖 / 前导输入 (${incoming.length})</div>
    <div style="display:flex;flex-wrap:wrap;gap:5px;margin-bottom:10px;">
      ${incoming.length ? incoming.map(e => `<button type="button" class="chip" style="padding:3px 8px;font-size:11px;" onclick="selectGraphNode('${esc(e.source_id)}', true)">← ${esc(nodeName(e.source_id))}</button>`).join('') : '<span style="font-size:12px;color:var(--color-text-muted);">无上游节点</span>'}
    </div>
    <div style="font-size:12px;font-weight:600;margin-bottom:4px;">下游应用 / 延伸 (${outgoing.length})</div>
    <div style="display:flex;flex-wrap:wrap;gap:5px;">
      ${outgoing.length ? outgoing.map(e => `<button type="button" class="chip" style="padding:3px 8px;font-size:11px;" onclick="selectGraphNode('${esc(e.target_id)}', true)">→ ${esc(nodeName(e.target_id))}</button>`).join('') : '<span style="font-size:12px;color:var(--color-text-muted);">终端延伸节点</span>'}
    </div>`;
}
window.selectGraphNode = function(nid, focusTitle = false) {
  GRAPH_STATE.selectedNodeId = nid;
  renderGraph();
  syncUrlHash();
  if (focusTitle) {
    const h = document.getElementById('inspector-node-title');
    if (h) h.focus();
  }
};
window.openModuleQuiz = function(modId) {
  QUIZ_STATE.moduleId = modId;
  QUIZ_STATE.tier = 'ALL';
  switchView('quiz');
};

/* ---------------- VIEW 3: 16 INTERACTIVE MODULES & PRIMERS STUDIO ---------------- */
function renderModuleSidebar() {
  const allItems = getAllStudioItems();
  const quizzes = ATLAS_DATA.content.quizzes || [];
  const groups = [
    { key: 'primer', title: '零门槛前导热身 (PR01–PR04)' },
    { key: 'math', title: '数学核心底座 (M01–M07)' },
    { key: 'physics', title: '经典物理与量子 (M08–M10)' },
    { key: 'measurement', title: '科学测量思维 (M11)' },
    { key: 'bridge', title: '跨学科大统一 (M12)' }
  ];
  document.getElementById('module-sidebar').innerHTML = groups.map(g => {
    const items = allItems.filter(m => m.domain === g.key);
    if (!items.length) return '';
    return `<div class="sidebar-group-title">${g.title}</div>` + items.map(m => {
      const qs = quizzes.filter(q => q.moduleId === m.id);
      const ok = qs.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
      const rightTag = qs.length ? `${ok}/${qs.length}` : '热身';
      const shortTitle = (m.title || '').split('：')[0];
      return `<button type="button" class="mod-nav-btn ${m.id === activeModuleId ? 'active' : ''}" data-mod-nav="${esc(m.id)}" aria-current="${m.id === activeModuleId ? 'page' : 'false'}" onclick="openModule('${esc(m.id)}', '${esc(activeSubTab)}', true)">
        <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${isBookmarked(m.id) ? '★ ' : ''}<strong>${esc(m.id)}</strong> ${esc(shortTitle)}</span>
        <span style="font-family:var(--font-mono);font-size:11px;opacity:0.85;">${rightTag}</span>
      </button>`;
    }).join('');
  }).join('');
}

function renderModuleWorkspace() {
  renderModuleSidebar();
  const allItems = getAllStudioItems();
  const m = allItems.find(x => x.id === activeModuleId) || allItems[0];
  if (!m) return;
  const dm = DOMAIN_META[m.domain] || DOMAIN_META.math;
  const ws = document.getElementById('module-workspace');
  activeLabRedraw = null;

  const isPublic = APP_STATE.readingMode === 'public';
  const isPrimer = m.id.startsWith('PR');
  const publicHook = m.publicHook || m.public_hook || '';
  const examples = Array.isArray(m.workedExamples) ? m.workedExamples : [];
  const modQuizzes = (ATLAS_DATA.content.quizzes || []).filter(q => q.moduleId === m.id);
  const bookmarked = isBookmarked(m.id);

  const tabs = [
    ['lab', '① 实时交互实验台'],
    ['theory', isPublic ? '② 核心直觉与可展开推导' : '② 核心公式与完整推导'],
    ['examples', '③ 标准算例 (' + examples.length + ')'],
    ['pitfalls', '④ 适用边界、误区与衔接']
  ];

  ws.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:10px;">
      <div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px;">
          <span class="badge ${dm.badge}">${esc(m.id)} · ${dm.label}</span>
          <span class="badge badge-${esc(m.tier || 'L1')}">${esc(m.tier || 'L1')}</span>
          <span class="badge">建议 ${m.readMinutes || 12} 分钟</span>
          <span class="badge">${isPublic ? '当前：直觉导读模式' : '当前：完整推导模式'}</span>
        </div>
        <h2 style="margin:0;font-size:20px;">${esc(m.title)}</h2>
        <div style="font-size:12.5px;color:var(--color-text-muted);margin-top:2px;">${esc(m.enTitle || '')}</div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
        <button type="button" class="bookmark-btn" data-bookmark-id="${esc(m.id)}" aria-pressed="${bookmarked ? 'true' : 'false'}" onclick="toggleBookmark('${esc(m.id)}', '#module-workspace [data-bookmark-id]')">${bookmarked ? '★ 已收藏' : '☆ 收藏'}</button>
        <div class="depth-toggle" role="group" aria-label="模块内阅读深度切换">
          <button type="button" class="depth-btn" data-ws-depth="public" aria-pressed="${isPublic ? 'true' : 'false'}" onclick="setReadingMode('public', true, '[data-ws-depth=\\'public\\']')">直觉导读</button>
          <button type="button" class="depth-btn" data-ws-depth="graduate" aria-pressed="${!isPublic ? 'true' : 'false'}" onclick="setReadingMode('graduate', true, '[data-ws-depth=\\'graduate\\']')">完整推导</button>
        </div>
        ${modQuizzes.length ? `<button type="button" class="btn-outlined btn-sm" onclick="openModuleQuiz('${esc(m.id)}')">本模块 ${modQuizzes.length} 题自测 →</button>` : ''}
      </div>
    </div>
    ${publicHook ? `<div class="public-hook-box">
      <div class="hook-kicker">${isPublic ? '公众直觉导读 · 为什么这很重要？' : '科学问题引子'}</div>
      <div>${formatMathHtml(publicHook)}</div>
    </div>` : ''}
    <div class="feedback-banner" style="margin-bottom:14px;"><strong>一句话直觉：</strong>${formatMathHtml(m.intuition || '')}</div>
    <div class="sub-tabs" role="tablist" aria-label="模块内容分页">
      ${tabs.map(([k, l]) => `<button type="button" role="tab" id="subtab-${k}" aria-controls="module-tab-body" aria-selected="${activeSubTab === k ? 'true' : 'false'}" tabindex="${activeSubTab === k ? '0' : '-1'}" class="sub-tab ${activeSubTab === k ? 'active' : ''}" data-sub="${k}">${l}</button>`).join('')}
    </div>
    <div id="module-tab-body" role="tabpanel" aria-labelledby="subtab-${esc(activeSubTab)}"></div>`;

  const subBtns = Array.from(ws.querySelectorAll('[data-sub]'));
  subBtns.forEach((btn, idx) => {
    btn.addEventListener('click', () => {
      activeSubTab = btn.dataset.sub;
      renderModuleWorkspace();
      syncUrlHash();
      const nextEl = document.getElementById('subtab-' + activeSubTab);
      if (nextEl) nextEl.focus();
    });
    btn.addEventListener('keydown', (e) => {
      let nextIdx = null;
      if (e.key === 'ArrowRight') nextIdx = (idx + 1) % subBtns.length;
      else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + subBtns.length) % subBtns.length;
      else if (e.key === 'Home') nextIdx = 0;
      else if (e.key === 'End') nextIdx = subBtns.length - 1;
      if (nextIdx !== null) {
        e.preventDefault();
        activeSubTab = subBtns[nextIdx].dataset.sub;
        renderModuleWorkspace();
        syncUrlHash();
        const nextEl = document.getElementById('subtab-' + activeSubTab);
        if (nextEl) nextEl.focus();
      }
    });
  });

  const body = document.getElementById('module-tab-body');
  if (activeSubTab === 'lab') {
    activeLabRedraw = renderLabForModule(m.id, body);
  } else if (activeSubTab === 'theory') {
    const eqs = Array.isArray(m.coreEquations) ? m.coreEquations : [];
    const steps = Array.isArray(m.derivationSteps) ? m.derivationSteps : [];
    const tbFile = m.textbookFile || m.docPath || '';
    body.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
        <h3 style="font-size:15px;margin:0;">核心公式速查（离线数学排版）</h3>
        ${isPublic ? `<button type="button" class="btn-tonal btn-sm" onclick="setReadingMode('graduate', true)">切换到「完整推导」自动展开全部步骤</button>` : ''}
      </div>
      <div class="grid-2" style="margin-bottom:16px;">
        ${eqs.map(eq => `<div style="border:1px solid var(--color-border);border-radius:10px;padding:12px;background:var(--color-surface-subtle);">
          <div style="font-size:12.5px;font-weight:600;color:var(--color-primary);">${esc(eq.label || eq.name || '')}</div>
          <div class="formula-box" style="margin:6px 0;">${formatMathHtml(eq.expr || eq.formula || '')}</div>
          <div style="font-size:12.5px;color:var(--color-text-secondary);">${formatMathHtml(eq.meaning || eq.note || '')}</div>
        </div>`).join('')}
      </div>
      <h3 style="font-size:15px;margin:0 0 10px 0;">关键推导主线（${isPublic ? '公众模式默认折叠，按需点击展开' : '研究生模式默认全展开'}）</h3>
      ${steps.map((st, idx) => `<details class="disclosure" ${!isPublic ? 'open' : ''}>
        <summary>推导步骤 ${idx + 1}</summary>
        <div class="disclosure-body">${formatMathHtml(st)}</div>
      </details>`).join('')}
      ${tbFile ? `<div style="margin-top:14px;font-size:12.5px;color:var(--color-text-secondary);"><strong>配套可编辑 Markdown 讲义：</strong>${renderChapterActions(tbFile)}</div>` : ''}`;
  } else if (activeSubTab === 'examples') {
    if (!examples.length) {
      body.innerHTML = `<div class="feedback-banner">本模块示例请直接进入「① 实时交互实验台」拖动参数体验。</div>`;
      return;
    }
    let exIdx = 0;
    const renderEx = (restoreFocusIdx = null) => {
      const ex = examples[exIdx];
      body.innerHTML = `
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
          ${examples.map((e, i) => `<button type="button" class="chip ${i === exIdx ? 'selected' : ''}" aria-pressed="${i === exIdx ? 'true' : 'false'}" data-ex="${i}">${esc(e.id || ('E' + (i + 1)))} · ${esc(e.title)}</button>`).join('')}
        </div>
        <div style="border:1px solid var(--color-border);border-radius:10px;padding:16px;background:var(--color-surface-subtle);">
          <h3 style="margin:0 0 8px 0;font-size:16px;">${esc(ex.title)}</h3>
          <p style="margin:0 0 12px 0;font-size:13.5px;"><strong>设定：</strong>${formatMathHtml(ex.setup)}</p>
          ${isPublic
            ? `<details class="disclosure"><summary>查看分步定量推导过程（共 ${(ex.steps || []).length} 步）</summary><div class="disclosure-body"><ol style="margin:0;padding-left:20px;display:flex;flex-direction:column;gap:8px;">${(ex.steps || []).map(s => `<li>${formatMathHtml(s)}</li>`).join('')}</ol></div></details>`
            : `<ol style="margin:0 0 12px 0;padding-left:20px;font-size:13.5px;display:flex;flex-direction:column;gap:8px;">${(ex.steps || []).map(s => `<li>${formatMathHtml(s)}</li>`).join('')}</ol>`}
          <div class="feedback-banner ok"><strong>验算结论：</strong>${formatMathHtml(ex.result)}</div>
        </div>`;
      body.querySelectorAll('[data-ex]').forEach(b => b.addEventListener('click', () => {
        exIdx = +b.dataset.ex;
        renderEx(exIdx);
      }));
      if (restoreFocusIdx !== null) {
        const target = body.querySelector(`[data-ex="${restoreFocusIdx}"]`);
        if (target) target.focus();
      }
    };
    renderEx();
  } else {
    const appList = Array.isArray(m.applicability) ? m.applicability : [];
    const pitList = Array.isArray(m.pitfalls) ? m.pitfalls : [];
    const conns = m.connections || {};
    const prereqs = Array.isArray(conns.prereqs) ? conns.prereqs : [];
    const nexts = Array.isArray(conns.next) ? conns.next : (Array.isArray(conns.unlocks) ? conns.unlocks : []);
    const primersRef = Array.isArray(conns.primers) ? conns.primers : [];

    const renderTargetLink = (x) => {
      if (typeof x !== 'string') return '';
      const s = String(x || '');
      const mPR = s.match(/^(PR\d+)/);
      const mMod = s.match(/^(M\d+)/);
      if (mPR) return `<button type="button" class="chip" style="padding:2px 8px;font-size:11.5px;" onclick="openPrimer('${esc(mPR[1])}')">${esc(s)} →</button>`;
      if (mMod) return `<button type="button" class="chip" style="padding:2px 8px;font-size:11.5px;" onclick="openModule('${esc(mMod[1])}')">${esc(s)} →</button>`;
      return `<span class="badge">${esc(s)}</span>`;
    };

    body.innerHTML = `
      <h3 style="font-size:15px;margin:0 0 10px 0;">适用条件与失效边界</h3>
      <ul style="margin:0 0 18px 0;padding-left:20px;font-size:13.5px;display:flex;flex-direction:column;gap:6px;">
        ${appList.map(a => `<li>${formatMathHtml(a)}</li>`).join('')}
      </ul>
      <h3 style="font-size:15px;margin:0 0 10px 0;">典型误区排雷（${isPublic ? '点击翻开真相与反例' : '全部展开对照'}）</h3>
      ${pitList.map((p, i) => {
        const mythText = p.myth || (p.title ? (p.wrong ? p.title + '：' + p.wrong : p.title) : (p.wrong || ''));
        const truthText = p.truth || p.fix || '';
        const counterText = p.counterexample || p.why || '';
        return `<details class="disclosure" ${!isPublic || i === 0 ? 'open' : ''}>
          <summary><span style="color:var(--err);">误区 ${i + 1}：${formatMathHtml(mythText)}</span></summary>
          <div class="disclosure-body">
            <div style="margin-bottom:6px;"><strong style="color:var(--ok);">纠偏真相：</strong>${formatMathHtml(truthText)}</div>
            <div><strong>定量反例：</strong>${formatMathHtml(counterText)}</div>
          </div>
        </details>`;
      }).join('')}
      <h3 style="font-size:15px;margin:16px 0 8px 0;">跨模块衔接与前导热身联动</h3>
      <div style="font-size:13px;display:flex;flex-direction:column;gap:8px;">
        <div><strong>前置基础：</strong>${prereqs.length ? prereqs.map(renderTargetLink).join(' ') : '<span style="color:var(--color-text-muted);">零门槛起点</span>'}</div>
        ${primersRef.length ? `<div><strong>推荐前导热身：</strong>${primersRef.map(renderTargetLink).join(' ')}</div>` : ''}
        <div><strong>下游延伸：</strong>${nexts.length ? nexts.map(renderTargetLink).join(' ') : '<span style="color:var(--color-text-muted);">综合收官模块</span>'}</div>
        ${isPrimer ? `<div style="font-size:12px;color:var(--color-text-muted);">本前导热身模块完全内置于本公开非商业仓库中，零外部依赖，可独立作为本科/研究生入学预备课使用。</div>` : ''}
      </div>`;
  }
}

/* ---------------- VIEW 4: TIERED DIAGNOSTIC QUIZ BANK ---------------- */
function resetQuizFilters() {
  QUIZ_STATE.moduleId = 'ALL';
  QUIZ_STATE.tier = 'ALL';
  renderQuizView();
  syncUrlHash();
}
window.resetQuizFilters = resetQuizFilters;

function sortModuleFilterIds(ids) {
  return ids.sort((a, b) => {
    const aPr = a.startsWith('PR');
    const bPr = b.startsWith('PR');
    if (aPr !== bPr) return aPr ? -1 : 1;
    return a.localeCompare(b);
  });
}

function renderQuizView(restoreFocusSelector = null) {
  const quizzes = ATLAS_DATA.content.quizzes || [];
  const answered = quizzes.filter(q => APP_STATE.quizAnswers[q.id] !== undefined);
  const correct = answered.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex);
  const acc = answered.length ? Math.round((correct.length / answered.length) * 100) : 0;
  const l0n = quizzes.filter(q => q.tier === 'L0').length;
  const l1n = quizzes.filter(q => q.tier === 'L1').length;
  const l2n = quizzes.filter(q => q.tier === 'L2').length;
  const l3n = quizzes.filter(q => q.tier === 'L3').length;
  const hasL0 = l0n > 0;

  document.getElementById('quiz-kpis').innerHTML = `
    <div class="kpi-item"><div class="kpi-value">${answered.length}/${quizzes.length}</div><div class="kpi-label">已作答题数</div></div>
    <div class="kpi-item"><div class="kpi-value">${correct.length}</div><div class="kpi-label">答对题数</div></div>
    <div class="kpi-item"><div class="kpi-value">${acc}%</div><div class="kpi-label">当前正确率</div></div>
    <div class="kpi-item"><div class="kpi-value">${hasL0 ? `${l0n}/${l1n}/${l2n}/${l3n}` : `${l1n}/${l2n}/${l3n}`}</div><div class="kpi-label">${hasL0 ? 'L0 / L1 / L2 / L3 题量分布' : 'L1 / L2 / L3 题量分布'}</div></div>`;

  const modBar = document.getElementById('quiz-module-chips');
  const uniqueMods = sortModuleFilterIds(Array.from(new Set(quizzes.map(q => q.moduleId))));
  const modIds = ['ALL', ...uniqueMods];
  modBar.innerHTML = modIds.map(id =>
    `<button type="button" class="chip ${QUIZ_STATE.moduleId === id ? 'selected' : ''}" aria-pressed="${QUIZ_STATE.moduleId === id ? 'true' : 'false'}" data-qmod="${esc(id)}">${id === 'ALL' ? '全部模块' : esc(id)}</button>`
  ).join('');
  modBar.querySelectorAll('[data-qmod]').forEach(b => b.addEventListener('click', () => {
    QUIZ_STATE.moduleId = b.dataset.qmod;
    renderQuizView(`[data-qmod="${cssEscape(QUIZ_STATE.moduleId)}"]`);
    syncUrlHash();
  }));

  const tierBar = document.getElementById('quiz-tier-chips');
  const tierDefs = hasL0
    ? [['ALL', '全部梯度'], ['L0', 'L0 前导热身'], ['L1', 'L1 基础直觉'], ['L2', 'L2 定量推导'], ['L3', 'L3 边界辨析']]
    : [['ALL', '全部梯度'], ['L1', 'L1 基础直觉'], ['L2', 'L2 定量推导'], ['L3', 'L3 边界辨析']];
  tierBar.innerHTML = tierDefs.map(([k, l]) =>
    `<button type="button" class="chip ${QUIZ_STATE.tier === k ? 'selected' : ''}" aria-pressed="${QUIZ_STATE.tier === k ? 'true' : 'false'}" data-qtier="${k}">${l}</button>`
  ).join('');
  tierBar.querySelectorAll('[data-qtier]').forEach(b => b.addEventListener('click', () => {
    QUIZ_STATE.tier = b.dataset.qtier;
    renderQuizView(`[data-qtier="${QUIZ_STATE.tier}"]`);
    syncUrlHash();
  }));

  const filtered = quizzes.filter(q =>
    (QUIZ_STATE.moduleId === 'ALL' || q.moduleId === QUIZ_STATE.moduleId) &&
    (QUIZ_STATE.tier === 'ALL' || q.tier === QUIZ_STATE.tier)
  );
  const listEl = document.getElementById('quiz-list');

  if (!filtered.length) {
    listEl.innerHTML = `<div class="empty-state">
      <div class="empty-state-title">当前筛选条件下暂无诊断题</div>
      <div style="font-size:13px;margin-bottom:12px;">当前组合（模块：${esc(QUIZ_STATE.moduleId)}，难度：${esc(QUIZ_STATE.tier)}）没有匹配题目，可切换难度或重置筛选查看全部题库。</div>
      <button type="button" class="btn-filled btn-sm" onclick="resetQuizFilters()">重置筛选</button>
    </div>`;
  } else {
    const letters = ['A', 'B', 'C', 'D'];
    listEl.innerHTML = filtered.map(q => {
      const picked = APP_STATE.quizAnswers[q.id];
      const isDone = picked !== undefined;
      const isOk = picked === q.answerIndex;
      const isPrQ = String(q.moduleId || '').startsWith('PR');
      return `<article class="quiz-card" aria-label="诊断题 ${esc(q.id)}">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
          <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
            <span class="badge ${isPrQ ? 'badge-primer' : 'badge-math'}">${esc(q.id)}</span>
            <span class="badge">${esc(q.moduleId)}</span>
            <span class="badge badge-${esc(q.tier)}">${esc(q.tier)}</span>
            ${isDone ? `<span class="badge" style="color:${isOk ? 'var(--ok)' : 'var(--err)'};background:${isOk ? 'var(--ok-bg)' : 'var(--err-bg)'};border:none;">${isOk ? '回答正确 ✓' : '待复盘 ✗'}</span>` : ''}
          </div>
          <button type="button" class="btn-outlined btn-sm" onclick="openModule('${esc(q.moduleId)}', 'lab')">前往 ${esc(q.moduleId)} 交互实验验证 ↗</button>
        </div>
        <h3 class="quiz-q">${formatMathHtml(q.question)}</h3>
        <div class="quiz-opts">
          ${q.options.map((opt, idx) => {
            let cls = 'quiz-opt';
            let statusBadge = '';
            if (isDone) {
              if (idx === q.answerIndex) {
                cls += ' correct';
                statusBadge = '<span class="opt-status opt-status--ok">✓ 正确</span>';
              } else if (idx === picked) {
                cls += ' wrong';
                statusBadge = '<span class="opt-status opt-status--err">✗ 误选</span>';
              }
            }
            return `<button type="button" class="${cls}" data-qid="${esc(q.id)}" data-oidx="${idx}" aria-pressed="${picked === idx ? 'true' : 'false'}">
              <span class="quiz-letter" aria-hidden="true">${letters[idx]}</span>
              <span style="flex:1;">${formatMathHtml(opt)}</span>
              ${statusBadge}
            </button>`;
          }).join('')}
        </div>
        ${isDone ? `<div class="quiz-exp"><strong>标准答案：${letters[q.answerIndex]}</strong><br>${formatMathHtml(q.explanation)}</div>` : ''}
      </article>`;
    }).join('');

    document.querySelectorAll('[data-qid]').forEach(btn => {
      btn.addEventListener('click', () => {
        const qid = btn.dataset.qid;
        const oidx = Number(btn.dataset.oidx);
        const qObj = quizzes.find(x => x.id === qid);
        APP_STATE.quizAnswers[qid] = oidx;
        saveState();
        const live = document.getElementById('quiz-live-region');
        if (live && qObj) {
          const ok = oidx === qObj.answerIndex;
          live.textContent = ok
            ? `${qid} 回答正确！已展开详细解析。`
            : `${qid} 回答有误，标准答案为选项 ${letters[qObj.answerIndex]}，已展开详细解析。`;
        }
        renderQuizView(`[data-qid="${cssEscape(qid)}"][data-oidx="${oidx}"]`);
        renderHub();
      });
    });
  }

  if (restoreFocusSelector) {
    const target = document.querySelector(restoreFocusSelector);
    if (target) target.focus();
  }
}

/* ---------------- VIEW 5: OPEN REFERENCES & TEXTBOOK INDEX ---------------- */
function resetRefsFilter() {
  const input = document.getElementById('ref-search');
  if (input) input.value = '';
  renderRefsView();
  if (input) input.focus();
}
window.resetRefsFilter = resetRefsFilter;

function renderRefsView() {
  const tbFiles = getTextbookFiles();
  document.getElementById('textbook-index-table').innerHTML = `<table class="atlas-table">
    <thead><tr><th>章节</th><th>配套可编辑教材 / 前导热身标题</th><th>覆盖模块</th><th>离线阅读与仓库路径</th></tr></thead>
    <tbody>${tbFiles.map(f => `<tr>
      <td><span class="badge ${String(f.ch).startsWith('PR') ? 'badge-primer' : ''}">${esc(f.ch)}</span></td>
      <td style="font-weight:500;">${esc(f.title)}</td>
      <td><span class="badge ${String(f.mods).startsWith('PR') ? 'badge-primer' : 'badge-math'}">${esc(f.mods)}</span></td>
      <td>
        ${renderChapterActions(f.path, true)}
        <div style="margin-top:4px;"><code class="path-code">${esc(f.path)}</code></div>
      </td>
    </tr>`).join('')}</tbody>
  </table>`;

  const rawQuery = (document.getElementById('ref-search').value || '').trim();
  const rows = (ATLAS_DATA.references || []).filter(r => {
    const hay = [
      r.ref_id, r.title, r.authors_or_org, r.covered_modules,
      r.why_recommended, r.license, r.redistribution_status, r.year_or_edition, r.access_type
    ].join(' ');
    return matchesTokens(hay, rawQuery);
  });

  const refsWrap = document.getElementById('refs-table');
  if (!rows.length) {
    refsWrap.innerHTML = `<div class="empty-state">
      <div class="empty-state-title">未检索到匹配的公开参考来源</div>
      <div style="font-size:13px;margin-bottom:12px;">没有参考条目同时包含关键词「${esc(rawQuery)}」，请尝试更换关键词或清空搜索。</div>
      <button type="button" class="btn-filled btn-sm" onclick="resetRefsFilter()">重置筛选</button>
    </div>`;
    return;
  }

  refsWrap.innerHTML = `<table class="atlas-table">
    <thead><tr><th>编号</th><th>原始公开经典来源</th><th>作者 / 机构与版本</th><th>许可证与再分发状态</th><th>覆盖模块</th><th>官方公开入口</th><th>推荐精读要点</th></tr></thead>
    <tbody>${rows.map(r => {
      const lic = r.license || 'Open / Public Access';
      const redist = r.redistribution_status || 'Link-Only (Official Source)';
      const isPermissive = /cc by|public domain|mit|apache|bsd|nist|federal/i.test(lic);
      return `<tr>
        <td><span class="badge">${esc(r.ref_id)}</span></td>
        <td style="font-weight:500;">${esc(r.title)}</td>
        <td>${esc(r.authors_or_org)}<br><span style="font-size:11.5px;color:var(--color-text-muted);">${esc(r.year_or_edition)} · ${esc(r.access_type)}</span></td>
        <td>
          <span class="badge ${isPermissive ? 'badge-ok' : 'badge-warn'}">${esc(lic)}</span>
          <div style="font-size:11.5px;color:var(--color-text-muted);margin-top:4px;">${esc(redist)}</div>
        </td>
        <td><span class="badge badge-physics">${esc(r.covered_modules)}</span></td>
        <td><a href="${esc(r.url_or_doi)}" target="_blank" rel="noopener noreferrer" style="color:var(--color-primary);word-break:break-all;font-size:12px;">${esc(r.url_or_doi)}</a></td>
        <td style="color:var(--color-text-secondary);">${esc(r.why_recommended)}</td>
      </tr>`;
    }).join('')}</tbody>
  </table>`;
}

/* ---------------- OFFLINE STUDY REPORT EXPORT & JSON BACKUP / IMPORT ---------------- */
function triggerBlobDownload(content, mimeType, filename) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function dateStamp() {
  const d = new Date();
  const pad = n => String(n).padStart(2, '0');
  return `${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}`;
}

function exportStudyReportMarkdown() {
  const quizzes = ATLAS_DATA.content.quizzes || [];
  const allStudio = getAllStudioItems();
  const paths = ATLAS_DATA.paths || [];
  const answered = quizzes.filter(q => APP_STATE.quizAnswers[q.id] !== undefined);
  const correct = answered.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex);
  const acc = answered.length ? ((correct.length / answered.length) * 100).toFixed(1) : '0.0';
  const version = getAppVersion();

  const pathMap = {};
  paths.forEach(r => {
    if (!pathMap[r.path_id]) pathMap[r.path_id] = { meta: r, steps: [] };
    pathMap[r.path_id].steps.push(r);
  });
  const totalSteps = paths.length;
  const doneSteps = paths.filter(s => APP_STATE.checkedSteps[s.path_id + '_' + s.step_order]).length;

  const lines = [];
  lines.push('# Math-Physics Atlas 学习诊断报告');
  lines.push('');
  lines.push(`- **生成时间**：${new Date().toISOString()}`);
  lines.push(`- **版本**：math-physics-atlas ${version}（100% 离线本地生成）`);
  lines.push(`- **当前阅读深度模式**：${APP_STATE.readingMode === 'public' ? '直觉导读（公众友好）' : '完整推导（研究生深度）'}`);
  lines.push(`- **路径总打卡进度**：${doneSteps} / ${totalSteps} (${totalSteps ? Math.round((doneSteps / totalSteps) * 100) : 0}%)`);
  lines.push(`- **诊断题总计**：已答 ${answered.length} / ${quizzes.length}，答对 ${correct.length} 题（正确率 ${acc}%）`);
  lines.push(`- **已收藏书签数**：${(APP_STATE.bookmarks || []).length}`);
  lines.push('');

  if (APP_STATE.bookmarks && APP_STATE.bookmarks.length) {
    lines.push('## 0. 已收藏书签');
    lines.push('');
    lines.push('- ' + APP_STATE.bookmarks.join('、'));
    lines.push('');
  }

  lines.push('## 1. 分级学习路径进度（P0–P4）');
  lines.push('');
  lines.push('| 路径 | 路径名称 | 已完成 / 总步数 | 完成率 |');
  lines.push('| :--- | :--- | :---: | :---: |');
  Object.values(pathMap).sort((a, b) => String(a.meta.path_id).localeCompare(String(b.meta.path_id))).forEach(p => {
    const done = p.steps.filter(s => APP_STATE.checkedSteps[s.path_id + '_' + s.step_order]).length;
    const pct = p.steps.length ? Math.round((done / p.steps.length) * 100) : 0;
    lines.push(`| ${p.meta.path_id} | ${p.meta.path_name} | ${done} / ${p.steps.length} | ${pct}% |`);
  });
  lines.push('');

  lines.push('## 2. 各模块诊断得分明细');
  lines.push('');
  lines.push('| 模块 | 标题 | 已答 / 题数 | 答对 | 正确率 | 状态 |');
  lines.push('| :--- | :--- | :---: | :---: | :---: | :--- |');
  const weakMods = [];
  allStudio.forEach(m => {
    const qs = quizzes.filter(q => q.moduleId === m.id);
    if (!qs.length) return;
    const ans = qs.filter(q => APP_STATE.quizAnswers[q.id] !== undefined);
    const ok = ans.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex);
    const pct = ans.length ? Math.round((ok.length / ans.length) * 100) : 0;
    let status = '未开始';
    if (ans.length > 0 && ok.length === qs.length) status = '已掌握';
    else if (ans.length > 0 && ok.length < ans.length) { status = '待复盘（存在错题）'; weakMods.push({ m, wrong: ans.length - ok.length, total: qs.length }); }
    else if (ans.length > 0) status = '进行中';
    lines.push(`| ${m.id} | ${m.title} | ${ans.length} / ${qs.length} | ${ok.length} | ${ans.length ? pct + '%' : '—'} | ${status} |`);
  });
  lines.push('');

  lines.push('## 3. 薄弱模块定向复盘建议');
  lines.push('');
  if (!weakMods.length) {
    if (answered.length === 0) {
      lines.push('- 尚未完成任何诊断题。建议先完成 **PR01–PR04 前导热身** 或直接进入「分层诊断题库」完成基础基线摸底。');
    } else {
      lines.push('- 当前已作答题目全部正确！建议继续推进未作答模块或切换到「完整推导（研究生深度）」模式挑战 L3 边界辨析题。');
    }
  } else {
    weakMods.forEach(({ m, wrong }) => {
      const prereqs = (m.connections && Array.isArray(m.connections.prereqs)) ? m.connections.prereqs.join('、') : '基础模块';
      lines.push(`- **${m.id} ${m.title}**（错 ${wrong} 题）：建议回到 ${m.id} 实时交互实验台复现边界反例，并重点核查前置依赖（${prereqs}）与第 ④ 标签页“典型误区排雷”。`);
    });
  }
  lines.push('');

  const filename = `math-physics-atlas-study-report-${dateStamp()}.md`;
  triggerBlobDownload(lines.join('\n'), 'text/markdown;charset=utf-8', filename);
  showToast(`已导出学习报告：${filename}`);
}

function exportProgressJson() {
  const version = getAppVersion().replace(/^v/, '');
  const payload = {
    schema: STORAGE_KEY,
    appVersion: version,
    exportedAt: new Date().toISOString(),
    theme: APP_STATE.theme,
    readingMode: APP_STATE.readingMode,
    checkedSteps: APP_STATE.checkedSteps,
    quizAnswers: APP_STATE.quizAnswers,
    bookmarks: APP_STATE.bookmarks || []
  };
  const filename = `math-physics-atlas-progress-${dateStamp()}.json`;
  triggerBlobDownload(JSON.stringify(payload, null, 2) + '\n', 'application/json;charset=utf-8', filename);
  showToast(`已导出进度备份：${filename}`);
}

function importProgressJson(file) {
  if (!file) return;
  if (file.size > 1024 * 1024) {
    showToast('导入失败：文件超过 1 MB 安全限制。', 'err');
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const parsed = JSON.parse(String(reader.result || ''));
      if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
        throw new Error('根节点必须是 JSON 对象');
      }
      const hasKnownKey = (
        parsed.schema === STORAGE_KEY ||
        'checkedSteps' in parsed ||
        'quizAnswers' in parsed ||
        'bookmarks' in parsed ||
        'readingMode' in parsed ||
        'theme' in parsed
      );
      if (!hasKnownKey) {
        throw new Error('未识别的进度备份文件（缺少 schema 或有效状态字段）');
      }
      const validStepKeys = new Set((ATLAS_DATA.paths || []).map(s => s.path_id + '_' + s.step_order));
      const validQuizIds = new Set((ATLAS_DATA.content.quizzes || []).map(q => q.id));
      const validBookmarkIds = new Set([
        ...getAllStudioItems().map(x => x.id),
        ...(ATLAS_DATA.nodes || []).map(n => n.node_id)
      ]);

      const hasChecked = 'checkedSteps' in parsed && parsed.checkedSteps !== undefined;
      const hasAnswers = 'quizAnswers' in parsed && parsed.quizAnswers !== undefined;
      const hasBookmarks = 'bookmarks' in parsed && parsed.bookmarks !== undefined;
      const nextChecked = {};
      const nextAnswers = {};
      const nextBookmarks = [];
      let stepCount = 0;
      let ansCount = 0;

      if (hasChecked) {
        if (!parsed.checkedSteps || typeof parsed.checkedSteps !== 'object' || Array.isArray(parsed.checkedSteps)) {
          throw new Error('checkedSteps 字段格式无效');
        }
        Object.keys(parsed.checkedSteps).forEach(k => {
          if (!FORBIDDEN_KEYS.has(k) && (!validStepKeys.size || validStepKeys.has(k)) && typeof parsed.checkedSteps[k] === 'boolean') {
            nextChecked[k] = parsed.checkedSteps[k];
            if (parsed.checkedSteps[k]) stepCount++;
          }
        });
      }
      if (hasAnswers) {
        if (!parsed.quizAnswers || typeof parsed.quizAnswers !== 'object' || Array.isArray(parsed.quizAnswers)) {
          throw new Error('quizAnswers 字段格式无效');
        }
        Object.keys(parsed.quizAnswers).forEach(k => {
          const v = parsed.quizAnswers[k];
          if (!FORBIDDEN_KEYS.has(k) && (!validQuizIds.size || validQuizIds.has(k)) && Number.isInteger(v) && v >= 0 && v <= 3) {
            nextAnswers[k] = v;
            ansCount++;
          }
        });
      }
      if (hasBookmarks) {
        if (!Array.isArray(parsed.bookmarks)) {
          throw new Error('bookmarks 字段格式无效');
        }
        const seen = new Set();
        parsed.bookmarks.forEach(item => {
          if (typeof item === 'string' && !FORBIDDEN_KEYS.has(item) && validBookmarkIds.has(item) && !seen.has(item)) {
            seen.add(item);
            nextBookmarks.push(item);
          }
        });
      }

      if (hasChecked) APP_STATE.checkedSteps = nextChecked;
      if (hasAnswers) APP_STATE.quizAnswers = nextAnswers;
      if (hasBookmarks) APP_STATE.bookmarks = nextBookmarks;
      if (parsed.theme === 'light' || parsed.theme === 'dark' || parsed.theme === 'auto') {
        applyTheme(parsed.theme);
      }
      if (parsed.readingMode === 'public' || parsed.readingMode === 'graduate') {
        setReadingMode(parsed.readingMode, false);
      }
      saveState();
      renderHub();
      if (currentView === 'graph') renderGraphInspector();
      if (currentView === 'quiz') renderQuizView();
      if (currentView === 'modules') renderModuleWorkspace();
      if (hasChecked || hasAnswers || hasBookmarks) {
        showToast(`进度导入成功：恢复 ${stepCount} 条路径打卡、${ansCount} 条答题与 ${nextBookmarks.length} 条书签。`, 'ok');
      } else {
        showToast('偏好设置导入成功（已有学习进度保持不变）。', 'ok');
      }
    } catch (err) {
      showToast('导入失败：JSON 备份格式校验未通过（' + (err && err.message ? err.message : '解析错误') + '）。', 'err');
    }
  };
  reader.onerror = () => showToast('导入失败：无法读取本地文件。', 'err');
  reader.readAsText(file, 'utf-8');
}

/* ---------------- BOOTSTRAP ---------------- */
window.addEventListener('DOMContentLoaded', () => {
  // Show localStorage fallback notice if storage threw during initial load
  renderStorageNotice();

  // Apply saved theme & reading depth mode
  applyTheme(APP_STATE.theme);
  setReadingMode(APP_STATE.readingMode, false);

  // Main tab navigation + ARIA roving tabindex keyboard arrow support
  const navTabs = Array.from(document.querySelectorAll('.nav-tab'));
  navTabs.forEach((btn, idx) => {
    btn.addEventListener('click', () => switchView(btn.dataset.view));
    btn.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft' || e.key === 'Home' || e.key === 'End') {
        e.preventDefault();
        let nextIdx = idx;
        if (e.key === 'ArrowRight') nextIdx = (idx + 1) % navTabs.length;
        else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + navTabs.length) % navTabs.length;
        else if (e.key === 'Home') nextIdx = 0;
        else if (e.key === 'End') nextIdx = navTabs.length - 1;
        switchView(navTabs[nextIdx].dataset.view);
        navTabs[nextIdx].focus();
      }
    });
  });

  // Topbar reading-depth buttons
  document.getElementById('btn-depth-public').addEventListener('click', () => setReadingMode('public', true, '#btn-depth-public'));
  document.getElementById('btn-depth-graduate').addEventListener('click', () => setReadingMode('graduate', true, '#btn-depth-graduate'));

  // Theme toggle
  document.getElementById('btn-theme-toggle').addEventListener('click', () => {
    const cur = document.documentElement.dataset.theme;
    const isDark = cur === 'dark' || (!cur && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    applyTheme(isDark ? 'light' : 'dark');
  });

  // Delegated handler for offline textbook chapter reader buttons
  document.addEventListener('click', (e) => {
    const trigger = e.target && e.target.closest ? e.target.closest('[data-open-chapter]') : null;
    if (trigger) {
      e.preventDefault();
      openChapterReader(trigger.dataset.openChapter, trigger);
    }
  });

  // Accessible Modal Drawer close, backdrop click, Escape key & Tab focus trap
  const modalBackdrop = document.getElementById('chapter-modal-backdrop');
  const modalDrawer = document.getElementById('chapter-modal');
  const modalCloseBtn = document.getElementById('btn-chapter-modal-close');
  if (modalCloseBtn) modalCloseBtn.addEventListener('click', closeChapterReader);
  if (modalBackdrop) {
    modalBackdrop.addEventListener('click', (e) => {
      if (e.target === modalBackdrop) closeChapterReader();
    });
  }
  document.addEventListener('keydown', (e) => {
    if (!modalBackdrop || modalBackdrop.hidden) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      closeChapterReader();
      return;
    }
    if (e.key === 'Tab' && modalDrawer) {
      const focusables = getFocusableIn(modalDrawer);
      if (!focusables.length) {
        e.preventDefault();
        modalDrawer.focus();
        return;
      }
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (!modalDrawer.contains(document.activeElement)) {
        e.preventDefault();
        (e.shiftKey ? last : first).focus();
      } else if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  // Offline export / backup / import handlers
  document.getElementById('btn-export-md').addEventListener('click', exportStudyReportMarkdown);
  const quizExportBtn = document.getElementById('btn-quiz-export-md');
  if (quizExportBtn) quizExportBtn.addEventListener('click', exportStudyReportMarkdown);
  document.getElementById('btn-export-json').addEventListener('click', exportProgressJson);
  const fileInput = document.getElementById('input-import-json');
  document.getElementById('btn-import-json').addEventListener('click', () => {
    fileInput.value = '';
    fileInput.click();
  });
  fileInput.addEventListener('change', () => {
    if (fileInput.files && fileInput.files[0]) importProgressJson(fileInput.files[0]);
  });

  // Reset buttons with destructive confirmation guard
  document.getElementById('btn-reset-paths').addEventListener('click', () => {
    if (!window.confirm('确定要重置全部学习路径打卡记录吗？此操作无法撤销（建议先导出 JSON 备份）。')) return;
    APP_STATE.checkedSteps = {};
    saveState();
    renderHub();
    showToast('已重置全部学习路径打卡记录。');
  });
  document.getElementById('btn-reset-quiz').addEventListener('click', () => {
    if (!window.confirm('确定要清空全部诊断题作答记录吗？此操作无法撤销（建议先导出 JSON 备份）。')) return;
    APP_STATE.quizAnswers = {};
    saveState();
    renderQuizView();
    renderHub();
    showToast('已清空全部诊断题作答记录。');
  });

  document.getElementById('ref-search').addEventListener('input', renderRefsView);

  initGraphControls();
  renderHub();
  renderRefsView();

  // Apply initial URL hash route if present
  applyHashRoute();
  window.addEventListener('hashchange', () => {
    applyHashRoute();
  });

  // Listen to OS dark mode changes when theme is auto
  if (window.matchMedia) {
    const mq = window.matchMedia('(prefers-color-scheme: dark)');
    const onMq = () => {
      if (APP_STATE.theme === 'auto') applyTheme('auto');
    };
    if (typeof mq.addEventListener === 'function') mq.addEventListener('change', onMq);
  }

  window.addEventListener('resize', () => {
    if (currentView === 'modules' && typeof activeLabRedraw === 'function') activeLabRedraw();
  });
});
