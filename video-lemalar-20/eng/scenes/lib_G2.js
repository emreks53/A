// G2 ortak yardımcıları (S05, S06). S-135 "Atmosferik Katmanlar": düz, keskin kenarlı iki ton; kontur yok.
'use strict';
const C = require('../core');
const K = require('../kit');
const Z = require('../zemin');
const F = require('../figure');   // (head() fazlalık restore hatası figure.js'te düzeltildi; geçici kopya kaldırıldı)
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash } = C;
const TAU = Math.PI * 2;
const hz = (c, h) => (h && h[1]) ? mix(c, h[0], h[1]) : c;

// ---------- kamera yardımcısı: ekran noktasını verilen kamerada p katmanının dünya noktasına çevir ----------
function worldOf(cam, sx, sy, p) { const zz = 1 + (cam.z - 1) * p; return [(sx - C.W / 2) / zz + C.W / 2 + (cam.x - C.W / 2) * p, (sy - C.H / 2) / zz + C.H / 2 + (cam.y - C.H / 2) * p]; }

// ---------- figür gölgesi: aynı pozu tek renk siluet olarak yere yatırır (alçak güneş, uzun gölge) ----------
// len: gölge boyu / figür boyu (eksi: sola), away: yükseklik başına uzaklaşma (ekranda yukarı), wide: genişliğin derinliğe düşen payı
function figureShadow(ctx, o, col, len = -1.35, away = 0.12, wide = 0.3) {
  const x0 = o.x, y0 = o.y;
  ctx.save();
  ctx.transform(1, wide, -len, away, len * y0, y0 - wide * x0 - away * y0);
  const so = Object.assign({}, o, { haze: [col, 1], heart: 0, out: null });
  F.standing(ctx, so);
  ctx.restore();
}

// ---------- yürüyüp duran figür: konum ve faz (ayak kaymaz, son faz tam döngüde biter) ----------
// v: hız (dünya px/sn), tStop: duruş anı (yavaşlama tStop-dec .. tStop), dist: toplam yol
function walkStop(t, t0, tStop, dec, v) {
  // konum: t0..tStop-dec sabit hız, sonra yumuşak yavaşlama (hız lineer 0'a)
  const a = tStop - dec;
  if (t <= t0) return 0;
  if (t <= a) return v * (t - t0);
  const u = Math.min(t, tStop) - a; return v * (a - t0) + v * (u - u * u / (2 * dec));
}
function walkTotal(t0, tStop, dec, v) { return v * (tStop - dec - t0) + v * dec / 2; }

// ---------- MESCİT (sade kubbeli kervansaray mescidi; alem/hilal yok) ----------
// o: {x, y (taban ortası), s, light, t, haze:[c,k]}  ışık sağdan-önden: cephe ışıklı, çıkıntıların sol yanı gölgeli
function mescid(ctx, o) {
  const s = o.s || 1, L = o.light || 1, h = o.haze;
  const lit = hz(o.lit || '#F0D2A6', h), mid = hz(o.mid || '#E2B98C', h), sh = hz(o.sh || '#B98A6A', h), dk = hz(o.dk || '#6E4A40', h), dk2 = hz(o.dk2 || '#56392F', h);
  const cap = hz(o.cap || '#FAE6C6', h);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // kasnak + kubbe (arka)
  const dTop = -238;
  ctx.fillStyle = mid; ctx.fillRect(-74, dTop, 148, 40);
  ctx.fillStyle = sh; ctx.fillRect(-74, dTop, 30, 40);
  ctx.fillStyle = cap; ctx.fillRect(-78, dTop - 5, 156, 6);
  for (let i = -2; i <= 2; i++) { ctx.fillStyle = dk; ctx.fill(K.archPath(i * 26 + 4, dTop + 31, 9, 20)); }
  K.dome(ctx, { x: 0, y: dTop - 4, r: 86, h: 92, n: 12, light: L, col: hz(o.dome || '#F2DDBA', h), colSh: hz(o.domeSh || '#BE9573', h), rib: hz('#FFF1DA', h) });
  // kanatlar (revak): alçak, mazgallı
  const wingY = -112;
  for (const sg of [-1, 1]) {
    const x0 = sg < 0 ? -250 : 92, x1 = sg < 0 ? -92 : 250;
    ctx.fillStyle = lit; ctx.fillRect(x0, wingY, x1 - x0, -wingY);
    // mazgallar
    for (let mx = x0 + 6; mx < x1 - 10; mx += 22) { ctx.fillStyle = lit; ctx.fillRect(mx, wingY - 12, 12, 13); ctx.fillStyle = sh; ctx.fillRect(mx, wingY - 12, 3, 13); }
    ctx.fillStyle = cap; ctx.fillRect(x0 - 3, wingY - 1, x1 - x0 + 6, 5);
    // revak kemerleri
    for (let k = 0; k < 3; k++) {
      const cx = lerp(x0, x1, (k + 0.5) / 3);
      ctx.fillStyle = sh; ctx.fill(K.archPath(cx, 0, 40, 74));
      ctx.fillStyle = dk; ctx.fill(K.archPath(cx + 4, 0, 34, 68));
    }
  }
  // ana hacim
  ctx.fillStyle = lit; ctx.fillRect(-96, -196, 192, 196);
  ctx.fillStyle = cap; ctx.fillRect(-100, -200, 200, 6);
  // taç kapı çıkıntısının sola düşen gölgesi (cephede)
  ctx.fillStyle = mid; ctx.beginPath(); ctx.moveTo(-60, -196); ctx.lineTo(-60, 0); ctx.lineTo(-86, 0); ctx.lineTo(-86, -170); ctx.closePath(); ctx.fill();
  // taç kapı (pishtak)
  ctx.fillStyle = lit; ctx.fillRect(-60, -222, 120, 222);
  ctx.fillStyle = sh; ctx.fillRect(-60, -222, 9, 222);
  ctx.fillStyle = cap; ctx.fillRect(-64, -227, 128, 7);
  // çerçeve şeridi
  ctx.strokeStyle = rgba(mid, 0.9); ctx.lineWidth = 3; ctx.strokeRect(-41, -196, 86, 196);
  // kapı kemeri: derin niş; içte sol yan yüz ışık alır
  ctx.fillStyle = mid; ctx.fill(K.archPath(2, 0, 68, 160));
  ctx.fillStyle = dk; ctx.fill(K.archPath(7, 0, 56, 148));
  ctx.fillStyle = dk2; ctx.fill(K.archPath(9, 0, 32, 96));
  ctx.fillStyle = rgba(sh, 0.5); ctx.fillRect(-26, -96, 3, 96);
  // küçük pencereler
  for (const px of [-78, 78]) { ctx.fillStyle = sh; ctx.fill(K.archPath(px, -128, 16, 34)); ctx.fillStyle = dk; ctx.fill(K.archPath(px + 2, -128, 12, 30)); }
  // taç kapı eşiği: opak tek basamak (ışıklı üst yüz + gölgeli ön yüz); kapı boşluğu ve söveler basamağın üstünde biter
  ctx.fillStyle = cap; ctx.fillRect(-68, -10, 136, 4);
  ctx.fillStyle = mid; ctx.fillRect(-68, -6, 136, 7);
  ctx.fillStyle = sh; ctx.fillRect(-68, -6, 7, 7);
  ctx.restore();
}

// ---------- İÇ DUVAR + SİVRİ KEMERLİ PENCERE (içeriden bakış; duvar gölgede, dışarısı aydınlık) ----------
// o: {x (açıklık ortası), y (eşik), w, h (eşikten tepeye), t}
// Sivri kemerin eşmerkezli dış ofseti (K.archPath ile aynı merkezler): off>0 dışa doğru
function archGeo(o) { const R = o.w * 0.82, d = R - o.w / 2, apex = Math.sqrt(R * R - d * d), sy = o.y - Math.max(0, o.h - apex); return { R, d, apex, sy }; }
function archOff(o, off, p, yb) {
  p = p || new Path2D(); const { R, d, sy } = archGeo(o); const R2 = R + off, th = Math.atan2(Math.sqrt(R2 * R2 - d * d), d);
  const by = yb == null ? o.y : yb;
  p.moveTo(o.x - o.w / 2 - off, by); p.lineTo(o.x - o.w / 2 - off, sy);
  p.arc(o.x + d, sy, R2, Math.PI, Math.PI + th, false); p.arc(o.x - d, sy, R2, -th, 0, false);
  p.lineTo(o.x + o.w / 2 + off, by); p.closePath(); return p;
}
function windowPath(o) { return K.archPath(o.x, o.y, o.w, o.h); }
function interiorWall(ctx, o) {
  const X0 = -3000, X1 = 4000, Y0 = -3000, Y1 = 5000, t = o.t || 0;
  const { R, d, sy } = archGeo(o);
  const open = windowPath(o);
  const wallP = new Path2D(); wallP.rect(X0, Y0, X1 - X0, Y1 - Y0); K.archPath(o.x, o.y, o.w, o.h, wallP);
  // sıva: gölgede sıcak taş; yukarıda serin-koyu, aşağıda yerden yansıyan ışıkla ılık
  const g = ctx.createLinearGradient(0, o.y - o.h - 200, 0, o.y + 900);
  g.addColorStop(0, '#553939'); g.addColorStop(0.42, '#634340'); g.addColorStop(1, '#6E4C46');
  ctx.save(); ctx.fillStyle = g; ctx.fill(wallP, 'evenodd'); ctx.clip(wallP, 'evenodd');
  // pencerenin çevresinde pencereden sızan ılık yansıma (çok hafif, geniş)
  const rg = ctx.createRadialGradient(o.x - 40, o.y - o.h * 0.35, o.w * 0.3, o.x - 40, o.y - o.h * 0.35, o.w * 1.25);
  rg.addColorStop(0, 'rgba(160,104,84,0.28)'); rg.addColorStop(1, 'rgba(160,104,84,0)'); ctx.fillStyle = rg; ctx.fillRect(o.x - 1200, o.y - o.h - 900, 2400, 2400);
  // kesme taş sıraları (çok düşük kontrast: duvar sıcak taş okunur, bant sakin kalır); taş başına hafif ton farkı
  { const CH = 104, yb = o.y + 560; let row = 0;
    for (let y = yb - CH; y > o.y - o.h - 900; y -= CH, row++) {
      let x = -1400 + (row % 2) * 95 + hash(row * 3.7) * 60;
      while (x < 2400) { const w = 170 + 90 * hash(row * 11.3 + x * 0.013);
        const tn = hash(row * 5.1 + x * 0.071);
        ctx.fillStyle = tn < 0.5 ? `rgba(120,84,74,${(0.05 + 0.07 * tn).toFixed(3)})` : `rgba(40,24,26,${(0.03 + 0.06 * (tn - 0.5)).toFixed(3)})`;
        ctx.fillRect(x + 2, y + 2, w - 4, CH - 4);
        ctx.fillStyle = 'rgba(42,26,28,0.22)'; ctx.fillRect(x - 1.5, y, 3, CH);
        x += w; }
      ctx.fillStyle = 'rgba(42,26,28,0.22)'; ctx.fillRect(-1400, y - 1.5, 3800, 3);
      ctx.fillStyle = 'rgba(150,108,94,0.10)'; ctx.fillRect(-1400, y + 1.5, 3800, 2);
    } }
  // kemer taşları (eşmerkezli halka) ve söve taşları: bir ton açık; derzler ince ve koyu
  const bw = 70, stone = '#73504A', joint = 'rgba(70,45,45,0.75)', edgeL = 'rgba(150,104,90,0.35)';
  const ring = archOff(o, bw, null, o.y + 4); K.archPath(o.x, o.y, o.w, o.h, ring);
  ctx.fillStyle = stone; ctx.fill(ring, 'evenodd');
  ctx.strokeStyle = joint; ctx.lineWidth = 3; ctx.stroke(archOff(o, bw, null, o.y + 4));
  // kemer derzleri: merkezden ışınsal
  ctx.save(); ctx.clip(ring, 'evenodd'); ctx.lineWidth = 3; ctx.strokeStyle = joint;
  const th = Math.atan2(Math.sqrt(R * R - d * d), d), nV = 7, kA = th - 24 / R;   // son derz kilit taşının kenarı
  for (const side of [-1, 1]) {
    const cx = o.x - side * d;   // sol kemerin merkezi sağda (o.x+d)
    for (let i = 1; i <= nV; i++) {
      const a = (i / nV) * kA; const ang = side < 0 ? Math.PI + a : -a;
      ctx.beginPath(); ctx.moveTo(cx + Math.cos(ang) * (R - 4), sy + Math.sin(ang) * (R - 4)); ctx.lineTo(cx + Math.cos(ang) * (R + bw + 4), sy + Math.sin(ang) * (R + bw + 4)); ctx.stroke();
    }
    // söve taşları: yatay derzler, uzun-kısa sırayla
    for (let k = 0, yy = sy; yy < o.y; k++) {
      const hh = 64 + (k % 2) * 18; yy += hh; if (yy > o.y - 10) break;
      const xin = o.x + side * o.w / 2, xout = xin + side * bw;
      ctx.beginPath(); ctx.moveTo(xin, yy); ctx.lineTo(xout, yy); ctx.stroke();
    }
  }
  // kilit taşı: son iki derzin arası bir ton açık
  { const P = (side, rr) => { const cx = o.x - side * d, ang = side < 0 ? Math.PI + kA : -kA; return [cx + Math.cos(ang) * rr, sy + Math.sin(ang) * rr]; };
    const q = [P(-1, R - 4), P(-1, R + bw + 14), [o.x, sy - Math.sqrt((R + bw) ** 2 - d * d) - 24], P(1, R + bw + 14), P(1, R - 4)];   // dış tepeyi de kapsar; taşmayı halka kırpar
    ctx.fillStyle = 'rgba(140,100,88,0.35)'; ctx.beginPath(); q.forEach((v, k) => k ? ctx.lineTo(v[0], v[1]) : ctx.moveTo(v[0], v[1])); ctx.closePath(); ctx.fill(); }
  ctx.restore();
  // halkanın ışığa bakan (alt-iç) kenarında ince ılık çizgi
  ctx.strokeStyle = edgeL; ctx.lineWidth = 2; ctx.stroke(archOff(o, 2, null, o.y));
  // eşik altında sedir: üst yüzü yansıma alır, ön yüzü koyu; duvara dayalı minderler, üstünde kilim ve iki çay bardaklı tepsi
  const bt = o.y + 560;
  ctx.fillStyle = '#7B584E'; ctx.fillRect(X0, bt, X1 - X0, 24);
  ctx.fillStyle = '#5A3D3B'; ctx.fillRect(X0, bt + 24, X1 - X0, 190);
  ctx.fillStyle = 'rgba(44,28,30,0.5)'; ctx.fillRect(X0, bt + 24, X1 - X0, 10);
  ctx.fillStyle = '#4A3233'; ctx.fillRect(X0, bt + 214, X1 - X0, 2000);
  ctx.fillStyle = 'rgba(30,18,20,0.35)'; ctx.fillRect(X0, bt + 214, X1 - X0, 12);
  // duvara dayalı uzun minderler (gölgede kısık renkler; üst kenarda pencereden yansıyan ılık ışık)
  const cush = (x0, x1, h, col, lit, band) => {
    // dolgun yastık: üstü dışbükey, köşeleri yuvarlatılıp hafif sivrilmiş, dibi sedire düz oturur; her biri solundakine hafifçe yaslanır
    const w = x1 - x0, yt = bt - h, X = u => x0 + w * u;
    const shape = () => { const p = new Path2D(); p.moveTo(x0 + 12, bt);
      p.bezierCurveTo(x0 - 5, bt - 12, x0 - 3, bt - h * 0.62, x0 + 3, yt + 13); p.quadraticCurveTo(x0 + 1, yt - 2, x0 + 17, yt);
      p.bezierCurveTo(X(0.3), yt - 15, X(0.7), yt - 15, x1 - 17, yt); p.quadraticCurveTo(x1 - 1, yt - 2, x1 - 3, yt + 13);
      p.bezierCurveTo(x1 + 3, bt - h * 0.62, x1 + 5, bt - 12, x1 - 12, bt); p.closePath(); return p; };
    const p = shape();
    ctx.save(); ctx.translate(-9, 3); ctx.beginPath(); ctx.fillStyle = 'rgba(30,18,22,0.34)'; ctx.save(); ctx.beginPath(); ctx.rect(-4000, yt + 16, 8000, h - 19); ctx.clip(); ctx.fill(p); ctx.restore(); ctx.restore();   // soldaki yastığa düşen gölge
    ctx.fillStyle = col; ctx.fill(p); ctx.save(); ctx.clip(p);
    // ışıklı üst yüz: tepeden sağ yana kıvrılan tek temiz leke
    ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(x0 - 10, yt - 30); ctx.lineTo(x0 + 6, yt + 15); ctx.bezierCurveTo(X(0.32), yt + 19, X(0.62), yt + 22, X(0.8), bt - h * 0.5); ctx.bezierCurveTo(X(0.86), bt - h * 0.34, X(0.92), bt - 14, X(0.93), bt + 6); ctx.lineTo(x1 + 20, bt + 6); ctx.lineTo(x1 + 20, yt - 30); ctx.closePath(); ctx.fill();
    // dokuma şerit çifti: yastığın dolgunluğunu izler
    ctx.lineCap = 'butt'; for (const [u, wd] of [[0.17, 7], [0.21, 2.5], [0.83, 7], [0.79, 2.5]]) { const b = (u - 0.5) * 26; ctx.strokeStyle = band; ctx.lineWidth = wd; ctx.beginPath(); ctx.moveTo(X(u) - b * 0.3, yt - 14); ctx.quadraticCurveTo(X(u) + b, bt - h * 0.5, X(u) - b * 0.3, bt + 4); ctx.stroke(); }
    // köşelerden içeri uzanan kıvrımlar + dipte oturma gölgesi
    ctx.fillStyle = 'rgba(30,18,22,0.26)';
    for (const sg of [-1, 1]) { const cx = sg < 0 ? x0 : x1; for (const [dy, l, e] of [[10, 30, 9], [16, 20, 20]]) { ctx.beginPath(); ctx.moveTo(cx - sg * 5, yt + dy); ctx.quadraticCurveTo(cx - sg * l * 0.6, yt + dy + e * 0.3, cx - sg * l, yt + dy + e); ctx.quadraticCurveTo(cx - sg * l * 0.55, yt + dy + e * 0.75, cx - sg * 5, yt + dy + 5); ctx.closePath(); ctx.fill(); } }
    ctx.beginPath(); ctx.moveTo(x0 - 20, bt + 2); ctx.lineTo(x0 - 20, bt - 15); ctx.quadraticCurveTo(X(0.5), bt - 5, x1 + 20, bt - 15); ctx.lineTo(x1 + 20, bt + 2); ctx.closePath(); ctx.fill();
    ctx.restore(); };
  ctx.fillStyle = 'rgba(38,24,26,0.4)'; ctx.fillRect(o.x - 620, bt, 1026, 5);   // minderlerin sedire değdiği çizgi
  cush(o.x - 606, o.x - 354, 92, '#4B3A4D', '#665062', '#7E6457'); cush(o.x - 358, o.x - 100, 97, '#663731', '#83503F', '#9A7450'); cush(o.x - 104, o.x + 154, 93, '#4B3A4D', '#665062', '#7E6457'); cush(o.x + 150, o.x + 402, 96, '#663731', '#83503F', '#9A7450');
  // sedir örtüsü (kilim): üst yüzden ön yüze sarkar; kenar şeritleri testere dişli, ortada basamaklı baklavalar; renkler gölgede kısık
  const kx0 = o.x - 330, kx1 = o.x + 130, kh = 150, km = (kx0 + kx1) / 2, ky = bt + 24;
  ctx.fillStyle = '#74403A'; ctx.fillRect(kx0, bt - 2, kx1 - kx0, 26);
  ctx.fillStyle = '#5E322F'; ctx.fillRect(kx0, ky, kx1 - kx0, kh);
  for (const yy of [ky + 8, ky + kh - 22]) {
    ctx.fillStyle = '#3E3650'; ctx.fillRect(kx0, yy, kx1 - kx0, 14);
    ctx.fillStyle = '#8A6447'; for (let x = kx0 + 2; x < kx1 - 12; x += 16) { ctx.beginPath(); ctx.moveTo(x, yy + 14); ctx.lineTo(x + 8, yy + 3); ctx.lineTo(x + 16, yy + 14); ctx.closePath(); ctx.fill(); }
  }
  const step = (x, y, r, col) => { ctx.fillStyle = col; ctx.beginPath(); const q = r / 3; ctx.moveTo(x, y - r);
    ctx.lineTo(x + q, y - r); ctx.lineTo(x + q, y - 2 * q); ctx.lineTo(x + 2 * q, y - 2 * q); ctx.lineTo(x + 2 * q, y - q); ctx.lineTo(x + r, y - q); ctx.lineTo(x + r, y + q); ctx.lineTo(x + 2 * q, y + q); ctx.lineTo(x + 2 * q, y + 2 * q); ctx.lineTo(x + q, y + 2 * q); ctx.lineTo(x + q, y + r);
    ctx.lineTo(x - q, y + r); ctx.lineTo(x - q, y + 2 * q); ctx.lineTo(x - 2 * q, y + 2 * q); ctx.lineTo(x - 2 * q, y + q); ctx.lineTo(x - r, y + q); ctx.lineTo(x - r, y - q); ctx.lineTo(x - 2 * q, y - q); ctx.lineTo(x - 2 * q, y - 2 * q); ctx.lineTo(x - q, y - 2 * q); ctx.lineTo(x - q, y - r); ctx.closePath(); ctx.fill(); };
  for (const dx of [-150, 0, 150]) { const x = km + dx, y = ky + kh / 2 + 1; step(x, y, 42, '#8A6447'); step(x, y, 30, '#5E322F'); step(x, y, 18, '#3E3650'); ctx.fillStyle = '#9A7450'; ctx.fillRect(x - 4, y - 4, 8, 8); }
  ctx.fillStyle = 'rgba(40,22,24,0.35)'; ctx.fillRect(kx0, ky, kx1 - kx0, 8);
  for (let x = kx0 + 4; x < kx1; x += 9) { ctx.fillStyle = '#6A3C35'; ctx.fillRect(x, ky + kh, 3, 10 + 4 * hash(x)); }
  // pirinç tepsi + iki ince belli çay bardağı (S03'teki sohbetin yankısı); buhar ince ve yavaş
  { const tx = o.x + 270, ty = bt + 10;
    ctx.fillStyle = '#6E5236'; ctx.beginPath(); ctx.ellipse(tx, ty + 3, 92, 15, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = '#9C7A4C'; ctx.beginPath(); ctx.ellipse(tx, ty, 88, 13, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = '#B8935C'; ctx.beginPath(); ctx.ellipse(tx - 6, ty - 2, 70, 8, 0, Math.PI, TAU); ctx.fill();
    for (const [gx, ph] of [[tx - 30, 0], [tx + 26, 0.5]]) {
      const g = new Path2D(); g.moveTo(gx - 11, ty - 38); g.lineTo(gx + 11, ty - 38); g.quadraticCurveTo(gx + 6, ty - 22, gx + 9, ty - 10); g.quadraticCurveTo(gx + 11, ty - 2, gx + 6, ty - 1); g.lineTo(gx - 6, ty - 1); g.quadraticCurveTo(gx - 11, ty - 2, gx - 9, ty - 10); g.quadraticCurveTo(gx - 6, ty - 22, gx - 11, ty - 38); g.closePath();
      ctx.fillStyle = 'rgba(226,206,186,0.35)'; ctx.fill(g); ctx.save(); ctx.clip(g); ctx.fillStyle = '#8E3A22'; ctx.fillRect(gx - 14, ty - 31, 28, 32); ctx.fillStyle = 'rgba(232,150,96,0.55)'; ctx.fillRect(gx + 2, ty - 31, 4, 30); ctx.restore();
      ctx.fillStyle = '#7A5A38'; ctx.beginPath(); ctx.ellipse(gx, ty, 16, 4, 0, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(236,214,196,0.32)'; ctx.lineWidth = 2.2; ctx.lineCap = 'round';
      for (let i = 0; i < 2; i++) { const u = ((t * 0.32 + ph + i * 0.5) % 1); ctx.globalAlpha = Math.sin(Math.PI * u); const yy = ty - 44 - u * 46, sw = Math.sin(t * 1.3 + i * 2 + ph * 5) * 4;
        ctx.beginPath(); ctx.moveTo(gx - 2 + i * 3, yy); ctx.bezierCurveTo(gx - 8 + sw, yy - 10, gx + 6 + sw, yy - 18, gx + sw, yy - 28); ctx.stroke(); }
      ctx.globalAlpha = 1;
    } }
  ctx.restore();
  // açıklığın kalınlığı (söve + kemer içi): duvarın uzak yüzündeki AYNI kemer, bakış noktasına (V) doğru k kadar küçülür.
  // Böylece iç yüz sürekli bir şerittir: sövede dar, tepede (kemer altına alttan bakıldığı için) genişçe. İki yarım kemer tepede
  // ince bir sırtta buluşur. Işık sağdan alçak: sağa bakan sol yüz ılık, kemer kıvrılıp aşağı döndükçe yumuşakça gölgeye geçer.
  const V = o.V || { x: 540, y: 960 }, kd = o.kd || 0.905, far = (x, y) => [V.x + (x - V.x) * kd, Math.min(o.y - 14, V.y + (y - V.y) * kd)];
  const nearPts = side => { const P = [[o.x + side * o.w / 2, o.y], [o.x + side * o.w / 2, sy]], cx = o.x - side * d, th = Math.atan2(Math.sqrt(R * R - d * d), d);
    for (let i = 1; i <= 26; i++) { const a = th * i / 26; P.push([cx + side * Math.cos(a) * R, sy - Math.sin(a) * R]); } return P; };
  const yA = o.y - o.h;
  for (const side of [-1, 1]) {
    const P = nearPts(side), Q = P.map(([x, y]) => far(x, y)), b = new Path2D();
    { const e = P[P.length - 1], q = Q[Q.length - 1]; P.push([e[0] - side * 2.5, e[1] - 2]); Q.push([q[0] - side * 2.5, q[1]]); }   // iki yarının birleştiği sırtta aralık kalmasın
    b.moveTo(P[0][0] + side * 3, P[0][1]); for (const [x, y] of P) b.lineTo(x + side * 2, y - 1); for (let i = Q.length - 1; i >= 0; i--) b.lineTo(Q[i][0], Q[i][1]); b.closePath();
    const g = ctx.createLinearGradient(0, yA, 0, o.y);
    if (side < 0) { g.addColorStop(0, '#7A4F45'); g.addColorStop(0.16, '#8E5C4B'); g.addColorStop(0.34, '#B87C5B'); g.addColorStop(0.56, '#DB9B6E'); g.addColorStop(1, '#E3A675'); }
    else { g.addColorStop(0, '#543838'); g.addColorStop(0.4, '#5C3F3C'); g.addColorStop(1, '#6E4A42'); }
    ctx.fillStyle = g; ctx.fill(b);
    ctx.save(); ctx.clip(b);
    ctx.strokeStyle = side < 0 ? 'rgba(96,56,46,0.30)' : 'rgba(40,24,26,0.30)'; ctx.lineWidth = 2.2;   // taş derzleri iç yüzde sürer
    const cx = o.x - side * d, th = Math.atan2(Math.sqrt(R * R - d * d), d), kA = th - 24 / R, seg = (x, y) => { const q = far(x, y); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(q[0], q[1]); ctx.stroke(); };
    for (let i = 1; i <= 7; i++) { const a = (i / 7) * kA; seg(cx + side * Math.cos(a) * R, sy - Math.sin(a) * R); }
    for (let k = 0, yy = sy; yy < o.y; k++) { yy += 64 + (k % 2) * 18; if (yy > o.y - 10) break; seg(o.x + side * o.w / 2, yy); }
    ctx.restore();
    // ön kenarda ince ılık pah
    ctx.strokeStyle = side < 0 ? 'rgba(244,196,150,0.55)' : 'rgba(150,104,90,0.45)'; ctx.lineWidth = 2; ctx.beginPath(); P.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke();
  }
  const fl = far(o.x - o.w / 2, o.y)[0], fr = far(o.x + o.w / 2, o.y)[0];
  // eşik: üst yüz güneşte (solda daha açık), ön yüz gölgede
  const sx0 = o.x - o.w / 2 - 26, sx1 = o.x + o.w / 2 + 26;
  ctx.fillStyle = '#B87C57'; ctx.beginPath(); ctx.moveTo(sx0, o.y + 2); ctx.lineTo(sx1, o.y + 2); ctx.lineTo(fr, o.y - 14); ctx.lineTo(fl, o.y - 14); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#DA9C6C'; ctx.beginPath(); ctx.moveTo(sx0, o.y + 2); ctx.lineTo(o.x - o.w * 0.18, o.y + 2); ctx.lineTo(o.x - o.w * 0.12, o.y - 14); ctx.lineTo(fl, o.y - 14); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#5B3E3C'; ctx.fillRect(sx0, o.y + 2, sx1 - sx0, 20);
  ctx.fillStyle = 'rgba(38,24,26,0.45)'; ctx.fillRect(sx0 + 6, o.y + 22, sx1 - sx0 - 12, 9);
  return open;
}

// ---------- pencere içinde saksı (fesleğen): dıştaki ışığa karşı; yapraklar sağ kenardan ışık alır, hafifçe salınır ----------
function sillPlant(ctx, o) {
  const s = o.s || 1, t = o.t || 0;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // yaprak öbekleri (saksının arkasından yükselir)
  const r = C.rnd(71);
  const leaves = [];
  for (let i = 0; i < 15; i++) { const a = -Math.PI / 2 + (r() - 0.5) * 2.0, len = 30 + r() * 44; leaves.push([a, len, 7 + r() * 5, r() * 6.28]); }
  leaves.sort((p, q) => q[1] - p[1]);
  ctx.lineCap = 'round';
  for (const [a0, len, w, ph] of leaves) {
    const a = a0 + K.wob(t, 2.6 + ph * 0.1, ph) * 0.06;
    const ex = Math.cos(a) * len, ey = -34 + Math.sin(a) * len;
    ctx.strokeStyle = '#41583A'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(0, -30); ctx.quadraticCurveTo(ex * 0.4, ey * 0.7 - 6, ex, ey); ctx.stroke();
    ctx.save(); ctx.translate(ex, ey); ctx.rotate(a + Math.PI / 2);
    const lf = new Path2D(); lf.moveTo(0, 0); lf.bezierCurveTo(-w, -w * 0.6, -w * 0.8, -w * 2.1, 0, -w * 2.6); lf.bezierCurveTo(w * 0.8, -w * 2.1, w, -w * 0.6, 0, 0); lf.closePath();
    ctx.fillStyle = '#3E5A3B'; ctx.fill(lf);
    ctx.save(); ctx.clip(lf); ctx.fillStyle = '#7FA25F'; ctx.beginPath(); ctx.ellipse(w * 0.75 * Math.sign(Math.cos(a) + 0.3), -w * 1.3, w * 0.7, w * 1.6, 0, 0, TAU); ctx.fill(); ctx.restore();
    ctx.restore();
  }
  // saksı: gölgede pişmiş toprak; sağ kenarda ılık ışık
  const pot = new Path2D(); pot.moveTo(-24, -34); pot.lineTo(24, -34); pot.lineTo(18, 0); pot.lineTo(-18, 0); pot.closePath();
  ctx.fillStyle = '#7A4637'; ctx.fill(pot);
  ctx.save(); ctx.clip(pot); ctx.fillStyle = '#B9744E'; ctx.fillRect(13, -40, 20, 44); ctx.restore();
  ctx.fillStyle = '#8C5240'; ctx.fillRect(-27, -40, 54, 9); ctx.fillStyle = '#C98258'; ctx.fillRect(18, -40, 9, 9);
  ctx.restore();
}

// ---------- ön plan hurma yaprakları (tepesi kadraj dışında; köşeden sarkar, rüzgârla salınır) ----------
// o: {x, y (tepe noktası), s, t, fronds: [[açı(rad), boy]], dark, lit, rachis, sway}
function frondSpray(ctx, o) {
  const s = o.s || 1, t = o.t || 0, sw = o.sway == null ? 1 : o.sway;
  const dark = o.dark || '#2F5A45', mid = o.mid || '#3F7552', lit = o.lit || '#6FA96C', rach = o.rachis || '#5B6B3E';
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  for (const [k, [ang0, len]] of o.fronds.entries()) {
    const ph = k * 1.7 + 0.4;
    const ang = ang0 + K.wob(t, 3.2 + k * 0.37, ph) * 0.035 * sw;
    const droop = len * (0.42 + 0.05 * K.wob(t, 2.4 + k * 0.3, ph + 1) * sw);
    const ex = Math.cos(ang) * len, ey = Math.sin(ang) * len + droop, cx = Math.cos(ang) * len * 0.5, cy = Math.sin(ang) * len * 0.5 - len * 0.08;
    const at = v => { const a = (1 - v) * (1 - v), b = 2 * v * (1 - v), c = v * v; return [b * cx + c * ex, b * cy + c * ey]; };
    const N = 22;
    // yaprakçıklar: rachis boyunca iki sıra, aşağı-dışa sarkar; uca doğru kısalır
    for (let side = 0; side < 2; side++) {
      for (let i = 1; i < N; i++) {
        const v = i / N, [px, py] = at(v), [qx, qy] = at(Math.min(1, v + 0.02));
        const ta = Math.atan2(qy - py, qx - px);
        const off = side ? 0.95 : -0.75;                        // iki yana açı
        const bl = len * 0.34 * Math.sin(Math.PI * (0.12 + 0.88 * v)) * (1 - 0.45 * v) * (0.85 + 0.3 * hash(k * 31 + i * 7 + side));
        const sw2 = K.wob(t, 1.9 + hash(i + k) * 1.4, i * 0.9 + k) * 0.08 * sw;
        let ba = ta + off + sw2; ba = ba + (Math.PI / 2 - ba) * 0.32;   // yerçekimiyle aşağı
        const bx = px + Math.cos(ba) * bl, by = py + Math.sin(ba) * bl, w = 3.6 + 2.2 * (1 - v);
        const nx = -Math.sin(ba) * w, ny = Math.cos(ba) * w;
        ctx.fillStyle = side ? dark : (Math.cos(ba) > 0.2 ? lit : mid);
        ctx.beginPath(); ctx.moveTo(px, py);
        ctx.quadraticCurveTo((px + bx) / 2 + nx, (py + by) / 2 + ny, bx, by);
        ctx.quadraticCurveTo((px + bx) / 2 - nx * 0.6, (py + by) / 2 - ny * 0.6, px, py); ctx.fill();
      }
    }
    ctx.strokeStyle = rach; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(0, 0); for (let i = 1; i <= N; i++) { const [px, py] = at(i / N); ctx.lineTo(px, py); } ctx.stroke();
  }
  ctx.restore();
}
// ---------- avluda sürüklenen kuru yapraklar (yere yakın, yuvarlanarak) ----------
function driftLeaves(ctx, o) {
  const t = o.t || 0, n = o.n || 5, span = o.x1 - o.x0;
  for (let i = 0; i < n; i++) {
    const r1 = hash(i * 3.1 + 7), r2 = hash(i * 5.7 + 1), r3 = hash(i * 2.3 + 4);
    const v = (o.speed || 90) * (0.6 + 0.8 * r1);
    const ph = ((r2 * span + v * t) % span), x = o.x1 - ph;                // sağdan sola
    const y = C.lerp(o.y0, o.y1, r3) - Math.abs(Math.sin(t * (2 + r1 * 2) + i)) * 10 * (o.s || 1);
    const rot = t * (3 + 4 * r2) * (i % 2 ? 1 : -1);
    const edge = Math.min(1, (x - o.x0) / 120, (o.x1 - x) / 120); if (edge <= 0) continue;
    ctx.save(); ctx.globalAlpha = edge; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(o.s || 1, (o.s || 1) * (0.35 + 0.65 * Math.abs(Math.cos(rot * 0.7))));
    ctx.fillStyle = i % 2 ? (o.col || '#B08A58') : (o.col2 || '#9A7448');
    ctx.beginPath(); ctx.moveTo(-9, 0); ctx.quadraticCurveTo(0, -5, 9, 0); ctx.quadraticCurveTo(0, 4, -9, 0); ctx.fill();
    ctx.restore();
  }
}

// ---------- taş döşeme (perspektifli, düzensiz; düşük kontrast) ----------
// o: {cx, yh (ufuk/kaçış çizgisi), y0, y1, h0 (ilk sıra yüksekliği), grow, U (taş boyu, ilk sırada px), x0, x1,
//     fill, alt, joint, lit, litA, seed}
function pavers(ctx, o) {   // o.map(x,y)→[x,y]: her nokta kendi derinliğinin paralaksıyla taşınır (tek, dikişsiz döşeme)
  const MP = o.map || ((x, y) => [x, y]);
  const cx = o.cx, yh = o.yh, seed = o.seed || 1;
  const rr = (a, b) => hash(seed * 17.3 + a * 3.71 + b * 9.13);
  { const a = MP(o.x0, o.y0)[1], b = MP(o.x0, o.y1)[1]; ctx.fillStyle = o.joint; ctx.fillRect(o.x0, a, o.x1 - o.x0, b - a); }
  let y = o.y0, h = o.h0, i = 0; const k0 = o.y0 - yh;
  while (y < o.y1 && i < 40) {
    const yt = y, yb = y + h, kt = (yt - yh) / k0, kb = (yb - yh) / k0, g = Math.max(1.2, h * 0.07);
    let u = -2600 / kt + (rr(i, 0) - 0.5) * o.U;   // yer birimi (ilk sıra px)
    let j = 0;
    while (cx + u * kt < o.x1 + 40 && j < 200) {
      const len = o.U * (0.8 + 0.9 * rr(i, j + 1)); const u1 = u + len;
      const xa = cx + u * kt + g, xb = cx + u1 * kt - g, xc = cx + u1 * kb - g, xd = cx + u * kb + g;
      if (xb > o.x0 - 40) {
        const tone = rr(i + 7, j + 3);
        ctx.fillStyle = tone < 0.33 ? o.fill : tone < 0.66 ? mix(o.fill, o.alt, 0.5) : o.alt;
        const r = Math.min(g * 1.6, h * 0.2), [ax, ay] = MP(xa, yt + g), [bx] = MP(xb, yt + g), [cxx, cy] = MP(xc, yb - g), [dx] = MP(xd, yb - g);
        ctx.beginPath(); ctx.moveTo(ax + r, ay); ctx.lineTo(bx - r, ay); ctx.quadraticCurveTo(bx, ay, bx + (cxx - bx) * 0.08, ay + r);
        ctx.lineTo(cxx, cy - r); ctx.quadraticCurveTo(cxx, cy, cxx - r, cy); ctx.lineTo(dx + r, cy); ctx.quadraticCurveTo(dx, cy, dx, cy - r);
        ctx.lineTo(ax + (dx - ax) * 0.08, ay + r); ctx.quadraticCurveTo(ax, ay, ax + r, ay); ctx.closePath(); ctx.fill();
        if (o.lit) { ctx.fillStyle = rgba(o.lit, o.litA == null ? 0.3 : o.litA); ctx.fillRect(ax + r, ay, bx - ax - 2 * r, Math.max(1, h * 0.05)); }
      }
      u = u1; j++;
    }
    y = yb; h *= o.grow || 1.2; i++;
  }
}

// ---------- güvercin (avluda yem arayan; düz iki ton) ----------
function pigeon(ctx, o) {
  const s = o.s || 1, t = o.t || 0, d = o.dir || 1, L = (o.light || 1) * d, ph = o.ph || 0;
  const body = hz(o.col || '#8C8A98', o.haze), lit = hz(o.colLit || '#B9B6C2', o.haze), dk = hz(o.dk || '#5E5B69', o.haze);
  // gagalama döngüsü: 2.6 sn'de bir iki kez eğilir
  const cyc = ((t + ph) % 2.6) / 2.6; const peck = cyc < 0.3 ? Math.sin(Math.PI * cyc / 0.15) ** 2 * (cyc < 0.15 ? 1 : 1) : 0;
  const walk = Math.sin((t + ph) * 5) * (cyc > 0.45 && cyc < 0.8 ? 1 : 0);
  ctx.save(); ctx.translate(o.x + (o.dx ? o.dx(t) : 0), o.y);
  if (o.shadow) { ctx.fillStyle = o.shadow; ctx.beginPath(); ctx.ellipse(-7 * s, 0.6 * s, 17 * s, 2.5 * s, 0, 0, TAU); ctx.fill(); }   // temas gölgesi (sola uzanır)
  ctx.scale(s * d, s);
  const leg = hz(o.leg || '#B5655A', o.haze), F2 = (c, f) => { ctx.fillStyle = c; ctx.beginPath(); f(); ctx.closePath(); ctx.fill(); };
  // bacaklar + üç parmaklı ayaklar
  ctx.strokeStyle = leg; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const [hx, w] of [[-2.5, walk], [2, -walk]]) { const fx = hx + w * 1.8, fy = -Math.max(0, w) * 1.4;
    ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(hx, -6.5); ctx.lineTo(fx - 0.4, fy - 1); ctx.stroke();
    ctx.lineWidth = 1.0; ctx.beginPath(); ctx.moveTo(fx - 2.4, fy - 0.1); ctx.lineTo(fx - 0.4, fy - 1); ctx.lineTo(fx + 3.4, fy - 0.3); ctx.moveTo(fx - 0.4, fy - 1); ctx.lineTo(fx + 2.4, fy + 0.8); ctx.stroke(); }
  // gövde kalçadan öne eğilir (gagalarken), boyun ayrıca uzanıp iner
  ctx.translate(-0.5, -6); ctx.rotate(peck * 0.38); ctx.translate(0.5, 6);
  const front = L > 0 ? lit : body, back = L > 0 ? body : lit;
  // kuyruk: koyu uçlu yelpaze
  F2(body, () => { ctx.moveTo(-9, -15); ctx.lineTo(-20.5, -10.6); ctx.lineTo(-20, -7.4); ctx.lineTo(-8, -8); });
  F2(dk, () => { ctx.moveTo(-17, -12); ctx.lineTo(-20.8, -10.6); ctx.lineTo(-20.2, -7.2); ctx.lineTo(-16.4, -7.6); });
  // gövde: dolgun göğüs, karına doğru toplanır
  F2(body, () => { ctx.moveTo(4, -20); ctx.bezierCurveTo(-4, -20, -10, -16.5, -13, -11.5); ctx.bezierCurveTo(-10, -6.5, -4, -4.2, 1, -4.6); ctx.bezierCurveTo(8, -5.4, 12, -9.5, 11.4, -14); ctx.bezierCurveTo(11, -18, 8, -20, 4, -20); });
  // boyun + baş
  ctx.save(); ctx.translate(5.5, -14); ctx.rotate(peck * 1.42); ctx.scale(1 - 0.08 * peck, 1 + 0.2 * peck); ctx.translate(-5.5, 14);
  F2(body, () => { ctx.moveTo(-1.5 + 4.5 * peck, -18 + 2.4 * peck); ctx.bezierCurveTo(3 + peck, -20 + peck, 4.4, -23, 5.2, -26); ctx.bezierCurveTo(6.2, -29.4, 11.6, -29.6, 12.6, -26); ctx.bezierCurveTo(12.9, -23, 11, -21.4, 11.4, -14); ctx.lineTo(3, -11); });
  F2(rgba(hz(o.neck || '#5F7A76', o.haze), 0.9), () => { ctx.moveTo(4.4, -22.6); ctx.quadraticCurveTo(8, -21, 11.5, -21.6); ctx.quadraticCurveTo(11, -18.6, 11.3, -16); ctx.quadraticCurveTo(6, -15.6, 1, -18.6); ctx.quadraticCurveTo(3.4, -20.2, 4.4, -22.6); });   // boyundaki yeşilimsi parıltı
  F2(dk, () => { ctx.moveTo(4.7, -24.2); ctx.bezierCurveTo(5, -30, 12.4, -30.4, 12.8, -25.6); ctx.bezierCurveTo(12.6, -23.6, 11.8, -22.6, 11.4, -21.6); ctx.quadraticCurveTo(8, -21, 4.7, -24.2); });
  F2(hz('#E6D8CE', o.haze), () => { ctx.moveTo(12.4, -26.6); ctx.lineTo(14.2, -25.8); ctx.lineTo(12.6, -25.2); });
  F2(hz('#4A3F48', o.haze), () => { ctx.moveTo(12.6, -25.9); ctx.lineTo(16.6, -24.2); ctx.lineTo(12.4, -24.4); });
  ctx.fillStyle = hz('#E2A05E', o.haze); ctx.beginPath(); ctx.arc(10, -26.3, 0.95, 0, TAU); ctx.fill();
  ctx.fillStyle = hz('#2A2028', o.haze); ctx.beginPath(); ctx.arc(10.1, -26.3, 0.5, 0, TAU); ctx.fill();
  ctx.restore();
  // göğsün ışıklı yüzü (ışık bu yandan geliyorsa)
  if (L > 0) F2(front, () => { ctx.moveTo(9.6, -17.6); ctx.bezierCurveTo(12.6, -15, 12.2, -8.6, 5, -5.6); ctx.bezierCurveTo(9, -9, 9.6, -13, 8, -17); });
  // kapalı kanat: açık örtü tüyleri, iki koyu kuşak, koyu uzun uç tüyler
  F2(dk, () => { ctx.moveTo(-6, -14); ctx.quadraticCurveTo(-13, -12.4, -18.4, -9.6); ctx.quadraticCurveTo(-12, -8, -5, -8.4); });
  const wing = new Path2D(); wing.moveTo(5.6, -16.4); wing.bezierCurveTo(1, -19.6, -7, -17.4, -12.4, -12); wing.bezierCurveTo(-9, -8.4, -3, -7.4, 1.4, -8.6); wing.bezierCurveTo(5.4, -10, 7, -13.4, 5.6, -16.4); wing.closePath();
  ctx.fillStyle = L > 0 ? mix(body, lit, 0.55) : lit; ctx.fill(wing);
  ctx.save(); ctx.clip(wing); ctx.strokeStyle = dk; ctx.lineWidth = 1.5; for (const q of [-8.6, -5]) { ctx.beginPath(); ctx.moveTo(q - 0.8, -19); ctx.quadraticCurveTo(q + 2.4, -12, q + 0.4, -5); ctx.stroke(); } ctx.restore(); void back;
  ctx.restore();
}
// avluda yere yakın akan toz: her iplik ayrı yerde başlar, iki ucu incelir; taneler küçük ve yuvarlakça
function courtDust(ctx, o) {
  const { x0, x1, y0, y1 } = o, span = x1 - x0, t = o.t || 0;
  for (let i = 0; i < (o.n || 26); i++) {
    const r1 = hash(i * 1.93 + 4.1), r2 = hash(i * 3.71 + 8.3), r3 = hash(i * 5.17 + 2.9), r4 = hash(i * 7.77 + 6.1), len = 90 + 190 * r3, x = x1 - Z.mod(r2 * span + (190 + 130 * r1) * t, span), e = Math.min(1, (x - x0) / 160, (x1 - x) / 160); if (e <= 0) continue;
    const y = lerp(y0, y1, r4), th = 0.8 + 1.1 * r1, N = 12, w = u => Math.sin(u * 4.6 + r3 * 6 + t * 1.8) * (2 + 3 * r1) - u * 3;
    ctx.fillStyle = rgba(o.col, (o.a || 0.4) * e * (0.35 + 0.65 * r2)); ctx.beginPath();
    for (let q = 0; q <= N; q++) { const u = q / N, h = th * Math.sin(Math.PI * u) * (1 - 0.35 * u); ctx.lineTo(x + len * u, y + w(u) - h); } for (let q = N; q >= 0; q--) { const u = q / N, h = th * Math.sin(Math.PI * u) * (1 - 0.35 * u); ctx.lineTo(x + len * u, y + w(u) + h); } ctx.closePath(); ctx.fill();
  }
  for (let i = 0; i < (o.grains || 50); i++) {
    const r1 = hash(i * 3.17 + 26.5), r2 = hash(i * 7.31 + 2.2), r3 = hash(i * 1.93 + 9.9), x = x1 - Z.mod(r2 * span + 140 * (0.5 + r1) * t, span), y = lerp(y0, y1, r3) - 5 * Math.abs(Math.sin(t * (2 + 3 * r3) + r2 * 9));
    ctx.fillStyle = rgba(o.col, 0.8 * clamp(Math.min(x - x0, x1 - x) / 60) * (0.5 + 0.5 * r3)); ctx.beginPath(); ctx.ellipse(x, y, 1.1 + 0.6 * r1, 0.8 + 0.4 * r1, 0, 0, TAU); ctx.fill();
  }
}

// =====================================================================================================
// S06: yıkıntılar, yuvarlanan sis kütlesi, kum dalgası
// =====================================================================================================
// Sütun: tabanı (x,y) kumda; h boy, w çap; broken: kırık tepe (0 = başlıklı sağlam). Işık sağdan: sağ yarı açık.
// o: {x, y, h, w, broken, lit, sh, cap, seed, rot (devrilme, taban etrafında), haze}
function column(ctx, o) {
  const w = o.w || 34, h = o.h, L = o.light || 1, seed = o.seed || 1, hzz = o.haze;
  const lit = hz(o.lit || '#A3AAB6', hzz), sh = hz(o.sh || '#8A919E', hzz), dk = hz(o.dk || mix(o.sh || '#8A919E', '#2A2E3A', 0.18), hzz);
  ctx.save(); ctx.translate(o.x, o.y); if (o.rot) ctx.rotate(o.rot);
  const top = -h, tw = w * 0.86;
  // gövde (hafif konik), kırık tepe dişli
  const P = new Path2D(); P.moveTo(-w / 2, 40); P.lineTo(-tw / 2, top);
  if (o.broken) { const r = C.rnd(seed * 97 + 3); const n = 5; for (let i = 1; i < n; i++) { const xx = -tw / 2 + tw * i / n; P.lineTo(xx, top - (r() * 0.9 + 0.1) * w * 0.55 * (i % 2 ? 1 : 0.4)); } }
  P.lineTo(tw / 2, top); P.lineTo(w / 2, 40); P.closePath();
  ctx.fillStyle = sh; ctx.fill(P);
  ctx.save(); ctx.clip(P); ctx.fillStyle = lit; ctx.fillRect(L > 0 ? w * 0.02 : -w, top - w, w, h + w + 50);
  // yivler ve tambur derzleri
  ctx.strokeStyle = rgba(dk, 0.55); ctx.lineWidth = Math.max(1, w * 0.04);
  for (const fx of [-0.28, 0.0, 0.28]) { ctx.beginPath(); ctx.moveTo(fx * w, 40); ctx.lineTo(fx * tw, top); ctx.stroke(); }
  const dr = C.rnd(seed * 13 + 1); for (let yy = -w * 1.6; yy > top + 10; yy -= w * (1.3 + dr() * 0.6)) { ctx.beginPath(); ctx.moveTo(-w, yy); ctx.lineTo(w, yy - w * 0.04); ctx.stroke(); }
  ctx.restore();
  if (!o.broken) {
    // başlık: boyun + yastık + abaküs
    ctx.fillStyle = sh; ctx.fillRect(-tw / 2 - w * 0.08, top - w * 0.22, tw + w * 0.16, w * 0.22);
    ctx.fillStyle = lit; ctx.fillRect(L > 0 ? 0 : -tw / 2 - w * 0.08, top - w * 0.22, tw / 2 + w * 0.08, w * 0.22);
    ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(-tw / 2 - w * 0.08, top - w * 0.22); ctx.quadraticCurveTo(-w * 0.75, top - w * 0.42, -w * 0.78, top - w * 0.6); ctx.lineTo(w * 0.78, top - w * 0.6); ctx.quadraticCurveTo(w * 0.75, top - w * 0.42, tw / 2 + w * 0.08, top - w * 0.22); ctx.closePath(); ctx.fill();
    ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(0, top - w * 0.22); ctx.lineTo(tw / 2 + w * 0.08, top - w * 0.22); ctx.quadraticCurveTo(w * 0.75, top - w * 0.42, w * 0.78, top - w * 0.6); ctx.lineTo(0, top - w * 0.6); ctx.closePath(); ctx.fill();
    ctx.fillStyle = sh; ctx.fillRect(-w * 0.86, top - w * 0.82, w * 1.72, w * 0.24); ctx.fillStyle = lit; ctx.fillRect(0, top - w * 0.82, w * 0.86, w * 0.24);
  }
  ctx.restore();
}
// Yıkık sivri kemer kapısı: iki ayak + kemer + üstte kırık duvar. o: {x (orta), y (taban), w (açıklık), h (kemer tepesi), pier, wallTop, breakL, lit, sh, haze}
function ruinArch(ctx, o) {
  const hzz = o.haze, L = o.light || 1;
  const lit = hz(o.lit || '#A3AAB6', hzz), sh = hz(o.sh || '#8A919E', hzz), dk = hz(o.dk || '#727987', hzz);
  const pier = o.pier || 56, W = o.w, H = o.h, x = o.x, y = o.y;
  const outer = { x, y, w: W + pier * 2, h: H + pier * 0.9 };
  const wallTop = y - (o.wallTop || H + pier * 2.2);
  // kütle: dış dikdörtgen (kırık üst kenar) eksi açıklık
  const r = C.rnd((o.seed || 1) * 31 + 7);
  const mass = new Path2D(); const x0 = x - W / 2 - pier, x1 = x + W / 2 + pier;
  // kırık üst kenar taş sıraları boyunca basamaklı kopar (yıkık duvar): sola doğru alçalır, sağ uçta da bir sıra düşer
  const yL = y - H * (o.breakL || 0.55), CH = 46;
  const snap = v => y - 40 - Math.round((y - 40 - v) / CH) * CH;
  mass.moveTo(x0, y + 60); mass.lineTo(x0, snap(yL));
  const steps = 5, sw = (x1 - x0) / steps; let prev = snap(yL);
  for (let i = 1; i <= steps; i++) {
    const u = i / steps, xx = x0 + sw * i;
    let v = C.lerp(yL, wallTop, Math.min(1, u / 0.7)); if (u > 0.9) v += CH * 1.2;   // en yüksek sıra 3/5'te, sağ uçta bir sıra düşer
    v = snap(v + (r() - 0.5) * CH * 0.5);
    const xm = xx - sw * (0.38 + 0.12 * r());
    mass.lineTo(xm, prev); mass.lineTo(xm + 5 * Math.sign(v - prev), v); prev = v;
  }
  mass.lineTo(x1, prev); mass.lineTo(x1, y + 60); mass.closePath();
  const open = K.archPath(x, y + 60, W, H + 60);
  const cut = new Path2D(); cut.rect(x0 - 10, wallTop - 300, x1 - x0 + 20, y - wallTop + 400); K.archPath(x, y + 60, W, H + 60, cut);
  ctx.save(); ctx.clip(mass); ctx.clip(cut, 'evenodd');
  ctx.fillStyle = sh; ctx.fillRect(x0 - 10, wallTop - 300, x1 - x0 + 20, y - wallTop + 400);
  // sağ yanlar ışıklı: sağ ayak ve kemer çevresinin sağ yarısı
  ctx.fillStyle = lit; ctx.fillRect(L > 0 ? x : x0 - 10, wallTop - 300, (x1 - x0) / 2 + 10, y - wallTop + 400);
  // kemer halkası çizgisi ve taş sıraları
  ctx.strokeStyle = rgba(dk, 0.6); ctx.lineWidth = 3; ctx.stroke(K.archPath(x, y + 60, W + pier * 0.9, H + 60 + pier * 0.55));
  for (let yy = y - 40; yy > wallTop - 40; yy -= 46) { ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.strokeStyle = rgba(dk, 0.32); ctx.lineWidth = 2; ctx.stroke(); }
  ctx.restore();
  // açıklığın iç yan yüzü (kalınlık): sol iç yüz ışık alır
  ctx.save(); ctx.clip(open); ctx.fillStyle = hz(o.inner || '#B3B9C3', hzz); ctx.beginPath(); ctx.rect(x - W / 2 - 2, y - H - 80, 14, H + 200); ctx.fill(); ctx.restore();
}
// Yatık kırık sütun parçası / başlık taşı (yerde, yarı gömülü)
function drum(ctx, o) {
  const w = o.w, h = o.h, hzz = o.haze, L = o.light || 1;
  const lit = hz(o.lit || '#A09A98', hzz), sh = hz(o.sh || '#7D7779', hzz), end = hz(o.end || '#B6B0AC', hzz);
  // yivli taş tambur (yatık, yarı gömülü): kenarları yontuk, uç yüzü aşınmış; tabanına kum yığılmış
  const r = C.rnd(Math.round(Math.abs(o.x * 7 + o.y * 3)) + 11);
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0);
  const ex = L > 0 ? w / 2 : -w / 2, back = -ex;
  const body = new Path2D(); body.moveTo(back, -h * 0.06);
  // üst kenar: hafif dişli (aşınmış yiv sırtları), uca doğru bir kırık
  const n = 7; for (let i = 0; i <= n; i++) { const u = i / n, x = lerp(back, ex, u); body.lineTo(x, -h + (i % 2 ? 1.5 : 0) + (i === 2 ? h * 0.12 * r() : 0)); }
  body.lineTo(ex, 0); body.lineTo(back, 0); body.closePath();
  ctx.fillStyle = sh; ctx.fill(body);
  ctx.save(); ctx.clip(body);
  ctx.fillStyle = lit; ctx.fillRect(-w, -h - 4, 2 * w, h * 0.42 + 4);
  // yivler: boy boyunca ince koyu/açık çiftler
  for (const fy of [0.2, 0.36, 0.55, 0.74]) { ctx.fillStyle = rgba(sh, fy < 0.4 ? 0.55 : 0.7); ctx.fillRect(-w, -h * (1 - fy) - 1, 2 * w, Math.max(1.2, h * 0.035)); ctx.fillStyle = rgba(lit, 0.35); ctx.fillRect(-w, -h * (1 - fy) + Math.max(1.2, h * 0.035) - 1, 2 * w, Math.max(1, h * 0.025)); }
  // yontuk köşe (geri uçta)
  ctx.fillStyle = mix(sh, '#000000', 0.08); ctx.beginPath(); ctx.moveTo(back, -h); ctx.lineTo(back + Math.sign(ex) * w * 0.16, -h); ctx.lineTo(back, -h * 0.55); ctx.closePath(); ctx.fill();
  ctx.restore();
  // uç yüz: elips + aşınmış iç halka ve kırık bir dilim
  ctx.fillStyle = end; ctx.beginPath(); ctx.ellipse(ex, -h / 2, h * 0.24, h / 2, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = rgba(sh, 0.45); ctx.beginPath(); ctx.ellipse(ex + Math.sign(ex) * h * 0.02, -h / 2, h * 0.13, h * 0.3, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(ex, -h); ctx.lineTo(ex + Math.sign(ex) * h * 0.2, -h * 0.84); ctx.lineTo(ex + Math.sign(ex) * h * 0.06, -h * 0.66); ctx.lineTo(ex - Math.sign(ex) * h * 0.08, -h * 0.82); ctx.closePath(); ctx.fill();
  ctx.restore();
  // tabanına yığılan kum (gövdenin alt üçte birini örter)
  const sand = o.sand || mix(sh, '#C9C1BA', 0.55);
  ctx.fillStyle = sand; ctx.beginPath(); ctx.moveTo(o.x - w * 0.75, o.y + 3);
  ctx.quadraticCurveTo(o.x - w * 0.45, o.y - h * 0.34, o.x - w * 0.1, o.y - h * 0.28); ctx.quadraticCurveTo(o.x + w * 0.35, o.y - h * 0.22, o.x + w * 0.8, o.y + 3); ctx.closePath(); ctx.fill();
}
// Yıkıntı taşı (kesme blok): ışıklı üst yüz + sağ yan (ışık sağdan) + gölgeli ön yüz; dibi kuma gömülü.
// o: {x, y (kum çizgisi), w, h, d (üst yüz derinliği), rot, lit, mid, sh, sand}
function block(ctx, o) {
  const w = o.w, h = o.h, d = o.d || w * 0.28, L = o.light || 1;
  const lit = o.lit || '#BDB6B1', mid = o.mid || '#958D8D', sh = o.sh || '#6F6769';
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0);
  const sk = d * 0.55 * L;                                         // üst yüzün eğikliği
  ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(-w / 2, 0); ctx.lineTo(-w / 2, -h); ctx.lineTo(w / 2, -h); ctx.lineTo(w / 2, 0); ctx.closePath(); ctx.fill();
  ctx.fillStyle = mid; ctx.beginPath(); ctx.moveTo(w / 2, 0); ctx.lineTo(w / 2, -h); ctx.lineTo(w / 2 + sk, -h - d * 0.6); ctx.lineTo(w / 2 + sk, -d * 0.6); ctx.closePath(); ctx.fill();
  ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(-w / 2, -h); ctx.lineTo(w / 2, -h); ctx.lineTo(w / 2 + sk, -h - d * 0.6); ctx.lineTo(-w / 2 + sk, -h - d * 0.6); ctx.closePath(); ctx.fill();
  // kırık köşe
  ctx.fillStyle = mid; ctx.beginPath(); ctx.moveTo(-w / 2, -h); ctx.lineTo(-w / 2 + w * 0.18, -h); ctx.lineTo(-w / 2, -h + h * 0.3); ctx.closePath(); ctx.fill();
  ctx.restore();
  // dibine yığılan kum
  if (o.sand) { ctx.fillStyle = o.sand; ctx.beginPath(); ctx.moveTo(o.x - w * 0.8, o.y + 2); ctx.quadraticCurveTo(o.x - w * 0.3, o.y - h * 0.42, o.x + w * 0.1, o.y - h * 0.3); ctx.quadraticCurveTo(o.x + w * 0.5, o.y - h * 0.2, o.x + w * 0.9, o.y + 2); ctx.closePath(); ctx.fill(); }
}
// Yuvarlanan sis kütlesi: üst üste üç sıra kabarık sis; üst sıra alttan hızlı ilerler (yuvarlanma), kabarcıklar şişip iner.
// o: {x (ön kenar, sola doğru ilerler), y (taban), w (boy), h, t, k (0..1), cols:[alt, orta, üst], a, seed}

// ---------- S05: gölgedeki avluda iri toprak saksı (sardunya: oval yapraklı dallar, mercan tomurcuklar) ----------
function courtPot(ctx, o) {
  const s = o.s || 1, t = o.t || 0;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(58,32,38,0.42)'; ctx.beginPath(); ctx.ellipse(-20, 1, 62, 8, 0, 0, TAU); ctx.fill();
  const st = (x, ang, h, n, sd, bud, curl) => Z.leafy(ctx, { x, y: -64, ang, h, n, seed: sd, t, light: 1, col: '#3A5F45', colLit: '#6E9A66', stem: '#567A50', lw: 27, sway: 1.7, bud, curl });
  st(-10, -0.78, 74, 5, 3, null, 0.5); st(12, 0.84, 72, 5, 5, null, 0.5); st(-6, -0.42, 100, 6, 7, '#D9705F', 0.3); st(9, 0.46, 96, 6, 9, '#D9705F', 0.3); st(1, 0.03, 112, 7, 11, '#E07C68', 0.2);
  st(-4, -0.2, 64, 4, 13, null, 0.6); st(5, 0.24, 60, 4, 15, null, 0.6);
  const pot = new Path2D(); pot.moveTo(-33, -62); pot.bezierCurveTo(-40, -36, -34, -12, -22, 2); pot.quadraticCurveTo(0, 7, 22, 2); pot.bezierCurveTo(34, -12, 40, -36, 33, -62); pot.closePath();
  ctx.fillStyle = '#7D4539'; ctx.fill(pot);
  ctx.save(); ctx.clip(pot);
  ctx.fillStyle = '#A8634A'; ctx.beginPath(); ctx.moveTo(10, -70); ctx.bezierCurveTo(20, -40, 14, -14, 4, 8); ctx.lineTo(50, 8); ctx.lineTo(50, -70); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(52,28,30,0.35)'; ctx.beginPath(); ctx.moveTo(-40, -62); ctx.lineTo(40, -62); ctx.lineTo(40, -52); ctx.quadraticCurveTo(0, -46, -40, -52); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#D9A777'; ctx.globalAlpha = 0.55; ctx.lineWidth = 2; ctx.lineJoin = 'round'; ctx.beginPath(); for (let i = 0; i <= 14; i++) { const u = i / 14 * 2 - 1, x = u * 39, y = -32 + (1 - u * u) * 4 + (i % 2 ? -4 : 3); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); } ctx.stroke(); ctx.globalAlpha = 1;
  ctx.restore();
  const rim = new Path2D(); rim.moveTo(-39, -74); rim.quadraticCurveTo(0, -68, 39, -74); rim.quadraticCurveTo(42, -68, 38, -61); rim.quadraticCurveTo(0, -55, -38, -61); rim.quadraticCurveTo(-42, -68, -39, -74); rim.closePath();
  ctx.fillStyle = '#8F5140'; ctx.fill(rim); ctx.save(); ctx.clip(rim); ctx.fillStyle = '#C07B58'; ctx.beginPath(); ctx.moveTo(14, -80); ctx.lineTo(9, -50); ctx.lineTo(50, -50); ctx.lineTo(50, -80); ctx.closePath(); ctx.fill(); ctx.restore();
  ctx.restore();
}
// yerde yatan kuru yaprak: iki tonlu, küçük gölgesiyle
function restLeaf(ctx, x, y, a, l, warm) {
  ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.55);
  ctx.save(); ctx.translate(-2, 4); Z.ovalLeaf(ctx, 0, 0, a, l, l * 0.34, 'rgba(56,32,36,0.45)', 'rgba(56,32,36,0.45)', 1); ctx.restore();
  Z.ovalLeaf(ctx, 0, 0, a, l, l * 0.34, warm ? '#9A6A42' : '#8E7746', warm ? '#C08E5A' : '#B49B62', 1);
  ctx.restore();
}

// ---------- S06: kum fırtınası duvarı (haboob), EKRAN uzayında ----------
// Dört derinlik sırası (arkada yüksek ve puslu, önde alçak ve koyu). Her sıra TEK birleşik siluettir: loblar zarf boyunca tepeden öne,
// önden tabana yürür (duvar öne devrilir). Sıranın içi üç düz tondur ve her ton kendi lob grubunun birleşimidir: gövde · içe çekilmiş gölge
// lobları · ışığa (sağ-üst) bakan temiz ışık lobları. Loblar tek tek üst üste boyanmaz → kesişim artığı (diş, üçgen) oluşmaz.
// Arkası da opak loblarla biter: üst sıra önce, alt sıralar daha geride, küçülen loblarla basamak basamak alçalır (saydam silme yok).
// o: {xf cephe x'i, base taban y, H yükseklik, t, k grup saydamlığı, scale, sx lobların yatay basıklığı, rows, tailK arka uzunluk}
const HB_FRONT = [[70, 0], [22, 0.14], [36, 0.32], [6, 0.52], [-44, 0.7], [-40, 0.84], [44, 0.96], [180, 1.01], [340, 0.96], [520, 1.03]];
const HB_TAIL = [[650, 1040], [770, 1190], [880, 1330], [960, 1440]];
let HBC = null;
const catmull = (P, n) => { const o = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let k = 0; k < n; k++) { const u = k / n, u2 = u * u, u3 = u2 * u; o.push([0, 1].map(q => 0.5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u3))); } } o.push(P[P.length - 1]); return o; };
function haboob(ctx, o) {
  const { xf, base, H, t } = o, W = C.W, q0 = o.scale || 1, dust = o.hazeCol || '#80746D', gnd = o.ground || '#AEA49C', k = o.k == null ? 1 : o.k, sx = o.sx || 1; if (k <= 0.003 || H < 4 || xf > W + 260) return;
  if (!HBC) HBC = C.createCanvas(W, 1100);
  const c = HBC.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, W, 1100);
  const lx = 0.6, ly = -0.8;
  const ROWS = o.rows || [
    { dx: 40, h: 1.0, r: 138, sp: 0.92, v: 120, w: 0.5, lit: '#C9BEB5', mid: '#B4A89F', sh: '#A2968F', dp: '#968A83', un: 0.05 },
    { dx: 24, h: 0.77, r: 122, sp: 0.92, v: 140, w: 0.6, lit: '#BDAFA3', mid: '#A29488', sh: '#8E8077', dp: '#81746D', un: 0.13 },
    { dx: -16, h: 0.50, r: 100, sp: 0.92, v: 165, w: 0.7, lit: '#B0A194', mid: '#938478', sh: '#7D7069', dp: '#716560', un: 0.18 },
    { dx: -84, h: 0.25, r: 74, sp: 0.95, v: 200, w: 0.9, lit: '#B9AB9E', mid: '#998B80', sh: '#83766F', dp: '#8B8079', un: 0.22 },
  ];
  ROWS.forEach((R0, ri) => {
    const R = q0 === 1 ? R0 : Object.assign({}, R0, { dx: R0.dx * q0, r: R0.r * q0, v: R0.v * (0.4 + 0.6 * q0) });
    const fx = (0.55 + 0.45 * R.h) * q0, [tp, te] = HB_TAIL[Math.min(3, ri + (o.rows ? 1 : 0))].map(v => v * q0 * (o.tailK || 1)), ht = H * R.h;
    const und = x => 1 + R.un * (0.65 * Math.sin(x * 0.0058 / q0 + ri * 2.3 + 0.6) + 0.35 * Math.sin(x * 0.0131 / q0 + ri * 1.1));
    const P = HB_FRONT.map(([x, v]) => [x * fx, v]); for (let x = 520 * fx + 190 * q0; x < tp - 95 * q0; x += 190 * q0) P.push([x, 0.99]);   // kuyruk başına (tp) çok yakın nokta eklenmez: catmull orada geri kıvrılıp lobu tek kare dışarı fırlatıyordu
    for (const [u, v] of [[0, 1], [0.3, 0.9], [0.55, 0.66], [0.78, 0.36], [0.93, 0.12], [1, 0]]) P.push([lerp(tp, te, u), v]);
    const E = catmull(P.map(([x, v]) => [xf + R.dx + x, base - ht * v * lerp(1, und(x), C.ss((v - 0.4) / 0.45))]), 8);
    const S = [0]; for (let i = 1; i < E.length; i++) S.push(S[i - 1] + Math.hypot(E[i][0] - E[i - 1][0], E[i][1] - E[i - 1][1]));
    const LT = S[S.length - 1], n = Math.floor(LT / (R.r * R.sp)), gap = LT / n;
    const at = q => { let i = 1; while (i < S.length - 1 && S[i] < q) i++; const u = (q - S[i - 1]) / (S[i] - S[i - 1]), dx = E[i][0] - E[i - 1][0], dy = E[i][1] - E[i - 1][1], l = Math.hypot(dx, dy) || 1; return [lerp(E[i - 1][0], E[i][0], u), lerp(E[i - 1][1], E[i][1], u), -dy / l, dx / l]; };
    // loblar: [x, y, r, ışığa dönüklük 0..1, içe yön]
    const LB = [], ctr = [];
    for (let j = 0; j < n; j++) {
      const q = Z.mod(j * gap + (hash(j * 3.3 + ri) - 0.5) * gap * 0.3 - R.v * t, LT), h1 = hash(j * 5.1 + ri * 11 + 0.3), h2 = hash(j * 2.7 + ri * 7 + 1.9), p = at(q);
      const back = C.ss((p[0] - xf - R.dx - tp) / (te - tp)), r = R.r * (0.8 + 0.55 * h1) * (0.6 + 0.4 * C.ss(q / (260 * q0))) * (1 - 0.5 * back) * C.ss((LT - q) / (150 * q0)) * Math.min(1, 0.35 + ht / (R.r * 3));
      if (r < 2) continue;
      const x = p[0] + p[2] * r * 0.55, y = p[1] + p[3] * r * 0.55; ctr.push([q, x, y]);
      LB.push([x, y, r, C.ss((-p[2] * lx - p[3] * ly + 0.75) / 1.35), p[2], p[3], 0, j]);
      // iki yan lob: ağır ağır yuvarlanır, siluete küçük bir omuz verir
      for (let m = 0; m < 2; m++) { const a = h2 * TAU + m * 2.6 - R.w * t * (0.8 + 0.4 * h1), d = r * 0.66, rr = r * (0.52 + 0.12 * hash(m * 3.1 + h2 * 5)), f = Math.cos(a) * -p[2] + Math.sin(a) * -p[3];
        LB.push([x + Math.cos(a) * d * sx, y + Math.sin(a) * d, rr, C.ss((Math.cos(a) * lx + Math.sin(a) * ly + 0.1) / 0.7) * C.ss((f + 0.2) / 0.6), p[2], p[3], 1]); }
    }
    ctr.sort((a, b) => b[0] - a[0]); if (!ctr.length) return;
    const y0 = base - ht, vis = (x, rr) => x + rr * sx > -30 && x - rr * sx < W + 30, xT = ctr[0][1];
    const uni = f => { const p = new Path2D(); for (const l of LB) { const q = f(l); if (q && q[2] > 1 && vis(q[0], q[2])) { p.moveTo(q[0] + q[2] * sx, q[1]); p.ellipse(q[0], q[1], q[2] * sx, q[2], 0, 0, TAU); } } return p; };
    const core = new Path2D(); core.moveTo(xT, base + 60); for (const q of ctr) core.lineTo(q[1], q[2]); core.lineTo(xf + R.dx + 60 * q0, base + 60); core.closePath();
    const sil = uni(l => l), G2 = (a, b) => { const g = c.createLinearGradient(0, y0, 0, base); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
    // 1) birleşik gövde
    c.fillStyle = G2(R.mid, mix(R.mid, R.sh, 0.5)); c.fill(core); c.fill(sil);
    // 2) gölge: ana lobların içe ve ışığın tersine kaymış birleşimi
    c.fillStyle = G2(R.sh, R.dp); { const p = uni(l => l[6] ? null : [l[0] + (l[4] * 0.95 - lx * 0.35) * l[2] * sx, l[1] + (l[5] * 0.95 - ly * 0.35) * l[2], l[2] * 0.98]);
      const q2 = new Path2D(); q2.moveTo(xT - R.r * 0.9, base + 60); for (const l of LB.filter(l => !l[6]).sort((a, b) => b[0] - a[0])) q2.lineTo(l[0] + (l[4] * 0.95 - lx * 0.35) * l[2] * sx, l[1] + (l[5] * 0.95 - ly * 0.35) * l[2]); q2.lineTo(xf + R.dx + R.r, base + 60); q2.closePath();
      for (const cl of [core, sil]) { c.save(); c.clip(cl); c.fill(q2); c.fill(p); c.restore(); } }
    // 3) ışık: her lobun sağ-üst kenarına içten teğet, tek renk birleşim
    c.save(); c.clip(sil);   // ışık lobu silueti ışık yanında biraz aşar, siluet kırpar: ışıklı kenarda ince koyu çizgi kalmaz
    c.fillStyle = R.lit; c.fill(uni(l => { const rr = l[2] * lerp(0.4, 0.76, l[3]) * (l[6] ? l[3] : 1), d = (l[2] - rr) * lerp(1, 1.5, l[3]); return [l[0] + lx * d * sx, l[1] + ly * d, rr]; }));
    // 4) en parlak yüz: ana lobların ışık kenarı boyunca kesintisiz, dar ikinci kademe (ayrı lekeler değil, tek kuşak)
    c.fillStyle = mix(R.lit, o.hi || '#F0E8DE', 0.26); c.fill(uni(l => { if (l[6]) return null; const f = C.ss((l[3] - 0.35) / 0.45); return [l[0] + lx * l[2] * 0.62 * sx, l[1] + ly * l[2] * 0.62, l[2] * 0.62 * f]; }));
    c.restore();
    // sıranın dibi bir sonrakinin üst kenarından önce pusa açılır (sıralar birbirinden ayrılır)
    if (ri < ROWS.length - 1) { const yy = base - ht * 0.34, up = 90 * q0, hh = c.createLinearGradient(0, yy - up, 0, base); hh.addColorStop(0, rgba(dust, 0)); hh.addColorStop(1, rgba(dust, o.hazeA == null ? 0.5 : o.hazeA)); c.globalCompositeOperation = 'source-atop'; c.fillStyle = hh; c.fillRect(0, yy - up, W, H); c.globalCompositeOperation = 'source-over'; }
  });
  // gövdenin içinden akan ince toz damarları
  c.globalCompositeOperation = 'source-atop';
  if (!o.rows) for (let j = 0; j < 4; j++) K.sandVeil(c, { y: base - H * (0.12 + 0.2 * j), x0: Math.max(-200, xf), x1: W + 300, t: t + j * 0.6, k: 1, wind: -1, n: 5, h: 90, col: '#E0D6CB', a: 0.24, speed: 460 + 60 * j, seed: 41 + j * 5, lenK: 2.0, thK: 1.8 });
  // taban: yerin kumuna karışır
  const gb = c.createLinearGradient(0, base - H * 0.16, 0, base); gb.addColorStop(0, rgba(gnd, 0)); gb.addColorStop(1, rgba(gnd, 0.95)); c.fillStyle = gb; c.fillRect(0, base - H * 0.16, W, H);
  if (o.fadeBase) { c.globalCompositeOperation = 'destination-out'; const f = c.createLinearGradient(0, base - o.fadeBase, 0, base); f.addColorStop(0, 'rgba(0,0,0,0)'); f.addColorStop(1, 'rgba(0,0,0,1)'); c.fillStyle = f; c.fillRect(0, base - o.fadeBase, W, o.fadeBase + 200); }
  c.globalCompositeOperation = 'source-over';
  ctx.save(); ctx.globalAlpha *= k;
  if (!o.rows) { // cephenin önünde yarı saydam toz: duvarın kenarını havaya karıştırır
    for (const [dx, v, rx, ry, a] of [[-40, 0.74, 170, 230, 0.26], [-70, 0.4, 160, 220, 0.24], [-130, 0.14, 260, 150, 0.42]]) { const x = xf + dx + 60, y = base - v * H, g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, rgba('#A99C92', a)); g.addColorStop(0.5, rgba('#A99C92', a * 0.45)); g.addColorStop(1, rgba('#A99C92', 0)); ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore(); }
  }
  ctx.drawImage(HBC, 0, 0);
  if (!o.rows) for (let j = 0; j < 4; j++) // tepeden ve alından öne savrulan toz tülleri
    K.sandVeil(ctx, { y: base - H * [0.93, 0.76, 0.52, 0.3][j], x0: xf - 250, x1: xf + 330, t: t + j * 0.37, k: 1, wind: -1, n: 9, h: 100, col: j < 2 ? '#CFC4BA' : '#C2B5A9', a: 0.62, speed: 330, seed: 81 + j * 3, lenK: 1.25, thK: 2.6 });
  ctx.restore();
}

// ---------- S06: kuma yarı gömülü, yatık yivli sütun ----------
// (x,y) eksenin ortası; len, r; rot; bury: x=>y (bu eğrinin altı kumda kalır). Silindir: her yiv kendi eğimine göre tonlanır; sağ uçta kesit yüzü.
function lyingColumn(ctx, o) {
  const { len, r } = o, sd = o.seed || 1, lit = o.lit || '#CFC6BE', sh = o.sh || '#77707A', end = o.end || '#D8CFC6', x0 = -len / 2, x1 = len / 2, ca = Math.cos(o.rot || 0), sa = Math.sin(o.rot || 0);
  const bury = o.bury, clip = new Path2D(); clip.moveTo(o.x - len, o.y - len * 2); for (let x = o.x - len; x <= o.x + len; x += 6) clip.lineTo(x, bury(x) + Math.sin(x * 0.045 + sd) * 3 + Math.sin(x * 0.017 + sd * 2) * 5); clip.lineTo(o.x + len, o.y - len * 2); clip.closePath();
  // kumdaki gölge: ışığın tersine (sol-alt) uzanır
  ctx.fillStyle = rgba(o.shadow || '#3E3844', 0.3); ctx.beginPath(); for (let i = 0; i <= 20; i++) { const u = i / 20, x = o.x + lerp(-len * 0.72, len * 0.5, u); const y = bury(x) + 2; if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); } for (let i = 20; i >= 0; i--) { const u = i / 20, x = o.x + lerp(-len * 0.72, len * 0.5, u); ctx.lineTo(x - r * 0.3, bury(x) + r * 0.5 * Math.pow(Math.sin(Math.PI * clamp(u * 0.9 + 0.05)), 0.6)); } ctx.closePath(); ctx.fill();
  ctx.save(); ctx.clip(clip); ctx.translate(o.x, o.y); ctx.transform(ca, sa, -sa, ca, 0, 0);
  const P = new Path2D(), rr = C.rnd(sd * 131 + 9); P.moveTo(x1, -r); P.lineTo(x0 + r * 0.2, -r);
  const J = 7; for (let i = 0; i <= J; i++) P.lineTo(x0 + (i % 2 ? r * 0.42 : 0) * (0.5 + rr()) + r * 0.25 * Math.abs(i / J - 0.5), lerp(-r * 0.9, r, i / J)); P.lineTo(x1, r); P.closePath();
  ctx.fillStyle = sh; ctx.fill(P); ctx.save(); ctx.clip(P);
  const N = 10; for (let i = 0; i < N; i++) {
    const a = -Math.PI / 2 + Math.PI * i / N, b = -Math.PI / 2 + Math.PI * (i + 1) / N, m = lerp(a, b, 0.36), ya = Math.sin(a) * r, yb = Math.sin(b) * r, ym = Math.sin(m) * r, k = clamp(Math.cos((a + b) / 2 + 0.75));
    ctx.fillStyle = mix(sh, lit, 0.12 + k * 0.86); ctx.fillRect(x0 - 20, ym, len + 40, yb - ym + 0.6); ctx.fillStyle = mix(mix(sh, '#2E2A38', 0.05), lit, 0.08 + k * 0.7); ctx.fillRect(x0 - 20, ya, len + 40, ym - ya + 0.6);   // yiv: gölge dudağı + ışıklı içi
  }
  // tambur derzleri + çatlak + yontuk
  for (const f of (o.joints || [0.36, 0.7])) { const x = lerp(x0, x1, f); ctx.strokeStyle = rgba('#3F3A47', 0.55); ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(x, 0, r * 0.3, r, 0, -Math.PI / 2, Math.PI / 2); ctx.stroke(); ctx.strokeStyle = rgba(lit, 0.4); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.ellipse(x + 3, 0, r * 0.3, r, 0, -Math.PI / 2, 0.2); ctx.stroke(); }
  ctx.fillStyle = rgba('#3F3A47', 0.5); ctx.beginPath(); { const cx = lerp(x0, x1, 0.53); ctx.moveTo(cx - 3, -r); ctx.lineTo(cx + r * 0.2, -r * 0.5); ctx.lineTo(cx + r * 0.06, -r * 0.16); ctx.lineTo(cx + r * 0.34, r * 0.3); ctx.lineTo(cx + r * 0.16, -r * 0.14); ctx.lineTo(cx + r * 0.3, -r * 0.52); ctx.lineTo(cx + 5, -r); } ctx.closePath(); ctx.fill();
  ctx.restore();
  // kesit yüzü (yivli kenar, iç halka, ortada zıvana yuvası, kırık bir köşe)
  const ex = r * 0.42, E = new Path2D(); for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU, q = 1 - 0.045 * Math.abs(Math.cos(a * 10)); const x = x1 + Math.cos(a) * ex * q, y = Math.sin(a) * r * q; if (i) E.lineTo(x, y); else E.moveTo(x, y); } E.closePath();
  ctx.fillStyle = end; ctx.fill(E); ctx.save(); ctx.clip(E);
  ctx.fillStyle = rgba(sh, 0.28); ctx.beginPath(); ctx.moveTo(x1 - ex, r * 0.1); ctx.quadraticCurveTo(x1, r * 0.34, x1 + ex, r * 0.02); ctx.lineTo(x1 + ex, r); ctx.lineTo(x1 - ex, r); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba(sh, 0.5); ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(x1, 0, ex * 0.72, r * 0.72, 0, 0, TAU); ctx.stroke();
  ctx.strokeStyle = rgba(sh, 0.32); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x1 - ex * 0.5, -r * 0.2); ctx.lineTo(x1 - ex * 0.05, r * 0.02); ctx.lineTo(x1 + ex * 0.1, r * 0.36); ctx.stroke();
  ctx.fillStyle = mix(sh, lit, 0.35); ctx.beginPath(); ctx.moveTo(x1 - ex * 0.5, -r * 1.05); ctx.lineTo(x1 - ex * 0.1, -r * 0.62); ctx.lineTo(x1 + ex * 0.42, -r * 0.74); ctx.lineTo(x1 + ex * 0.8, -r * 1.05); ctx.closePath(); ctx.fill();
  ctx.restore(); ctx.restore();
}
// ---------- S06: bir taşı/sütun parçasını kumda gömülü çizer: bury(x) eğrisinin altı görünmez, sol-altında yumuşak gölge ----------
function sunk(ctx, o, fn) {
  const w = o.w, P = new Path2D(); P.moveTo(o.x - w * 3, o.y - w * 5); for (let x = o.x - w * 3; x <= o.x + w * 3; x += 5) P.lineTo(x, o.bury(x) + Math.sin(x * 0.06) * 2.4 + Math.sin(x * 0.023 + 1) * 3); P.lineTo(o.x + w * 3, o.y - w * 5); P.closePath();
  ctx.fillStyle = rgba(o.shadow || '#3E3844', 0.28); ctx.beginPath(); const a = o.x - w * 1.25, b = o.x + w * 0.62;
  for (let i = 0; i <= 14; i++) { const x = lerp(a, b, i / 14); if (i) ctx.lineTo(x, o.bury(x) - 2); else ctx.moveTo(x, o.bury(x) - 2); } for (let i = 14; i >= 0; i--) { const x = lerp(a, b, i / 14); ctx.lineTo(x, o.bury(x) + w * 0.24 * Math.pow(Math.sin(Math.PI * i / 14), 0.7)); } ctx.closePath(); ctx.fill();
  ctx.save(); ctx.clip(P); fn(); ctx.restore();
}
// ---------- S06: kuru dal ----------
function deadBranch(ctx, o) {
  const s = o.s || 1, t = o.t || 0, r = C.rnd((o.seed || 1) * 271 + 5), col = o.col || '#4F4850', lit = o.colLit || '#8D8480', sw = o.sway == null ? 1 : o.sway;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  const seg = (x, y, a, l, w, d) => {
    const k = Z.wob(t, 2.4 + d * 0.5, d * 1.7 + a) * 0.02 * sw * (5 - d), a1 = a + k, bend = (r() - 0.5) * 0.5, n = 5, L = [], Rr = [], M = []; let px = x, py = y;
    for (let i = 0; i <= n; i++) { const u = i / n, aa = a1 + bend * u, ww = lerp(w, w * 0.5, u) / 2; if (i) { px += Math.sin(aa) * l / n; py -= Math.cos(aa) * l / n; } L.push([px - Math.cos(aa) * ww, py - Math.sin(aa) * ww]); Rr.push([px + Math.cos(aa) * ww, py + Math.sin(aa) * ww]); M.push([px + Math.cos(aa) * ww * 0.1, py + Math.sin(aa) * ww * 0.1]); }
    const poly = (A, B, c) => { ctx.fillStyle = c; ctx.beginPath(); A.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); for (let i = n; i >= 0; i--) ctx.lineTo(B[i][0], B[i][1]); ctx.closePath(); ctx.fill(); };
    poly(L, Rr, col); poly(M, Rr, lit);
    if (d <= 0) return;
    const m = d > 2 ? 3 : 2; for (let i = 0; i < m; i++) { const j = Math.round(lerp(2, n, (i + 1) / m)), sg = i % 2 ? 1 : -1; const p = M[j]; seg(p[0], p[1], a1 + bend * j / n + (i === m - 1 ? (r() - 0.5) * 0.4 : sg * (0.45 + r() * 0.45)), l * (0.62 + r() * 0.2), w * (i === m - 1 ? 0.5 : 0.42), d - 1); }
  };
  seg(0, 0, o.ang || 0, o.h || 60, o.w || 9, o.depth || 3);
  ctx.restore();
}

module.exports = { haboob, lyingColumn, sunk, deadBranch, courtPot, restLeaf, block, column, ruinArch, drum, F, frondSpray, driftLeaves, sillPlant, pavers, archOff, worldOf, figureShadow, walkStop, walkTotal, mescid, windowPath, interiorWall, pigeon, courtDust, hz };
