// s13 ve s15'in ortak dünyası: şafakta tepe, uzak dağlar, bulutlar, ön plan çiçekleri ve tepede duran büyük kum saati
// (ömür kavramının simgesi; R.hourglass ile s18'deki kum saatiyle birebir aynı görünüm). Dünya koordinatı 1080x1920.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const { seg, E, lerp, clamp, rgba, mix, shade, TAU, rng } = C;
const d = C.deg;

// ---------------- arka plan (önbellekli) ----------------
function hillTop(x) { // ön tepenin üst kenarı (adamın bastığı sırt)
  const u = x / C.W;
  return 1312 + Math.pow((u - 0.3) / 0.75, 2) * 120 + (C.noise1(u * 5, 17) - 0.5) * 10;
}
function bgCanvas() {
  return R.cached('s13:bg', C.W, C.H, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, C.W, C.H);
    // şafak göğü: çivit → mor → gül → mercan → şeftali
    const sky = R.skyCanvas('s13dawn', C.W, 1260, ['#2A2968', '#463C8C', '#774C97', '#C2689A', '#EC8C86', '#F8BC86', '#FCD8A0'],
      { seed: 1301, stops: [0, 0.17, 0.36, 0.56, 0.73, 0.88, 1], wMin: 20, wMax: 38, lMin: 90, lMax: 280, mixJitter: 0.06 });
    x.drawImage(sky, 0, 0);
    // ufukta güneş doğmadan önceki sıcak ışık (solda)
    P.glow(x, 140, 1150, 760, '#FFD9A0', 0.55);
    P.glow(x, 140, 1160, 300, '#FFF0C8', 0.5);
    // uzak dağlar (lavanta-pembe; şafak ışığı soldan, sol yamaçlar sıcak)
    const fr = rng(1302);
    const ridge = (xx) => { const u = xx / C.W; let y = 0, a = 1, f = 2.2; for (let k = 0; k < 4; k++) { const n = C.noise1(u * f + 3.1, 1302 + k); y += a * (1 - Math.abs(2 * n - 1)); a *= 0.5; f *= 2.1; } return 1150 - y * 150; };
    const farTop = []; for (let i = 0; i <= 90; i++) { const xx = (i / 90) * C.W; farTop.push([xx, ridge(xx)]); }
    const farPts = farTop.concat([[C.W, 1320], [0, 1320]]);
    const fp = P.pathOf(farPts);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 4; x.setLineDash([90, 50, 40, 70]); x.stroke(P.pathOf(farTop, false)); x.restore();
    x.save(); x.clip(fp); x.fillStyle = '#A884B2'; x.fillRect(0, 900, C.W, 420); x.restore();
    P.bandFill(x, fp, { x0: 0, y0: 960, x1: C.W, y1: 1320, w: C.W, h: 360 }, ['#C994B4', '#AA86B4', '#8C78AE'], { seed: 1303, wMin: 12, wMax: 22, lMin: 50, lMax: 160, angle: 0.02, mixJitter: 0.12 });
    // yamaç darbeleri: ışığa (sola) bakan yüzler sıcak pembe, öbürleri serin mor; darbeler yamaç boyunca aşağı
    x.save(); x.clip(fp);
    for (let i = 0; i < 220; i++) {
      const xx = fr.range(0, C.W), y0 = ridge(xx), slope = (ridge(xx + 8) - ridge(xx - 8)) / 16;
      // eğim < 0: sırt sağa doğru yükseliyor → yüz sola (ışığa) bakar
      const lit = slope < -0.12, shadow = slope > 0.12;
      if (!lit && !shadow) continue;
      const dn = fr.range(8, 70);                         // sırttan aşağı derinlik
      const sx = lit ? -1 : 1, nrm = Math.hypot(1, slope);
      const ux = sx / nrm, uy = Math.abs(slope) / nrm;    // yamaç boyunca aşağı yön
      const len = fr.range(22, 54);
      const cx0 = xx + ux * dn * 0.4, cy0 = y0 + 6 + dn;
      P.stroke(x, cx0 - ux * len * 0.5, cy0 - uy * len * 0.5, cx0 + ux * len * 0.5, cy0 + uy * len * 0.5, fr.range(7, 12), lit ? (fr.chance(0.5) ? '#F2B4AA' : '#E6A0AE') : (fr.chance(0.5) ? '#7C68A8' : '#8E76B0'), fr.int(1, 1e9), { detail: 0.4, taper1: 0.6 });
    }
    x.restore();
    // orta tepeler (serin mor-mavi, yumuşak)
    const mid = []; for (let i = 0; i <= 40; i++) { const u = i / 40; mid.push([u * C.W, 1192 + Math.sin(u * 4.6 + 0.9) * 24 + Math.sin(u * 10.5) * 7]); }
    const midPts = mid.concat([[C.W, 1400], [0, 1400]]);
    const mp = P.pathOf(midPts);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 4; x.setLineDash([120, 40, 60, 80]); x.stroke(P.pathOf(mid, false)); x.restore();
    x.save(); x.clip(mp); x.fillStyle = '#5E6498'; x.fillRect(0, 1140, C.W, 260); x.restore();
    P.bandFill(x, mp, { x0: 0, y0: 1160, x1: C.W, y1: 1400, w: C.W, h: 240 }, ['#8A80B0', '#6A6CA2', '#525C90'], { seed: 1305, wMin: 12, wMax: 22, lMin: 60, lMax: 200, angle: 0.03, mixJitter: 0.1 });
    // orta tepede koyu servi ve yuvarlak ağaç siluetleri (düz, serin ton)
    const midY = (xx) => 1192 + Math.sin(xx / C.W * 4.6 + 0.9) * 24 + Math.sin(xx / C.W * 10.5) * 7;
    const trees = [[600, 'c', 78], [636, 'c', 58], [700, 'r', 34], [812, 'c', 84], [846, 'c', 62], [930, 'r', 40], [990, 'c', 70], [120, 'r', 30], [168, 'c', 60]];
    for (const [tx, kind, sz] of trees) {
      const ty = midY(tx) + 10;
      if (kind === 'c') {
        const w = sz * 0.2;
        const pts = P.smoothPts([[tx, ty - sz], [tx + w * 0.5, ty - sz * 0.62], [tx + w * 0.55, ty - sz * 0.2], [tx + w * 0.2, ty], [tx - w * 0.2, ty], [tx - w * 0.55, ty - sz * 0.2], [tx - w * 0.5, ty - sz * 0.62]], true, 6);
        x.fillStyle = '#3F4479'; x.fill(P.pathOf(pts));
        x.save(); x.clip(P.pathOf(pts)); x.fillStyle = '#7468A0'; x.fill(P.pathOf(P.translatePts(pts, -w * 0.55, 0))); x.fillStyle = '#3F4479'; x.fill(P.pathOf(P.translatePts(pts, w * 0.25, 0))); x.restore();
      } else {
        const list = [P.blobPts(tx, ty - sz * 0.9, sz * 0.62, sz * 0.5, tx, 0.12, 20), P.blobPts(tx - sz * 0.35, ty - sz * 0.62, sz * 0.4, sz * 0.36, tx + 1, 0.12, 18), P.blobPts(tx + sz * 0.38, ty - sz * 0.6, sz * 0.42, sz * 0.36, tx + 2, 0.12, 18)];
        P.toneUnion(x, list, { base: '#464C82', dark: '#3A3F72', light: '#6C64A0', rim: false, seed: tx, shadowW: 0.08, lightW: 0.1, dabs: 0, highlights: 0, texture: 0.3, lightAng: -2.8 });
      }
    }
    // ön tepe (çimen; şafakta serin yeşil, sırtında sıcak ışık)
    const top = []; for (let i = 0; i <= 60; i++) { const xx = (i / 60) * C.W; top.push([xx, hillTop(xx)]); }
    const hillPts = top.concat([[C.W, C.H], [0, C.H]]);
    const hp = P.pathOf(hillPts);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 7; x.setLineDash([140, 50, 60, 90]); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(hp); x.fillStyle = '#4C8A5A'; x.fillRect(0, 1250, C.W, 700); x.restore();
    P.bandFill(x, hp, { x0: 0, y0: 1290, x1: C.W, y1: C.H, w: C.W, h: 630 }, ['#7DAE5E', '#5B9A58', '#3F7E52', '#2E6248', '#28503F'],
      { seed: 1306, stops: [0, 0.12, 0.35, 0.68, 1], wMin: 18, wMax: 34, lMin: 80, lMax: 260, angle: 0.035, mixJitter: 0.06 });
    // sırtta sıcak şafak ışığı darbeleri
    for (let i = 0; i < 26; i++) {
      const xx = fr.range(0, C.W), yy = hillTop(xx) + fr.range(6, 20);
      P.stroke(x, xx - 40, yy, xx + 40, yy + fr.range(-2, 2), fr.range(7, 12), fr.chance(0.5) ? '#B8C46A' : '#D9B47A', fr.int(1, 1e9), { detail: 0.4 });
    }
    // çimen dokusu: kısa dikey darbeler (ön planda büyük)
    for (let i = 0; i < 160; i++) {
      const xx = fr.range(0, C.W), y0 = hillTop(xx) + 20;
      const yy = lerp(y0, C.H, Math.pow(fr.next(), 0.8));
      const s = lerp(10, 34, (yy - 1300) / 620);
      P.stroke(x, xx, yy, xx + fr.range(-4, 4), yy - s, s * 0.22, fr.chance(0.5) ? '#2C5A44' : '#86B860', fr.int(1, 1e9), { detail: 0.3, taper1: 0.3 });
    }
  });
}
// kayan şafak bulutları
function dawnCloud(key, w, h, seed) {
  return R.cached('s13:cl' + key, w + 40, h + 40, (x) => {
    const r = rng(seed), list = [];
    const n = 5;
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1);
      const rr = h * r.range(0.32, 0.5) * (1 - Math.abs(u - 0.45) * 0.8);
      list.push(P.ellipsePts(20 + w * (0.1 + u * 0.8), 20 + h * 0.62 - rr * 0.4, rr * 1.7, rr, 28));
    }
    list.push(P.roundRectPts(20, 20 + h * 0.5, w, h * 0.32, h * 0.16));
    P.toneUnion(x, list, { base: '#B98AB8', dark: '#8468A8', light: '#FFC6A4', seed, lightAng: 2.2, shadowW: 0.1, lightW: 0.22, strokeAng: 0, texture: 0.35, dabs: 10, rimW: 3 });
    // alt kenarda sıcak ışık darbeleri
    for (let i = 0; i < 6; i++) { const xx = 20 + w * r.range(0.1, 0.9), yy = 20 + h * 0.78; P.stroke(x, xx - w * 0.12, yy, xx + w * 0.12, yy + r.range(-2, 2), h * 0.1, '#FFD6B0', r.int(1, 1e9), { detail: 0.4, taper1: 0.5 }); }
  });
}

// ---------------- ön plan çiçekleri ----------------
const FLOWERS = (() => {
  const r = rng(1370), out = [];
  const spots = [[70, 1690], [150, 1735], [40, 1760], [960, 1700], [1030, 1745], [890, 1752], [210, 1772]];
  spots.forEach(([x, y], i) => out.push({ x, y, s: r.range(30, 40), seed: 1371 + i, col: r.pick(['#FBF6FF', '#FFE3EE', '#FFF4D6']), stem: r.range(60, 110) }));
  return out;
})();
function flowers(ctx, t, open) {
  for (const f of FLOWERS) {
    const sway = Math.sin(t * 1.3 + f.seed) * 0.06;
    const top = [f.x + Math.sin(sway) * f.stem, f.y - f.stem];
    P.curveStroke(ctx, [[f.x, f.y + 40], [lerp(f.x, top[0], 0.5), lerp(f.y + 40, top[1], 0.5)], top], 5, '#3E7A48', f.seed, { bristles: 1 });
    R.leaf(ctx, f.x + 2, f.y + 10, 34, -2.1 + sway, f.seed + 3, { base: '#4E8F4E', dark: '#2A5A3E', light: '#8CC060' });
    const o = clamp(0.25 + 0.75 * open);
    R.flower(ctx, top[0], top[1], f.s * (0.7 + 0.3 * o), f.seed, { open: o, color: f.col, tilt: sway });
  }
}


// ---------------- kum saati ----------------
const HGL = { x: 724, s: 860 };
HGL.y = hillTop(HGL.x) + 6;
const HG_W = HGL.s * 0.62 * 1.16;
// grow: 0..1 yerden yükselerek belirme (tabandan ölçek), top: üst hazne doluluğu, flow: akış görünürlüğü
function drawHourglass(ctx, t, o = {}) {
  const g = o.grow ?? 1;
  if (g <= 0.001) return;
  const sy = E.outBack(clamp(g), 1.35), sx = lerp(0.6, 1, E.outCubic(clamp(g * 1.4)));
  // yere düşen yumuşak gölge
  ctx.save(); ctx.fillStyle = rgba('#1E2A3A', 0.25 * clamp(g * 2));
  ctx.beginPath(); ctx.ellipse(HGL.x - 30, HGL.y + 4, HG_W * 0.62 * sx, 18, 0, 0, TAU); ctx.fill(); ctx.restore();
  // tabanın altında çimenli küçük tümsek (sırt sağa doğru alçaldığı için taban havada kalmasın)
  ctx.save(); ctx.globalAlpha = clamp(g * 3); ctx.drawImage(moundSprite(), HGL.x - 420, HGL.y - 40); ctx.restore();
  ctx.save(); ctx.translate(HGL.x, HGL.y); ctx.scale(sx, sy); ctx.translate(-HGL.x, -HGL.y);
  R.hourglass(ctx, HGL.x, HGL.y, HGL.s, o.top ?? 1, t, { glow: o.glow ?? 0.35, flow: o.flow ?? 0, rim: true });
  ctx.restore();
}
function moundSprite() {
  return R.cached('s13:mound', 840, 200, (x) => {
    const top = []; for (let i = 0; i <= 40; i++) { const u = i / 40, xx = u * 840; const wx = HGL.x - 420 + xx; top.push([xx, Math.min(hillTop(wx) - (HGL.y - 40), 40 + 0) - Math.sin(u * Math.PI) * 0 + (u < 0.15 || u > 0.85 ? 0 : 0)]); }
    // tümsek: sağda sırtın düştüğü yeri doldurur
    const pts = []; for (let i = 0; i <= 40; i++) { const u = i / 40, xx = u * 840, wx = HGL.x - 420 + xx; const hy = hillTop(wx) - (HGL.y - 40); const my = 40 + 6 - Math.pow(Math.sin(u * Math.PI), 0.6) * 14; pts.push([xx, Math.min(hy, my)]); }
    for (let i = 40; i >= 0; i--) { const u = i / 40, xx = u * 840, wx = HGL.x - 420 + xx; pts.push([xx, hillTop(wx) - (HGL.y - 40) + 30]); }
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 5; x.setLineDash([90, 40, 50, 60]); x.stroke(P.pathOf(pts.slice(0, 41), false)); x.restore();
    x.save(); x.clip(P.pathOf(pts)); x.fillStyle = '#5E9C58'; x.fillRect(0, 0, 840, 200);
    P.bandFill(x, null, { x0: 0, y0: 20, x1: 840, y1: 200, w: 840, h: 180 }, ['#7DAE5E', '#5B9A58', '#3F7E52'], { seed: 1387, wMin: 14, wMax: 24, lMin: 60, lMax: 180, angle: 0.03, mixJitter: 0.08 });
    x.restore();
    void top;
  });
}
// üst haznede kum yüzeyinde parıltılar: amt 0..1, sweep 0..1 (soldan sağa geçen ışık)
function sandGlints(ctx, t, amt, sweep = -1, top = 1) {
  if (amt <= 0) return;
  const H = HGL.s, neck = HGL.y - H * 0.5, lvl = neck - H * 0.06 - top * H * 0.32;
  const r = rng(1388);
  for (let i = 0; i < 16; i++) {
    const u = r.range(-0.8, 0.8), dy = r.range(0.02, 0.28) * (1 - Math.abs(u) * 0.6);
    const x = HGL.x + u * H * 0.62 * 0.36 * (1 - dy * 1.4), y = lvl + 8 + dy * H;
    const tw = 0.5 + 0.5 * Math.sin(t * r.range(3, 6) + i * 1.7);
    const sw = sweep >= 0 ? Math.exp(-Math.pow(((u + 1) / 2 - sweep) * 5, 2)) : 0;
    const a = amt * clamp(tw * 0.55 + sw);
    if (a > 0.05) R.sparkle(ctx, x, y, r.range(7, 13) * (0.7 + 0.6 * sw), a, '#FFFBEA');
  }
}
// belirmede tabanda savrulan çimen kırıntıları ve taçyapraklar
function birthPuff(ctx, t, t0) {
  const k = seg(t, t0, t0 + 0.9);
  if (k <= 0 || k >= 1) return;
  const r = rng(1389);
  for (let i = 0; i < 22; i++) {
    const a = Math.PI + r.range(0.15, Math.PI - 0.15), sp = r.range(120, 340), g = 380;
    const tt = k * 0.9, x = HGL.x + Math.cos(a) * sp * tt * (r.chance(0.5) ? 1 : 0.8) + r.range(-HG_W * 0.4, HG_W * 0.4) * 0.5;
    const y = HGL.y - 6 + Math.sin(a) * sp * tt + g * tt * tt;
    if (y > HGL.y + 10) continue;
    const col = r.pick(['#86B860', '#5B9A58', '#FBF6FF', '#FFE3EE', '#D9B47A']);
    ctx.save(); ctx.globalAlpha = 1 - k; ctx.translate(x, y); ctx.rotate(t * r.range(4, 9) + i);
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, 0, r.range(4, 8), r.range(2, 3.5), 0, 0, TAU); ctx.fill(); ctx.restore();
  }
}

// kamera geri çekilince alt kenar boş kalmasın: zemin, aynalanmış çimenle 320 px aşağı uzatılır (x'te ±40 px)
const BG_PAD = 160;
function bgTall() {
  return R.cached('s13:bgTall2', C.W + 2 * BG_PAD, C.H + 320, (x) => {
    const b = bgCanvas(), P0 = BG_PAD;
    x.drawImage(b, P0, 0);
    // yanlar: kenar şeritlerinin aynası
    x.save(); x.translate(P0, 0); x.scale(-1, 1); x.drawImage(b, 0, 0, P0, C.H, 0, 0, P0, C.H); x.restore();
    x.save(); x.translate(P0 + C.W * 2, 0); x.scale(-1, 1); x.drawImage(b, C.W - P0, 0, P0, C.H, C.W - P0, 0, P0, C.H); x.restore();
    // alt: zemin aynası
    const full = x.canvas;
    x.save(); x.translate(0, C.H * 2); x.scale(1, -1); x.drawImage(full, 0, C.H - 320, C.W + 2 * P0, 320, 0, C.H - 320, C.W + 2 * P0, 320); x.restore();
  });
}
module.exports = { BG_PAD, bgTall, hillTop, bgCanvas, dawnCloud, FLOWERS, flowers, HGL, HG_W, drawHourglass, sandGlints, birthPuff };
