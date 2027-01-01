/* SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0 */
/* ============================================================================
 * Math-Physics Atlas (v3.0.0-rc.1)
 * Module 2: Curiosity-First & 4-Pillar Editorial Offline SPA Controller
 * - Zero network, localStorage key: mpa_oss_state_v1 (with graceful fallback)
 * - 4-Pillar Knowledge Backbone (PL1-PL4) + 3-Minute Curiosity Sparks + MSMS Route Builder
 * - 3-Layer Progressive Depth (spark / rigor / horizon) orthogonal to Strict Predict-First
 * - Zero-Shame Inline JIT Bridge Drawer (B01-B06) + Aha! Discovery Log
 * - 3-Level Semantic Zoom Knowledge Graph (4 Pillars -> 22 Units -> 54 Atoms) + 51 Shortcut Filter
 * - Live 3-Tier Socratic Quiz Hint Drawer & Misconception Diagnostics (tutor_hints.json)
 * - 16 POE Guided Interactive Labs (anti-spoiler gated before Predict) wrapping kernels.js
 * - Offline Markdown Chapter Reader Modal, Figure Lightbox, URL Hash Routing & Full JSON Backup
 * ============================================================================ */

const STORAGE_KEY = 'mpa_oss_state_v1';
const FORBIDDEN_KEYS = new Set(['__proto__', 'constructor', 'prototype']);
let storageUnavailable = false;
let storageNoticeDismissed = false;

function getAppVersion() {
  if (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.buildVersion) {
    return String(ATLAS_DATA.buildVersion);
  }
  return 'v3.0.0-rc.1';
}

function loadState() {
  const defaults = {
    checkedSteps: {},
    completedUnits: {},
    quizAnswers: {},
    bridgeQuizAnswers: {},
    poeAnswers: {},
    poeSkipped: {},
    bookmarks: [],
    discoveryLog: {},
    routePrefs: {
      background: 'high_school',
      mode: '2h_sprint',
      budget: 90,
      goal: 'M06',
      includeBranches: false
    },
    theme: 'auto',
    readingMode: 'public',
    depthLayer: 'spark',
    strictPredictMode: true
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
        if (parsed.completedUnits && typeof parsed.completedUnits === 'object') {
          Object.keys(parsed.completedUnits).forEach(k => {
            if (!FORBIDDEN_KEYS.has(k) && typeof parsed.completedUnits[k] === 'boolean') {
              defaults.completedUnits[k] = parsed.completedUnits[k];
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
        if (parsed.bridgeQuizAnswers && typeof parsed.bridgeQuizAnswers === 'object') {
          Object.keys(parsed.bridgeQuizAnswers).forEach(k => {
            const v = parsed.bridgeQuizAnswers[k];
            if (!FORBIDDEN_KEYS.has(k) && Number.isInteger(v) && v >= 0 && v <= 3) {
              defaults.bridgeQuizAnswers[k] = v;
            }
          });
        }
        if (parsed.poeAnswers && typeof parsed.poeAnswers === 'object') {
          Object.keys(parsed.poeAnswers).forEach(k => {
            const v = parsed.poeAnswers[k];
            if (!FORBIDDEN_KEYS.has(k) && Number.isInteger(v) && v >= 0 && v <= 3) {
              defaults.poeAnswers[k] = v;
            }
          });
        }
        if (parsed.poeSkipped && typeof parsed.poeSkipped === 'object') {
          Object.keys(parsed.poeSkipped).forEach(k => {
            if (!FORBIDDEN_KEYS.has(k) && typeof parsed.poeSkipped[k] === 'boolean') {
              defaults.poeSkipped[k] = parsed.poeSkipped[k];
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
        if (parsed.depthLayer === 'spark' || parsed.depthLayer === 'rigor' || parsed.depthLayer === 'horizon') {
          defaults.depthLayer = parsed.depthLayer;
        } else {
          defaults.depthLayer = defaults.readingMode === 'graduate' ? 'horizon' : 'spark';
        }
        if (typeof parsed.strictPredictMode === 'boolean') {
          defaults.strictPredictMode = parsed.strictPredictMode;
        }
        if (parsed.discoveryLog && typeof parsed.discoveryLog === 'object' && !Array.isArray(parsed.discoveryLog)) {
          Object.keys(parsed.discoveryLog).forEach(k => {
            if (!FORBIDDEN_KEYS.has(k) && typeof parsed.discoveryLog[k] === 'string') {
              const cleaned = parsed.discoveryLog[k].trim().slice(0, 600);
              if (cleaned) defaults.discoveryLog[k] = cleaned;
            }
          });
        }
        if (parsed.routePrefs && typeof parsed.routePrefs === 'object' && !Array.isArray(parsed.routePrefs)) {
          const rp = parsed.routePrefs;
          if (['high_school', 'undergrad_stem', 'grad_researcher', 'curious_public'].includes(rp.background)) {
            defaults.routePrefs.background = rp.background;
          }
          if (['15m_spark', '2h_sprint', 'full_mastery'].includes(rp.mode)) {
            defaults.routePrefs.mode = rp.mode;
          }
          const bud = Number(rp.budget);
          if (Number.isFinite(bud) && bud >= 15 && bud <= 600) {
            defaults.routePrefs.budget = Math.round(bud);
          }
          if (typeof rp.goal === 'string' && rp.goal.trim()) {
            defaults.routePrefs.goal = rp.goal.trim();
          }
          if (typeof rp.includeBranches === 'boolean') {
            defaults.routePrefs.includeBranches = rp.includeBranches;
          }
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
    <div><strong>本地存储当前受限（如无痕模式或禁用 localStorage）：</strong>本次会话的已学标记、打卡、书签与答题进度仅保存在内存中，关闭页面前请在底部展开「备份进度 (JSON)」导出保存。</div>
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
  hs_bridge:   { label: '高中桥接短课',   badge: 'badge-bridge',      colorVar: '--dom-bridge',      row: 0 },
  primer:      { label: '前导热身',      badge: 'badge-primer',      colorVar: '--dom-primer',      row: 1 },
  math:        { label: '数学基础',      badge: 'badge-math',        colorVar: '--dom-math',        row: 2 },
  physics:     { label: '经典与量子物理', badge: 'badge-physics',     colorVar: '--dom-physics',     row: 3 },
  measurement: { label: '科学测量进阶',  badge: 'badge-measurement', colorVar: '--dom-measurement', row: 4 },
  bridge:      { label: '跨学科大统一',  badge: 'badge-bridge',      colorVar: '--dom-bridge',      row: 5 }
};

function normalizeDomainKey(rawDomain) {
  const s = String(rawDomain || '').trim();
  if (s === '桥接短课' || s === 'hs_bridge') return 'hs_bridge';
  if (DOMAIN_META[s]) return s;
  return 'math';
}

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

function replaceBalancedBraceCommand(str, cmdNames, argCount, mapper) {
  let out = str;
  const nameSet = new Set(cmdNames);
  for (let pass = 0; pass < 6; pass++) {
    let changed = false;
    let res = '';
    let i = 0;
    while (i < out.length) {
      if (out[i] === '\\') {
        let j = i + 1;
        while (j < out.length && /[A-Za-z]/.test(out[j])) j++;
        const cmd = out.slice(i + 1, j);
        if (nameSet.has(cmd)) {
          let cursor = j;
          // Optional bracketed argument like \sqrt[n]{x}
          let optArg = null;
          if (cmd === 'sqrt' && out[cursor] === '[') {
            let bEnd = cursor + 1;
            while (bEnd < out.length && out[bEnd] !== ']') bEnd++;
            if (bEnd < out.length) {
              optArg = out.slice(cursor + 1, bEnd);
              cursor = bEnd + 1;
            }
          }
          const args = [];
          let ok = true;
          for (let a = 0; a < argCount; a++) {
            while (cursor < out.length && out[cursor] === ' ') cursor++;
            if (out[cursor] !== '{') { ok = false; break; }
            let depth = 1;
            let k = cursor + 1;
            while (k < out.length && depth > 0) {
              if (out[k] === '\\' && k + 1 < out.length) { k += 2; continue; }
              if (out[k] === '{') depth++;
              else if (out[k] === '}') depth--;
              k++;
            }
            if (depth !== 0) { ok = false; break; }
            args.push(out.slice(cursor + 1, k - 1));
            cursor = k;
          }
          if (ok) {
            res += mapper(cmd, args, optArg);
            i = cursor;
            changed = true;
            continue;
          }
        }
      }
      res += out[i];
      i++;
    }
    out = res;
    if (!changed) break;
  }
  return out;
}

function replaceBalancedParenScript(str, opChar, tagName) {
  let out = '';
  let i = 0;
  while (i < str.length) {
    if (str[i] === opChar && str[i + 1] === '(' && i > 0) {
      const prevCh = str[i - 1];
      const validBase = /[0-9A-Za-z\u0370-\u03ff√∫)\]‖|₀-₉\u0300-\u036f\u20d7]/.test(prevCh) ||
        (prevCh === '>' && (out.endsWith('</sub>') || out.endsWith('</sup>')));
      if (validBase) {
        let depth = 1;
        let j = i + 2;
        while (j < str.length && depth > 0) {
          if (str[j] === '(') depth++;
          else if (str[j] === ')') depth--;
          j++;
        }
        if (depth === 0) {
          const inner = str.slice(i + 2, j - 1);
          out += `<${tagName}>${inner}</${tagName}>`;
          i = j;
          continue;
        }
      }
    }
    out += str[i];
    i++;
  }
  return out;
}

function applyMathAccent(inner, combiningMark) {
  const s = String(inner || '').trim();
  if (!s) return '';
  if (s.length === 1) return s + combiningMark;
  if (/^[A-Za-z\u0370-\u03ff](?:[_^<]|$)/.test(s)) {
    return s[0] + combiningMark + s.slice(1);
  }
  return s + combiningMark;
}

const MATH_SYM_MAP = {
  // Trigonometric, hyperbolic, logarithmic & algebraic operators
  sin: 'sin', cos: 'cos', tan: 'tan', cot: 'cot', sec: 'sec', csc: 'csc',
  sinh: 'sinh', cosh: 'cosh', tanh: 'tanh', arcsin: 'arcsin', arccos: 'arccos', arctan: 'arctan',
  ln: 'ln', log: 'log', exp: 'exp', det: 'det', tr: 'tr', Tr: 'Tr',
  max: 'max', min: 'min', sup: 'sup', inf: 'inf', lim: 'lim', limsup: 'limsup', liminf: 'liminf',
  arg: 'arg', argmax: 'argmax', argmin: 'argmin', Re: 'Re', Im: 'Im',
  Var: 'Var', Cov: 'Cov', Std: 'Std', Pr: 'Pr',
  rank: 'rank', diag: 'diag', span: 'span', ker: 'ker',
  mod: 'mod', bmod: 'mod', gcd: 'gcd', lcm: 'lcm', sgn: 'sgn', sinc: 'sinc', erf: 'erf', erfc: 'erfc',
  // Delimiters & ellipsis
  langle: '⟨', rangle: '⟩', mid: '|', vert: '|', Vert: '‖',
  lfloor: '⌊', rfloor: '⌋', lceil: '⌈', rceil: '⌉',
  dots: '…', ldots: '…', cdots: '⋯', vdots: '⋮', ddots: '⋱',
  // Arrows
  implies: '⇒', impliedby: '⇐', iff: '⇔',
  longrightarrow: '⟶', longleftarrow: '⟵', longleftrightarrow: '⟷',
  Longrightarrow: '⟹', Longleftarrow: '⟸', Longleftrightarrow: '⟺',
  leftrightarrow: '↔', Leftrightarrow: '⇔', Rightarrow: '⇒', Leftarrow: '⇐',
  mapsto: '↦', to: '→', rightarrow: '→', leftarrow: '←',
  uparrow: '↑', downarrow: '↓', updownarrow: '↕',
  // Calculus, sets, logic & relations
  sum: '∑', prod: '∏', int: '∫', oint: '∮', iint: '∬', iiint: '∭',
  nabla: '∇', partial: '∂', infty: '∞', propto: '∝',
  dagger: '†', circ: '∘', ll: '≪', gg: '≫',
  oplus: '⊕', otimes: '⊗', setminus: '∖', neg: '¬',
  cap: '∩', cup: '∪', subset: '⊂', subseteq: '⊆', supset: '⊃', supseteq: '⊇',
  in: '∈', notin: '∉', forall: '∀', exists: '∃', emptyset: '∅', varnothing: '∅',
  land: '∧', lor: '∨', wedge: '∧', vee: '∨', perp: '⊥', parallel: '∥',
  approx: '≈', equiv: '≡', sim: '∼', simeq: '≃', cong: '≅',
  neq: '≠', ne: '≠', le: '≤', leq: '≤', ge: '≥', geq: '≥',
  gtrsim: '≳', lesssim: '≲',
  pm: '±', mp: '∓', times: '×', cdot: '·', div: '÷', star: '⋆', ast: '∗', bullet: '•',
  hbar: 'ℏ', ell: 'ℓ', aleph: 'ℵ', prime: '′', angle: '∠', triangle: '△', degree: '°', colon: ':',
  // Layout & sizing no-ops
  displaystyle: '', textstyle: '', scriptstyle: '',
  big: '', Big: '', bigg: '', Bigg: '', left: '', right: '',
  limits: '', nolimits: '', nonumber: '', notag: '',
  // Lowercase & uppercase Greek
  alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ',
  epsilon: 'ε', varepsilon: 'ε', zeta: 'ζ', eta: 'η',
  theta: 'θ', vartheta: 'ϑ', iota: 'ι', kappa: 'κ',
  lambda: 'λ', mu: 'μ', nu: 'ν', xi: 'ξ', omicron: 'ο',
  pi: 'π', varpi: 'ϖ', rho: 'ρ', varrho: 'ϱ',
  sigma: 'σ', varsigma: 'ς', tau: 'τ', upsilon: 'υ',
  phi: 'φ', varphi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω',
  Gamma: 'Γ', Delta: 'Δ', Theta: 'Θ', Lambda: 'Λ', Xi: 'Ξ',
  Pi: 'Π', Sigma: 'Σ', Upsilon: 'Υ', Phi: 'Φ', Psi: 'Ψ', Omega: 'Ω'
};

const MATH_ACCENT_MARKS = {
  hat: '\u0302', widehat: '\u0302',
  bar: '\u0304', overline: '\u0304',
  tilde: '\u0303', widetilde: '\u0303',
  vec: '\u20d7',
  dot: '\u0307',
  ddot: '\u0308'
};

function formatMathHtml(str) {
  let out = esc(str);

  // Protect URLs, file paths, and 3+-part snake_case technical identifiers from script rules
  const protectedTokens = [];
  const stashProt = (m) => {
    const idx = protectedTokens.length;
    protectedTokens.push(m);
    return `\u0001MPROT${idx}\u0001`;
  };
  out = out.replace(/https?:\/\/[^\s<>"')]+/g, stashProt);
  out = out.replace(/(?:\.\.?\/|(?:src|data|textbook|assets|dist|tests|scripts)\/)[A-Za-z0-9_./-]+/g, stashProt);
  out = out.replace(/(?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_-]+\.(?:svg|png|jpg|jpeg|gif|webp|md|json|csv|tsv|html|css|js|py|pdf|txt|tmpl)\b/gi, stashProt);
  out = out.replace(/\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+){2,}\b/g, stashProt);

  // 1) Matrix environments -> bracketed [row1; row2]
  out = out.replace(/\\begin\{([pbvBV]?matrix)\}([\s\S]*?)\\end\{\1\}/g, (_m, env, body) => {
    const rows = body.trim().split(/\\\\(?:\s*\[[^\]]*\])?/).map(r =>
      r.trim().split(/\s*&amp;\s*/).map(c => c.trim()).filter(Boolean).join(', ')
    ).filter(Boolean);
    const openB = env === 'vmatrix' ? '|' : (env === 'Vmatrix' ? '‖' : '[');
    const closeB = env === 'vmatrix' ? '|' : (env === 'Vmatrix' ? '‖' : ']');
    return `${openB}${rows.join('; ')}${closeB}`;
  });

  // 2) Spacing commands (\, \; \! \quad \qquad \ )
  out = out.replace(/\\[,;!]/g, '\u2009');
  out = out.replace(/\\(?:quad|qquad)(?![A-Za-z])/g, ' ');
  out = out.replace(/\\ /g, ' ');

  // 3) Expand symbols & operators BEFORE stripping \text/\mathbf/\boldsymbol so \cdot\text{s} never glues
  out = out.replace(/\\([A-Za-z]+)(?![A-Za-z])/g, (m, name) => (
    Object.prototype.hasOwnProperty.call(MATH_SYM_MAP, name) ? MATH_SYM_MAP[name] : m
  ));

  // 4) Strip font/text wrappers with balanced braces so \hat{\mathbf{n}} & \dot{\boldsymbol{\xi}} simplify cleanly
  out = replaceBalancedBraceCommand(
    out,
    ['text', 'mathrm', 'textrm', 'mathbf', 'boldsymbol', 'operatorname', 'mathcal', 'mathbb', 'mathsf', 'mathit', 'mbox', 'boxed'],
    1,
    (_cmd, args) => args[0]
  );

  // 5) Preserve math accents (braced & unbraced single-char)
  out = replaceBalancedBraceCommand(
    out,
    ['hat', 'widehat', 'bar', 'overline', 'tilde', 'widetilde', 'vec', 'dot', 'ddot'],
    1,
    (cmd, args) => applyMathAccent(args[0], MATH_ACCENT_MARKS[cmd] || '')
  );
  out = out.replace(/\\(hat|bar|tilde|vec|dot|ddot)(?![A-Za-z])\s+([A-Za-z\u0370-\u03ff])/g, (_m, cmd, ch) => (
    ch + (MATH_ACCENT_MARKS[cmd] || '')
  ));

  // 6) Structural commands: \underbrace{a}_{b}, \xrightarrow{x}, \sqrt, \d?frac{n}{d}
  out = replaceBalancedBraceCommand(out, ['underbrace'], 1, (_cmd, args) => `\u0002UBR${args[0]}\u0003`);
  out = out.replace(/\u0002UBR([\s\S]*?)\u0003_\{([^{}]*)\}/g, '$1 ($2)');
  out = out.replace(/\u0002UBR([\s\S]*?)\u0003/g, '$1');

  out = replaceBalancedBraceCommand(out, ['xrightarrow'], 1, (_cmd, args) => {
    const lbl = (args[0] || '').trim();
    return lbl ? `→<sup>${lbl}</sup>` : '→';
  });
  out = replaceBalancedBraceCommand(out, ['sqrt'], 1, (_cmd, args, optArg) => (
    optArg ? `<sup>${optArg}</sup>√(${args[0]})` : `√(${args[0]})`
  ));
  out = replaceBalancedBraceCommand(out, ['frac', 'dfrac', 'tfrac'], 2, (_cmd, args) => `(${args[0]})/(${args[1]})`);

  // 7) Escaped math punctuation before brace script scanning
  out = out.replace(/\\%/g, '%');
  out = out.replace(/\\\|/g, '‖');
  out = out.replace(/\\\{/g, '\u0002LBR\u0003').replace(/\\\}/g, '\u0002RBR\u0003');
  out = out.replace(/\\\\/g, '; ');

  // 8) Balanced braced subscripts and superscripts
  out = replaceBalancedMathScript(out, '_', 'sub');
  out = replaceBalancedMathScript(out, '^', 'sup');
  out = out.replace(/\u0002LBR\u0003/g, '{').replace(/\u0002RBR\u0003/g, '}');

  // 9) Balanced parenthesized scripts: t_(1/2), x^(n+1), e^(i(ωt+φ)), ∫_(-∞)^∞
  out = replaceBalancedParenScript(out, '_', 'sub');
  out = replaceBalancedParenScript(out, '^', 'sup');

  // 10) Special Unicode integral lower limit ∫₀^L, ∫₀^π, ∫₀^∞
  out = out.replace(/∫₀\^([−\-+]?(?:[0-9]+(?:\.[0-9]+)?|[A-Za-z\u0370-\u03ff∞]+))/g, '∫<sub>0</sub><sup>$1</sup>');
  out = out.replace(/∫₀\^\(([^)]+)\)/g, '∫<sub>0</sub><sup>$1</sup>');

  // 11) Bare ASCII superscripts & subscripts (running tag-aware passes so HTML tags are never touched)
  out = out.replace(
    /((?:[0-9A-Za-z\u0370-\u03ff√∫)\]‖|\u2080-\u209c\u1d62-\u1d65\u2c7c\u0300-\u036f\u20d7]|<\/sub>))\^([−\-+]?(?:[0-9]+(?:\.[0-9]+)?|[A-Za-z\u0370-\u03ff∞†∗]+))/g,
    '$1<sup>$2</sup>'
  );
  out = out.replace(
    /((?:[A-Za-z\u0370-\u03ffℏℓ‖|∫\u0300-\u036f\u20d7]|<\/sup>))_([+−\-±]|[0-9]+|[A-Za-z\u0370-\u03ff][A-Za-z0-9\u0370-\u03ff]{0,7})(?![A-Za-z0-9_])/g,
    '$1<sub>$2</sub>'
  );
  // Second superscript pass in case subscript created </sub>^... (e.g. ∫_a^b, x_i^2)
  out = out.replace(
    /(<\/sub>)\^([−\-+]?(?:[0-9]+(?:\.[0-9]+)?|[A-Za-z\u0370-\u03ff∞†∗]+))/g,
    '$1<sup>$2</sup>'
  );

  // Restore protected URLs, file paths, and identifiers
  out = out.replace(/\u0001MPROT(\d+)\u0001/g, (_m, idx) => protectedTokens[Number(idx)] ?? '');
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

/* ---------------- DATA ACCESSORS: BRIDGES, GUIDES, PRIMERS, MODULES, MEDIA ---------------- */
function getBridges() {
  if (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.bridges) {
    if (Array.isArray(ATLAS_DATA.bridges)) return ATLAS_DATA.bridges;
    if (Array.isArray(ATLAS_DATA.bridges.bridges)) return ATLAS_DATA.bridges.bridges;
  }
  return [];
}

function getLessonGuide(unitId) {
  if (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.lessonGuides) {
    if (ATLAS_DATA.lessonGuides[unitId]) return ATLAS_DATA.lessonGuides[unitId];
    if (ATLAS_DATA.lessonGuides.units && ATLAS_DATA.lessonGuides.units[unitId]) {
      return ATLAS_DATA.lessonGuides.units[unitId];
    }
  }
  return null;
}

function getMediaList() {
  if (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.media) {
    if (Array.isArray(ATLAS_DATA.media)) return ATLAS_DATA.media;
    if (Array.isArray(ATLAS_DATA.media.items)) return ATLAS_DATA.media.items;
  }
  return [];
}

function getMediaMap() {
  const map = {};
  getMediaList().forEach(it => {
    if (it && it.id) map[it.id] = it;
    if (it && it.local_path) map[normalizeDocPath(it.local_path)] = it;
  });
  return map;
}

function normalizeAssetPath(rawSrc) {
  let s = String(rawSrc || '').trim();
  try { s = decodeURIComponent(s); } catch (e) {}
  s = s.replace(/\\/g, '/');
  const idx = s.indexOf('assets/');
  if (idx >= 0) return s.slice(idx);
  return s.replace(/^(\.\.\/)+/, '').replace(/^\.\//, '');
}

function getMediaDataUri(idOrPath) {
  if (!idOrPath || typeof ATLAS_DATA === 'undefined' || !ATLAS_DATA) return '';
  const uris = ATLAS_DATA.mediaDataUris || {};
  if (uris[idOrPath]) return uris[idOrPath];
  const norm = normalizeAssetPath(idOrPath);
  if (uris[norm]) return uris[norm];
  const list = getMediaList();
  const baseName = norm.split('/').pop();
  const found = list.find(it =>
    it.id === idOrPath ||
    normalizeDocPath(it.local_path) === norm ||
    (baseName && normalizeDocPath(it.local_path).endsWith('/' + baseName))
  );
  if (found) {
    return uris[found.id] || uris[found.local_path] || uris[normalizeDocPath(found.local_path)] || '';
  }
  return '';
}

function getMediaMeta(idOrPath) {
  if (!idOrPath) return null;
  const norm = normalizeAssetPath(idOrPath);
  const baseName = norm.split('/').pop();
  return getMediaList().find(it =>
    it.id === idOrPath ||
    normalizeDocPath(it.local_path) === norm ||
    (baseName && normalizeDocPath(it.local_path).endsWith('/' + baseName))
  ) || null;
}

function pickLeadFigureId(unitId, figureIds) {
  const fids = Array.isArray(figureIds) ? figureIds : [];
  if (!fids.length) {
    const fallback = getMediaList().find(it => Array.isArray(it.units) && it.units.includes(unitId));
    return fallback ? fallback.id : '';
  }
  const lowId = String(unitId || '').toLowerCase();
  const exactOwn = fids.find(fid => fid.includes(lowId) && fid !== 'diag_hs_to_grad_roadmap');
  if (exactOwn && getMediaDataUri(exactOwn)) return exactOwn;
  const nonGeneric = fids.find(fid => fid !== 'diag_hs_to_grad_roadmap' && getMediaDataUri(fid));
  if (nonGeneric) return nonGeneric;
  return fids.find(fid => getMediaDataUri(fid)) || fids[0];
}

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
    derivationSteps: [],
    workedExamples: [],
    applicability: [],
    pitfalls: [],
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
    intuition: '离散世界有两条不可逾越的硬边界：数值求导受“截断误差 vs 浮点舍入”U 型谷底约束，而离散采样受严格奈奎斯特不等式 f_s > 2 f_max 约束。',
    coreEquations: [],
    derivationSteps: [],
    workedExamples: [],
    applicability: [],
    pitfalls: [],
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
    intuition: '独立输入的不确定度按灵敏度平方加权求和（GUM）；SD 刻画个体数据的自然离散，SEM 与 95% CI 刻画样本均值估计精度。',
    coreEquations: [],
    derivationSteps: [],
    workedExamples: [],
    applicability: [],
    pitfalls: [],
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
    intuition: 'p 值是在“原假设为真”条件下看到极端数据的概率，而不是“原假设为真的概率”；在低先验探索与多重检验中必须结合基础率与校正判断。',
    coreEquations: [],
    derivationSteps: [],
    workedExamples: [],
    applicability: [],
    pitfalls: [],
    connections: { prereqs: ['PR03'], next: ['M05', 'M11'] },
    textbookFile: 'textbook/primers/PR04_科学可复现性与统计直觉防坑.md'
  }
];

const FALLBACK_TEXTBOOK_FILES = [
  { ch: '00', title: '前言与全书符号、SI 单位及阅读深度导航约定', path: 'textbook/00_前言与全书符号约定.md', mods: '全局约定' },
  { ch: 'B01', title: '高中桥接 B01：向量点积与矩阵乘法入门', path: 'textbook/bridges/B01_向量点积与矩阵乘法入门.md', mods: 'B01' },
  { ch: 'B02', title: '高中桥接 B02：极限、导数、定积分与偏导数入门', path: 'textbook/bridges/B02_极限导数定积分与偏导数入门.md', mods: 'B02' },
  { ch: 'B03', title: '高中桥接 B03：虚数、复平面与欧拉公式入门', path: 'textbook/bridges/B03_虚数复平面与欧拉公式入门.md', mods: 'B03' },
  { ch: 'B04', title: '高中桥接 B04：随机变量、期望、方差与贝叶斯入门', path: 'textbook/bridges/B04_随机变量期望方差与贝叶斯入门.md', mods: 'B04' },
  { ch: 'B05', title: '高中桥接 B05：常微分方程与解曲线入门', path: 'textbook/bridges/B05_常微分方程与解曲线入门.md', mods: 'B05' },
  { ch: 'B06', title: '高中桥接 B06：简谐波、相量、势能与场入门', path: 'textbook/bridges/B06_简谐波相量势能与场入门.md', mods: 'B06' },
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

function getAllReadableItems() {
  return [...getBridges(), ...getAllStudioItems()];
}

function getTextbookFiles() {
  if (ATLAS_DATA && Array.isArray(ATLAS_DATA.textbookFiles) && ATLAS_DATA.textbookFiles.length) {
    return ATLAS_DATA.textbookFiles;
  }
  return FALLBACK_TEXTBOOK_FILES;
}

/* ---------------- V3 ARCHITECTURE, SPARKS & SOCRATIC HINT ACCESSORS ---------------- */
function getCurriculumArchitecture() {
  return (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.curriculumArchitecture) || null;
}

function getPillars() {
  const ca = getCurriculumArchitecture();
  return (ca && Array.isArray(ca.pillars)) ? ca.pillars : [];
}

function getUnitRegistry() {
  const ca = getCurriculumArchitecture();
  return (ca && ca.unitRegistry && typeof ca.unitRegistry === 'object') ? ca.unitRegistry : {};
}

function getCuriositySparks() {
  const ca = getCurriculumArchitecture();
  return (ca && Array.isArray(ca.curiositySparks)) ? ca.curiositySparks : [];
}

function getSparkForUnit(unitId) {
  return getCuriositySparks().find(s => s.unitId === unitId) || null;
}

function getJitBridgeRules() {
  const ca = getCurriculumArchitecture();
  return (ca && Array.isArray(ca.jitBridgeRules)) ? ca.jitBridgeRules : [];
}

function getDirectJitBridgeIds(unitId) {
  const reg = getUnitRegistry()[unitId];
  const ids = [];
  if (reg && Array.isArray(reg.directBridges)) {
    reg.directBridges.forEach(bid => { if (!ids.includes(bid)) ids.push(bid); });
  }
  getJitBridgeRules().forEach(r => {
    if (Array.isArray(r.directTriggerUnits) && r.directTriggerUnits.includes(unitId) && !ids.includes(r.bridgeId)) {
      ids.push(r.bridgeId);
    }
  });
  return ids;
}

function getTransitiveShortcutKeySet() {
  const ca = getCurriculumArchitecture();
  const list = (ca && ca.transitiveShortcuts && Array.isArray(ca.transitiveShortcuts.edges))
    ? ca.transitiveShortcuts.edges
    : [];
  const s = new Set();
  list.forEach(e => {
    if (e && e.source_id && e.target_id) {
      s.add(`${e.source_id}|${e.target_id}|${e.relation_type || ''}`);
      s.add(`${e.source_id}|${e.target_id}`);
    }
  });
  return s;
}

function getTutorHintForQuiz(quizId) {
  if (typeof ATLAS_DATA !== 'undefined' && ATLAS_DATA && ATLAS_DATA.tutorHints && ATLAS_DATA.tutorHints[quizId]) {
    return ATLAS_DATA.tutorHints[quizId];
  }
  return null;
}

function scrollToHomeSection(secId) {
  const el = document.getElementById(secId);
  if (!el) return;
  const prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  el.scrollIntoView({ behavior: prefersReduced ? 'auto' : 'smooth', block: 'start' });
}
window.scrollToHomeSection = scrollToHomeSection;

function saveDiscoveryNote(unitId, rawText) {
  if (!unitId || FORBIDDEN_KEYS.has(unitId)) return;
  if (!APP_STATE.discoveryLog || typeof APP_STATE.discoveryLog !== 'object') {
    APP_STATE.discoveryLog = {};
  }
  const cleaned = String(rawText || '').trim().slice(0, 600);
  if (cleaned) {
    APP_STATE.discoveryLog[unitId] = cleaned;
    showToast(`已保存 ${unitId} 的 Aha! 发现笔记 ✓`);
  } else {
    delete APP_STATE.discoveryLog[unitId];
    showToast(`已清空 ${unitId} 的发现笔记`);
  }
  saveState();
  if (currentView === 'hub') renderHub();
}
window.saveDiscoveryNote = saveDiscoveryNote;

/* ---------------- BOOKMARKS & LEARNED STATE ---------------- */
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
  if (currentView === 'hub') renderHub();
  if (currentView === 'graph') renderGraphInspector();
  if (currentView === 'modules') renderModuleWorkspace();
  showToast(added ? `已收藏书签：${id}` : `已取消收藏：${id}`);
  if (restoreFocusSelector) {
    const el = document.querySelector(restoreFocusSelector);
    if (el) el.focus();
  }
}
window.toggleBookmark = toggleBookmark;

function isUnitCompleted(id) {
  return !!(APP_STATE.completedUnits && APP_STATE.completedUnits[id]);
}

function toggleUnitCompleted(id, restoreFocusSelector = null) {
  if (!id || FORBIDDEN_KEYS.has(id)) return;
  if (!APP_STATE.completedUnits) APP_STATE.completedUnits = {};
  const next = !APP_STATE.completedUnits[id];
  APP_STATE.completedUnits[id] = next;
  saveState();
  if (currentView === 'modules') renderModuleWorkspace();
  if (currentView === 'hub') renderHub();
  showToast(next ? `已标记 ${id} 为已学 ✓` : `已取消 ${id} 的已学标记`);
  if (restoreFocusSelector) {
    const el = document.querySelector(restoreFocusSelector);
    if (el) el.focus();
  }
}
window.toggleUnitCompleted = toggleUnitCompleted;

function openBookmarkedTarget(id) {
  const bridge = getBridges().find(b => b.id === id);
  if (bridge) {
    openBridge(bridge.id);
    return;
  }
  const studio = getAllStudioItems().find(x => x.id === id);
  if (studio) {
    openModule(studio.id);
    return;
  }
  const node = (ATLAS_DATA.nodes || []).find(n => n.node_id === id);
  if (node) {
    GRAPH_STATE.selectedNodeId = node.node_id;
    GRAPH_STATE.zoomLevel = 'atom';
    switchView('graph');
    return;
  }
  showToast(`未找到对应书签目标：${id}`, 'err');
}
window.openBookmarkedTarget = openBookmarkedTarget;

/* ---------------- ACCESSIBLE FIGURE LIGHTBOX ---------------- */
let lastLightboxTrigger = null;
const LIGHTBOX_ZOOM_STEPS = [100, 150, 200, 250];
let lightboxZoomPct = 100;

function setLightboxZoom(pct) {
  const clamped = LIGHTBOX_ZOOM_STEPS.reduce((best, step) => (
    Math.abs(step - pct) < Math.abs(best - pct) ? step : best
  ), 100);
  lightboxZoomPct = clamped;
  const imgEl = document.getElementById('lightbox-img');
  const matEl = document.getElementById('lightbox-img-mat');
  const resetBtn = document.getElementById('btn-lightbox-zoom-reset');
  const outBtn = document.getElementById('btn-lightbox-zoom-out');
  const inBtn = document.getElementById('btn-lightbox-zoom-in');
  if (imgEl) {
    if (clamped === 100) {
      imgEl.style.width = '';
      imgEl.style.maxWidth = '';
      imgEl.style.maxHeight = '';
    } else {
      imgEl.style.width = `${clamped}%`;
      imgEl.style.maxWidth = 'none';
      imgEl.style.maxHeight = 'none';
    }
  }
  if (matEl) {
    matEl.classList.toggle('is-zoomed', clamped > 100);
    if (clamped === 100) {
      matEl.scrollLeft = 0;
      matEl.scrollTop = 0;
    }
  }
  if (resetBtn) {
    resetBtn.textContent = `${clamped}%`;
    resetBtn.setAttribute('aria-label', `当前缩放 ${clamped}%，点击重置为 100%`);
  }
  if (outBtn) outBtn.disabled = clamped <= LIGHTBOX_ZOOM_STEPS[0];
  if (inBtn) inBtn.disabled = clamped >= LIGHTBOX_ZOOM_STEPS[LIGHTBOX_ZOOM_STEPS.length - 1];
}

function stepLightboxZoom(delta) {
  const idx = LIGHTBOX_ZOOM_STEPS.indexOf(lightboxZoomPct);
  const nextIdx = Math.max(0, Math.min(LIGHTBOX_ZOOM_STEPS.length - 1, (idx < 0 ? 0 : idx) + delta));
  setLightboxZoom(LIGHTBOX_ZOOM_STEPS[nextIdx]);
}

function openFigureLightbox(idOrPath, fallbackAlt = '', triggerEl = null) {
  const backdrop = document.getElementById('figure-lightbox-backdrop');
  const dialog = document.getElementById('figure-lightbox');
  const imgEl = document.getElementById('lightbox-img');
  const titleEl = document.getElementById('lightbox-title');
  const capEl = document.getElementById('lightbox-caption');
  const ptsEl = document.getElementById('lightbox-points');
  const metaEl = document.getElementById('lightbox-meta');
  if (!backdrop || !dialog || !imgEl) return;

  const uri = getMediaDataUri(idOrPath);
  if (!uri) {
    showToast('当前图片资源未内嵌，无法放大预览。', 'err');
    return;
  }
  const meta = getMediaMeta(idOrPath);
  if (backdrop.hidden) {
    lastLightboxTrigger = triggerEl || document.activeElement;
  }

  imgEl.src = uri;
  imgEl.alt = (meta && meta.caption_zh) ? meta.caption_zh : (fallbackAlt || String(idOrPath));
  setLightboxZoom(100);
  titleEl.textContent = meta ? `图示放大 · ${meta.id}` : '图示放大查看';
  capEl.innerHTML = meta && meta.caption_zh ? formatMathHtml(meta.caption_zh) : esc(fallbackAlt || '');

  if (meta && Array.isArray(meta.observation_points_zh) && meta.observation_points_zh.length) {
    ptsEl.innerHTML = `<strong>看图要点：</strong><ul>${meta.observation_points_zh.map(p => `<li>${formatMathHtml(p)}</li>`).join('')}</ul>`;
  } else {
    ptsEl.innerHTML = '';
  }

  if (meta) {
    const isOrig = meta.source_type === 'original_svg' || meta.source_type === 'original_diagram';
    const srcLabel = isOrig ? '原创教学图示' : 'Wikimedia Commons 公开科学素材';
    const licHtml = meta.license_url
      ? `<a href="${esc(meta.license_url)}" target="_blank" rel="noopener noreferrer">${esc(meta.license)}</a>`
      : esc(meta.license || '');
    const pageHtml = meta.source_url
      ? ` · <a href="${esc(meta.source_url)}" target="_blank" rel="noopener noreferrer">查看原始页面 ↗</a>`
      : '';
    metaEl.innerHTML = `${srcLabel} · 作者：${esc(meta.author || 'Math-Physics Atlas')} · 许可：${licHtml}${pageHtml}`;
  } else {
    metaEl.innerHTML = '';
  }

  backdrop.hidden = false;
  document.body.style.overflow = 'hidden';
  const closeBtn = document.getElementById('btn-lightbox-close');
  if (closeBtn) closeBtn.focus();
  else dialog.focus();
}
window.openFigureLightbox = openFigureLightbox;

function closeFigureLightbox() {
  const backdrop = document.getElementById('figure-lightbox-backdrop');
  if (!backdrop || backdrop.hidden) return;
  backdrop.hidden = true;
  const imgEl = document.getElementById('lightbox-img');
  if (imgEl) imgEl.removeAttribute('src');
  setLightboxZoom(100);
  const chBackdrop = document.getElementById('chapter-modal-backdrop');
  if (!chBackdrop || chBackdrop.hidden) {
    document.body.style.overflow = '';
  }
  if (lastLightboxTrigger && typeof lastLightboxTrigger.focus === 'function' && document.contains(lastLightboxTrigger)) {
    lastLightboxTrigger.focus();
  }
  lastLightboxTrigger = null;
}
window.closeFigureLightbox = closeFigureLightbox;

function renderFigureCard(figId) {
  const uri = getMediaDataUri(figId);
  const meta = getMediaMeta(figId);
  if (!uri || !meta) return '';
  const isOrig = meta.source_type === 'original_svg' || meta.source_type === 'original_diagram';
  const srcLabel = isOrig ? '原创图示' : 'Wikimedia Commons';
  const licHtml = meta.license_url
    ? `<a href="${esc(meta.license_url)}" target="_blank" rel="noopener noreferrer">${esc(meta.license)}</a>`
    : esc(meta.license || '');
  const srcLink = meta.source_url
    ? `<a href="${esc(meta.source_url)}" target="_blank" rel="noopener noreferrer">源页面 ↗</a>`
    : '';
  const obsPoints = Array.isArray(meta.observation_points_zh) ? meta.observation_points_zh : [];
  return `<figure class="atlas-figure">
    <div class="atlas-figure-stage" data-lightbox-id="${esc(meta.id)}" role="button" tabindex="0" aria-label="点击放大查看图示：${esc(meta.caption_zh || meta.id)}">
      <img src="${uri}" alt="${esc(meta.caption_zh || meta.id)}" loading="lazy">
      <button type="button" class="figure-zoom-btn" data-lightbox-id="${esc(meta.id)}" aria-label="放大查看 ${esc(meta.id)}">放大看图 ⤢</button>
    </div>
    <figcaption class="atlas-figure-caption">
      <div class="figure-cap-text">${formatMathHtml(meta.caption_zh || meta.id)}</div>
      ${obsPoints.length ? `<div class="figure-obs-box">
        <div class="figure-obs-title">看图要点</div>
        <ul>${obsPoints.map(pt => `<li>${formatMathHtml(pt)}</li>`).join('')}</ul>
      </div>` : ''}
      <div class="figure-attr">
        <span class="badge">${esc(srcLabel)}</span>
        <span>作者：${esc(meta.author || 'Math-Physics Atlas')}</span>
        <span>许可：${licHtml}</span>
        ${srcLink}
      </div>
    </figcaption>
  </figure>`;
}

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

function renderMarkdownImageBlock(altText, rawSrc) {
  const uri = getMediaDataUri(rawSrc);
  const meta = getMediaMeta(rawSrc);
  const caption = altText || (meta && meta.caption_zh) || rawSrc;
  if (!uri) {
    return `<p style="font-size:12.5px;color:var(--color-text-muted);">[图示：${esc(caption)}（<code>${esc(rawSrc)}</code>）]</p>`;
  }
  const lid = meta ? meta.id : normalizeAssetPath(rawSrc);
  return `<figure class="md-reader-figure">
    <div class="md-reader-figure-stage" data-lightbox-id="${esc(lid)}" data-lightbox-alt="${esc(caption)}" role="button" tabindex="0" aria-label="点击放大查看：${esc(caption)}">
      <img src="${uri}" alt="${esc(caption)}" loading="lazy">
    </div>
    <figcaption>${formatMathHtml(caption)}</figcaption>
  </figure>`;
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
  // 1) Inline code spans first
  s = s.replace(/`([^`]+)`/g, (_m, code) => stash(`<code>${esc(code)}</code>`));
  // 2) Inline Markdown images ![alt](src) resolved against ATLAS_DATA.mediaDataUris
  s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (_m, alt, src) => {
    const uri = getMediaDataUri(src);
    if (uri) {
      const meta = getMediaMeta(src);
      const lid = meta ? meta.id : normalizeAssetPath(src);
      return stash(`<span class="md-reader-figure-stage" style="display:inline-block;padding:8px;border-radius:8px;margin:4px 0;" data-lightbox-id="${esc(lid)}" data-lightbox-alt="${esc(alt)}" role="button" tabindex="0" aria-label="点击放大查看：${esc(alt || lid)}"><img src="${uri}" alt="${esc(alt)}" style="max-height:260px;"></span>`);
    }
    return stash(`<span>[图：${esc(alt || src)}]</span>`);
  });
  // 3) Inline math $...$ (Safari 15/16 lookbehind-free scanner)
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
  // 4) Allowlisted <br>
  s = s.replace(/<br\s*\/?>/gi, () => stash('<br>'));
  // 5) Inline links [label](href)
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (fullMatch, label, href) => {
    const chapterTarget = resolveRelativeChapterPath(currentDocPath, href);
    const renderedLabel = restoreTokens(formatMathHtml(label));
    if (chapterTarget) {
      return stash(`<button type="button" class="btn-outlined btn-sm btn-inline-chip" data-open-chapter="${esc(chapterTarget)}">${renderedLabel}</button>`);
    }
    if (/^(?:https?:|mailto:)/i.test(href)) {
      return stash(`<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${renderedLabel}</a>`);
    }
    if (isLikelyMarkdownHref(href)) {
      return stash(`<span>${renderedLabel}</span>`);
    }
    return fullMatch;
  });
  // 6) Math & XSS escape on remaining plain text
  s = formatMathHtml(s);
  // 7) Bold and italic
  s = s.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[^*A-Za-z0-9_])\*([^*\n]+?)\*(?![*A-Za-z0-9_])/g, (_m, pre, body) => {
    if (/^\s|\s$/.test(body)) return _m;
    return `${pre}<em>${body}</em>`;
  });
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
      if (nxt === '|' && !inCode && !inMath) cur += '|';
      else cur += ch + nxt;
      idx++;
      continue;
    }
    if (ch === '`' && !inMath) { inCode = !inCode; cur += ch; continue; }
    if (ch === '$' && !inCode) { inMath = !inMath; cur += ch; continue; }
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
    return /^(#{1,4}\s+|```|\$\$|>|[-*+]\s+|\d+\.\s+|!\[[^\]]*\]\([^)\s]+\)$|(-{3,}|\*{3,}|_{3,})$|<details(?:\s+open)?>|<\/details>|<summary>)/i.test(trimmedLine);
  };

  while (i < n) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) { i++; continue; }

    // Standalone Markdown image block ![alt](path)
    const imgLineMatch = trimmed.match(/^!\[([^\]]*)\]\(([^)\s]+)\)$/);
    if (imgLineMatch) {
      html.push(renderMarkdownImageBlock(imgLineMatch[1], imgLineMatch[2]));
      i++;
      continue;
    }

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

    const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (hMatch) {
      const lvl = hMatch[1].length;
      html.push(`<h${lvl}>${renderInlineMarkdown(hMatch[2], currentDocPath)}</h${lvl}>`);
      i++;
      continue;
    }

    if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
      html.push('<hr>');
      i++;
      continue;
    }

    if (trimmed.startsWith('>')) {
      const bq = [];
      while (i < n && lines[i].trim().startsWith('>')) {
        bq.push(lines[i].trim().replace(/^>\s?/, ''));
        i++;
      }
      const bqParts = [];
      let bqInline = [];
      const flushBqInline = () => {
        if (bqInline.length) {
          bqParts.push(bqInline.map(l => renderInlineMarkdown(l, currentDocPath)).join('<br>'));
          bqInline = [];
        }
      };
      let bi = 0;
      while (bi < bq.length) {
        const bTrim = bq[bi].trim();
        if (/^\$\$/.test(bTrim)) {
          flushBqInline();
          const bMath = [];
          if (bTrim.length > 2 && bTrim.endsWith('$$') && bTrim !== '$$') {
            bMath.push(bTrim.slice(2, -2).trim());
            bi++;
          } else {
            if (bTrim.length > 2) bMath.push(bTrim.slice(2));
            bi++;
            while (bi < bq.length && !bq[bi].trim().endsWith('$$')) {
              bMath.push(bq[bi]);
              bi++;
            }
            if (bi < bq.length) {
              const lastB = bq[bi].trim();
              if (lastB.length > 2) bMath.push(lastB.slice(0, -2));
              bi++;
            }
          }
          bqParts.push(`<div class="md-math-block">${formatMathHtml(bMath.join('\n').trim())}</div>`);
          continue;
        }
        if (!bTrim) {
          flushBqInline();
          bi++;
          continue;
        }
        bqInline.push(bq[bi]);
        bi++;
      }
      flushBqInline();
      html.push(`<blockquote>${bqParts.join('<br>')}</blockquote>`);
      continue;
    }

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

    if (/^([-*+]|\d+\.)\s+/.test(trimmed)) {
      const stack = [];
      const outList = [];
      const closeTopList = () => {
        const top = stack.pop();
        if (top.liOpen) outList.push('</li>');
        outList.push(`</${top.tag}>`);
      };
      while (i < n) {
        const m = lines[i].match(/^(\s*)([-*+]|\d+\.)\s+(.*)$/);
        if (!m) break;
        const indent = m[1].replace(/\t/g, '  ').length;
        const tag = /^\d+\.$/.test(m[2]) ? 'ol' : 'ul';
        const content = m[3];
        if (!stack.length) {
          outList.push(`<${tag}>`);
          stack.push({ tag, indent, liOpen: false });
        } else {
          let top = stack[stack.length - 1];
          if (indent > top.indent) {
            outList.push(`<${tag}>`);
            stack.push({ tag, indent, liOpen: false });
          } else {
            while (stack.length > 1 && indent < stack[stack.length - 1].indent) {
              closeTopList();
            }
            top = stack[stack.length - 1];
            if (top.tag !== tag) {
              closeTopList();
              outList.push(`<${tag}>`);
              stack.push({ tag, indent, liOpen: false });
            } else if (top.liOpen) {
              outList.push('</li>');
              top.liOpen = false;
            }
          }
        }
        outList.push(`<li>${renderInlineMarkdown(content, currentDocPath)}`);
        stack[stack.length - 1].liOpen = true;
        i++;
      }
      while (stack.length) closeTopList();
      html.push(outList.join(''));
      continue;
    }

    const para = [];
    while (i < n && lines[i].trim() && !isBlockBoundary(lines[i].trim())) {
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

function trapDialogFocus(e, dialogEl) {
  if (e.key !== 'Tab' || !dialogEl) return;
  const focusables = getFocusableIn(dialogEl);
  if (!focusables.length) {
    e.preventDefault();
    dialogEl.focus();
    return;
  }
  const first = focusables[0];
  const last = focusables[focusables.length - 1];
  if (!dialogEl.contains(document.activeElement)) {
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

  const chStr = String(entry.ch || '');
  const badgeCls = chStr.startsWith('B') ? 'badge-bridge' : (chStr.startsWith('PR') ? 'badge-primer' : 'badge-math');
  badgesEl.innerHTML = `
    <span class="badge ${badgeCls}">章节 ${esc(chStr)}</span>
    <span class="badge">${esc(entry.mods || '')}</span>
    <span class="badge badge-ok">100% 离线图文全文</span>`;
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
  const lbBackdrop = document.getElementById('figure-lightbox-backdrop');
  if (!lbBackdrop || lbBackdrop.hidden) {
    document.body.style.overflow = '';
  }
  if (lastChapterTrigger && typeof lastChapterTrigger.focus === 'function' && document.contains(lastChapterTrigger)) {
    lastChapterTrigger.focus();
  }
  lastChapterTrigger = null;
}
window.closeChapterReader = closeChapterReader;

/* ---------------- RUNTIME UI STATE & URL HASH ROUTING ---------------- */
let currentView = 'hub';
let activeModuleId = 'PR01';
let returnUnitId = null;
let activeLabRedraw = null;
let isApplyingHash = false;
let lessonTocObserver = null;
let sidebarFilterQuery = '';
let sidebarGroupMode = 'pillar';
let sparkFilterPillar = 'FEATURED';
const FIGURE_DECK_STATE = {};
const QUIZ_HINT_STATE = {};

const GRAPH_STATE = {
  query: '',
  domain: 'ALL',
  tier: 'ALL',
  edges: { prerequisite: true, tool_for: true, analogy: true, primer_for: true, bridge_for: true },
  selectedNodeId: null,
  selectedPillarId: null,
  zoomLevel: 'pillar',
  hideTransitiveShortcuts: true,
  zoom: 1.0
};

const QUIZ_STATE = { moduleId: 'ALL', tier: 'ALL' };

function buildCurrentHash() {
  if (currentView === 'graph') {
    return GRAPH_STATE.selectedNodeId ? `#graph/${encodeURIComponent(GRAPH_STATE.selectedNodeId)}` : '#graph';
  }
  if (currentView === 'modules') {
    if (String(activeModuleId || '').startsWith('B')) {
      return `#bridges/${encodeURIComponent(activeModuleId)}`;
    }
    return `#modules/${encodeURIComponent(activeModuleId)}`;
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
      window.location.replace(target);
    }
  } catch (e) {
    try { window.location.replace(target); } catch (_err) {}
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
  if (view === 'bridges') {
    const reqId = parts[1] || 'B01';
    if (getBridges().some(b => b.id === reqId)) {
      isApplyingHash = true;
      try {
        activeModuleId = reqId;
        switchView('modules', false);
      } finally { isApplyingHash = false; }
      return true;
    }
    return false;
  }
  if (!['hub', 'graph', 'modules', 'quiz', 'refs'].includes(view)) return false;

  isApplyingHash = true;
  try {
    if (view === 'graph') {
      const nid = parts[1] || null;
      const validNode = nid && (ATLAS_DATA.nodes || []).some(n => n.node_id === nid);
      GRAPH_STATE.selectedNodeId = validNode ? nid : null;
      if (validNode) GRAPH_STATE.zoomLevel = 'atom';
      switchView('graph', false);
    } else if (view === 'modules') {
      const reqMod = parts[1] || activeModuleId;
      const validUnit = getAllReadableItems().some(x => x.id === reqMod);
      if (validUnit) activeModuleId = reqMod;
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
  APP_STATE.depthLayer = APP_STATE.readingMode === 'graduate' ? 'horizon' : 'spark';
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
      ? '已切换为「高中入门 / 🌱 好奇直觉」：先玩直觉与互动实验，公式与高阶推导按需展开。'
      : '已切换为「完整推导 / 🧭 进阶与前沿」：全部零跳步推导、反例与真实世界盲区默认展开。');
  }
}
window.setReadingMode = setReadingMode;

function getDepthLayer() {
  const dl = APP_STATE.depthLayer;
  if (dl === 'spark' || dl === 'rigor' || dl === 'horizon') return dl;
  return APP_STATE.readingMode === 'graduate' ? 'horizon' : 'spark';
}

function setDepthLayer(layer, announce = true) {
  const valid = (layer === 'spark' || layer === 'rigor' || layer === 'horizon') ? layer : 'spark';
  APP_STATE.depthLayer = valid;
  APP_STATE.readingMode = valid === 'horizon' ? 'graduate' : 'public';
  saveState();
  const pubBtn = document.getElementById('btn-depth-public');
  const gradBtn = document.getElementById('btn-depth-graduate');
  if (pubBtn) pubBtn.setAttribute('aria-pressed', APP_STATE.readingMode === 'public' ? 'true' : 'false');
  if (gradBtn) gradBtn.setAttribute('aria-pressed', APP_STATE.readingMode === 'graduate' ? 'true' : 'false');
  if (currentView === 'modules') renderModuleWorkspace();
  if (announce) {
    const labels = {
      spark: '🌱 好奇直觉层：聚焦核心现象、紧凑图示卡与 POE 实验，符号表收纳为按需抽屉',
      rigor: '📐 零跳步推演层：展开逐符号词典、全量图示画廊与阶梯推导（保持严格先预测独立可控）',
      horizon: '🧭 进阶与前沿层：全部零跳步推导、反例、传统教材盲区与真实世界透镜展开'
    };
    showToast(labels[valid]);
  }
}
window.setDepthLayer = setDepthLayer;

function openUnitAtDepth(unitId, depthLayer = 'spark') {
  APP_STATE.depthLayer = (depthLayer === 'spark' || depthLayer === 'rigor' || depthLayer === 'horizon') ? depthLayer : 'spark';
  APP_STATE.readingMode = APP_STATE.depthLayer === 'horizon' ? 'graduate' : 'public';
  saveState();
  const pubBtn = document.getElementById('btn-depth-public');
  const gradBtn = document.getElementById('btn-depth-graduate');
  if (pubBtn) pubBtn.setAttribute('aria-pressed', APP_STATE.readingMode === 'public' ? 'true' : 'false');
  if (gradBtn) gradBtn.setAttribute('aria-pressed', APP_STATE.readingMode === 'graduate' ? 'true' : 'false');
  if (String(unitId || '').startsWith('B')) openBridge(unitId);
  else openModule(unitId);
}
window.openUnitAtDepth = openUnitAtDepth;

/* ---------------- NAVIGATION ---------------- */
function scrollToTopSmooth() {
  const prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.scrollTo({ top: 0, behavior: prefersReduced ? 'auto' : 'smooth' });
}

function switchView(viewId, updateHash = true) {
  currentView = viewId;
  if (viewId !== 'modules' && lessonTocObserver) {
    lessonTocObserver.disconnect();
    lessonTocObserver = null;
  }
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

function openModule(modId, jumpAnchor = null, focusSidebar = false) {
  if (String(modId || '').startsWith('B')) {
    openBridge(modId, null, focusSidebar);
    return;
  }
  activeModuleId = modId;
  returnUnitId = null;
  switchView('modules');
  if (focusSidebar) {
    const activeBtn = document.querySelector(`.mod-nav-btn[data-mod-nav="${cssEscape(modId)}"]`);
    if (activeBtn) activeBtn.focus();
  } else if (jumpAnchor && typeof jumpAnchor === 'string' && jumpAnchor.startsWith('sec-')) {
    const target = document.getElementById(jumpAnchor);
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    else scrollToTopSmooth();
  } else {
    scrollToTopSmooth();
  }
}
window.openModule = openModule;

function openPrimer(primerId, jumpAnchor = null) {
  openModule(primerId, jumpAnchor);
}
window.openPrimer = openPrimer;

function openBridge(bridgeId, fromUnitId = null, focusSidebar = false) {
  const wasBridgeInStudio = currentView === 'modules' && String(activeModuleId || '').startsWith('B');
  activeModuleId = bridgeId;
  if (fromUnitId) {
    returnUnitId = fromUnitId;
  } else if (!wasBridgeInStudio) {
    returnUnitId = null;
  }
  switchView('modules');
  if (focusSidebar) {
    const activeBtn = document.querySelector(`.mod-nav-btn[data-mod-nav="${cssEscape(bridgeId)}"]`);
    if (activeBtn) activeBtn.focus();
  } else {
    scrollToTopSmooth();
  }
}
window.openBridge = openBridge;

function startHighSchoolPath() {
  openPrimer('PR01');
}
window.startHighSchoolPath = startHighSchoolPath;

function scrollToLessonSection(secId) {
  const el = document.getElementById(secId);
  if (!el) return;
  const prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  el.scrollIntoView({ behavior: prefersReduced ? 'auto' : 'smooth', block: 'start' });
}
window.scrollToLessonSection = scrollToLessonSection;

function bindLessonTocSpy(ws) {
  if (lessonTocObserver) {
    lessonTocObserver.disconnect();
    lessonTocObserver = null;
  }
  if (!ws || typeof IntersectionObserver !== 'function') return;
  const pills = Array.from(ws.querySelectorAll('.lesson-mini-toc .toc-pill[data-toc-target]'));
  if (!pills.length) return;
  const sections = [];
  pills.forEach(p => {
    const targetId = p.dataset.tocTarget;
    const sec = targetId ? ws.querySelector('#' + cssEscape(targetId)) : null;
    if (sec) {
      p.hidden = false;
      sections.push(sec);
    } else {
      p.hidden = true;
    }
  });
  if (!sections.length) return;
  const setActive = (activeId) => {
    pills.forEach(p => {
      const isAct = p.dataset.tocTarget === activeId;
      p.classList.toggle('active', isAct);
      if (isAct) p.setAttribute('aria-current', 'location');
      else p.removeAttribute('aria-current');
    });
  };
  setActive(sections[0].id);
  const visible = new Set();
  lessonTocObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) visible.add(entry.target.id);
      else visible.delete(entry.target.id);
    });
    if (visible.size) {
      const firstVis = sections.find(s => visible.has(s.id));
      if (firstVis) setActive(firstVis.id);
    }
  }, { rootMargin: '-130px 0px -60% 0px', threshold: 0 });
  sections.forEach(sec => lessonTocObserver.observe(sec));
}

/* ---------------- VIEW 1: EDITORIAL COURSE HOME ---------------- */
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

  const bridges = getBridges();
  const studioItems = getAllStudioItems();
  const nodes = ATLAS_DATA.nodes || [];
  const validEntries = [];
  list.forEach(id => {
    const br = bridges.find(b => b.id === id);
    if (br) {
      validEntries.push({
        id: br.id,
        kind: '高中桥接',
        domain: 'hs_bridge',
        tier: br.tier || 'L0',
        title: br.title || br.id,
        desc: br.hsStartingPoint || br.intuition || ''
      });
      return;
    }
    const mod = studioItems.find(x => x.id === id);
    if (mod) {
      validEntries.push({
        id: mod.id,
        kind: mod.id.startsWith('PR') ? '前导课' : '核心互动课',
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
        domain: normalizeDomainKey(node.domain),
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

function renderHubAhaNotes() {
  const sec = document.getElementById('hub-aha-section');
  const host = document.getElementById('hub-aha-tiles');
  const countEl = document.getElementById('hub-aha-count');
  if (!sec || !host) return;
  const log = APP_STATE.discoveryLog || {};
  const entries = Object.entries(log).filter(([_k, v]) => typeof v === 'string' && v.trim());
  if (!entries.length) {
    sec.hidden = true;
    host.innerHTML = '';
    return;
  }
  const allUnits = getAllReadableItems();
  sec.hidden = false;
  if (countEl) countEl.textContent = `${entries.length} 条发现`;
  host.innerHTML = entries.map(([uid, note]) => {
    const unit = allUnits.find(u => u.id === uid);
    const title = unit ? unit.title : uid;
    const clickCmd = uid.startsWith('B') ? `openBridge('${esc(uid)}')` : `openModule('${esc(uid)}')`;
    return `<div class="aha-note-card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
        <span class="badge badge-ok">💡 ${esc(uid)} · ${esc(title.split('：')[0])}</span>
        <button type="button" class="btn-outlined btn-sm btn-compact" onclick="${clickCmd}">回到本课 →</button>
      </div>
      <div style="font-size:13.5px;color:var(--color-text-primary);line-height:1.6;">${formatMathHtml(note)}</div>
    </div>`;
  }).join('');
}

function renderHubSparks() {
  const filterHost = document.getElementById('hub-sparks-filter');
  const gridHost = document.getElementById('hub-sparks-grid');
  if (!gridHost) return;
  const sparks = getCuriositySparks();
  const pillars = getPillars();
  if (!sparks.length) return;

  if (filterHost) {
    const tabs = [
      ['FEATURED', '精选 4 题'],
      ['ALL', `全部 ${sparks.length} 题`],
      ...pillars.map(p => [p.pillarId, `${p.pillarId} · ${p.titleZh.slice(0, 4)}`])
    ];
    filterHost.innerHTML = tabs.map(([key, lbl]) =>
      `<button type="button" class="chip chip-compact ${sparkFilterPillar === key ? 'selected' : ''}" aria-pressed="${sparkFilterPillar === key ? 'true' : 'false'}" data-spark-filter="${esc(key)}">${esc(lbl)}</button>`
    ).join('');
    filterHost.querySelectorAll('[data-spark-filter]').forEach(btn => {
      btn.addEventListener('click', () => {
        sparkFilterPillar = btn.dataset.sparkFilter;
        renderHubSparks();
      });
    });
  }

  let visible = sparks;
  if (sparkFilterPillar === 'FEATURED') {
    visible = sparks.filter(s => s.featuredHome).slice(0, 4);
  } else if (sparkFilterPillar !== 'ALL') {
    visible = sparks.filter(s => s.pillarId === sparkFilterPillar);
  }
  const reg = getUnitRegistry();

  gridHost.innerHTML = visible.map(sp => {
    const uMeta = reg[sp.unitId] || {};
    const mins = uMeta.sparkMinutes || 10;
    return `<article class="spark-card">
      <div class="spark-card-meta">
        <span class="badge badge-bridge">${esc(sp.badge || '好奇火花')}</span>
        <span class="badge badge-primer">${esc(sp.pillarId || '')}</span>
        <span class="badge">${esc(sp.unitId)}</span>
        <span>约 ${esc(mins)} 分钟直觉体验</span>
      </div>
      <h3 class="spark-card-title">${formatMathHtml(sp.title || '')}</h3>
      <p class="spark-card-paradox">${formatMathHtml(sp.paradox || '')}</p>
      <div style="font-size:12.5px;color:var(--color-text-muted);line-height:1.55;">
        <strong>日常锚点：</strong>${esc(sp.everydayAnchor || '')}
      </div>
      <div style="font-size:12.5px;color:var(--color-text-secondary);line-height:1.55;">
        <strong>思维钥匙：</strong>${formatMathHtml(sp.thinkingMethod || '')}
      </div>
      <div class="spark-card-foot">
        <span style="font-size:11.5px;color:var(--color-text-muted);">零剧透 · 先猜再测</span>
        <button type="button" class="btn-filled btn-sm" onclick="openUnitAtDepth('${esc(sp.unitId)}', 'spark')">带着问题开玩 →</button>
      </div>
    </article>`;
  }).join('');
}

function computeClientPersonalizedRoute(prefs) {
  const pillars = getPillars();
  const reg = getUnitRegistry();
  const allUnits = getAllReadableItems();
  const unitById = {};
  allUnits.forEach(u => { unitById[u.id] = u; });
  const nodes = ATLAS_DATA.nodes || [];
  const edges = ATLAS_DATA.edges || [];
  const mode = prefs.mode || '2h_sprint';
  const budget = Math.max(15, Math.min(600, Number(prefs.budget) || 90));
  const goal = prefs.goal || 'M06';
  const bg = prefs.background || 'high_school';
  const includeBranches = !!prefs.includeBranches;
  const startingDepth = mode === 'full_mastery' ? 'rigor' : 'spark';

  const getUnitMin = (uid) => {
    const rm = reg[uid] || {};
    return mode === '15m_spark' ? (rm.sparkMinutes || 10) : (rm.readMinutes || 18);
  };

  let orderedUnitIds = [];
  if (mode === '15m_spark') {
    if (goal.startsWith('PL')) {
      const p = pillars.find(x => x.pillarId === goal);
      orderedUnitIds = p && p.backboneUnits.length ? [p.backboneUnits[0]] : ['PR01'];
    } else if (unitById[goal]) {
      orderedUnitIds = [goal];
    } else {
      orderedUnitIds = ['M06'];
    }
  } else if (mode === 'full_mastery') {
    const selectedPillars = goal.startsWith('PL')
      ? pillars.filter(p => p.pillarId === goal)
      : pillars;
    selectedPillars.forEach(p => {
      (p.backboneUnits || []).forEach(uid => { if (!orderedUnitIds.includes(uid)) orderedUnitIds.push(uid); });
      if (includeBranches) {
        (p.branchUnits || []).forEach(uid => { if (!orderedUnitIds.includes(uid)) orderedUnitIds.push(uid); });
      }
    });
  } else {
    // 2h_sprint: atomic MSMS prerequisite closure for target unit or pillar
    if (goal.startsWith('PL')) {
      const p = pillars.find(x => x.pillarId === goal);
      if (p) {
        orderedUnitIds = [...(p.backboneUnits || [])];
        if (includeBranches) orderedUnitIds.push(...(p.branchUnits || []));
      }
    } else {
      const targetReg = reg[goal] || {};
      const seedAtoms = (Array.isArray(targetReg.coreAtoms) && targetReg.coreAtoms.length)
        ? targetReg.coreAtoms
        : nodes.filter(n => n.module_id === goal).map(n => n.node_id);
      const allowedRels = new Set(['prerequisite', 'primer_for']);
      const visited = new Set(seedAtoms);
      const queue = [...seedAtoms];
      while (queue.length) {
        const cur = queue.shift();
        edges.forEach(e => {
          if (e.target_id === cur && allowedRels.has(e.relation_type) && !visited.has(e.source_id)) {
            if (bg === 'grad_researcher' && String(e.source_id).startsWith('PR')) return;
            visited.add(e.source_id);
            queue.push(e.source_id);
          }
        });
      }
      const unitSet = new Set();
      visited.forEach(nid => {
        const nd = nodes.find(x => x.node_id === nid);
        if (nd && nd.module_id && !nd.module_id.startsWith('B')) unitSet.add(nd.module_id);
      });
      unitSet.add(goal);
      // Order by canonical backbone + primer order
      const canonicalOrder = [
        'PR01', 'PR02', 'PR03', 'PR04',
        'M01', 'M02', 'M03', 'M04', 'M05', 'M06', 'M07', 'M08', 'M09', 'M10', 'M11', 'M12'
      ];
      orderedUnitIds = canonicalOrder.filter(u => unitSet.has(u));
      if (!orderedUnitIds.includes(goal) && unitById[goal]) orderedUnitIds.push(goal);
    }
  }

  // Skip already-completed units unless it's the sole target
  const completedSet = new Set(Object.keys(APP_STATE.completedUnits || {}).filter(k => APP_STATE.completedUnits[k]));
  const filteredUnits = orderedUnitIds.filter(u => !completedSet.has(u) || orderedUnitIds.length === 1);
  const finalIds = filteredUnits.length ? filteredUnits : orderedUnitIds;

  const currentSession = [];
  const deferredSteps = [];
  let accMin = 0;
  finalIds.forEach(uid => {
    const mins = getUnitMin(uid);
    const uObj = unitById[uid] || { id: uid, title: uid };
    const rMeta = reg[uid] || {};
    const step = {
      unitId: uid,
      title: uObj.title || uid,
      role: rMeta.trackRole || 'backbone',
      pillarId: rMeta.pillarId || '',
      minutes: mins
    };
    if (!currentSession.length || accMin + mins <= budget) {
      currentSession.push(step);
      accMin += mins;
    } else {
      deferredSteps.push(step);
    }
  });

  // Only collect direct JIT bridges for units actually in currentSession (and only for high_school/curious_public/undergrad)
  const jitBridges = [];
  if (bg !== 'grad_researcher') {
    const seenBr = new Set();
    currentSession.forEach(st => {
      getDirectJitBridgeIds(st.unitId).forEach(bid => {
        if (!seenBr.has(bid) && !completedSet.has(bid)) {
          seenBr.add(bid);
          const rule = getJitBridgeRules().find(r => r.bridgeId === bid);
          jitBridges.push({
            bridgeId: bid,
            labelZh: rule ? rule.labelZh : bid,
            symptom: rule ? rule.triggerSymptom : '',
            minutes: rule ? rule.estimatedMinutes : 12
          });
        }
      });
    });
  }

  return {
    mode,
    background: bg,
    budget,
    goal,
    startingDepth,
    sessionMinutes: accMin,
    currentSession,
    deferredSteps,
    jitBridges
  };
}

function renderHubRouteBuilder() {
  const host = document.getElementById('hub-route-builder');
  if (!host) return;
  const prefs = APP_STATE.routePrefs || { background: 'high_school', mode: '2h_sprint', budget: 90, goal: 'M06', includeBranches: false };
  const pillars = getPillars();
  const studioItems = getAllStudioItems();
  const plan = computeClientPersonalizedRoute(prefs);
  const firstStep = plan.currentSession[0];
  const roleLabel = (r) => r === 'backbone' ? '主干' : (r === 'branch' ? '进阶分支' : '桥接');

  host.innerHTML = `
    <div class="route-controls-grid">
      <div class="route-field">
        <label for="route-bg-select">你的数理起点</label>
        <select id="route-bg-select" class="route-select">
          <option value="high_school" ${prefs.background === 'high_school' ? 'selected' : ''}>高中数理起步（按需配桥接）</option>
          <option value="curious_public" ${prefs.background === 'curious_public' ? 'selected' : ''}>好奇公众（直觉故事优先）</option>
          <option value="undergrad_stem" ${prefs.background === 'undergrad_stem' ? 'selected' : ''}>大学理工基础（快速补强）</option>
          <option value="grad_researcher" ${prefs.background === 'grad_researcher' ? 'selected' : ''}>研究生复盘（直击深层推导）</option>
        </select>
      </div>
      <div class="route-field">
        <label for="route-mode-select">本次学习节奏</label>
        <select id="route-mode-select" class="route-select">
          <option value="15m_spark" ${prefs.mode === '15m_spark' ? 'selected' : ''}>15 分钟好奇火花（单点零负担）</option>
          <option value="2h_sprint" ${prefs.mode === '2h_sprint' ? 'selected' : ''}>1–2 小时专题冲刺（最小先修集）</option>
          <option value="full_mastery" ${prefs.mode === 'full_mastery' ? 'selected' : ''}>主干系统深耕（按支柱贯通）</option>
        </select>
      </div>
      <div class="route-field">
        <label for="route-budget-select">本次可用时间</label>
        <select id="route-budget-select" class="route-select">
          <option value="15" ${Number(prefs.budget) === 15 ? 'selected' : ''}>15 分钟</option>
          <option value="45" ${Number(prefs.budget) === 45 ? 'selected' : ''}>45 分钟</option>
          <option value="90" ${Number(prefs.budget) === 90 ? 'selected' : ''}>90 分钟</option>
          <option value="180" ${Number(prefs.budget) === 180 ? 'selected' : ''}>180 分钟</option>
        </select>
      </div>
      <div class="route-field">
        <label for="route-goal-select">你想攻克的目标</label>
        <select id="route-goal-select" class="route-select">
          <optgroup label="按 4 大知识支柱">
            ${pillars.map(p => `<option value="${esc(p.pillarId)}" ${prefs.goal === p.pillarId ? 'selected' : ''}>${esc(p.pillarId)} · ${esc(p.titleZh)}</option>`).join('')}
          </optgroup>
          <optgroup label="按具体核心课程">
            ${studioItems.map(u => `<option value="${esc(u.id)}" ${prefs.goal === u.id ? 'selected' : ''}>${esc(u.id)} · ${esc(u.title.split('：')[0])}</option>`).join('')}
          </optgroup>
        </select>
      </div>
    </div>

    <div class="route-output-box" aria-live="polite">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <span class="badge badge-ok">本次建议 ${plan.currentSession.length} 节 · 约 ${plan.sessionMinutes} 分钟</span>
          <span class="badge badge-primer">推荐起始层：${plan.startingDepth === 'spark' ? '🌱 好奇直觉' : '📐 零跳步推演'}</span>
          ${plan.deferredSteps.length ? `<span class="badge">另有 ${plan.deferredSteps.length} 节自动延后，不堆负担</span>` : ''}
        </div>
        ${firstStep ? `<button type="button" class="btn-filled btn-sm" onclick="openUnitAtDepth('${esc(firstStep.unitId)}', '${esc(plan.startingDepth)}')">🚀 从 ${esc(firstStep.unitId)} 开始第一步 →</button>` : ''}
      </div>

      <div class="route-step-list">
        ${plan.currentSession.map((st, i) => `<div class="route-step-card">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;">
            <span class="badge badge-math">第 ${i + 1} 步 · ${esc(st.unitId)} · ${roleLabel(st.role)}</span>
            <span style="font-size:11.5px;color:var(--color-text-muted);font-family:var(--font-mono);">约 ${st.minutes} 分钟</span>
          </div>
          <div style="font-size:13.5px;font-weight:600;color:var(--color-text-primary);">${esc(st.title)}</div>
          <div style="margin-top:auto;display:flex;justify-content:flex-end;">
            <button type="button" class="btn-outlined btn-sm btn-compact" onclick="openUnitAtDepth('${esc(st.unitId)}', '${esc(plan.startingDepth)}')">进入本节 →</button>
          </div>
        </div>`).join('')}
      </div>

      ${plan.jitBridges.length ? `<div class="route-jit-row">
        <strong>🛟 卡壳再点 · 按需高中桥接（非强制前置）：</strong>
        ${plan.jitBridges.map(b => `<button type="button" class="chip chip-compact" title="${esc(b.symptom)}" onclick="openBridge('${esc(b.bridgeId)}')">⚡ ${esc(b.bridgeId)} ${esc(b.labelZh)} (${b.minutes}m)</button>`).join('')}
      </div>` : `<div class="route-jit-row"><span>✓ 本次路线无需提前补桥接短课；学习中遇到陌生符号仍可随时点开课内零羞耻速查抽屉。</span></div>`}
    </div>`;

  const bindSel = (id, key, isNum = false) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('change', () => {
      APP_STATE.routePrefs[key] = isNum ? Number(el.value) : el.value;
      saveState();
      renderHubRouteBuilder();
    });
  };
  bindSel('route-bg-select', 'background');
  bindSel('route-mode-select', 'mode');
  bindSel('route-budget-select', 'budget', true);
  bindSel('route-goal-select', 'goal');
}

function renderHubBackbone() {
  const host = document.getElementById('hub-pillar-grid');
  if (!host) return;
  const pillars = getPillars();
  if (!pillars.length) return;
  const allUnits = getAllReadableItems();
  const unitMap = {};
  allUnits.forEach(u => { unitMap[u.id] = u; });
  const reg = getUnitRegistry();

  host.innerHTML = pillars.map(p => {
    const bbIds = Array.isArray(p.backboneUnits) ? p.backboneUnits : [];
    const brIds = Array.isArray(p.branchUnits) ? p.branchUnits : [];
    const jitIds = Array.isArray(p.primaryBridges) ? p.primaryBridges : [];
    const doneBb = bbIds.filter(id => isUnitCompleted(id)).length;

    return `<article class="pillar-card pillar-card--${esc(p.pillarId)}">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
        <span class="badge badge-math">${esc(p.pillarId)} · 知识主干支柱 ${p.order}</span>
        <span class="badge badge-ok">主干 ${bbIds.length} 节${doneBb ? ` · 已点亮 ${doneBb}` : ''}</span>
      </div>
      <div>
        <h3 class="pillar-title">${esc(p.titleZh)}</h3>
        <div style="font-size:12px;color:var(--color-text-muted);margin-top:2px;">${esc(p.titleEn || '')} · ${esc(p.tagline || '')}</div>
      </div>
      <p class="pillar-big-idea">${formatMathHtml(p.bigIdea || '')}</p>

      <div class="pillar-backbone-list">
        ${bbIds.map(uid => {
          const u = unitMap[uid];
          if (!u) return '';
          const rm = reg[uid] || {};
          const done = isUnitCompleted(uid);
          return `<button type="button" class="pillar-unit-btn" onclick="openUnitAtDepth('${esc(uid)}', getDepthLayer())">
            <span style="display:flex;align-items:center;gap:8px;min-width:0;">
              <span class="badge ${uid.startsWith('PR') ? 'badge-primer' : 'badge-math'}">${done ? '✓ ' : ''}${esc(uid)}</span>
              <span style="font-size:13.5px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(u.title.split('：')[0])}</span>
            </span>
            <span style="font-size:11.5px;color:var(--color-primary);font-family:var(--font-mono);white-space:nowrap;">${rm.sparkMinutes || 10}m 直觉 →</span>
          </button>`;
        }).join('')}
      </div>

      ${brIds.length ? `<details class="pillar-drawer">
        <summary>
          <span>🌿 可选进阶分支（${brIds.length} 节 · 不阻塞主干）</span>
          <span style="font-family:var(--font-mono);font-size:11px;">展开 ▾</span>
        </summary>
        <div class="pillar-drawer-body">
          ${brIds.map(uid => {
            const u = unitMap[uid];
            return `<button type="button" class="chip chip-compact" onclick="openModule('${esc(uid)}')">${isUnitCompleted(uid) ? '✓ ' : ''}${esc(uid)} ${esc(u ? u.title.split('：')[0] : uid)} →</button>`;
          }).join('')}
        </div>
      </details>` : ''}

      ${jitIds.length ? `<details class="pillar-drawer">
        <summary>
          <span>🛟 按需高中桥接补丁（${jitIds.join(' / ')}）</span>
          <span style="font-family:var(--font-mono);font-size:11px;">展开 ▾</span>
        </summary>
        <div class="pillar-drawer-body">
          ${jitIds.map(bid => {
            const b = unitMap[bid];
            return `<button type="button" class="chip chip-compact" onclick="openBridge('${esc(bid)}')">⚡ ${esc(bid)} ${esc(b ? b.title.split('：')[0] : bid)}</button>`;
          }).join('')}
        </div>
      </details>` : ''}
    </article>`;
  }).join('');
}

function renderHub() {
  const bridges = getBridges();
  const primers = getPrimers();
  const mods = (ATLAS_DATA && ATLAS_DATA.content && ATLAS_DATA.content.modules) || [];
  const quizzes = (ATLAS_DATA && ATLAS_DATA.content && ATLAS_DATA.content.quizzes) || [];
  const mediaList = getMediaList();
  const allUnits = [...bridges, ...primers, ...mods];

  // Positive non-debt discovery KPIs in Hero
  const doneUnitsCount = allUnits.filter(u => isUnitCompleted(u.id)).length;
  const quizOkCount = quizzes.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
  const poeUnlockedCount = Object.keys(APP_STATE.poeAnswers || {}).filter(k => k.endsWith(':predict')).length;
  const ahaCount = Object.keys(APP_STATE.discoveryLog || {}).filter(k => String(APP_STATE.discoveryLog[k] || '').trim()).length;
  const totalPct = allUnits.length ? Math.round((doneUnitsCount / allUnits.length) * 100) : 0;

  const kpiHost = document.getElementById('hub-kpis');
  if (kpiHost) {
    kpiHost.innerHTML = `
      <div class="hero-progress-stats">
        <span>已点亮单元：<strong>${doneUnitsCount}</strong> 节${doneUnitsCount > 0 ? ` (${totalPct}%)` : ' · 随时从任意火花开始'}</span>
        <span>已完成实验预测：<strong>${poeUnlockedCount}</strong> 次</span>
        <span>Aha! 发现笔记：<strong>${ahaCount}</strong> 条</span>
        <span>已攻克自测：<strong>${quizOkCount}</strong> 题 · 高清图示 <strong>${mediaList.length}</strong> 幅</span>
      </div>
      <div class="progress-track" role="progressbar" aria-valuenow="${totalPct}" aria-valuemin="0" aria-valuemax="100" aria-label="已点亮课程进度">
        <div class="progress-fill" style="width:${totalPct}%;"></div>
      </div>`;
  }

  // Hero Right-Side Roadmap Visual
  const roadmapHost = document.getElementById('hub-hero-roadmap');
  if (roadmapHost) {
    const rmUri = getMediaDataUri('diag_hs_to_grad_roadmap');
    const rmMeta = getMediaMeta('diag_hs_to_grad_roadmap');
    if (rmUri) {
      roadmapHost.innerHTML = `
        <div class="hero-roadmap-frame" data-lightbox-id="diag_hs_to_grad_roadmap" role="button" tabindex="0" aria-label="点击放大查看从高中到研究生完整学习路线图">
          <img src="${rmUri}" alt="${esc((rmMeta && rmMeta.caption_zh) || '高中到研究生数理零跳跃学习路线图')}">
        </div>
        <div class="hero-roadmap-cap">
          <span>学习路线全景图：高中起点 → B01–B06 桥接 → 核心互动课</span>
          <button type="button" class="btn-outlined btn-sm btn-compact" data-lightbox-id="diag_hs_to_grad_roadmap">放大看图 ⤢</button>
        </div>`;
    }
  }

  renderHubBookmarks();
  renderHubAhaNotes();
  renderHubSparks();
  renderHubRouteBuilder();
  renderHubBackbone();

  // Full Flat Catalog (inside collapsible drawer): 6 High-School Bridge Micro-Courses (B01-B06)
  const bridgeHost = document.getElementById('hub-bridge-tiles');
  if (bridgeHost) {
    bridgeHost.innerHTML = bridges.map(b => {
      const leadFid = pickLeadFigureId(b.id, b.figureIds);
      const thumbUri = leadFid ? getMediaDataUri(leadFid) : '';
      const done = isUnitCompleted(b.id);
      const unlocks = Array.isArray(b.unlocksModules) ? b.unlocksModules.slice(0, 4) : [];
      return `<button type="button" class="bridge-card" onclick="openBridge('${esc(b.id)}')">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;">
          <span class="badge badge-bridge">${done ? '✓ ' : ''}${isBookmarked(b.id) ? '★ ' : ''}${esc(b.id)} · 高中桥接</span>
          <span class="badge">约 ${esc(b.readMinutes || 10)} 分钟</span>
        </div>
        ${thumbUri ? `<div class="bridge-card-thumb"><img src="${thumbUri}" alt="${esc(b.title)}" loading="lazy"></div>` : ''}
        <div class="bridge-card-title">${esc(b.title)}</div>
        <div class="bridge-card-start">${formatMathHtml(b.hsStartingPoint || b.publicHook || '')}</div>
        <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:6px;width:100%;padding-top:6px;flex-wrap:wrap;">
          <div style="display:flex;gap:4px;flex-wrap:wrap;">
            ${unlocks.map(u => `<span class="badge" style="font-size:10.5px;">解锁 ${esc(u)}</span>`).join('')}
          </div>
          <span style="color:var(--dom-bridge);font-family:var(--font-mono);font-size:12px;font-weight:700;">开始补课 →</span>
        </div>
      </button>`;
    }).join('');
  }

  // Section 2: 4 Scientific Thinking Primers (PR01-PR04) in 2x2 editorial feature cards
  const primerHost = document.getElementById('hub-primer-tiles');
  if (primerHost) {
    primerHost.innerHTML = primers.map(p => {
      const guide = getLessonGuide(p.id);
      const leadFid = pickLeadFigureId(p.id, guide ? guide.figureIds : []);
      const thumbUri = leadFid ? getMediaDataUri(leadFid) : '';
      const hookText = p.publicHook || p.intuition || '';
      const pQs = quizzes.filter(q => q.moduleId === p.id);
      const pOk = pQs.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
      const done = isUnitCompleted(p.id);
      return `<article class="primer-feature-card">
        <div class="primer-thumb-mat">
          ${thumbUri ? `<img src="${thumbUri}" alt="${esc(p.title)}" loading="lazy">` : `<span class="badge badge-primer">${esc(p.id)}</span>`}
        </div>
        <div class="primer-feature-body">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap;">
            <span class="badge badge-primer">${done ? '✓ ' : ''}${isBookmarked(p.id) ? '★ ' : ''}${esc(p.id)} · 科学思维前导</span>
            <span class="badge badge-L0">L0 · 自测 ${pOk}/${pQs.length}</span>
          </div>
          <h3 style="margin:0;font-size:15.5px;line-height:1.35;">${esc(p.title)}</h3>
          <p style="margin:0;font-size:12.5px;color:var(--color-text-secondary);line-height:1.58;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">${formatMathHtml(hookText)}</p>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:4px;">
            <span style="font-size:11.5px;color:var(--color-text-muted);">约 ${esc(p.readMinutes || 15)} 分钟 · 含 POE 实验</span>
            <button type="button" class="btn-tonal btn-sm" onclick="openPrimer('${esc(p.id)}')">进入精读与实验 →</button>
          </div>
        </div>
      </article>`;
    }).join('');
  }

  // Section 3: 12 Core Modules grouped cleanly into 3 tracks
  const tracks = [
    {
      title: '基础数学核心（M01–M05）',
      desc: '线性变换与 SVD、多元微积分、矢量场论、复平面相量与概率统计底座',
      ids: ['M01', 'M02', 'M03', 'M04', 'M05'],
      colsClass: 'syllabus-grid'
    },
    {
      title: '波动、方程与经典物理（M06–M09）',
      desc: '傅里叶频谱、常微分动力系统、分析力学对称性与热学统计物理',
      ids: ['M06', 'M07', 'M08', 'M09'],
      colsClass: 'syllabus-grid'
    },
    {
      title: '现代物理与科学测量（M10–M12）',
      desc: '基础量子力学隧穿、科学测量误差诊断与跨学科大统一数学同构',
      ids: ['M10', 'M11', 'M12'],
      colsClass: 'syllabus-grid syllabus-grid--3'
    }
  ];

  const modHost = document.getElementById('hub-module-tiles');
  if (modHost) {
    modHost.innerHTML = tracks.map(tr => {
      const trMods = tr.ids.map(id => mods.find(m => m.id === id)).filter(Boolean);
      return `<div class="syllabus-track">
        <div class="syllabus-track-header">
          <h3 class="syllabus-track-title">${esc(tr.title)}</h3>
          <span class="syllabus-track-desc">${esc(tr.desc)}</span>
        </div>
        <div class="${tr.colsClass}">
          ${trMods.map(m => {
            const dm = DOMAIN_META[m.domain] || DOMAIN_META.math;
            const guide = getLessonGuide(m.id);
            const leadFid = pickLeadFigureId(m.id, guide ? guide.figureIds : []);
            const thumbUri = leadFid ? getMediaDataUri(leadFid) : '';
            const modQs = quizzes.filter(q => q.moduleId === m.id);
            const okCount = modQs.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
            const done = isUnitCompleted(m.id);
            const preview = (m.publicHook || m.public_hook || m.intuition || '');
            return `<button type="button" class="course-card" onclick="openModule('${esc(m.id)}')">
              <div class="course-card-thumb">
                ${thumbUri ? `<img src="${thumbUri}" alt="${esc(m.title)}" loading="lazy">` : `<span class="badge ${dm.badge}">${esc(m.id)}</span>`}
              </div>
              <div class="course-card-body">
                <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;">
                  <span class="badge ${dm.badge}">${done ? '✓ ' : ''}${isBookmarked(m.id) ? '★ ' : ''}${esc(m.id)} · ${dm.label}</span>
                  <span class="badge badge-${esc(m.tier)}">${esc(m.tier)}</span>
                </div>
                <div class="course-card-title">${esc(m.title)}</div>
                <div class="course-card-hook">${formatMathHtml(preview)}</div>
                <div class="course-card-foot">
                  <span>约 ${esc(m.readMinutes || 20)} 分钟</span>
                  <span style="color:var(--color-primary);font-family:var(--font-mono);font-weight:700;">自测 ${okCount}/${modQs.length} →</span>
                </div>
              </div>
            </button>`;
          }).join('')}
        </div>
      </div>`;
    }).join('');
  }

  // Section 4: Tiered Learning Paths (P5 Featured on Top + P0-P4)
  const pathMap = {};
  (ATLAS_DATA.paths || []).forEach(row => {
    if (!pathMap[row.path_id]) pathMap[row.path_id] = { meta: row, steps: [] };
    pathMap[row.path_id].steps.push(row);
  });
  const allPathObjs = Object.values(pathMap);
  const p5Path = allPathObjs.find(p => p.meta.path_id === 'P5');
  const otherPaths = allPathObjs
    .filter(p => p.meta.path_id !== 'P5')
    .sort((a, b) => String(a.meta.path_id).localeCompare(String(b.meta.path_id)));

  const renderPathCard = (p, featured = false) => {
    const steps = p.steps.slice().sort((a, b) => Number(a.step_order) - Number(b.step_order));
    const done = steps.filter(s => APP_STATE.checkedSteps[s.path_id + '_' + s.step_order]).length;
    const pct = steps.length ? Math.round((done / steps.length) * 100) : 0;
    const stepsHtml = steps.map(s => {
      const key = s.path_id + '_' + s.step_order;
      const tid = s.target_id || s.module_or_companion_id || '';
      const isBridge = tid.startsWith('B');
      const isPrimer = tid.startsWith('PR');
      const isMod = tid.startsWith('M');
      const checked = !!APP_STATE.checkedSteps[key];
      const badgeCls = isBridge ? 'badge-bridge' : (isPrimer ? 'badge-primer' : (isMod ? 'badge-math' : 'badge'));
      const cbId = 'step-cb-' + key.replace(/[^a-zA-Z0-9_-]/g, '_');
      const actionBtn = isBridge
        ? `<button type="button" class="btn-outlined btn-sm btn-compact btn-push-right" onclick="openBridge('${esc(tid)}')">进入桥接</button>`
        : (isPrimer
          ? `<button type="button" class="btn-outlined btn-sm btn-compact btn-push-right" onclick="openPrimer('${esc(tid)}')">进入前导</button>`
          : (isMod
            ? `<button type="button" class="btn-outlined btn-sm btn-compact btn-push-right" onclick="openModule('${esc(tid)}')">进入精读</button>`
            : ''));
      return `<div class="path-step">
        <input type="checkbox" id="${esc(cbId)}" ${checked ? 'checked' : ''} data-step-key="${esc(key)}">
        <div class="path-step-body">
          <div class="path-step-title">
            <label for="${esc(cbId)}" style="cursor:pointer;display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap;">
              <span class="badge ${badgeCls}">${esc(tid)}</span>
              <span>${esc(s.step_title)}</span>
            </label>
            ${actionBtn}
          </div>
          <div class="path-step-meta">目标：${formatMathHtml(s.goal)}</div>
        </div>
      </div>`;
    }).join('');

    return `<div class="path-card ${featured ? 'path-card--featured' : ''}">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">
        <div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            ${featured ? '<span class="badge badge-bridge">推荐新手起点</span>' : ''}
            <span style="font-size:16px;font-weight:700;">${esc(p.meta.path_id)}｜${esc(p.meta.path_name)}</span>
          </div>
          <div style="font-size:12.5px;color:var(--color-text-muted);margin-top:3px;">适用：${esc(p.meta.target_audience)} · 建议 ${esc(p.meta.estimated_hours)} 学时</div>
        </div>
        <span class="badge" style="color:var(--color-primary);">${done}/${steps.length} (${pct}%)</span>
      </div>
      <div class="progress-track" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100" aria-label="${esc(p.meta.path_name)}完成进度">
        <div class="progress-fill" style="width:${pct}%;"></div>
      </div>
      <div class="${featured ? 'path-steps-cols' : ''}" style="${featured ? '' : 'display:flex;flex-direction:column;gap:7px;'}">
        ${stepsHtml}
      </div>
    </div>`;
  };

  const pathsHost = document.getElementById('hub-paths-grid');
  if (pathsHost) {
    pathsHost.innerHTML = `
      ${p5Path ? `<div class="path-featured-wrap">${renderPathCard(p5Path, true)}</div>` : ''}
      <div class="grid-2">${otherPaths.map(p => renderPathCard(p, false)).join('')}</div>`;
  }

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

/* ---------------- VIEW 2: ILLUSTRATED READING & INTERACTIVE LAB STUDIO ---------------- */
function renderModuleSidebarGroupsHtml(query) {
  const bridges = getBridges();
  const primers = getPrimers();
  const mods = (ATLAS_DATA && ATLAS_DATA.content && ATLAS_DATA.content.modules) || [];
  const quizzes = (ATLAS_DATA && ATLAS_DATA.content && ATLAS_DATA.content.quizzes) || [];
  const pillars = getPillars();

  const filterList = (list) => list.filter(item => {
    const hay = [item.id, item.title, item.enTitle || item.titleEn || '', item.intuition || ''].join(' ');
    return matchesTokens(hay, query);
  });

  const fBridges = filterList(bridges);
  const fPrimers = filterList(primers);
  const fMods = filterList(mods);

  const makeNavBtn = (item, kind) => {
    const isAct = item.id === activeModuleId;
    const done = isUnitCompleted(item.id);
    const shortTitle = (item.title || '').split('：')[0];
    let rightTag = '';
    if (kind === 'bridge') {
      const bqs = Array.isArray(item.selfCheckQuiz) ? item.selfCheckQuiz : [];
      const bOk = bqs.filter(q => APP_STATE.bridgeQuizAnswers[q.id] === q.answerIndex).length;
      rightTag = bqs.length ? `${bOk}/${bqs.length}` : '桥接';
    } else {
      const qs = quizzes.filter(q => q.moduleId === item.id);
      const ok = qs.filter(q => APP_STATE.quizAnswers[q.id] === q.answerIndex).length;
      rightTag = qs.length ? `${ok}/${qs.length}` : '前导';
    }
    const clickCall = kind === 'bridge'
      ? `openBridge('${esc(item.id)}', null, true)`
      : `openModule('${esc(item.id)}', null, true)`;
    return `<button type="button" class="mod-nav-btn ${isAct ? 'active' : ''}" data-mod-nav="${esc(item.id)}" aria-current="${isAct ? 'page' : 'false'}" onclick="${clickCall}">
      <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${done ? '<span class="mod-nav-done">✓</span>' : ''}${isBookmarked(item.id) ? '★ ' : ''}<strong>${esc(item.id)}</strong> ${esc(shortTitle)}</span>
      <span style="font-family:var(--font-mono);font-size:11px;opacity:0.85;">${rightTag}</span>
    </button>`;
  };

  if (!fBridges.length && !fPrimers.length && !fMods.length) {
    return `<div class="sidebar-filter-empty">未找到匹配「${esc(query)}」的课程单元</div>`;
  }

  if (sidebarGroupMode === 'pillar' && pillars.length && !query) {
    const unitMap = {};
    [...bridges, ...primers, ...mods].forEach(u => { unitMap[u.id] = u; });
    return pillars.map(p => {
      const pUnits = [
        ...(p.backboneUnits || []).map(id => ({ id, role: '主干' })),
        ...(p.branchUnits || []).map(id => ({ id, role: '分支' }))
      ];
      const hasActive = pUnits.some(x => x.id === activeModuleId);
      return `<details class="sidebar-group" ${hasActive || p.order === 1 ? 'open' : ''}>
        <summary>${esc(p.pillarId)} · ${esc(p.titleZh.slice(0, 8))} (${pUnits.length})</summary>
        ${pUnits.map(x => {
          const item = unitMap[x.id];
          if (!item) return '';
          return makeNavBtn(item, 'unit').replace('</strong>', `</strong><span style="font-size:10px;opacity:0.75;margin-left:3px;">[${x.role}]</span>`);
        }).join('')}
      </details>`;
    }).join('') + (bridges.length ? `<details class="sidebar-group" ${String(activeModuleId || '').startsWith('B') ? 'open' : ''}>
      <summary>🛟 按需高中桥接 (${bridges.length})</summary>
      ${bridges.map(b => makeNavBtn(b, 'bridge')).join('')}
    </details>` : '');
  }

  return `
    ${fBridges.length ? `<details class="sidebar-group" open>
      <summary>高中桥接短课 (${fBridges.length})</summary>
      ${fBridges.map(b => makeNavBtn(b, 'bridge')).join('')}
    </details>` : ''}
    ${fPrimers.length ? `<details class="sidebar-group" open>
      <summary>科学思维前导 (${fPrimers.length})</summary>
      ${fPrimers.map(p => makeNavBtn(p, 'unit')).join('')}
    </details>` : ''}
    ${fMods.length ? `<details class="sidebar-group" open>
      <summary>核心数理课程 (${fMods.length})</summary>
      ${fMods.map(m => makeNavBtn(m, 'unit')).join('')}
    </details>` : ''}`;
}

function renderModuleSidebar() {
  const sidebar = document.getElementById('module-sidebar');
  if (!sidebar) return;
  const bridges = getBridges();
  const primers = getPrimers();
  const mods = (ATLAS_DATA && ATLAS_DATA.content && ATLAS_DATA.content.modules) || [];
  const allUnits = [...bridges, ...primers, ...mods];

  const mobileSelectHtml = `
    <div class="mobile-unit-picker">
      <label for="mobile-unit-select" class="sr-only">选择课程单元</label>
      <select id="mobile-unit-select" class="mobile-unit-select">
        <optgroup label="高中桥接短课 (B01–B06)">
          ${bridges.map(b => `<option value="${esc(b.id)}" ${b.id === activeModuleId ? 'selected' : ''}>${b.id} · ${esc(b.title)}</option>`).join('')}
        </optgroup>
        <optgroup label="科学思维前导 (PR01–PR04)">
          ${primers.map(p => `<option value="${esc(p.id)}" ${p.id === activeModuleId ? 'selected' : ''}>${p.id} · ${esc(p.title)}</option>`).join('')}
        </optgroup>
        <optgroup label="核心数理课程 (M01–M12)">
          ${mods.map(m => `<option value="${esc(m.id)}" ${m.id === activeModuleId ? 'selected' : ''}>${m.id} · ${esc(m.title)}</option>`).join('')}
        </optgroup>
      </select>
      <div class="mobile-unit-strip" aria-label="快捷切换课程单元">
        ${allUnits.map(u => `<button type="button" class="mobile-unit-pill ${u.id === activeModuleId ? 'active' : ''}" onclick="openModule('${esc(u.id)}')">${isUnitCompleted(u.id) ? '✓ ' : ''}${esc(u.id)}</button>`).join('')}
      </div>
    </div>`;

  const desktopHtml = `
    <div class="sidebar-desktop-nav">
      <div class="sidebar-mode-row" role="group" aria-label="侧栏分组方式">
        <button type="button" class="chip chip-compact ${sidebarGroupMode === 'pillar' ? 'selected' : ''}" data-sb-mode="pillar" aria-pressed="${sidebarGroupMode === 'pillar' ? 'true' : 'false'}">按 4 大支柱</button>
        <button type="button" class="chip chip-compact ${sidebarGroupMode === 'type' ? 'selected' : ''}" data-sb-mode="type" aria-pressed="${sidebarGroupMode === 'type' ? 'true' : 'false'}">按 B/PR/M</button>
      </div>
      <div class="sidebar-filter-wrap">
        <label for="sidebar-filter" class="sr-only">按编号或关键词筛选课程单元</label>
        <input type="search" id="sidebar-filter" class="sidebar-filter-input" value="${esc(sidebarFilterQuery)}" placeholder="筛选课程（如 B03、M10、量子…）" autocomplete="off">
      </div>
      <div id="sidebar-groups-host">${renderModuleSidebarGroupsHtml(sidebarFilterQuery)}</div>
    </div>`;

  sidebar.innerHTML = mobileSelectHtml + desktopHtml;
  const sel = document.getElementById('mobile-unit-select');
  if (sel) {
    sel.addEventListener('change', () => {
      const val = sel.value;
      if (val.startsWith('B')) openBridge(val);
      else openModule(val);
    });
  }
  sidebar.querySelectorAll('[data-sb-mode]').forEach(btn => {
    btn.addEventListener('click', () => {
      sidebarGroupMode = btn.dataset.sbMode === 'type' ? 'type' : 'pillar';
      renderModuleSidebar();
    });
  });
  const filterInput = document.getElementById('sidebar-filter');
  const groupsHost = document.getElementById('sidebar-groups-host');
  if (filterInput && groupsHost) {
    filterInput.addEventListener('input', () => {
      sidebarFilterQuery = filterInput.value || '';
      groupsHost.innerHTML = renderModuleSidebarGroupsHtml(sidebarFilterQuery);
    });
  }
}

function renderZeroSkipDerivations(derivs, isPublic) {
  if (!Array.isArray(derivs) || !derivs.length) return '';
  return derivs.map((d, idx) => {
    const steps = Array.isArray(d.steps) ? d.steps : [];
    const openAttr = !isPublic ? 'open' : '';
    return `<details class="disclosure derivation-card" ${openAttr}>
      <summary>
        <span>推导 ${idx + 1}：${formatMathHtml(d.title || '')}</span>
        <span class="badge" style="margin-left:auto;margin-right:8px;">共 ${steps.length} 步</span>
      </summary>
      <div class="disclosure-body">
        ${d.goal ? `<div class="derivation-goal"><strong>推导目标：</strong>${formatMathHtml(d.goal)}</div>` : ''}
        <div class="derivation-steps">
          ${steps.map(st => `<div class="deriv-step-card">
            <div class="deriv-step-head">
              <span class="deriv-step-num">Step ${esc(st.step)}</span>
              <span>${formatMathHtml(st.action || '')}</span>
            </div>
            ${st.math ? `<div class="formula-box">${formatMathHtml(st.math)}</div>` : ''}
            ${st.why ? `<div class="deriv-step-why"><strong>为什么成立：</strong>${formatMathHtml(st.why)}</div>` : ''}
          </div>`).join('')}
        </div>
        ${d.sanityCheck ? `<div class="sanity-check-box"><strong>量纲 / 极限自检：</strong>${formatMathHtml(d.sanityCheck)}</div>` : ''}
      </div>
    </details>`;
  }).join('');
}

function renderInteractiveMcq({ stateKey, prompt, choices, answerIndex, explanation, picked, btnDataAttr }) {
  const letters = ['A', 'B', 'C', 'D'];
  const isDone = picked !== undefined;
  const isOk = picked === answerIndex;
  return `
    <p style="margin:0 0 10px 0;font-size:15px;font-weight:600;color:var(--color-text-primary);">${formatMathHtml(prompt || '')}</p>
    <div class="quiz-opts">
      ${(choices || []).map((ch, idx) => {
        let cls = 'quiz-opt';
        let statusBadge = '';
        if (isDone) {
          if (idx === answerIndex) {
            cls += ' correct';
            statusBadge = '<span class="opt-status opt-status--ok">✓ 正确</span>';
          } else if (idx === picked) {
            cls += ' wrong';
            statusBadge = '<span class="opt-status opt-status--err">✗ 误选</span>';
          }
        }
        const cleanText = String(ch || '').replace(/^[A-D][.、]\s*/, '');
        return `<button type="button" class="${cls}" ${btnDataAttr}="${esc(stateKey)}" data-oidx="${idx}" aria-pressed="${picked === idx ? 'true' : 'false'}">
          <span class="quiz-letter" aria-hidden="true">${letters[idx] || (idx + 1)}</span>
          <span style="flex:1;">${formatMathHtml(cleanText)}</span>
          ${statusBadge}
        </button>`;
      }).join('')}
    </div>
    ${isDone ? `<div class="quiz-exp"><strong>${isOk ? '回答正确 ✓' : `参考答案：${letters[answerIndex] || (answerIndex + 1)}`}</strong><br>${formatMathHtml(explanation || '')}</div>` : ''}`;
}

function renderLessonPager(currentId) {
  const ordered = getAllReadableItems();
  const idx = ordered.findIndex(x => x.id === currentId);
  if (idx < 0) return '';
  const prev = idx > 0 ? ordered[idx - 1] : null;
  const next = idx + 1 < ordered.length ? ordered[idx + 1] : null;
  const openCmd = (u) => u.id.startsWith('B') ? `openBridge('${esc(u.id)}')` : `openModule('${esc(u.id)}')`;
  return `<nav class="lesson-pager" aria-label="上一节与下一节导航">
    ${prev ? `<button type="button" class="pager-btn" onclick="${openCmd(prev)}">
      <span class="pager-kicker">← 上一节 (${esc(prev.id)})</span>
      <span class="pager-title">${esc(prev.title)}</span>
    </button>` : '<div></div>'}
    ${next ? `<button type="button" class="pager-btn pager-btn--next" onclick="${openCmd(next)}">
      <span class="pager-kicker">下一节 (${esc(next.id)}) →</span>
      <span class="pager-title">${esc(next.title)}</span>
    </button>` : '<div></div>'}
  </nav>`;
}

function renderBridgeQuizHtml(selfQuiz) {
  return selfQuiz.map((q, qi) => `<div class="quiz-card" id="bquiz-${esc(q.id)}">
    <div style="margin-bottom:6px;"><span class="badge badge-bridge">自测 ${qi + 1} · ${esc(q.id)}</span></div>
    ${renderInteractiveMcq({
      stateKey: q.id,
      prompt: q.prompt,
      choices: q.choices,
      answerIndex: q.answerIndex,
      explanation: q.explanation,
      picked: APP_STATE.bridgeQuizAnswers[q.id],
      btnDataAttr: 'data-bqid'
    })}
  </div>`).join('');
}

function bindBridgeQuizHost(hostEl, selfQuiz) {
  if (!hostEl) return;
  hostEl.innerHTML = renderBridgeQuizHtml(selfQuiz);
  hostEl.querySelectorAll('[data-bqid]').forEach(btn => {
    btn.addEventListener('click', () => {
      const qid = btn.dataset.bqid;
      const oidx = Number(btn.dataset.oidx);
      APP_STATE.bridgeQuizAnswers[qid] = oidx;
      saveState();
      bindBridgeQuizHost(hostEl, selfQuiz);
      renderModuleSidebar();
      const target = hostEl.querySelector(`[data-bqid="${cssEscape(qid)}"][data-oidx="${oidx}"]`);
      if (target) target.focus();
    });
  });
}

function renderBridgeWorkspace(b) {
  const ws = document.getElementById('module-workspace');
  activeLabRedraw = null;
  const isPublic = APP_STATE.readingMode === 'public';
  const bookmarked = isBookmarked(b.id);
  const learned = isUnitCompleted(b.id);
  const glossary = Array.isArray(b.symbolGlossary) ? b.symbolGlossary : [];
  const figures = (Array.isArray(b.figureIds) ? b.figureIds : []).map(fid => renderFigureCard(fid)).filter(Boolean);
  const concepts = Array.isArray(b.coreConcepts) ? b.coreConcepts : [];
  const derivs = Array.isArray(b.zeroSkipDerivations) ? b.zeroSkipDerivations : [];
  const examples = Array.isArray(b.workedExamples) ? b.workedExamples : [];
  const pitfalls = Array.isArray(b.pitfalls) ? b.pitfalls : [];
  const selfQuiz = Array.isArray(b.selfCheckQuiz) ? b.selfCheckQuiz : [];
  const unlocks = Array.isArray(b.unlocksModules) ? b.unlocksModules : [];

  ws.innerHTML = `<article class="lesson-article">
    ${returnUnitId ? `<div class="return-banner">
      <span>正在补充 <strong>${esc(returnUnitId)}</strong> 所需的先修桥接短课</span>
      <button type="button" class="btn-filled btn-sm" onclick="openModule('${esc(returnUnitId)}')">← 返回 ${esc(returnUnitId)} 继续阅读</button>
    </div>` : ''}

    <nav class="lesson-mini-toc" aria-label="本节目录跳转">
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-intro" onclick="scrollToLessonSection('sec-bridge-intro')">直觉与起点</button>
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-glossary" onclick="scrollToLessonSection('sec-bridge-glossary')">符号词典</button>
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-figures" onclick="scrollToLessonSection('sec-bridge-figures')">图示精讲</button>
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-concepts" onclick="scrollToLessonSection('sec-bridge-concepts')">核心概念</button>
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-derivs" onclick="scrollToLessonSection('sec-bridge-derivs')">零跳步推导</button>
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-examples" onclick="scrollToLessonSection('sec-bridge-examples')">例题与排雷</button>
      <button type="button" class="toc-pill" data-toc-target="sec-bridge-quiz" onclick="scrollToLessonSection('sec-bridge-quiz')">即时自测</button>
    </nav>

    <header class="lesson-header">
      <div class="lesson-meta-row">
        <span class="badge badge-bridge">${esc(b.id)} · 高中桥接短课</span>
        <span class="badge badge-L0">${esc(b.tier || 'L0')}</span>
        <span class="badge">建议 ${esc(b.readMinutes || 12)} 分钟</span>
      </div>
      <h2 class="lesson-title">${esc(b.title)}</h2>
      <p class="lesson-en-title">${esc(b.titleEn || '')}</p>
      <div class="lesson-actions-row">
        <button type="button" class="bookmark-btn" data-bookmark-id="${esc(b.id)}" aria-pressed="${bookmarked ? 'true' : 'false'}" onclick="toggleBookmark('${esc(b.id)}', '#module-workspace [data-bookmark-id]')">${bookmarked ? '★ 已收藏' : '☆ 收藏'}</button>
        <button type="button" class="learned-btn" data-learned-id="${esc(b.id)}" aria-pressed="${learned ? 'true' : 'false'}" onclick="toggleUnitCompleted('${esc(b.id)}', '#module-workspace [data-learned-id]')">${learned ? '✓ 本节已学' : '○ 标记本节已学'}</button>
        ${b.docPath ? `<button type="button" class="btn-tonal btn-sm" data-open-chapter="${esc(b.docPath)}">阅读完整 Markdown 原文</button>` : ''}
      </div>
    </header>

    <div class="prereq-banner">
      <div class="prereq-banner-title">高中起点 & 解锁下游课程</div>
      <div style="margin-bottom:8px;"><strong>从这里出发：</strong>${formatMathHtml(b.hsStartingPoint || '')}</div>
      <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
        <span style="font-size:13px;font-weight:600;">学完可顺畅解锁：</span>
        ${unlocks.map(uid => `<button type="button" class="chip chip-compact" onclick="openModule('${esc(uid)}')">${esc(uid)} →</button>`).join('')}
      </div>
    </div>

    <section class="lesson-sec" id="sec-bridge-intro">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">1</span>从高中直觉切入</h3>
      <div class="hs-story-box">
        <div class="hs-story-kicker">为什么要补这节桥接短课？</div>
        <p>${formatMathHtml(b.publicHook || '')}</p>
      </div>
      <div class="feedback-banner"><strong>核心一句话直觉：</strong>${formatMathHtml(b.intuition || '')}</div>
    </section>

    <section class="lesson-sec" id="sec-bridge-glossary">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">2</span>逐符号速查词典</h3>
      <div class="table-wrap">
        <table class="atlas-table">
          <thead><tr><th>符号</th><th>名称</th><th>通俗含义</th><th>高中类比</th></tr></thead>
          <tbody>
            ${glossary.map(g => `<tr>
              <td class="glossary-sym">${formatMathHtml(g.symbol)}</td>
              <td style="font-weight:600;white-space:nowrap;">${esc(g.name)}</td>
              <td>${formatMathHtml(g.plainMeaning)}</td>
              <td style="color:var(--color-text-secondary);">${formatMathHtml(g.hsAnalogy)}</td>
            </tr>`).join('')}
          </tbody>
        </table>
      </div>
    </section>

    ${figures.length ? `<section class="lesson-sec" id="sec-bridge-figures">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">3</span>图示精讲画廊（点击可放大）</h3>
      <div class="figure-gallery">${figures.join('')}</div>
    </section>` : ''}

    <section class="lesson-sec" id="sec-bridge-concepts">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">4</span>核心概念骨架</h3>
      <div class="ladder-stack">
        ${concepts.map((c, idx) => `<div class="ladder-card">
          <div class="ladder-stage-tag">核心概念 ${idx + 1}</div>
          <h4>${formatMathHtml(c.title)}</h4>
          <p>${formatMathHtml(c.plainExplanation)}</p>
          ${c.formula ? `<div class="formula-box">${formatMathHtml(c.formula)}</div>` : ''}
          ${c.sanityCheck ? `<div class="ladder-example"><strong>手算自检：</strong>${formatMathHtml(c.sanityCheck)}</div>` : ''}
        </div>`).join('')}
      </div>
    </section>

    <section class="lesson-sec" id="sec-bridge-derivs">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">5</span>零跳步可展开推导</h3>
      ${renderZeroSkipDerivations(derivs, isPublic)}
    </section>

    <section class="lesson-sec" id="sec-bridge-examples">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">6</span>分步算例与常见误区排雷</h3>
      ${examples.map((ex, i) => `<div class="example-card">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
          <span class="badge badge-bridge">算例 ${i + 1}</span>
          <h4 style="margin:0;font-size:16px;">${formatMathHtml(ex.title)}</h4>
        </div>
        <p style="margin:6px 0 10px 0;font-size:14.5px;"><strong>题目：</strong>${formatMathHtml(ex.problem)}</p>
        <ol class="example-steps-list">${(ex.steps || []).map(st => `<li>${formatMathHtml(st)}</li>`).join('')}</ol>
        <div class="feedback-banner ok"><strong>答案：</strong>${formatMathHtml(ex.answer || '')}${ex.takeaway ? `<br><strong>要点：</strong>${formatMathHtml(ex.takeaway)}` : ''}</div>
      </div>`).join('')}
      ${pitfalls.length ? `<div class="card" style="background:var(--color-surface-subtle);margin-top:16px;">
        <h4 style="margin:0 0 10px 0;font-size:15.5px;color:var(--err);">新手高频误区排雷</h4>
        <ul style="margin:0;padding-left:20px;display:flex;flex-direction:column;gap:7px;font-size:14.5px;">
          ${pitfalls.map(p => `<li>${formatMathHtml(p)}</li>`).join('')}
        </ul>
      </div>` : ''}
    </section>

    ${selfQuiz.length ? `<section class="lesson-sec" id="sec-bridge-quiz">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">7</span>即时过关自测（${selfQuiz.length} 题）</h3>
      <div id="bridge-quiz-host"></div>
    </section>` : ''}

    ${renderLessonPager(b.id)}
  </article>`;

  if (selfQuiz.length) {
    bindBridgeQuizHost(ws.querySelector('#bridge-quiz-host'), selfQuiz);
  }
  bindLessonTocSpy(ws);
}

function renderPoePredictHtml(unitId, poe) {
  const key = `${unitId}:predict`;
  return renderInteractiveMcq({
    stateKey: key,
    prompt: poe.predictQuestion,
    choices: poe.predictChoices,
    answerIndex: poe.predictAnswerIndex,
    explanation: poe.predictExplanation,
    picked: APP_STATE.poeAnswers[key],
    btnDataAttr: 'data-poe-key'
  });
}

function renderPoeCheckHtml(unitId, poe) {
  const key = `${unitId}:check`;
  return renderInteractiveMcq({
    stateKey: key,
    prompt: poe.checkQuestion,
    choices: poe.checkChoices,
    answerIndex: poe.checkAnswerIndex,
    explanation: poe.checkExplanation,
    picked: APP_STATE.poeAnswers[key],
    btnDataAttr: 'data-poe-key'
  });
}

function isStrictPredictMode() {
  return APP_STATE.strictPredictMode !== false;
}

function isPoeUnlocked(unitId) {
  return (
    APP_STATE.poeAnswers[`${unitId}:predict`] !== undefined ||
    Boolean(APP_STATE.poeSkipped && APP_STATE.poeSkipped[unitId])
  );
}

function isUnitRevealed(unitId) {
  return !isStrictPredictMode() || isPoeUnlocked(unitId);
}

function setStudyMode(mode, rootEl, unitId) {
  const nextStrict = mode === 'strict';
  APP_STATE.strictPredictMode = nextStrict;
  if (nextStrict && APP_STATE.poeSkipped && APP_STATE.poeSkipped[unitId] && APP_STATE.poeAnswers[`${unitId}:predict`] === undefined) {
    delete APP_STATE.poeSkipped[unitId];
  }
  saveState();
  syncPoeUnlockState(rootEl, unitId);
  showToast(nextStrict
    ? '已切回「严格先预测」模式：未预测单元的实验读数与完整推导将在预测前保持隐藏'
    : '已切换到「自由自学浏览」模式：本页全部推导、核心公式、反例与例题已展开');
}

function syncPoeUnlockState(rootEl, unitId) {
  if (!rootEl) return;
  const strictMode = isStrictPredictMode();
  const unlocked = isUnitRevealed(unitId);
  const article = rootEl.querySelector('.lesson-article');
  const hasPoe = Boolean(rootEl.querySelector('.poe-shell'));
  const postlabLocked = hasPoe && !unlocked;
  if (article) {
    article.setAttribute('data-study-mode', strictMode ? 'strict' : 'browse');
    article.setAttribute('data-postlab-locked', postlabLocked ? '1' : '0');
  }
  const shell = rootEl.querySelector('.poe-shell');
  if (shell) {
    shell.setAttribute('data-poe-unlocked', unlocked ? '1' : '0');
  }
  rootEl.querySelectorAll('.poe-operate-gated, .poe-observe-gated, .poe-explain-gated, .poe-postlab-gated, .poe-preset-hint, .poe-synthesis-box').forEach(el => {
    const isPostlab = el.classList.contains('poe-postlab-gated');
    const isVisible = isPostlab ? !postlabLocked : unlocked;
    el.setAttribute('aria-hidden', isVisible ? 'false' : 'true');
    if (
      isPostlab ||
      el.classList.contains('poe-operate-gated') ||
      el.classList.contains('poe-observe-gated') ||
      el.classList.contains('poe-explain-gated')
    ) {
      el.inert = !isVisible;
      if (isVisible) {
        el.removeAttribute('inert');
      } else {
        el.setAttribute('inert', '');
      }
    }
  });
  rootEl.querySelectorAll('button[data-study-mode]').forEach(btn => {
    const active = (btn.dataset.studyMode === 'strict') === strictMode;
    btn.setAttribute('aria-pressed', active ? 'true' : 'false');
  });
  const modeHint = rootEl.querySelector('#study-mode-hint');
  if (modeHint) {
    if (!strictMode) {
      modeHint.textContent = '自由自学浏览已开启：同页全部核心公式、零跳步推导、反例与例题均直接可读，可随时切回严格先预测。';
    } else if (unlocked) {
      modeHint.textContent = '严格先预测已完成解锁：本节交互实验台、核心公式、完整推导与例题现已全部展开（零删减）。';
    } else {
      modeHint.textContent = '严格先预测已开启：在完成第 4 节 Step 1 预测前，实验读数与第 5–6 节公式/推导/反例/例题均隐藏防剧透。';
    }
  }
  const labMount = rootEl.querySelector('#lab-mount');
  if (labMount) {
    labMount.dataset.poePredicted = unlocked ? '1' : '0';
  }
  if (typeof activeLabRedraw === 'function') {
    activeLabRedraw();
    if (unlocked && typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(() => {
        if (typeof activeLabRedraw === 'function') activeLabRedraw();
      });
    }
  }
}

function bindPoeMcqHost(hostEl, unitId, poe, kind, onAnswered = null) {
  if (!hostEl) return;
  hostEl.innerHTML = kind === 'predict' ? renderPoePredictHtml(unitId, poe) : renderPoeCheckHtml(unitId, poe);
  hostEl.querySelectorAll('[data-poe-key]').forEach(btn => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.poeKey;
      const oidx = Number(btn.dataset.oidx);
      APP_STATE.poeAnswers[key] = oidx;
      saveState();
      bindPoeMcqHost(hostEl, unitId, poe, kind, onAnswered);
      if (typeof onAnswered === 'function') {
        onAnswered(kind, oidx);
      }
      const target = hostEl.querySelector(`[data-poe-key="${cssEscape(key)}"][data-oidx="${oidx}"]`);
      if (target) target.focus();
    });
  });
}

function applyPoePreset(labMount, presetValues, presetChips) {
  if (!labMount) return;
  labMount.dataset.applyingPoePreset = '1';
  try {
    // 1) Switch any required mode chips first (e.g. data-qm, data-fn, data-vf, data-dist, data-w)
    if (presetChips && typeof presetChips === 'object') {
      Object.entries(presetChips).forEach(([attr, val]) => {
        if (!/^[a-zA-Z0-9_-]+$/.test(attr)) return;
        const chipEl = labMount.querySelector(`[${attr}="${cssEscape(String(val))}"]`);
        if (chipEl && typeof chipEl.click === 'function') {
          chipEl.click();
        }
      });
    }

    const entries = (presetValues && typeof presetValues === 'object') ? Object.entries(presetValues) : [];
    const applySliders = () => {
      entries.forEach(([sliderId, val]) => {
        const el = labMount.querySelector('#' + cssEscape(sliderId)) || document.getElementById(sliderId);
        if (el) {
          el.value = String(val);
          const valBadge = labMount.querySelector('#' + cssEscape(sliderId) + '-val') ||
            (el.closest && el.closest('.ctrl-row') ? el.closest('.ctrl-row').querySelector('.ctrl-val') : null);
          if (valBadge) valBadge.textContent = String(val);
        }
      });
    };

    // 2) Pass 1: apply slider values and trigger a single redraw (no redundant synthetic input double-redraw)
    applySliders();
    if (typeof activeLabRedraw === 'function') {
      activeLabRedraw();
    }

    // 3) Pass 2: if a dynamic max/min bound changed during Pass 1 (e.g. M12 #m12-k), re-apply and redraw once
    const needsSecondPass = entries.some(([sliderId, val]) => {
      const el = labMount.querySelector('#' + cssEscape(sliderId)) || document.getElementById(sliderId);
      if (!el) return false;
      const targetNum = Number(val);
      const curNum = Number(el.value);
      if (!Number.isFinite(targetNum) || !Number.isFinite(curNum)) return false;
      const minAttr = el.min !== '' ? Number(el.min) : -Infinity;
      const maxAttr = el.max !== '' ? Number(el.max) : Infinity;
      const expectedNum = Math.max(minAttr, Math.min(maxAttr, targetNum));
      return Math.abs(curNum - expectedNum) > 1e-6;
    });
    if (needsSecondPass) {
      applySliders();
      if (typeof activeLabRedraw === 'function') {
        activeLabRedraw();
      }
    }
  } finally {
    delete labMount.dataset.applyingPoePreset;
  }
}

function renderModuleWorkspace() {
  renderModuleSidebar();
  const bridge = getBridges().find(b => b.id === activeModuleId);
  if (bridge) {
    renderBridgeWorkspace(bridge);
    return;
  }

  const allItems = getAllStudioItems();
  const m = allItems.find(x => x.id === activeModuleId) || allItems[0];
  if (!m) return;
  const guide = getLessonGuide(m.id);
  const dm = DOMAIN_META[m.domain] || DOMAIN_META.math;
  const ws = document.getElementById('module-workspace');
  activeLabRedraw = null;

  const depthLayer = getDepthLayer();
  const isSpark = depthLayer === 'spark';
  const isHorizon = depthLayer === 'horizon';
  const isPublic = isSpark;
  const bookmarked = isBookmarked(m.id);
  const learned = isUnitCompleted(m.id);
  const modQuizzes = (ATLAS_DATA.content.quizzes || []).filter(q => q.moduleId === m.id);
  const tbFile = m.textbookFile || m.docPath || '';
  const spark = getSparkForUnit(m.id);
  const unitArch = getUnitRegistry()[m.id] || null;
  const pillarObj = unitArch ? getPillars().find(p => p.pillarId === unitArch.pillarId) : null;
  const directBridgeIds = getDirectJitBridgeIds(m.id);
  const directBridges = directBridgeIds.map(bid => getBridges().find(b => b.id === bid)).filter(Boolean);
  const ahaValue = (APP_STATE.discoveryLog && APP_STATE.discoveryLog[m.id]) || '';

  const prereqs = (guide && Array.isArray(guide.prerequisites)) ? guide.prerequisites : [];
  const glossary = (guide && Array.isArray(guide.symbolGlossary)) ? guide.symbolGlossary : [];
  const ladderSteps = (guide && Array.isArray(guide.ladderSteps)) ? guide.ladderSteps : [];
  const figureCards = ((guide && Array.isArray(guide.figureIds)) ? guide.figureIds : [])
    .map(fid => renderFigureCard(fid))
    .filter(Boolean);
  const derivs = (guide && Array.isArray(guide.zeroSkipDerivations)) ? guide.zeroSkipDerivations : [];
  const conds = (guide && Array.isArray(guide.conditionsAndCounterexamples)) ? guide.conditionsAndCounterexamples : [];
  const poe = (guide && guide.poeLab) ? guide.poeLab : null;
  const strictMode = isStrictPredictMode();
  const poeUnlocked = isUnitRevealed(m.id);
  const postlabLocked = Boolean(poe) && !poeUnlocked;
  const guideExamples = (guide && Array.isArray(guide.workedExamples) && guide.workedExamples.length) ? guide.workedExamples : [];
  const fallbackExamples = Array.isArray(m.workedExamples) ? m.workedExamples : [];
  const eqs = Array.isArray(m.coreEquations) ? m.coreEquations : [];
  const pitfalls = Array.isArray(m.pitfalls) ? m.pitfalls : [];

  const storyParas = guide && guide.hsEntryStory
    ? String(guide.hsEntryStory).split(/\n\s*\n/).map(p => p.trim()).filter(Boolean)
    : (m.publicHook ? [m.publicHook] : []);

  ws.innerHTML = `<article class="lesson-article" data-study-mode="${strictMode ? 'strict' : 'browse'}" data-postlab-locked="${postlabLocked ? '1' : '0'}">
    <nav class="lesson-mini-toc" aria-label="本节目录跳转">
      <button type="button" class="toc-pill" data-toc-target="sec-intuition" onclick="scrollToLessonSection('sec-intuition')">直觉导读</button>
      <button type="button" class="toc-pill" data-toc-target="sec-glossary" onclick="scrollToLessonSection('sec-glossary')">符号词典</button>
      <button type="button" class="toc-pill" data-toc-target="sec-figures" onclick="scrollToLessonSection('sec-figures')">图示精讲</button>
      <button type="button" class="toc-pill" data-toc-target="sec-poe-lab" onclick="scrollToLessonSection('sec-poe-lab')">POE 互动实验</button>
      <button type="button" class="toc-pill" data-toc-target="sec-derivations" data-toc-postlab="1" onclick="scrollToLessonSection('sec-derivations')">零跳步推导</button>
      <button type="button" class="toc-pill" data-toc-target="sec-examples" data-toc-postlab="1" onclick="scrollToLessonSection('sec-examples')">例题与自测</button>
    </nav>

    <header class="lesson-header">
      <div class="lesson-meta-row">
        <span class="badge ${dm.badge}">${esc(m.id)} · ${dm.label}</span>
        ${pillarObj ? `<span class="badge badge-primer">${esc(pillarObj.pillarId)} · ${unitArch.trackRole === 'branch' ? '进阶分支' : '核心主干'}</span>` : ''}
        <span class="badge badge-${esc(m.tier || 'L1')}">${esc(m.tier || 'L1')}</span>
        <span class="badge">${esc((guide && guide.readingTime) ? guide.readingTime : ('建议 ' + (m.readMinutes || 15) + ' 分钟'))}</span>
      </div>
      <h2 class="lesson-title">${esc(m.title)}</h2>
      <p class="lesson-en-title">${esc(m.enTitle || '')}</p>
      <div class="lesson-actions-row">
        <button type="button" class="bookmark-btn" data-bookmark-id="${esc(m.id)}" aria-pressed="${bookmarked ? 'true' : 'false'}" onclick="toggleBookmark('${esc(m.id)}', '#module-workspace [data-bookmark-id]')">${bookmarked ? '★ 已收藏' : '☆ 收藏'}</button>
        <button type="button" class="learned-btn" data-learned-id="${esc(m.id)}" aria-pressed="${learned ? 'true' : 'false'}" onclick="toggleUnitCompleted('${esc(m.id)}', '#module-workspace [data-learned-id]')">${learned ? '✓ 本节已学' : '○ 标记本节已学'}</button>
        ${tbFile ? `<button type="button" class="btn-tonal btn-sm" data-open-chapter="${esc(tbFile)}">阅读完整 Markdown 原文</button>` : ''}
        ${modQuizzes.length ? `<button type="button" class="btn-outlined btn-sm" onclick="openModuleQuiz('${esc(m.id)}')">本节 ${modQuizzes.length} 题诊断自测 →</button>` : ''}
      </div>
      <div class="depth-layer-bar" id="depth-layer-bar">
        <div class="depth-layer-switch" role="group" aria-label="三层渐进深度切换">
          <button type="button" class="depth-layer-btn" data-depth-layer="spark" aria-pressed="${isSpark ? 'true' : 'false'}">🌱 好奇直觉</button>
          <button type="button" class="depth-layer-btn" data-depth-layer="rigor" aria-pressed="${depthLayer === 'rigor' ? 'true' : 'false'}">📐 零跳步推演</button>
          <button type="button" class="depth-layer-btn" data-depth-layer="horizon" aria-pressed="${isHorizon ? 'true' : 'false'}">🧭 进阶与前沿</button>
        </div>
        <span class="depth-layer-hint">${isSpark ? '好奇直觉层：先看生活现象、紧凑图示卡与实验，符号表收纳为按需抽屉，轻装起步。' : (depthLayer === 'rigor' ? '零跳步推演层：展开逐符号词典与全量图示画廊，稳步跟进每一步推导。' : '进阶与前沿层：默认展开全部推导、边界反例、传统课本盲区与真实世界透镜。')}</span>
      </div>
      ${poe ? `<div class="study-mode-bar" id="study-mode-bar">
        <div class="study-mode-switch" id="study-mode-toggle" role="group" aria-label="学习浏览模式切换">
          <button type="button" class="study-mode-btn" data-study-mode="strict" aria-pressed="${strictMode ? 'true' : 'false'}">🔒 严格先预测</button>
          <button type="button" class="study-mode-btn" data-study-mode="browse" aria-pressed="${!strictMode ? 'true' : 'false'}">📖 自由自学浏览</button>
        </div>
        <span class="study-mode-hint" id="study-mode-hint">${!strictMode ? '自由自学浏览已开启：同页全部核心公式、零跳步推导、反例与例题均直接可读，可随时切回严格先预测。' : (poeUnlocked ? '探索预测已完成：本节交互实验台、核心公式、完整推导与课本盲区已全部为你展开。' : '探索保护已开启（防剧透）：先凭直觉完成第 4 节 Step 1 预测，再看实验读数与完整推导，最容易留下深刻直觉。')}</span>
      </div>` : ''}
    </header>

    ${(prereqs.length || directBridges.length) ? `<div class="prereq-banner" aria-label="先修与按需零羞耻桥接">
      <div class="prereq-banner-title">先修与零羞耻按需补丁 · 没记住前置符号完全正常，点开即查、不必离开本课</div>
      <div class="prereq-list">
        ${prereqs.map(pr => {
          const isBr = pr.type === 'bridge' || String(pr.id || '').startsWith('B');
          const clickFn = isBr ? `openBridge('${esc(pr.id)}', '${esc(m.id)}')` : `openModule('${esc(pr.id)}')`;
          return `<div class="prereq-item">
            <button type="button" class="chip chip-compact" onclick="${clickFn}">${isBr ? '⚡ ' : ''}${esc(pr.label || pr.id)} →</button>
            <span class="prereq-why">${formatMathHtml(pr.why || '')}</span>
          </div>`;
        }).join('')}
      </div>
      ${directBridges.length ? directBridges.map(br => `<details class="jit-escape-drawer">
        <summary>
          <span>🛟 就在本页速查（5 分钟零羞耻补丁）：${esc(br.id)} ${esc(br.title)}</span>
          <span style="font-family:var(--font-mono);font-size:11px;">展开速查 ▾</span>
        </summary>
        <div class="jit-escape-body">
          <div style="font-size:13.5px;line-height:1.6;"><strong>从高中出发：</strong>${formatMathHtml(br.hsStartingPoint || br.intuition || '')}</div>
          ${Array.isArray(br.symbolGlossary) && br.symbolGlossary.length ? `<div class="table-wrap"><table class="atlas-table">
            <thead><tr><th>符号</th><th>含义</th><th>高中类比</th></tr></thead>
            <tbody>${br.symbolGlossary.slice(0, 5).map(g => `<tr>
              <td class="glossary-sym">${formatMathHtml(g.symbol)}</td>
              <td>${formatMathHtml(g.plainMeaning)}</td>
              <td style="color:var(--color-text-secondary);">${formatMathHtml(g.hsAnalogy || '')}</td>
            </tr>`).join('')}</tbody>
          </table></div>` : ''}
          ${Array.isArray(br.coreConcepts) && br.coreConcepts.length ? `<div style="font-size:13px;background:var(--color-surface-subtle);padding:10px 12px;border-radius:8px;">
            <strong>最关键一条直觉：</strong>${formatMathHtml(br.coreConcepts[0].plainExplanation || '')}
            ${br.coreConcepts[0].formula ? `<div class="formula-box" style="margin-top:6px;">${formatMathHtml(br.coreConcepts[0].formula)}</div>` : ''}
          </div>` : ''}
          <div style="display:flex;justify-content:flex-end;">
            <button type="button" class="btn-tonal btn-sm" onclick="openBridge('${esc(br.id)}', '${esc(m.id)}')">打开完整 ${esc(br.id)} 短课与自测 →</button>
          </div>
        </div>
      </details>`).join('') : ''}
    </div>` : ''}

    <!-- ① 从高中出发：好奇火花、生活直觉与三阶阶梯 -->
    <section class="lesson-sec" id="sec-intuition">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">1</span>从高中出发：好奇火花与生活直觉</h3>
      ${spark ? `<div class="lesson-spark-callout">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
          <span class="badge badge-bridge">⚡ 好奇火花 · ${esc(spark.badge || '3 分钟问题')}</span>
          <span style="font-size:12px;color:var(--color-text-secondary);">日常锚点：${esc(spark.everydayAnchor || '')}</span>
        </div>
        <div style="font-size:15.5px;font-weight:700;color:var(--color-text-primary);margin-bottom:6px;">${formatMathHtml(spark.title || '')}</div>
        <div style="font-size:14px;color:var(--color-text-secondary);line-height:1.65;margin-bottom:6px;">${formatMathHtml(spark.paradox || '')}</div>
        <div style="font-size:13px;color:var(--color-primary);line-height:1.58;"><strong>科学思维钥匙：</strong>${formatMathHtml(spark.thinkingMethod || '')}</div>
        ${spark.spoilerSafeBlindSpot ? `<div style="font-size:12.5px;color:var(--color-text-secondary);margin-top:6px;padding-top:6px;border-top:1px dashed var(--color-border);"><strong>为什么这节值得精读：</strong>${formatMathHtml(spark.spoilerSafeBlindSpot)}</div>` : ''}
      </div>` : ''}
      ${storyParas.length ? `<div class="hs-story-box">
        <div class="hs-story-kicker">生活与高中起点引子</div>
        ${storyParas.map(p => `<p>${formatMathHtml(p)}</p>`).join('')}
      </div>` : ''}
      ${m.intuition ? `<div class="feedback-banner"><strong>核心一句话直觉：</strong>${formatMathHtml(m.intuition)}</div>` : ''}
      ${ladderSteps.length ? `<div class="ladder-stack">
        ${ladderSteps.map((st, idx) => {
          if (idx >= 2 || (isSpark && idx >= 1)) {
            return `<details class="disclosure" ${isHorizon ? 'open' : ''}>
              <summary><span><span class="badge ${idx >= 2 ? 'badge-L3' : 'badge-L2'}" style="margin-right:6px;">${esc(st.stage || ('第 ' + (idx + 1) + ' 阶'))}</span>${formatMathHtml(st.title || '')}</span></summary>
              <div class="disclosure-body">
                <p style="margin:0 0 10px 0;">${formatMathHtml(st.body || '')}</p>
                ${st.example ? `<div class="ladder-example"><strong>动手案例：</strong>${formatMathHtml(st.example)}</div>` : ''}
              </div>
            </details>`;
          }
          return `<div class="ladder-card">
            <div class="ladder-stage-tag">${esc(st.stage || ('第 ' + (idx + 1) + ' 阶'))}</div>
            <h4>${formatMathHtml(st.title || '')}</h4>
            <p>${formatMathHtml(st.body || '')}</p>
            ${st.example ? `<div class="ladder-example"><strong>动手例子：</strong>${formatMathHtml(st.example)}</div>` : ''}
          </div>`;
        }).join('')}
      </div>` : ''}
    </section>

    <!-- ② 按需逐符号速查抽屉 -->
    ${glossary.length ? `<section class="lesson-sec" id="sec-glossary">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">2</span>逐符号速查词典（共 ${glossary.length} 个核心符号）</h3>
      <details class="symbol-drawer" ${isSpark ? '' : 'open'}>
        <summary>
          <span>📖 ${isSpark ? '遇到陌生符号再点开速查（已收起以减少视觉负担）' : '逐符号速查词典（已展开）'}</span>
          <span style="font-family:var(--font-mono);font-size:11.5px;">${glossary.length} 项 ▾</span>
        </summary>
        <div class="table-wrap" style="margin-top:10px;">
          <table class="atlas-table">
            <thead><tr><th>符号</th><th>名称</th><th>通俗含义</th><th>单位 / 类型</th><th>高中类比</th></tr></thead>
            <tbody>
              ${glossary.map(g => `<tr>
                <td class="glossary-sym">${formatMathHtml(g.symbol)}</td>
                <td style="font-weight:600;white-space:nowrap;">${esc(g.name)}</td>
                <td>${formatMathHtml(g.plainMeaning)}</td>
                <td style="font-size:12.5px;color:var(--color-text-muted);">${formatMathHtml(g.unitOrType || '—')}</td>
                <td style="color:var(--color-text-secondary);">${formatMathHtml(g.hsAnalogy || '')}</td>
              </tr>`).join('')}
            </tbody>
          </table>
        </div>
      </details>
    </section>` : ''}

    <!-- ③ 图文精讲画廊（好奇直觉层默认采用单图卡片切换器，避免超长瀑布流） -->
    ${figureCards.length ? `<section class="lesson-sec" id="sec-figures">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">3</span>图示精讲（共 ${figureCards.length} 幅 · 点击可放大）</h3>
      ${(isSpark && figureCards.length > 1 && !FIGURE_DECK_STATE[m.id + ':all']) ? (() => {
        const curIdx = Math.min(figureCards.length - 1, Number(FIGURE_DECK_STATE[m.id] || 0));
        return `<div class="figure-deck-tabs" role="group" aria-label="切换本节图示">
          ${figureCards.map((_fc, idx) => `<button type="button" class="chip chip-compact ${idx === curIdx ? 'selected' : ''}" data-fig-deck-idx="${idx}" aria-pressed="${idx === curIdx ? 'true' : 'false'}">图 ${idx + 1}</button>`).join('')}
          <button type="button" class="btn-outlined btn-sm btn-compact btn-push-right" id="btn-fig-deck-expand-all">展开全部 ${figureCards.length} 幅</button>
        </div>
        <div class="figure-gallery">${figureCards[curIdx]}</div>`;
      })() : `<div class="figure-gallery">${figureCards.join('')}</div>`}
    </section>` : ''}

    <!-- ④ POE 引导式互动实验台（先预测、再操作观察，后进入完整推导） -->
    <section class="lesson-sec" id="sec-poe-lab">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">4</span>${esc((poe && poe.title) ? poe.title : 'POE 引导式互动实验台')}</h3>
      <div class="poe-shell" data-poe-unlocked="${poeUnlocked ? '1' : '0'}">
        ${poe ? `<div class="poe-step-card">
          <div class="poe-step-head">
            <span class="poe-badge">Step 1 · 预测 Predict</span>
            <h4 class="poe-step-title">先根据直觉或手算做个预测，再点击实验验证</h4>
          </div>
          <div id="poe-predict-host"></div>
        </div>` : ''}

        <div class="poe-step-card">
          <div class="poe-step-head">
            <span class="poe-badge">Step 2 · 动手操作 Operate</span>
            <h4 class="poe-step-title">点击一键预设实验或自由拖动滑块实时验证</h4>
          </div>
          ${poe ? `<div class="poe-lock-bar" role="status" aria-live="polite">
            <span>🔒 严格先预测已开启：完成上方 Step 1 预测后，本节实验台、观察要点、Step 4 迁移自检及下方第 5–6 节完整推导与例题将全部自动解锁。</span>
            <div class="poe-postlab-actions">
              <button type="button" class="btn-outlined btn-sm" id="poe-skip-predict-btn">仅解锁本节（跳过预测）</button>
              <button type="button" class="btn-outlined btn-sm" data-switch-study-mode="browse">切到自由自学浏览</button>
            </div>
          </div>` : ''}
          <div class="${poe ? 'poe-operate-gated' : ''}"${poe ? ` aria-hidden="${poeUnlocked ? 'false' : 'true'}"${poeUnlocked ? '' : ' inert'}` : ''}>
            ${poe && Array.isArray(poe.presets) && poe.presets.length ? `<div class="poe-presets-grid" id="poe-presets-host">
              ${poe.presets.map((pr, idx) => `<button type="button" class="poe-preset-btn" data-poe-preset="${idx}" aria-pressed="false">
                <span class="poe-preset-name">${formatMathHtml(pr.name || ('预设 ' + (idx + 1)))}</span>
                <span class="poe-preset-hint" aria-hidden="${poeUnlocked ? 'false' : 'true'}">${formatMathHtml(pr.hint || '')}</span>
              </button>`).join('')}
            </div>` : ''}
            <div id="lab-mount" data-poe-predicted="${poeUnlocked ? '1' : '0'}"></div>
          </div>
        </div>

        ${poe && Array.isArray(poe.observePrompts) && poe.observePrompts.length ? `<div class="poe-step-card">
          <div class="poe-step-head">
            <span class="poe-badge">Step 3 · 观察要点 Observe</span>
            <h4 class="poe-step-title">带着这 ${poe.observePrompts.length} 个问题仔细观察图像与读数变化</h4>
          </div>
          <div class="poe-locked-placeholder">🔒 完成上方 Step 1 预测（或点击“跳过预测”）后，此处将展开本节实验观察要点。</div>
          <div class="poe-observe-gated" aria-hidden="${poeUnlocked ? 'false' : 'true'}"${poeUnlocked ? '' : ' inert'}>
            <ol class="poe-observe-list">
              ${poe.observePrompts.map(op => `<li>${formatMathHtml(op)}</li>`).join('')}
            </ol>
          </div>
        </div>` : ''}

        ${poe ? `<div class="poe-step-card">
          <div class="poe-step-head">
            <span class="poe-badge">Step 4 · 规律总结与自检 Explain</span>
            <h4 class="poe-step-title">提炼规律并完成 1 题迁移自检</h4>
          </div>
          <div class="poe-locked-placeholder">🔒 完成上方 Step 1 预测（或点击“跳过预测”）后，此处将解锁本节实验规律提炼与 Step 4 迁移自检题。</div>
          <div class="poe-explain-gated" aria-hidden="${poeUnlocked ? 'false' : 'true'}"${poeUnlocked ? '' : ' inert'}>
            ${poe.explainSynthesis ? `<div class="poe-synthesis-box" aria-hidden="${poeUnlocked ? 'false' : 'true'}"><strong>实验结论提炼：</strong>${formatMathHtml(poe.explainSynthesis)}</div>` : ''}
            <div id="poe-check-host"></div>
          </div>
        </div>` : ''}
      </div>
    </section>

    <!-- ⑤ 零跳步可展开推导 & 条件反例 -->
    <section class="lesson-sec" id="sec-derivations">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">5</span>零跳步可展开推导、核心公式与适用边界</h3>
      ${poe ? `<div class="poe-postlab-placeholder" data-postlab-placeholder="derivations">
        <div><strong>🔒 严格先预测保护（第 5 节：核心公式、零跳步推导、适用条件与反例）</strong><br>为防止公式结论、推导标题或经典反例在预测前剧透实验结果，本节完整推导已暂存折叠。完成第 4 节 Step 1 预测后将<strong>立即零删减展开</strong>；如需直接查阅，也可一键切到自由自学浏览。</div>
        <div class="poe-postlab-actions">
          <button type="button" class="btn-tonal btn-sm" onclick="scrollToLessonSection('sec-poe-lab')">↑ 返回第 4 节完成预测</button>
          <button type="button" class="btn-outlined btn-sm" data-switch-study-mode="browse">📖 切到自由自学浏览（立即展开）</button>
        </div>
      </div>` : ''}
      <div class="${poe ? 'poe-postlab-gated' : ''}" data-postlab-section="derivations"${poe ? ` aria-hidden="${postlabLocked ? 'true' : 'false'}"${postlabLocked ? ' inert' : ''}` : ''}>
      ${eqs.length ? `<div class="grid-2" style="margin-bottom:16px;">
        ${eqs.map(eq => `<div style="border:1px solid var(--color-border);border-radius:12px;padding:12px 14px;background:var(--color-surface-subtle);">
          <div style="font-size:12.5px;font-weight:700;color:var(--color-primary);">${esc(eq.label || eq.name || '')}</div>
          <div class="formula-box" style="margin:6px 0;">${formatMathHtml(eq.expr || eq.formula || '')}</div>
          <div style="font-size:13px;color:var(--color-text-secondary);line-height:1.58;">${formatMathHtml(eq.meaning || eq.note || '')}</div>
        </div>`).join('')}
      </div>` : ''}

      ${renderZeroSkipDerivations(derivs, isPublic)}

      ${conds.length ? `<h4 style="margin:20px 0 10px 0;font-size:16px;">适用条件与经典反例</h4>
      ${conds.map((c, idx) => `<details class="disclosure" ${!isPublic || idx === 0 ? 'open' : ''}>
        <summary><span>边界 ${idx + 1}：${formatMathHtml(c.condition || '')}</span></summary>
        <div class="disclosure-body">
          <div style="margin-bottom:6px;"><strong>为什么必须满足：</strong>${formatMathHtml(c.whyNecessary || '')}</div>
          <div style="color:var(--err);"><strong>反例警示：</strong>${formatMathHtml(c.counterexample || '')}</div>
        </div>
      </details>`).join('')}` : ''}

      ${pitfalls.length ? `<h4 style="margin:18px 0 10px 0;font-size:16px;">典型误区排雷</h4>
      ${pitfalls.map((p, idx) => {
        const mythText = p.myth || (p.title ? (p.wrong ? p.title + '：' + p.wrong : p.title) : (p.wrong || ''));
        const truthText = p.truth || p.fix || '';
        const counterText = p.counterexample || p.why || '';
        return `<details class="disclosure" ${!isPublic ? 'open' : ''}>
          <summary><span style="color:var(--err);">误区 ${idx + 1}：${formatMathHtml(mythText)}</span></summary>
          <div class="disclosure-body">
            <div style="margin-bottom:6px;"><strong style="color:var(--ok);">纠偏真相：</strong>${formatMathHtml(truthText)}</div>
            <div><strong>定量反例：</strong>${formatMathHtml(counterText)}</div>
          </div>
        </details>`;
      }).join('')}` : ''}

      ${(spark && spark.textbookBlindSpot) ? `<div class="blind-spot-card">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
          <span class="badge badge-warn">🔍 课本与通用 AI 的常见盲区（实测后解锁）</span>
        </div>
        <div style="font-size:14px;line-height:1.65;color:var(--color-text-primary);margin-bottom:8px;"><strong>容易被忽略的陷阱：</strong>${formatMathHtml(spark.textbookBlindSpot.trap || '')}</div>
        <div style="font-size:13.5px;line-height:1.62;color:var(--color-text-secondary);"><strong>科学家的实战启发法：</strong>${formatMathHtml(spark.textbookBlindSpot.scientistHeuristic || '')}</div>
      </div>` : ''}

      ${(spark && Array.isArray(spark.realWorldLens) && spark.realWorldLens.length) ? `<h4 style="margin:18px 0 8px 0;font-size:16px;">真实世界工程与前沿透镜</h4>
      <div class="real-world-grid">
        ${spark.realWorldLens.map(rw => `<div class="real-world-card">
          <div style="font-size:13px;font-weight:700;color:var(--dom-physics);margin-bottom:4px;">${esc(rw.domain || '')}</div>
          <div style="font-size:13px;color:var(--color-text-secondary);line-height:1.6;">${formatMathHtml(rw.mechanism || '')}</div>
        </div>`).join('')}
      </div>` : ''}
      </div>
    </section>

    <!-- ⑥ 完整分步例题与自测入口 -->
    <section class="lesson-sec" id="sec-examples">
      <h3 class="lesson-sec-title"><span class="lesson-sec-num">6</span>完整分步例题与本节诊断自测</h3>
      ${poe ? `<div class="poe-postlab-placeholder" data-postlab-placeholder="examples">
        <div><strong>🔒 严格先预测保护（第 6 节：完整分步例题与本节诊断自测）</strong><br>例题题干与分步解析包含定量结论，完成第 4 节 Step 1 预测后将自动展开，或随时切换到自由自学浏览直接阅读。</div>
        <div class="poe-postlab-actions">
          <button type="button" class="btn-tonal btn-sm" onclick="scrollToLessonSection('sec-poe-lab')">↑ 返回第 4 节完成预测</button>
          <button type="button" class="btn-outlined btn-sm" data-switch-study-mode="browse">📖 切到自由自学浏览（立即展开）</button>
        </div>
      </div>` : ''}
      <div class="${poe ? 'poe-postlab-gated' : ''}" data-postlab-section="examples"${poe ? ` aria-hidden="${postlabLocked ? 'true' : 'false'}"${postlabLocked ? ' inert' : ''}` : ''}>
      <div id="lesson-examples-host"></div>
      ${modQuizzes.length ? `<div class="card" style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;background:var(--color-primary-container);border-color:var(--color-primary);margin-top:18px;">
        <div>
          <div style="font-size:15.5px;font-weight:700;color:var(--color-text-primary);">准备好检验本节掌握程度了吗？</div>
          <div style="font-size:13px;color:var(--color-text-secondary);">题库中共有 ${modQuizzes.length} 道 ${esc(m.id)} 专属分层诊断题（含详细解析与反例验证）。</div>
        </div>
        <button type="button" class="btn-filled" onclick="openModuleQuiz('${esc(m.id)}')">进入 ${esc(m.id)} 诊断自测 →</button>
      </div>` : ''}
      </div>
    </section>

    <section class="aha-lesson-box" aria-label="记录本节 Aha! 发现笔记">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
        <label for="aha-note-input" style="font-size:14px;font-weight:700;color:var(--color-text-primary);">💡 Aha! 发现笔记（选填 · 仅保存在本地浏览器）</label>
        <span style="font-size:12px;color:var(--color-text-muted);">用自己的话记一句「原来如此」，比背十遍公式更牢靠</span>
      </div>
      <textarea id="aha-note-input" class="aha-textarea" placeholder="例如：原来先抓住量纲比值或对称性，就能在动笔算前看清核心规律…">${esc(ahaValue)}</textarea>
      <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:8px;">
        <button type="button" class="btn-filled btn-sm" id="btn-save-aha-note">保存本节发现</button>
      </div>
    </section>

    ${renderLessonPager(m.id)}
  </article>`;

  // Mount live numerical kernel lab (pre-tagged with data-poe-predicted before initial draw)
  const labMount = document.getElementById('lab-mount');
  if (labMount && typeof renderLabForModule === 'function') {
    labMount.dataset.poePredicted = poeUnlocked ? '1' : '0';
    activeLabRedraw = renderLabForModule(m.id, labMount);
  }

  // Bind POE interactive MCQ hosts, anti-spoiler unlock & preset buttons
  if (poe) {
    bindPoeMcqHost(document.getElementById('poe-predict-host'), m.id, poe, 'predict', () => {
      const wasLocked = ws.querySelector('.lesson-article')?.getAttribute('data-postlab-locked') === '1';
      syncPoeUnlockState(ws, m.id);
      if (wasLocked) {
        showToast('预测已提交！实验台、观察要点及第 5–6 节完整推导与例题现已解锁');
      }
    });
    bindPoeMcqHost(document.getElementById('poe-check-host'), m.id, poe, 'check');
    const skipBtn = document.getElementById('poe-skip-predict-btn');
    if (skipBtn) {
      skipBtn.addEventListener('click', () => {
        if (!APP_STATE.poeSkipped || typeof APP_STATE.poeSkipped !== 'object') {
          APP_STATE.poeSkipped = {};
        }
        APP_STATE.poeSkipped[m.id] = true;
        saveState();
        syncPoeUnlockState(ws, m.id);
        showToast('已解锁本节交互实验台、完整推导与例题（其余单元仍保持严格先预测）');
      });
    }
    ws.querySelectorAll('button[data-study-mode]').forEach(btn => {
      btn.addEventListener('click', () => {
        setStudyMode(btn.dataset.studyMode, ws, m.id);
      });
    });
    ws.querySelectorAll('[data-switch-study-mode]').forEach(btn => {
      btn.addEventListener('click', () => {
        setStudyMode(btn.dataset.switchStudyMode, ws, m.id);
      });
    });
    const presetBtns = Array.from(ws.querySelectorAll('[data-poe-preset]'));
    presetBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const idx = Number(btn.dataset.poePreset);
        const preset = poe.presets[idx];
        if (!preset) return;
        presetBtns.forEach(b => {
          const isAct = b === btn;
          b.classList.toggle('active', isAct);
          b.setAttribute('aria-pressed', isAct ? 'true' : 'false');
        });
        applyPoePreset(labMount, preset.values, preset.chips);
        showToast(`已载入预设：${preset.name}`);
      });
    });
  }

  // Render Worked Examples (supports guide.workedExamples or fallback interactive selector with restoreFocusIdx)
  const exHost = document.getElementById('lesson-examples-host');
  if (exHost) {
    if (guideExamples.length) {
      exHost.innerHTML = guideExamples.map((ex, i) => {
        const isWarmup = String(ex.level || '').includes('高中') || i === 0;
        const stepsListHtml = `<ol class="example-steps-list">${(ex.steps || []).map(st => `<li>${formatMathHtml(st)}</li>`).join('')}</ol>`;
        return `<div class="example-card">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
            <span class="badge ${isWarmup ? 'badge-ok' : 'badge-L2'}">${esc(ex.level || ('例题 ' + (i + 1)))}</span>
            <h4 style="margin:0;font-size:16.5px;">${formatMathHtml(ex.title || '')}</h4>
          </div>
          <p style="margin:0 0 10px 0;font-size:14.5px;line-height:1.72;"><strong>问题：</strong>${formatMathHtml(ex.problem || '')}</p>
          ${(isPublic && !isWarmup)
            ? `<details class="disclosure"><summary>展开分步推导（共 ${(ex.steps || []).length} 步）</summary><div class="disclosure-body">${stepsListHtml}</div></details>`
            : stepsListHtml}
          <div class="feedback-banner ok"><strong>结论：</strong>${formatMathHtml(ex.answer || '')}</div>
          ${ex.check ? `<div style="margin-top:8px;font-size:13.5px;color:var(--color-text-secondary);"><strong>自检核验：</strong>${formatMathHtml(ex.check)}</div>` : ''}
        </div>`;
      }).join('');
    } else if (fallbackExamples.length) {
      let exIdx = 0;
      const renderEx = (restoreFocusIdx = null) => {
        const ex = fallbackExamples[exIdx];
        exHost.innerHTML = `
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
            ${fallbackExamples.map((e, i) => `<button type="button" class="chip ${i === exIdx ? 'selected' : ''}" aria-pressed="${i === exIdx ? 'true' : 'false'}" data-ex="${i}">${esc(e.id || ('E' + (i + 1)))} · ${esc(e.title)}</button>`).join('')}
          </div>
          <div class="example-card">
            <h4 style="margin:0 0 8px 0;font-size:16px;">${esc(ex.title)}</h4>
            <p style="margin:0 0 10px 0;font-size:14px;"><strong>设定：</strong>${formatMathHtml(ex.setup)}</p>
            <ol class="example-steps-list">${(ex.steps || []).map(s => `<li>${formatMathHtml(s)}</li>`).join('')}</ol>
            <div class="feedback-banner ok"><strong>验算结论：</strong>${formatMathHtml(ex.result)}</div>
          </div>`;
        exHost.querySelectorAll('[data-ex]').forEach(b => b.addEventListener('click', () => {
          exIdx = +b.dataset.ex;
          renderEx(exIdx);
        }));
        if (restoreFocusIdx !== null) {
          const target = exHost.querySelector(`[data-ex="${restoreFocusIdx}"]`);
          if (target) target.focus();
        }
      };
      renderEx();
    }
  }

  ws.querySelectorAll('[data-depth-layer]').forEach(btn => {
    btn.addEventListener('click', () => {
      setDepthLayer(btn.dataset.depthLayer, true);
    });
  });
  ws.querySelectorAll('[data-fig-deck-idx]').forEach(btn => {
    btn.addEventListener('click', () => {
      FIGURE_DECK_STATE[m.id] = Number(btn.dataset.figDeckIdx);
      renderModuleWorkspace();
    });
  });
  const expandAllFigBtn = ws.querySelector('#btn-fig-deck-expand-all');
  if (expandAllFigBtn) {
    expandAllFigBtn.addEventListener('click', () => {
      FIGURE_DECK_STATE[m.id + ':all'] = true;
      renderModuleWorkspace();
    });
  }
  const saveAhaBtn = ws.querySelector('#btn-save-aha-note');
  const ahaInput = ws.querySelector('#aha-note-input');
  if (saveAhaBtn && ahaInput) {
    saveAhaBtn.addEventListener('click', () => saveDiscoveryNote(m.id, ahaInput.value));
  }

  bindLessonTocSpy(ws);
}

/* ---------------- VIEW 3: 3-LEVEL SEMANTIC-ZOOM SEARCHABLE KNOWLEDGE GRAPH ---------------- */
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

  const domainOrder = ['hs_bridge', 'primer', 'math', 'physics', 'measurement', 'bridge'];
  const maxCoreDepth = Math.max(6, ...Object.values(depth));
  const groups = {};
  const hsBridgeNodes = nodes.filter(n => normalizeDomainKey(n.domain) === 'hs_bridge');
  const primerNodes = nodes.filter(n => normalizeDomainKey(n.domain) === 'primer');

  nodes.forEach(n => {
    const dom = normalizeDomainKey(n.domain);
    let d = depth[n.node_id] || 0;
    if (dom === 'hs_bridge') {
      const idx = Math.max(0, hsBridgeNodes.findIndex(x => x.node_id === n.node_id));
      const span = Math.max(1, hsBridgeNodes.length - 1);
      d = Math.min(maxCoreDepth, Math.round((idx / span) * maxCoreDepth));
    } else if (dom === 'primer') {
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
    laneHeights[dom] = (dom === 'primer' || dom === 'hs_bridge') ? 104 : Math.max(baseRowH, maxStack * 54 + 34);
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
  GRAPH_STATE.selectedPillarId = null;
  GRAPH_STATE.zoomLevel = 'pillar';
  GRAPH_STATE.hideTransitiveShortcuts = true;
  GRAPH_STATE.query = '';
  GRAPH_STATE.domain = 'ALL';
  GRAPH_STATE.tier = 'ALL';
  GRAPH_STATE.edges = { prerequisite: true, tool_for: true, analogy: true, primer_for: true, bridge_for: true };
  GRAPH_STATE.zoom = 1.0;
  const scToggle = document.getElementById('toggle-hide-shortcuts');
  if (scToggle) scToggle.checked = true;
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
  const domEl = document.getElementById('graph-domain-chips');
  const doms = [
    ['ALL', '全部学科'],
    ['hs_bridge', '高中桥接'],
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
    if (GRAPH_STATE.domain !== 'ALL') GRAPH_STATE.zoomLevel = 'atom';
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
      if (GRAPH_STATE.tier !== 'ALL') GRAPH_STATE.zoomLevel = 'atom';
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
    if (GRAPH_STATE.query) GRAPH_STATE.zoomLevel = 'atom';
    renderGraph();
  });

  document.querySelectorAll('.edge-toggle').forEach(cb => cb.addEventListener('change', () => {
    GRAPH_STATE.edges[cb.value] = cb.checked;
    renderGraph();
  }));

  const scToggle = document.getElementById('toggle-hide-shortcuts');
  if (scToggle) {
    scToggle.addEventListener('change', () => {
      GRAPH_STATE.hideTransitiveShortcuts = scToggle.checked;
      renderGraph();
    });
  }

  document.querySelectorAll('#graph-semantic-zoom [data-gzoom-level]').forEach(btn => {
    btn.addEventListener('click', () => {
      const nextLvl = btn.dataset.gzoomLevel || 'pillar';
      setGraphSemanticLevel(nextLvl, nextLvl === 'pillar' ? null : undefined);
    });
  });

  const expandAllBtn = document.getElementById('btn-expand-all-atoms');
  if (expandAllBtn) {
    expandAllBtn.addEventListener('click', () => {
      GRAPH_STATE.zoomLevel = 'atom';
      renderGraph();
    });
  }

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

function setGraphSemanticLevel(level, pillarId = null) {
  GRAPH_STATE.zoomLevel = level || 'pillar';
  if (pillarId !== undefined) GRAPH_STATE.selectedPillarId = pillarId;
  if (GRAPH_STATE.zoomLevel === 'pillar' || GRAPH_STATE.zoomLevel === 'module') {
    GRAPH_STATE.selectedNodeId = null;
    GRAPH_STATE.query = '';
    GRAPH_STATE.domain = 'ALL';
    GRAPH_STATE.tier = 'ALL';
    const gs = document.getElementById('graph-search');
    if (gs) gs.value = '';
    document.querySelectorAll('#graph-domain-chips .chip').forEach(c => {
      const act = c.dataset.val === 'ALL';
      c.classList.toggle('active', act);
      c.setAttribute('aria-pressed', act ? 'true' : 'false');
    });
    document.querySelectorAll('#graph-tier-chips .chip').forEach(c => {
      const act = c.dataset.val === 'ALL';
      c.classList.toggle('active', act);
      c.setAttribute('aria-pressed', act ? 'true' : 'false');
    });
  }
  renderGraph();
}
window.setGraphSemanticLevel = setGraphSemanticLevel;

function renderGraphPillarLevel(wrap, pal) {
  const pillars = getPillars();
  const W = 980, H = 310;
  const cardW = 210, cardH = 190, gap = 24, startX = 32, y0 = 56;
  const pColors = [pal.math, pal.physics, pal.meas, pal.primer];
  const parts = [];
  parts.push(`<svg xmlns="http://www.w3.org/2000/svg" role="region" aria-label="4 大知识支柱宏观图（点击任一支柱下钻到模块层）" width="${Math.round(W * GRAPH_STATE.zoom)}" height="${Math.round(H * GRAPH_STATE.zoom)}" viewBox="0 0 ${W} ${H}">`);
  parts.push(`<title>数学物理知识图谱（4 大知识支柱宏观视图）</title>`);
  parts.push(`<defs><marker id="arr-p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="${pal.outline}"/></marker></defs>`);
  pillars.forEach((p, idx) => {
    const x = startX + idx * (cardW + gap);
    const col = pColors[idx % pColors.length];
    const isSel = GRAPH_STATE.selectedPillarId === p.pillarId;
    if (idx < pillars.length - 1) {
      parts.push(`<line x1="${x + cardW}" y1="${y0 + cardH / 2}" x2="${x + cardW + gap - 4}" y2="${y0 + cardH / 2}" stroke="${pal.outline}" stroke-width="2" marker-end="url(#arr-p)"/>`);
    }
    const bb = (p.backboneUnits || []).join(' → ');
    const br = (p.branchUnits || []).join(' · ') || '无';
    const jit = (p.primaryBridges || []).join(' / ');
    parts.push(`<g class="g-node" data-pid="${esc(p.pillarId)}" tabindex="0" role="button" aria-label="${esc(p.pillarId)} ${esc(p.titleZh)}，点击下钻到模块层" transform="translate(${x},${y0})">
      <title>${esc(p.pillarId)} · ${esc(p.titleZh)}</title>
      <rect width="${cardW}" height="${cardH}" rx="14" fill="${pal.surface}" stroke="${isSel ? pal.primary : col}" stroke-width="${isSel ? 3 : 1.8}"/>
      <rect width="${cardW}" height="8" rx="4" fill="${col}"/>
      <text x="14" y="32" font-size="11" font-family="JetBrains Mono, Consolas, monospace" fill="${col}" font-weight="700">${esc(p.pillarId)} · 支柱 ${p.order}</text>
      <text x="14" y="56" font-size="14.5" font-family="-apple-system, BlinkMacSystemFont, sans-serif" fill="${pal.text}" font-weight="700">${esc(p.titleZh)}</text>
      <text x="14" y="78" font-size="11" font-family="-apple-system, BlinkMacSystemFont, sans-serif" fill="${pal.muted}">${esc((p.tagline || '').slice(0, 16))}</text>
      <text x="14" y="108" font-size="11" font-family="JetBrains Mono, Consolas, monospace" fill="${pal.text}" font-weight="600">主干：${esc(bb)}</text>
      <text x="14" y="130" font-size="10.5" font-family="JetBrains Mono, Consolas, monospace" fill="${pal.muted}">分支：${esc(br)}</text>
      <text x="14" y="150" font-size="10.5" font-family="JetBrains Mono, Consolas, monospace" fill="${pal.bridge}">桥接：${esc(jit)}</text>
      <text x="14" y="175" font-size="11" font-family="-apple-system, BlinkMacSystemFont, sans-serif" fill="${pal.primary}" font-weight="600">点击下钻查看单元 →</text>
    </g>`);
  });
  parts.push('</svg>');
  wrap.innerHTML = parts.join('');
  wrap.querySelectorAll('[data-pid]').forEach(g => {
    const go = () => {
      GRAPH_STATE.selectedPillarId = g.dataset.pid;
      GRAPH_STATE.zoomLevel = 'module';
      renderGraph();
    };
    g.addEventListener('click', go);
    g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
}

function renderGraphModuleLevel(wrap, pal) {
  const pillars = getPillars();
  const focusPillars = GRAPH_STATE.selectedPillarId
    ? pillars.filter(p => p.pillarId === GRAPH_STATE.selectedPillarId)
    : pillars;
  const allUnits = getAllReadableItems();
  const unitMap = {};
  allUnits.forEach(u => { unitMap[u.id] = u; });
  const maxCols = Math.max(1, ...focusPillars.map(p => (p.backboneUnits || []).length + (p.branchUnits || []).length + (p.primaryBridges || []).length));
  const rowH = 112, W = Math.max(980, 48 + maxCols * 150), H = Math.max(240, 48 + focusPillars.length * rowH);
  const pColors = { PL1: pal.math, PL2: pal.physics, PL3: pal.meas, PL4: pal.primer };
  const parts = [];
  parts.push(`<svg xmlns="http://www.w3.org/2000/svg" role="region" aria-label="22 单元主干与分支知识图谱（点击任意单元进入精读或下钻到细粒度节点）" width="${Math.round(W * GRAPH_STATE.zoom)}" height="${Math.round(H * GRAPH_STATE.zoom)}" viewBox="0 0 ${W} ${H}">`);
  parts.push(`<title>数学物理知识图谱（22 单元主干与分支视图）</title>`);
  focusPillars.forEach((p, rIdx) => {
    const yTop = 24 + rIdx * rowH;
    const col = pColors[p.pillarId] || pal.primary;
    parts.push(`<rect x="12" y="${yTop}" width="${W - 24}" height="${rowH - 12}" rx="12" fill="${rIdx % 2 === 0 ? pal.subtle : 'transparent'}" stroke="${pal.border}" stroke-width="1"/>`);
    parts.push(`<text x="24" y="${yTop + 22}" font-size="12" font-weight="700" fill="${col}" font-family="-apple-system, BlinkMacSystemFont, sans-serif">${esc(p.pillarId)} · ${esc(p.titleZh)}</text>`);
    const items = [
      ...(p.backboneUnits || []).map(id => ({ id, role: 'backbone' })),
      ...(p.branchUnits || []).map(id => ({ id, role: 'branch' })),
      ...(p.primaryBridges || []).map(id => ({ id, role: 'bridge' }))
    ];
    items.forEach((it, cIdx) => {
      const u = unitMap[it.id] || { id: it.id, title: it.id };
      const x = 24 + cIdx * 150;
      const y = yTop + 34;
      const isBr = it.role === 'bridge';
      const isBranch = it.role === 'branch';
      const strokeCol = isBr ? pal.bridge : col;
      const dash = isBranch ? 'stroke-dasharray="5,3"' : '';
      const roleTxt = isBr ? '按需桥接' : (isBranch ? '进阶分支' : '核心主干');
      const shortT = (u.title || it.id).split('：')[0].slice(0, 8);
      parts.push(`<g class="g-node" data-uid="${esc(it.id)}" tabindex="0" role="button" aria-label="${esc(it.id)} ${esc(u.title)} (${roleTxt})" transform="translate(${x},${y})">
        <title>${esc(it.id)} · ${esc(u.title)} (${roleTxt})</title>
        <rect width="138" height="52" rx="9" fill="${pal.surface}" stroke="${strokeCol}" stroke-width="${isBranch ? 1.4 : 1.9}" ${dash}/>
        <text x="10" y="19" font-size="10.5" font-family="JetBrains Mono, Consolas, monospace" fill="${strokeCol}" font-weight="700">${esc(it.id)} · ${roleTxt}</text>
        <text x="10" y="39" font-size="11.5" font-family="-apple-system, BlinkMacSystemFont, sans-serif" fill="${pal.text}" font-weight="500">${esc(shortT)}</text>
      </g>`);
    });
  });
  parts.push('</svg>');
  wrap.innerHTML = parts.join('');
  wrap.querySelectorAll('[data-uid]').forEach(g => {
    const pick = () => {
      const uid = g.dataset.uid;
      const firstNode = (ATLAS_DATA.nodes || []).find(n => n.module_id === uid);
      if (firstNode) {
        GRAPH_STATE.selectedNodeId = firstNode.node_id;
        GRAPH_STATE.zoomLevel = 'atom';
        renderGraph();
        syncUrlHash();
      } else if (uid.startsWith('B')) {
        openBridge(uid);
      } else {
        openModule(uid);
      }
    };
    g.addEventListener('click', pick);
    g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
  });
}

function renderGraph(restoreFocusNodeId = null) {
  const nodes = ATLAS_DATA.nodes || [];
  const edges = ATLAS_DATA.edges || [];
  if (!GRAPH_LAYOUT) GRAPH_LAYOUT = computeGraphLayout(nodes, edges);
  const pal = getThemePalette();
  const matchedIds = new Set();

  // Sync semantic zoom buttons
  document.querySelectorAll('#graph-semantic-zoom [data-gzoom-level]').forEach(btn => {
    btn.setAttribute('aria-pressed', btn.dataset.gzoomLevel === GRAPH_STATE.zoomLevel ? 'true' : 'false');
  });
  document.getElementById('graph-zoom-label').textContent = Math.round(GRAPH_STATE.zoom * 100) + '%';

  const headingEl = document.getElementById('graph-heading');
  const hintEl = document.getElementById('graph-toolbar-hint');
  const wrap = document.getElementById('graph-svg-wrap');

  if (GRAPH_STATE.zoomLevel === 'pillar' && !GRAPH_STATE.query && GRAPH_STATE.domain === 'ALL' && GRAPH_STATE.tier === 'ALL' && !GRAPH_STATE.selectedNodeId) {
    if (headingEl) headingEl.textContent = `语义缩放知识图谱 · 第 1 级：4 大知识支柱（底层共 ${nodes.length} 节点）`;
    if (hintEl) hintEl.textContent = '点击任意支柱可逐级下钻到 22 单元视图，或点击右侧按钮直接展开全部 54 个细粒度节点';
    document.getElementById('graph-match-count').textContent = `4 大支柱（汇总 ${nodes.length} 个概念节点）`;
    renderGraphPillarLevel(wrap, pal);
    renderGraphInspector();
    return;
  }

  if (GRAPH_STATE.zoomLevel === 'module' && !GRAPH_STATE.query && GRAPH_STATE.domain === 'ALL' && GRAPH_STATE.tier === 'ALL' && !GRAPH_STATE.selectedNodeId) {
    const pTag = GRAPH_STATE.selectedPillarId ? ` · 聚焦 ${GRAPH_STATE.selectedPillarId}` : ' · 全部 22 单元';
    if (headingEl) headingEl.textContent = `语义缩放知识图谱 · 第 2 级：单元主干与分支${pTag}`;
    if (hintEl) hintEl.textContent = '实线=核心主干，虚线=可选进阶分支，琥珀色=按需高中桥接；点击任一单元即可下钻至细粒度概念节点';
    document.getElementById('graph-match-count').textContent = GRAPH_STATE.selectedPillarId
      ? `聚焦 ${GRAPH_STATE.selectedPillarId}（可切回 4 支柱或展开全部 54 节点）`
      : `22 单元骨架（11 主干 · 5 分支 · 6 桥接）`;
    renderGraphModuleLevel(wrap, pal);
    renderGraphInspector();
    return;
  }

  if (headingEl) {
    headingEl.textContent = `可搜索数学物理知识图谱（${nodes.length} 节点 · ${edges.length} 条关系）`;
  }
  if (hintEl) {
    const scCount = (ATLAS_DATA.curriculumArchitecture && ATLAS_DATA.curriculumArchitecture.transitiveShortcuts && ATLAS_DATA.curriculumArchitecture.transitiveShortcuts.count) || 0;
    hintEl.textContent = GRAPH_STATE.hideTransitiveShortcuts
      ? `左→右按拓扑先修排布（已隐藏 ${scCount} 条传递捷径边以降低视觉缠绕）；点击或 Tab + Enter 选中节点`
      : `左→右按拓扑先修排布（显示全部 ${edges.length} 条关系边）；点击或 Tab + Enter 选中节点`;
  }

  nodes.forEach(n => {
    const domKey = normalizeDomainKey(n.domain);
    const domOk = GRAPH_STATE.domain === 'ALL' || domKey === GRAPH_STATE.domain;
    const tierOk = GRAPH_STATE.tier === 'ALL' || n.tier === GRAPH_STATE.tier;
    const dm = DOMAIN_META[domKey] || DOMAIN_META.math;
    const hay = [
      n.node_id, n.label_zh, n.label_en, n.module_id,
      n.one_liner, n.core_formula, n.applicability, n.pitfall,
      n.doc_path, n.companion_path, n.domain, dm.label, n.tier
    ].join(' ');
    const qOk = matchesTokens(hay, GRAPH_STATE.query);
    if (domOk && tierOk && qOk) matchedIds.add(n.node_id);
  });

  document.getElementById('graph-match-count').textContent = `匹配 ${matchedIds.size} / ${nodes.length} 个概念节点`;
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
    primer_for: pal.primer,
    bridge_for: pal.bridge
  };
  const domColors = {
    hs_bridge: pal.bridge,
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

  GRAPH_LAYOUT.domainOrder.forEach((dom, idx) => {
    const top = GRAPH_LAYOUT.laneTop[dom], lh = GRAPH_LAYOUT.laneHeights[dom];
    const dm = DOMAIN_META[dom] || DOMAIN_META.math;
    svgParts.push(`<rect x="8" y="${top}" width="${W - 16}" height="${lh - 6}" rx="10" fill="${idx % 2 === 0 ? pal.subtle : 'transparent'}" stroke="${pal.border}" stroke-width="1"/>`);
    svgParts.push(`<text x="18" y="${top + 20}" fill="${domColors[dom]}" font-size="12" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, sans-serif">${esc(dm.label)}</text>`);
  });

  const shortcutSet = GRAPH_STATE.hideTransitiveShortcuts ? getTransitiveShortcutKeySet() : null;
  edges.forEach((e, idx) => {
    if (!GRAPH_STATE.edges[e.relation_type]) return;
    const isShortcut = shortcutSet && (shortcutSet.has(`${e.source_id}|${e.target_id}|${e.relation_type}`) || shortcutSet.has(`${e.source_id}|${e.target_id}`));
    if (isShortcut && !(sel && (e.source_id === sel || e.target_id === sel))) return;
    const p1 = GRAPH_LAYOUT.pos[e.source_id], p2 = GRAPH_LAYOUT.pos[e.target_id];
    if (!p1 || !p2) return;
    const isHi = sel && incidentEdges.has(idx);
    const bothMatch = matchedIds.has(e.source_id) && matchedIds.has(e.target_id);
    const opacity = sel ? (isHi ? 0.95 : 0.14) : (bothMatch ? 0.50 : 0.08);
    const stroke = isHi ? pal.primary : (edgeColors[e.relation_type] || pal.outline);
    const dash = e.relation_type === 'analogy'
      ? '6,4'
      : (e.relation_type === 'bridge_for' ? '5,3' : (e.relation_type === 'primer_for' ? '3,3' : ''));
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

  nodes.forEach(n => {
    const p = GRAPH_LAYOUT.pos[n.node_id];
    if (!p) return;
    const isMatch = matchedIds.has(n.node_id);
    const isSel = sel === n.node_id;
    const isNb = !sel || neighborIds.has(n.node_id);
    const op = isSel ? 1 : (isMatch && isNb ? 1 : (isMatch ? 0.65 : 0.14));
    const domKey = normalizeDomainKey(n.domain);
    const col = domColors[domKey] || pal.primary;
    const dm = DOMAIN_META[domKey] || DOMAIN_META.math;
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
    const selPillar = GRAPH_STATE.selectedPillarId ? getPillars().find(p => p.pillarId === GRAPH_STATE.selectedPillarId) : null;
    if (selPillar) {
      box.innerHTML = `<div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:8px;">
        <span class="badge badge-math">${esc(selPillar.pillarId)} · 支柱检视</span>
        <button type="button" class="btn-outlined btn-sm btn-compact" onclick="setGraphSemanticLevel('pillar', null)">← 返回 4 支柱</button>
      </div>
      <h3 style="margin:0 0 6px 0;font-size:16.5px;">${esc(selPillar.titleZh)}</h3>
      <p style="font-size:13.5px;color:var(--color-text-secondary);line-height:1.65;">${formatMathHtml(selPillar.bigIdea || '')}</p>
      <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn-filled btn-sm" onclick="setGraphSemanticLevel('atom', null)">展开全部 54 节点 →</button>
        <button type="button" class="btn-outlined btn-sm" onclick="setGraphSemanticLevel('module', null)">查看全部 22 单元</button>
      </div>`;
      return;
    }
    box.innerHTML = `<div style="font-size:15px;font-weight:700;margin-bottom:8px;">概念节点检视器</div>
      <p style="font-size:13.5px;color:var(--color-text-secondary);line-height:1.68;">支持三级语义缩放（4 支柱 → 22 单元 → 全部 ${nodes.length} 个细粒度概念节点）。点击左侧图谱任意支柱、单元或概念节点（或使用 Tab 键 + Enter / Space），即可查看直觉、核心公式、适用边界、典型误区与上下游依赖。</p>
      <div style="margin-top:10px;display:flex;gap:6px;flex-wrap:wrap;">
        <button type="button" class="btn-tonal btn-sm" onclick="setGraphSemanticLevel('module', null)">切到 22 单元图</button>
        <button type="button" class="btn-outlined btn-sm" onclick="setGraphSemanticLevel('atom', null)">展开全部 54 节点</button>
      </div>`;
    return;
  }
  const domKey = normalizeDomainKey(n.domain);
  const dm = DOMAIN_META[domKey] || DOMAIN_META.math;
  const incoming = edges.filter(e => e.target_id === n.node_id);
  const outgoing = edges.filter(e => e.source_id === n.node_id);
  const modId = n.module_id || '';
  const isBridge = modId.startsWith('B');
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
    <div style="font-size:13.5px;margin-bottom:8px;line-height:1.62;"><strong>直觉：</strong>${formatMathHtml(n.one_liner)}</div>
    <div class="formula-box">${formatMathHtml(n.core_formula)}</div>
    <div style="font-size:13px;color:var(--color-text-secondary);margin-top:8px;"><strong>适用条件：</strong>${formatMathHtml(n.applicability)}</div>
    <div style="font-size:13px;color:var(--err);margin-top:8px;"><strong>典型误区：</strong>${formatMathHtml(n.pitfall)}</div>
    ${docPath ? `<div style="margin-top:10px;font-size:12px;"><strong>配套教材章节：</strong>${renderChapterActions(docPath)}</div>` : ''}
    <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
      ${isBridge ? `<button type="button" class="btn-filled btn-sm" onclick="openBridge('${esc(modId)}')">打开 ${esc(modId)} 高中桥接短课 →</button>` : ''}
      ${isPrimer ? `<button type="button" class="btn-filled btn-sm" onclick="openPrimer('${esc(modId)}')">打开 ${esc(modId)} 精读与实验 →</button>` : ''}
      ${isCoreMod ? `<button type="button" class="btn-filled btn-sm" onclick="openModule('${esc(modId)}')">打开 ${esc(modId)} 精读与实验 →</button>` : ''}
      ${hasModQuiz ? `<button type="button" class="btn-outlined btn-sm" onclick="openModuleQuiz('${esc(modId)}')">做该模块自测</button>` : ''}
      <button type="button" class="btn-outlined btn-sm" onclick="selectGraphNode(null)">清除选中</button>
    </div>
    <hr style="border:none;border-top:1px solid var(--color-border);margin:14px 0;">
    <div style="font-size:12px;font-weight:600;margin-bottom:4px;">上游依赖 / 桥接输入 (${incoming.length})</div>
    <div style="display:flex;flex-wrap:wrap;gap:5px;margin-bottom:10px;">
      ${incoming.length ? incoming.map(e => `<button type="button" class="chip chip-compact" onclick="selectGraphNode('${esc(e.source_id)}', true)">← ${esc(nodeName(e.source_id))}</button>`).join('') : '<span style="font-size:12px;color:var(--color-text-muted);">无上游节点</span>'}
    </div>
    <div style="font-size:12px;font-weight:600;margin-bottom:4px;">下游应用 / 解锁 (${outgoing.length})</div>
    <div style="display:flex;flex-wrap:wrap;gap:5px;">
      ${outgoing.length ? outgoing.map(e => `<button type="button" class="chip chip-compact" onclick="selectGraphNode('${esc(e.target_id)}', true)">→ ${esc(nodeName(e.target_id))}</button>`).join('') : '<span style="font-size:12px;color:var(--color-text-muted);">终端延伸节点</span>'}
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
      const hintObj = getTutorHintForQuiz(q.id);
      const hints = (hintObj && Array.isArray(hintObj.hints)) ? hintObj.hints : [];
      const curHintTier = Number(QUIZ_HINT_STATE[q.id] || 0);
      const pickedLetter = isDone ? letters[picked] : null;
      const misInfo = (isDone && !isOk && hintObj && hintObj.distractor_misconceptions && pickedLetter)
        ? hintObj.distractor_misconceptions[pickedLetter]
        : null;
      const remNodes = (hintObj && Array.isArray(hintObj.remediation_nodes)) ? hintObj.remediation_nodes : [];
      const nextHintLabel = curHintTier === 0
        ? '🧭 卡住了？看第 1 阶提示（概念直觉）'
        : (curHintTier === 1
          ? '继续第 2 阶提示（判据与核心方程）'
          : '最后第 3 阶提示（关键自检，不剧透）');
      return `<article class="quiz-card" aria-label="诊断题 ${esc(q.id)}">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
          <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
            <span class="badge ${isPrQ ? 'badge-primer' : 'badge-math'}">${esc(q.id)}</span>
            <span class="badge">${esc(q.moduleId)}</span>
            <span class="badge badge-${esc(q.tier)}">${esc(q.tier)}</span>
            ${isDone ? `<span class="badge" style="color:${isOk ? 'var(--ok)' : 'var(--warn)'};background:${isOk ? 'var(--ok-bg)' : 'var(--warn-bg)'};border:none;">${isOk ? '回答正确 ✓' : '发现直觉盲点 · 值得复盘'}</span>` : ''}
          </div>
          <button type="button" class="btn-outlined btn-sm" onclick="openModule('${esc(q.moduleId)}', 'sec-poe-lab')">前往 ${esc(q.moduleId)} 交互实验验证 ↗</button>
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
        ${hints.length ? `<div class="quiz-hint-panel">
          <div class="quiz-hint-controls">
            <span style="font-size:12px;color:var(--color-text-muted);font-weight:600;">苏格拉底三阶提示（已展开 ${curHintTier} / ${hints.length} 阶 · 不剧透答案）</span>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              ${curHintTier < hints.length ? `<button type="button" class="btn-tonal btn-sm btn-compact" data-hint-step="${esc(q.id)}">${nextHintLabel}</button>` : ''}
              ${curHintTier > 0 ? `<button type="button" class="btn-outlined btn-sm btn-compact" data-hint-reset="${esc(q.id)}">收起提示</button>` : ''}
            </div>
          </div>
          ${hints.slice(0, curHintTier).map(h => `<div class="quiz-hint-tier-box">
            <strong>第 ${esc(h.tier)} 阶 · ${esc(h.label)}：</strong>${formatMathHtml(h.prompt || '')}
          </div>`).join('')}
        </div>` : ''}
        ${misInfo ? `<div class="quiz-misconception-box">
          <strong>🔎 为什么很多人会选 ${esc(pickedLetter)}？（常见直觉陷阱剖析）：</strong>${formatMathHtml(misInfo.misconception || '')}
          ${misInfo.socratic_probe ? `<div style="margin-top:6px;"><strong>反问自检：</strong>${formatMathHtml(misInfo.socratic_probe)}</div>` : ''}
          ${remNodes.length ? `<div style="margin-top:8px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
            <span style="font-size:12px;font-weight:600;">建议先回看图谱节点：</span>
            ${remNodes.map(rn => `<button type="button" class="chip chip-compact" onclick="GRAPH_STATE.zoomLevel='atom';GRAPH_STATE.selectedNodeId='${esc(rn)}';switchView('graph')">${esc(rn)} →</button>`).join('')}
          </div>` : ''}
        </div>` : ''}
        ${isDone ? `<div class="quiz-exp"><strong>参考答案：${letters[q.answerIndex]}</strong><br>${formatMathHtml(q.explanation)}</div>` : ''}
        ${(isDone && isOk && hintObj && hintObj.post_mastery_probe) ? `<div class="quiz-transfer-box">
          <strong>🚀 迁移再思考（检验真正理解）：</strong>${formatMathHtml(hintObj.post_mastery_probe)}
        </div>` : ''}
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

    document.querySelectorAll('[data-hint-step]').forEach(btn => {
      btn.addEventListener('click', () => {
        const qid = btn.dataset.hintStep;
        const nextLvl = Math.min(3, Number(QUIZ_HINT_STATE[qid] || 0) + 1);
        QUIZ_HINT_STATE[qid] = nextLvl;
        const focusSel = nextLvl >= 3
          ? `[data-hint-reset="${cssEscape(qid)}"]`
          : `[data-hint-step="${cssEscape(qid)}"]`;
        renderQuizView(focusSel);
      });
    });
    document.querySelectorAll('[data-hint-reset]').forEach(btn => {
      btn.addEventListener('click', () => {
        const qid = btn.dataset.hintReset;
        delete QUIZ_HINT_STATE[qid];
        renderQuizView(`[data-hint-step="${cssEscape(qid)}"]`);
      });
    });
  }

  if (restoreFocusSelector) {
    const target = document.querySelector(restoreFocusSelector);
    if (target) target.focus();
  }
}

/* ---------------- VIEW 5: TEXTBOOK INDEX, REFERENCES & MEDIA CREDITS ---------------- */
function resetRefsFilter() {
  const input = document.getElementById('ref-search');
  if (input) input.value = '';
  renderRefsView();
  if (input) input.focus();
}
window.resetRefsFilter = resetRefsFilter;

function resetMediaFilter() {
  const input = document.getElementById('media-search');
  if (input) input.value = '';
  renderMediaCreditsTable();
  if (input) input.focus();
}
window.resetMediaFilter = resetMediaFilter;

function renderMediaCreditsTable() {
  const wrap = document.getElementById('media-credits-table');
  if (!wrap) return;
  const allMedia = getMediaList();
  const heading = document.getElementById('media-credits-heading');
  if (heading) heading.textContent = `公开科学图片与原创图示来源与许可清单（${allMedia.length} 幅）`;

  const searchInput = document.getElementById('media-search');
  const rawQuery = searchInput ? (searchInput.value || '').trim() : '';
  const rows = allMedia.filter(it => {
    const hay = [
      it.id, it.source_type, it.commons_title, it.local_path,
      it.license, it.author, it.role, it.caption_zh,
      Array.isArray(it.units) ? it.units.join(' ') : ''
    ].join(' ');
    return matchesTokens(hay, rawQuery);
  });

  if (!rows.length) {
    wrap.innerHTML = `<div class="empty-state">
      <div class="empty-state-title">未检索到匹配的图示素材</div>
      <div style="font-size:13px;margin-bottom:12px;">没有图示包含关键词「${esc(rawQuery)}」，请尝试更换关键词。</div>
      <button type="button" class="btn-filled btn-sm" onclick="resetMediaFilter()">重置筛选</button>
    </div>`;
    return;
  }

  wrap.innerHTML = `<table class="atlas-table">
    <thead><tr><th>预览</th><th>图示编号与类型</th><th>中文图注与适用单元</th><th>作者与来源</th><th>许可证</th></tr></thead>
    <tbody>${rows.map(it => {
      const uri = getMediaDataUri(it.id);
      const isOrig = it.source_type === 'original_svg' || it.source_type === 'original_diagram';
      const units = Array.isArray(it.units) ? it.units : [];
      const licHtml = it.license_url
        ? `<a href="${esc(it.license_url)}" target="_blank" rel="noopener noreferrer" style="color:var(--color-primary);">${esc(it.license)}</a>`
        : esc(it.license || '');
      const licBadgeCls = isOrig
        ? 'badge-primer'
        : (/cc0|public domain|cc[\s-]by/i.test(it.license || '') ? 'badge-ok' : 'badge-warn');
      const srcHtml = it.source_url
        ? `<div style="margin-top:4px;"><a href="${esc(it.source_url)}" target="_blank" rel="noopener noreferrer" style="color:var(--color-primary);font-size:12px;word-break:break-all;">${esc(it.commons_title || it.source_url)} ↗</a></div>`
        : `<div style="margin-top:4px;font-size:12px;color:var(--color-text-muted);">${esc(it.local_path || '')}</div>`;
      return `<tr>
        <td>
          ${uri ? `<div class="media-credit-thumb" data-lightbox-id="${esc(it.id)}" role="button" tabindex="0" aria-label="放大查看 ${esc(it.id)}"><img src="${uri}" alt="${esc(it.id)}" loading="lazy"></div>` : '—'}
        </td>
        <td>
          <div style="font-family:var(--font-mono);font-size:12px;font-weight:700;">${esc(it.id)}</div>
          <div style="margin-top:4px;"><span class="badge ${isOrig ? 'badge-primer' : 'badge-physics'}">${isOrig ? '原创图示' : 'Wikimedia Commons'}</span></div>
        </td>
        <td>
          <div style="font-size:13px;line-height:1.55;">${formatMathHtml(it.caption_zh || '')}</div>
          <div style="display:flex;gap:4px;flex-wrap:wrap;margin-top:6px;">
            ${units.map(u => `<span class="badge">${esc(u)}</span>`).join('')}
          </div>
        </td>
        <td>
          <div style="font-size:12.5px;font-weight:500;">${esc(it.author || 'Math-Physics Atlas')}</div>
          ${srcHtml}
        </td>
        <td>
          <span class="badge ${licBadgeCls}">${licHtml}</span>
        </td>
      </tr>`;
    }).join('')}</tbody>
  </table>`;
}

function renderRefsView() {
  const tbFiles = getTextbookFiles();
  document.getElementById('textbook-index-table').innerHTML = `<table class="atlas-table">
    <thead><tr><th>章节</th><th>配套可编辑教材 / 桥接短课 / 前导标题</th><th>覆盖模块</th><th>离线阅读与仓库路径</th></tr></thead>
    <tbody>${tbFiles.map(f => {
      const ch = String(f.ch || '');
      const chCls = ch.startsWith('B') ? 'badge-bridge' : (ch.startsWith('PR') ? 'badge-primer' : '');
      const modStr = String(f.mods || '');
      const modCls = modStr.startsWith('B') ? 'badge-bridge' : (modStr.startsWith('PR') ? 'badge-primer' : 'badge-math');
      return `<tr>
        <td><span class="badge ${chCls}">${esc(ch)}</span></td>
        <td style="font-weight:500;">${esc(f.title)}</td>
        <td><span class="badge ${modCls}">${esc(modStr)}</span></td>
        <td>
          ${renderChapterActions(f.path, true)}
          <div style="margin-top:4px;"><code class="path-code">${esc(f.path)}</code></div>
        </td>
      </tr>`;
    }).join('')}</tbody>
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
  } else {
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

  renderMediaCreditsTable();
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
  const allUnits = getAllReadableItems();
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
  const learnedCount = allUnits.filter(u => isUnitCompleted(u.id)).length;

  const lines = [];
  lines.push('# Math-Physics Atlas 学习诊断报告');
  lines.push('');
  lines.push(`- **生成时间**：${new Date().toISOString()}`);
  lines.push(`- **版本**：math-physics-atlas ${version}（100% 离线本地生成）`);
  lines.push(`- **当前阅读深度层级**：${getDepthLayer()}（${APP_STATE.readingMode === 'public' ? '高中入门' : '完整推导'}）`);
  lines.push(`- **严格先预测模式**：${isStrictPredictMode() ? '开启' : '自由自学浏览'}`);
  lines.push(`- **单元已学进度**：${learnedCount} / ${allUnits.length} (${allUnits.length ? Math.round((learnedCount / allUnits.length) * 100) : 0}%)`);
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

  const ahaEntries = Object.entries(APP_STATE.discoveryLog || {}).filter(([_k, v]) => typeof v === 'string' && v.trim());
  if (ahaEntries.length) {
    lines.push('## 0.5 我的 Aha! 发现笔记');
    lines.push('');
    ahaEntries.forEach(([uid, note]) => {
      lines.push(`- **${uid}**：${note}`);
    });
    lines.push('');
  }

  lines.push('## 1. 分级学习路径进度（P0–P5）');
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
    else if (ans.length > 0 && ok.length < ans.length) { status = '待复盘（存在错题）'; weakMods.push({ m, wrong: ans.length - ok.length }); }
    else if (ans.length > 0) status = '进行中';
    lines.push(`| ${m.id} | ${m.title} | ${ans.length} / ${qs.length} | ${ok.length} | ${ans.length ? pct + '%' : '—'} | ${status} |`);
  });
  lines.push('');

  lines.push('## 3. 薄弱模块定向复盘建议');
  lines.push('');
  if (!weakMods.length) {
    if (answered.length === 0) {
      lines.push('- 尚未完成任何诊断题。建议从 **P5 高中零跳跃路径**（PR01 + B01–B06）开始，或直接进入「诊断题库」完成摸底。');
    } else {
      lines.push('- 当前已作答题目全部正确！建议继续推进未作答模块或切换到「完整推导」模式挑战 L3 边界辨析题。');
    }
  } else {
    weakMods.forEach(({ m, wrong }) => {
      lines.push(`- **${m.id} ${m.title}**（错 ${wrong} 题）：建议回到 ${m.id} POE 互动实验台运行预设反例，并回看对应的高中桥接短课与误区排雷。`);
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
    depthLayer: getDepthLayer(),
    strictPredictMode: isStrictPredictMode(),
    checkedSteps: APP_STATE.checkedSteps,
    completedUnits: APP_STATE.completedUnits || {},
    quizAnswers: APP_STATE.quizAnswers,
    bridgeQuizAnswers: APP_STATE.bridgeQuizAnswers || {},
    poeAnswers: APP_STATE.poeAnswers || {},
    poeSkipped: APP_STATE.poeSkipped || {},
    discoveryLog: APP_STATE.discoveryLog || {},
    routePrefs: APP_STATE.routePrefs || {},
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
        'completedUnits' in parsed ||
        'quizAnswers' in parsed ||
        'bookmarks' in parsed ||
        'readingMode' in parsed ||
        'theme' in parsed ||
        'depthLayer' in parsed ||
        'discoveryLog' in parsed ||
        'routePrefs' in parsed ||
        'strictPredictMode' in parsed
      );
      if (!hasKnownKey) {
        throw new Error('未识别的进度备份文件（缺少 schema 或有效状态字段）');
      }
      const validStepKeys = new Set((ATLAS_DATA.paths || []).map(s => s.path_id + '_' + s.step_order));
      const validQuizIds = new Set((ATLAS_DATA.content.quizzes || []).map(q => q.id));
      const validUnitIds = new Set(getAllReadableItems().map(x => x.id));
      const validBookmarkIds = new Set([
        ...validUnitIds,
        ...(ATLAS_DATA.nodes || []).map(n => n.node_id)
      ]);

      const hasChecked = 'checkedSteps' in parsed && parsed.checkedSteps !== undefined;
      const hasCompleted = 'completedUnits' in parsed && parsed.completedUnits !== undefined;
      const hasAnswers = 'quizAnswers' in parsed && parsed.quizAnswers !== undefined;
      const hasBridgeAnswers = 'bridgeQuizAnswers' in parsed && parsed.bridgeQuizAnswers !== undefined;
      const hasPoeAnswers = 'poeAnswers' in parsed && parsed.poeAnswers !== undefined;
      const hasBookmarks = 'bookmarks' in parsed && parsed.bookmarks !== undefined;

      const nextChecked = {};
      const nextCompleted = {};
      const nextAnswers = {};
      const nextBridgeAnswers = {};
      const nextPoeAnswers = {};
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
      if (hasCompleted && parsed.completedUnits && typeof parsed.completedUnits === 'object' && !Array.isArray(parsed.completedUnits)) {
        Object.keys(parsed.completedUnits).forEach(k => {
          if (!FORBIDDEN_KEYS.has(k) && validUnitIds.has(k) && typeof parsed.completedUnits[k] === 'boolean') {
            nextCompleted[k] = parsed.completedUnits[k];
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
      if (hasBridgeAnswers && parsed.bridgeQuizAnswers && typeof parsed.bridgeQuizAnswers === 'object' && !Array.isArray(parsed.bridgeQuizAnswers)) {
        Object.keys(parsed.bridgeQuizAnswers).forEach(k => {
          const v = parsed.bridgeQuizAnswers[k];
          if (!FORBIDDEN_KEYS.has(k) && Number.isInteger(v) && v >= 0 && v <= 3) nextBridgeAnswers[k] = v;
        });
      }
      if (hasPoeAnswers && parsed.poeAnswers && typeof parsed.poeAnswers === 'object' && !Array.isArray(parsed.poeAnswers)) {
        Object.keys(parsed.poeAnswers).forEach(k => {
          const v = parsed.poeAnswers[k];
          if (!FORBIDDEN_KEYS.has(k) && Number.isInteger(v) && v >= 0 && v <= 3) nextPoeAnswers[k] = v;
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
      if (hasCompleted) APP_STATE.completedUnits = nextCompleted;
      if (hasAnswers) APP_STATE.quizAnswers = nextAnswers;
      if (hasBridgeAnswers) APP_STATE.bridgeQuizAnswers = nextBridgeAnswers;
      if (hasPoeAnswers) APP_STATE.poeAnswers = nextPoeAnswers;
      if ('poeSkipped' in parsed && parsed.poeSkipped && typeof parsed.poeSkipped === 'object' && !Array.isArray(parsed.poeSkipped)) {
        const nextSkipped = {};
        Object.keys(parsed.poeSkipped).forEach(k => {
          if (!FORBIDDEN_KEYS.has(k) && typeof parsed.poeSkipped[k] === 'boolean') nextSkipped[k] = parsed.poeSkipped[k];
        });
        APP_STATE.poeSkipped = nextSkipped;
      }
      if (typeof parsed.strictPredictMode === 'boolean') {
        APP_STATE.strictPredictMode = parsed.strictPredictMode;
      }
      if ('discoveryLog' in parsed && parsed.discoveryLog && typeof parsed.discoveryLog === 'object' && !Array.isArray(parsed.discoveryLog)) {
        const nextLog = {};
        Object.keys(parsed.discoveryLog).forEach(k => {
          if (!FORBIDDEN_KEYS.has(k) && typeof parsed.discoveryLog[k] === 'string') {
            const cleaned = parsed.discoveryLog[k].trim().slice(0, 600);
            if (cleaned) nextLog[k] = cleaned;
          }
        });
        APP_STATE.discoveryLog = nextLog;
      }
      if ('routePrefs' in parsed && parsed.routePrefs && typeof parsed.routePrefs === 'object' && !Array.isArray(parsed.routePrefs)) {
        const rp = parsed.routePrefs;
        if (['high_school', 'undergrad_stem', 'grad_researcher', 'curious_public'].includes(rp.background)) APP_STATE.routePrefs.background = rp.background;
        if (['15m_spark', '2h_sprint', 'full_mastery'].includes(rp.mode)) APP_STATE.routePrefs.mode = rp.mode;
        const bud = Number(rp.budget);
        if (Number.isFinite(bud) && bud >= 15 && bud <= 600) APP_STATE.routePrefs.budget = Math.round(bud);
        if (typeof rp.goal === 'string' && rp.goal.trim()) APP_STATE.routePrefs.goal = rp.goal.trim();
        if (typeof rp.includeBranches === 'boolean') APP_STATE.routePrefs.includeBranches = rp.includeBranches;
      }
      if (hasBookmarks) APP_STATE.bookmarks = nextBookmarks;
      if (parsed.theme === 'light' || parsed.theme === 'dark' || parsed.theme === 'auto') {
        applyTheme(parsed.theme);
      }
      if (parsed.depthLayer === 'spark' || parsed.depthLayer === 'rigor' || parsed.depthLayer === 'horizon') {
        setDepthLayer(parsed.depthLayer, false);
      } else if (parsed.readingMode === 'public' || parsed.readingMode === 'graduate') {
        setReadingMode(parsed.readingMode, false);
      }
      saveState();
      renderHub();
      if (currentView === 'graph') renderGraphInspector();
      if (currentView === 'quiz') renderQuizView();
      if (currentView === 'modules') renderModuleWorkspace();
      if (hasChecked || hasAnswers || hasBookmarks || hasCompleted) {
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
  renderStorageNotice();
  applyTheme(APP_STATE.theme);
  setDepthLayer(getDepthLayer(), false);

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

  // Topbar reading-depth & theme buttons
  document.getElementById('btn-depth-public').addEventListener('click', () => setReadingMode('public', true, '#btn-depth-public'));
  document.getElementById('btn-depth-graduate').addEventListener('click', () => setReadingMode('graduate', true, '#btn-depth-graduate'));
  document.getElementById('btn-theme-toggle').addEventListener('click', () => {
    const cur = document.documentElement.dataset.theme;
    const isDark = cur === 'dark' || (!cur && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    applyTheme(isDark ? 'light' : 'dark');
  });

  // Delegated click & keyboard triggers for chapter reader & image lightbox
  document.addEventListener('click', (e) => {
    const chTrigger = e.target && e.target.closest ? e.target.closest('[data-open-chapter]') : null;
    if (chTrigger) {
      e.preventDefault();
      openChapterReader(chTrigger.dataset.openChapter, chTrigger);
      return;
    }
    const lbTrigger = e.target && e.target.closest ? e.target.closest('[data-lightbox-id]') : null;
    if (lbTrigger) {
      e.preventDefault();
      openFigureLightbox(lbTrigger.dataset.lightboxId, lbTrigger.dataset.lightboxAlt || '', lbTrigger);
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const lbTrigger = e.target && e.target.closest ? e.target.closest('[data-lightbox-id]') : null;
    if (lbTrigger && lbTrigger.tagName !== 'BUTTON' && lbTrigger.tagName !== 'A') {
      e.preventDefault();
      openFigureLightbox(lbTrigger.dataset.lightboxId, lbTrigger.dataset.lightboxAlt || '', lbTrigger);
    }
  });

  // Lightbox close, zoom controls, Escape & Tab focus trap
  const lbBackdrop = document.getElementById('figure-lightbox-backdrop');
  const lbDialog = document.getElementById('figure-lightbox');
  const lbCloseBtn = document.getElementById('btn-lightbox-close');
  const lbZoomOut = document.getElementById('btn-lightbox-zoom-out');
  const lbZoomReset = document.getElementById('btn-lightbox-zoom-reset');
  const lbZoomIn = document.getElementById('btn-lightbox-zoom-in');
  if (lbCloseBtn) lbCloseBtn.addEventListener('click', closeFigureLightbox);
  if (lbZoomOut) lbZoomOut.addEventListener('click', () => stepLightboxZoom(-1));
  if (lbZoomReset) lbZoomReset.addEventListener('click', () => setLightboxZoom(100));
  if (lbZoomIn) lbZoomIn.addEventListener('click', () => stepLightboxZoom(1));
  if (lbBackdrop) {
    lbBackdrop.addEventListener('click', (e) => {
      if (e.target === lbBackdrop) closeFigureLightbox();
    });
  }

  // Accessible Chapter Modal Drawer close, backdrop click, Escape & Tab focus trap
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
    if (lbBackdrop && !lbBackdrop.hidden) {
      if (e.key === 'Escape') {
        e.preventDefault();
        closeFigureLightbox();
      } else if (e.key === 'Tab' && lbDialog) {
        trapDialogFocus(e, lbDialog);
      }
      return;
    }
    if (!modalBackdrop || modalBackdrop.hidden) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      closeChapterReader();
      return;
    }
    if (e.key === 'Tab' && modalDrawer) {
      trapDialogFocus(e, modalDrawer);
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

  // Destructive reset buttons with window.confirm confirmation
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
  const mediaSearch = document.getElementById('media-search');
  if (mediaSearch) mediaSearch.addEventListener('input', renderMediaCreditsTable);

  initGraphControls();
  renderHub();
  renderRefsView();

  applyHashRoute();
  window.addEventListener('hashchange', () => {
    applyHashRoute();
  });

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
