// Interactive graph explorers. The graphing library (JSXGraph, vendored under /vendor/) is loaded only
// when a student opens an explorer, so pages that carry one stay light.
// Each explorer: controls are ordinary HTML sliders (reliable on phones), the picture is drawn by JSXGraph.
const BASE = '/vendor/jsxgraph-1.14.4/';
let loading = null;
function loadLib() {
  if (window.JXG) return Promise.resolve();
  if (loading) return loading;
  loading = new Promise((resolve, reject) => {
    const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = BASE + 'jsxgraph.css'; document.head.appendChild(css);
    const s = document.createElement('script'); s.src = BASE + 'jsxgraphcore.js'; s.onload = () => resolve(); s.onerror = () => reject(new Error('load'));
    document.head.appendChild(s);
  });
  return loading;
}
const css = (name, fallback) => (getComputedStyle(document.documentElement).getPropertyValue(name) || '').trim() || fallback;
const num = (v) => { const r = Math.round(v * 100) / 100; return (Object.is(r, -0) ? 0 : r).toString().replace('-', '−'); };
const signed = (v) => (v < 0 ? '− ' + num(-v) : '+ ' + num(v));

function slider(host, id, label, min, max, step, value, fmt = num) {
  const wrap = document.createElement('label'); wrap.className = 'ex-slider';
  wrap.innerHTML = `<span class="ex-label">${label}: <strong></strong></span><input type="range" min="${min}" max="${max}" step="${step}" value="${value}">`;
  host.appendChild(wrap);
  const input = wrap.querySelector('input'), out = wrap.querySelector('strong');
  const show = () => { out.textContent = fmt(Number(input.value)); };
  show(); input.addEventListener('input', show);
  return input;
}
function check(host, label) {
  const wrap = document.createElement('label'); wrap.className = 'ex-check';
  wrap.innerHTML = `<input type="checkbox"> <span>${label}</span>`; host.appendChild(wrap);
  return wrap.querySelector('input');
}
function board(el, box, opts = {}) {
  return window.JXG.JSXGraph.initBoard(el, {
    boundingbox: box, axis: opts.axis !== false, showNavigation: false, showCopyright: false, keepAspectRatio: false,
    pan: { enabled: false }, zoom: { enabled: false }, browserPan: true, ...(opts.board || {}),
  });
}

const EXPLORERS = {
  // y = mx + c
  line(el, controls, readout) {
    const ink = css('--ink', '#14213d'), accent = css('--accent', '#e8640c');
    const m = slider(controls, 'm', 'Gradient m', -5, 5, 0.5, 2), c = slider(controls, 'c', 'Intercept c', -8, 8, 1, 1);
    const b = board(el, [-10, 10, 10, -10]);
    const M = () => Number(m.value), C = () => Number(c.value);
    b.create('functiongraph', [(x) => M() * x + C(), -10, 10], { strokeColor: accent, strokeWidth: 3, highlight: false });
    b.create('point', [0, C], { name: '', fixed: true, size: 4, fillColor: ink, strokeColor: ink, highlight: false });
    // gradient triangle: 1 across, m up
    b.create('segment', [[0, C], [1, C]], { strokeColor: ink, dash: 2, strokeWidth: 2, fixed: true, highlight: false });
    b.create('segment', [[1, C], [1, () => C() + M()]], { strokeColor: ink, dash: 2, strokeWidth: 2, fixed: true, highlight: false });
    const say = () => {
      const mm = M(), cc = C();
      const eq = `y = ${mm === 1 ? '' : mm === -1 ? '−' : num(mm)}x${cc === 0 ? '' : ' ' + signed(cc)}`;
      const slope = mm === 0 ? 'The line is flat: y does not change as x increases.' : `For every 1 across, the line goes ${mm > 0 ? 'up' : 'down'} ${num(Math.abs(mm))}.`;
      readout.innerHTML = `<strong>${mm === 0 ? `y = ${num(cc)}` : eq}</strong><br>${slope} It crosses the y-axis at (0, ${num(cc)}).`;
      b.update();
    };
    m.addEventListener('input', say); c.addEventListener('input', say); say();
  },
  // y = ax² + bx + c
  quadratic(el, controls, readout) {
    const ink = css('--ink', '#14213d'), accent = css('--accent', '#e8640c');
    const a = slider(controls, 'a', 'a', -3, 3, 0.5, 1), bb = slider(controls, 'b', 'b', -8, 8, 1, -2), c = slider(controls, 'c', 'c', -10, 10, 1, -3);
    const b = board(el, [-10, 16, 10, -16]);
    const A = () => Number(a.value) || 0.5, B = () => Number(bb.value), C = () => Number(c.value);
    const f = (x) => A() * x * x + B() * x + C();
    b.create('functiongraph', [f, -10, 10], { strokeColor: accent, strokeWidth: 3, highlight: false });
    const tx = () => -B() / (2 * A());
    b.create('point', [tx, () => f(tx())], { name: '', fixed: true, size: 4, fillColor: ink, strokeColor: ink, highlight: false });
    const disc = () => B() * B() - 4 * A() * C();
    const root = (sign) => [() => (disc() >= 0 ? (-B() + sign * Math.sqrt(disc())) / (2 * A()) : NaN), 0];
    b.create('point', root(1), { name: '', fixed: true, size: 3, fillColor: accent, strokeColor: accent, highlight: false });
    b.create('point', root(-1), { name: '', fixed: true, size: 3, fillColor: accent, strokeColor: accent, highlight: false });
    const say = () => {
      if (Number(a.value) === 0) { a.value = 0.5; a.dispatchEvent(new Event('input')); return; }
      const aa = A(), b1 = B(), cc = C(), d = disc();
      const eq = `y = ${aa === 1 ? '' : aa === -1 ? '−' : num(aa)}x²${b1 === 0 ? '' : ' ' + (b1 < 0 ? '− ' : '+ ') + (Math.abs(b1) === 1 ? '' : num(Math.abs(b1))) + 'x'}${cc === 0 ? '' : ' ' + signed(cc)}`;
      const r1 = (-b1 - Math.sqrt(Math.max(d, 0))) / (2 * aa), r2 = (-b1 + Math.sqrt(Math.max(d, 0))) / (2 * aa);
      const roots = d > 0 ? `It crosses the x-axis twice, at x = ${num(Math.min(r1, r2))} and x = ${num(Math.max(r1, r2))}: these are the two solutions of ${eq.replace('y = ', '')} = 0.`
        : d === 0 ? `It just touches the x-axis at x = ${num(r1)}: one repeated solution.` : 'It never reaches the x-axis: no real solutions.';
      readout.innerHTML = `<strong>${eq}</strong><br>${aa > 0 ? 'a is positive, so it is a ∪ shape with a minimum' : 'a is negative, so it is a ∩ shape with a maximum'} at (${num(tx())}, ${num(f(tx()))}). ${roots}<br><span class="muted">b² − 4ac = ${num(d)}</span>`;
      b.update();
    };
    [a, bb, c].forEach((i) => i.addEventListener('input', say)); say();
  },
  // y = ±f(±(x + h)) + k
  transform(el, controls, readout) {
    const ink = css('--ink-2', '#4b5567'), accent = css('--accent', '#e8640c');
    const h = slider(controls, 'h', 'Move across', -5, 5, 1, 0), k = slider(controls, 'k', 'Move up or down', -5, 5, 1, 0);
    const rx = check(controls, 'Reflect in the x-axis: y = −f(x)'), ry = check(controls, 'Reflect in the y-axis: y = f(−x)');
    const b = board(el, [-8, 10, 8, -10]);
    const f = (x) => x * x - 2 * x - 1;
    const H = () => Number(h.value), K = () => Number(k.value);
    // H is the shift to the right, so the curve is f(x − H)
    const g = (x) => { let u = x - H(); if (ry.checked) u = -u; let y = f(u); if (rx.checked) y = -y; return y + K(); };
    b.create('functiongraph', [f, -8, 8], { strokeColor: ink, strokeWidth: 2, dash: 2, highlight: false });
    b.create('functiongraph', [g, -8, 8], { strokeColor: accent, strokeWidth: 3, highlight: false });
    const say = () => {
      const hh = H(), kk = K();
      const inner = `${ry.checked ? '−' : ''}${hh === 0 ? 'x' : (ry.checked ? '(x ' : 'x ') + (hh > 0 ? '− ' + num(hh) : '+ ' + num(-hh)) + (ry.checked ? ')' : '')}`;
      const eq = `y = ${rx.checked ? '−' : ''}f(${inner})${kk === 0 ? '' : ' ' + signed(kk)}`;
      const moves = [];
      if (rx.checked) moves.push('reflected in the x-axis');
      if (ry.checked) moves.push('reflected in the y-axis');
      if (hh !== 0) moves.push(`moved ${num(Math.abs(hh))} ${hh > 0 ? 'right' : 'left'}`);
      if (kk !== 0) moves.push(`moved ${num(Math.abs(kk))} ${kk > 0 ? 'up' : 'down'}`);
      const trap = hh !== 0 ? ` Notice the sign: ${hh > 0 ? 'x − ' + num(hh) : 'x + ' + num(-hh)} inside the bracket moves the graph ${hh > 0 ? 'right' : 'left'}, the opposite way to what most people expect.` : '';
      readout.innerHTML = `<strong>${eq}</strong><br>${moves.length ? 'The dashed curve is y = f(x). The solid curve is ' + moves.join(', then ') + '.' : 'The dashed curve y = f(x) and the solid curve are the same. Move a slider to transform it.'}${trap}`;
      b.update();
    };
    [h, k, rx, ry].forEach((i) => i.addEventListener('input', say)); say();
  },
  // velocity-time graph: gradient = acceleration, area = distance
  vt(el, controls, readout) {
    const ink = css('--ink', '#14213d'), accent = css('--accent', '#e8640c');
    const u = slider(controls, 'u', 'Starting velocity (m/s)', 0, 20, 1, 4), v = slider(controls, 'v', 'Final velocity (m/s)', 0, 30, 1, 16), t = slider(controls, 't', 'Time taken (s)', 1, 10, 1, 6);
    const b = board(el, [-1.2, 33, 11, -6.5]);
    const U = () => Number(u.value), V = () => Number(v.value), T = () => Number(t.value);
    b.create('polygon', [[0, 0], [0, U], [T, V], [T, 0]], { fillColor: accent, fillOpacity: 0.18, highlight: false, fixed: true, borders: { strokeColor: accent, strokeWidth: 1, highlight: false, fixed: true }, vertices: { visible: false, fixed: true } });
    b.create('segment', [[0, U], [T, V]], { strokeColor: accent, strokeWidth: 3, fixed: true, highlight: false });
    b.create('text', [8.6, -4.6, 'time (s)'], { fixed: true, highlight: false, strokeColor: ink });
    b.create('text', [0.3, 31, 'velocity (m/s)'], { fixed: true, highlight: false, strokeColor: ink });
    const say = () => {
      const uu = U(), vv = V(), tt = T(), a = (vv - uu) / tt, d = 0.5 * (uu + vv) * tt;
      const what = a > 0 ? 'speeding up' : a < 0 ? 'slowing down' : 'moving at a steady velocity';
      readout.innerHTML = `The object is <strong>${what}</strong>.<br><strong>Acceleration = gradient</strong> = (${num(vv)} − ${num(uu)}) ÷ ${num(tt)} = <strong>${num(a)} m/s²</strong>${a < 0 ? ' (negative: a deceleration)' : ''}<br><strong>Distance = area under the line</strong> = ½ × (${num(uu)} + ${num(vv)}) × ${num(tt)} = <strong>${num(d)} m</strong>`;
      b.update();
    };
    [u, v, t].forEach((i) => i.addEventListener('input', say)); say();
  },
  // rate of reaction: volume of gas against time
  rate(el, controls, readout) {
    const ink = css('--ink-2', '#4b5567'), accent = css('--accent', '#e8640c');
    const fmtRate = (x) => (x < 1 ? 'slower' : x > 1 ? 'faster' : 'same as the dashed curve');
    const fmtAmt = (x) => (x < 1 ? 'less' : x > 1 ? 'more' : 'same as the dashed curve');
    const r = slider(controls, 'r', 'Rate (temperature, concentration, surface area or a catalyst)', 0.25, 3, 0.25, 1, fmtRate);
    const q = slider(controls, 'q', 'Amount of the reactant that runs out', 0.5, 1.5, 0.25, 1, fmtAmt);
    const b = board(el, [-1, 100, 11, -10], { board: { defaultAxes: { x: { ticks: { drawLabels: false } }, y: { ticks: { drawLabels: false } } } } });
    const R = () => Number(r.value), Q = () => Number(q.value);
    b.create('functiongraph', [(x) => 60 * (1 - Math.exp(-0.5 * x)), 0, 11], { strokeColor: ink, strokeWidth: 2, dash: 2, highlight: false });
    b.create('functiongraph', [(x) => 60 * Q() * (1 - Math.exp(-0.5 * R() * x)), 0, 11], { strokeColor: accent, strokeWidth: 3, highlight: false });
    b.create('text', [9.4, -6, 'time'], { fixed: true, highlight: false, strokeColor: ink });
    b.create('text', [0.3, 95, 'volume of gas made'], { fixed: true, highlight: false, strokeColor: ink });
    const say = () => {
      const rr = R(), qq = Q();
      const start = rr > 1 ? 'The solid curve is <strong>steeper at the start</strong>: the reaction is faster, so it finishes sooner.' : rr < 1 ? 'The solid curve is <strong>less steep at the start</strong>: the reaction is slower, so it takes longer to finish.' : 'The solid curve starts as steeply as the dashed one: the same rate.';
      const end = qq === 1 ? 'Both curves level off at the <strong>same height</strong>, because the same amount of reactant was used. Changing the rate does not change how much product is made.' : `The solid curve levels off <strong>${qq > 1 ? 'higher' : 'lower'}</strong>, because there was ${qq > 1 ? 'more' : 'less'} of the reactant that runs out, so ${qq > 1 ? 'more' : 'less'} product is made.`;
      readout.innerHTML = `${start}<br>${end}<br><span class="muted">The curve goes flat when one reactant has been used up. This is a sketch to show the shapes, not measured data.</span>`;
      b.update();
    };
    [r, q].forEach((i) => i.addEventListener('input', say)); say();
  },
  // enzyme activity against temperature
  enzyme(el, controls, readout) {
    const ink = css('--ink', '#14213d'), accent = css('--accent', '#e8640c');
    const OPT = 37;
    // Rate doubles every 10 °C until the enzyme starts to denature in the low 40s; scaled so the peak (at 37 °C) is 100.
    const raw = (T) => Math.pow(2, (T - OPT) / 10) / (1 + Math.exp((T - 40.9) / 2.5));
    const PEAK = raw(OPT);
    const rate = (T) => (100 * raw(T)) / PEAK;
    const t = slider(controls, 't', 'Temperature', 0, 70, 1, 20, (x) => num(x) + ' °C');
    const b = board(el, [-6, 118, 76, -26], { board: { defaultAxes: { y: { ticks: { drawLabels: false } } } } });
    const T = () => Number(t.value);
    b.create('functiongraph', [rate, 0, 70], { strokeColor: accent, strokeWidth: 3, highlight: false });
    b.create('segment', [[T, 0], [T, () => rate(T())]], { strokeColor: ink, dash: 2, strokeWidth: 2, fixed: true, highlight: false });
    b.create('point', [T, () => rate(T())], { name: '', fixed: true, size: 5, fillColor: ink, strokeColor: ink, highlight: false });
    b.create('text', [44, -18, 'temperature (°C)'], { fixed: true, highlight: false, strokeColor: ink });
    b.create('text', [1.5, 112, 'rate of reaction'], { fixed: true, highlight: false, strokeColor: ink });
    const say = () => {
      const T0 = T(), r = rate(T0);
      const why = T0 < OPT - 2 ? 'Below the optimum. As it gets warmer the enzyme and substrate molecules have more kinetic energy, so they collide more often and more enzyme-substrate complexes form. The rate goes up.'
        : T0 <= OPT + 2 ? 'At about the optimum temperature. The rate is at its highest.'
        : r >= 3 ? 'Above the optimum. The shape of the active site is starting to change, so the substrate fits less well. The enzyme is being denatured and the rate falls quickly.'
        : 'Far above the optimum. The active site has changed shape so the substrate no longer fits. The enzyme is denatured and the reaction has stopped. Say "denatured", never "killed": enzymes are not alive.';
      readout.innerHTML = `At <strong>${num(T0)} °C</strong> the rate is about <strong>${Math.round(r)}%</strong> of the maximum.<br>${why}<br><span class="muted">A sketch for an enzyme with an optimum of ${OPT} °C, such as many human enzymes. Other enzymes have different optimums.</span>`;
      b.update();
    };
    t.addEventListener('input', say); say();
  },
};

export async function openExplorer(section) {
  const id = section.dataset.explorer, el = section.querySelector('.jxgbox'), controls = section.querySelector('.explorer-controls'), readout = section.querySelector('.explorer-readout');
  if (!EXPLORERS[id]) return;
  try { await loadLib(); } catch { readout.textContent = 'Sorry, the explorer could not load. Check your connection and try again.'; return; }
  EXPLORERS[id](el, controls, readout);
}
