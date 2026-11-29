// Cennet ziyafeti (Perde 5, 33.19–36.40 sn): köşkün altında, ırmak kıyısında yakın plan — insansız (88:13-16):
// yükseltilmiş, altın örgülü karşılıklı tahtlar, dizili yastıklar, serili halılar, altın tepside meyveler, hazır kadehler,
// gümüş ibrik, uzayan serin gölge (56:30) ve kümeleri alçalan dallar (69:23, 76:14).
// Dünya koordinatı = zoom 1'de ekran pikseli (1080×1920, sol üst köken); kamera itmesi için 120 px kenar payı.
// Işık: güneş yok, gökte kaynak yok, huzme yok; yumuşak, eşit, kaynaksız ortam ışığı. Parıltı patlaması yok.
// Köşk: üst üste odalar (39:20) — kemerin üstünde bir sonraki katın inci pencereleri; çatı / kubbe / kaynak yok.
// Zemin: döşeme / kiriş / direk / iskele YOK — tahtlar ve halı doğal çimene serili. Irmaklar oyuksuz, setsiz, YÜZEYDE akar
// (Enes hadisi): bahçeden gelen dere tahtların arasından iner, sağ tahtın ayaklarının yanından kıvrılır, halının sağından
// geçip öndeki ırmağa çimenin üstünde katılır; hiçbir yerde zeminin altına girmez. Kıyılar yumuşak: çimen, inci çakıl, çiçek.
// Arka bahçe: altın gövdeli, yapraklı, meyveli canlı ağaçlar (her gövde bir tacın içine girer); fon düz basamaklı inci-nane-şeftali.
'use strict';
const ZIYAFET = (() => {
  const TAU = Math.PI * 2;
  const LA = [-0.3, -0.86]; // kaynaksız ortam: gök kubbesi gibi yukarıdan yumuşak (yön vurgusu yok)
  // ortak perspektif (zemin, halı, tahtlar, tepsi, kadehler): göz hizası y=760, odak 1100, göz yüksekliği 1 birim
  const CAM = { hz: 760, f: 1100, cx: 540 };
  const proj = (X, Y, Z) => [CAM.cx + (CAM.f * X) / Z, CAM.hz + (CAM.f * (1 - Y)) / Z];
  // ziyafet takımı (tahtlar, halı, tepsi, kadehler, ibrik) ufuk noktasına göre SET ölçeğiyle küçültülür = derinlikte geri itilir;
  // böylece karşılıklı tahtların kolçakları geniş kadrajda (z 0.95–1.07) çerçeve kenarlarına değmez. Sprite'lar aynı, k / SET ile çizilir.
  const SET = 0.92;
  const setP = (x, y) => [CAM.cx + (x - CAM.cx) * SET, CAM.hz + (y - CAM.hz) * SET];
  const gP = (X, Z) => [CAM.cx + (CAM.f * X) / Z, CAM.hz + CAM.f / Z]; // zemin düzlemi (X, Z) → dünya
  const w2g = (x, y) => { const Z = CAM.f / Math.max(0.5, y - CAM.hz); return [((x - CAM.cx) * Z) / CAM.f, Z]; };

  // ---------------------------------------------------------------- palet (koyu → açık, basamaklı)
  const PAL = {
    gold: ['#5A2C06', '#8E500E', '#C2821A', '#E4AA2C', '#F1CB60', '#FCE9A8'],
    goldC: ['#4A2D16', '#77502A', '#A67A34', '#CFA244', '#EBC664', '#F6E3A2'], // serin gölgede altın
    silver: ['#38456A', '#596C96', '#8297BE', '#ACBFDE', '#D4E0F3', '#F3F8FF'], // serin mavi gümüş
    pearl: ['#7F7895', '#9E93AA', '#BDAFB9', '#D8CAC8', '#EDE2DA', '#FBF6EF'], // sıcak inci (lavanta gölge → krem)
    nacre: ['#F2C4D2', '#C4EAD9', '#D3CAF0', '#F8E2C2'], // pembe, nane, lavanta, krem ışıltı
    emer: ['#07332E', '#0B4A3C', '#106246', '#187C4F', '#279956', '#55B85E', '#9CD468'],
    silk: ['#063A30', '#09503E', '#0D684B', '#158556', '#25A260', '#5CC47A', '#A8E6A6'],
    ruby: ['#4A0A1E', '#7A102F', '#A61B3A', '#CC304A', '#E85E6E', '#FAA3A4'],
    violet: ['#1C1336', '#2C1E52', '#41306F', '#5B4790', '#7E68B2', '#B0A0D6'],
    grapeG: ['#3A5616', '#59791C', '#7E9E26', '#A3BE38', '#CAD966', '#EBF1AE'],
    dateA: ['#3A1105', '#64200A', '#8E340E', '#B85416', '#DA8428', '#F4BC5E'], // amber → kızıl kahve, parlak
    dateY: ['#6E4006', '#9C640E', '#C98F1A', '#E8B830', '#F6D65E', '#FDEFA8'], // taze sarı (berhi) hurma
    fig: ['#22132D', '#3A2046', '#573062', '#784480', '#9F68A0', '#CC9DC2'],
    figN: ['#3B5726', '#5C7C33', '#84A247', '#B1C66E', '#D6E19C'],
    lote: ['#6A2E08', '#9A4A0E', '#C97416', '#E89E2A', '#F7C64E', '#FFE69A'],
    leaf: ['#0A3B2C', '#0F5236', '#176B3E', '#228646', '#37A04E', '#6CBE58', '#B0DB72'],
    water: ['#11506E', '#1A6C8A', '#2A8AA2', '#47A8B8', '#72C5CB', '#A6E0DE', '#DDF7F1'],
    rose: ['#6E0F32', '#9E1D4A', '#C83A66', '#E2668C', '#F294B4', '#FBC8D8', '#FFF0F2'],
    under: Paint.UNDER,
  };

  // ---------------------------------------------------------------- yardımcılar
  const stroke = (S, x, y, a, l, w, c, o) => Paint.drawStroke(S, x, y, a, l * S.k, w * S.k, c, o || {});
  const poly = (pts) => { const p = new Path2D(); pts.forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]))); p.closePath(); return p; };
  const circ = (x, y, r) => ellipsePath(x, y, r, r);
  const sph = (cx, cy, r, amb = 0.12) => Paint.sphere(cx, cy, r, LA, amb);
  const bboxOf = (pts, pad = 2) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [x, y] of pts) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } return [a - pad, b - pad, c + pad, d + pad]; };
  const lerp2 = (p, q, t) => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)];
  // dörtgende çift doğrusal nokta: q = [p00, p10, p11, p01]
  const bil = (q, s, t) => lerp2(lerp2(q[0], q[1], s), lerp2(q[3], q[2], s), t);
  // Catmull-Rom örnekleme
  function crPts(ctrl, step = 8) {
    const out = []; const n = ctrl.length;
    for (let i = 0; i < n - 1; i++) {
      const p0 = ctrl[Math.max(0, i - 1)], p1 = ctrl[i], p2 = ctrl[i + 1], p3 = ctrl[Math.min(n - 1, i + 2)];
      const m = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step));
      for (let j = 0; j < m; j++) {
        const t = j / m, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map((c) => 0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3)));
      }
    }
    out.push(ctrl[n - 1]); return out;
  }
  // düz dolgu (renk + kabartma yüksekliği)
  function fillP(S, path, col, o = {}) {
    S.x.save(); S.x.globalAlpha = o.alpha ?? 1; S.x.fillStyle = col; S.x.fill(path); S.x.restore();
    if (o.height !== false) { const g = o.h ?? 140; S.hx.save(); S.hx.globalAlpha = o.hAlpha ?? 1; S.hx.fillStyle = `rgb(${g},${g},${g})`; S.hx.fill(path); S.hx.strokeStyle = `rgb(${g + 50},${g + 50},${g + 50})`; S.hx.lineWidth = S.k; S.hx.stroke(path); S.hx.restore(); }
  }
  // taban dolgusu yapmayan darbe alanı (katmanlanabilir). bbox zorunlu.
  function field(S, o) {
    const r = S.r, k = S.k; const cols = o.ramp; const steps = cols.length; const f = o.shade || Paint.cst(0.5);
    const dirf = typeof o.dir === 'function' ? o.dir : () => (o.dir ?? 0) + (r() - 0.5) * (o.dirJit ?? 0.2);
    const [lenA, lenB] = o.len, [widA, widB] = o.wid; const bb = o.bbox;
    const area = (bb[2] - bb[0]) * (bb[3] - bb[1]); const meanS = ((lenA + lenB) / 2) * ((widA + widB) / 2) * k * k;
    const count = o.count ?? Math.min(o.max ?? 12000, Math.round((area / meanS) * (o.cover ?? 2)));
    const jit = (o.jitter ?? 0) * k; const fq = (o.jitterFreq ?? 0.01) / k; const nz = o.noise ?? 0.03;
    const list = [];
    for (let i = 0; i < count; i++) {
      const x = lerp(bb[0], bb[2], r()), y = lerp(bb[1], bb[3], r());
      if (o.path && !S.x.isPointInPath(o.path, x, y)) continue;
      if (o.mask && !o.mask(x, y)) continue;
      const v = f(x + (NOISE(x * fq + 3, y * fq) - 0.5) * jit * 2, y + (NOISE(x * fq, y * fq + 9) - 0.5) * jit * 2) + (r() - 0.5) * nz * 2;
      let ki = clamp(Math.floor(v * steps), 0, steps - 1);
      if (r() < (o.broken ?? 0.05)) ki = clamp(ki + r.sign(), 0, steps - 1);
      list.push([x, y, ki, o.sort === 'y' ? y : ki + r() * (o.sortJit ?? 0)]);
    }
    if (o.sort !== false) list.sort((a, b) => a[3] - b[3]);
    if (o.clip) { S.x.save(); S.hx.save(); S.x.clip(o.clip); S.hx.clip(o.clip); }
    for (const [x, y, ki] of list) {
      const col = shade(cols[ki], (r() - 0.5) * (o.lJit ?? 0.03), 1 + (r() - 0.5) * 0.08, (r() - 0.5) * (o.hJit ?? 5));
      const sz = o.size ? o.size(x, y) : 1;
      Paint.drawStroke(S, x, y, dirf(x, y), lerp(lenA, lenB, r()) * k * sz, lerp(widA, widB, r()) * k * sz, col, { dry: o.dry ?? 0.15, alpha: o.alpha, height: o.height });
    }
    if (o.clip) { S.x.restore(); S.hx.restore(); }
    return list.length;
  }
  // kırık astar yayı: yalnız gölge yanında (sağ alt), kısa ve kesik — tam halka yok
  function arcRim(S, x, y, rx, ry, o = {}) {
    const r = S.r; const w = (o.w ?? 1.4) * S.k;
    const base = o.ang ?? 1.0; // gölge yönü (sağ alt)
    const n = r() < 0.35 ? 2 : 1;
    S.x.save(); S.x.strokeStyle = PAL.under; S.x.lineCap = 'round'; S.x.globalAlpha = o.alpha ?? 0.88; S.x.lineWidth = w * 2;
    for (let i = 0; i < n; i++) {
      const c = base + (r() - 0.5) * 1.3; const span = (o.span ?? 1.0) * (0.45 + r() * 0.6);
      S.x.beginPath(); S.x.ellipse(x, y, rx, ry, o.rot ?? 0, c - span / 2, c + span / 2); S.x.stroke();
    }
    S.x.restore();
  }
  // serin gölge lekeleri (yalnız gölge, ışık lekesi yok): boyanmış piksellerin üstüne, kaynaksız
  function dapple(S, bb, o = {}) {
    const r = S.r; const ctx = S.x; ctx.save(); ctx.globalCompositeOperation = 'source-atop';
    const n = o.n ?? 30;
    for (let i = 0; i < n; i++) {
      const x = lerp(bb[0], bb[2], r()), y = lerp(bb[1], bb[3], r());
      if (o.mask && !o.mask(x, y)) continue;
      const rx = lerp(o.r[0], o.r[1], r()) * S.k, ry = rx * (o.flat ?? 0.42);
      for (let j = 0; j < 4; j++) Paint.drawStroke(S, x + (r() - 0.5) * rx * 0.8, y + (r() - 0.5) * ry * 0.8, (o.dir ?? 0) + (r() - 0.5) * 0.3, rx * (0.8 + r() * 0.6), ry * (0.6 + r() * 0.4), o.color ?? '#1B2442', { alpha: o.alpha ?? 0.16, height: false, dry: 0.3 });
    }
    ctx.restore();
  }
  // elipsoit gölgelendirme (hurma gibi uzun meyveler)
  const ellShade = (cx, cy, rx, ry, ang, amb = 0.1) => (x, y) => {
    const ca = Math.cos(ang), sa = Math.sin(ang); const dx = x - cx, dy = y - cy;
    const u = (dx * ca + dy * sa) / rx, v = (-dx * sa + dy * ca) / ry; const d2 = u * u + v * v;
    const nz = Math.sqrt(Math.max(0, 1 - d2)); const nx = u * ca - v * sa, ny = u * sa + v * ca;
    const ln = Math.hypot(LA[0], LA[1], 0.55); const val = (nx * LA[0] + ny * LA[1] + nz * 0.55) / ln;
    return clamp(amb + (1 - amb) * (val * 0.5 + 0.5));
  };
  // badem yaprak
  function leafPath(len, wid, r) {
    const p = new Path2D(); const l = len / 2, w = wid / 2; const b = (r() - 0.5) * w * 0.5;
    p.moveTo(-l, 0);
    p.bezierCurveTo(-l * 0.55, -w * 1.15 + b, l * 0.35, -w * 1.05 + b, l, b * 0.4);
    p.bezierCurveTo(l * 0.35, w * 1.05 + b, -l * 0.55, w * 1.15 + b, -l, 0);
    p.closePath(); return p;
  }
  function leaf(S, x, y, ang, len, wid, col, o = {}) {
    const k = S.k; len *= k; wid *= k; const r = S.r; const ctx = S.x, hx = S.hx;
    const p = leafPath(len, wid, r);
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.fillStyle = col; ctx.globalAlpha = o.alpha ?? 1; ctx.fill(p);
    ctx.clip(p);
    // iki tonlu yaprak: ışık alan yarı
    if (o.half !== false) { ctx.globalAlpha = (o.alpha ?? 1) * 0.9; ctx.fillStyle = o.light ?? shade(col, 0.07, 0.95, -6); ctx.fillRect(-len / 2, -wid, len, wid * (0.95 + (r() - 0.5) * 0.1)); }
    const n = Math.max(2, Math.round(wid / (2.6 * k)));
    for (let i = 0; i < n; i++) {
      const yy = -wid / 2 + ((i + 0.5) * wid) / n;
      ctx.globalAlpha = 0.1 + r() * 0.16; ctx.strokeStyle = shade(col, r() < 0.5 ? 0.08 : -0.08); ctx.lineWidth = (0.6 + r() * 0.8) * k;
      ctx.beginPath(); ctx.moveTo(-len / 2, yy); ctx.lineTo(len / 2, yy * 0.6); ctx.stroke();
    }
    if (o.vein) { ctx.globalAlpha = 0.55; ctx.strokeStyle = o.vein; ctx.lineWidth = Math.max(0.8 * k, wid * 0.07); ctx.beginPath(); ctx.moveTo(-len * 0.46, 0); ctx.lineTo(len * 0.38, 0); ctx.stroke(); }
    ctx.restore();
    if (o.height !== false) {
      hx.save(); hx.translate(x, y); hx.rotate(ang); const g = 125 + Math.floor(r() * 30);
      hx.fillStyle = `rgb(${g},${g},${g})`; hx.globalAlpha = 0.9; hx.fill(p);
      hx.strokeStyle = `rgb(${g + 60},${g + 60},${g + 60})`; hx.globalAlpha = 0.5; hx.lineWidth = k; hx.stroke(p); hx.restore();
    }
  }
  // asma yaprağı (beş loblu), merkez (x,y), sap yönü ang
  function vineLeafPath(x, y, R, ang, seed) {
    const r = rng(seed); const pts = [];
    for (let i = 0; i < 60; i++) {
      const a = (i / 60) * TAU; // a=0: uç (sap karşısı)
      const lobe = 0.58 + 0.42 * Math.pow(Math.abs(Math.cos(a * 2.5)), 2.2);
      const notch = 1 - 0.6 * Math.exp(-Math.pow((a - Math.PI) / 0.3, 2)); // sap girintisi
      const serr = 1 + (i % 2 ? 0.045 : -0.03); // ince dişler
      const rr = R * lobe * notch * serr * (1 + (r() - 0.5) * 0.05);
      pts.push([x + Math.cos(a + ang) * rr, y + Math.sin(a + ang) * rr]);
    }
    return { path: smoothPath(pts), pts };
  }
  function vineLeaf(S, x, y, R, ang, o = {}) {
    const { path, pts } = vineLeafPath(x, y, R, ang, o.seed ?? 3);
    const pal = o.pal ?? PAL.leaf; const Rs = R / S.k;
    S.region(path, { ramp: pal.slice(o.dark ? 0 : 1, o.dark ? 5 : 7), shade: sph(x - R * 0.3, y - R * 0.4, R * 1.4, 0.15),
      dir: (px, py) => Math.atan2(py - y, px - x) + (S.r() - 0.5) * 0.4, len: [Rs * 0.35, Rs * 0.7], wid: [clamp(Rs * 0.16, 3, 12), clamp(Rs * 0.26, 4, 16)],
      cover: 2.4, jitter: 0, noise: 0.06, bbox: bboxOf(pts), rim: o.rim ?? { w: 1.2, alpha: 0.6 } });
    // damarlar
    const vc = o.vein ?? shade(pal[4], 0.12, 0.8);
    for (let i = 0; i < 5; i++) {
      const a = ang + (i - 2) * 0.95; const L = R * (i === 2 ? 0.82 : 0.68);
      stroke(S, x + Math.cos(a) * L * 0.5, y + Math.sin(a) * L * 0.5, a, (L * 0.95) / S.k, clamp(Rs * 0.05, 1.2, 3), vc, { alpha: 0.75, dry: 0.5 });
    }
  }

  // ---------------------------------------------------------------- meyveler (sprite pikseli; darbe = ekran pikseli × k)
  function grape(S, x, y, r, pal, o = {}) {
    const rs = r / S.k, R = S.r;
    const ramp = o.dark ? pal.slice(0, pal.length - 1).map((c) => shade(c, -0.04)) : pal;
    if (R() < (o.rimP ?? 0.3)) arcRim(S, x, y, r, r, { w: clamp(rs * 0.09, 0.6, 1.4), span: 0.9 });
    S.region(circ(x, y, r), {
      ramp, shade: ((f) => (px, py) => f(px, py) * (o.dim ?? 0.86))(sph(x - r * 0.3, y - r * 0.38, r * 1.22, o.amb ?? 0.1)),
      dir: (px, py) => Math.atan2(py - y, px - x) + Math.PI / 2 + (R() - 0.5) * 0.6,
      len: [rs * 0.8, rs * 1.5], wid: [clamp(rs * 0.42, 1.6, 9), clamp(rs * 0.7, 2.4, 13)],
      cover: 3.2, jitter: 0, noise: 0.05, broken: 0.04, bbox: [x - r - 1, y - r - 1, x + r + 1, y + r + 1],
      rim: false, dry: 0.1, lJit: 0.02,
    });
    if (o.hl !== false) {
      // yumuşak inci buğusu (parlama değil)
      stroke(S, x - r * 0.34, y - r * 0.4, -0.75 + (R() - 0.5) * 0.4, rs * 0.6, clamp(rs * 0.3, 1.2, 5), o.hlCol ?? pal[pal.length - 1], { alpha: 0.9 });
      if (rs > 7) stroke(S, x + r * 0.28, y + r * 0.42, 0.6, rs * 0.5, clamp(rs * 0.16, 1, 3), shade(pal[3], 0.04), { alpha: 0.5 });
    }
  }
  // sarkan salkım: üst (cx, top), genişlik w, boy h, tane yarıçapı r; rot: üst nokta çevresinde dönüş
  function grapeCluster(S, cx, top, w, h, r, pal, seed, o = {}) {
    const R = rng(seed); const list = [];
    const rows = Math.max(2, Math.floor((h - 2 * r) / (r * 1.38)));
    const rot = o.rot ?? 0; const cr = Math.cos(rot), sr = Math.sin(rot);
    for (let j = 0; j <= rows; j++) {
      const v = j / rows; const yy = r + v * (h - 2 * r);
      const sh = v < 0.22 ? 0.72 + v * 1.3 : 1;
      const hw = Math.max(r * 0.05, (w / 2 - r) * Math.pow(1 - v, 0.8) * sh);
      const n = Math.max(1, Math.round((hw * 2) / (r * 1.5)) + 1);
      for (let i = 0; i < n; i++) {
        const u = n === 1 ? 0.5 : i / (n - 1);
        const xx = (u - 0.5) * 2 * hw + (R() - 0.5) * r * 0.6 + (j % 2 ? r * 0.35 : -r * 0.2) + Math.sin(v * 5 + seed) * r * 0.5;
        const yj = yy + (R() - 0.5) * r * 0.5;
        list.push([cx + xx * cr - yj * sr, top + xx * sr + yj * cr, r * (0.86 + R() * 0.26), R() * 0.75 + (1 - Math.abs(u - 0.5) * 2) * 0.25, n > 1 && (i === 0 || i === n - 1) || j === rows]);
      }
    }
    if (o.stem !== false) {
      const sx = cx - (o.stemDx ?? 0) * cr, sy = top - (o.stemLen ?? r * 2.2);
      S.line([[sx, sy], [cx + (sx - cx) * 0.3, top - r * 0.6], [cx, top + r]], Math.max(2.5, r * 0.28), PAL.gold[2], { w1: Math.max(2, r * 0.2), edge: false });
    }
    list.sort((a, b) => a[3] - b[3]);
    for (const [x, y, rr, z, edge] of list) grape(S, x, y, rr, pal, { amb: 0.05 + z * 0.14, dark: z < 0.38, rimP: edge ? (o.rimP ?? 0.35) : 0 });
    return list;
  }
  // nar: taç yönü ca (radyan; -π/2 yukarı, +π/2 aşağı = dalda sarkan nar)
  function pomegranate(S, x, y, r, o = {}) {
    const rs = r / S.k; const ca = o.crownAng ?? -Math.PI / 2; const pal = o.pal ?? PAL.ruby; const R = S.r;
    const tx = x + Math.cos(ca) * r * 0.86, ty = y + Math.sin(ca) * r * 0.86;
    const body = smoothPath(blobPts(x, y, r, r * 0.95, 26, 0.035, o.seed ?? 5, ca + Math.PI / 2));
    arcRim(S, x, y, r * 1.0, r * 0.96, { w: clamp(rs * 0.045, 0.9, 2.0), span: 1.5 });
    S.region(body, {
      ramp: pal, shade: ((f) => (px, py) => f(px, py) * 0.8)(sph(x - r * 0.28, y - r * 0.36, r * 1.18, 0.08)),
      dir: (px, py) => Math.atan2(py - ty, px - tx) + (R() - 0.5) * 0.3,
      len: [rs * 0.34, rs * 0.68], wid: [clamp(rs * 0.13, 2, 14), clamp(rs * 0.22, 3, 20)], cover: 3.0, jitter: rs * 0.08, noise: 0.03,
      bbox: [x - r - 3, y - r - 3, x + r + 3, y + r + 3], rim: false,
    });
    // ışık lekesi: açık pembe kalın darbeler (yumuşak, kaynaksız üst ışık)
    for (let i = 0; i < 5; i++) {
      const a = -2.25 + i * 0.2 + (R() - 0.5) * 0.08; const rr = r * (0.56 + R() * 0.14);
      stroke(S, x + Math.cos(a) * rr, y + Math.sin(a) * rr, a + Math.PI / 2, rs * (0.24 + R() * 0.12), rs * (0.07 + R() * 0.04), shade(pal[3], 0.16, 0.75, 10));
    }
    stroke(S, x - r * 0.42, y - r * 0.5, -0.8, rs * 0.22, rs * 0.08, mix('#F7CFC4', pal[3], 0.15));
    // taç (kaliks)
    const cw = r * 0.3, ch = r * 0.34; const loc = new Path2D();
    loc.moveTo(-cw, 0.12 * ch); loc.lineTo(-cw * 0.72, -ch * 0.55);
    const nS = 6;
    for (let i = 0; i < nS; i++) {
      const t0 = i / nS, t1 = (i + 1) / nS, tm = (t0 + t1) / 2; const out = (tm - 0.5) * 2;
      loc.lineTo(lerp(-cw * 1.2, cw * 1.2, tm) + out * cw * 0.25, -ch - (1 - Math.abs(out)) * ch * 0.12 + Math.abs(out) * ch * 0.18);
      loc.lineTo(lerp(-cw * 0.8, cw * 0.8, t1), -ch * 0.58);
    }
    loc.lineTo(cw, 0.12 * ch); loc.closePath();
    const m = new DOMMatrix().translateSelf(tx, ty).rotateSelf(((ca + Math.PI / 2) * 180) / Math.PI);
    const crown = new Path2D(); crown.addPath(loc, m);
    const cb = mix(pal[2], '#5A2A18', 0.3);
    const pts = [[-cw * 1.4, 0.2 * ch], [cw * 1.4, 0.2 * ch], [-cw * 1.4, -ch * 1.3], [cw * 1.4, -ch * 1.3]].map(([a, b]) => [m.a * a + m.c * b + m.e, m.b * a + m.d * b + m.f]);
    S.region(crown, { ramp: ramp(cb, 4, { span: 0.34, warm: 4 }), shade: Paint.grad(tx - r * 0.3, ty - r * 0.3, tx + r * 0.3, ty + r * 0.3, 0.9, 0.15), dir: ca, len: [rs * 0.14, rs * 0.26], wid: [Math.max(1.5, rs * 0.06), Math.max(2, rs * 0.1)], cover: 3, rim: false, bbox: bboxOf(pts) });
    const oc = [tx + Math.cos(ca) * ch * 0.55, ty + Math.sin(ca) * ch * 0.55];
    fillP(S, ellipsePath(oc[0], oc[1], cw * 0.62, cw * 0.2, ca + Math.PI / 2), '#3A0C18', { alpha: 0.85 });
  }
  // hurma: dolgun, parlak oval (boy ≈ 3 × en); koyu öz, tek açık parlama darbesi, sap ucunda küçük kaliks
  function date(S, x, y, len, ang, pal = PAL.dateA, o = {}) {
    const ls = len / S.k; const rx = len / 2, ry = len * (o.th ?? 0.17); const R = S.r; const dim = o.dim ?? 1;
    const ca = Math.cos(ang), sa = Math.sin(ang);
    const oval = (cx, cy, ex, ey) => { const pts = []; for (let i = 0; i < 28; i++) { const a = (i / 28) * TAU; const c = Math.cos(a), s2 = Math.sin(a); const tp = c > 0 ? 1 - 0.12 * c * c : 1; pts.push([cx + c * ex * ca - s2 * ey * tp * sa, cy + c * ex * sa + s2 * ey * tp * ca]); } return pts; };
    const pts = oval(x, y, rx, ry); const p = smoothPath(pts);
    let nx = -sa, ny = ca; if (nx * LA[0] + ny * LA[1] < 0) { nx = -nx; ny = -ny; } // ışık yanına bakan normal
    const P2 = (u, v) => [x + ca * u + nx * v, y + sa * u + ny * v];
    const dc = (c) => (dim < 1 ? shade(c, (dim - 1) * 0.3) : c);
    if (R() < 0.45) arcRim(S, x, y, rx, ry, { rot: ang, w: clamp(ls * 0.025, 0.7, 1.3), span: 1.2 });
    fillP(S, p, dc(pal[2]), { h: 150 });
    S.x.save(); S.hx.save(); S.x.clip(p); S.hx.clip(p);
    // basamaklar: gölge yanı (koyu öz), orta, ışık yanı — keskin kenarlı katlar
    { const q = P2(0, -ry * 0.55); fillP(S, smoothPath(oval(q[0], q[1], rx * 1.05, ry * 0.75)), dc(pal[1]), { h: 140 }); }
    { const q = P2(0, -ry * 0.9); fillP(S, smoothPath(oval(q[0], q[1], rx * 1.05, ry * 0.45)), dc(pal[0]), { h: 135, alpha: 0.8 }); }
    { const q = P2(-rx * 0.05, ry * 0.42); fillP(S, smoothPath(oval(q[0], q[1], rx * 0.82, ry * 0.5)), dc(pal[3]), { h: 160 }); }
    for (let i = 0; i < 2; i++) { const q = P2((R() - 0.5) * rx * 0.4, (R() - 0.3) * ry * 0.6); stroke(S, q[0], q[1], ang, ls * 0.6, clamp(ls * 0.12, 1.2, 6), dc(pal[2 + i]), { alpha: 0.5 }); }
    S.x.restore(); S.hx.restore();
    // tek, net parlama darbesi (ışık yanında) + küçük ikinci parıltı
    { const q = P2(-rx * 0.08, ry * 0.5); stroke(S, q[0], q[1], ang, ls * 0.46, clamp(ls * 0.075, 1, 4), pal[5], { alpha: 0.95 }); }
    { const q = P2(rx * 0.42, ry * 0.36); stroke(S, q[0], q[1], ang, ls * 0.14, clamp(ls * 0.05, 0.8, 2.4), pal[4], { alpha: 0.8 }); }
    // kaliks (sap ucu)
    const ex = x - ca * rx * 0.92, ey = y - sa * rx * 0.92;
    fillP(S, ellipsePath(ex, ey, ry * 0.3, ry * 0.4, ang), o.calyx ?? '#6E4E18', { h: 160 });
  }
  // incir: geniş taban, boyun yönü ang
  function fig(S, x, y, r, ang, o = {}) {
    const rs = r / S.k; const pal = o.pal ?? PAL.fig;
    const ax = Math.cos(ang), ay = Math.sin(ang), bx = -ay, by = ax;
    const P = (u, v) => [x + ax * u + bx * v, y + ay * u + by * v];
    const pts = [];
    for (let i = 0; i <= 28; i++) {
      const t = i / 28; const a = Math.PI * 0.5 + t * Math.PI * 2;
      const c = Math.cos(a), s = Math.sin(a); // u eksenine göre: boyun +u
      const u = c > 0 ? c * r * 1.55 : c * r * 0.98; const wv = s * r * (c > 0 ? lerp(1, 0.32, Math.pow(c, 1.3)) : 1);
      pts.push(P(u, wv));
    }
    const path = smoothPath(pts);
    const bb = bboxOf(pts);
    arcRim(S, x, y, r, r, { w: clamp(rs * 0.045, 0.8, 1.8), span: 1.3 });
    S.region(path, { ramp: pal, shade: sph(x - r * 0.3, y - r * 0.4, r * 1.3, 0.1), dir: ang, dirJit: 0.3, len: [rs * 0.5, rs * 1.0], wid: [clamp(rs * 0.18, 2, 12), clamp(rs * 0.3, 3, 16)], cover: 3, noise: 0.04, bbox: bb, rim: false });
    // boyun: yeşilimsi
    S.x.save(); S.hx.save(); S.x.clip(path); S.hx.clip(path);
    for (let i = 0; i < 9; i++) { const u = r * (0.75 + S.r() * 0.75), v = (S.r() - 0.5) * r * 0.5; const q = P(u, v); stroke(S, q[0], q[1], ang + (S.r() - 0.5) * 0.3, rs * 0.45, rs * 0.16, o.neck ?? PAL.figN[1 + Math.floor(S.r() * 3)], { alpha: 0.8 }); }
    for (let i = 0; i < 6; i++) { const v = (i / 5 - 0.5) * r * 1.4; const q = P(-r * 0.1, v); stroke(S, q[0], q[1], ang + v / r * 0.25, rs * 1.3, clamp(rs * 0.04, 0.8, 2), shade(pal[2], -0.05), { alpha: 0.45 }); }
    for (let i = 0; i < 10; i++) { const q = P((S.r() - 0.6) * r * 1.6, (S.r() - 0.5) * r * 1.4); stroke(S, q[0], q[1], S.r() * 3, rs * 0.08, rs * 0.06, shade(pal[4], 0.12, 0.6), { alpha: 0.6, height: false }); }
    S.x.restore(); S.hx.restore();
    const hl = P(-r * 0.15, -r * 0.45 * Math.sign(by || 1)); stroke(S, hl[0], hl[1], ang + 0.2, rs * 0.5, rs * 0.12, shade(pal[4], 0.12, 0.7), { alpha: 0.75 });
    // sap
    const s0 = P(r * 1.5, 0), s1 = P(r * 1.78, r * 0.06);
    S.line([s0, s1], Math.max(2, r * 0.14), PAL.figN[1], { w1: Math.max(1.5, r * 0.1), edge: false });
  }
  // sidre (nebk) meyvesi kümesi: dikensiz ince dal, küçük oval yapraklar, yuvarlak altın-turuncu taneler
  function loteCluster(S, x, y, s, ang, seed) {
    const R = rng(seed); const k = S.k;
    const ax = Math.cos(ang), ay = Math.sin(ang);
    const twig = []; for (let i = 0; i <= 6; i++) { const t = i / 6; twig.push([x + ax * s * 2.2 * t + Math.sin(t * 3 + seed) * s * 0.12 * -ay, y + ay * s * 2.2 * t + Math.sin(t * 3 + seed) * s * 0.12 * ax]); }
    S.line(crPts(twig, 6), Math.max(2, s * 0.09), '#8A6A3A', { w1: Math.max(1.2, s * 0.05), edge: false });
    for (let i = 0; i < 7; i++) {
      const t = 0.12 + i * 0.13; const q = twig[Math.min(6, Math.round(t * 6))]; const side = i % 2 ? 1 : -1;
      const a = ang + side * (0.9 + R() * 0.4);
      leaf(S, q[0] + Math.cos(a) * s * 0.34, q[1] + Math.sin(a) * s * 0.34, a, (s * 0.62) / k, (s * 0.36) / k, PAL.leaf[3 + Math.floor(R() * 3)], { vein: PAL.leaf[1] });
    }
    const berries = [];
    for (let i = 0; i < 9; i++) {
      const t = 0.15 + R() * 0.85; const q = twig[Math.min(6, Math.round(t * 6))]; const side = R() < 0.5 ? 1 : -1;
      berries.push([q[0] + -ay * side * s * (0.2 + R() * 0.25) + (R() - 0.5) * s * 0.2, q[1] + ax * side * s * (0.2 + R() * 0.25) + s * 0.12, s * (0.16 + R() * 0.05), R()]);
    }
    berries.sort((a, b) => a[1] - b[1]);
    for (const [bx, by, br, z] of berries) {
      const pal = z < 0.3 ? ['#5A2A0A', '#8A3E10', '#B45A1A', '#D98030', '#F0B060', '#FCE0A8'] : PAL.lote;
      grape(S, bx, by, br, pal, { amb: 0.1, rimP: 0.3 });
    }
  }
  // gül: spiral taç yaprakları (dikensiz)
  function rose(S, x, y, r, pal = PAL.rose, seed = 1) {
    const R = rng(seed); const rs = r / S.k;
    const body = smoothPath(blobPts(x, y, r, r * 0.9, 18, 0.12, seed));
    arcRim(S, x, y, r, r * 0.9, { w: clamp(rs * 0.05, 0.8, 1.6), span: 1.2 });
    S.region(body, { ramp: pal.slice(0, 5), shade: sph(x - r * 0.2, y - r * 0.3, r * 1.2, 0.15), dir: (px, py) => Math.atan2(py - y, px - x) + Math.PI / 2, len: [rs * 0.5, rs * 0.9], wid: [clamp(rs * 0.2, 2, 10), clamp(rs * 0.32, 3, 14)], cover: 2.6, bbox: [x - r - 2, y - r - 2, x + r + 2, y + r + 2], rim: false });
    for (let ring = 0; ring < 3; ring++) {
      const rr = r * (0.78 - ring * 0.24); const n = 5 - ring;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * TAU + ring * 0.7 + R() * 0.4;
        const c = pal[Math.min(6, 2 + ring + (R() < 0.5 ? 1 : 0))];
        stroke(S, x + Math.cos(a) * rr * 0.75, y + Math.sin(a) * rr * 0.68, a + Math.PI / 2, rs * (0.7 - ring * 0.14), clamp(rs * (0.18 - ring * 0.03), 1.5, 9), c);
      }
    }
    stroke(S, x - r * 0.05, y - r * 0.08, 0.5, rs * 0.3, rs * 0.14, pal[1]);
  }
  // inci boncuk (küçük, ölçülü)
  function bead(S, x, y, rr, col = PAL.pearl[4]) { fillP(S, circ(x, y, rr), col, { h: 188 }); fillP(S, circ(x - rr * 0.3, y - rr * 0.34, rr * 0.42), '#FFFFFF', { height: false, alpha: 0.85 }); }

  // ---------------------------------------------------------------- ortak: basamaklı altın dal (koyu gövde, orta, açık sırt, ince parlak tepe)
  function limb(S, pts, w0, w1, o = {}) {
    const pal = o.pal ?? PAL.gold;
    const off = (d) => pts.map((q, i) => {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)]; const dx = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dx, dy) || 1;
      let nx = -dy / l, ny = dx / l; if (nx * LA[0] + ny * LA[1] < 0) { nx = -nx; ny = -ny; }
      const ww = lerp(w0, w1, i / (pts.length - 1)); return [q[0] + nx * ww * d, q[1] + ny * ww * d];
    });
    S.line(pts, w0, pal[1], { w1, rim: o.rim ?? { w: 1.4, alpha: 0.8 }, edge: false });
    S.line(off(0.12), w0 * 0.7, pal[2], { w1: w1 * 0.7, edge: false });
    S.line(off(0.22), w0 * 0.4, pal[3], { w1: w1 * 0.4, edge: false });
    S.line(off(0.3), Math.max(1.4, w0 * 0.15), o.crest ?? '#F1CB60', { w1: Math.max(1, w1 * 0.15), edge: false });
    if (w0 > 12 * S.k && o.top !== false) S.line(off(0.34), Math.max(1.2, w0 * 0.05), o.top2 ?? '#FCE9A8', { w1: Math.max(0.8, w1 * 0.05), edge: false });
  }
  // 8 köşeli yıldız
  const star8 = (cx, cy, R, rot = 0, ri = 0.74) => { const pts = []; for (let i = 0; i < 16; i++) { const a = rot + (i / 16) * TAU; const rr = i % 2 ? R * ri : R; pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } return poly(pts); };
  // gül yaprağı biçimli rozet (n taç yaprağı)
  const rosette = (cx, cy, R, n, rot = 0) => { const p = new Path2D(); for (let i = 0; i < n; i++) { const a = rot + (i / n) * TAU; p.addPath(ellipsePath(cx + Math.cos(a) * R * 0.5, cy + Math.sin(a) * R * 0.5, R * 0.52, R * 0.26, a)); } return p; };
  // eksene hizalı baklava (dik uzun)
  const lozenge = (cx, cy, rx, ry) => poly([[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]]);

  // ---------------------------------------------------------------- 1) z-tepsi: altın tepside meyve yığını
  // Kenar elipsi zemin perspektifine uyar (RY/RX ≈ 0.46). İnci boncuklar yalnız uzak (üst) yarıda; ön kenar koyu yansımalı altın.
  const TEPSI = { x: 540, y: 1228, RX: 210, RY: 97 }; // dünya: kenar elipsi merkezi ve yarıçapları (ekran px)
  function paintTepsi() {
    const k = 2, w = 1000, h = 640; const S = Paint.sprite(w, h, { seed: 7301, k }); const r = S.r;
    const cx = 500, cy = 384, RX = TEPSI.RX * k, RY = TEPSI.RY * k; const G = PAL.gold;
    // halı üstünde serin temas gölgesi
    fillP(S, ellipsePath(cx, cy + 96, RX * 0.97, RY * 0.66), '#101C24', { alpha: 0.34, height: false });
    fillP(S, ellipsePath(cx, cy + 90, RX * 0.88, RY * 0.56), '#0C151C', { alpha: 0.22, height: false });
    // eş merkezli (teğet) darbe yönü: cilalı metal halkalar boyunca akar
    const tan = (ex, ey, erx, ery) => (x, y) => Math.atan2((y - ey) * erx * erx, -(x - ex) * ery * ery) + (r() - 0.5) * 0.08;
    // kenar kalınlığı (yan bant): halıyı yansıtan koyu altın, iki yanda açılan basamaklar
    const side = ellipsePath(cx, cy + 20, RX, RY);
    arcRim(S, cx, cy + 20, RX, RY, { w: 1.6, span: 1.6, ang: 1.2 });
    S.region(side, { ramp: [G[0], G[1], mix(G[1], '#1E5A44', 0.25), G[2], G[3]], shade: (x) => clamp(0.16 + 0.62 * Math.pow(Math.abs(x - cx) / RX, 2.4) + 0.06 * (NOISE(x * 0.03, 2) - 0.5)), dir: tan(cx, cy + 20, RX, RY), len: [50, 90], wid: [8, 11], cover: 2.6, broken: 0.02, bbox: [cx - RX - 2, cy - RY + 16, cx + RX + 2, cy + RY + 22], rim: false });
    // üst kenar bandı: uzak yanda sıcak parlak, yanlarda orta, önde koyu yansıma (basamaklı, teğet darbeler)
    const top = ellipsePath(cx, cy, RX, RY);
    const ang = (x, y) => Math.atan2((y - cy) / RY, (x - cx) / RX);
    S.region(top, { ramp: [G[0], G[1], G[2], G[3], G[4], G[5]], shade: (x, y) => { const a = ang(x, y); return clamp(0.5 - 0.46 * Math.sin(a) + 0.1 * Math.cos(a + 0.6) + 0.05 * (NOISE(x * 0.02, y * 0.02) - 0.5)); }, dir: tan(cx, cy, RX, RY), len: [50, 96], wid: [9, 13], cover: 2.6, noise: 0.015, broken: 0.02, bbox: [cx - RX - 2, cy - RY - 2, cx + RX + 2, cy + RY + 2], rim: false });
    // ön yarıda halının zümrüt yansıması (kırık, ince, teğet)
    for (let i = 0; i < 22; i++) { const a = 0.3 + r() * (Math.PI - 0.6); const x = cx + Math.cos(a) * RX * 0.94, y = cy + Math.sin(a) * RY * 0.9; stroke(S, x, y, Math.atan2(Math.cos(a) * RY, -Math.sin(a) * RX), 18 + r() * 16, 3, r() < 0.6 ? '#2A5A3E' : '#6E4A12', { alpha: 0.5 }); }
    // çukur: arka iç duvar açık-sıcak, ön kısım koyu (teğet, basamaklı)
    const RXi = RX - 56, RYi = RY - 26; const wy = cy + 6; const well = ellipsePath(cx, wy, RXi, RYi);
    S.region(well, { ramp: [PAL.goldC[1], G[1], G[2], G[3], G[4]], shade: (x, y) => clamp(0.86 - 0.66 * ((y - (wy - RYi)) / (2 * RYi)) + 0.06 * (NOISE(x * 0.01, y * 0.02) - 0.5)), dir: tan(cx, wy, RXi, RYi), len: [70, 130], wid: [12, 18], cover: 2.4, noise: 0.015, broken: 0.02, bbox: [cx - RXi, wy - RYi, cx + RXi, wy + RYi], rim: false });
    // sıcak parlama bantları (#FCE9A8): uzak kenar sırtı ve arka iç duvar; önde koyu yansımalı kenar çizgisi
    for (const [rx, ry, yy, wd, al, a0, a1] of [[RX - 10, RY - 5, cy, 5, 0.95, 1.05, 1.95], [RX - 30, RY - 15, cy + 2, 3, 0.75, 1.1, 1.9], [RXi - 12, RYi - 7, wy + 4, 4, 0.8, 1.12, 1.88], [RX - 8, RY - 4, cy + 1, 3.2, 0.55, 0.12, 0.88]]) {
      const n = 26;
      for (let i = 0; i < n; i++) { const a = Math.PI * (a0 + ((a1 - a0) * i) / (n - 1)) + (r() - 0.5) * 0.02; if (r() < 0.1) continue; const x = cx + Math.cos(a) * rx, y = yy + Math.sin(a) * ry; const front = a0 < 1; stroke(S, x, y, Math.atan2(Math.cos(a) * ry, -Math.sin(a) * rx), 24 + r() * 10, wd, front ? G[0] : i % 3 ? G[5] : G[4], { alpha: al }); }
    }
    S.x.save(); S.x.strokeStyle = G[0]; S.x.globalAlpha = 0.7; S.x.lineWidth = 2.4 * k; S.x.beginPath(); S.x.ellipse(cx, cy + 4, RXi + 6, RYi + 4, 0, 0, TAU); S.x.stroke(); S.x.restore();
    // inci boncuk dizisi yalnız uzak yarıda (form tanımlar)
    for (let i = 0; i <= 18; i++) { const a = Math.PI + (i / 18) * Math.PI; const x = cx + Math.cos(a) * (RX - 26), y = cy + Math.sin(a) * (RY - 12); bead(S, x, y, 4.8 + 1.2 * (1 - Math.abs(Math.cos(a)))); }

    // --- meyve yığını (arkadan öne); hepsi çukurun içinde, dökülen / sarkan tek tane yok.
    // Ayrı katmana boyanır (aynı fırça dizisi, sonra metalin üstüne basılır): "ziyafetler" parıltısının maskesi = metal − meyve.
    const mainX = S.x, mainHX = S.hx; const FC = makeCanvas(w, h), FH = makeCanvas(w, h);
    S.x = FC.getContext('2d'); S.hx = FH.getContext('2d');
    vineLeaf(S, 262, 302, 82, -2.4, { seed: 11 });
    vineLeaf(S, 752, 292, 86, -0.7, { seed: 12 });
    vineLeaf(S, 866, 404, 66, 0.15, { seed: 13, dark: true });
    vineLeaf(S, 150, 420, 62, 2.8, { seed: 14, dark: true });
    pomegranate(S, 338, 262, 88, { crownAng: -2.0, seed: 21 });
    pomegranate(S, 664, 248, 94, { crownAng: -1.15, seed: 22 });
    // orta: mor üzüm tepesi (kubbe biçimli yığın; taneler yığının içinde kalır)
    // kubbe biçimli yığın: yükselti halkaları (taban → tepe), önden görünen yüz; arkadan öne çizilir
    const mound = [];
    for (const [phi, off] of [[0.12, 0], [0.5, 0.5], [0.88, 0], [1.25, 0.5], [1.57, 0]]) {
      const rho = Math.cos(phi), z = Math.sin(phi); const n = Math.max(1, Math.round((TAU * rho * 96) / 44));
      for (let i = 0; i < n; i++) { const th = ((i + off) / n) * TAU + (r() - 0.5) * 0.08; const sx = Math.cos(th), sy = Math.sin(th); if (sy < -0.35 && phi < 0.6) continue; mound.push([505 + rho * sx * 120, 300 + rho * sy * 54 - z * 74, rho * sy, phi]); }
    }
    mound.sort((a, b) => a[2] - b[2]);
    S.line([[540, 116], [524, 148], [512, 182]], 7, G[2], { w1: 5, edge: false });
    for (const [x, y, d] of mound) grape(S, x, y, 25 + r() * 3, PAL.violet, { amb: 0.04 + clamp((d + 1) / 2) * 0.2, dim: 1, dark: d < -0.4, hlCol: '#D4C8F0', rimP: d > 0.7 ? 0.25 : 0 });
    // sol: yeşil-altın salkım yığına yaslanıp kenardan taşar (sapı yığında)
    grapeCluster(S, 252, 312, 164, 214, 19, PAL.grapeG, 31, { rot: 0.5, stemLen: 30, stemDx: -10 });
    // sağ ön nar
    pomegranate(S, 768, 386, 76, { crownAng: -0.35, seed: 23 });
    // sidre kümesi kenardan taşar
    loteCluster(S, 812, 432, 60, 0.55, 41);
    // incirler
    fig(S, 300, 466, 40, -1.9, { seed: 51 });
    fig(S, 376, 446, 45, -1.35, { seed: 52 });
    fig(S, 452, 474, 46, -1.75, { seed: 53 });
    // hurmalar: iki düzenli sıra, dolgun parlak (amber → kızıl kahve)
    const rowB = [[580, 432, -0.34], [652, 424, -0.12], [724, 436, 0.12]];
    const rowF = [[604, 472, -0.22], [680, 468, 0.02], [752, 480, 0.22]];
    for (const [x, y, a] of rowB) date(S, x, y, 86, a, PAL.dateA.map((c) => shade(c, -0.05)), { th: 0.2, dim: 0.85 });
    for (const [x, y, a] of rowF) date(S, x, y, 90, a, PAL.dateA, { th: 0.2, dim: 0.92 });
    S.x = mainX; S.hx = mainHX; S.x.drawImage(FC, 0, 0); S.hx.drawImage(FH, 0, 0);
    const M = makeCanvas(w, h), mx = M.getContext('2d'); mx.fillStyle = '#fff'; mx.fill(side); mx.fill(top);
    mx.globalCompositeOperation = 'destination-out'; mx.drawImage(FC, 0, 0);
    return { canvas: S.finish({ emboss: 0.55 }), px: cx, py: cy, k: k / SET, mask: M };
  }

  // ---------------------------------------------------------------- 2) z-akvab: kulpsuz, ağızsız, ayaksız gümüş-billur kadeh (küçük; halıda)
  const AKVAB_K = 4.2; // sprite pikseli / ekran pikseli → ekranda ≈ 65×77
  function paintAkvab() {
    const k = 2.5, w = 275, h = 325; const S = Paint.sprite(w, h, { seed: 7401, k }); const r = S.r;
    const cx = 137, rimY = 50, RX = 102, RY = 40; const baseY = 288, BX = 52, BY = 19;
    const SV = PAL.silver;
    // halıda yumuşak temas gölgesi
    fillP(S, ellipsePath(cx + 6, baseY + 4, BX * 1.5, BY * 1.05), '#0C1620', { alpha: 0.36, height: false });
    // lale biçimli gövde: hafif açık dudak, dolgun karın, yuvarlak taban, alçak halka (sap yok)
    const prof = crPts([[cx - RX, rimY], [cx - RX + 9, rimY + 38], [cx - RX + 7, rimY + 104], [cx - RX + 20, rimY + 176], [cx - BX - 14, baseY - 22], [cx - BX, baseY - 4]], 5);
    const hwAt = (y) => { for (let i = 0; i < prof.length - 1; i++) if (y >= prof[i][1] && y <= prof[i + 1][1]) return cx - lerp(prof[i][0], prof[i + 1][0], (y - prof[i][1]) / (prof[i + 1][1] - prof[i][1] || 1)); return BX; };
    const bodyPts = [...prof];
    for (let i = 0; i <= 16; i++) { const a = Math.PI - (i / 16) * Math.PI; bodyPts.push([cx + Math.cos(a) * BX, baseY - 4 + Math.sin(a) * BY]); }
    for (let i = prof.length - 1; i >= 0; i--) bodyPts.push([2 * cx - prof[i][0], prof[i][1]]);
    for (let i = 0; i <= 16; i++) { const a = (i / 16) * Math.PI; bodyPts.push([cx + Math.cos(a) * RX, rimY - Math.sin(a) * RY]); }
    const body = poly(bodyPts);
    // gövde: çok yarı saydam serin gümüş-billur (arkası görünür)
    fillP(S, body, '#CFD9EE', { alpha: 0.16, h: 132 });
    const inner = ellipsePath(cx, rimY, RX - 6, RY - 4);
    fillP(S, inner, '#B4C2DE', { alpha: 0.4, h: 132 });
    field(S, { bbox: [cx - RX, rimY - RY, cx + RX, rimY + RY], clip: inner, ramp: [SV[1], SV[2], SV[3], SV[4]], shade: (x, y) => clamp(0.25 + 0.65 * ((y - rimY + RY) / (2 * RY))), dir: Math.PI / 2, dirJit: 0.2, len: [10, 18], wid: [3, 5], cover: 2.2, alpha: 0.5 });
    // su: berrak, hafif turkuaz; ortası malzemenin kendi yumuşak ışığıyla açık
    const wY = rimY + 58; const wHW = hwAt(wY) - 7; const wRY = wHW * (RY / RX);
    const wb = []; for (let y = wY; y <= baseY - 8; y += 5) wb.push([cx - hwAt(y) + 7, y]);
    const wPoly = [...wb];
    for (let i = 0; i <= 12; i++) { const a = Math.PI - (i / 12) * Math.PI; wPoly.push([cx + Math.cos(a) * (BX - 9), baseY - 10 + Math.sin(a) * (BY - 5)]); }
    for (let i = wb.length - 1; i >= 0; i--) wPoly.push([2 * cx - wb[i][0], wb[i][1]]);
    const waterBody = poly(wPoly); waterBody.addPath(ellipsePath(cx, wY, wHW, wRY));
    fillP(S, waterBody, '#B6E6E6', { alpha: 0.34, h: 128 });
    field(S, { bbox: [cx - RX, wY - wRY, cx + RX, baseY], clip: waterBody, ramp: ['#7CC6CE', '#A4DEDD', '#CCF2EE', '#EFFFFB'], shade: (x, y) => clamp(0.95 - Math.abs(x - cx + 8) / (RX * 0.85) - (y - wY) / 380), dir: Math.PI / 2, dirJit: 0.25, len: [16, 28], wid: [4, 7], cover: 2, alpha: 0.4 });
    const surf = ellipsePath(cx, wY, wHW, wRY);
    fillP(S, surf, '#D5F5F1', { alpha: 0.6, h: 148 });
    field(S, { bbox: [cx - wHW, wY - wRY, cx + wHW, wY + wRY], clip: surf, ramp: ['#9EDDDA', '#C6EFEA', '#E9FFFA'], shade: (x, y) => clamp(0.45 + (wY - y) / (wRY * 2) + (cx - x) / (wHW * 3)), dir: 0, dirJit: 0.15, len: [14, 24], wid: [3, 5], cover: 2, alpha: 0.7 });
    S.x.save(); S.x.globalAlpha = 0.8; S.x.strokeStyle = '#F4FFFC'; S.x.lineWidth = 2 * k; S.x.beginPath(); S.x.ellipse(cx, wY, wHW, wRY, 0, Math.PI * 0.05, Math.PI * 0.95); S.x.stroke(); S.x.restore();
    // ön cidar: kenarlarda serin mavi gümüş basamaklar (gümüşü gümüş okutan)
    for (let i = 0; i < 2; i++) {
      const sd = i ? 1 : -1;
      for (let y = rimY + 14; y < baseY - 14; y += 10) {
        const hw = hwAt(y); const x = cx + sd * (hw - 6);
        stroke(S, x, y, Math.PI / 2 + sd * 0.08, 13, 6, sd < 0 ? SV[3] : SV[1], { alpha: 0.9 });
        stroke(S, x - sd * 9, y + 4, Math.PI / 2, 10, 3.4, sd < 0 ? SV[4] : SV[2], { alpha: 0.6 });
      }
    }
    // tek inci dikey ışıltı (pembe-nane-lavanta) + yumuşak beyaz vurgu (çizgi değil)
    for (let y = rimY + 24; y < baseY - 40; y += 12) { const hw = hwAt(y); if (r() < 0.15) continue; stroke(S, cx - hw * 0.5 + (r() - 0.5) * 3, y, Math.PI / 2 - 0.05, 12 + r() * 6, 6, y < rimY + 90 ? PAL.nacre[0] : y < rimY + 160 ? PAL.nacre[1] : PAL.nacre[2], { alpha: 0.55 }); stroke(S, cx - hw * 0.5, y, Math.PI / 2, 9, 2.6, '#FFFFFF', { alpha: 0.75 }); }
    // gümüş taban bandı: güçlü, serin mavi basamaklı
    const bandAt = (y0, y1) => {
      const pts = []; const h0 = hwAt(y0) + 2, h1 = hwAt(y1) + 2; const e = RY / RX;
      for (let i = 0; i <= 14; i++) { const a = Math.PI - (i / 14) * Math.PI; pts.push([cx + Math.cos(a) * h0, y0 + Math.sin(a) * h0 * e]); }
      for (let i = 0; i <= 14; i++) { const a = (i / 14) * Math.PI; pts.push([cx + Math.cos(a) * h1, y1 + Math.sin(a) * h1 * e]); }
      const p = poly(pts);
      S.region(p, { ramp: SV, shade: (x) => clamp(0.82 - ((x - cx) / h0) * 0.42 - Math.pow((x - cx) / h0, 2) * 0.4), dir: 0, len: [8, 14], wid: [3, 4.5], cover: 3, bbox: bboxOf(pts), rim: false });
    };
    bandAt(baseY - 50, baseY - 32);
    // kalın billur taban
    const base = ellipsePath(cx, baseY - 6, BX - 2, BY);
    fillP(S, base, '#D6E0F0', { alpha: 0.6, h: 160 });
    field(S, { bbox: [cx - BX, baseY - 6 - BY, cx + BX, baseY + BY], clip: base, ramp: [SV[2], SV[3], SV[4], '#FFFFFF'], shade: (x, y) => clamp(0.8 - Math.hypot((x - cx + 14) / BX, (y - baseY + 10) / BY) * 0.7), dir: 0, len: [10, 18], wid: [3, 5], cover: 2.6, alpha: 0.8 });
    S.x.save(); S.x.globalAlpha = 0.95; S.x.strokeStyle = SV[1]; S.x.lineWidth = 3 * k; S.x.beginPath(); S.x.ellipse(cx, baseY - 2, BX, BY, 0, 0.12, Math.PI - 0.12); S.x.stroke(); S.x.restore();
    // dudak: kalın gümüş bant (opak), alt yüzü serin mavi koyu, üst sırtı açık; üstünde seyrek inci
    S.x.save(); S.x.lineCap = 'round';
    S.x.globalAlpha = 1; S.x.strokeStyle = SV[2]; S.x.lineWidth = 7 * k; S.x.beginPath(); S.x.ellipse(cx, rimY, RX - 3, RY - 1.5, 0, Math.PI, TAU); S.x.stroke();
    S.x.strokeStyle = SV[1]; S.x.lineWidth = 8 * k; S.x.beginPath(); S.x.ellipse(cx, rimY + 2, RX - 3, RY - 1.5, 0, 0.05, Math.PI - 0.05); S.x.stroke();
    S.x.strokeStyle = SV[4]; S.x.lineWidth = 3.6 * k; S.x.beginPath(); S.x.ellipse(cx, rimY - 2, RX - 3, RY - 1.5, 0, 0.1, Math.PI - 0.1); S.x.stroke();
    S.x.strokeStyle = '#FFFFFF'; S.x.globalAlpha = 0.9; S.x.lineWidth = 1.8 * k; S.x.beginPath(); S.x.ellipse(cx, rimY - 3, RX - 3, RY - 1.5, 0, 0.6, 1.8); S.x.stroke();
    S.x.globalAlpha = 0.6; S.x.strokeStyle = PAL.nacre[0]; S.x.lineWidth = 1.5 * k; S.x.beginPath(); S.x.ellipse(cx, rimY + 1, RX - 3, RY - 1, 0, 2.1, 2.8); S.x.stroke();
    S.x.restore();
    S.hx.save(); S.hx.strokeStyle = 'rgb(205,205,205)'; S.hx.lineWidth = 7 * k; S.hx.beginPath(); S.hx.ellipse(cx, rimY, RX - 3, RY - 1.5, 0, 0, TAU); S.hx.stroke(); S.hx.restore();
    for (let i = 1; i < 6; i++) { const a = (i / 6) * Math.PI; bead(S, cx + Math.cos(a) * (RX - 3), rimY + 12 + Math.sin(a) * (RY - 1), 4.4); }
    // parıltı maskesi: yalnız kadehin gövdesi ve dudağı (halıdaki gölge hariç)
    const M = makeCanvas(w, h), mx = M.getContext('2d'); mx.fillStyle = '#fff'; mx.strokeStyle = '#fff'; mx.fill(body);
    mx.lineWidth = 7 * k; mx.beginPath(); mx.ellipse(cx, rimY, RX - 3, RY - 1.5, 0, 0, TAU); mx.stroke();
    return { canvas: S.finish({ emboss: 0.45 }), px: cx, py: baseY + BY - 4, k: AKVAB_K / SET, mask: M };
  }

  // ---------------------------------------------------------------- 3) z-ibrik: ince gümüş ibrik (56:18), lüleli ve kulplu
  const IBRIK_K = 3.33; // ekranda ≈ 102×180
  function paintIbrik() {
    const k = 2.5, w = 340, h = 620; const S = Paint.sprite(w, h, { seed: 7501, k }); const r = S.r;
    const cx = 150; const SV = PAL.silver;
    fillP(S, ellipsePath(cx + 10, 592, 92, 22), '#0C1620', { alpha: 0.36, height: false });
    const prof = [[104, 38], [112, 40], [118, 31], [150, 25], [190, 20], [228, 24], [250, 30], [262, 36], [300, 58], [350, 76], [410, 82], [460, 76], [500, 62], [520, 46], [530, 40], [540, 42], [560, 52], [578, 62]];
    const sp = crPts(prof.map(([y, hw]) => [hw, y]), 5).map(([hw, y]) => [y, hw]);
    const hwAt = (y) => { for (let i = 0; i < sp.length - 1; i++) if (y >= sp[i][0] && y <= sp[i + 1][0]) return lerp(sp[i][1], sp[i + 1][1], (y - sp[i][0]) / (sp[i + 1][0] - sp[i][0] || 1)); return 0; };
    const sil = []; for (const [y, hw] of sp) sil.push([cx - hw, y]);
    for (let i = 0; i <= 14; i++) { const a = Math.PI - (i / 14) * Math.PI; sil.push([cx + Math.cos(a) * 62, 578 + Math.sin(a) * 14]); }
    for (let i = sp.length - 1; i >= 0; i--) sil.push([cx + sp[i][1], sp[i][0]]);
    const body = poly(sil);
    const hdl = crPts([[cx - 24, 150], [cx - 62, 156], [cx - 98, 196], [cx - 106, 262], [cx - 96, 330], [cx - 70, 388], [cx - 60, 420]], 5);
    S.line(hdl, 20, SV[1], { w1: 16, rim: { w: 1.2, alpha: 0.7 }, edge: false });
    S.line(hdl.map(([x, y]) => [x - 2, y - 2]), 11, SV[3], { w1: 8, edge: false });
    S.line(hdl.map(([x, y]) => [x - 3, y - 3]), 2.6, SV[5], { w1: 2, edge: false });
    const spt = crPts([[cx + 58, 404], [cx + 96, 352], [cx + 128, 278], [cx + 150, 196], [cx + 166, 142], [cx + 176, 126]], 5);
    S.line(spt, 40, SV[1], { w1: 13, rim: { w: 1.2, alpha: 0.7 }, edge: false });
    S.line(spt.map(([x, y]) => [x - 4, y - 1]), 22, SV[3], { w1: 7, edge: false });
    S.line(spt.map(([x, y]) => [x - 5, y - 2]), 4, SV[5], { w1: 1.6, edge: false });
    fillP(S, ellipsePath(cx + 176, 126, 7, 4, -0.5), SV[0], { h: 120 });
    arcRim(S, cx, 420, 84, 160, { w: 1.4, span: 1.2, ang: 0.4 });
    S.region(body, {
      ramp: SV, shade: (x, y) => { const hw = hwAt(y) || 1; const u = clamp((x - cx) / hw, -1, 1); return clamp(0.62 - u * 0.32 - u * u * 0.32 + (u > -0.62 && u < -0.32 ? 0.3 : 0)); },
      dir: Math.PI / 2, dirJit: 0.12, len: [20, 40], wid: [6, 10], cover: 3, jitter: 2, noise: 0.04, bbox: [cx - 86, 100, cx + 86, 594], rim: false,
    });
    S.x.save(); S.hx.save(); S.x.clip(body); S.hx.clip(body);
    for (let i = 0; i < 24; i++) { const y = 330 + r() * 150; const hw = hwAt(y); const u = 0.15 + r() * 0.65; stroke(S, cx + u * hw, y, Math.PI / 2 + (r() - 0.5) * 0.2, 16 + r() * 10, 5, r() < 0.6 ? '#5C9C8A' : '#7FB6A2', { alpha: 0.45 }); }
    for (let i = 0; i < 8; i++) { const y = 140 + r() * 380; const hw = hwAt(y); stroke(S, cx + (r() - 0.5) * hw, y, Math.PI / 2, 18, 3, PAL.nacre[i % 4], { alpha: 0.35, height: false }); }
    S.x.restore(); S.hx.restore();
    // altın bantlar (seyrek inci)
    const band = (y0, y1, beads) => {
      const pts = []; const hw0 = hwAt(y0) + 2, hw1 = hwAt(y1) + 2;
      pts.push([cx - hw0, y0]); for (let i = 0; i <= 10; i++) { const a = Math.PI - (i / 10) * Math.PI; pts.push([cx + Math.cos(a) * hw0, y0 + Math.sin(a) * hw0 * 0.18]); }
      for (let i = 0; i <= 10; i++) { const a = (i / 10) * Math.PI; pts.push([cx + Math.cos(a) * hw1, y1 + Math.sin(a) * hw1 * 0.18]); }
      const p = poly(pts);
      S.region(p, { ramp: PAL.gold.slice(1), shade: (x) => clamp(0.72 - ((x - cx) / (hw0 + 1)) * 0.4 - Math.pow((x - cx) / (hw0 + 1), 2) * 0.3), dir: 0, len: [10, 18], wid: [3, 5], cover: 3, bbox: [cx - hw0 - 2, y0 - 2, cx + hw0 + 2, y1 + hw1 * 0.2 + 2], rim: false });
      if (beads) { const ym = (y0 + y1) / 2; const hw = (hw0 + hw1) / 2; for (let i = 1; i < beads; i++) { const a = Math.PI - (i / beads) * Math.PI; bead(S, cx + Math.cos(a) * hw * 0.94, ym + Math.sin(a) * hw * 0.18, 4); } }
    };
    band(104, 116, 4); band(246, 262, 4); band(404, 414, 0); band(520, 534, 0); band(566, 574, 0);
    const lid = new Path2D(); lid.moveTo(cx - 34, 106); lid.quadraticCurveTo(cx - 30, 74, cx, 70); lid.quadraticCurveTo(cx + 30, 74, cx + 34, 106); lid.closePath();
    S.region(lid, { ramp: SV.slice(1), shade: (x) => clamp(0.75 - (x - cx) / 60), dir: -0.3, len: [12, 20], wid: [4, 6], cover: 3, bbox: [cx - 36, 66, cx + 36, 108], rim: false });
    const kn = circ(cx, 58, 15);
    S.region(kn, { ramp: PAL.pearl.slice(1), shade: sph(cx - 5, 52, 18, 0.2), dir: (x, y) => Math.atan2(y - 58, x - cx) + Math.PI / 2, len: [8, 14], wid: [3, 5], cover: 3, bbox: [cx - 16, 42, cx + 16, 74], rim: false });
    stroke(S, cx - 5, 51, -0.7, 6, 3, PAL.nacre[0], { alpha: 0.8 }); stroke(S, cx + 6, 62, 0.8, 6, 2.4, PAL.nacre[1], { alpha: 0.7 });
    for (let y = 280; y < 500; y += 18) { const hw = hwAt(y); stroke(S, cx - hw * 0.46, y, Math.PI / 2 - 0.05, 22, 5, '#FFFFFF', { alpha: 0.8 }); }
    for (let y = 150; y < 240; y += 14) { const hw = hwAt(y); stroke(S, cx - hw * 0.45, y, Math.PI / 2, 14, 3, '#FFFFFF', { alpha: 0.75 }); }
    // parıltı maskesi: gövde, kapak, topuz, kulp ve lüle (halıdaki gölge hariç)
    const M = makeCanvas(w, h), mx = M.getContext('2d'); mx.fillStyle = '#fff'; mx.strokeStyle = '#fff'; mx.lineCap = 'round'; mx.lineJoin = 'round';
    mx.fill(body); mx.fill(lid); mx.fill(kn);
    mx.lineWidth = 18; mx.beginPath(); hdl.forEach(([x, y], i) => (i ? mx.lineTo(x, y) : mx.moveTo(x, y))); mx.stroke();
    for (let i = 0; i < spt.length - 1; i++) { mx.lineWidth = lerp(40, 13, i / (spt.length - 1)); mx.beginPath(); mx.moveTo(...spt[i]); mx.lineTo(...spt[i + 1]); mx.stroke(); }
    return { canvas: S.finish({ emboss: 0.5 }), px: cx, py: 592, k: IBRIK_K / SET, mask: M };
  }

  // ---------------------------------------------------------------- 4) z-hali: perspektifte serili halı (zümrüt + altın, yakut vurgular; figürsüz)
  const HALI = { w: 900, h: 300, yF: 26, yN: 282, nearW: 840 }; // sprite satırları; dünya y = sprite y + 1180
  function paintHali() {
    const FW = 868, FH = 620; const F = Paint.sprite(FW, FH, { seed: 7601, k: 1 });
    const C = { em: '#10694A', em2: '#0B553C', emd: '#073E2D', emB: '#0A3A2E', ruby: '#A3193A', ruby2: '#7A1230', gold: '#DDA636', gold2: '#A9741E', goldL: '#EEC458', fr: '#C4B48E', fr2: '#A99A76' };
    const B = 84;
    // bordür zemini: koyu zümrüt
    F.region(rectPath(0, 0, FW, FH), { ramp: [shade(C.emB, -0.03), C.emB, shade(C.emB, 0.04)], shade: (x, y) => 0.5 + 0.3 * (NOISE(x * 0.02, y * 0.02) - 0.5), noise: 0.2, dir: 0, dirJit: 0.05, len: [40, 80], wid: [22, 32], cover: 2.2, bbox: [0, 0, FW, FH], rim: false });
    const ring = (inset, wdt, col) => { const p = new Path2D(); p.rect(inset, inset, FW - 2 * inset, FH - 2 * inset); p.rect(inset + wdt, inset + wdt, FW - 2 * (inset + wdt), FH - 2 * (inset + wdt)); F.x.save(); F.x.fillStyle = col; F.x.fill(p, 'evenodd'); F.x.restore(); F.hx.save(); F.hx.fillStyle = 'rgb(150,150,150)'; F.hx.fill(p, 'evenodd'); F.hx.restore(); };
    ring(10, 8, C.gold); ring(B - 20, 6, C.ruby); ring(B - 10, 9, C.gold);
    // alan: zümrüt
    const inner = rectPath(B, B, FW - 2 * B, FH - 2 * B);
    F.region(inner, { ramp: [C.emd, C.em2, C.em, shade(C.em, 0.05)], shade: (x, y) => 0.55 + 0.35 * (NOISE(x * 0.008 + 4, y * 0.008) - 0.5), noise: 0.14, dir: 0, dirJit: 0.05, len: [40, 80], wid: [22, 32], cover: 2.4, bbox: [B, B, FW - B, FH - B], rim: false });
    // alan kafesi: ince koyu-altın çaprazlar + düğümlerde küçük sekiz yapraklı altın rozet (eksene hizalı, düşük kontrast)
    F.x.save(); F.hx.save(); F.x.clip(inner); F.hx.clip(inner);
    const sp = 96;
    for (let d = -FH; d < FW + FH; d += sp) for (const sg of [1, -1]) {
      const pts = sg > 0 ? [[d, 0], [d + FH, FH]] : [[d, FH], [d + FH, 0]];
      for (let t = 0; t < 1; t += 0.06) { const x = lerp(pts[0][0], pts[1][0], t), y = lerp(pts[0][1], pts[1][1], t); stroke(F, x, y, Math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]), 40, 5, C.gold2, { alpha: 0.42, dry: 0 }); }
    }
    for (let y = B - sp; y < FH; y += sp / 2) for (let x = B - sp; x < FW; x += sp) {
      const xx = x + ((Math.round((y - B) / (sp / 2)) % 2) ? sp / 2 : 0);
      fillP(F, rosette(xx, y, 17, 8, 0), C.gold2, { h: 165 });
      fillP(F, circ(xx, y, 5), C.ruby, { h: 180 });
    }
    F.x.restore(); F.hx.restore();
    // merkez madalyon: altın yıldız, yakut sekizgen yıldız, zümrüt göbek (fildişi yok)
    const mx = FW / 2, my = FH / 2;
    fillP(F, rosette(mx, my, 196, 12, 0), C.gold2, { h: 150 });
    fillP(F, rosette(mx, my, 174, 12, Math.PI / 12), C.emd, { h: 150 });
    F.region(star8(mx, my, 150, Math.PI / 8, 0.76), { ramp: [C.gold2, C.gold, C.goldL], shade: (x, y) => 0.5 + 0.4 * (NOISE(x * 0.03, y * 0.03) - 0.5), dir: 0, len: [24, 44], wid: [18, 26], cover: 2.4, bbox: [mx - 152, my - 152, mx + 152, my + 152], rim: false });
    fillP(F, star8(mx, my, 104, 0, 0.8), C.ruby, { h: 160 });
    fillP(F, rosette(mx, my, 66, 8, 0), C.gold, { h: 175 });
    fillP(F, circ(mx, my, 22), C.em, { h: 185 });
    for (const [qx, qy] of [[B, B], [FW - B, B], [B, FH - B], [FW - B, FH - B]]) {
      F.x.save(); F.hx.save(); F.x.clip(inner); F.hx.clip(inner);
      fillP(F, star8(qx, qy, 120, Math.PI / 8, 0.76), C.gold, { h: 160 });
      fillP(F, star8(qx, qy, 80, 0, 0.8), C.ruby, { h: 170 });
      fillP(F, circ(qx, qy, 30), C.em2, { h: 180 });
      F.x.restore(); F.hx.restore();
    }
    // bordür motifleri: altın yıldız (yakut göbek) + küçük altın baklava (yakut nokta)
    const motif = (x, y, i) => { if (i % 2) { fillP(F, star8(x, y, 24, Math.PI / 8, 0.72), C.gold, { h: 175 }); fillP(F, circ(x, y, 8), C.ruby, { h: 185 }); } else { fillP(F, lozenge(x, y, 12, 18), C.gold2, { h: 170 }); fillP(F, circ(x, y, 4.5), C.ruby, { h: 180 }); } };
    const mid = (10 + 8 + B - 20) / 2;
    let i = 0; for (let x = mid + 30; x < FW - mid - 10; x += 62, i++) { motif(x, mid, i); motif(x, FH - mid, i + 1); }
    i = 0; for (let y = mid + 62; y < FH - mid - 30; y += 62, i++) { motif(mid, y, i); motif(FW - mid, y, i + 1); }
    field(F, { bbox: [0, 0, FW, FH], ramp: ['#000000', '#FFFFFF'], shade: Paint.cst(0.5), dir: 0, dirJit: 0.02, len: [60, 120], wid: [6, 10], cover: 0.5, alpha: 0.05, height: true });

    // perspektife bük: satır satır (derinlik ∝ 1/(y - ufuk))
    const w = HALI.w, h = HALI.h; const S = Paint.sprite(w, h, { seed: 7602, k: 1 });
    const hz = CAM.hz - 1180; const yF = HALI.yF, yN = HALI.yN; const wAt = (y) => (HALI.nearW * (y - hz)) / (yN - hz);
    const dF = 1 / (yF - hz), dN = 1 / (yN - hz);
    const trap = poly([[w / 2 - wAt(yF) / 2, yF], [w / 2 + wAt(yF) / 2, yF], [w / 2 + wAt(yN) / 2, yN], [w / 2 - wAt(yN) / 2, yN]]);
    S.rim(trap, { w: 2.0, alpha: 0.75 });
    for (let y = yF; y < yN; y++) {
      const v0 = (1 / (y - hz) - dF) / (dN - dF), v1 = (1 / (y + 1 - hz) - dF) / (dN - dF);
      const ww = wAt(y + 0.5), x0 = w / 2 - ww / 2; const sy = v0 * FH, sh = Math.max(0.6, (v1 - v0) * FH);
      S.x.drawImage(F.c, 0, sy, FW, sh, x0, y, ww, 1.4);
      S.hx.drawImage(F.hc, 0, sy, FW, sh, x0, y, ww, 1.4);
    }
    // uzayan gölgenin serin lekeleri (yalnız gölge)
    dapple(S, [0, yF, w, yN], { n: 16, r: [70, 150], flat: 0.32, alpha: 0.2 });
    // saçaklar
    for (const [yy, len, n] of [[yN, 12, 70], [yF, 5, 46]]) {
      const ww = wAt(yy);
      for (let j = 0; j < n; j++) { const x = w / 2 - ww / 2 + ((j + 0.5) / n) * ww; const dx = (x - w / 2) * 0.03; stroke(S, x + dx * 0.5, yy + (yy === yN ? len / 2 : -len / 2), Math.PI / 2 + dx * 0.01, len, yy === yN ? 3.4 : 2.2, j % 2 ? C.fr : C.fr2, { dry: 0.5 }); }
    }
    return { canvas: S.finish({ emboss: 0.5 }), px: w / 2, py: 150, k: 1 / SET };
  }

  // ---------------------------------------------------------------- 5) z-taht-sol / z-taht-sag: altın örgülü, yükseltilmiş, karşılıklı tahtlar
  const TH = { L: 1.14, D: 0.6, t: 0.075, leg: 0.21, seat: 0.43, mat: 0.08, arm: 0.63, back: 0.98, al: 0.5 };
  function throneProj() { // sol taht (sağa, merkeze bakar); taban orta-alt → (215, 1180)
    const al = TH.al; const ax = Math.sin(al), az = Math.cos(al), bx = Math.cos(al), bz = -Math.sin(al);
    const Z0 = CAM.f / (1180 - CAM.hz) - TH.D * bz; let X0 = -0.9;
    const mk = (X) => (u, v, y) => proj(X + u * ax + v * bx, y, Z0 + u * az + v * bz);
    for (let it = 0; it < 10; it++) {
      const P = mk(X0); const pts = [];
      for (const u of [0, TH.L]) for (const v of [0, TH.D]) for (const y of [0, TH.back + 0.06]) pts.push(P(u, v, y));
      const bb = bboxOf(pts, 0); X0 += ((215 - (bb[0] + bb[2]) / 2) * (Z0 + TH.L * az * 0.5)) / CAM.f;
    }
    return mk(X0);
  }
  function weave(S, q, path, nS, nT, cols, wmul = 0.34) {
    S.x.save(); S.hx.save(); S.x.clip(path); S.hx.clip(path);
    for (let i = 0; i < nS; i++) for (let j = 0; j < nT; j++) {
      const a = bil(q, i / nS, j / nT), b = bil(q, (i + 1) / nS, (j + 1) / nT), c = bil(q, (i + 1) / nS, j / nT), d = bil(q, i / nS, (j + 1) / nT);
      const seg = (p1, p2, col, wd, al) => { const L = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]); stroke(S, (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, Math.atan2(p2[1] - p1[1], p2[0] - p1[0]), (L * 1.08) / S.k, wd, col, { dry: 0, alpha: al }); };
      const cw = Math.min(Math.hypot(c[0] - a[0], c[1] - a[1]), Math.hypot(d[0] - a[0], d[1] - a[1])) / S.k; const wd = clamp(cw * wmul, 1.4, 6);
      if ((i + j) % 2 === 0) { seg(d, c, cols[0], wd, 0.9); seg(a, b, cols[1], wd, 0.95); } else { seg(a, b, cols[0], wd, 0.9); seg(d, c, cols[1], wd, 0.95); }
    }
    S.x.restore(); S.hx.restore();
  }
  function face(S, q, o) {
    const path = poly(q); const ang = Math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]);
    S.region(path, { ramp: o.ramp, shade: o.shade || Paint.cst(o.v ?? 0.5), dir: o.dir ?? ang, dirJit: 0.12, len: o.len ?? [14, 26], wid: o.wid ?? [6, 10], cover: o.cover ?? 2.6, jitter: 0, noise: o.noise ?? 0.07, broken: 0.05, bbox: bboxOf(q), rim: o.rim ?? false });
    return path;
  }
  // yumuşak yastık: dörtgen köşelerinden şişkin kapalı eğri
  function pillowPath(q, puff = 0.08, pinch = 0.1) {
    const c = [(q[0][0] + q[1][0] + q[2][0] + q[3][0]) / 4, (q[0][1] + q[1][1] + q[2][1] + q[3][1]) / 4];
    const pts = [];
    for (let i = 0; i < 4; i++) {
      const a = q[i], b = q[(i + 1) % 4];
      pts.push(lerp2(a, c, pinch));
      const m = lerp2(a, b, 0.5); pts.push([m[0] + (m[0] - c[0]) * puff, m[1] + (m[1] - c[1]) * puff]);
    }
    return smoothPath(pts, true, 0.55);
  }
  // brokar: yastık yüzeyine hizalı küçük baklavalar ve noktalar (çapraz / haç yok)
  function brocade(S, q, path, col, n, m) {
    S.x.save(); S.hx.save(); S.x.clip(path); S.hx.clip(path);
    const us = [(q[1][0] - q[0][0]) / n, (q[1][1] - q[0][1]) / n], vs = [(q[3][0] - q[0][0]) / m, (q[3][1] - q[0][1]) / m];
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
      const p = bil(q, (i + 0.5 + (j % 2) * 0.5) / n, (j + 0.5) / m);
      if ((i + j) % 2 === 0) {
        const a = 0.16, b = 0.26; const lz = poly([[p[0] - vs[0] * b, p[1] - vs[1] * b], [p[0] + us[0] * a, p[1] + us[1] * a], [p[0] + vs[0] * b, p[1] + vs[1] * b], [p[0] - us[0] * a, p[1] - us[1] * a]]);
        fillP(S, lz, col, { h: 170, alpha: 0.9 });
      } else fillP(S, circ(p[0], p[1], Math.max(1.6 * S.k, Math.hypot(us[0], us[1]) * 0.07)), col, { h: 170, alpha: 0.85 });
    }
    S.x.restore(); S.hx.restore();
  }
  function paintTaht(side, seed) {
    const k = 1.5; const P0 = throneProj(); const cxW = side > 0 ? 865 : 215;
    const Wp = side > 0 ? (u, v, y) => { const p = P0(u, v, y); return [1080 - p[0], p[1]]; } : P0;
    const all = []; for (const u of [0, TH.L]) for (const v of [0, TH.D]) for (const y of [0, TH.back + 0.1]) all.push(Wp(u, v, y));
    const bb = bboxOf(all, 26); const ox = bb[0], oy = bb[1];
    const w = Math.ceil((bb[2] - bb[0]) * k), h = Math.ceil((1180 + 18 - oy) * k);
    const S = Paint.sprite(w, h, { seed, k }); const r = S.r;
    const Q = (u, v, y) => { const p = Wp(u, v, y); return [(p[0] - ox) * k, (p[1] - oy) * k]; };
    const { L, D, t, leg, seat, mat, arm, back } = TH; const sm = seat + mat;
    const G = PAL.gold, GC = PAL.goldC; const wcF = [G[1], G[4]], wcS = [GC[1], GC[4]];
    const ytop = (u) => back + 0.06 * Math.sin((Math.PI * u) / L);
    const pxu = (u, v, y) => { const a = Q(u, v, y), b = Q(u + 0.01, v, y); return Math.hypot(b[0] - a[0], b[1] - a[1]) * 100; }; // birim başına sprite px
    const pearl = (p, rr) => bead(S, p[0], p[1], rr);
    // çerçeveli, örgülü pano: dış çerçeve dolgu + iç örgü + kenar pervazı + seyrek inci düğme
    const panel = (q, o) => {
      const path = poly(q); const ang = Math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]);
      S.region(path, { ramp: o.ramp, shade: Paint.cst(o.v), dir: ang, dirJit: 0.1, len: [14, 26], wid: [5, 9], cover: 2.6, noise: 0.08, bbox: bboxOf(q), rim: o.rim ?? false });
      const fs = o.frame ?? 0.12, ft = o.frameT ?? 0.18; const iq = [bil(q, fs, ft), bil(q, 1 - fs, ft), bil(q, 1 - fs, 1 - ft), bil(q, fs, 1 - ft)];
      const ip = poly(iq);
      fillP(S, ip, shade(o.ramp[1], -0.08), { h: 115 });
      const sl = Math.hypot(iq[1][0] - iq[0][0], iq[1][1] - iq[0][1]) / k, tl = Math.hypot(iq[3][0] - iq[0][0], iq[3][1] - iq[0][1]) / k;
      const nS = Math.max(2, Math.round(sl / 9)), nT = Math.max(2, Math.round(tl / 9));
      weave(S, iq, ip, nS, nT, o.wc, 0.36);
      // örgüye kakılmış seyrek yakut ve inci (mevdûne)
      for (let i = 2; i < nS - 1; i += 5) for (let j = 2; j < nT - 1; j += 5) { const p = bil(iq, i / nS, j / nT); const ruby = (i + j) % 2 === 0; fillP(S, circ(p[0], p[1], 1.9 * k), ruby ? PAL.ruby[3] : PAL.pearl[4], { h: 190 }); fillP(S, circ(p[0] - 0.5 * k, p[1] - 0.6 * k, 0.8 * k), ruby ? PAL.ruby[5] : '#FFFFFF', { height: false }); }
      S.x.save(); S.x.strokeStyle = o.ramp[o.ramp.length - 1]; S.x.globalAlpha = 0.85; S.x.lineWidth = 1.6 * k; S.x.stroke(ip); S.x.restore();
      if (o.studs) { const n = o.studs; for (let i = 0; i <= n; i++) { pearl(bil(q, lerp(fs * 0.5, 1 - fs * 0.5, i / n), ft * 0.5), 2.4 * k); } }
      return path;
    };
    // yükseltilmiş tahtın altındaki serin gölge (zeminde)
    fillP(S, pillowPath([Q(-0.03, -0.03, 0), Q(L + 0.03, -0.03, 0), Q(L + 0.03, D + 0.05, 0), Q(-0.03, D + 0.05, 0)], 0.04, 0.04), '#1F1D38', { alpha: 0.42, height: false });
    fillP(S, poly([Q(0.04, 0.04, 0), Q(L - 0.04, 0.04, 0), Q(L - 0.04, D - 0.04, 0), Q(0.04, D - 0.04, 0)]), '#17152C', { alpha: 0.35, height: false });
    // tornalı yüksek ayaklar
    for (const [u, v] of [[0.06, 0.06], [L - 0.06, D - 0.06], [0.06, D - 0.06], [L - 0.06, 0.06]]) {
      const a = Q(u, v, 0.005), b = Q(u, v, leg); const ww = pxu(u, v, leg / 2) * 0.05;
      const pts = crPts([a, lerp2(a, b, 0.45), b], 4);
      limb(S, pts, ww * 0.7, ww * 1.05, { rim: { w: 0.9, alpha: 0.7 }, top: false });
      for (const f of [0.35, 0.7]) { const m = lerp2(a, b, f); fillP(S, ellipsePath(m[0], m[1], ww * 0.75, ww * 0.25), G[4], { h: 190 }); }
      fillP(S, ellipsePath(a[0], a[1], ww * 0.55, ww * 0.2), G[2], { h: 170 });
    }
    // arkalık: iç yüz (kemerli taç), üst yüz, yakın uç yüzü
    const N = 16;
    const bin = []; for (let i = 0; i <= N; i++) { const u = t + ((L - 2 * t) * i) / N; bin.push(Q(u, t, seat)); } for (let i = N; i >= 0; i--) { const u = t + ((L - 2 * t) * i) / N; bin.push(Q(u, t, ytop(u))); }
    const bpath = poly(bin);
    const ua = Math.atan2(Q(L, t, seat)[1] - Q(0, t, seat)[1], Q(L, t, seat)[0] - Q(0, t, seat)[0]);
    S.region(bpath, { ramp: GC.slice(0, 5), shade: Paint.cst(0.42), dir: ua, len: [16, 28], wid: [6, 10], cover: 2.6, bbox: bboxOf(bin), rim: { w: 1.2, alpha: 0.75 } });
    const biq = [Q(t + 0.06, t, seat + 0.02), Q(L - t - 0.06, t, seat + 0.02), Q(L - t - 0.06, t, back - 0.06), Q(t + 0.06, t, back - 0.06)];
    fillP(S, poly(biq), shade(GC[1], -0.06), { h: 115 });
    weave(S, biq, poly(biq), 13, 7, wcS, 0.36);
    S.x.save(); S.x.strokeStyle = GC[4]; S.x.globalAlpha = 0.8; S.x.lineWidth = 1.5 * k; S.x.stroke(poly(biq)); S.x.restore();
    // taç rayı (altın; seyrek inci)
    const crest = []; for (let i = 0; i <= N; i++) { const u = (L * i) / N; crest.push(Q(u, t * 0.6, ytop(u) - 0.005)); }
    limb(S, crest, pxu(L / 2, t, back) * 0.05, pxu(L / 2, t, back) * 0.05);
    const btop = []; for (let i = 0; i <= N; i++) { const u = (L * i) / N; btop.push(Q(u, 0, ytop(u) + 0.014)); } for (let i = N; i >= 0; i--) { const u = (L * i) / N; btop.push(Q(u, t, ytop(u) + 0.01)); }
    S.region(poly(btop), { ramp: G.slice(2), shade: Paint.cst(0.62), dir: ua, len: [16, 30], wid: [4, 7], cover: 2.6, bbox: bboxOf(btop), rim: false });
    for (const u of [L * 0.18, L * 0.5, L * 0.82]) pearl(Q(u, t * 0.5, ytop(u) + 0.016), 3.4 * k);
    // uzak kolçak
    panel([Q(L - t, D, seat), Q(L - t, 0, seat), Q(L - t, 0, arm), Q(L - t, D, arm)], { ramp: GC.slice(0, 5), v: 0.42, wc: wcS, frame: 0.1, frameT: 0.16, rim: { w: 1.0, alpha: 0.7 } });
    face(S, [Q(L - t, 0, arm), Q(L, 0, arm), Q(L, D, arm), Q(L - t, D, arm)], { ramp: G.slice(2), v: 0.62 });
    // gövde ön yüzü: çerçeveli örgü pano, ortada yakut
    const fq = [Q(0, D, leg), Q(L, D, leg), Q(L, D, seat), Q(0, D, seat)];
    panel(fq, { ramp: G.slice(0, 5), v: 0.5, wc: wcF, frame: 0.06, frameT: 0.22, studs: 4, rim: { w: 1.4, alpha: 0.8 } });
    { const p = bil(fq, 0.5, 0.5); fillP(S, circ(p[0], p[1], 6.4 * k), G[4], { h: 190 }); fillP(S, circ(p[0], p[1], 4.4 * k), PAL.ruby[2], { h: 200 }); fillP(S, circ(p[0] - 1.4 * k, p[1] - 1.5 * k, 1.6 * k), PAL.ruby[5], { height: false }); }
    face(S, [Q(L - t, D, leg), Q(L, D, leg), Q(L, D, arm), Q(L - t, D, arm)], { ramp: G.slice(1, 5), v: 0.55 });
    // ipek şilte (sündüs): üst ve ön yüz, altın şerit ve püsküller
    const mt = [Q(t, t, sm), Q(L - t, t, sm), Q(L - t, D + 0.01, sm), Q(t, D + 0.01, sm)];
    const ma = Math.atan2(mt[1][1] - mt[0][1], mt[1][0] - mt[0][0]);
    S.region(pillowPath(mt, 0.02, 0.02), { ramp: PAL.silk.slice(1), shade: (x, y) => clamp(0.48 + 0.12 * Math.sin((x * 0.05) / k + (y * 0.02) / k) + 0.22 * ((y - mt[0][1]) / (mt[3][1] - mt[0][1] + 1))), dir: ma, dirJit: 0.08, len: [26, 50], wid: [7, 11], cover: 2.8, bbox: bboxOf(mt, 8), rim: { w: 1.2, alpha: 0.75 } });
    const mf = [Q(t, D + 0.012, seat), Q(L - t, D + 0.012, seat), Q(L - t, D + 0.012, sm), Q(t, D + 0.012, sm)];
    S.region(pillowPath(mf, 0.03, 0.03), { ramp: PAL.silk.slice(0, 5), shade: Paint.cst(0.5), dir: ma, dirJit: 0.06, len: [26, 50], wid: [5, 8], cover: 2.8, bbox: bboxOf(mf, 6), rim: false, noise: 0.25 });
    S.line([Q(t, D + 0.014, sm), Q(L - t, D + 0.014, sm)], 3.2 * k, G[4], { edge: false });
    for (let i = 0; i <= 22; i++) { const u = t + ((L - 2 * t) * i) / 22; const p = Q(u, D + 0.016, seat - 0.004); stroke(S, p[0], p[1] + 5 * k, Math.PI / 2, 9, 2.4, i % 2 ? G[4] : G[3], { dry: 0.6 }); }
    for (let i = 0; i < 10; i++) { const p = bil(mt, 0.08 + r() * 0.75, 0.25 + r() * 0.6); stroke(S, p[0], p[1], ma, 30 + r() * 30, 3.5, PAL.silk[5], { alpha: 0.6 }); }
    // dizili yastıklar (nemârik)
    const nP = 4; const pw = (L - 2 * t - 0.04) / nP;
    const pals = [[PAL.silk.slice(1, 6), G[4]], [PAL.ruby.slice(0, 5), G[4]], [['#9C8A66', '#BFAE86', '#DACCA6', '#EEE3C6', '#FBF4E2'], G[2]], [PAL.silk.slice(1, 6), G[4]]];
    for (let i = nP - 1; i >= 0; i--) {
      const u0 = t + 0.02 + i * pw + 0.012, u1 = u0 + pw - 0.024; const lean = (r() - 0.5) * 0.02;
      const pq = [Q(u0 + lean, t + 0.04, sm + 0.31), Q(u1 + lean, t + 0.04, sm + 0.31), Q(u1, t + 0.17, sm), Q(u0, t + 0.17, sm)];
      const pp = pillowPath(pq, 0.13, 0.07);
      const c = [(pq[0][0] + pq[2][0]) / 2, (pq[0][1] + pq[2][1]) / 2]; const R = Math.hypot(pq[2][0] - pq[0][0], pq[2][1] - pq[0][1]) * 0.55;
      const [pr, dot] = pals[(i + (side > 0 ? 1 : 0)) % pals.length];
      S.region(pp, { ramp: pr, shade: sph(c[0] - R * 0.25, c[1] - R * 0.3, R * 1.1, 0.12), dir: (x, y) => Math.atan2(y - c[1], x - c[0]) + Math.PI / 2 + (r() - 0.5) * 0.4, len: [12, 22], wid: [6, 9], cover: 2.8, bbox: bboxOf(pq, 12), rim: { w: 1.1, alpha: 0.7 } });
      brocade(S, pq, pp, dot, 3, 4);
      S.x.save(); S.x.clip(pp); S.x.strokeStyle = dot; S.x.globalAlpha = 0.55; S.x.lineWidth = 1.6 * k; S.x.stroke(pillowPath(pq.map((q) => lerp2(q, c, 0.1)), 0.13, 0.07)); S.x.restore();
      for (const cq of [pq[0], pq[1]]) stroke(S, cq[0], cq[1] + 3 * k, Math.PI / 2 + (r() - 0.5) * 0.3, 10, 3.2, G[4]);
    }
    // yakın kolçak
    face(S, [Q(0, 0, arm), Q(0, t, arm), Q(0, t, ytop(0)), Q(0, 0, ytop(0))], { ramp: GC.slice(1, 5), v: 0.5, rim: { w: 1.0, alpha: 0.7 } });
    const eq = [Q(0, D, leg), Q(0, 0, leg), Q(0, 0, arm), Q(0, D, arm)];
    panel(eq, { ramp: G.slice(0, 5), v: 0.44, wc: wcF, frame: 0.1, frameT: 0.1, studs: 3, rim: { w: 1.4, alpha: 0.8 } });
    { const p = bil(eq, 0.5, 0.5); fillP(S, star8(p[0], p[1], 7.2 * k, Math.PI / 8, 0.78), G[3], { h: 190 }); fillP(S, circ(p[0], p[1], 4 * k), PAL.ruby[2], { h: 200 }); fillP(S, circ(p[0] - 1.2 * k, p[1] - 1.3 * k, 1.5 * k), PAL.ruby[5], { height: false }); }
    face(S, [Q(0, D, leg), Q(t, D, leg), Q(t, D, arm), Q(0, D, arm)], { ramp: G.slice(1, 5), v: 0.6 });
    face(S, [Q(0, 0, arm), Q(t, 0, arm), Q(t, D, arm), Q(0, D, arm)], { ramp: G.slice(2), v: 0.66, rim: { w: 1.0, alpha: 0.7 } });
    limb(S, crPts([Q(t * 0.5, D + 0.01, arm + 0.012), Q(t * 0.5, D * 0.5, arm + 0.016), Q(t * 0.5, -0.005, arm + 0.012)], 5), pxu(0, D / 2, arm) * 0.045, pxu(0, D / 2, arm) * 0.04, { rim: { w: 0.9, alpha: 0.7 } });
    for (const pt of [Q(0, D, arm + 0.012), Q(L, D, arm + 0.012)]) pearl(pt, 4 * k);
    // tacın uzayan serin gölgesi: şilte, yastık ve arkalıkta yumuşak lekeler (ışık lekesi yok)
    return { canvas: S.finish({ emboss: 0.5 }), px: (cxW - ox) * k, py: (1180 - oy) * k, k: k / SET };
  }

  // ---------------------------------------------------------------- 6) z-platform: köşkün önündeki doğal çimen zemin (döşeme / kiriş / direk / iskele YOK)
  // Tahtlar, yolluklar ve halı yer seviyesindeki çimene serili. Arka bahçeden gelen dere YÜZEYDE akar: tahtların arasından iner,
  // sağ tahtın ön ayaklarının yanından kıvrılır, halının sağından geçerek öndeki ırmağa çimenin üstünde katılır (oyuksuz, setsiz).
  // Irmak sağdan sola akar; kıyıları yumuşak, düzensiz, zeminle aynı seviyede: çimen saçağı, inci çakıl, çiçek.
  const PLAT = { top: 896, y: 1260, bottom: 2040, notch: [[-12, 80], [1000, 1092]], notchY: 1163 };
  const lawnTop = (wx) => 917 + 6 * Math.sin(wx * 0.023 + 0.4) + 4 * Math.sin(wx * 0.061 + 1.9) + 6 * (NOISE(wx * 0.02, 3.3) - 0.5);
  const farBank = (wx) => 1570 - 24 * smooth(clamp((wx - 540) / 260)) + 8 * Math.sin(wx * 0.012 + 1.1) + 6 * Math.sin(wx * 0.033 + 2.6) + 8 * (NOISE(wx * 0.011, 8.2) - 0.5); // sağda derenin ağzına doğru yumuşakça açılır
  const bankTop = (wx) => { const l = clamp((250 - wx) / 360), rr = clamp((wx - 840) / 360); return 1846 - 80 * Math.pow(l, 1.3) - 70 * Math.pow(rr, 1.2) + 9 * Math.sin(wx * 0.021 + 0.7) + 5 * Math.sin(wx * 0.047 + 2.0) + 8 * (NOISE(wx * 0.008, 6.1) - 0.5); };
  // dere orta çizgisi: uzak kısım (arka bahçe) dünya koordinatında, yakın kısım zemin düzleminde (X, Z) —
  // sağ yolluğun ön kenarı ile halının sağ arka köşesi (X ≈ 0.60, Z ≈ 2.72) arasındaki boğazdan geçer; iki yanda da
  // en az ≈16 px çimen kalır (su halıya / yolluğa hiç değmez; geom() ile piksel sınaması yapıldı)
  const BROOK_G = [[0.17, 9.5], [0.13, 6.6], [0.13, 4.9], [0.17, 3.95], [0.39, 3.32], [0.668, 2.934], [0.82, 2.5], [0.84, 2.16], [0.82, 1.9], [0.765, 1.7], [0.64, 1.555], [0.48, 1.445], [0.34, 1.37], [0.2, 1.31]];
  const BROOK_W = [[452, 762], [457, 771], [474, 784], [503, 800], [532, 818], [551, 845], ...BROOK_G.map(([X, Z]) => gP(X, Z))];
  const brookHW = (Z) => lerp(0.072, 0.047, clamp((Z - 2) / 6)) + 0.04 * smooth(clamp((1.6 - Z) / 0.24)); // ağızda hafifçe genişler
  // su tonları (koyu teal → köpük), dere ve ırmakta ortak
  const WR = ['#2A666A', '#367D84', '#46939E', '#5FABB5', '#82C2C6', '#ABD9D4', '#D6F1EA'];
  const brookV = (u, wy) => clamp(0.66 - 0.5 * Math.pow(u, 1.6) + 0.14 * clamp((1320 - wy) / 420));
  let BROOK = null;
  function brookGeom() {
    if (BROOK) return BROOK;
    const c = crPts(BROOK_W, 4); const g = c.map(([x, y]) => w2g(x, y));
    const L = [], R = [], ang = [], hw = [];
    for (let i = 0; i < c.length; i++) {
      const a = g[Math.max(0, i - 1)], b = g[Math.min(g.length - 1, i + 1)];
      let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
      const h = brookHW(g[i][1]);
      const side = (sg, s) => {
        const wob = 1 + 0.16 * (NOISE(i * 0.07 + s, s) - 0.5) + 0.05 * Math.sin(i * 0.23 + s);
        const p = gP(g[i][0] - tz * h * wob * sg, g[i][1] + tx * h * wob * sg);
        let dx = p[0] - c[i][0], dy = p[1] - c[i][1]; const d = Math.hypot(dx, dy) || 1; const mn = (1.0 + (c[i][1] - CAM.hz) * 0.039) * wob;
        if (d < mn) { dx *= mn / d; dy *= mn / d; }
        return [c[i][0] + dx, c[i][1] + dy];
      };
      L.push(side(1, 1.7)); R.push(side(-1, 5.3));
      const p0 = c[Math.max(0, i - 1)], p1 = c[Math.min(c.length - 1, i + 1)];
      ang.push(Math.atan2(p1[1] - p0[1], p1[0] - p0[0]));
      hw.push(Math.hypot(L[i][0] - R[i][0], L[i][1] - R[i][1]) / 2);
    }
    return (BROOK = { c, L, R, ang, hw });
  }
  const signedArea = (pts) => { let a = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; a += p[0] * q[1] - q[0] * p[1]; } return a / 2; };
  const polyO = (pts) => poly(signedArea(pts) < 0 ? pts.slice().reverse() : pts); // hep aynı dönüş yönü (nonzero birleşim)
  function riverPts(ox = 0, oy = 0) { // üst: uzak kıyı (soldan sağa), alt: yakın kıyı (sağdan sola)
    const pts = []; for (let x = -130; x <= 1210; x += 10) pts.push([x + ox, farBank(x) + oy]);
    for (let x = 1210; x >= -130; x -= 10) pts.push([x + ox, bankTop(x) + 4 + oy]);
    return pts;
  }
  function brookPts(yMin, ox = 0, oy = 0) {
    const B = brookGeom(); const idx = []; for (let i = 0; i < B.c.length; i++) if (B.c[i][1] >= yMin) idx.push(i);
    return [...idx.map((i) => B.L[i]), ...idx.slice().reverse().map((i) => B.R[i])].map(([x, y]) => [x + ox, y + oy]);
  }
  // su yolu (dünya): öndeki ırmak + zemin katmanında görünen dere (çimen kenarından ağza kadar); ikisi de yüzeyde
  function streamPath() {
    const p = new Path2D(); p.addPath(polyO(riverPts())); p.addPath(polyO(brookPts(lawnTop(560) - 2))); return p;
  }
  // inci (az yakut) çakıl: basamaklı, yumuşak inci buğulu
  function pebble(S, x, y, rr, kind = 'p', tint = null, tt = 0) {
    const r = S.r;
    const pal0 = kind === 'r' ? ['#6A1A30', '#8F2A44', '#B6475C', '#D9808A'] : kind === 'g' ? ['#8E7032', '#B4944A', '#D2B970', '#E9DAA4'] : r() < 0.5 ? ['#8F92AC', '#B9BBD0', '#DDDEE8', '#F8F8FB'] : ['#A49CA8', '#C9C1C9', '#E8E1E3', '#FCF8F5'];
    const pal = tint ? pal0.map((c) => mix(c, tint, tt)) : pal0;
    const rot = (r() - 0.5) * 0.5, ry = rr * (0.56 + r() * 0.12);
    if (!tint) fillP(S, ellipsePath(x + rr * 0.1, y + ry * 0.6, rr * 1.05, ry * 0.5, rot), '#15302A', { alpha: 0.38, height: false });
    const ep = ellipsePath(x, y, rr, ry, rot);
    fillP(S, ep, pal[1], { h: 158 });
    S.x.save(); S.hx.save(); S.x.clip(ep); S.hx.clip(ep);
    stroke(S, x + rr * 0.15, y + ry * 0.45, rot, rr * 1.5, Math.max(1.4, ry * 0.7), pal[0], { alpha: 0.62 });
    stroke(S, x - rr * 0.1, y - ry * 0.18, rot, rr * 1.25, Math.max(1.4, ry * 0.7), pal[2], { alpha: 0.9 });
    stroke(S, x - rr * 0.28, y - ry * 0.38, rot - 0.2, rr * 0.6, Math.max(1.1, ry * 0.34), pal[3], { alpha: 0.9 });
    S.x.restore(); S.hx.restore();
  }
  // küçük çiçek kümesi (gül, beyaz, yakut-pembe), dikensiz; s ölçek
  function flowers(S, x, y, s, seed) {
    const R = rng(seed);
    for (let i = 0; i < 5; i++) { const a = -Math.PI * (0.1 + R() * 0.8); leaf(S, x + Math.cos(a) * 7 * s, y + 2 * s + Math.sin(a) * 4 * s, a + (R() - 0.5) * 0.6, 11 * s, 5 * s, PAL.leaf[1 + Math.floor(R() * 3)], { height: false }); }
    const n = 2 + Math.floor(R() * 3);
    for (let i = 0; i < n; i++) {
      const fx = x + (R() - 0.5) * 16 * s, fy = y - R() * 6 * s; const rr = (2.6 + R() * 1.8) * s; const t = R();
      const pal = t < 0.45 ? PAL.rose.slice(1) : t < 0.75 ? ['#E9DDE4', '#F5ECF0', '#FFFFFF', '#FFFFFF', '#FFF8F0', '#FFFFFF'] : ['#7A1230', '#A3193A', '#CC304A', '#E85E6E', '#FAA3A4', '#FFD0D0'];
      fillP(S, circ(fx, fy, rr), pal[1], { h: 172 });
      stroke(S, fx - rr * 0.2, fy - rr * 0.2, R() * 3, rr * 1.2, rr * 0.75, pal[2]);
      stroke(S, fx + rr * 0.18, fy + rr * 0.15, R() * 3, rr * 0.8, rr * 0.45, pal[0], { alpha: 0.65 });
      fillP(S, circ(fx - rr * 0.05, fy - rr * 0.05, rr * 0.28), t < 0.75 && t >= 0.45 ? '#E8C25A' : pal[3], { height: false, alpha: 0.9 });
    }
  }
  // gül çalısı (lob kenarları açık, kaynaksız) + güller
  function roseBush(S, cx, cy, rx, ry, seed, dens = 300) {
    const R = rng(seed);
    fillP(S, ellipsePath(cx + rx * 0.05, cy + ry * 0.8, rx * 1.05, ry * 0.32), '#102A22', { alpha: 0.4, height: false });
    // loblu, hacimli çalı: koyu iç, açık lob kenarları, kenarda yaprak uçları (kaynaksız ortam)
    { const pts = blobPts(cx, cy, rx * 0.92, ry * 0.85, 20, 0.1, seed); S.region(smoothPath(pts), { ramp: ['#0F3428', '#154334', '#1C513D'], shade: (x, y) => clamp(0.4 + 0.3 * (NOISE(x * 0.03, y * 0.03) - 0.5)), dir: 0.4, dirJit: 1.2, len: [10, 18], wid: [6, 9], cover: 2.2, bbox: bboxOf(pts), rim: false }); }
    crown(S, cx, cy, rx, ry, ['#113A2C', '#184B37', '#225D43', '#2F7050', '#45875D', '#64A06A'], seed, { n: Math.max(10, Math.round(rx / 6.5)), edge: '#7DB574', leafK: 0.7 });
    const n = Math.round((rx * ry) / dens);
    for (let i = 0; i < n; i++) {
      const a = R() * TAU, u = Math.sqrt(R()); const x = cx + Math.cos(a) * u * rx * 0.8, y = cy + Math.sin(a) * u * ry * 0.7 - ry * 0.1; const rr = 4 + R() * 3.5; const t = R();
      const pal = t < 0.45 ? PAL.rose : t < 0.75 ? ['#6E0F2C', '#981A3A', '#C02C48', '#DC5466', '#EE8590'] : ['#B9A1AE', '#D6C0CA', '#EADCE2', '#F7EEF1', '#FFFFFF'];
      fillP(S, circ(x, y, rr), pal[2], { h: 170 }); stroke(S, x - rr * 0.2, y - rr * 0.25, R() * 3, rr * 1.1, rr * 0.7, pal[3]); stroke(S, x + rr * 0.15, y + rr * 0.15, R() * 3, rr * 0.7, rr * 0.4, pal[1], { alpha: 0.7 });
    }
  }
  // yolluk dörtgeni (dünya): [arka-dış, arka-iç, ön-iç, ön-dış]; sağdaki (sd > 0) ön kenarı ön ayak hizasında
  function runnerQuad(sd) {
    const P0 = throneProj();
    const Wq = (u, v) => { const p = P0(u, v, 0); return setP(sd > 0 ? 1080 - p[0] : p[0], p[1]); };
    const vF = sd > 0 ? TH.D + 0.0 : TH.D + 0.3, uA = -0.12, uB = sd > 0 ? TH.L + 0.05 : TH.L + 0.12;
    return [Wq(uA, -0.1), Wq(uB, -0.1), Wq(uB, vF), Wq(uA, vF)];
  }
  function paintPlatform() {
    const w = 1320, h = PLAT.bottom - PLAT.top, k = 1; const S = Paint.sprite(w, h, { seed: 7701, k }); const r = S.r;
    const OX = 120, OY = -PLAT.top; const X = (x) => x + OX, Y = (y) => y + OY; const T = ([x, y]) => [x + OX, y + OY];
    const B = brookGeom();
    // --- çimen sınırı: üst kenar düzensiz (arka bahçenin çimenine eklenir); köşk sütunlarının ayakları için çentik
    const [n1, n2] = PLAT.notch; const nY = Y(PLAT.notchY);
    const topEdge = [];
    const seg = (x0, x1) => { for (let x = x0; x < x1; x += 8) topEdge.push([X(x), Y(lawnTop(x))]); topEdge.push([X(x1), Y(lawnTop(x1))]); };
    seg(-130, n1[0]); topEdge.push([X(n1[0]), nY], [X(n1[1]), nY]); seg(n1[1], n2[0]); topEdge.push([X(n2[0]), nY], [X(n2[1]), nY]); seg(n2[1], 1210);
    const ground = poly([...topEdge, [X(1210), h + 4], [X(-130), h + 4]]);
    const lawnB = []; for (let x = 1210; x >= -130; x -= 10) lawnB.push([X(x), Y(farBank(x)) + 12]);
    const lawnP = poly([...topEdge, ...lawnB]);
    const riverP = polyO(riverPts(OX, OY)), brookP = polyO(brookPts(PLAT.top + 2, OX, OY));
    const water = new Path2D(); water.addPath(riverP); water.addPath(brookP);
    const inBrook = (x, y) => S.x.isPointInPath(brookP, x, y), inRiver = (x, y) => S.x.isPointInPath(riverP, x, y);

    // --- çimen: derinlikle basamaklanan düz yeşil katlar (ufka doğru açık, öne doğru orta-koyu; altyazı ardı sakin)
    const LAWN = ['#397444', '#3F7D49', '#46864F', '#4E8F55', '#56985B', '#5FA163'];
    const LB = [-1e9, 975, 1052, 1150, 1278, 1420].map((v, i) => (i ? Y(v) : v));
    const lawnI = (x, y) => { const yy = y + 12 * (NOISE(x * 0.011, y * 0.017) - 0.5); let i = 0; for (let j = 1; j < LB.length; j++) if (yy >= LB[j]) i = j; return i; };
    const lawnV = (x, y) => 1 - (lawnI(x, y) + 0.5) / LB.length;
    const lawnCol = (x, y) => LAWN[clamp(5 - lawnI(x, y), 0, 5)];
    S.region(lawnP, { ramp: LAWN, shade: lawnV, dir: 0, dirJit: 0.22, len: [24, 62], wid: [7, 12], cover: 2.2, jitter: 6, noise: 0.03, broken: 0.05, bbox: [0, 0, w, Y(1600)], rim: false, max: 6500 });
    // çimen tutamları (dikine kısa darbeler)
    for (let i = 0; i < 560; i++) {
      const x = r() * w, y = r() * Y(1590); if (!S.x.isPointInPath(lawnP, x, y) || inBrook(x, y)) continue;
      const ki = clamp(5 - lawnI(x, y) + (r() < 0.5 ? 1 : -1), 0, 5); const sc = 0.45 + 0.75 * clamp((y - OY - 900) / 650);
      stroke(S, x, y, -Math.PI / 2 + (r() - 0.5) * 0.6, (8 + r() * 10) * sc, (2.4 + r() * 1.6) * sc, LAWN[ki], { alpha: 0.85, dry: 0.4 });
    }
    // uzayan serin gölge lekeleri (yalnız gölge)
    // seyrek küçük çiçekler (yalnız yanlarda; ortadaki altyazı ardı sakin kalır)
    for (let i = 0; i < 260; i++) {
      const wx = -60 + r() * 1200, wy = 1140 + r() * 420; if (wx > 200 && wx < 880) continue;
      const x = X(wx), y = Y(wy); if (!S.x.isPointInPath(lawnP, x, y) || inBrook(x, y) || wy > farBank(wx) - 10) continue;
      const sc = 0.6 + 0.6 * clamp((wy - 1140) / 420); const t = r(); const col = t < 0.4 ? '#F3ECEF' : t < 0.75 ? '#E2668C' : '#F7D7DF';
      fillP(S, circ(x, y, (1.6 + r() * 1.4) * sc), col, { h: 168 }); fillP(S, circ(x, y, 0.7 * sc), '#E8C25A', { height: false });
    }
    roseBush(S, X(70), Y(1508), 92, 34, 61, 260);

    // --- halının ve yollukların altındaki serin temas gölgesi
    { const hf = (HALI.nearW * (HALI.yF + 420)) / (HALI.yN + 420) / 2, hn = HALI.nearW / 2;
      const c = [[540 - hf, 1180 + HALI.yF], [540 + hf, 1180 + HALI.yF], [540 + hn, 1180 + HALI.yN], [540 - hn, 1180 + HALI.yN]].map(([x, y]) => T(setP(x, y)));
      const g = (d, dy) => poly([[c[0][0] - d, c[0][1] + dy - 2], [c[1][0] + d, c[1][1] + dy - 2], [c[2][0] + d * 1.6, c[2][1] + dy + d * 0.5], [c[3][0] - d * 1.6, c[3][1] + dy + d * 0.5]]);
      fillP(S, g(12, 4), '#16322A', { alpha: 0.22, height: false }); fillP(S, g(5, 3), '#122A22', { alpha: 0.28, height: false }); }
    // tahtların altına serili yolluklar (zerâbiyy mebsûse): zümrüt zemin, altın kenar, yakut şerit. Sağ yolluğun ön kenarı
    // tahtın ön ayaklarının hemen önünde biter; dere onun önünden, arada inci çakıllı bir çimen şeridi bırakarak geçer
    // (su hiçbir yerde halının / yolluğun üstüne binmez). Çentikli çimene kırpılır: köşk sütunlarının ayakları önde kalır.
    S.x.save(); S.hx.save(); S.x.clip(ground); S.hx.clip(ground);
    for (const sd of [-1, 1]) {
      const q = runnerQuad(sd).map(T);
      const ua = Math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]);
      fillP(S, poly(q.map(([x, y]) => [x + 3, y + 4])), '#122A22', { alpha: 0.3, height: false });
      S.rim(poly(q), { w: 1.6, alpha: 0.7 });
      S.region(poly(q), { ramp: ['#073E2D', '#0B553C', '#10694A', '#178056'], shade: (x, y) => clamp(0.45 + 0.3 * (NOISE(x * 0.02, y * 0.02) - 0.5)), dir: ua, dirJit: 0.05, len: [30, 60], wid: [10, 16], cover: 2.4, bbox: bboxOf(q), rim: false });
      for (const [ins, col, wd] of [[0.035, '#DDA636', 4], [0.1, '#A3193A', 3], [0.14, '#C99A34', 2]]) {
        const iq = [bil(q, ins, ins * 1.6), bil(q, 1 - ins, ins * 1.6), bil(q, 1 - ins, 1 - ins * 1.6), bil(q, ins, 1 - ins * 1.6)];
        S.x.save(); S.x.strokeStyle = col; S.x.globalAlpha = 0.9; S.x.lineWidth = wd * SET; S.x.lineJoin = 'round'; S.x.stroke(poly(iq)); S.x.restore();
      }
      for (let i = 1; i < 9; i++) { const p = bil(q, i / 9, 0.82); fillP(S, lozenge(p[0], p[1], 5.5, 3.6), '#DDA636', { h: 170 }); }
      for (let i = 0; i < 38; i++) { const p = bil(q, (i + 0.5) / 38, 1); stroke(S, p[0], p[1] + 3.6, Math.PI / 2, 7.4, 2.1, i % 2 ? '#C4B48E' : '#A99A76', { dry: 0.5 }); }
    }
    S.x.restore(); S.hx.restore();
    // köşk sütunlarının ayakları çimende: serin temas gölgesi + önlerinde çimen tutamları
    for (const cxw of COLS.cx) {
      fillP(S, ellipsePath(X(cxw), nY + 1, COLS.R + 22, 7), '#14302A', { alpha: 0.42, height: false });
      for (let j = 0; j < 14; j++) { const x = X(cxw) + (r() - 0.5) * (COLS.R * 2 + 40); stroke(S, x, nY + 1 + r() * 4, -Math.PI / 2 + (r() - 0.5) * 0.7, 8 + r() * 8, 2.6 + r() * 1.2, LAWN[2 + Math.floor(r() * 3)], { dry: 0.4 }); }
    }

    // --- su (dere + ırmak, ikisi de yüzeyde; çimen sınırının içinde)
    const nearB = (x, y) => { let bi = 0, bd = 1e12; for (let i = 0; i < B.c.length; i += 2) { const dx = B.c[i][0] + OX - x, dy = B.c[i][1] + OY - y; const d = dx * dx + dy * dy; if (d < bd) { bd = d; bi = i; } } return [bi, Math.sqrt(bd)]; };
    const riverT = (x, y) => { const wx = x - OX, a = farBank(wx), b = bankTop(wx); return clamp((y - OY - a) / Math.max(30, b - a)); };
    const openBank = (x) => inBrook(x, Y(farBank(x - OX)) - 8); // ırmağın uzak kıyısı derenin ağzına açılıyor mu
    const rShade = (x, y) => { const t = riverT(x, y); const nz = 0.12 * (NOISE(x * 0.006, y * 0.02) - 0.5) + 0.08 * (NOISE(x * 0.02 + 5, y * 0.05) - 0.5); const refl = !openBank(x); return clamp((refl && t < 0.1 ? 0.05 : refl && t < 0.22 ? 0.2 : 0.24 + 0.62 * Math.pow(t, 1.15)) + nz); };
    const bShade = (x, y) => { const [i, d] = nearB(x, y); return clamp(brookV(clamp(d / (B.hw[i] || 1)), B.c[i][1]) - 0.22 * clamp((B.c[i][1] - 1400) / 160) + 0.08 * (NOISE(x * 0.02, y * 0.02) - 0.5)); };
    // kavşak: ırmak darbeleri derenin ağzında derenin tonu ve yönüyle başlar, uzak kıyıdan uzaklaştıkça ırmağa döner
    const mixW = (x, y) => (inBrook(x, y) ? 1 - smooth(clamp((y - OY - farBank(x - OX)) / 70)) : 0);
    const rShadeM = (x, y) => { const m = mixW(x, y); return m > 0 ? lerp(rShade(x, y), bShade(x, y), m) : rShade(x, y); };
    const rDir = (x, y) => { const m = mixW(x, y); const j = (r() - 0.5) * 0.06; if (m <= 0) return j; let a = B.ang[nearB(x, y)[0]]; if (Math.cos(a) < 0) a -= Math.PI; return a * m + j; };
    S.x.save(); S.hx.save(); S.x.clip(ground); S.hx.clip(ground);
    fillP(S, water, WR[3], { h: 132 });
    // dere: akış yönünde darbeler (kıyılarda koyu yansıma, ortada açık); uzakta küçük
    { const bb = bboxOf(brookPts(PLAT.top, OX, OY)); field(S, { bbox: [Math.max(0, bb[0]), Math.max(0, bb[1]), Math.min(w, bb[2]), Math.min(h, bb[3])], path: brookP, clip: brookP, ramp: WR, shade: bShade, dir: (x, y) => B.ang[nearB(x, y)[0]] + (r() - 0.5) * 0.14, len: [30, 80], wid: [4, 8], size: (x, y) => 0.35 + 0.75 * clamp((y - OY - 900) / 620), cover: 3.0, noise: 0.02, broken: 0.04, max: 3500 }); }
    // ırmak: yatay yassı darbeler, basamaklı tonlar (uzak kıyı altında koyu yansıma, ortada açık, sığ yakın kıyıda nane)
    field(S, { bbox: [0, Y(1510), w, h], path: riverP, clip: riverP, ramp: WR, shade: rShadeM, dir: rDir, len: [60, 150], wid: [7, 12], size: (x, y) => 0.75 + 0.45 * riverT(x, y), cover: 2.6, noise: 0.02, broken: 0.04, max: 4000 });
    // ırmak: uzak kıyının kırık koyu yansıması
    for (let i = 0; i < 170; i++) { const wx = -120 + r() * 1320; const x = X(wx); if (openBank(x)) continue; const y0 = Y(farBank(wx)); const y = y0 + 3 + Math.pow(r(), 1.6) * 30; stroke(S, x, y, (r() - 0.5) * 0.05, 18 + r() * 40, 3 + r() * 3, r() < 0.7 ? '#28594A' : '#3A7150', { alpha: 0.5 * (1 - (y - y0) / 40) }); }
    // dere: iki kıyıda koyu yansıma şeridi
    for (let i = 0; i < B.c.length; i += 2) {
      if (B.c[i][1] > farBank(B.c[i][0]) - 10) continue;
      const sc = 0.4 + 0.75 * clamp((B.c[i][1] - 900) / 620);
      for (const P of [B.L, B.R]) { const p = lerp2(B.c[i], P[i], 0.78); stroke(S, X(p[0]), Y(p[1]), B.ang[i] + (r() - 0.5) * 0.1, (14 + r() * 16) * sc, (2.6 + r() * 2) * sc, r() < 0.6 ? '#2D6458' : '#367D84', { alpha: 0.55 }); }
    }
    // pürüzsüz değil, boyanmış su: açık akış çizgileri (ırmakta yatay, derede akış yönünde)
    for (let i = 0; i < 160; i++) { const wx = -120 + r() * 1320; const t = 0.16 + r() * 0.74; const y = Y(lerp(farBank(wx), bankTop(wx), t)); const sc = 0.6 + 0.7 * t; stroke(S, X(wx), y, (r() - 0.5) * 0.03, (40 + r() * 80) * sc, (1.8 + r() * 1.6) * sc, r() < 0.55 ? '#E4F7F1' : '#BFE8E2', { alpha: 0.62, height: false }); }
    for (let i = 0; i < B.c.length; i += 3) { if (r() < 0.25 || B.c[i][1] > farBank(B.c[i][0]) - 10) continue; const sc = 0.4 + 0.75 * clamp((B.c[i][1] - 900) / 620); const off = (r() - 0.5) * 0.9; const p = lerp2(B.c[i], B.L[i], off); stroke(S, X(p[0]), Y(p[1]), B.ang[i] + (r() - 0.5) * 0.08, (16 + r() * 22) * sc, (1.6 + r() * 1.3) * sc, r() < 0.6 ? '#E6F8F2' : '#C2EAE3', { alpha: 0.65, height: false }); }
    for (let i = 0; i < 70; i++) { const wx = -120 + r() * 1320; const t = 0.05 + r() * 0.5; const y = Y(lerp(farBank(wx), bankTop(wx), t)); stroke(S, X(wx), y, (r() - 0.5) * 0.04, 10 + r() * 16, 2.2, '#2F7378', { alpha: 0.4, height: false }); }
    // sığ yakın kıyıda dip çakılları (suyun altında: çoğu inci, az yakut ve altın)
    const peb = [];
    for (let i = 0; i < 700 && peb.length < 30; i++) { const wx = -120 + r() * 1320; const t = 0.62 + r() * 0.32; const wy = lerp(farBank(wx), bankTop(wx), t); if (NOISE(wx * 0.009 + 11, wy * 0.02 + 3) < 0.53) continue; peb.push([X(wx), Y(wy), t]); }
    peb.sort((a, b) => a[1] - b[1]);
    for (const [x, y, t] of peb) { const q = r(); pebble(S, x, y, (7 + r() * 7) * (0.6 + 0.8 * t) * (q > 0.9 ? 0.7 : 1), q > 0.9 ? 'r' : q > 0.8 ? 'g' : 'p', '#78C0C4', q > 0.9 ? 0.3 : 0.24); }
    // su örtüsü: çakılları suyun altına alır
    field(S, { bbox: [0, Y(1640), w, h], path: riverP, clip: riverP, ramp: ['#3F8F9C', '#5AA8B3', '#7EC1C4', '#A6D8D3', '#CDEEE8'], shade: (x, y) => clamp(0.1 + 0.7 * riverT(x, y) + 0.15 * (NOISE(x * 0.008, y * 0.02) - 0.5)), dir: 0, dirJit: 0.04, len: [70, 150], wid: [7, 12], cover: 1.4, alpha: 0.32, size: (x, y) => 0.7 + 0.5 * riverT(x, y), height: false, max: 2200 });
    S.x.restore(); S.hx.restore();

    // --- yumuşak kıyılar: su çizgisi, suya sarkan çimen saçağı, inci çakıl, çiçek (set / duvar / kaldırım yok)
    for (let i = 0; i < B.c.length; i++) {
      const cyw = B.c[i][1]; if (cyw < lawnTop(B.c[i][0]) + 5) continue;
      const sc = 0.42 + 0.75 * clamp((cyw - 900) / 620);
      for (const P of [B.L, B.R]) {
        const [x, y] = T(P[i]); if (inRiver(x, y + 2)) continue;
        const hw0 = B.hw[i] || 1; const nx = (B.c[i][0] + OX - x) / hw0, ny = (B.c[i][1] + OY - y) / hw0; // suya bakan birim
        if (i % 2 === 0) stroke(S, x + nx * 2.2, y + ny * 2.2, B.ang[i] + (r() - 0.5) * 0.1, (9 + r() * 8) * sc, 2.1 * sc + 0.4, '#D3EFE6', { alpha: 0.6, height: false });
        if (r() < 0.6) stroke(S, x + nx * 1.2, y + ny * 1.2, Math.atan2(ny, nx) + (r() - 0.5) * 0.8, (6 + r() * 7) * sc, (2.2 + r() * 1.2) * sc, lawnCol(x - nx * 6, y - ny * 6), { dry: 0.4 });
        if (i % 9 === (P === B.L ? 3 : 7) && r() < 0.85) { const n = 1 + Math.floor(r() * 3); for (let j = 0; j < n; j++) pebble(S, x + nx * (1 + r() * 3) + (r() - 0.5) * 10 * sc, y + ny * (1 + r() * 3) + (r() - 0.5) * 4 * sc, (2.6 + r() * 4) * sc, r() < 0.12 ? 'r' : 'p'); }
        if (x > X(B.c[i][0]) && i % 13 === 5 && cyw > 1170 && cyw < 1520) flowers(S, x - nx * 12 * sc, y - ny * 8 * sc, 0.6 + 0.6 * sc, 900 + i);
      }
    }
    // boğazda (sağ yolluk ile halının arka köşesi arasında) derenin iki yanındaki çimen şeridinde birkaç inci çakıl
    { const r0 = S.r; S.r = rng(9911);
      for (let i = 2; i < B.c.length; i += 5) {
        const cyw = B.c[i][1]; if (cyw < 1050 || cyw > 1185) continue;
        for (const P of [B.L, B.R]) {
          if (S.r() < 0.45) continue;
          const hw0 = B.hw[i] || 1; const ox = (P[i][0] - B.c[i][0]) / hw0, oy = (P[i][1] - B.c[i][1]) / hw0; // sudan dışa
          const d = 4 + S.r() * 4; const [x, y] = T([P[i][0] + ox * d, P[i][1] + oy * d]);
          if (inBrook(x, y)) continue;
          pebble(S, x, y, 2.4 + S.r() * 1.8, 'p');
        }
      }
      S.r = r0; }
    for (let wx = -126; wx <= 1206; wx += 5) {
      const x = X(wx), y = Y(farBank(wx)); if (inBrook(x, y - 7) || inBrook(x, y + 7)) continue;
      if ((wx + 126) % 10 === 0) stroke(S, x, y + 2.5, (r() - 0.5) * 0.06, 11 + r() * 10, 2.3, '#CDEBE2', { alpha: 0.55, height: false });
      if (r() < 0.7) stroke(S, x, y + 1, Math.PI / 2 + (r() - 0.5) * 0.8, 6 + r() * 8, 2.4 + r() * 1.4, lawnCol(x, y - 6), { dry: 0.4 });
    }
    for (const [gx, n] of [[-80, 4], [40, 5], [150, 3], [262, 4], [388, 2], [520, 3], [640, 3]]) {
      for (let j = 0; j < n; j++) { const wx = gx + (r() - 0.5) * 60; const x = X(wx); if (inBrook(x, Y(farBank(wx)) - 6)) continue; pebble(S, x, Y(farBank(wx)) + (r() - 0.3) * 8, 4 + r() * 5, r() < 0.15 ? 'r' : 'p'); }
    }
    for (const [fx, s] of [[-30, 1.1], [92, 1.15], [205, 0.95], [300, 0.85], [700, 0.85]]) { const x = X(fx); if (inBrook(x, Y(farBank(fx)) - 6)) continue; flowers(S, x, Y(farBank(fx)) - 7, s, 700 + fx); }

    // --- yakın kıyı: düzensiz çimen kenarı, inci çakıl kümeleri, birkaç yakut taş
    const bankY = (x) => Y(bankTop(x - OX));
    const bpts = []; for (let x = 0; x <= w; x += 10) bpts.push([x, bankY(x)]);
    const bank = poly([...bpts, [w, h], [0, h]]);
    for (const [x, y] of bpts) if (r() < 0.5) stroke(S, x, y - 2, (r() - 0.5) * 0.1, 16 + r() * 16, 2.2, '#D6F1EA', { alpha: 0.6, height: false });
    S.region(bank, { ramp: ['#0C4230', '#12563A', '#1A6A43', '#26804E', '#3C955A', '#5AAA68'], shade: (x, y) => clamp(0.72 - 0.9 * ((y - bankY(x)) / 140) + 0.18 * (NOISE(x * 0.02, y * 0.03) - 0.5)), dir: (x, y) => (NOISE(x * 0.03, y * 0.03) - 0.5) * 1.2, len: [18, 34], wid: [7, 11], cover: 2.6, bbox: [0, Y(1740), w, h], rim: { w: 1.4, alpha: 0.6 } });
    for (let i = 0; i < 70; i++) { const x = r() * w; const y = bankY(x) + 2 + r() * 14; stroke(S, x, y, -Math.PI / 2 + (r() - 0.5) * 0.9, 10 + r() * 12, 3.4, r() < 0.5 ? '#5AAA68' : '#3C955A', { dry: 0.4 }); }
    for (const [gx, gs] of [[300, 0.8], [470, 0.6], [640, 0.75], [760, 0.6], [930, 0.8], [1110, 0.6]]) {
      const n = 3 + Math.floor(r() * 3);
      for (let j = 0; j < n; j++) { const x = gx + (r() - 0.5) * 70 * gs; pebble(S, x, bankY(x) + 3 + r() * 12, (6 + r() * 7) * gs, r() < 0.15 ? 'r' : 'p'); }
    }
    return { canvas: S.finish({ emboss: 0.5 }), px: 0, py: PLAT.y - PLAT.top, k: 1 };
  }

  // ---------------------------------------------------------------- 7) z-kosk: üst kat (inci pencereler), altın-gümüş tuğla kuşak, kemer ve ince sütunlar; saydam orta
  const ARCH = { cx: 540, cy: 470, ai: 478, bi: 250, ae: 534, be: 290 };
  const COLS = { cx: [34, 1046], R: 27, capY: 438, springY: 470, baseY: 1120, footY: 1160 };
  const UPPER = { c0: 142, c1: 178, sill: 132, apex: 50, ww: 50, xs: [-60, 90, 240, 390, 540, 690, 840, 990, 1140] };
  // tuğla tonları: serin gölgede altın ve gümüş, yakın değerde (desen ölçülü kalsın)
  const BR = { gold: ['#563614', '#7A521E', '#9F702A', '#BE8E3A', '#D6AA54'], silver: ['#48495A', '#626578', '#7D8195', '#989CAF', '#B3B7C7'] };
  function paintKosk() {
    const w = 1320, h = 1920, k = 1; const S = Paint.sprite(w, h, { seed: 7801, k }); const r = S.r;
    const X = (x) => x + 120, Y = (y) => y + 120;
    const acx = X(ARCH.cx), acy = Y(ARCH.cy);
    const E = (th, t) => [acx + lerp(ARCH.ai, ARCH.ae, t) * Math.cos(th), acy - lerp(ARCH.bi, ARCH.be, t) * Math.sin(th)];
    // --- duvar (üst kat + köşe dolguları): sıcak, orta değerde inci-şeftali, yatay darbeler; serin gölge lekeleri
    const sp = [[0, 0], [w, 0], [w, acy]];
    for (let i = 0; i <= 60; i++) sp.push(E((i / 60) * Math.PI, 1));
    sp.push([0, acy]);
    const wall = poly(sp);
    const WL = ['#5A4856', '#6E5A66', '#846E76', '#998285', '#AC9592', '#BDA59E'];
    const wShade = (x, y) => { let v = 0.58 + 0.1 * clamp((y - 140) / 400) - 0.22 * clamp(Math.abs(x - acx) / 720); v -= 0.22 * smooth(clamp((NOISE.fbm(x * 0.006, y * 0.008, 3) - 0.48) / 0.12)); return clamp(v); };
    S.region(wall, { ramp: WL, shade: wShade, dir: 0, dirJit: 0.06, len: [40, 90], wid: [10, 16], cover: 2.4, jitter: 6, noise: 0.04, bbox: [0, 0, w, acy], rim: false, max: 5000 });
    // üst kat: kemerli yarı saydam inci pencereler (içi dışından görünen odalar; içten ılık, kaynak değil)
    for (const wx of UPPER.xs) {
      const x = X(wx), hw = UPPER.ww / 2, x0 = x - hw, x1 = x + hw; const yA = Y(UPPER.apex), yC = yA + hw, yS = Y(UPPER.sill);
      const arcP = (pad, ext) => { const p = new Path2D(); p.moveTo(x0 - pad, yS + ext); p.lineTo(x0 - pad, yC); p.arc(x, yC, hw + pad, Math.PI, TAU); p.lineTo(x1 + pad, yS + ext); p.closePath(); return p; };
      S.rim(arcP(7, 0), { w: 1.2, alpha: 0.6 });
      fillP(S, arcP(7, 0), BR.gold[2], { h: 160 });
      S.x.save(); S.x.strokeStyle = BR.gold[4]; S.x.globalAlpha = 0.55; S.x.lineWidth = 1.6; S.x.stroke(arcP(5, 0)); S.x.restore();
      const win = arcP(0, 0);
      S.region(win, { ramp: ['#8C7F92', '#A093A4', '#B3A6B3', '#C4B7BF'], shade: (px, py) => clamp(0.3 + 0.5 * ((py - yA) / (yS - yA)) + 0.15 * (NOISE(px * 0.05, py * 0.03) - 0.5)), dir: Math.PI / 2, dirJit: 0.1, len: [20, 36], wid: [7, 11], cover: 2.6, bbox: [x0, yA, x1, yS], rim: false });
      field(S, { bbox: [x0 + 8, yC, x1 - 8, yS - 4], clip: win, ramp: ['#CFAE9E', '#D9BBA9', '#E2C6B4'], shade: (px) => clamp(1 - Math.abs(px - x) / (UPPER.ww * 0.4)), dir: Math.PI / 2, dirJit: 0.15, len: [14, 26], wid: [5, 8], cover: 1.1, alpha: 0.34, height: false });
      for (let i = 0; i < 3; i++) stroke(S, x0 + 12 + i * 14, yC + 16 + r() * 30, Math.PI / 2, 22, 3, PAL.nacre[i], { alpha: 0.3, height: false });
      // iç kemer (odanın içi dışından görünür): ince koyu inci çizgi
      { const ip = new Path2D(); ip.moveTo(x - hw * 0.5, yS - 2); ip.lineTo(x - hw * 0.5, yC + 8); ip.arc(x, yC + 8, hw * 0.5, Math.PI, TAU); ip.lineTo(x + hw * 0.5, yS - 2); S.x.save(); S.x.strokeStyle = '#7C6E80'; S.x.globalAlpha = 0.45; S.x.lineWidth = 2.2; S.x.stroke(ip); S.x.restore(); }
      fillP(S, rectPath(x0 - 11, yS, UPPER.ww + 22, 8), BR.gold[3], { h: 175 });
    }
    // kat kuşağı: iki sıra küçük altın-gümüş tuğla, koyu misk derzler, altın pervazlar
    const cY0 = Y(UPPER.c0), cY1 = Y(UPPER.c1);
    fillP(S, rectPath(0, cY0, w, cY1 - cY0), '#3A2414', { h: 110 });
    const bh = (cY1 - cY0) / 2;
    for (let row = 0; row < 2; row++) { const y = cY0 + row * bh; for (let x = row ? -17 : 0, j = 0; x < w; x += 34, j++) { const pal = (j + row) % 2 ? BR.silver : BR.gold; const ki = 1 + Math.floor(NOISE(j * 0.7, row * 3) * 2.4); fillP(S, rectPath(x + 1.5, y + 1.5, 31, bh - 3), pal[ki], { h: 150 + ki * 6 }); stroke(S, x + 17, y + bh * 0.42, 0, 24, 5, pal[ki + 1], { alpha: 0.7 }); } }
    S.line([[0, cY0 - 2], [w, cY0 - 2]], 5, BR.gold[3], { edge: false }); S.line([[0, cY0 - 3.6], [w, cY0 - 3.6]], 1.4, '#E8C25A', { edge: false });
    S.line([[0, cY1 + 2], [w, cY1 + 2]], 5, BR.gold[3], { edge: false });
    // köşe dolgusunda kemere koşut ince altın çizgi
    { const pts = []; for (let i = 0; i <= 80; i++) pts.push(E((i / 80) * Math.PI, 1.075)); const L1 = pts.filter((p) => p[1] > cY1 + 10 && p[0] < acx), R1 = pts.filter((p) => p[1] > cY1 + 10 && p[0] > acx); if (L1.length > 1) S.line(L1, 3, BR.gold[3], { edge: false }); if (R1.length > 1) S.line(R1, 3, BR.gold[3], { edge: false }); }
    // --- sütunlar (ince, sade silindir; tarihî düzen yok), serin gölgede
    const col = (cxw) => {
      const cx = X(cxw), R = COLS.R; const yTop = Y(COLS.springY), yBot = Y(COLS.baseY);
      const shaft = rectPath(cx - R, yTop, 2 * R, yBot - yTop);
      S.rim(shaft, { w: 1.8, alpha: 0.75 });
      fillP(S, shaft, '#3A2414', { h: 110 });
      const rowH = 18; let row = 0;
      for (let y = yTop + 6; y < yBot - 4; y += rowH, row++) {
        const nB = 4; const dth = Math.PI / nB; const off = row % 2 ? 0.5 : 0;
        for (let j = -1; j <= nB; j++) {
          let t0 = -Math.PI / 2 + (j + off) * dth, t1 = t0 + dth; t0 = Math.max(-Math.PI / 2, t0); t1 = Math.min(Math.PI / 2, t1); if (t1 - t0 < 0.05) continue;
          const xa = cx + R * Math.sin(t0) + (t0 > -Math.PI / 2 + 0.01 ? 1 : 0), xb = cx + R * Math.sin(t1) - (t1 < Math.PI / 2 - 0.01 ? 1 : 0);
          const pal = (j + row + 8) % 2 === 0 ? BR.gold : BR.silver;
          const tm = (t0 + t1) / 2; const v = clamp(0.5 + 0.36 * Math.cos(tm + 0.45) - 0.22 * Math.pow(Math.sin(tm), 2));
          const ki = clamp(Math.floor(v * 4), 0, 3); const q = rectPath(xa, y + 1, xb - xa, rowH - 2);
          fillP(S, q, pal[ki], { h: 150 + ki * 6 });
          if (xb - xa > 5) { stroke(S, (xa + xb) / 2, y + rowH * 0.4, 0, (xb - xa) * 0.85, 5, pal[ki + 1], { alpha: 0.6 }); stroke(S, (xa + xb) / 2, y + rowH * 0.72, 0, (xb - xa) * 0.7, 3.5, pal[Math.max(0, ki - 1)], { alpha: 0.4 }); }
        }
        if (row === 12 || row === 25) { for (let j = 0; j < 4; j++) { const th = -Math.PI / 2 + ((j + 0.5) / 4) * Math.PI; const x = cx + R * 0.9 * Math.sin(th); fillP(S, ellipsePath(x, y + rowH + 0.5, 3, 3.2), PAL.pearl[3], { h: 195 }); } }
      }
      S.x.save(); S.x.clip(shaft); S.x.globalAlpha = 0.24; S.x.fillStyle = '#1C2440'; S.x.fillRect(cx + R * 0.35, yTop, R, yBot - yTop); S.x.globalAlpha = 0.1; S.x.fillRect(cx - R, yTop, 2 * R, yBot - yTop); S.x.restore();
      const cap1 = smoothPath([[cx - R - 6, yTop - 4], [cx, yTop - 10], [cx + R + 6, yTop - 4], [cx + R + 4, yTop + 8], [cx, yTop + 14], [cx - R - 4, yTop + 8]]);
      S.region(cap1, { ramp: PAL.pearl.slice(0, 5), shade: (x) => clamp(0.75 - Math.abs(x - cx + 10) / (R * 1.6)), dir: 0, len: [14, 24], wid: [5, 8], cover: 3, bbox: [cx - R - 8, yTop - 12, cx + R + 8, yTop + 16], rim: false });
      const ab = rectPath(cx - R - 14, Y(COLS.capY), 2 * R + 28, Y(COLS.springY) - Y(COLS.capY) - 8);
      S.region(ab, { ramp: BR.gold, shade: (x, y) => clamp(0.75 - Math.abs(x - cx + 12) / (R * 3) - 0.25 * ((y - Y(COLS.capY)) / 22)), dir: 0, len: [20, 36], wid: [6, 9], cover: 3, bbox: [cx - R - 16, Y(COLS.capY) - 2, cx + R + 16, Y(COLS.springY)], rim: { w: 1.2, alpha: 0.7 } });
      const bY = Y(COLS.baseY), fY = Y(COLS.footY);
      const b1 = smoothPath([[cx - R - 6, bY + 2], [cx, bY - 4], [cx + R + 6, bY + 2], [cx + R + 8, bY + 16], [cx, bY + 22], [cx - R - 8, bY + 16]]);
      S.region(b1, { ramp: PAL.pearl.slice(0, 5), shade: (x) => clamp(0.7 - Math.abs(x - cx + 10) / (R * 1.6)), dir: 0, len: [14, 24], wid: [5, 8], cover: 3, bbox: [cx - R - 10, bY - 6, cx + R + 10, bY + 24], rim: false });
      S.region(rectPath(cx - R - 12, bY + 18, 2 * R + 24, fY - bY - 18), { ramp: BR.gold, shade: (x) => clamp(0.6 - Math.abs(x - cx + 10) / (R * 3)), dir: 0, len: [20, 36], wid: [6, 9], cover: 3, bbox: [cx - R - 14, bY + 16, cx + R + 14, fY], rim: { w: 1.2, alpha: 0.7 } });
    };
    col(COLS.cx[0]); col(COLS.cx[1]);
    // --- kemer: iki sıra küçük altın-gümüş tuğla, iç ve dış kenarda altın pervaz, yalnız kilit taşı çevresinde inci
    const band = []; for (let i = 0; i <= 80; i++) band.push(E((i / 80) * Math.PI, 0)); for (let i = 80; i >= 0; i--) band.push(E((i / 80) * Math.PI, 1));
    const bandP = poly(band);
    S.rim(bandP, { w: 2.0, alpha: 0.8 });
    fillP(S, bandP, '#3A2414', { h: 110 });
    const NS = 400; const cum = [0]; let prev = E(0, 0.5);
    for (let i = 1; i <= NS; i++) { const p = E((i / NS) * Math.PI, 0.5); cum.push(cum[i - 1] + Math.hypot(p[0] - prev[0], p[1] - prev[1])); prev = p; }
    const total = cum[NS]; const thAt = (s0) => { let lo = 0, hi = NS; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] < s0) lo = m; else hi = m; } return ((lo + (s0 - cum[lo]) / (cum[hi] - cum[lo] || 1)) / NS) * Math.PI; };
    const courses = [[0.0, 0.5], [0.5, 1.0]]; const bl = 34;
    courses.forEach(([t0, t1], c) => {
      const n = Math.round(total / bl); const offs = c ? 0.5 : 0;
      for (let j = -1; j < n; j++) {
        const s0 = clamp(((j + offs) / n) * total, 0, total), s1 = clamp(((j + 1 + offs) / n) * total, 0, total); if (s1 - s0 < 4) continue;
        const th0 = thAt(s0 + 1), th1 = thAt(s1 - 1);
        const q = [E(th0, t0 + 0.04), E(th1, t0 + 0.04), E(th1, t1 - 0.04), E(th0, t1 - 0.04)];
        const pal = (j + c + 4) % 2 === 0 ? BR.gold : BR.silver;
        const ki = clamp(1 + Math.floor(NOISE(j * 0.7, c * 3) * 2.4), 1, 3);
        fillP(S, poly(q), pal[ki], { h: 150 + ki * 6 });
        const m = bil(q, 0.5, 0.45); stroke(S, m[0], m[1], Math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]), bl * 0.75, 6, pal[ki + 1], { alpha: 0.7 });
      }
    });
    for (const d of [-2, -1, 0, 1, 2]) { const th = Math.PI / 2 + d * 0.085; const p = E(th, 0.5); bead(S, p[0], p[1], d ? 4 : 5.2); }
    const sof = []; for (let i = 0; i <= 80; i++) sof.push(E((i / 80) * Math.PI, 0)); for (let i = 80; i >= 0; i--) sof.push(E((i / 80) * Math.PI, -0.08));
    S.region(poly(sof), { ramp: PAL.goldC.slice(0, 4), shade: Paint.cst(0.4), dir: (x, y) => Math.atan2(y - acy, x - acx) + Math.PI / 2, len: [20, 36], wid: [5, 8], cover: 3, bbox: bboxOf(sof), rim: false });
    const edgeL = (t, wd, c) => { const pts = []; for (let i = 0; i <= 120; i++) pts.push(E((i / 120) * Math.PI, t)); S.line(pts, wd, c, { edge: false }); };
    edgeL(0.0, 5, BR.gold[4]); edgeL(1.0, 6, BR.gold[3]); edgeL(1.0 - 0.02, 1.4, '#E8C25A');
    return { canvas: S.finish({ emboss: 0.5 }), px: 0, py: 0, k: 1 };
  }

  // ---------------------------------------------------------------- 8) z-kanopi: kemerin ötesinde uçsuz bucaksız tacın altı (uzayan serin gölge), kıvrımlı altın dallar
  function paintKanopi() {
    const w = 1320, h = 760, k = 1; const S = Paint.sprite(w, h, { seed: 7901, k }); const r = S.r;
    const edgeY = (x) => 552 + 26 * Math.sin(x * 0.012 + 0.8) + 18 * Math.sin(x * 0.031 + 2.1) + 30 * (NOISE(x * 0.006, 1.7) - 0.5);
    const mass = new Path2D(); mass.rect(-20, -20, w + 40, 520);
    const clumps = [];
    for (let x = -30; x < w + 40; x += 28 + r() * 22) { const y = edgeY(x); const rr = 34 + r() * 30; clumps.push([x, y - rr * 0.5, rr]); mass.addPath(circ(x, y - rr * 0.5, rr)); }
    const CAN = ['#052220', '#082E28', '#0B3B32', '#104B3B', '#155E42', '#1D7249', '#2B894F', '#47A255', '#7EBE5E'];
    const nC = CAN.length;
    const pockets = [[420, 420, 120], [700, 400, 140], [960, 440, 110], [560, 500, 90], [820, 500, 80]];
    const cShade = (x, y) => { let v = 0.1 + 0.4 * clamp((y - 260) / 300) + 0.46 * (NOISE.fbm(x * 0.006, y * 0.009, 3) - 0.5); for (const [px, py, pr] of pockets) v += 0.22 * Math.exp(-(Math.pow(x - px, 2) + Math.pow((y - py) * 1.4, 2)) / (pr * pr)); return clamp(v); };
    S.region(mass, { ramp: CAN, shade: cShade, dir: (x, y) => (NOISE(x * 0.01, y * 0.01) - 0.5) * 6, len: [18, 36], wid: [9, 15], cover: 2.6, jitter: 8, noise: 0.06, broken: 0.07, bbox: [0, 0, w, h], rim: false, max: 9000 });
    const leafBunch = (x0, y0, n, R, vf) => { for (let i = 0; i < n; i++) { const a = r() * TAU, u = Math.sqrt(r()) * R; const x = x0 + Math.cos(a) * u, y = y0 + Math.sin(a) * u * 0.8; const v = clamp(vf(x, y) + (r() - 0.5) * 0.22); leaf(S, x, y, a + (r() - 0.5) * 0.8, 22 + r() * 14, 9 + r() * 5, CAN[clamp(Math.floor(v * nC), 0, nC - 1)]); } };
    for (let i = 0; i < 44; i++) { const x = r() * w, y = 280 + r() * 260; leafBunch(x, y, 9, 44, (xx, yy) => cShade(xx, yy) + 0.06); }
    // kıvrımlı, çatallanan, incelen altın dallar (gölgede serin altın, sırtı #F1CB60 / #FCE9A8)
    const br = (ctrl, w0, w1) => limb(S, crPts(ctrl, 7), w0, w1, { pal: PAL.goldC, rim: { w: 1.1, alpha: 0.6 }, crest: '#E8C25A', top2: '#F6E2A0' });
    br([[20, 360], [150, 384], [270, 420], [370, 462], [430, 510]], 42, 14);
    br([[270, 420], [300, 470], [312, 526]], 15, 5);
    br([[150, 384], [210, 350], [280, 336], [350, 334]], 14, 5);
    br([[1340, 410], [1220, 418], [1110, 440], [1020, 478], [966, 528]], 36, 12);
    br([[1110, 440], [1086, 392], [1040, 356], [980, 336]], 14, 5);
    br([[1020, 478], [1060, 512], [1076, 548]], 11, 4);
    br([[300, 352], [380, 384], [460, 420], [536, 448], [612, 484], [690, 504], [770, 540]], 24, 7);
    br([[612, 484], [648, 432], [702, 400]], 10, 4);
    for (const [x, y] of [[180, 400], [400, 470], [600, 420], [860, 430], [1080, 470], [1200, 456], [300, 410], [980, 520]]) leafBunch(x + (r() - 0.5) * 30, y + (r() - 0.5) * 16, 8, 28, (xx, yy) => cShade(xx, yy) + 0.14);
    // dal uçları ve sırtı yaprak kümeleriyle örtülür (çıplak / kesik dal görünmez)
    for (const [x, y, n] of [[420, 396, 7], [790, 540, 9], [712, 394, 8], [560, 452, 5], [430, 506, 8], [318, 524, 7], [350, 334, 7], [966, 526, 8], [980, 338, 7], [1076, 546, 7]]) leafBunch(x, y, n, 26, (xx, yy) => cShade(xx, yy) + 0.2);
    // alt kenar: bahçeden gelen ortam ışığını alan sarkık yapraklar
    for (const [cx, cy, rr] of clumps) for (let i = 0; i < 8; i++) { const a = Math.PI * (0.08 + r() * 0.84); const x = cx + Math.cos(a) * rr * (0.55 + r() * 0.4), y = cy + Math.sin(a) * rr * (0.55 + r() * 0.4); const v = clamp(0.48 + r() * 0.42); leaf(S, x, y, a + (r() - 0.5) * 0.7, 26 + r() * 14, 10 + r() * 5, CAN[clamp(Math.floor(v * nC), 0, nC - 1)]); }
    return { canvas: S.finish({ emboss: 0.5 }), px: 0, py: 0, k: 1 };
  }

  // ---------------------------------------------------------------- 8b) z-on-kanopi: çerçevenin üstünden sarkan ön yapraklar (serin, koyu) + sol altın dal: yeşil-altın üzüm salkımı ve taze sarı hurma
  // Salkım sol tahtın arkalığının hemen üstüne kadar iner (69:23 "kümeleri yakın").
  function paintOnKanopi() {
    const w = 1320, h = 920, k = 1; const S = Paint.sprite(w, h, { seed: 7951, k }); const r = S.r;
    const X = (x) => x + 120, Y = (y) => y + 120;
    const edgeW = (wx) => { const l = clamp((180 - wx) / 300), rr = clamp((wx - 860) / 340); return 8 + 268 * Math.pow(l, 0.9) + 236 * Math.pow(rr, 1.2) + 16 * Math.sin(wx * 0.027 + 1.3) + 14 * (NOISE(wx * 0.012, 4.2) - 0.5); };
    const mass = new Path2D(); mass.moveTo(0, 0); mass.lineTo(w, 0);
    for (let sx = w; sx >= 0; sx -= 12) mass.lineTo(sx, Y(edgeW(sx - 120)));
    mass.closePath();
    const clumps = []; for (let sx = -20; sx < w + 30; sx += 30 + r() * 26) { const ey = Y(edgeW(sx - 120)); const rr = 20 + r() * 26 + (ey > 260 ? 16 : 0); clumps.push([sx, ey - rr * 0.3, rr]); mass.addPath(circ(sx, ey - rr * 0.3, rr)); }
    const FC = ['#031615', '#06201D', '#092A25', '#0D352D', '#124236', '#19523F', '#256447', '#367A4E'];
    const nF = FC.length;
    const fS = (x, y) => clamp(0.14 + 0.5 * clamp((y - 80) / 380) + 0.38 * (NOISE.fbm(x * 0.008, y * 0.01, 3) - 0.5));
    S.region(mass, { ramp: FC, shade: fS, dir: (x, y) => (NOISE(x * 0.012, y * 0.012) - 0.5) * 6, len: [22, 44], wid: [10, 18], cover: 2.4, jitter: 8, broken: 0.07, bbox: [0, 0, w, Y(300) + 50], rim: false, max: 6000 });
    // iri yakın yapraklar (kütle içinde)
    for (let i = 0; i < 150; i++) { const x = r() * w, wx = x - 120; const ey = Y(edgeW(wx)); const y = r() * ey; const v = clamp(fS(x, y) + (r() - 0.5) * 0.25); leaf(S, x, y, r() * TAU, 40 + r() * 22, 15 + r() * 7, FC[clamp(Math.floor(v * nF), 0, nF - 1)]); }
    // kenarda sarkan yapraklar (ortam ışığını hafifçe alır)
    for (const [cx, cy, rr] of clumps) for (let i = 0; i < 7; i++) { const a = Math.PI * (0.1 + r() * 0.8); const x = cx + Math.cos(a) * rr * (0.6 + r() * 0.5), y = cy + Math.sin(a) * rr * (0.6 + r() * 0.5); leaf(S, x, y, a + (r() - 0.5) * 0.6, 40 + r() * 20, 15 + r() * 6, FC[3 + Math.floor(r() * 5)], { vein: FC[1] }); }
    // ortada birkaç sarkan yaprak dalcığı (üst kat pencereleri görünür kalır)
    for (const [wx, len] of [[352, 70], [610, 46], [788, 84]]) {
      const x0 = X(wx), y0 = Y(edgeW(wx)) - 8; const pts = crPts([[x0, y0], [x0 + 6, y0 + len * 0.5], [x0 + 2, y0 + len]], 5);
      S.line(pts, 3.4, PAL.goldC[3], { w1: 2, edge: false });
      for (let j = 0; j < 5; j++) { const p = pts[Math.min(pts.length - 1, Math.round(((j + 1) / 5) * (pts.length - 1)))]; const sd = j % 2 ? 1 : -1; leaf(S, p[0] + sd * 16, p[1] + 6, Math.PI / 2 + sd * 0.9, 36 + r() * 12, 14 + r() * 4, FC[4 + Math.floor(r() * 4)], { vein: FC[1] }); }
    }
    // --- sol altın dal: sol üst köşeden kıvrılarak iner, ucunda salkım; yan çatalda hurma salkımı
    const P = (x, y) => [X(x), Y(y)];
    const main = crPts([P(-150, 30), P(-70, 70), P(10, 150), P(96, 226), P(196, 286), P(258, 352), P(286, 426)], 6);
    vineLeaf(S, ...P(232, 380), 48, -0.9, { seed: 91, dark: true });
    vineLeaf(S, ...P(150, 286), 42, 2.4, { seed: 92, dark: true });
    limb(S, main, 40, 13);
    const fork = crPts([P(90, 222), P(70, 280), P(74, 330)], 5);
    limb(S, fork, 15, 8);
    for (let i = 0; i < 18; i++) { const p = main[Math.floor((0.15 + r() * 0.8) * (main.length - 1))]; const a = (r() < 0.5 ? -1 : 1) * (0.7 + r() * 0.8) + 0.8; leaf(S, p[0] + Math.cos(a) * 24, p[1] + Math.sin(a) * 24, a, 40 + r() * 14, 15 + r() * 4, FC[3 + Math.floor(r() * 5)], { vein: FC[1] }); }
    // taze sarı (berhi) hurma salkımı: görünür sap, altın teller, dolgun parlak oval taneler
    { const s0 = P(74, 330); const stalk = crPts([s0, P(80, 362), P(88, 392)], 4); S.line(stalk, 9, '#B98A2A', { w1: 7, edge: false, rim: { w: 1, alpha: 0.7 } });
      const top = P(88, 392); const list = [];
      for (let i = 0; i < 10; i++) { const u = i / 9 - 0.5; const ex = top[0] + u * 150 + (r() - 0.5) * 10, ey = top[1] + 150 + r() * 24 - Math.abs(u) * 60; const pts = crPts([top, [lerp(top[0], ex, 0.35), lerp(top[1], ey, 0.3)], [ex, ey]], 4); S.line(pts, 2.4, '#D9A838', { w1: 1.6, edge: false }); const n = 3 + Math.floor(r() * 2); for (let j = 0; j < n; j++) { const p = pts[Math.min(pts.length - 1, Math.floor(pts.length * (0.34 + (0.64 * j) / n)))]; const sd = j % 2 ? 1 : -1; list.push([p[0] + sd * 6, p[1] + 9, r(), u]); } }
      list.sort((a, b) => a[2] - b[2]);
      for (const [dx, dy, z, u] of list) date(S, dx, dy, 24 + r() * 3, Math.PI / 2 + u * 0.7 + (r() - 0.5) * 0.3, z < 0.35 ? PAL.dateY.map((c) => shade(c, -0.07)) : PAL.dateY, { th: 0.3, calyx: '#9A7420' });
    }
    // ağır yeşil-altın üzüm salkımı (sol tahtın arkalığının hemen üstüne iner)
    S.line(crPts([P(284, 424), P(280, 444), P(282, 462)], 4), 8, PAL.gold[2], { w1: 6, edge: false, rim: { w: 1, alpha: 0.7 } });
    grapeCluster(S, ...P(282, 460), 176, 312, 15.5, PAL.grapeG, 93, { stem: false, rot: -0.03 });
    vineLeaf(S, ...P(318, 446), 40, 0.6, { seed: 94 });
    vineLeaf(S, ...P(250, 452), 34, 2.6, { seed: 95 });
    return { canvas: S.finish({ emboss: 0.5 }), px: 0, py: 0, k: 1 };
  }

  // ---------------------------------------------------------------- 9) z-arka: köşkün ötesindeki bahçe (paralaks 1.0)
  // Fon: düz basamaklı nane → inci → şeftali katlar, ufka doğru açılır (kaynak, parlak nokta, huzme yok; ön plandan açık).
  // Ağaçlar CANLI ve altın gövdeli: her gövde loblu bir tacın içine girer (açık lob kenarları, sarkan yaprak uçları, yakın taçlarda
  // meyve); çıplak direk / kesik gövde yok. İnci köşkler (içi boş inci çadır): alçak kaide halkası, kemerli kapı, opak sedef;
  // tepe süsü / hilal yok. Dere uzaktan yüzeyde süzülür, köşklerin eteğinden geçer ve zemin katmanının deresine eklenir.
  // Paralaks: dere ve çimen bu katmandan zemin katmanına (paralaks 1) kesintisiz geçer; filmdeki kamera itmesinde (x 540→636,
  // z 0.95→1.15) paralaks 0.6 eki ≈40 px kaydırıp dereyi koparıyordu. Bu yüzden katman paralaksı 1.0: ek her karede tam oturur.
  const arkaOf = (p) => p;
  // yapraklı taç: dışa bakan lob yanı açık, iç kovuklar koyu (kaynaksız ortam ışığı); kırık açık lob kenarları; alt loblarda sarkan yaprak uçları
  function crown(S, cx, cy, rx, ry, pal, seed, o = {}) {
    const R = rng(seed); const mr = Math.min(rx, ry); const lobes = [];
    const n = o.n ?? clamp(Math.round((rx + ry) / 15), 5, 18);
    for (let i = 0; i < n; i++) { const a = ((i + R() * 0.5) / n) * TAU; const lr = mr * lerp(0.36, 0.52, R()); lobes.push({ x: cx + Math.cos(a) * (rx - lr * 0.72), y: cy + Math.sin(a) * (ry - lr * 0.72), r: lr, out: 1 }); }
    for (let i = 0; i < Math.max(1, Math.round(n / 4)); i++) { const a = R() * TAU, u = R() * 0.35; lobes.push({ x: cx + Math.cos(a) * rx * u, y: cy + Math.sin(a) * ry * u, r: mr * lerp(0.45, 0.62, R()), out: 0 }); }
    lobes.sort((a, b) => a.out - b.out || a.y - b.y);
    const top = pal.length - 1;
    for (const L of lobes) {
      let ox = (L.x - cx) / rx, oy = (L.y - cy) / ry; const ol = Math.hypot(ox, oy) || 1; ox /= ol; oy /= ol;
      const base = L.out ? 0.22 : 0.08, amp = L.out ? 0.52 : 0.3;
      S.region(circ(L.x, L.y, L.r), { ramp: pal, shade: (x, y) => clamp(base + amp * ((((x - L.x) * ox + (y - L.y) * oy) / L.r) * 0.5 + 0.5)), dir: (x, y) => Math.atan2(y - L.y, x - L.x) + Math.PI / 2 + (R() - 0.5) * 0.7,
        len: [Math.max(3, L.r * 0.3), Math.max(5, L.r * 0.62)], wid: [clamp(L.r * 0.12, 2, 9), clamp(L.r * 0.2, 3, 13)], cover: 2.3, jitter: 0, noise: 0.05, broken: 0.05, bbox: [L.x - L.r - 1, L.y - L.r - 1, L.x + L.r + 1, L.y + L.r + 1], rim: false });
      if (!L.out) continue;
      const a0 = Math.atan2(oy, ox); const m = Math.max(3, Math.round(L.r / 5));
      for (let j = 0; j < m; j++) { if (R() < 0.18) continue; const a = a0 + (j / (m - 1) - 0.5) * 2.3; const rr = L.r * 0.86; stroke(S, L.x + Math.cos(a) * rr, L.y + Math.sin(a) * rr, a + Math.PI / 2, L.r * 0.42, clamp(L.r * 0.13, 1.3, 6), o.edge ?? pal[top], { alpha: 0.9 }); }
      if (o.leaves === false) continue;
      const nl = Math.max(2, Math.round(L.r / 8));
      for (let j = 0; j < nl; j++) {
        const hang = oy > 0.3 && R() < 0.8; const a = hang ? Math.PI / 2 + (R() - 0.5) * 1.5 : a0 + (R() - 0.5) * 1.5;
        const ll = L.r * lerp(0.34, 0.55, R()) * (o.leafK ?? 1); const la = hang ? Math.PI / 2 + (R() - 0.5) * 0.7 : a + (R() - 0.5) * 0.5;
        const px = L.x + Math.cos(a) * L.r * 0.9 + Math.cos(la) * ll * 0.38, py = L.y + Math.sin(a) * L.r * 0.9 + Math.sin(la) * ll * 0.38;
        leaf(S, px, py, la, ll, ll * 0.42, pal[clamp(top - Math.floor(R() * 3), 0, top)], { height: false });
      }
    }
    // yakın taçlarda el uzanacak meyve kümeleri (alt loblardan sarkar)
    if (o.fruit) {
      const bottoms = lobes.filter((L) => L.out && (L.y - cy) / ry > 0.2);
      for (let j = 0; j < o.fruit.n && bottoms.length; j++) {
        const L = bottoms[Math.floor(R() * bottoms.length)]; const fr = o.fruit.r * (0.85 + R() * 0.3);
        const fx = L.x + (R() - 0.5) * L.r * 0.9, fy = L.y + L.r * (0.6 + R() * 0.28); const pal = o.fruit.pals[j % o.fruit.pals.length];
        S.line([[fx + 2, fy - fr * 2.2], [fx, fy - fr * 0.7]], Math.max(1.3, fr * 0.18), '#8A6A3A', { edge: false });
        leaf(S, fx + fr * 0.9, fy - fr * 1.4, -0.5, fr * 1.5, fr * 0.65, pal === PAL.ruby ? '#2B7148' : '#327A4C', { height: false });
        grape(S, fx, fy, fr, pal, { amb: 0.16, rimP: 0.3 });
        if (pal === PAL.ruby) fillP(S, ellipsePath(fx, fy + fr * 0.9, fr * 0.28, fr * 0.14), '#5A1A20', { height: false, alpha: 0.9 });
      }
    }
  }
  function paintArka() {
    const w = 1320, h = 1380, k = 1; const S = Paint.sprite(w, h, { seed: 8001, k }); const r = S.r;
    const X = (x) => x + 120, Y = (y) => y + 120; const T = ([x, y]) => [X(x), Y(y)];
    const HZ = Y(760);
    // 1) fon: düz basamaklı katlar (nane-adaçayı → soluk nane → inci → şeftali → açık şeftali), ufka doğru açılır
    const BG = [[-200, '#A8C6B5'], [505, '#BCD3C4'], [596, '#D0D9CB'], [670, '#E1D9CB'], [730, '#ECDFD0']];
    const bEdge = (i, x) => (i === 0 ? -1e9 : Y(BG[i][0]) + 7 * Math.sin(x * 0.0105 + i * 1.7) + 4 * Math.sin(x * 0.029 + i * 0.6));
    for (let i = 0; i < BG.length; i++) { const p = new Path2D(); p.moveTo(0, Math.max(0, bEdge(i, 0))); for (let x = 0; x <= w; x += 16) p.lineTo(x, Math.max(0, bEdge(i, x))); p.lineTo(w, HZ + 3); p.lineTo(0, HZ + 3); p.closePath(); S.x.fillStyle = BG[i][1]; S.x.fill(p); }
    const bgI = (x, y) => { let i = 0; for (let j = 1; j < BG.length; j++) if (y >= bEdge(j, x)) i = j; return i; };
    field(S, { bbox: [-40, Y(330), w + 40, HZ + 2], ramp: BG.map((b) => b[1]), shade: (x, y) => (bgI(x, y) + 0.5) / BG.length, dir: 0, dirJit: 0.035, len: [90, 200], wid: [10, 18], cover: 1.25, noise: 0.01, broken: 0, lJit: 0.025, max: 2400 });
    // 2) çimen: basamaklı bantlar (ufukta açık, öne doğru derin); y≈870–960 bandı zemin katmanının üst tonuyla aynı
    const LW = [[760, '#94C68C'], [776, '#88BF81'], [797, '#7CB676'], [826, '#6EAC6C'], [862, '#5FA163'], [960, '#579A5C'], [1060, '#4F9156'], [1170, '#478850']];
    const lwEdge = (i, x) => Y(LW[i][0]) + (i ? 3 * Math.sin(x * 0.02 + i) + 2 * Math.sin(x * 0.051 + i * 2) : 0);
    for (let i = 0; i < LW.length; i++) { const p = new Path2D(); p.moveTo(0, lwEdge(i, 0)); for (let x = 0; x <= w; x += 16) p.lineTo(x, lwEdge(i, x)); p.lineTo(w, h); p.lineTo(0, h); p.closePath(); S.x.fillStyle = LW[i][1]; S.x.fill(p); }
    const lwI = (x, y) => { let i = 0; for (let j = 0; j < LW.length; j++) if (y >= lwEdge(j, x)) i = j; return i; };
    field(S, { bbox: [-40, HZ, w + 40, h], ramp: LW.map((b) => b[1]), shade: (x, y) => (lwI(x, y) + 0.5) / LW.length, dir: 0, dirJit: 0.06, len: [50, 120], wid: [8, 14], size: (x, y) => 0.4 + 0.6 * clamp((y - HZ) / 300), cover: 1.5, noise: 0.01, broken: 0.03, max: 2400 });
    // altın gövde (pus oranı = uzaklık); gövdenin ucu ve iki çatalı TACIN İÇİNDE biter (taç sonra çizilir)
    const trunk = (x, yBot, yTop, wd, haze) => {
      const hz = (c) => mix(c, '#B9CFC0', haze); const pal = PAL.gold.map(hz); const crest = hz('#F1CB60'), top2 = hz('#FCE9A8');
      const pts = crPts([[x - wd * 0.1, yBot], [x + wd * 0.14, lerp(yBot, yTop, 0.4)], [x - wd * 0.06, lerp(yBot, yTop, 0.75)], [x + wd * 0.04, yTop]], 5);
      fillP(S, ellipsePath(x, yBot + 1, wd * 1.1, Math.max(1.5, wd * 0.18)), hz('#2E5E46'), { alpha: 0.7, height: false });
      limb(S, pts, wd * 1.12, wd * 0.72, { pal, rim: haze < 0.3 ? { w: 1, alpha: 0.6 } : false, crest, top2, top: wd > 14 });
      if (wd > 4) { const sg = (Math.round(x) % 2) ? 1 : -1; const fy = lerp(yBot, yTop, 0.7);
        limb(S, crPts([[x, fy], [x - sg * wd * 1.4, yTop - wd * 0.3], [x - sg * wd * 2.5, yTop - wd * 1.3]], 5), wd * 0.55, wd * 0.3, { pal, rim: false, crest, top: false });
        limb(S, crPts([[x, fy + wd * 0.6], [x + sg * wd * 1.2, yTop + wd * 0.1], [x + sg * wd * 2.1, yTop - wd * 1.0]], 5), wd * 0.45, wd * 0.25, { pal, rim: false, crest, top: false }); }
    };
    const tree = (x, yBot, crownY, rx, ry, wd, haze, pal, seed, o = {}) => {
      trunk(x, yBot, crownY + ry * 0.35, wd, haze);
      crown(S, x + (o.dx ?? 0), crownY, rx, ry, pal.map((c) => mix(c, '#B9CFC0', haze * 0.5)), seed, { edge: o.edge ? mix(o.edge, '#D3E2D6', haze * 0.5) : undefined, ...o });
    };
    // 3) uzak sıra: ufukta küçük ama bütün ağaçlar (kısa altın gövde + loblu taç)
    const FAR = ['#6F9883', '#7FA692', '#90B4A1', '#A3C2B0'];
    { const R = rng(71); for (let i = 0; i < 15; i++) { const x = X(lerp(-60, 1140, (i + 0.25 + R() * 0.5) / 15)); const rr = 16 + R() * 10; tree(x, HZ + 3 + R() * 3, HZ - 12 - rr * 0.85, rr * 1.15, rr, 3.4 + R() * 1.4, 0.5, FAR, 300 + i, { n: 6, leaves: false, edge: '#BCD3C4' }); } }
    // 4) orta sıra: bütün taçlı ağaçlar (gövdeleri tahtların ardında kalır, taçları tahtların üstünde görünür)
    const MID = ['#3A6A57', '#477965', '#578A74', '#6B9C84', '#86B199'];
    for (const [x, cyw, rx, ry, wd, sd] of [[150, 642, 74, 54, 9, 401], [338, 652, 64, 48, 8, 402], [420, 700, 30, 23, 5, 403], [694, 690, 36, 27, 5, 404], [806, 640, 74, 55, 9, 405], [1000, 652, 66, 50, 8, 406]]) {
      const haze = rx < 40 ? 0.4 : 0.26; tree(X(x), Y(rx < 40 ? 776 : 792), Y(cyw), rx, ry, wd, haze, MID, sd, { edge: '#A2C5AC', leafK: 0.8 });
    }
    // 5) dere (yüzeyde): uzaktan süzülür, iki inci köşkün eteğinden geçer; alt ucu zemin katmanının altında kalır
    { const B = brookGeom(); const idx = []; for (let i = 0; i < B.c.length; i++) if (B.c[i][1] <= 1010) idx.push(i);
      const Lp = idx.map((i) => T(arkaOf(B.L[i]))), Rp = idx.map((i) => T(arkaOf(B.R[i]))), C = idx.map((i) => T(arkaOf(B.c[i])));
      const bp = poly([...Lp, ...Rp.slice().reverse()]);
      S.x.save(); S.x.globalAlpha = 0.55; S.x.strokeStyle = '#4C8C56'; S.x.lineWidth = 3; S.x.lineJoin = 'round'; S.x.stroke(bp); S.x.restore();
      fillP(S, bp, WR[4], { h: 132 });
      const near = (x, y) => { let bi = 0, bd = 1e12; for (let j = 0; j < C.length; j++) { const dx = C[j][0] - x, dy = C[j][1] - y; const d = dx * dx + dy * dy; if (d < bd) { bd = d; bi = j; } } return [bi, Math.sqrt(bd)]; };
      field(S, { bbox: bboxOf([...Lp, ...Rp]), path: bp, ramp: WR, shade: (x, y) => { const [j, d] = near(x, y); return brookV(clamp(d / (B.hw[idx[j]] || 1)), B.c[idx[j]][1]); }, dir: (x, y) => B.ang[idx[near(x, y)[0]]] + (r() - 0.5) * 0.12, len: [10, 30], wid: [2.2, 4.6], size: (x, y) => 0.45 + 0.55 * clamp((y - HZ) / 180), cover: 3.2, noise: 0.02, broken: 0.03, max: 1500 });
      for (let j = 0; j < idx.length; j += 3) { const i = idx[j]; if (r() < 0.3) continue; const p = T(arkaOf(lerp2(B.c[i], B.L[i], (r() - 0.5) * 0.8))); stroke(S, p[0], p[1], B.ang[i], 6 + (p[1] - HZ) * 0.12, 1.2 + (p[1] - HZ) * 0.01, '#E8F8F3', { alpha: 0.6, height: false }); }
      for (let j = 6; j < idx.length; j += 7) for (const P of [Lp, Rp]) { if (r() < 0.6) continue; const q = P[j]; const rr = 0.8 + (q[1] - HZ) * 0.011; fillP(S, circ(q[0] + (r() - 0.5) * 4, q[1] + (r() - 0.5) * 2, rr), r() < 0.15 ? PAL.ruby[3] : '#EEE9EE', { h: 172 }); }
    }
    // 6) inci köşkler (içi boş inci çadır): iki basamaklı alçak kaide, kemerli kasnak (ortada açık kapı, yanlarda kör kemer),
    // altın korniş halkası, üstte opak sedef kubbe (meridyen boyunca pembe / nane / lavanta / krem); tepe süsü / hilal yok
    const dome = (wx, wb, R0, haze) => {
      const cx = X(wx), base = Y(wb); const hz = (c) => mix(c, '#C8D9CD', haze);
      const PP = ['#7A6C8C', '#988AA6', '#B6A7BB', '#D1C1CA', '#E7D9D6', '#F5EBE4', '#FFF8F1'].map(hz);
      const G = PAL.gold.map(hz); const e = 0.06; // elips basıklığı (göz hizasına yakın)
      // drum / basamak: ön yüzü eğri bant (cx, yTop..yBot, yarıçap rw)
      const band = (rw, y0, y1) => { const p = new Path2D(); p.moveTo(cx - rw, y0); p.lineTo(cx - rw, y1); p.ellipse(cx, y1, rw, rw * e, 0, Math.PI, 0, true); p.lineTo(cx + rw, y0); p.ellipse(cx, y0, rw, rw * e, 0, 0, Math.PI, true); p.closePath(); return p; };
      const cyl = (rw) => (x) => clamp(0.82 - 0.6 * Math.pow(Math.abs(x - cx) / rw, 2) - 0.05 * ((x - cx) / rw));
      fillP(S, ellipsePath(cx, base + 1, R0 * 1.42, Math.max(2, R0 * 0.1)), hz('#2D5C45'), { alpha: 0.72, height: false });
      // kaide: geniş alt basamak + dar üst basamak, altın kenar
      const s1 = R0 * 0.09, s2 = R0 * 0.08; const rw1 = R0 * 1.3, rw2 = R0 * 1.16, rwD = R0 * 1.0;
      const y1 = base - s1, y2 = y1 - s2, hD = R0 * 0.5, y3 = y2 - hD;
      for (const [rw, ya, yb] of [[rw1, y1, base], [rw2, y2, y1]]) {
        S.region(band(rw, ya, yb), { ramp: PP.slice(1, 6), shade: cyl(rw), dir: 0, len: [Math.max(4, R0 * 0.2), Math.max(6, R0 * 0.4)], wid: [Math.max(1.5, (yb - ya) * 0.4), Math.max(2.5, (yb - ya) * 0.6)], cover: 2.6, bbox: [cx - rw - 2, ya - rw * e - 2, cx + rw + 2, yb + rw * e + 2], rim: false });
        const pts = []; for (let i = 0; i <= 24; i++) { const a = Math.PI - (i / 24) * Math.PI; pts.push([cx + Math.cos(a) * rw, ya + Math.sin(a) * rw * e]); } S.line(pts, Math.max(1, R0 * 0.035), G[3], { edge: false });
      }
      // kasnak (drum): inci duvar
      S.region(band(rwD, y3, y2), { ramp: PP.slice(1, 7), shade: cyl(rwD), dir: Math.PI / 2, dirJit: 0.1, len: [Math.max(3, hD * 0.35), Math.max(5, hD * 0.6)], wid: [Math.max(2, R0 * 0.08), Math.max(3, R0 * 0.12)], cover: 2.6, bbox: [cx - rwD - 2, y3 - rwD * e - 2, cx + rwD + 2, y2 + rwD * e + 2], rim: false });
      // kör kemerler (silindir üstünde daralan) + ortada açık kapı
      const arch = (ax, aw, ah, yb) => { const p = new Path2D(); const r2 = aw / 2; p.moveTo(ax - r2, yb); p.lineTo(ax - r2, yb - ah + r2); p.arc(ax, yb - ah + r2, r2, Math.PI, TAU); p.lineTo(ax + r2, yb); p.closePath(); return p; };
      for (const u of [-0.72, -0.4, 0.4, 0.72]) { const ax = cx + u * rwD; const aw = R0 * 0.2 * Math.sqrt(1 - u * u); const yb = y2 - hD * 0.12 + Math.abs(u) * 0; S.x.save(); S.x.strokeStyle = G[2]; S.x.globalAlpha = 0.85; S.x.lineWidth = Math.max(0.8, R0 * 0.025); S.x.stroke(arch(ax, aw, hD * 0.7, yb)); S.x.restore(); fillP(S, arch(ax, aw * 0.7, hD * 0.62, yb - 0.5), hz('#B8A8BC'), { h: 140, alpha: 0.7 }); }
      const dw = R0 * 0.3, dh = hD * 0.84, dyb = y2 + 0.5;
      fillP(S, arch(cx, dw + Math.max(2.2, R0 * 0.09), dh + Math.max(1.6, R0 * 0.06), dyb), G[3], { h: 176 });
      fillP(S, arch(cx, dw + Math.max(1, R0 * 0.04), dh + Math.max(0.8, R0 * 0.03), dyb), hz('#F6EEE8'), { h: 186 });
      fillP(S, arch(cx, dw, dh, dyb), hz('#544463'), { h: 108 });
      S.x.save(); S.x.clip(arch(cx, dw, dh, dyb)); S.x.globalAlpha = 0.7; S.x.fillStyle = hz('#7A6272'); S.x.fillRect(cx - dw, dyb - dh * 0.28, dw * 2, dh * 0.28); S.x.restore();
      // korniş: altın halka (kubbe oturağı) + seyrek inci
      { const pts = []; for (let i = 0; i <= 28; i++) { const a = Math.PI - (i / 28) * Math.PI; pts.push([cx + Math.cos(a) * rwD * 1.04, y3 + Math.sin(a) * rwD * e]); } S.line(pts, Math.max(1.6, R0 * 0.07), G[3], { edge: false }); S.line(pts.map(([x, y]) => [x, y - Math.max(0.6, R0 * 0.02)]), Math.max(0.8, R0 * 0.025), G[4], { edge: false });
        for (let i = 1; i < 10; i++) { const a = Math.PI - (i / 10) * Math.PI; bead(S, cx + Math.cos(a) * rwD * 1.04, y3 + Math.sin(a) * rwD * e + Math.max(1, R0 * 0.045), Math.max(0.8, R0 * 0.03), hz(PAL.pearl[4])); } }
      // kubbe: opak sedef (önden yumuşak ortam; kenar lavanta), meridyen yönünde darbeler ve yanardöner şeritler
      const ry = R0 * 1.06, yb2 = y3 - 0.5;
      const dp = new Path2D(); dp.moveTo(cx - R0 * 0.98, yb2); dp.ellipse(cx, yb2, R0 * 0.98, ry, 0, Math.PI, TAU); dp.closePath();
      const dsh = (x, y) => { const nx = (x - cx) / R0, ny = (y - yb2) / ry; const nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny)); return clamp(0.14 + 0.8 * Math.pow(nz, 0.7) - 0.05 * nx); };
      const mer = (x, y) => Math.atan2(y - (yb2 + ry * 0.4), (x - cx) * 0.9) ; // meridyenler alt odaktan yelpazelenir
      S.region(dp, { ramp: PP, shade: dsh, dir: (x, y) => mer(x, y) + (r() - 0.5) * 0.12, len: [Math.max(4, R0 * 0.3), Math.max(6, R0 * 0.6)], wid: [Math.max(2.5, R0 * 0.11), Math.max(3.5, R0 * 0.17)], cover: 2.6, noise: 0.01, broken: 0.03, bbox: [cx - R0 - 2, yb2 - ry - 2, cx + R0 + 2, yb2 + 2], rim: false });
      S.x.save(); S.hx.save(); S.x.clip(dp); S.hx.clip(dp);
      const NC = ['#F4C6D4', '#C2EBD8', '#D4C8F4', '#FAE2C4'].map((c) => mix(c, '#D8E4DA', haze * 0.6));
      for (let j = 0; j < 9; j++) { const u = -0.86 + j * 0.215; const pts = []; for (let i = 0; i <= 10; i++) { const v = i / 10; const lat = v * Math.PI / 2 * 0.96; pts.push([cx + u * R0 * Math.cos(lat), yb2 - ry * Math.sin(lat)]); }
        for (let i = 0; i < 3; i++) { const a = pts[i * 3], b2 = pts[i * 3 + 3]; stroke(S, (a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2, Math.atan2(b2[1] - a[1], b2[0] - a[0]), Math.hypot(b2[0] - a[0], b2[1] - a[1]) * 1.15, Math.max(2, R0 * 0.12 * Math.sqrt(1 - u * u)), NC[(j + i) % 4], { alpha: 0.4 }); } }
      stroke(S, cx - R0 * 0.2, yb2 - ry * 0.55, -1.2, R0 * 0.42, Math.max(2, R0 * 0.1), hz('#FFF7EE'), { alpha: 0.5 });
      S.x.globalAlpha = 0.28; S.x.fillStyle = hz('#5E5878'); S.x.fillRect(cx - R0, yb2 - ry * 0.06, 2 * R0, ry * 0.06);
      S.x.restore(); S.hx.restore();
    };
    dome(500, 770, 15, 0.42); dome(606, 802, 46, 0.06);
    // derenin iki yanında seyrek küçük çiçekler
    for (let i = 0; i < 18; i++) { const x = X(445 + r() * 200), y = Y(834 + r() * 66); const t = r(); fillP(S, circ(x, y, 1.1 + r() * 0.9), t < 0.55 ? '#F3ECEF' : '#E2668C', { h: 168 }); }
    // 7) yakın ağaçlar: kalın altın gövde, geniş taç (üstü köşkün yaprak örtüsüne karışır), alt loblarında meyve
    const NEAR = ['#163F33', '#1E4D3D', '#295D47', '#376F52', '#4A835C', '#64995F'];
    trunk(X(130), Y(905), Y(470), 34, 0.1);
    crown(S, X(122), Y(408), 205, 124, NEAR, 501, { edge: '#86B56A', fruit: { n: 7, r: 10, pals: [PAL.ruby, PAL.lote, PAL.ruby] } });
    trunk(X(972), Y(905), Y(452), 46, 0.08);
    crown(S, X(962), Y(382), 215, 132, NEAR, 502, { edge: '#86B56A', fruit: { n: 7, r: 10.5, pals: [PAL.lote, PAL.ruby, PAL.dateY] } });
    return { canvas: S.finish({ emboss: 0.4 }), px: 0, py: 0, k: 1 };
  }

  // ---------------------------------------------------------------- 10) z-sarkan-dal: sağ kenardan uzanan, üzüm salkımı ve iki narla yüklü ön dal
  // Pivot = dalın çerçeve dışındaki kökü (dünya 1170, 400). lowerRot (−0.26) dalı aşağı indirir: salkım ≈70 px iner, sağdaki tahta yaklaşır.
  // z-dal-bos: aynı dal, öndeki nar olmadan; z-dal-nar: o nar (pivot = sapın dala bağlandığı nokta) — "koparılan meyvenin yerine yenisi" için.
  const DAL = { x0: 700, y0: 300, w: 540, h: 530, k: 1.5, px: 1170, py: 400 };
  const NAR = { x0: 920, y0: 414, w: 112, h: 142, ax: 980, ay: 424 };
  function paintNar() {
    const k = DAL.k; const S = Paint.sprite(Math.round(NAR.w * k), Math.round(NAR.h * k), { seed: 8191, k });
    const P = (x, y) => [(x - NAR.x0) * k, (y - NAR.y0) * k];
    S.line(crPts([P(980, 424), P(978, 440), P(974, 458)], 4), 7 * k, PAL.gold[3], { w1: 5 * k, edge: false });
    pomegranate(S, ...P(972, 496), 40 * k, { crownAng: Math.PI / 2 + 0.18, seed: 84 });
    return S;
  }
  function paintDal(withFruit) {
    const k = DAL.k, w = Math.round(DAL.w * k), h = Math.round(DAL.h * k); const S = Paint.sprite(w, h, { seed: 8101, k }); const r = S.r;
    const P = (x, y) => [(x - DAL.x0) * k, (y - DAL.y0) * k];
    const CAN = ['#06201D', '#0A2C26', '#0F3A30', '#164A38', '#1F5C40', '#2C7048', '#43874F', '#6AA458'];
    // köke doğru yaprak buketi (sağ kenar, arka)
    for (let i = 0; i < 26; i++) { const a = r() * TAU; const u = 10 + r() * 70; const p = P(1180 + Math.cos(a) * u, 392 + Math.sin(a) * u * 0.6); leaf(S, p[0], p[1], a + (r() - 0.5) * 0.6, 40 + r() * 16, 15 + r() * 5, CAN[1 + Math.floor(r() * 4)]); }
    const main = crPts([P(1250, 372), P(1170, 398), P(1100, 410), P(1030, 417), P(960, 424), P(905, 432), P(866, 446)], 6);
    vineLeaf(S, ...P(930, 410), 46 * k, -0.6, { seed: 81, dark: true });
    vineLeaf(S, ...P(1080, 396), 40 * k, -1.4, { seed: 82, dark: true });
    limb(S, main, 32 * k, 11 * k);
    for (let i = 0; i < 16; i++) { const t = 0.08 + r() * 0.85; const p = main[Math.floor(t * (main.length - 1))]; const a = (r() < 0.5 ? -1 : 1) * (0.6 + r() * 0.9) - 0.4; leaf(S, p[0] + Math.cos(a) * 24 * k, p[1] + Math.sin(a) * 24 * k, a, 36 + r() * 12, 14 + r() * 4, CAN[2 + Math.floor(r() * 5)], { vein: CAN[1] }); }
    // arka nar (kısa sap)
    S.line(crPts([P(1040, 417), P(1044, 432), P(1046, 450)], 4), 7 * k, PAL.gold[3], { w1: 5 * k, edge: false });
    pomegranate(S, ...P(1048, 488), 38 * k, { crownAng: Math.PI / 2 - 0.2, seed: 83 });
    // ağır mor üzüm salkımı (dinlenme pozunda alt ucu hafif sola; alçalınca dikleşip sağa döner)
    S.line(crPts([P(884, 438), P(876, 454), P(870, 470)], 4), 8 * k, PAL.gold[3], { w1: 6 * k, edge: false, rim: { w: 1, alpha: 0.7 } });
    grapeCluster(S, ...P(870, 466), 170 * k, 272 * k, 15 * k, PAL.violet, 85, { stem: false, rot: 0.08 });
    vineLeaf(S, ...P(892, 454), 38 * k, 2.3, { seed: 86 });
    for (let i = 0; i < 6; i++) { const p = P(880 + (r() - 0.5) * 60, 450 + (r() - 0.5) * 12); const a = -Math.PI / 2 + (r() - 0.5) * 2.2; leaf(S, p[0], p[1], a, 30 + r() * 8, 12, CAN[4 + Math.floor(r() * 4)], { vein: CAN[1] }); }
    for (let i = 0; i < 14; i++) { const a = r() * TAU; const u = 8 + r() * 50; const p = P(1176 + Math.cos(a) * u, 396 + Math.sin(a) * u * 0.6); leaf(S, p[0], p[1], a + (r() - 0.5) * 0.6, 40 + r() * 14, 15 + r() * 4, CAN[3 + Math.floor(r() * 5)], { vein: CAN[1] }); }
    // öndeki nar en son: z-dal-bos'ta yok, z-dal-nar ile aynı piksel
    if (withFruit) {
      const F = paintNar(); const ox = (NAR.x0 - DAL.x0) * k, oy = (NAR.y0 - DAL.y0) * k;
      S.x.drawImage(F.c, ox, oy);
      const t = makeCanvas(F.w, F.h); const tx = t.getContext('2d'); tx.drawImage(F.hc, 0, 0); tx.globalCompositeOperation = 'destination-in'; tx.drawImage(F.c, 0, 0);
      S.hx.drawImage(t, ox, oy);
    }
    return { canvas: S.finish({ emboss: 0.5 }), px: (DAL.px - DAL.x0) * k, py: (DAL.py - DAL.y0) * k, k };
  }

  // ---------------------------------------------------------------- 11) z-gul: gül kümesi (dikensiz) ; z-inci: inci ve yakut çakıllar
  function paintGul() {
    const k = 1.5, w = Math.round(170 * k), h = Math.round(140 * k); const S = Paint.sprite(w, h, { seed: 8201, k }); const r = S.r;
    const P = (x, y) => [x * k, y * k];
    for (let i = 0; i < 26; i++) { const a = -Math.PI * (0.05 + r() * 0.9); const u = 20 + r() * 50; const p = P(85 + Math.cos(a) * u * 1.2, 118 + Math.sin(a) * u); leaf(S, p[0], p[1], a + (r() - 0.5) * 0.5, 26 + r() * 10, 12 + r() * 4, PAL.leaf[1 + Math.floor(r() * 4)], { vein: PAL.leaf[0] }); }
    const roses = [[62, 70, 24, PAL.rose], [108, 62, 27, ['#5E0A26', '#8E1638', '#B42548', '#D24B66', '#E87C90', '#F6B4C0', '#FFE6EA']], [86, 96, 22, ['#B88E9C', '#D3AEBA', '#E8CCD4', '#F5E3E7', '#FBF1F3', '#FFFFFF', '#FFFFFF']], [138, 92, 18, PAL.rose], [36, 98, 17, ['#5E0A26', '#8E1638', '#B42548', '#D24B66', '#E87C90', '#F6B4C0', '#FFE6EA']]];
    roses.forEach(([x, y, rr, pal], i) => rose(S, ...P(x, y), rr * k, pal, 300 + i));
    for (let i = 0; i < 8; i++) { const a = -Math.PI * (0.1 + r() * 0.8); const u = 40 + r() * 30; const p = P(85 + Math.cos(a) * u * 1.25, 120 + Math.sin(a) * u * 0.55); leaf(S, p[0], p[1], a, 24 + r() * 8, 11, PAL.leaf[3 + Math.floor(r() * 3)], { vein: PAL.leaf[1] }); }
    return { canvas: S.finish({ emboss: 0.5 }), px: 85 * k, py: 130 * k, k };
  }
  function paintInci() {
    const k = 1.5, w = Math.round(90 * k), h = Math.round(52 * k); const S = Paint.sprite(w, h, { seed: 8301, k }); const r = S.r;
    const P = (x, y) => [x * k, y * k];
    const items = [[22, 30, 11, 'p'], [46, 22, 7, 'r'], [64, 32, 12, 'p'], [38, 38, 8, 'p'], [76, 20, 7, 'p']];
    for (const [x, y, rr, t] of items) {
      const [cx, cy] = P(x, y); const R = rr * k;
      fillP(S, ellipsePath(cx + R * 0.15, cy + R * 0.7, R * 0.95, R * 0.3), '#1E3E52', { alpha: 0.35, height: false });
      if (t === 'p') { S.region(circ(cx, cy, R), { ramp: PAL.pearl.slice(1), shade: sph(cx - R * 0.3, cy - R * 0.4, R * 1.2, 0.2), dir: (px, py) => Math.atan2(py - cy, px - cx) + Math.PI / 2, len: [rr * 0.6, rr * 1.1], wid: [rr * 0.3, rr * 0.5], cover: 3, bbox: [cx - R - 1, cy - R - 1, cx + R + 1, cy + R + 1], rim: false }); stroke(S, cx + R * 0.25, cy + R * 0.3, 0.7, rr * 0.7, rr * 0.25, PAL.nacre[r() < 0.5 ? 0 : 1], { alpha: 0.7 }); stroke(S, cx - R * 0.35, cy - R * 0.4, -0.7, rr * 0.5, rr * 0.25, '#FFFFFF'); }
      else { const pal = PAL.ruby.map((c) => mix(c, '#6E9EA6', 0.22)); S.region(smoothPath(blobPts(cx, cy, R, R * 0.8, 10, 0.08, x)), { ramp: pal, shade: sph(cx - R * 0.3, cy - R * 0.4, R * 1.2, 0.1), dir: 0.6, len: [rr * 0.5, rr * 0.9], wid: [rr * 0.3, rr * 0.45], cover: 3, bbox: [cx - R - 1, cy - R - 1, cx + R + 1, cy + R + 1], rim: false }); stroke(S, cx - R * 0.3, cy - R * 0.35, -0.6, rr * 0.5, rr * 0.25, pal[5]); }
    }
    return { canvas: S.finish({ emboss: 0.5 }), px: w / 2, py: h / 2, k };
  }

  defSprite('z-arka', paintArka);
  defSprite('z-kanopi', paintKanopi);
  defSprite('z-kosk', paintKosk);
  defSprite('z-platform', paintPlatform);
  defSprite('z-hali', paintHali);
  defSprite('z-taht-sol', () => paintTaht(-1, 7101));
  defSprite('z-taht-sag', () => paintTaht(1, 7102));
  defSprite('z-tepsi', paintTepsi);
  defSprite('z-akvab', paintAkvab);
  defSprite('z-ibrik', paintIbrik);
  defSprite('z-on-kanopi', paintOnKanopi);
  defSprite('z-sarkan-dal', () => paintDal(true));
  defSprite('z-dal-bos', () => paintDal(false));
  defSprite('z-dal-nar', () => { const F = paintNar(); return { canvas: F.finish({ emboss: 0.5 }), px: (NAR.ax - NAR.x0) * DAL.k, py: (NAR.ay - NAR.y0) * DAL.k, k: DAL.k }; });
  defSprite('z-gul', paintGul);
  defSprite('z-inci', paintInci);

  // ---------------------------------------------------------------- yerleşim (arkadan öne); dünya = zoom 1'de ekran
  // takım SET ile ufuk noktasına göre ölçeklenir (derinlikte geri itilmiş); değerler yuvarlatılmış dünya koordinatı
  const R1 = (p) => p.map((v) => Math.round(v * 10) / 10);
  const cups = [[352, 1322], [742, 1316], [790, 1232]].map((p) => R1(setP(...p)));
  const ewer = R1(setP(256, 1306));
  const tray = (() => { const [x, y] = R1(setP(TEPSI.x, TEPSI.y)); return { x, y, RX: Math.round(TEPSI.RX * SET * 10) / 10, RY: Math.round(TEPSI.RY * SET * 10) / 10 }; })();
  const thL = R1(setP(215, 1180)), thR = R1(setP(865, 1180)), hali = R1(setP(540, 1330));
  const branch = { x: DAL.px, y: DAL.py, restRot: 0, lowerRot: -0.26,
    // yeniden biten meyve: dalın pivotuna göre (dönüş 0'da) dünya ofseti; sahne z-dal-bos + z-dal-nar çizer
    fruit: { name: 'z-dal-nar', bare: 'z-dal-bos', ax: NAR.ax - DAL.px, ay: NAR.ay - DAL.py } };
  const roses = [[60, 1848, 1], [178, 1874, 1], [1012, 1860, 1]];
  const pebbles = [[330, 1852, 0.9], [612, 1860, 1], [846, 1854, 0.85]];
  const layers = [
    { name: 'z-arka', x: -120, y: -120, parallax: 1.0 }, // dere zemin katmanına eklenir: kayma olmasın diye 1.0
    { name: 'z-kanopi', x: -120, y: -120, parallax: 1.05 },
    { name: 'z-kosk', x: -120, y: -120, parallax: 1.0 },
    { name: 'z-platform', x: -120, y: PLAT.y, parallax: 1.0 },
    ...pebbles.map(([x, y]) => ({ name: 'z-inci', x, y, parallax: 1.0 })),
    ...roses.map(([x, y]) => ({ name: 'z-gul', x, y, parallax: 1.0 })),
    { name: 'z-hali', x: hali[0], y: hali[1], parallax: 1.0 },
    { name: 'z-taht-sol', x: thL[0], y: thL[1], parallax: 1.0 },
    { name: 'z-taht-sag', x: thR[0], y: thR[1], parallax: 1.0 },
    { name: 'z-tepsi', x: tray.x, y: tray.y, parallax: 1.0 },
    // tek giriş: sahne bu katmanda ZIYAFET.cups'taki üç kadehi çizer (saydam gövde üst üste binmesin)
    { name: 'z-akvab', x: cups[0][0], y: cups[0][1], parallax: 1.0 },
    { name: 'z-ibrik', x: ewer[0], y: ewer[1], parallax: 1.0 },
    { name: 'z-on-kanopi', x: -120, y: -120, parallax: 1.05 },
    { name: 'z-sarkan-dal', x: branch.x, y: branch.y, parallax: 1.05 },
  ];
  // dal + yeniden biten meyve: rot = dal dönüşü; fs = meyve ölçeği (0 → 1 biter), fa = meyve saydamlığı
  function fruitPos(rot = 0) { const f = branch.fruit, c = Math.cos(rot), s = Math.sin(rot); return [branch.x + f.ax * c - f.ay * s, branch.y + f.ax * s + f.ay * c]; }
  function drawBranch(ctx, rot = 0, fs = 1, fa = 1) {
    drawSpr(ctx, spr('z-dal-bos'), branch.x, branch.y, 1, rot);
    if (fs > 0.001 && fa > 0.001) { const [x, y] = fruitPos(rot); drawSpr(ctx, spr('z-dal-nar'), x, y, fs, rot, fa); }
  }
  return {
    layers, cups, ewer, branch, tray,
    // ırmak sağdan sola akar (dere sağdan katılır, ağzı akış yönüne bakar)
    streamPath, streamDir: [-1, 0],
    roses, pebbles, fruitPos, drawBranch,
    PAL, CAM, proj, PLAT, ARCH, COLS, UPPER, bankTop, farBank, SET,
    // sınama için zemin geometrisi (dünya): derenin görünen kısmı ve yolluk dörtgenleri
    geom: () => ({ brook: brookPts(lawnTop(560) - 2), runners: [runnerQuad(-1), runnerQuad(1)], hali }),
  };
})();
