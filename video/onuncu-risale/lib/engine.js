// Zaman çizelgesi: perdeler (act) sırayla/örtüşerek çizilir; üstte tuval dokusu ve alt yazı.
'use strict';
const Engine = (() => {
  const acts = [];
  let align = null;
  // kelime zamanı: WT(i) → başlangıç, WE(i) → bitiş (hizalama.json)
  const WT = (i) => (align ? (ONSET[i] ?? align[i].start) : 0);
  const WE = (i) => (align ? align[i].end : 0);
  let ONSET = {};
  function add(act) { acts.push(act); acts.sort((a, b) => (a.z ?? 0) - (b.z ?? 0)); }
  async function init() {
    align = window.HIZALAMA; const on = window.BASLANGIC;
    for (const k of Object.keys(on)) if (!k.startsWith('_')) ONSET[+k] = on[k];
    Subs.build(align, ONSET);
    await document.fonts.load('italic 500 66px "EB Garamond"');
    await document.fonts.load('500 66px "EB Garamond"');
    await document.fonts.load('600 66px "EB Garamond"');
  }
  // yalnız perdeler (astar + act.draw); Post, act.overlay ve alt yazı hariç
  async function drawActs(ctx, t) {
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = Paint.UNDER; ctx.fillRect(0, 0, W, H); ctx.restore();
    for (const a of acts) {
      if (t < a.t0 || t >= a.t1) continue;
      ctx.save(); await a.draw(ctx, t, t - a.t0); ctx.restore();
    }
  }
  // hareket bulanıklığı: etkin bir perde blur(t) → {n, shutter} verirse sahne (yalnız perdeler) [t − s/2, t + s/2]
  // aralığına eşit yayılmış n alt örnekte çizilip ortalanır (deterministik). Post, overlay ve alt yazı üstte bir kez.
  let acc = null;
  function blurAt(t) {
    let n = 1, sh = 0;
    for (const a of acts) {
      if (!a.blur || t < a.t0 || t >= a.t1) continue;
      const b = a.blur(t); if (!b || !(b.n > 1) || !(b.shutter > 0)) continue;
      const bn = Math.min(8, Math.max(2, Math.round(b.n)));
      if (bn > n || (bn === n && b.shutter > sh)) { n = bn; sh = Math.max(sh, b.shutter); }
    }
    return n > 1 ? { n, shutter: sh } : null;
  }
  async function render(ctx, t) {
    const bl = blurAt(t);
    if (!bl) await drawActs(ctx, t);
    else {
      const N = W * H * 4; if (!acc) acc = new Uint32Array(N); else acc.fill(0);
      for (let i = 0; i < bl.n; i++) {
        const ts = t + bl.shutter * ((i + 0.5) / bl.n - 0.5);
        await drawActs(ctx, ts);
        const d = ctx.getImageData(0, 0, W, H).data;
        for (let j = 0; j < N; j++) acc[j] += d[j];
      }
      const id = ctx.createImageData(W, H); const o = id.data; const half = bl.n >> 1;
      for (let j = 0; j < N; j++) o[j] = ((acc[j] + half) / bl.n) | 0;
      ctx.putImageData(id, 0, 0);
    }
    const photo = acts.find((a) => a.photo && t >= a.t0 && t < a.t1);
    Post.apply(ctx, { weave: photo ? photo.weaveAt?.(t) ?? 0 : 0.55, vignette: photo ? photo.vigAt?.(t) ?? 0 : 1 });
    for (const a of acts) if (a.overlay && t >= a.t0 && t < a.t1) { ctx.save(); await a.overlay(ctx, t, t - a.t0); ctx.restore(); }
    Subs.draw(ctx, t);
  }
  return { add, init, render, drawActs, blurAt, WT, WE, get align() { return align; }, acts };
})();
const WT = (i) => Engine.WT(i), WE = (i) => Engine.WE(i);

// ---- kamera: dünya koordinatından ekrana (merkez cx,cy; ölçek z; dönüş r)
function camApply(ctx, cam) {
  ctx.translate(W / 2, H / 2); if (cam.r) ctx.rotate(cam.r); ctx.scale(cam.z, cam.z); ctx.translate(-cam.x, -cam.y);
}
// anahtar karelerle kamera: keys = [[t, {x,y,z,r}, ease], ...]
function camAt(keys, t) {
  if (t <= keys[0][0]) return { ...keys[0][1] };
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b, ease] = keys[i + 1];
    if (t <= t1) {
      const p = (ease || E.io3)(inv(t0, t1, t));
      // yakınlaştırmada logaritmik ara değer (doğal hissettirir)
      const z = Math.exp(lerp(Math.log(a.z), Math.log(b.z), p));
      return { x: lerp(a.x, b.x, p), y: lerp(a.y, b.y, p), z, r: lerp(a.r || 0, b.r || 0, p) };
    }
  }
  return { ...keys[keys.length - 1][1] };
}
// yumuşak kamera yolu (Catmull-Rom/Hermite): ara anahtarlarda durmadan akar. keys = [[t, {x,y,z}, {stop?, v?}], ...]
// ilk/son anahtar ve stop:true olanlar hızsız; v: {x,y,z} (sn başına; z için log-ölçek) açık hız verir.
function camSmooth(keys, t) {
  const n = keys.length;
  const P = keys.map(([, k]) => [k.x, k.y, Math.log(k.z)]);
  const T = keys.map(([kt]) => kt);
  const tan = (i) => {
    const o = keys[i][2] || {};
    if (o.v) return [o.v.x || 0, o.v.y || 0, o.v.z || 0];
    if (o.stop || i === 0 || i === n - 1) return [0, 0, 0];
    const dt = T[i + 1] - T[i - 1];
    return P[i].map((_, d) => (P[i + 1][d] - P[i - 1][d]) / dt);
  };
  if (t <= T[0]) { const k = keys[0][1]; return { x: k.x, y: k.y, z: k.z, r: 0 }; }
  if (t >= T[n - 1]) { const k = keys[n - 1][1]; return { x: k.x, y: k.y, z: k.z, r: 0 }; }
  let i = 0; while (t > T[i + 1]) i++;
  const h = T[i + 1] - T[i], u = (t - T[i]) / h, u2 = u * u, u3 = u2 * u;
  const h00 = 2 * u3 - 3 * u2 + 1, h10 = u3 - 2 * u2 + u, h01 = -2 * u3 + 3 * u2, h11 = u3 - u2;
  const m0 = tan(i), m1 = tan(i + 1);
  const v = P[i].map((_, d) => h00 * P[i][d] + h10 * h * m0[d] + h01 * P[i + 1][d] + h11 * h * m1[d]);
  return { x: v[0], y: v[1], z: Math.exp(v[2]), r: 0 };
}
// hafif el kamerası salınımı (çok küçük; nefes alan kadraj)
const breathe = (t, amp = 1) => ({ x: Math.sin(t * 0.7) * 3 * amp + Math.sin(t * 1.9) * 1.2 * amp, y: Math.cos(t * 0.53) * 3 * amp, r: Math.sin(t * 0.41) * 0.0018 * amp });

// ---- fırça silme geçişi: büyük düz fırça darbeleri ekranı süpürür. p: 0..1, seed sabit.
const BrushWipe = (() => {
  const cache = {};
  function strokes(seed) {
    if (cache[seed]) return cache[seed];
    const r = rng(seed); const list = [];
    const rows = 15; const rh = H / rows;
    for (let i = 0; i < rows; i++) {
      const y = (i + 0.5) * rh + (r() - 0.5) * 30; const d = r() < 0.5 ? -1 : 1; const base = (i / rows) * 0.3 + r() * 0.1;
      // her satırda biri kalın, ikisi ince üç darbe: kenarlar düzensiz, boyalı görünür
      list.push({ y, d, delay: base, w: rh * (1.35 + r() * 0.25), ang: (r() - 0.5) * 0.07 });
      list.push({ y: y - rh * (0.42 + r() * 0.15), d: -d, delay: base + 0.06 + r() * 0.08, w: rh * (0.62 + r() * 0.2), ang: (r() - 0.5) * 0.09 });
      list.push({ y: y + rh * (0.42 + r() * 0.15), d, delay: base + 0.1 + r() * 0.1, w: rh * (0.55 + r() * 0.2), ang: (r() - 0.5) * 0.09 });
    }
    return (cache[seed] = list);
  }
  // boyalı fırça darbesi maskesi: kenarlar kıl izleriyle hafif tırtıllı, öndeki uç kuru fırça gibi parmak parmak
  function wipeShape(len, wid, seed) {
    const r = rng(seed); const p = new Path2D(); const l = len / 2, w = wid / 2;
    const ph1 = r() * 10, ph2 = r() * 10, bend = (r() - 0.5) * wid * 0.25;
    const edge = (x, side, ph) => side * w * (0.94 + 0.05 * Math.sin(x * 0.021 + ph) + 0.035 * Math.sin(x * 0.083 + ph * 2.3)) + bend * (1 - (x / Math.max(l, 1)) ** 2);
    const step = 26;
    const tipLen = Math.min(wid * 1.1, len * 0.45);
    const xf = l - tipLen * 0.35; // parmakların başladığı yer
    p.moveTo(-l, edge(-l, -1, ph1));
    for (let x = -l + step; x < xf; x += step) p.lineTo(x, edge(x, -1, ph1));
    // ön uç: kuru fırça parmakları (üstten alta)
    const n = 6 + Math.floor(r() * 4);
    for (let i = 0; i < n; i++) {
      const y0 = lerp(-w, w, i / n), y1 = lerp(-w, w, (i + 0.5) / n), y2 = lerp(-w, w, (i + 1) / n);
      const reach = xf + tipLen * (0.25 + 0.75 * r()) * (1 - 0.5 * Math.abs(y1 / w));
      p.lineTo(xf + (r() - 0.5) * 8, y0 * 0.98);
      p.lineTo(reach, y1);
      p.lineTo(xf + (r() - 0.5) * 8, y2 * 0.98);
    }
    for (let x = xf; x > -l; x -= step) p.lineTo(x, edge(x, 1, ph2));
    // arka uç: yuvarlak basış
    p.bezierCurveTo(-l - w * 0.45, w * 0.6, -l - w * 0.45, -w * 0.6, -l, edge(-l, -1, ph1));
    p.closePath();
    return p;
  }
  // maske yolu: geçişin ilerleyişine göre darbelerin kapladığı alan
  function mask(p, seed = 5) {
    const path = new Path2D(); const L = strokes(seed);
    for (const s of L) {
      const q = E.io2(clamp((p * 1.12 - s.delay) / 0.5));
      if (q <= 0) continue;
      const len = (W + 400) * q; const x0 = s.d > 0 ? -200 : W + 200;
      const sh = wipeShape(len, s.w, Math.floor(s.y) * 7 + 3);
      const m = new DOMMatrix().translate(x0 + (s.d * len) / 2, s.y).rotate((s.ang * 180) / Math.PI);
      path.addPath(sh, m);
    }
    return path;
  }
  return { mask };
})();
