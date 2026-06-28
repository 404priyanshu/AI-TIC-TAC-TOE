function setup(canvas, clear = true) {
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(1, rect.width), h = Math.max(1, rect.height);
  if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
    canvas.width = w * dpr;
    canvas.height = h * dpr;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  if (clear) ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}

const PAD = { l: 4, r: 4, t: 6, b: 4 };

export function stackedArea(canvas, series) {
  const { ctx, w, h } = setup(canvas);
  const n = series[0]?.values.length || 0;
  if (n < 2) return;
  const x0 = PAD.l, x1 = w - PAD.r, y0 = PAD.t, y1 = h - PAD.b;
  const X = (i) => x0 + (x1 - x0) * (i / (n - 1));
  const Y = (v) => y1 - (y1 - y0) * v;

  const cum = new Array(n).fill(0);
  for (const s of series) {
    ctx.beginPath();
    for (let i = 0; i < n; i++) ctx[i ? 'lineTo' : 'moveTo'](X(i), Y(cum[i] + s.values[i]));
    for (let i = n - 1; i >= 0; i--) ctx.lineTo(X(i), Y(cum[i]));
    ctx.closePath();
    ctx.fillStyle = s.color;
    ctx.fill();
    for (let i = 0; i < n; i++) cum[i] += s.values[i];
  }
}

export function line(canvas, values, color, opts = {}) {
  const { ctx, w, h } = setup(canvas, !opts.layer);
  const n = values.length;
  if (n < 2) return;
  const x0 = PAD.l, x1 = w - PAD.r, y0 = PAD.t, y1 = h - PAD.b;
  let lo = opts.min, hi = opts.max;
  if (lo === undefined) lo = Math.min(...values);
  if (hi === undefined) hi = Math.max(...values);
  if (hi - lo < 1e-9) hi = lo + 1;
  const X = (i) => x0 + (x1 - x0) * (i / (n - 1));
  const Y = (v) => y1 - (y1 - y0) * ((v - lo) / (hi - lo));

  if (opts.fill) {
    ctx.beginPath();
    ctx.moveTo(X(0), y1);
    for (let i = 0; i < n; i++) ctx.lineTo(X(i), Y(values[i]));
    ctx.lineTo(X(n - 1), y1);
    ctx.closePath();
    ctx.fillStyle = opts.fill;
    ctx.fill();
  }
  ctx.beginPath();
  for (let i = 0; i < n; i++) ctx[i ? 'lineTo' : 'moveTo'](X(i), Y(values[i]));
  ctx.strokeStyle = color;
  ctx.lineWidth = 1.5;
  ctx.lineJoin = 'round';
  ctx.stroke();
}
