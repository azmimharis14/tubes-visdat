'use strict';

const SVG_NS = 'http://www.w3.org/2000/svg';
const MONTH_NAMES_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
const MONTH_NAMES_LONG = [
  'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
  'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
];

const GENRE_COLORS = {
  dark: {
    Indie: '#66c0f4',
    Casual: '#58c0a8',
    Action: '#ec836b',
    Adventure: '#e0b05e',
    Simulation: '#b89ee6',
    Strategy: '#a8b8c8',
    RPG: '#9cd149',
    'Free To Play': '#70d2e8',
    'Early Access': '#e290b0',
    Sports: '#b8c468',
    Racing: '#d9a06a',
    'Massively Multiplayer': '#8fa4e8'
  },
  light: {
    Indie: '#146294',
    Casual: '#1d6f63',
    Action: '#b03524',
    Adventure: '#8a5314',
    Simulation: '#603e94',
    Strategy: '#536475',
    RPG: '#33691e',
    'Free To Play': '#1c5f80',
    'Early Access': '#8b415a',
    Sports: '#5b6324',
    Racing: '#7c4e24',
    'Massively Multiplayer': '#3a4a7a'
  }
};

const MILESTONES = [
  { year: 2012, ym: '2012-08', yq: '2012-Q3', label: 'Greenlight · 2012' },
  { year: 2017, ym: '2017-06', yq: '2017-Q2', label: 'Steam Direct · 2017' },
  { year: 2020, ym: '2020-03', yq: '2020-Q1', label: 'Pandemi · 2020' },
  { year: 2025, ym: '2025-11', yq: '2025-Q4', label: 'Nov 2025 · 2.253' }
];

const AREA_CONFIGS = {
  price: {
    title: 'Pergeseran ke harga terjangkau dan gratis',
    desc: 'Sejak Steam Direct dibuka pada 2017, game gratis dan segmen harga di bawah $10 menjadi pendorong utama volume rilis tahunan. Kategori premium di atas $30 bertahan jauh lebih kecil secara jumlah.',
    keys: ['free', 'budget', 'mid', 'premium'],
    labels: ['Gratis ($0)', 'Ekonomis (<$10)', 'Menengah ($10-$30)', 'Premium (>$30)'],
    colorVars: ['--positive', '--core-slate', '--core-ochre', '--peak']
  },
  cumulative: {
    title: 'Ledakan akumulasi katalog dua dekade',
    desc: 'Kurva kumulatif menunjukkan tidak meratanya distribusi waktu rilis Steam. Sebanyak 56,4% dari seluruh katalog 2006 sampai 2025 baru terbit sejak 2022.',
    keys: ['cumulative'],
    labels: ['Total akumulasi katalog'],
    colorVars: ['--core-slate']
  },
  platform: {
    title: 'Windows tetap dominan, Linux tumbuh bertahap',
    desc: 'Hampir seluruh game Steam mendukung Windows sejak awal. Dukungan macOS dan Linux meningkat pasca-2013 seiring berkembangnya mesin lintas platform dan ekosistem Steam Deck.',
    keys: ['win', 'mac', 'linux'],
    labels: ['Windows', 'macOS', 'Linux'],
    colorVars: ['--core-slate', '--core-ochre', '--core-teal']
  }
};

const state = {
  theme: 'dark',
  summary: null,
  drilldown: null,
  notable: [],
  line: { gran: 'monthly', cursor: 240, playing: false, speed: 1, rafId: null, lastTick: 0, acc: 0 },
  area: { mode: 'price', scale: 'abs' },
  multi: { metric: 'count', activeGenres: ['Indie', 'Casual', 'Action', 'Adventure', 'Simulation'], focusGenre: null },
  seasonal: { scaleMode: 'sqrt', view: 'monthly', highlightYear: null, sweeping: false, sweepTimer: null },
  trend: { freq: 'monthly', w1: 3, w2: 12, fit: 'poly3' },
  race: { mode: 'cumulative', year: 2025, playing: false, timerId: null },
  explorer: { search: '', genre: '' },
  lastTriggerEl: null
};

const prefersReducedMotion = () =>
  window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

const nf = (n) => Math.round(n).toLocaleString('id-ID');
const nDec = (n, d = 2) => Number(n).toLocaleString('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d });

function svgEl(tag, attrs = {}, parent = null) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== null && v !== undefined) el.setAttribute(k, String(v));
  }
  if (parent) parent.appendChild(el);
  return el;
}

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function genreColor(name) {
  return (GENRE_COLORS[state.theme] && GENRE_COLORS[state.theme][name]) || cssVar('--core-slate');
}

function escapeHtml(s) {
  return String(s)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

// Fallback URL stays blank and hides broken image cleanly
function thumbMarkup(imgUrl, altName, cls = 'game-thumb', lazy = true) {
  if (!imgUrl) return '';
  const safeUrl = escapeHtml(imgUrl);
  const safeAlt = escapeHtml(altName);
  const loadAttr = lazy ? 'loading="lazy"' : 'fetchpriority="high"';
  return `<img class="${cls}" src="${safeUrl}" alt="${safeAlt}" width="64" height="30" ${loadAttr} decoding="async" onerror="this.hidden=true">`;
}

// Tooltip helpers
const tooltipEl = () => document.getElementById('chart-tooltip');

function showTooltip(evt, title, rows) {
  const tip = tooltipEl();
  if (!tip) return;
  let html = `<span class="tooltip-title">${escapeHtml(title)}</span>`;
  for (const [label, value] of rows) {
    html += `<div class="tooltip-row"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong></div>`;
  }
  tip.innerHTML = html;
  tip.classList.add('is-visible');
  tip.setAttribute('aria-hidden', 'false');
  positionTooltip(evt);
}

function positionTooltip(evt) {
  const tip = tooltipEl();
  if (!tip) return;
  const pad = 12;
  const rect = tip.getBoundingClientRect();
  let x = (evt.clientX || 0) + pad;
  let y = (evt.clientY || 0) - rect.height - pad;
  if (x + rect.width > window.innerWidth - 12) x = (evt.clientX || 0) - rect.width - pad;
  if (y < 12) y = (evt.clientY || 0) + pad;
  tip.style.left = `${Math.max(8, x)}px`;
  tip.style.top = `${Math.max(8, y)}px`;
}

function hideTooltip() {
  const tip = tooltipEl();
  if (!tip) return;
  tip.classList.remove('is-visible');
  tip.setAttribute('aria-hidden', 'true');
}

// Real-time OLS helpers
function solveLinearSystem(A, b) {
  const n = A.length;
  const M = A.map((row, i) => [...row, b[i]]);
  for (let col = 0; col < n; col++) {
    let pivot = col;
    for (let r = col + 1; r < n; r++) {
      if (Math.abs(M[r][col]) > Math.abs(M[pivot][col])) pivot = r;
    }
    if (pivot !== col) [M[col], M[pivot]] = [M[pivot], M[col]];
    const diag = M[col][col];
    if (Math.abs(diag) < 1e-12) return null;
    for (let j = col; j <= n; j++) M[col][j] /= diag;
    for (let r = 0; r < n; r++) {
      if (r === col) continue;
      const factor = M[r][col];
      for (let j = col; j <= n; j++) M[r][j] -= factor * M[col][j];
    }
  }
  return M.map((row) => row[n]);
}

function polyfit(xs, ys, deg) {
  const m = deg + 1;
  const A = Array.from({ length: m }, () => Array(m).fill(0));
  const b = Array(m).fill(0);
  for (let i = 0; i < xs.length; i++) {
    const x = xs[i];
    const y = ys[i];
    const powers = [1];
    for (let p = 1; p <= 2 * deg; p++) powers.push(powers[p - 1] * x);
    for (let r = 0; r < m; r++) {
      for (let c = 0; c < m; c++) A[r][c] += powers[r + c];
      b[r] += powers[r] * y;
    }
  }
  return solveLinearSystem(A, b);
}

function evalPoly(coefs, x) {
  let acc = 0;
  for (let p = 0; p < coefs.length; p++) acc += coefs[p] * Math.pow(x, p);
  return acc;
}

function computeRollingMean(values, windowSize) {
  const out = new Array(values.length).fill(null);
  let sum = 0;
  for (let i = 0; i < values.length; i++) {
    sum += values[i];
    if (i >= windowSize) sum -= values[i - windowSize];
    if (i >= windowSize - 1) out[i] = sum / windowSize;
  }
  return out;
}

function computeStd(values) {
  const valid = values.filter((v) => v !== null && Number.isFinite(v));
  if (valid.length < 2) return 0;
  const mean = valid.reduce((a, b) => a + b, 0) / valid.length;
  return Math.sqrt(valid.reduce((a, b) => a + (b - mean) ** 2, 0) / valid.length);
}

function fitMetrics(actual, predicted) {
  const n = actual.length;
  const mean = actual.reduce((a, b) => a + b, 0) / n;
  let ssRes = 0;
  let ssTot = 0;
  let absErr = 0;
  for (let i = 0; i < n; i++) {
    const diff = actual[i] - predicted[i];
    ssRes += diff * diff;
    ssTot += (actual[i] - mean) ** 2;
    absErr += Math.abs(diff);
  }
  return { r2: ssTot > 0 ? 1 - ssRes / ssTot : 0, rmse: Math.sqrt(ssRes / n), mae: absErr / n };
}

function niceMax(maxVal) {
  if (maxVal <= 0) return 10;
  const mag = Math.pow(10, Math.floor(Math.log10(maxVal)));
  const norm = maxVal / mag;
  if (norm <= 1.2) return 1.2 * mag;
  if (norm <= 1.5) return 1.5 * mag;
  if (norm <= 2) return 2 * mag;
  if (norm <= 2.5) return 2.5 * mag;
  if (norm <= 3) return 3 * mag;
  if (norm <= 4) return 4 * mag;
  if (norm <= 5) return 5 * mag;
  if (norm <= 6) return 6 * mag;
  if (norm <= 8) return 8 * mag;
  return 10 * mag;
}

function formatSci(val) {
  if (Math.abs(val) < 0.001 && val !== 0) return val.toExponential(2);
  return val.toFixed(Math.abs(val) < 1 ? 4 : Math.abs(val) < 10 ? 3 : 2);
}

function hexToRgb(hex) {
  const h = hex.replace('#', '');
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}

function lerpColor(c1, c2, t) {
  const a = hexToRgb(c1);
  const b = hexToRgb(c2);
  return `rgb(${Math.round(a[0] + (b[0] - a[0]) * t)}, ${Math.round(a[1] + (b[1] - a[1]) * t)}, ${Math.round(a[2] + (b[2] - a[2]) * t)})`;
}

function heatColor(ratio) {
  const stops =
    state.theme === 'dark'
      ? ['#212d3b', '#274663', '#39739c', '#66c0f4', '#ec836b']
      : ['#e8eff4', '#b8d1e2', '#649cc0', '#1d6fa3', '#b03524'];
  const clamped = Math.max(0, Math.min(1, ratio));
  const scaled = clamped * (stops.length - 1);
  const idx = Math.min(stops.length - 2, Math.floor(scaled));
  return lerpColor(stops[idx], stops[idx + 1], scaled - idx);
}

function applyTheme(theme) {
  state.theme = theme;
  document.documentElement.setAttribute('data-theme', theme);
  const btn = document.getElementById('theme-toggle');
  const txt = document.getElementById('theme-toggle-text');
  const moon = document.getElementById('theme-icon-moon');
  const sun = document.getElementById('theme-icon-sun');
  if (btn && txt) {
    const isDark = theme === 'dark';
    btn.setAttribute('aria-pressed', String(isDark));
    btn.setAttribute('aria-label', isDark ? 'Ganti ke mode terang' : 'Ganti ke mode gelap');
    txt.textContent = isDark ? 'Terang' : 'Gelap';
    if (sun) sun.hidden = !isDark;
    if (moon) moon.hidden = isDark;
  }
  try {
    localStorage.setItem('sra-theme-v2', theme);
  } catch {
    // Ignore storage restriction.
  }
  if (state.summary) renderAll();
}

// Hero Library Showcase: real 240-month horizon + 4 real Steam store capsules
function renderHeroHorizon() {
  const host = document.getElementById('hero-horizon');
  if (!host || !state.summary) return;
  const monthly = state.summary.monthly;
  const n = monthly.length;
  const maxVal = Math.max(...monthly.map((d) => d.releases));

  const W = 640;
  const H = 224;
  const m = { top: 38, right: 20, bottom: 26, left: 16 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;

  const xPos = (i) => m.left + (i / (n - 1)) * pw;
  const yPos = (v) => m.top + ph - (v / maxVal) * ph;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);

  for (let t = 0; t <= 3; t++) {
    const y = yPos((maxVal / 3) * t);
    svgEl('line', { x1: m.left, y1: y, x2: W - m.right, y2: y, stroke: cssVar('--hairline'), 'stroke-width': 1 }, svg);
  }

  const strata = [
    { key: 'releases', color: cssVar('--core-slate'), opacity: state.theme === 'dark' ? 0.2 : 0.14 },
    { key: 'Indie', color: cssVar('--core-teal'), opacity: state.theme === 'dark' ? 0.24 : 0.16 },
    { key: 'budget', color: cssVar('--positive'), opacity: state.theme === 'dark' ? 0.14 : 0.1 }
  ];
  strata.forEach((layer) => {
    const pts = monthly.map((d, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(d[layer.key]).toFixed(1)}`).join(' ');
    svgEl('path', {
      d: `${pts} L${xPos(n - 1).toFixed(1)},${(m.top + ph).toFixed(1)} L${xPos(0).toFixed(1)},${(m.top + ph).toFixed(1)} Z`,
      fill: layer.color, 'fill-opacity': layer.opacity
    }, svg);
  });

  const lineD = monthly.map((d, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(d.releases).toFixed(1)}`).join(' ');
  svgEl('path', { d: lineD, fill: 'none', stroke: cssVar('--accent'), 'stroke-width': 2, 'stroke-linejoin': 'round' }, svg);

  const pins = [
    { ym: '2012-08', title: 'Greenlight', sub: '2012', ly: 132, anchor: 'middle' },
    { ym: '2017-06', title: 'Steam Direct', sub: '2017', ly: 96, anchor: 'middle' },
    { ym: '2020-03', title: 'Pandemi', sub: '2020', ly: 66, anchor: 'middle' },
    { ym: '2025-11', title: '2.253 rilis', sub: 'Nov 2025', ly: 20, anchor: 'end' }
  ];

  pins.forEach((p, idx) => {
    const i = monthly.findIndex((d) => d.ym === p.ym);
    if (i < 0) return;
    const px = xPos(i);
    const py = yPos(monthly[i].releases);
    const isPeak = idx === pins.length - 1;
    svgEl('line', {
      x1: px, y1: p.ly + 6, x2: px, y2: py,
      stroke: isPeak ? cssVar('--peak') : cssVar('--hairline-strong'),
      'stroke-width': 1, 'stroke-dasharray': isPeak ? 'none' : '2 3'
    }, svg);
    svgEl('circle', {
      cx: px, cy: py, r: isPeak ? 4.2 : 3,
      fill: isPeak ? cssVar('--peak') : cssVar('--bg'),
      stroke: isPeak ? cssVar('--card') : cssVar('--accent'),
      'stroke-width': isPeak ? 2 : 1.5
    }, svg);
    const tx = isPeak ? px - 4 : px;
    const t1 = svgEl('text', {
      x: tx, y: p.ly - 8, 'text-anchor': p.anchor,
      fill: isPeak ? cssVar('--peak') : cssVar('--text'),
      style: 'font-family:var(--font-body);font-size:11px;font-weight:500;'
    }, svg);
    t1.textContent = p.title;
    const t2 = svgEl('text', {
      x: tx, y: p.ly + 4, 'text-anchor': p.anchor,
      fill: cssVar('--text-3'),
      style: 'font-family:var(--font-mono);font-size:10px;'
    }, svg);
    t2.textContent = p.sub;
  });

  [['2006', m.left, 'start'], ['2016', m.left + pw / 2, 'middle'], ['2025', m.left + pw, 'end']].forEach(([lbl, x, a]) => {
    const t = svgEl('text', { x, y: H - 8, 'text-anchor': a, class: 'axis-text' }, svg);
    t.textContent = lbl;
  });
}

function renderHeroCapsules() {
  const host = document.getElementById('hero-capsules');
  if (!host || !state.summary) return;
  const items = state.summary.featured_games || [];
  host.innerHTML = '';
  items.forEach((g) => {
    const a = document.createElement('a');
    a.className = 'capsule-card';
    a.href = `https://store.steampowered.com/app/${encodeURIComponent(g.id)}`;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    const isPos = g.pos_pct !== null && g.pos_pct >= 80;
    const scoreTxt = g.pos_pct !== null ? `${nDec(g.pos_pct, 1)}% positif` : `${nf(g.reviews)} ulasan`;
    a.innerHTML = `
      <div class="capsule-media">
        ${g.img ? `<img src="${escapeHtml(g.img)}" alt="Sampul resmi ${escapeHtml(g.name)}" width="460" height="215" fetchpriority="high" decoding="async" onerror="this.hidden=true">` : ''}
      </div>
      <div class="capsule-meta">
        <span class="capsule-year mono">${g.year}</span>
        <span class="capsule-name">${escapeHtml(g.name)}</span>
        <span class="capsule-score mono ${isPos ? 'is-pos' : ''}">${scoreTxt}</span>
      </div>
    `;
    host.appendChild(a);
  });
}

// 01: Line Plot + Playback
function getLineSeries() {
  if (state.line.gran === 'yearly') return state.summary.yearly.map((d) => ({ key: String(d.year), year: d.year, val: d.releases, cum: d.cumulative }));
  if (state.line.gran === 'quarterly') return state.summary.quarterly.map((d) => ({ key: d.yq, year: d.year, val: d.releases, cum: d.cumulative }));
  return state.summary.monthly.map((d) => ({ key: d.ym, year: d.year, val: d.releases, cum: d.cumulative }));
}

function renderLineChart() {
  const host = document.getElementById('chart-line');
  if (!host || !state.summary) return;
  const series = getLineSeries();
  const n = series.length;
  const cursor = Math.max(1, Math.min(n, state.line.cursor));

  const W = 980;
  const H = 336;
  const m = { top: 28, right: 24, bottom: 38, left: 60 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;

  const yMax = niceMax(Math.max(...series.map((d) => d.val)));
  const xPos = (i) => m.left + (n > 1 ? (i / (n - 1)) * pw : pw / 2);
  const yPos = (v) => m.top + ph - (v / yMax) * ph;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);

  for (let t = 0; t <= 4; t++) {
    const val = (yMax / 4) * t;
    const y = yPos(val);
    svgEl('line', { x1: m.left, y1: y, x2: W - m.right, y2: y, class: t === 0 ? 'axis-baseline' : 'grid-line' }, svg);
    const lbl = svgEl('text', { x: m.left - 10, y: y + 4, 'text-anchor': 'end', class: 'axis-text' }, svg);
    lbl.textContent = nf(val);
  }

  const yearsStep = state.line.gran === 'yearly' ? 1 : 2;
  series.forEach((d, i) => {
    const isStart = state.line.gran === 'yearly' || (state.line.gran === 'quarterly' && d.key.endsWith('Q1')) || (state.line.gran === 'monthly' && d.key.endsWith('-01'));
    if (isStart && (d.year - 2006) % yearsStep === 0) {
      const lbl = svgEl('text', { x: xPos(i), y: H - 14, 'text-anchor': 'middle', class: 'axis-text' }, svg);
      lbl.textContent = String(d.year);
    }
  });

  const ghostPath = series.map((d, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(d.val).toFixed(1)}`).join(' ');
  svgEl('path', { d: ghostPath, fill: 'none', stroke: cssVar('--hairline-strong'), 'stroke-width': 1 }, svg);

  MILESTONES.forEach((ms) => {
    const keyField = state.line.gran === 'yearly' ? String(ms.year) : state.line.gran === 'quarterly' ? ms.yq : ms.ym;
    const idx = series.findIndex((d) => d.key === keyField);
    if (idx < 0 || idx >= cursor) return;
    const mx = xPos(idx);
    svgEl('line', { x1: mx, y1: m.top, x2: mx, y2: m.top + ph, class: 'annotation-line' }, svg);
    const labelAnchor = idx > n * 0.78 ? 'end' : 'start';
    const labelX = idx > n * 0.78 ? mx - 6 : mx + 6;
    const txt = svgEl('text', { x: labelX, y: m.top + 12, 'text-anchor': labelAnchor, class: 'annotation-label', fill: ms.year === 2025 ? cssVar('--peak') : cssVar('--text-2') }, svg);
    txt.textContent = ms.label;
  });

  const active = series.slice(0, cursor);
  const lineD = active.map((d, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(d.val).toFixed(1)}`).join(' ');
  const areaD = `${lineD} L${xPos(cursor - 1).toFixed(1)},${(m.top + ph).toFixed(1)} L${xPos(0).toFixed(1)},${(m.top + ph).toFixed(1)} Z`;

  svgEl('path', { d: areaD, fill: cssVar('--core-slate'), 'fill-opacity': state.theme === 'dark' ? '0.16' : '0.1' }, svg);
  svgEl('path', { d: lineD, fill: 'none', stroke: cssVar('--core-slate'), 'stroke-width': state.line.gran === 'yearly' ? 2.6 : 2, 'stroke-linejoin': 'round' }, svg);

  if (state.line.gran === 'yearly') {
    active.forEach((d, i) => {
      svgEl('circle', { cx: xPos(i), cy: yPos(d.val), r: 3.2, fill: cssVar('--core-slate'), stroke: cssVar('--card'), 'stroke-width': 1.5 }, svg);
    });
  }

  const head = active[active.length - 1];
  svgEl('circle', { cx: xPos(cursor - 1), cy: yPos(head.val), r: 5, fill: cssVar('--peak'), stroke: cssVar('--card'), 'stroke-width': 2 }, svg);

  const hoverLine = svgEl('line', { x1: 0, y1: m.top, x2: 0, y2: m.top + ph, stroke: cssVar('--text-3'), 'stroke-width': 1, 'stroke-dasharray': '3 3', opacity: 0 }, svg);
  const hoverDot = svgEl('circle', { cx: 0, cy: 0, r: 4.2, fill: cssVar('--peak'), stroke: cssVar('--card'), 'stroke-width': 2, opacity: 0 }, svg);
  const hit = svgEl('rect', { x: m.left, y: m.top, width: pw, height: ph, fill: 'transparent', style: 'cursor: crosshair' }, svg);

  const onMove = (evt) => {
    const pt = svg.createSVGPoint();
    pt.x = evt.clientX;
    pt.y = evt.clientY;
    const ctm = svg.getScreenCTM();
    if (!ctm) return;
    const loc = pt.matrixTransform(ctm.inverse());
    const idx = Math.round(Math.max(0, Math.min(1, (loc.x - m.left) / pw)) * (n - 1));
    const d = series[idx];
    hoverLine.setAttribute('x1', xPos(idx));
    hoverLine.setAttribute('x2', xPos(idx));
    hoverLine.setAttribute('opacity', 1);
    hoverDot.setAttribute('cx', xPos(idx));
    hoverDot.setAttribute('cy', yPos(d.val));
    hoverDot.setAttribute('opacity', 1);
    showTooltip(evt, d.key, [['Rilis baru', `${nf(d.val)} game`], ['Kumulatif', `${nf(d.cum)} game`]]);
    document.getElementById('line-live-summary').textContent = `${d.key}: ${nf(d.val)} rilis (kumulatif ${nf(d.cum)})`;
  };
  hit.addEventListener('pointermove', onMove);
  hit.addEventListener('pointerdown', onMove);
  hit.addEventListener('pointerleave', () => { hoverLine.setAttribute('opacity', 0); hoverDot.setAttribute('opacity', 0); hideTooltip(); });

  const scrubber = document.getElementById('line-scrubber');
  scrubber.max = String(n);
  scrubber.value = String(cursor);
  document.getElementById('line-scrubber-readout').textContent = `${head.key} · ${nf(head.val)} rilis`;
  document.getElementById('line-source-note').textContent = `n = ${n} · kumulatif ${nf(head.cum)}`;
  document.querySelectorAll('.chapter-btn').forEach((btn) => btn.classList.toggle('is-active', Number(btn.dataset.year) === head.year));
}

function setLinePlayUI(playing) {
  document.getElementById('line-play-btn')?.setAttribute('aria-pressed', String(playing));
  const lbl = document.getElementById('line-play-label');
  const playIco = document.getElementById('line-play-icon');
  const pauseIco = document.getElementById('line-pause-icon');
  const heroLbl = document.getElementById('hero-play-label');
  if (lbl) lbl.textContent = playing ? 'Jeda' : 'Putar';
  if (playIco) playIco.hidden = playing;
  if (pauseIco) pauseIco.hidden = !playing;
  if (heroLbl) heroLbl.textContent = playing ? 'Jeda linimasa' : 'Putar linimasa';
}

function stopLineAnimation() {
  state.line.playing = false;
  if (state.line.rafId) cancelAnimationFrame(state.line.rafId);
  state.line.rafId = null;
  setLinePlayUI(false);
}

function startLineAnimation() {
  const series = getLineSeries();
  if (prefersReducedMotion()) {
    state.line.cursor = series.length;
    renderLineChart();
    document.getElementById('line-live-summary').textContent = 'Mode kurangi gerakan aktif: seluruh garis ditampilkan';
    return;
  }
  if (state.line.cursor >= series.length) state.line.cursor = 1;
  state.line.playing = true;
  state.line.lastTick = performance.now();
  state.line.acc = 0;
  setLinePlayUI(true);

  const baseMs = state.line.gran === 'monthly' ? 28 : state.line.gran === 'quarterly' ? 75 : 220;
  const tick = (now) => {
    if (!state.line.playing) return;
    const dt = now - state.line.lastTick;
    state.line.lastTick = now;
    state.line.acc += dt * state.line.speed;
    const step = Math.floor(state.line.acc / baseMs);
    if (step >= 1) {
      state.line.acc -= step * baseMs;
      state.line.cursor = Math.min(series.length, state.line.cursor + step);
      renderLineChart();
      if (state.line.cursor >= series.length) {
        stopLineAnimation();
        return;
      }
    }
    state.line.rafId = requestAnimationFrame(tick);
  };
  state.line.rafId = requestAnimationFrame(tick);
}

// 02: Stacked Area Plot
function renderAreaChart() {
  const host = document.getElementById('chart-area');
  if (!host || !state.summary) return;
  const cfg = AREA_CONFIGS[state.area.mode];
  const scaleSelect = document.getElementById('area-scale');
  const isPct = state.area.mode === 'price' && state.area.scale === 'pct';
  scaleSelect.disabled = state.area.mode !== 'price';
  if (state.area.mode !== 'price') scaleSelect.value = 'abs';

  const data = state.summary.yearly;
  const n = data.length;
  const W = 740;
  const H = 356;
  const m = { top: 20, right: 20, bottom: 38, left: 62 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;

  const stackSeries = cfg.keys.map((key, kIdx) => ({ key, label: cfg.labels[kIdx], color: cssVar(cfg.colorVars[kIdx]), y0: [], y1: [], raw: [] }));
  let maxTotal = 0;

  data.forEach((d) => {
    if (state.area.mode === 'price') {
      const total = d.releases || 1;
      let acc = 0;
      stackSeries.forEach((s) => {
        const raw = d[s.key];
        const v = isPct ? (raw / total) * 100 : raw;
        s.y0.push(acc);
        acc += v;
        s.y1.push(acc);
        s.raw.push(raw);
      });
      if (acc > maxTotal) maxTotal = acc;
    } else if (state.area.mode === 'cumulative') {
      stackSeries[0].y0.push(0);
      stackSeries[0].y1.push(d.cumulative);
      stackSeries[0].raw.push(d.cumulative);
      if (d.cumulative > maxTotal) maxTotal = d.cumulative;
    } else {
      stackSeries.forEach((s) => {
        const v = d[s.key];
        s.y0.push(0);
        s.y1.push(v);
        s.raw.push(v);
        if (v > maxTotal) maxTotal = v;
      });
    }
  });

  const yMax = isPct ? 100 : niceMax(maxTotal);
  const xPos = (i) => m.left + (i / (n - 1)) * pw;
  const yPos = (v) => m.top + ph - (v / yMax) * ph;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);

  for (let t = 0; t <= 4; t++) {
    const val = (yMax / 4) * t;
    const y = yPos(val);
    svgEl('line', { x1: m.left, y1: y, x2: W - m.right, y2: y, class: t === 0 ? 'axis-baseline' : 'grid-line' }, svg);
    const lbl = svgEl('text', { x: m.left - 10, y: y + 4, 'text-anchor': 'end', class: 'axis-text' }, svg);
    lbl.textContent = isPct ? `${Math.round(val)}%` : nf(val);
  }

  data.forEach((d, i) => {
    if (d.year % 2 === 0 || i === n - 1) {
      const lbl = svgEl('text', { x: xPos(i), y: H - 14, 'text-anchor': 'middle', class: 'axis-text' }, svg);
      lbl.textContent = String(d.year);
    }
  });

  stackSeries.forEach((s) => {
    const topPts = s.y1.map((v, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(v).toFixed(1)}`).join(' ');
    const botPts = [...s.y0].reverse().map((v, i) => `L${xPos(n - 1 - i).toFixed(1)},${yPos(v).toFixed(1)}`).join(' ');
    const pathEl = svgEl('path', {
      d: `${topPts} ${botPts} Z`,
      fill: s.color,
      'fill-opacity': state.area.mode === 'price' ? 0.8 : state.area.mode === 'cumulative' ? 0.18 : 0.14,
      stroke: state.area.mode === 'price' ? cssVar('--card') : s.color,
      'stroke-width': state.area.mode === 'price' ? 1 : 2
    }, svg);
    if (!prefersReducedMotion()) {
      pathEl.style.opacity = '0';
      pathEl.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 280, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'forwards' });
    }
  });

  const hoverLine = svgEl('line', { x1: 0, y1: m.top, x2: 0, y2: m.top + ph, stroke: cssVar('--text-3'), 'stroke-width': 1, 'stroke-dasharray': '3 3', opacity: 0 }, svg);
  const hit = svgEl('rect', { x: m.left, y: m.top, width: pw, height: ph, fill: 'transparent', style: 'cursor: crosshair' }, svg);
  const onMove = (evt) => {
    const pt = svg.createSVGPoint();
    pt.x = evt.clientX;
    pt.y = evt.clientY;
    const ctm = svg.getScreenCTM();
    if (!ctm) return;
    const loc = pt.matrixTransform(ctm.inverse());
    const idx = Math.max(0, Math.min(n - 1, Math.round(((loc.x - m.left) / pw) * (n - 1))));
    const d = data[idx];
    hoverLine.setAttribute('x1', xPos(idx));
    hoverLine.setAttribute('x2', xPos(idx));
    hoverLine.setAttribute('opacity', 0.9);
    const rows = stackSeries.map((s) => (isPct ? [s.label, `${((s.raw[idx] / (d.releases || 1)) * 100).toFixed(1)}%`] : [s.label, nf(s.raw[idx])]));
    showTooltip(evt, String(d.year), rows);
  };
  hit.addEventListener('pointermove', onMove);
  hit.addEventListener('pointerdown', onMove);
  hit.addEventListener('pointerleave', () => { hoverLine.setAttribute('opacity', 0); hideTooltip(); });

  const last = data[n - 1];
  document.getElementById('area-rail-title').textContent = cfg.title;
  document.getElementById('area-rail-desc').textContent = cfg.desc;
  document.getElementById('area-note').textContent =
    state.area.mode === 'platform' ? 'Satu game dapat mendukung lebih dari satu OS' : isPct ? 'Proporsi tahunan (100%)' : '2006 sampai 2025';

  const legendHost = document.getElementById('area-rail-legend');
  legendHost.innerHTML = '';
  stackSeries.forEach((s) => {
    const row = document.createElement('div');
    row.className = 'rail-legend-item';
    const pct = state.area.mode === 'cumulative' ? '100%' : `${((last[s.key] / last.releases) * 100).toFixed(1)}%`;
    row.innerHTML = `<span class="swatch-wrap"><span class="swatch" style="background:${s.color}"></span><span>${escapeHtml(s.label)}</span></span><span class="mono">${nf(last[s.key])} · ${pct}</span>`;
    legendHost.appendChild(row);
  });
}

// 03: Multiple Time Series with direct labels
function buildGenreToggles() {
  const host = document.getElementById('multi-genre-toggles');
  if (!host || !state.summary) return;
  host.innerHTML = '';
  state.summary.genres.forEach((g) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'genre-chip';
    btn.setAttribute('aria-pressed', String(state.multi.activeGenres.includes(g)));
    btn.innerHTML = `<span class="genre-dot" style="background:${genreColor(g)}"></span><span>${escapeHtml(g)}</span>`;
    btn.addEventListener('click', () => {
      state.multi.activeGenres = state.multi.activeGenres.includes(g)
        ? state.multi.activeGenres.filter((x) => x !== g)
        : [...state.multi.activeGenres, g];
      buildGenreToggles();
      renderMultiChart();
    });
    btn.addEventListener('mouseenter', () => { state.multi.focusGenre = g; renderMultiChart(); });
    btn.addEventListener('mouseleave', () => { state.multi.focusGenre = null; renderMultiChart(); });
    btn.addEventListener('focus', () => { state.multi.focusGenre = g; renderMultiChart(); });
    btn.addEventListener('blur', () => { state.multi.focusGenre = null; renderMultiChart(); });
    host.appendChild(btn);
  });
}

function resolveLabelCollisions(items, minGap, yMin, yMax) {
  const sorted = [...items].sort((a, b) => a.targetY - b.targetY);
  sorted.forEach((it) => { it.y = Math.max(yMin, Math.min(yMax, it.targetY)); });
  for (let i = 1; i < sorted.length; i++) {
    if (sorted[i].y - sorted[i - 1].y < minGap) sorted[i].y = sorted[i - 1].y + minGap;
  }
  if (sorted.length && sorted[sorted.length - 1].y > yMax) {
    sorted[sorted.length - 1].y = yMax;
    for (let i = sorted.length - 2; i >= 0; i--) {
      if (sorted[i + 1].y - sorted[i].y < minGap) sorted[i].y = sorted[i + 1].y - minGap;
    }
  }
  return sorted;
}

function renderMultiChart() {
  const host = document.getElementById('chart-multi');
  const emptyEl = document.getElementById('multi-empty');
  if (!host || !state.summary) return;
  if (state.multi.activeGenres.length === 0) { host.hidden = true; emptyEl.hidden = false; return; }
  host.hidden = false;
  emptyEl.hidden = true;

  const metric = state.multi.metric;
  const data = state.summary.yearly;
  const n = data.length;
  const W = 980;
  const H = 368;
  const m = { top: 24, right: 184, bottom: 38, left: 60 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;

  const fieldFor = (g) => (metric === 'count' ? g : metric === 'pct' ? `${g}_pct` : metric === 'price' ? `${g}_avg_price` : `${g}_pos_ratio`);
  const formatVal = (v) => (v === null || v === undefined ? 'n/a' : metric === 'count' ? nf(v) : metric === 'price' ? `$${nDec(v, 2)}` : `${nDec(v, 1)}%`);

  const allVals = [];
  state.multi.activeGenres.forEach((g) => data.forEach((d) => { const v = d[fieldFor(g)]; if (v !== null && v !== undefined) allVals.push(v); }));
  const yMinVal = metric === 'pos_ratio' ? Math.max(0, Math.floor(Math.min(...allVals) / 5) * 5 - 5) : 0;
  const yMaxVal = metric === 'pos_ratio' ? 100 : niceMax(Math.max(...allVals, 1));
  const xPos = (i) => m.left + (i / (n - 1)) * pw;
  const yPos = (v) => m.top + ph - ((v - yMinVal) / (yMaxVal - yMinVal)) * ph;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);

  for (let t = 0; t <= 4; t++) {
    const val = yMinVal + ((yMaxVal - yMinVal) / 4) * t;
    const y = yPos(val);
    svgEl('line', { x1: m.left, y1: y, x2: m.left + pw, y2: y, class: t === 0 ? 'axis-baseline' : 'grid-line' }, svg);
    const lbl = svgEl('text', { x: m.left - 10, y: y + 4, 'text-anchor': 'end', class: 'axis-text' }, svg);
    lbl.textContent = metric === 'count' ? nf(val) : metric === 'price' ? `$${val.toFixed(0)}` : `${Math.round(val)}%`;
  }

  data.forEach((d, i) => {
    if (d.year % 2 === 0 || i === n - 1) {
      const lbl = svgEl('text', { x: xPos(i), y: H - 14, 'text-anchor': 'middle', class: 'axis-text' }, svg);
      lbl.textContent = String(d.year);
    }
  });

  const labelItems = [];
  state.multi.activeGenres.forEach((g) => {
    const f = fieldFor(g);
    const col = genreColor(g);
    const dimmed = state.multi.focusGenre && state.multi.focusGenre !== g;
    const pts = [];
    data.forEach((d, i) => { if (d[f] !== null && d[f] !== undefined) pts.push({ x: xPos(i), y: yPos(d[f]), v: d[f] }); });
    if (!pts.length) return;
    const dStr = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
    svgEl('path', { d: dStr, fill: 'none', stroke: col, 'stroke-width': state.multi.focusGenre === g ? 3.2 : 2.1, 'stroke-opacity': dimmed ? 0.16 : 0.96, 'stroke-linejoin': 'round' }, svg);
    const last = pts[pts.length - 1];
    svgEl('circle', { cx: last.x, cy: last.y, r: state.multi.focusGenre === g ? 4.2 : 3, fill: col, opacity: dimmed ? 0.2 : 1 }, svg);
    const hitLine = svgEl('path', { d: dStr, fill: 'none', stroke: 'transparent', 'stroke-width': 12, style: 'cursor: pointer' }, svg);
    hitLine.addEventListener('mouseenter', () => { state.multi.focusGenre = g; renderMultiChart(); });
    hitLine.addEventListener('mouseleave', () => { state.multi.focusGenre = null; renderMultiChart(); });
    labelItems.push({ genre: g, color: col, lastVal: last.v, targetY: last.y, dimmed, lastX: last.x });
  });

  resolveLabelCollisions(labelItems, 19, m.top + 8, m.top + ph - 4).forEach((it) => {
    svgEl('line', { x1: it.lastX + 4, y1: it.targetY, x2: m.left + pw + 10, y2: it.y, stroke: it.color, 'stroke-width': 1, 'stroke-opacity': it.dimmed ? 0.15 : 0.5 }, svg);
    const t = svgEl('text', { x: m.left + pw + 14, y: it.y + 4, fill: it.color, opacity: it.dimmed ? 0.26 : 1, class: 'direct-label' }, svg);
    t.textContent = `${it.genre} · ${formatVal(it.lastVal)}`;
  });

  const hoverLine = svgEl('line', { x1: 0, y1: m.top, x2: 0, y2: m.top + ph, stroke: cssVar('--text-3'), 'stroke-width': 1, 'stroke-dasharray': '3 3', opacity: 0 }, svg);
  const hit = svgEl('rect', { x: m.left, y: m.top, width: pw, height: ph, fill: 'transparent', style: 'cursor: crosshair' }, svg);
  const onMove = (evt) => {
    const pt = svg.createSVGPoint();
    pt.x = evt.clientX;
    pt.y = evt.clientY;
    const ctm = svg.getScreenCTM();
    if (!ctm) return;
    const loc = pt.matrixTransform(ctm.inverse());
    const idx = Math.max(0, Math.min(n - 1, Math.round(((loc.x - m.left) / pw) * (n - 1))));
    const d = data[idx];
    hoverLine.setAttribute('x1', xPos(idx));
    hoverLine.setAttribute('x2', xPos(idx));
    hoverLine.setAttribute('opacity', 0.9);
    const rows = state.multi.activeGenres.map((g) => [g, d[fieldFor(g)], formatVal(d[fieldFor(g)])]).sort((a, b) => (b[1] || 0) - (a[1] || 0)).map(([g, , f]) => [g, f]);
    showTooltip(evt, String(d.year), rows);
  };
  hit.addEventListener('pointermove', onMove);
  hit.addEventListener('pointerdown', onMove);
  hit.addEventListener('pointerleave', () => { hoverLine.setAttribute('opacity', 0); hideTooltip(); });

  const metricNote = {
    count: 'Jumlah rilis tahunan (label kanan adalah nilai 2025)',
    pct: 'Pangsa genre terhadap total rilis tahun tersebut',
    price: 'Rata-rata harga game berbayar (eksklusi outlier >$100)',
    pos_ratio: 'Rata-rata % ulasan positif (minimal 10 ulasan)'
  };
  document.getElementById('multi-note').textContent = metricNote[metric];
}

// 04: Seasonal Heatmap + Profile
function renderHeatmap() {
  const host = document.getElementById('chart-heatmap');
  if (!host || !state.summary) return;
  const monthly = state.summary.monthly;
  const maxVal = Math.max(...monthly.map((d) => d.releases));
  const years = state.summary.yearly.map((d) => d.year);

  const grad = document.getElementById('heat-gradient-swatch');
  if (grad) {
    grad.style.background =
      state.theme === 'dark'
        ? 'linear-gradient(90deg, #212d3b, #274663, #39739c, #66c0f4, #ec836b)'
        : 'linear-gradient(90deg, #e8eff4, #b8d1e2, #649cc0, #1d6fa3, #b03524)';
  }

  const cellW = 42;
  const cellH = 19;
  const m = { top: 24, right: 12, bottom: 12, left: 48 };
  const W = m.left + 12 * cellW + m.right;
  const H = m.top + years.length * cellH + m.bottom;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}` }, host);

  MONTH_NAMES_SHORT.forEach((mn, idx) => {
    const t = svgEl('text', { x: m.left + idx * cellW + cellW / 2, y: m.top - 8, 'text-anchor': 'middle', class: 'axis-text' }, svg);
    t.textContent = mn;
  });

  years.forEach((y, yIdx) => {
    const isHL = state.seasonal.highlightYear === y;
    const isDimmed = state.seasonal.highlightYear !== null && !isHL;
    const yl = svgEl('text', {
      x: m.left - 8, y: m.top + yIdx * cellH + 13, 'text-anchor': 'end',
      class: 'axis-text', fill: isHL ? cssVar('--accent') : cssVar('--text-3'), 'font-weight': isHL ? '500' : '400'
    }, svg);
    yl.textContent = String(y);

    for (let mo = 1; mo <= 12; mo++) {
      const ym = `${y}-${String(mo).padStart(2, '0')}`;
      const rec = monthly.find((d) => d.ym === ym);
      const val = rec ? rec.releases : 0;
      const ratio = state.seasonal.scaleMode === 'sqrt' ? Math.sqrt(val / maxVal) : val / maxVal;

      const rect = svgEl('rect', {
        x: m.left + (mo - 1) * cellW + 1.5, y: m.top + yIdx * cellH + 1.5,
        width: cellW - 3, height: cellH - 3, rx: 3,
        fill: heatColor(ratio), opacity: isDimmed ? 0.22 : 1,
        stroke: isHL ? cssVar('--text') : 'none', 'stroke-width': isHL ? 1.2 : 0,
        class: 'heat-cell', tabindex: '0', role: 'button',
        'aria-label': `${MONTH_NAMES_LONG[mo - 1]} ${y}: ${nf(val)} rilis. Klik atau tekan Enter untuk melihat game terpopuler.`
      }, svg);

      const openCell = () => openDrilldown(ym, rect);
      rect.addEventListener('click', openCell);
      rect.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openCell(); } });
      rect.addEventListener('pointerenter', (evt) => {
        showTooltip(evt, `${MONTH_NAMES_LONG[mo - 1]} ${y}`, [['Rilis baru', `${nf(val)} game`], ['Aksi', 'Klik untuk 8 game']]);
        document.getElementById('heat-hover-note').textContent = `${ym} · ${nf(val)} rilis`;
      });
      rect.addEventListener('pointermove', positionTooltip);
      rect.addEventListener('pointerleave', hideTooltip);
    }
  });
}

function renderSeasonalProfile() {
  const host = document.getElementById('chart-seasonal-profile');
  if (!host || !state.summary) return;
  const W = 460;
  const H = 408;
  const m = { top: 24, right: 48, bottom: 40, left: 48 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);

  if (state.seasonal.view === 'monthly') {
    const monthly = state.summary.monthly;
    const years = [2021, 2022, 2023, 2024, 2025];
    const lineColors = [cssVar('--hairline-strong'), cssVar('--core-ash'), cssVar('--core-ochre'), cssVar('--core-slate'), cssVar('--peak')];
    const yMax = niceMax(Math.max(...monthly.filter((d) => years.includes(d.year)).map((d) => d.releases)));
    const xPos = (i) => m.left + (i / 11) * pw;
    const yPos = (v) => m.top + ph - (v / yMax) * ph;

    for (let t = 0; t <= 4; t++) {
      const val = (yMax / 4) * t;
      const y = yPos(val);
      svgEl('line', { x1: m.left, y1: y, x2: m.left + pw, y2: y, class: t === 0 ? 'axis-baseline' : 'grid-line' }, svg);
      const lbl = svgEl('text', { x: m.left - 8, y: y + 4, 'text-anchor': 'end', class: 'axis-text' }, svg);
      lbl.textContent = nf(val);
    }

    MONTH_NAMES_SHORT.forEach((mn, idx) => {
      const lbl = svgEl('text', { x: xPos(idx), y: H - 14, 'text-anchor': 'middle', class: 'axis-text' }, svg);
      lbl.textContent = mn;
    });

    svgEl('rect', { x: xPos(9) - 8, y: m.top, width: xPos(10) - xPos(9) + 16, height: ph, fill: cssVar('--peak'), 'fill-opacity': 0.08, rx: 4 }, svg);
    const peakNote = svgEl('text', { x: (xPos(9) + xPos(10)) / 2, y: m.top + 14, 'text-anchor': 'middle', fill: cssVar('--peak'), class: 'annotation-label' }, svg);
    peakNote.textContent = 'Okt-Nov';

    const yrLabels = [];
    years.forEach((y, yIdx) => {
      const recs = monthly.filter((d) => d.year === y);
      const pathD = recs.map((d, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(d.releases).toFixed(1)}`).join(' ');
      const isHL = state.seasonal.highlightYear === y;
      const dimmed = state.seasonal.highlightYear !== null && !isHL;
      svgEl('path', { d: pathD, fill: 'none', stroke: lineColors[yIdx], 'stroke-width': y === 2025 || isHL ? 2.6 : 1.6, 'stroke-opacity': dimmed ? 0.2 : 0.96 }, svg);
      yrLabels.push({ yr: y, color: lineColors[yIdx], targetY: yPos(recs[11].releases), dimmed });
    });
    resolveLabelCollisions(yrLabels, 15, m.top + 10, m.top + ph - 4).forEach((it) => {
      const lbl = svgEl('text', { x: xPos(11) + 6, y: it.y + 4, 'text-anchor': 'start', fill: it.yr === 2021 ? cssVar('--text-3') : it.color, opacity: it.dimmed ? 0.26 : 1, class: 'direct-label-val' }, svg);
      lbl.textContent = String(it.yr);
    });

    document.getElementById('seasonal-profile-note').textContent = 'Overlay 2021 sampai 2025: puncak konsisten Oktober dan November';
  } else {
    const dow = state.summary.dow;
    const maxV = niceMax(Math.max(...dow.avg_per_day));
    const slot = pw / 7;
    const bw = slot * 0.62;
    for (let t = 0; t <= 4; t++) {
      const val = (maxV / 4) * t;
      const y = m.top + ph - (val / maxV) * ph;
      svgEl('line', { x1: m.left, y1: y, x2: m.left + pw, y2: y, class: t === 0 ? 'axis-baseline' : 'grid-line' }, svg);
      const lbl = svgEl('text', { x: m.left - 8, y: y + 4, 'text-anchor': 'end', class: 'axis-text' }, svg);
      lbl.textContent = nDec(val, 1);
    }
    const peakIdx = dow.avg_per_day.indexOf(Math.max(...dow.avg_per_day));
    dow.labels.forEach((day, i) => {
      const v = dow.avg_per_day[i];
      const bh = (v / maxV) * ph;
      const x = m.left + i * slot + (slot - bw) / 2;
      const y = m.top + ph - bh;
      const rect = svgEl('rect', { x, y, width: bw, height: bh, rx: 4, fill: i === peakIdx ? cssVar('--accent') : cssVar('--raised'), stroke: i === peakIdx ? 'none' : cssVar('--hairline-strong'), 'stroke-width': 1 }, svg);
      rect.addEventListener('pointerenter', (evt) => showTooltip(evt, day, [['Rata-rata / hari', `${nDec(v, 2)} rilis`], ['Total 2006-2025', `${nf(dow.counts[i])} game`]]));
      rect.addEventListener('pointermove', positionTooltip);
      rect.addEventListener('pointerleave', hideTooltip);
      const valLbl = svgEl('text', { x: x + bw / 2, y: y - 6, 'text-anchor': 'middle', class: 'axis-text' }, svg);
      valLbl.textContent = nDec(v, 1);
      const dayLbl = svgEl('text', { x: x + bw / 2, y: H - 14, 'text-anchor': 'middle', class: 'axis-text' }, svg);
      dayLbl.textContent = day.slice(0, 3);
    });
    document.getElementById('seasonal-profile-note').textContent = `Puncak harian jatuh pada ${dow.labels[peakIdx]} (${nDec(dow.avg_per_day[peakIdx], 2)} game/hari)`;
  }
}

function toggleYearSweep() {
  const btn = document.getElementById('heat-sweep-btn');
  if (state.seasonal.sweeping) {
    clearInterval(state.seasonal.sweepTimer);
    state.seasonal.sweepTimer = null;
    state.seasonal.sweeping = false;
    state.seasonal.highlightYear = null;
    btn.textContent = 'Sorot tahun';
    btn.setAttribute('aria-pressed', 'false');
    renderHeatmap();
    renderSeasonalProfile();
    return;
  }
  if (prefersReducedMotion()) { document.getElementById('heat-hover-note').textContent = 'Pilih sel secara manual'; return; }
  state.seasonal.sweeping = true;
  btn.textContent = 'Jeda sorotan';
  btn.setAttribute('aria-pressed', 'true');
  let yr = 2006;
  state.seasonal.highlightYear = yr;
  renderHeatmap();
  renderSeasonalProfile();
  state.seasonal.sweepTimer = setInterval(() => {
    yr = yr >= 2025 ? 2006 : yr + 1;
    state.seasonal.highlightYear = yr;
    renderHeatmap();
    renderSeasonalProfile();
    document.getElementById('heat-hover-note').textContent = `Sorotan ${yr}`;
  }, 560);
}

function openDrilldown(ym, triggerEl) {
  state.lastTriggerEl = triggerEl || null;
  const dialog = document.getElementById('drill-dialog');
  const games = (state.drilldown && state.drilldown[ym]) || [];
  const monthRec = state.summary.monthly.find((d) => d.ym === ym);
  const [yStr, mStr] = ym.split('-');
  const titleText = `${MONTH_NAMES_LONG[Number(mStr) - 1]} ${yStr}`;
  document.getElementById('drill-title').textContent = titleText;
  document.getElementById('drill-sub').textContent = `Delapan game dengan total ulasan tertinggi pada ${titleText}`;

  const statsEl = document.getElementById('drill-stats');
  statsEl.innerHTML = monthRec
    ? `<span><strong>${nf(monthRec.releases)}</strong> rilis</span>
       <span><strong>${nf(monthRec.free)}</strong> gratis</span>
       <span><strong>${nf(monthRec.releases - monthRec.free)}</strong> berbayar</span>
       <span>Median berbayar: <strong class="mono">$${nDec(monthRec.median_paid_price, 2)}</strong></span>`
    : '';

  const tbody = document.getElementById('drill-tbody');
  tbody.innerHTML = '';
  if (!games.length) {
    tbody.innerHTML = '<tr><td colspan="5">Tidak ada data game pada periode ini</td></tr>';
  } else {
    games.forEach((g) => {
      const tr = document.createElement('tr');
      const isPos = g.pos_pct !== null && g.pos_pct >= 80;
      const isFree = g.price <= 0;
      tr.innerHTML = `
        <td><div class="game-cell">${thumbMarkup(g.img, g.name, 'game-thumb', false)}<a href="https://store.steampowered.com/app/${escapeHtml(g.id)}" target="_blank" rel="noopener noreferrer">${escapeHtml(g.name)}</a></div></td>
        <td>${escapeHtml((g.genres || []).join(', ') || '-')}</td>
        <td class="num ${isFree ? 'val-free' : ''}">${isFree ? 'Gratis' : `$${nDec(g.price, 2)}`}</td>
        <td class="num ${isPos ? 'val-positive' : ''}">${g.pos_pct !== null ? `${nDec(g.pos_pct, 1)}%` : '-'}</td>
        <td class="num">${nf(g.reviews)}</td>
      `;
      tbody.appendChild(tr);
    });
  }
  if (typeof dialog.showModal === 'function') dialog.showModal();
}

// 05: Trend Lab
function getTrendSeries() {
  if (state.trend.freq === 'monthly') return { labels: state.summary.monthly.map((d) => d.ym), values: state.summary.monthly.map((d) => d.releases), unit: 'bln' };
  const allDays = state.summary.daily_compact.releases;
  const sliceLen = 365 + 366 + 365;
  const startMs = Date.UTC(2023, 0, 1);
  const labels = [];
  for (let i = 0; i < sliceLen; i++) labels.push(new Date(startMs + i * 86400000).toISOString().slice(0, 10));
  return { labels, values: allDays.slice(allDays.length - sliceLen), unit: 'hr' };
}

function syncTrendSliderRanges() {
  const s1 = document.getElementById('ma-window-1');
  const s2 = document.getElementById('ma-window-2');
  if (state.trend.freq === 'monthly') {
    s1.min = '2'; s1.max = '12'; s1.value = String(Math.min(12, Math.max(2, state.trend.w1)));
    s2.min = '6'; s2.max = '36'; s2.value = String(Math.min(36, Math.max(6, state.trend.w2)));
  } else {
    s1.min = '3'; s1.max = '30'; s1.value = String(Math.min(30, Math.max(3, state.trend.w1)));
    s2.min = '14'; s2.max = '180'; s2.value = String(Math.min(180, Math.max(14, state.trend.w2)));
  }
  state.trend.w1 = Number(s1.value);
  state.trend.w2 = Number(s2.value);
}

function renderTrendLab() {
  const host = document.getElementById('chart-trend');
  if (!host || !state.summary) return;
  const { labels, values, unit } = getTrendSeries();
  const n = values.length;
  const w1 = state.trend.w1;
  const w2 = state.trend.w2;
  const ma1 = computeRollingMean(values, w1);
  const ma2 = computeRollingMean(values, w2);
  const nan1 = w1 - 1;
  const nan2 = w2 - 1;

  const xs = values.map((_, i) => i);
  let fitVals = null;
  let eqText = 'Model fitting dinonaktifkan';
  let metrics = null;

  if (state.trend.fit === 'linear') {
    const c = polyfit(xs, values, 1);
    if (c) { fitVals = xs.map((x) => evalPoly(c, x)); metrics = fitMetrics(values, fitVals); eqText = `y = ${formatSci(c[1])}t + (${formatSci(c[0])})`; }
  } else if (state.trend.fit === 'poly2') {
    const c = polyfit(xs, values, 2);
    if (c) { fitVals = xs.map((x) => evalPoly(c, x)); metrics = fitMetrics(values, fitVals); eqText = `y = ${formatSci(c[2])}t² + (${formatSci(c[1])})t + (${formatSci(c[0])})`; }
  } else if (state.trend.fit === 'poly3') {
    const c = polyfit(xs, values, 3);
    if (c) { fitVals = xs.map((x) => evalPoly(c, x)); metrics = fitMetrics(values, fitVals); eqText = `y = ${formatSci(c[3])}t³ + (${formatSci(c[2])})t² + (${formatSci(c[1])})t + (${formatSci(c[0])})`; }
  } else if (state.trend.fit === 'exp') {
    const c = polyfit(xs, values.map((v) => Math.log1p(Math.max(0, v))), 1);
    if (c) { fitVals = xs.map((x) => Math.expm1(c[0] + c[1] * x)); metrics = fitMetrics(values, fitVals); eqText = `y = exp(${formatSci(c[1])}t + ${formatSci(c[0])}) - 1`; }
  }

  const allY = [...values];
  if (fitVals) allY.push(...fitVals.filter((v) => Number.isFinite(v) && v < Math.max(...values) * 2.2));
  const yMax = niceMax(Math.max(...allY));

  const W = 800;
  const H = 368;
  const m = { top: 24, right: 20, bottom: 38, left: 56 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;
  const xPos = (i) => m.left + (i / (n - 1)) * pw;
  const yPos = (v) => m.top + ph - (Math.max(0, Math.min(yMax, v)) / yMax) * ph;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);
  const defs = svgEl('defs', {}, svg);
  const pat = svgEl('pattern', { id: 'nan-hatch', width: 8, height: 8, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' }, defs);
  svgEl('rect', { width: 8, height: 8, fill: cssVar('--nan-band') }, pat);
  svgEl('line', { x1: 0, y1: 0, x2: 0, y2: 8, stroke: cssVar('--nan-hatch'), 'stroke-width': 2 }, pat);

  const maxNan = Math.max(nan1, nan2);
  const nanEndX = xPos(Math.min(n - 1, maxNan));
  if (nanEndX > m.left) {
    svgEl('rect', { x: m.left, y: m.top, width: nanEndX - m.left, height: ph, fill: 'url(#nan-hatch)' }, svg);
    svgEl('line', { x1: nanEndX, y1: m.top, x2: nanEndX, y2: m.top + ph, stroke: cssVar('--peak'), 'stroke-width': 1, 'stroke-dasharray': '3 3' }, svg);
    const nanLbl = svgEl('text', { x: Math.min(nanEndX + 8, W - 170), y: m.top + 16, fill: cssVar('--peak'), class: 'annotation-label' }, svg);
    nanLbl.textContent = `Zona NaN · ${maxNan} ${unit}`;
  }

  for (let t = 0; t <= 4; t++) {
    const val = (yMax / 4) * t;
    const y = yPos(val);
    svgEl('line', { x1: m.left, y1: y, x2: W - m.right, y2: y, class: t === 0 ? 'axis-baseline' : 'grid-line' }, svg);
    const lbl = svgEl('text', { x: m.left - 8, y: y + 4, 'text-anchor': 'end', class: 'axis-text' }, svg);
    lbl.textContent = nf(val);
  }

  const tickStep = state.trend.freq === 'monthly' ? 24 : 182;
  for (let i = 0; i < n; i += tickStep) {
    const lbl = svgEl('text', { x: xPos(i), y: H - 14, 'text-anchor': 'middle', class: 'axis-text' }, svg);
    lbl.textContent = state.trend.freq === 'monthly' ? labels[i].slice(0, 4) : labels[i].slice(0, 7);
  }
  const lastLbl = svgEl('text', { x: xPos(n - 1), y: H - 14, 'text-anchor': 'end', class: 'axis-text' }, svg);
  lastLbl.textContent = state.trend.freq === 'monthly' ? labels[n - 1].slice(0, 4) : labels[n - 1].slice(0, 7);

  const rawD = values.map((v, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(v).toFixed(1)}`).join(' ');
  svgEl('path', { d: rawD, fill: 'none', stroke: cssVar('--core-ash'), 'stroke-width': state.trend.freq === 'monthly' ? 1.1 : 0.75, 'stroke-opacity': state.trend.freq === 'monthly' ? 0.45 : 0.3 }, svg);

  const maPath = (arr) => {
    let d = '';
    arr.forEach((v, i) => { if (v !== null) d += `${d ? 'L' : 'M'}${xPos(i).toFixed(1)},${yPos(v).toFixed(1)} `; });
    return d;
  };
  svgEl('path', { d: maPath(ma1), fill: 'none', stroke: cssVar('--core-teal'), 'stroke-width': 2 }, svg);
  svgEl('path', { d: maPath(ma2), fill: 'none', stroke: cssVar('--core-slate'), 'stroke-width': 2.5 }, svg);
  if (fitVals) {
    const fitD = fitVals.map((v, i) => `${i === 0 ? 'M' : 'L'}${xPos(i).toFixed(1)},${yPos(v).toFixed(1)}`).join(' ');
    svgEl('path', { d: fitD, fill: 'none', stroke: cssVar('--core-ochre'), 'stroke-width': 2.2, 'stroke-dasharray': '6 4' }, svg);
  }

  const hoverLine = svgEl('line', { x1: 0, y1: m.top, x2: 0, y2: m.top + ph, stroke: cssVar('--text-3'), 'stroke-width': 1, 'stroke-dasharray': '3 3', opacity: 0 }, svg);
  const hit = svgEl('rect', { x: m.left, y: m.top, width: pw, height: ph, fill: 'transparent', style: 'cursor: crosshair' }, svg);
  const onMove = (evt) => {
    const pt = svg.createSVGPoint();
    pt.x = evt.clientX;
    pt.y = evt.clientY;
    const ctm = svg.getScreenCTM();
    if (!ctm) return;
    const loc = pt.matrixTransform(ctm.inverse());
    const idx = Math.max(0, Math.min(n - 1, Math.round(((loc.x - m.left) / pw) * (n - 1))));
    hoverLine.setAttribute('x1', xPos(idx));
    hoverLine.setAttribute('x2', xPos(idx));
    hoverLine.setAttribute('opacity', 0.9);
    const rows = [['Aktual', nf(values[idx])], [`MA-${w1}`, ma1[idx] === null ? 'NaN' : nDec(ma1[idx], 1)], [`MA-${w2}`, ma2[idx] === null ? 'NaN' : nDec(ma2[idx], 1)]];
    if (fitVals) rows.push(['Fit', nDec(fitVals[idx], 1)]);
    showTooltip(evt, labels[idx], rows);
  };
  hit.addEventListener('pointermove', onMove);
  hit.addEventListener('pointerdown', onMove);
  hit.addEventListener('pointerleave', () => { hoverLine.setAttribute('opacity', 0); hideTooltip(); });

  const rawStd = computeStd(values);
  const ma2Std = computeStd(ma2);
  const smoothPct = rawStd > 0 ? Math.max(0, ((rawStd - ma2Std) / rawStd) * 100) : 0;

  document.getElementById('ma-w1-val').textContent = `${w1} ${unit}`;
  document.getElementById('ma-w2-val').textContent = `${w2} ${unit}`;
  document.getElementById('readout-nan1').textContent = `${nan1} ${unit}`;
  document.getElementById('readout-nan2').textContent = `${nan2} ${unit}`;
  document.getElementById('readout-smooth').textContent = `-${nDec(smoothPct, 1)}%`;
  document.getElementById('readout-r2').textContent = metrics ? nDec(metrics.r2, 4) : '-';
  document.getElementById('readout-rmse').textContent = metrics ? nDec(metrics.rmse, 1) : '-';
  document.getElementById('readout-mae').textContent = metrics ? nDec(metrics.mae, 1) : '-';
  document.getElementById('readout-equation').textContent = eqText;
  document.getElementById('trend-note').textContent = `Abu = aktual · Hijau = MA-${w1} · Biru = MA-${w2}${fitVals ? ' · Ochre = Fit' : ''}`;
  document.getElementById('trend-tradeoff-note').textContent = `Window ${w2} ${unit} memangkas simpangan baku ${nDec(smoothPct, 1)}%, namun mengorbankan ${nan2} observasi awal (${nDec((nan2 / n) * 100, 1)}%) menjadi NaN.`;
}

// 06: Animated Genre Race + Steam Library Table
function renderRaceChart() {
  const host = document.getElementById('chart-race');
  if (!host || !state.summary) return;
  const yrRec = state.summary.race.find((d) => d.year === state.race.year);
  if (!yrRec) return;

  const entries = Object.entries(yrRec[state.race.mode]).map(([genre, val]) => ({ genre, val })).sort((a, b) => b.val - a.val).slice(0, 8);
  const maxVal = Math.max(1, entries[0].val);
  const W = 620;
  const H = 352;
  const m = { top: 12, right: 76, bottom: 16, left: 140 };
  const pw = W - m.left - m.right;
  const ph = H - m.top - m.bottom;
  const rowH = ph / 8;
  const barH = rowH * 0.62;

  host.innerHTML = '';
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' }, host);

  entries.forEach((it, idx) => {
    const y = m.top + idx * rowH + (rowH - barH) / 2;
    const bw = Math.max(3, (it.val / maxVal) * pw);
    const lbl = svgEl('text', { x: m.left - 12, y: y + barH / 2 + 4, 'text-anchor': 'end', fill: cssVar('--text'), style: 'font-family:var(--font-body);font-size:12px;font-weight:500' }, svg);
    lbl.textContent = it.genre;

    const bar = svgEl('rect', { x: m.left, y, width: bw, height: barH, rx: 4, fill: idx === 0 ? cssVar('--accent') : cssVar('--core-slate'), 'fill-opacity': idx === 0 ? 1 : Math.max(0.28, 0.72 - idx * 0.06) }, svg);
    bar.addEventListener('pointerenter', (evt) => showTooltip(evt, `${it.genre} · ${state.race.year}`, [[state.race.mode === 'cumulative' ? 'Kumulatif' : 'Tahunan', `${nf(it.val)} game`]]));
    bar.addEventListener('pointermove', positionTooltip);
    bar.addEventListener('pointerleave', hideTooltip);

    const valLbl = svgEl('text', { x: m.left + bw + 8, y: y + barH / 2 + 4, fill: cssVar('--text-3'), class: 'axis-text' }, svg);
    valLbl.textContent = nf(it.val);
  });

  document.getElementById('race-year-display').textContent = String(state.race.year);
  document.getElementById('race-scrubber').value = String(state.race.year);
}

function stopRace() {
  state.race.playing = false;
  if (state.race.timerId) clearInterval(state.race.timerId);
  state.race.timerId = null;
  const btn = document.getElementById('race-play-btn');
  if (btn) { btn.textContent = 'Putar race'; btn.setAttribute('aria-pressed', 'false'); }
}

function startRace() {
  if (prefersReducedMotion()) { state.race.year = 2025; renderRaceChart(); return; }
  if (state.race.year >= 2025) state.race.year = 2006;
  state.race.playing = true;
  const btn = document.getElementById('race-play-btn');
  btn.textContent = 'Jeda race';
  btn.setAttribute('aria-pressed', 'true');
  renderRaceChart();
  state.race.timerId = setInterval(() => {
    state.race.year += 1;
    renderRaceChart();
    if (state.race.year >= 2025) stopRace();
  }, 520);
}

function renderGamesTable() {
  const tbody = document.getElementById('games-tbody');
  const wrap = document.getElementById('games-table-wrap');
  const empty = document.getElementById('games-empty');
  const note = document.getElementById('games-count-note');
  if (!tbody) return;

  const q = state.explorer.search.trim().toLowerCase();
  const gf = state.explorer.genre;
  const filtered = state.notable.filter((g) => (!q || g.name.toLowerCase().includes(q)) && (!gf || (g.genres || []).includes(gf)));

  if (filtered.length === 0) {
    wrap.hidden = true;
    empty.hidden = false;
    note.textContent = '0 hasil cocok dari 180 game teratas';
    return;
  }
  wrap.hidden = false;
  empty.hidden = true;
  const slice = filtered.slice(0, 8);
  tbody.innerHTML = '';
  slice.forEach((g) => {
    const tr = document.createElement('tr');
    const isPos = g.pos_pct !== null && g.pos_pct >= 80;
    const isFree = g.price <= 0;
    tr.innerHTML = `
      <td><div class="game-cell">${thumbMarkup(g.img, g.name)}<a href="https://store.steampowered.com/app/${escapeHtml(g.id)}" target="_blank" rel="noopener noreferrer">${escapeHtml(g.name)}</a></div></td>
      <td class="num">${g.year}</td>
      <td class="num ${isFree ? 'val-free' : ''}">${isFree ? 'Gratis' : `$${nDec(g.price, 2)}`}</td>
      <td class="num ${isPos ? 'val-positive' : ''}">${g.pos_pct !== null ? `${nDec(g.pos_pct, 1)}%` : '-'}</td>
      <td class="num">${nf(g.reviews)}</td>
    `;
    tbody.appendChild(tr);
  });
  note.textContent = `${slice.length} dari ${filtered.length} game cocok (basis 180 teratas)`;
}

function populateMetadata() {
  const m = state.summary.meta;
  document.getElementById('meta-clean').textContent = nf(m.clean_rows);
  document.getElementById('meta-window').textContent = `${m.window[0]} sampai ${m.window[1]}`;
  document.getElementById('meta-peak-year').textContent = nf(m.peak_year.releases);
  document.getElementById('meta-peak-month').textContent = nf(m.peak_month.releases);
  document.getElementById('meta-peak-month-sub').textContent = `${m.peak_month.ym}, tanpa Playtest`;
  document.getElementById('meta-median-price').textContent = `$${nDec(m.median_paid_price, 2)}`;
  const freePct = ((m.free_games_clean / m.clean_rows) * 100).toFixed(1).replace('.', ',');
  document.getElementById('meta-free-share').textContent = `${freePct}% katalog gratis`;

  document.getElementById('foot-raw').textContent = nf(m.raw_rows);
  document.getElementById('foot-pt').textContent = nf(m.playtest_removed);
  document.getElementById('foot-pre').textContent = nf(m.pre_2006_excluded);
  document.getElementById('foot-post').textContent = nf(m.post_2025_excluded);
  document.getElementById('foot-clean').textContent = nf(m.clean_rows);
  document.getElementById('foot-outliers').textContent = nf(m.price_outliers_over_100);
}

function renderAll() {
  renderHeroHorizon();
  renderHeroCapsules();
  renderLineChart();
  renderAreaChart();
  buildGenreToggles();
  renderMultiChart();
  renderHeatmap();
  renderSeasonalProfile();
  renderTrendLab();
  renderRaceChart();
  renderGamesTable();
}

function bindControls() {
  document.getElementById('theme-toggle').addEventListener('click', () => applyTheme(state.theme === 'dark' ? 'light' : 'dark'));

  const menuBtn = document.getElementById('mobile-menu-toggle');
  const nav = document.getElementById('primary-nav');
  menuBtn.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'Tutup menu navigasi' : 'Buka menu navigasi');
  });
  nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => { nav.classList.remove('is-open'); menuBtn.setAttribute('aria-expanded', 'false'); }));

  document.getElementById('hero-play-btn').addEventListener('click', () => {
    document.getElementById('plate-line').scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
    if (state.line.playing) stopLineAnimation();
    else { state.line.cursor = 1; startLineAnimation(); }
  });

  document.querySelectorAll('.line-gran-btn').forEach((btn) => btn.addEventListener('click', () => {
    stopLineAnimation();
    state.line.gran = btn.dataset.gran;
    document.querySelectorAll('.line-gran-btn').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    state.line.cursor = getLineSeries().length;
    renderLineChart();
  }));
  document.getElementById('line-speed').addEventListener('change', (e) => { state.line.speed = Number(e.target.value); });
  document.getElementById('line-play-btn').addEventListener('click', () => { if (state.line.playing) stopLineAnimation(); else startLineAnimation(); });
  document.getElementById('line-scrubber').addEventListener('input', (e) => { stopLineAnimation(); state.line.cursor = Number(e.target.value); renderLineChart(); });

  document.querySelectorAll('.chapter-btn').forEach((btn) => btn.addEventListener('click', () => {
    stopLineAnimation();
    const targetYear = Number(btn.dataset.year);
    const series = getLineSeries();
    const idx = series.findIndex((d) => d.year === targetYear && (state.line.gran === 'yearly' || d.key.endsWith('11') || d.key.endsWith('Q4')));
    const fallback = series.findIndex((d) => d.year === targetYear);
    state.line.cursor = (idx >= 0 ? idx : Math.max(0, fallback)) + 1;
    renderLineChart();
  }));

  document.querySelectorAll('.area-mode-btn').forEach((btn) => btn.addEventListener('click', () => {
    state.area.mode = btn.dataset.mode;
    document.querySelectorAll('.area-mode-btn').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    renderAreaChart();
  }));
  document.getElementById('area-scale').addEventListener('change', (e) => { state.area.scale = e.target.value; renderAreaChart(); });

  document.getElementById('multi-metric').addEventListener('change', (e) => { state.multi.metric = e.target.value; renderMultiChart(); });
  const resetGenres = () => { state.multi.activeGenres = ['Indie', 'Casual', 'Action', 'Adventure', 'Simulation']; buildGenreToggles(); renderMultiChart(); };
  document.getElementById('multi-reset-btn').addEventListener('click', resetGenres);
  document.getElementById('multi-empty-reset').addEventListener('click', resetGenres);

  document.getElementById('heat-sweep-btn').addEventListener('click', toggleYearSweep);
  document.getElementById('heat-scale-mode').addEventListener('change', (e) => { state.seasonal.scaleMode = e.target.value; renderHeatmap(); });
  document.querySelectorAll('.seasonal-tab-btn').forEach((btn) => btn.addEventListener('click', () => {
    state.seasonal.view = btn.dataset.view;
    document.querySelectorAll('.seasonal-tab-btn').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    renderSeasonalProfile();
  }));

  const dialog = document.getElementById('drill-dialog');
  document.getElementById('drill-close-btn').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { if (state.lastTriggerEl && typeof state.lastTriggerEl.focus === 'function') state.lastTriggerEl.focus(); });

  document.querySelectorAll('.trend-freq-btn').forEach((btn) => btn.addEventListener('click', () => {
    state.trend.freq = btn.dataset.freq;
    document.querySelectorAll('.trend-freq-btn').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    if (state.trend.freq === 'monthly') { state.trend.w1 = 3; state.trend.w2 = 12; } else { state.trend.w1 = 7; state.trend.w2 = 30; }
    syncTrendSliderRanges();
    renderTrendLab();
  }));
  document.getElementById('ma-window-1').addEventListener('input', (e) => { state.trend.w1 = Number(e.target.value); renderTrendLab(); });
  document.getElementById('ma-window-2').addEventListener('input', (e) => { state.trend.w2 = Number(e.target.value); renderTrendLab(); });
  document.getElementById('trend-fit-select').addEventListener('change', (e) => { state.trend.fit = e.target.value; renderTrendLab(); });

  document.getElementById('race-play-btn').addEventListener('click', () => { if (state.race.playing) stopRace(); else startRace(); });
  document.querySelectorAll('.race-mode-btn').forEach((btn) => btn.addEventListener('click', () => {
    state.race.mode = btn.dataset.mode;
    document.querySelectorAll('.race-mode-btn').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    renderRaceChart();
  }));
  document.getElementById('race-scrubber').addEventListener('input', (e) => { stopRace(); state.race.year = Number(e.target.value); renderRaceChart(); });
  document.getElementById('game-search').addEventListener('input', (e) => { state.explorer.search = e.target.value; renderGamesTable(); });
  document.getElementById('game-genre-filter').addEventListener('change', (e) => { state.explorer.genre = e.target.value; renderGamesTable(); });
  document.getElementById('games-reset-btn').addEventListener('click', () => {
    state.explorer.search = '';
    state.explorer.genre = '';
    document.getElementById('game-search').value = '';
    document.getElementById('game-genre-filter').value = '';
    renderGamesTable();
  });

  if ('IntersectionObserver' in window) {
    const sections = document.querySelectorAll('section[id^="plate-"], footer[id="dossier"]');
    const navLinks = Array.from(document.querySelectorAll('.primary-nav a'));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        navLinks.forEach((a) => a.classList.toggle('is-active', a.getAttribute('href') === `#${entry.target.id}`));
      });
    }, { rootMargin: '-30% 0px -60% 0px' });
    sections.forEach((sec) => io.observe(sec));
  }

  document.getElementById('retry-load-btn').addEventListener('click', loadData);
}

// Dynamic script loader bypasses CORS blocks when opened directly via file://
function loadOfflineBundle() {
  return new Promise((resolve, reject) => {
    if (window.__STEAM_ATLAS_DATA__) {
      resolve(window.__STEAM_ATLAS_DATA__);
      return;
    }
    const sc = document.createElement('script');
    sc.src = 'data/atlas_bundle.js';
    sc.onload = () => {
      if (window.__STEAM_ATLAS_DATA__) resolve(window.__STEAM_ATLAS_DATA__);
      else reject(new Error('atlas_bundle.js kosong'));
    };
    sc.onerror = () => reject(new Error('Gagal memuat data/atlas_bundle.js'));
    document.head.appendChild(sc);
  });
}

async function loadData() {
  const statusEl = document.getElementById('global-status');
  const errEl = document.getElementById('global-error');
  const contentEl = document.getElementById('atlas-content');

  statusEl.hidden = false;
  errEl.hidden = true;
  contentEl.hidden = true;

  try {
    let payload;
    if (window.location.protocol === 'file:') {
      payload = await loadOfflineBundle();
    } else {
      try {
        const [sumRes, drillRes, notableRes] = await Promise.all([
          fetch('data/summary.json'),
          fetch('data/drilldown_games.json'),
          fetch('data/notable_games.json')
        ]);
        if (!sumRes.ok || !drillRes.ok || !notableRes.ok) throw new Error(`HTTP ${sumRes.status}/${drillRes.status}/${notableRes.status}`);
        payload = {
          summary: await sumRes.json(),
          drilldown: await drillRes.json(),
          notable: await notableRes.json()
        };
      } catch {
        payload = await loadOfflineBundle();
      }
    }

    state.summary = payload.summary;
    state.drilldown = payload.drilldown;
    state.notable = payload.notable;

    populateMetadata();
    statusEl.hidden = true;
    contentEl.hidden = false;
    state.line.cursor = state.summary.monthly.length;
    syncTrendSliderRanges();
    renderAll();
  } catch (err) {
    statusEl.hidden = true;
    errEl.hidden = false;
    document.getElementById('global-error-msg').textContent =
      `Tidak dapat memuat dataset (${err.message}). Pastikan folder data/ lengkap di sebelah index.html.`;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  let saved = 'dark';
  try {
    const val = localStorage.getItem('sra-theme-v2');
    if (val === 'dark' || val === 'light') saved = val;
  } catch {
    // Ignore storage denial.
  }
  applyTheme(saved);
  bindControls();
  loadData();
});
