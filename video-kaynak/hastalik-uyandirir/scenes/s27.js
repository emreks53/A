// S27 — Kaynak (114.7–122.0 sn; s26'dan koyuya inip açılarak gelinir)
// Gün batımında göl kıyısında bir okuma köşesi: Risale-i Nur kitapları, açık Lem'alar (240. sayfa) ve pervazda
// Kur'an-ı Kerim (Blender Cycles ile fotoğraf gerçekçiliğinde işlendi, books/build_nook.py). Kamera çekimi gibi:
// katmanlar (temiz arka plan, tül perde, kitap yığını, çay takımı, açık kitap) kendi derinlikleriyle gerçek bir kızak
// (dolly) hareketiyle ters eşlenip üst üste konur; camın ardında sonsuz uzaklıkta, kıyıya doğru ilerleyen dalgalar ve
// güneş pırıltısı; perde rüzgârla salınır; kareye özgü gren. Kaynak yazısı:
//   Risale-i Nur / Lem’alar / Yirmi Beşinci Lem’a / 240. Sayfa
'use strict';
const fs = require('fs');
const path = require('path');
const C = require('../engine/core');
const G = require('../engine/gloss');
const { seg, E, lerp, clamp, rgba } = C;

// Katmanlar (books/prep_layers.py ile Blender çıktılarından ham dosyalara çevrilir; ayrıntı orada).
//   plate: yakın nesneler olmadan temiz arka plan (yoksa perdesiz tam sahne) + kendi derinliği
//   curtain: tül perde (düz alfa) + kendi derinliği; obj_stack / obj_tea / obj_book: yakın nesneler, her biri kendi derinliğiyle
//   view: camın ardındaki manzara (sonsuz uzaklık); masks: R = cam
const BD = path.join(__dirname, '..', 'books');
const PRE = 'nook';
const SW = 1440, SH = 2560;
let plate = null, plateZ = null, view = null, masks = null, out = null, curtainL = null;
const objs = [];           // arkadan öne: yığın, çay, açık kitap
let LJ = {};
function raw(name) { const f = path.join(BD, `${PRE}_${name}`); return fs.existsSync(f) ? fs.readFileSync(f) : null; }
const u8 = (b) => (b ? new Uint8Array(b.buffer, b.byteOffset, b.length) : null);
const f32 = (b) => (b ? new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)) : null);

// Kamera: 30 mm, dikey 36 mm sensör → odak uzaklığı piksel cinsinden (1440×2560 kaynakta)
const FPX = 30 / 36 * SH;
// perde derinliği yoksa yaklaşık: üstte ~0.62 m, alt ön kenarında ~0.43 m
const zCurtainApprox = (y) => 0.62 - 0.19 * Math.min(1, Math.max(0, y / 1690));
const HZ = 290;           // ufuk çizgisi (kaynak pikseli): altı su

// çift doğrusal örnekleme (4 kanallı tampon); sonuç _s[0..3]
const _s = new Float32Array(4);
function bil(src, x, y) {
  if (x < 0) x = 0; else if (x > SW - 1.001) x = SW - 1.001;
  if (y < 0) y = 0; else if (y > SH - 1.001) y = SH - 1.001;
  const xi = x | 0, yi = y | 0, fx = x - xi, fy = y - yi;
  const i00 = (yi * SW + xi) * 4, i10 = i00 + 4, i01 = i00 + SW * 4, i11 = i01 + 4;
  const w00 = (1 - fx) * (1 - fy), w10 = fx * (1 - fy), w01 = (1 - fx) * fy, w11 = fx * fy;
  _s[0] = src[i00] * w00 + src[i10] * w10 + src[i01] * w01 + src[i11] * w11;
  _s[1] = src[i00 + 1] * w00 + src[i10 + 1] * w10 + src[i01 + 1] * w01 + src[i11 + 1] * w11;
  _s[2] = src[i00 + 2] * w00 + src[i10 + 2] * w10 + src[i01 + 2] * w01 + src[i11 + 2] * w11;
  _s[3] = src[i00 + 3] * w00 + src[i10 + 3] * w10 + src[i01 + 3] * w01 + src[i11 + 3] * w11;
}
// düz alfalı katmanı ön çarpımlı örnekle: _s[0..2] = renk (alfa ile ağırlıklı ortalama), _s[3] = alfa (0..1)
function bilA(src, x, y) {
  if (x < 0) x = 0; else if (x > SW - 1.001) x = SW - 1.001;
  if (y < 0) y = 0; else if (y > SH - 1.001) y = SH - 1.001;
  const xi = x | 0, yi = y | 0, fx = x - xi, fy = y - yi;
  const i00 = (yi * SW + xi) * 4, i10 = i00 + 4, i01 = i00 + SW * 4, i11 = i01 + 4;
  const w00 = (1 - fx) * (1 - fy) * src[i00 + 3], w10 = fx * (1 - fy) * src[i10 + 3], w01 = (1 - fx) * fy * src[i01 + 3], w11 = fx * fy * src[i11 + 3];
  const ws = w00 + w10 + w01 + w11;
  _s[3] = ws / 255;
  if (ws <= 0) { _s[0] = _s[1] = _s[2] = 0; return; }
  _s[0] = (src[i00] * w00 + src[i10] * w10 + src[i01] * w01 + src[i11] * w11) / ws;
  _s[1] = (src[i00 + 1] * w00 + src[i10 + 1] * w10 + src[i01 + 1] * w01 + src[i11 + 1] * w11) / ws;
  _s[2] = (src[i00 + 2] * w00 + src[i10 + 2] * w10 + src[i01 + 2] * w01 + src[i11 + 2] * w11) / ws;
}
// ters eşleme: çıktı noktası (sx0, sy0) için, derinlik alanı z(·) olan katmanda kaynak konumu (_m[0], _m[1])
const _m = new Float64Array(2);
function inv(zf, sx0, sy0, D, V) {
  const cx = SW / 2, cy = SH / 2;
  let px = sx0, py = sy0;
  for (let it = 0; it < 3; it++) {
    const ix = px < 0 ? 0 : px > SW - 1 ? SW - 1 : px | 0, iy = py < 0 ? 0 : py > SH - 1 ? SH - 1 : py | 0;
    const z = zf[iy * SW + ix];
    px = cx + (sx0 - cx) * (z - D) / z; py = cy + (sy0 - cy) * (z - D) / z + V * FPX / z;
  }
  _m[0] = px; _m[1] = py;
}

// ---- göl: kıyıya doğru ilerleyen dalgalar (derin su dağılımı ω = √(g·k)) ve güneş parıltısının pırıltısı ----
const HC = 5.0;                                   // kameranın su yüzeyinden yüksekliği (m), yer düzlemi için
const WAVES = [                                   // dalga boyu (m), yön (rad; 0 = kameraya doğru), göreli genlik
  [1.5, 0.18, 1.0], [2.3, -0.32, 0.8], [3.4, 0.05, 0.65], [0.95, 0.45, 0.45], [1.15, -0.6, 0.35],
].map(([L, dir, a], i) => { const k = 2 * Math.PI / L; return { k, w: Math.sqrt(9.81 * k), cx: Math.sin(dir), cz: Math.cos(dir), a, ph: i * 1.7 + 0.4, L }; });
// güneş parıltısı: düzensiz, zamanla akan 3B Perlin gürültüsüyle (kafes izi yok) en parlak bölgede küçük pırıltılar
const PN = new Uint8Array(512);
{ const r = C.rng(5150); const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r.next() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) PN[i] = p[i & 255]; }
function grad3(h, x, y, z) { const u = (h & 15) < 8 ? x : y, v = (h & 15) < 4 ? y : ((h & 15) === 12 || (h & 15) === 14 ? x : z); return ((h & 1) ? -u : u) + ((h & 2) ? -v : v); }
function perlin(x, y, z) {
  const X = Math.floor(x) & 255, Y = Math.floor(y) & 255, Z = Math.floor(z) & 255;
  x -= Math.floor(x); y -= Math.floor(y); z -= Math.floor(z);
  const u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10), w = z * z * z * (z * (z * 6 - 15) + 10);
  const A = PN[X] + Y, AA = PN[A] + Z, AB = PN[A + 1] + Z, B = PN[X + 1] + Y, BA = PN[B] + Z, BB = PN[B + 1] + Z;
  const l = (a, b, t) => a + t * (b - a);
  return l(l(l(grad3(PN[AA], x, y, z), grad3(PN[BA], x - 1, y, z), u), l(grad3(PN[AB], x, y - 1, z), grad3(PN[BB], x - 1, y - 1, z), u), v),
    l(l(grad3(PN[AA + 1], x, y, z - 1), grad3(PN[BA + 1], x - 1, y, z - 1), u), l(grad3(PN[AB + 1], x, y - 1, z - 1), grad3(PN[BB + 1], x - 1, y - 1, z - 1), u), v), w);
}
// Su: göl dokusu kıyıya (kameraya) doğru gerçekten akar — üç fazlı akış haritası: doku yer düzleminde (Zg, metre)
// dalga hızıyla kaydırılır, fazlar 1/3 periyot arayla sin² ağırlıklarla karıştırılır (sürekli akış, sıçrama yok).
// Üstüne küçük, ilerleyen dalgacık kayması. Ufka yakın su neredeyse durgun kalır (perspektif).
const FLOW_C = 1.1, FLOW_T = 1.25;               // dalga hızı (m/s), akış fazı periyodu (s)
const _w = new Float32Array(3);
function water(sx, sy, t) {
  const s = sy - HZ;
  if (s <= 14) { bil(view, sx, sy); _w[0] = _s[0]; _w[1] = _s[1]; _w[2] = _s[2]; return; }
  const Zg = HC * FPX / s, Xg = (sx - SW / 2) * Zg / FPX;
  const dZds = HC * FPX / (s * s);
  // dalgacık kayması (küçük, ilerleyen)
  const Ascr = 2.2 * Math.min(1, s / 660) * Math.min(1, (s - 14) / 60);
  let dy = 0, dx = 0;
  for (const W of WAVES) {
    const lpx = W.L / dZds, fade = Math.min(1, Math.max(0, (lpx - 5) / 10));
    if (fade <= 0) continue;
    const ph = W.k * (W.cx * Xg + W.cz * Zg) + W.w * t + W.ph;
    dy += fade * W.a * Math.cos(ph); dx += fade * W.a * Math.sin(ph) * W.cx;
  }
  dx *= Ascr * 0.22; dy *= Ascr * 0.5;
  _w[0] = _w[1] = _w[2] = 0;
  for (let ph = 0; ph < 3; ph++) {                    // üç faz, 1/3 arayla: toplam ağırlık sabit, netlik nabız atmaz
    const tau = (t / FLOW_T + ph / 3) % 1;
    const sn = Math.sin(Math.PI * tau), wgt = sn * sn * (2 / 3);
    const Zs = Zg + FLOW_C * FLOW_T * (tau - 0.5);   // daha uzaktaki doku öne gelir
    const ss = HC * FPX / Math.max(Zs, 0.5);
    const xs = SW / 2 + Xg * FPX / Math.max(Zs, 0.5);
    bil(view, xs + dx, HZ + ss + dy);
    _w[0] += _s[0] * wgt; _w[1] += _s[1] * wgt; _w[2] += _s[2] * wgt;
  }
  _m[0] = sx; _m[1] = sy;
}

// tekrar etmeyen, kareye bağlı gren (xorshift)
let _gs = 1;
function grand() { _gs ^= _gs << 13; _gs ^= _gs >>> 17; _gs ^= _gs << 5; return ((_gs >>> 0) / 4294967296); }

// Gerçek kamera hareketi (kızak): ileri D metre, yukarı V metre. Her katman kendi derinliğiyle ters eşlenir; arkadan öne
// üst üste konur: temiz arka plan (camda sonsuz uzaklıkta göl) → tül perde → kitap yığını → çay → açık kitap.
function composite(dst, D, V, t) {
  const { W, H } = C;
  const sc = SW / W;
  _gs = (Math.round(t * 30) * 2654435761) >>> 0 || 1;
  for (let oy = 0; oy < H; oy++) {
    const sy0 = oy * sc;
    for (let ox = 0; ox < W; ox++) {
      const sx0 = ox * sc;
      inv(plateZ, sx0, sy0, D, V);
      const px = _m[0], py = _m[1];
      bil(plate, px, py);
      let r = _s[0], g = _s[1], b = _s[2];
      const glass = masks ? (bil(masks, px, py), _s[0] / 255) : 0;
      if (view && glass > 0.002) {
        water(sx0, sy0, t);
        let vr = _w[0], vg = _w[1], vb = _w[2];
        const lum = 0.2126 * vr + 0.7152 * vg + 0.0722 * vb;
        if (lum > 232 && sy0 > HZ + 30) {           // güneş parıltısı (yalnız en parlak bokeh diskleri): sönüp yanar
          const k = Math.min(1, (lum - 232) / 20);
          const n = perlin(_m[0] / 17, _m[1] / 12, t * 2.2) + 0.35 * perlin(_m[0] / 9, _m[1] / 7, t * 3.7 + 9);
          const f = 1 + 0.15 * k * n;
          vr *= f; vg *= f; vb *= f;
        }
        r = r * (1 - glass) + vr * glass; g = g * (1 - glass) + vg * glass; b = b * (1 - glass) + vb * glass;
      }
      // perde
      if (curtainL && sx0 >= curtainL.bb[0] - 140) {
        let cpx, cpy;
        if (curtainL.z) { inv(curtainL.z, sx0, sy0, D, V); cpx = _m[0]; cpy = _m[1]; }
        else { cpx = sx0; cpy = sy0; for (let it = 0; it < 2; it++) { const zc = zCurtainApprox(cpy); cpx = SW / 2 + (sx0 - SW / 2) * (zc - D) / zc; cpy = SH / 2 + (sy0 - SH / 2) * (zc - D) / zc + V * FPX / zc; } }
        const k = cpy / SH;                         // üstten asılı: aşağı doğru artan, yumuşak rüzgâr salınımı
        cpx += Math.sin(cpy * 0.0035 + t * 1.25) * 5.5 * k + Math.sin(cpy * 0.011 - t * 2.1) * 1.6 * k;
        bilA(curtainL.rgba, cpx, cpy);
        let a = _s[3];
        const cr = _s[0], cg = _s[1], cb = _s[2];
        if (curtainL.front && a > 0.002 && masks) { bil(masks, px, py); a *= 1 - _s[3] / 255; }   // eski katman düzeni: çay perdeyi örter
        if (a > 0.002) { r = cr * a + r * (1 - a); g = cg * a + g * (1 - a); b = cb * a + b * (1 - a); }
      }
      // yakın nesneler
      for (let i = 0; i < objs.length; i++) {
        const L = objs[i];
        if (sx0 < L.bb[0] - 150 || sx0 > L.bb[2] + 150 || sy0 < L.bb[1] - 200 || sy0 > L.bb[3] + 200) continue;
        inv(L.z, sx0, sy0, D, V);
        bilA(L.rgba, _m[0], _m[1]);
        const a = _s[3];
        if (a > 0.002) { r = _s[0] * a + r * (1 - a); g = _s[1] * a + g * (1 - a); b = _s[2] * a + b * (1 - a); }
      }
      // gölgelerde hafif serin pencere dolgusu (mavi kanal tamamen sönmesin)
      r = r * 0.978 + 3; g = g * 0.978 + 4; b = b * 0.97 + 7.5;
      // gren: kareye özgü, gölge ve orta tonlarda daha belirgin, hafif renkli
      const L = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
      const amp = 4.2 * (1 - 0.65 * L * L);
      const gn = (grand() + grand() + grand() - 1.5) * 2 * amp;
      const cn = (grand() - 0.5) * amp * 0.5;
      const o = (oy * W + ox) * 4;
      dst[o] = r + gn + cn; dst[o + 1] = g + gn; dst[o + 2] = b + gn - cn; dst[o + 3] = 255;
    }
  }
}

module.exports = {
  init() {
    try { LJ = JSON.parse(fs.readFileSync(path.join(BD, `${PRE}_layers.json`), 'utf8')); } catch (e) { LJ = {}; }
    plate = u8(raw('plate.rgba')) || u8(raw('base.rgba'));
    plateZ = f32(raw('plate_depth.f32')) || f32(raw('depth.f32'));
    view = u8(raw('view.rgba'));
    masks = u8(raw('masks.rgba'));
    const cu = u8(raw('curtain.rgba'));
    if (cu) curtainL = { rgba: cu, z: f32(raw('curtain_depth.f32')), bb: (LJ.curtain || [1000, 0, SW, SH]), front: !LJ.layered };
    for (const n of ['stack', 'tea', 'book']) {
      const rg = u8(raw(`obj_${n}.rgba`)), z = f32(raw(`obj_${n}_depth.f32`));
      if (rg && z && LJ[n]) objs.push({ name: n, rgba: rg, z, bb: LJ[n] });
    }
  },
  draw(ctx, t, lt, sc) {
    const { W, H } = C;
    const k = E.inOutSine(seg(t, sc.start - 0.5, sc.end));
    if (plate && plateZ) {
      out = out || ctx.createImageData(W, H);
      // kızak üstünde ağır ileri kayma + çok hafif yükselme (gerçek dolly çekimi gibi)
      const D = 0.04 * k, V = -0.005 * k;
      composite(out.data, D, V, t);
      // ışık: güneşin önünden geçen ince bir bulut gibi çok hafif pozlama nefesi
      ctx.putImageData(out, 0, 0);
      const ex = 0.02 * Math.sin(t * 0.9) * Math.sin(t * 0.37 + 1);
      if (Math.abs(ex) > 0.002) { ctx.save(); ctx.globalCompositeOperation = ex > 0 ? 'screen' : 'multiply'; ctx.fillStyle = ex > 0 ? rgba('#FFE2B0', ex) : rgba('#000000', -ex); ctx.fillRect(0, 0, W, H); ctx.restore(); }
    } else {
      const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#2A1A14'); g.addColorStop(1, '#6A4A34');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }
    // Yazı alanı: göğün/gölün parlaklığı korunur; yalnız yazının arkasında çok hafif, sıcak bir ışık puslanması (sis değil)
    const ha = 0.34 * E.inOutSine(seg(t, 115.2, 116.4));
    if (ha > 0) {
      ctx.save(); ctx.translate(W / 2, 300); ctx.scale(1, 0.42);
      const hz = ctx.createRadialGradient(0, 0, 0, 0, 0, 560);
      hz.addColorStop(0, `rgba(255,250,242,${ha})`); hz.addColorStop(0.55, `rgba(255,248,238,${ha * 0.55})`); hz.addColorStop(1, 'rgba(255,248,238,0)');
      ctx.fillStyle = hz; ctx.fillRect(-W, -800, W * 2, 1600); ctx.restore();
    }
    // hafif köşe düşmesi (objektif); gren composite() içinde
    const vg = ctx.createRadialGradient(W / 2, H * 0.5, H * 0.36, W / 2, H * 0.5, H * 0.82);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(10,6,4,0.26)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    // kaynak yazısı
    G.loadFonts();
    const lines = [
      { txt: 'Risale-i Nur', font: '600 50px "Cormorant SemiBold"', y: 150, col: '#7A4E2C', t0: 115.35, sp: 5 },
      { txt: 'Lem’alar', font: '700 120px "Cormorant Bold"', y: 292, col: '#2A1A10', t0: 115.85, sp: 1 },
      { txt: 'Yirmi Beşinci Lem’a', font: '58px "Garamond Italic"', y: 374, col: '#3B281A', t0: 116.4, sp: 0.5 },
      { txt: '240. Sayfa', font: '42px "Garamond SemiBold"', y: 452, col: '#7A4E2C', t0: 116.95, sp: 4 },
    ];
    ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    for (const L of lines) {
      const a = E.outCubic(seg(t, L.t0, L.t0 + 0.7));
      if (a <= 0) continue;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.font = L.font;
      try { ctx.letterSpacing = `${L.sp}px`; } catch (e) { /* desteklenmiyorsa geç */ }
      const yy = L.y + (1 - a) * 18;
      ctx.shadowColor = 'rgba(255,250,240,0.85)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 0;
      ctx.fillStyle = L.col; ctx.fillText(L.txt, W / 2, yy);
      ctx.restore();
    }
    // ince altın çizgi (başlık ile alt satırlar arası)
    const ra = E.inOutCubic(seg(t, 115.6, 116.6));
    if (ra > 0) {
      const rc = '122,78,44';
      ctx.save(); ctx.strokeStyle = `rgba(${rc},0.85)`; ctx.lineWidth = 2;
      const hw = 150 * ra;
      ctx.beginPath(); ctx.moveTo(W / 2 - hw, 186); ctx.lineTo(W / 2 + hw, 186); ctx.stroke();
      ctx.fillStyle = `rgba(${rc},0.95)`;
      ctx.beginPath(); ctx.moveTo(W / 2, 180); ctx.lineTo(W / 2 + 6, 186); ctx.lineTo(W / 2, 192); ctx.lineTo(W / 2 - 6, 186); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    // sona doğru yumuşak kararma (döngüde açılışa bağlanır)
    const fadeEnd = seg(t, sc.end - 0.6, sc.end);
    if (fadeEnd > 0) { ctx.fillStyle = `rgba(8,6,14,${E.inOutSine(fadeEnd)})`; ctx.fillRect(0, 0, W, H); }
  },
  sfx: [
    { t: 114.5, type: 'lake', gain: 0.2, dur: 7.6 },   // göl kıyısı ortam sesi (gerçek çekim hissi); müzik/ton yok
    { t: 115.6, type: 'wind', gain: 0.05 },
  ],
};
