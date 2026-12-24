// S06 (27.00–34.45) "Gaflet ve dalalet firakı içinde değil bir sene, belki bin sene, bir saniye hükmündedir."
// Soğuk, solgun mavi-gri sis; alacakaranlık. Kuma yarı gömülmüş eski bir kervan şehrinin yıkıntıları (kırık sütunlar, yıkık
// sivri kemer); önde, sisin içinde yolunu kaybetmiş küçük yolcu başı önünde ağır ağır sola yürür (gaflet: olan biteni fark etmez).
// Olaylar: 27.00 kesme · 29.40 bir sis kütlesi sağdan yuvarlanarak gelir, yolcuyu sarar ve dağılır (wind)
//          31.10 "bin sene": sağdan büyük bir kum fırtınası duvarı (haboob: öne devrilen, içi dönen kabarcıklar; lib_G2 haboob) yıkıntıların
//          üstünden süpürür; en uzun (son) sütun önce devrilir, sonra dalgada kaybolur (31.1–32.6) (sand). Duvarın opak gövdesinin
//          arkasında şehir yerini gömülü tepelere bırakır (yalnız birkaç başlık uçta görünür); arkası incelip çöken toza karışır.
// Kamera: baştan sona sakin ve sürekli sola kayar (~66 px/sn ≈ %6,1 gen/sn) + yavaş itme (z 1→1,34); hiç yukarı kalkmaz (y yalnız artar).
// Katmanlar (p): gök 0 · bulut 0.05 · uzak sırt 0.08 · uzak şehir silueti 0.15 · orta tepeler + sütun dizisi 0.32 ·
//   yakın yıkıntılar + kum 0.62 · sis kütlesi ve KUM DALGASI (ekran uzayı, yolcunun sırtının ardında) · ODAK sırt + yolcu 1.0 ·
//   ön yamaçlar 1.35 (H1 sağdan gölgeli, H2 soldan ışıklı; gömülü sütun, başlık, kırık taşlar) · köşe otları + kuru dallar 2.1
// Mana zemini: yolcunun yürüdüğü kumulun gölgeli yüzü (Z.face); altı çapraz iki yamaçla kesilir, şerit yok.
'use strict';
const C = require('../core');
const K = require('../kit');
const Z = require('../zemin');
const G = require('./lib_G2');
const F = G.F;

const T0 = 27.0, T1 = 34.45;
const EV = { fog: 29.40, wave: 31.10, waveEnd: 32.60 };
const L = 1;
const SKY = [[0, '#6E7B95'], [0.18, '#8F99AE'], [0.32, '#AFB5C4'], [0.43, '#C8C5CF'], [0.52, '#D6CED0']];
const HZ = '#CDD3DA', HZF = '#C7CDD6';
const WS = 0.58;
const RU = { lit: '#97A0AD', sh: '#7C8492', dk: '#69707E' };    // yakın yıkıntı taşı

// ---- kamera: yavaş sola kayma + hafif itme + çok hafif iniş ----
function camAt(lt) { return new C.Cam(692 - 66 * lt, 960 + 3.0 * lt, 1.0 + 0.045 * lt); }

// ---- geometri ----
const RIDGE = C.ridgeFn(700, 40, 21, { freq: 0.0032, waves: 3, bumps: [[300, 260, 30], [1100, 240, 36]] });
const MIDD = { base: 830, items: [{ x: -200, w: 300, h: 70, a: 1.4 }, { x: 260, w: 280, h: 60, a: 1.5 }, { x: 760, w: 320, h: 74, a: 1.5 }, { x: 1250, w: 300, h: 66 }] };
const MIDD2 = { base: 840, items: [{ x: -260, w: 340, h: 120, a: 1.4 }, { x: 330, w: 360, h: 140, a: 1.5, rs: 0.45 }, { x: 900, w: 340, h: 130, a: 1.5 }, { x: 1450, w: 360, h: 120 }] };
const PRE = 884;                                    // yakın yıkıntıların kum çizgisi (p=0.62)
const POSTD = { base: 905, items: [{ x: -560, w: 380, h: 170, a: 1.5 }, { x: -60, w: 400, h: 210, a: 1.6, rs: 0.45 }, { x: 520, w: 420, h: 190, a: 1.5 }, { x: 1080, w: 380, h: 220, a: 1.6, rs: 0.42 }, { x: 1600, w: 400, h: 180 }] };
const preProf = x => PRE - 14 * Math.exp(-(((x - 150) / 70) ** 2)) - 16 * Math.exp(-(((x - 640) / 140) ** 2)) - 12 * Math.exp(-(((x - 880) / 60) ** 2)) - 6 * Math.sin(x * 0.011);
// odak sırtı (p=1): yolcu sola, alçak bir zirveye doğru ağır ağır tırmanır; sırt sağa doğru kıvrılarak iner, ardında ışıklı rüzgâr yamacı açılır
const SUM = 40;
const crest = Z.spline([[-900, 1250], [-460, 1108], [-180, 1012], [SUM, 973], [260, 984], [500, 1014], [780, 1058], [1080, 1116], [1500, 1210]]);
const silh = x => crest(x) - 78 * C.ss((x - SUM) / 760) - 3 * C.clamp((x - SUM) / 200) * Math.sin(x * 0.014);
// ön yamaçlar (p=1.35, yRef 1400): başta sağdan yükselen gölgeli kumul kadrajda; kamera sola kaydıkça o çıkar, soldan ışıklı kumul girer
const H1 = Z.spline([[-900, 1800], [-300, 1772], [100, 1716], [420, 1612], [760, 1462], [1080, 1318], [1400, 1208], [1640, 1160], [2000, 1230]]);
const H2 = Z.spline([[-1500, 1330], [-1020, 1180], [-760, 1150], [-480, 1236], [-160, 1392], [140, 1536], [420, 1650], [760, 1750], [1300, 1850]]);

// yuvarlanan sis: dalgayla aynı dil, ama alçak, soluk ve yumuşak
const FOG_ROWS = [
  { dx: 60, h: 1.0, r: 122, sp: 0.78, v: 120, w: 0.7, lit: '#DEE2E6', mid: '#D2D7DD', sh: '#C6CCD4', dp: '#C2C8D1', un: 0.16 },
  { dx: 10, h: 0.68, r: 104, sp: 0.78, v: 140, w: 0.8, lit: '#E3E6E9', mid: '#D3D8DE', sh: '#C3CAD2', dp: '#C0C7CF', un: 0.22 },
  { dx: -50, h: 0.36, r: 80, sp: 0.82, v: 160, w: 1.0, lit: '#E6E8EA', mid: '#D6DADF', sh: '#C8CED5', dp: '#C8CED5', un: 0.26 },
];
// ---- kum dalgası (haboob): ekran uzayında; cephe 31.1'de sağ kenardan girer, 32.6'da soldan çıkar ----
const xfAt = t => t < EV.wave ? 1e5 : t < EV.waveEnd ? C.lerp(1165, -330, Math.pow(C.prog(t, EV.wave, EV.waveEnd - EV.wave), 1.06)) : -330 - 1010 * (t - EV.waveEnd) + 130 * (t - EV.waveEnd) ** 2;
const swapScr = t => xfAt(t) + 430;                // bu ekran çizgisinin arkasında (dalganın opak gövdesi içinde) şehir → gömülü tepeler
// son (en uzun) sütun: dalganın önündeki rüzgârla sola devrilir, sonra dalgada kaybolur
const LASTX = 150, LASTH = 420;
const lastRot = t => -1.48 * C.easeIn(C.prog(t, 31.27, 0.48));
const travX = lt => 490 - 40 * lt;

// p katmanında, dalga ayrım çizgisinin dünya x'i (ekranda aynı yer)
function swapX(cam, t, p) {
  const sx = swapScr(t); if (sx > 5e4) return 1e5;
  return (C.W / 2 + (cam.x - C.W / 2) * p) + (sx - C.W / 2) / (1 + (cam.z - 1) * p);
}
const clipL = (ctx, x) => { ctx.beginPath(); ctx.rect(-5000, -5000, x + 5000, 12000); ctx.clip(); };
const clipR = (ctx, x) => { ctx.beginPath(); ctx.rect(x, -5000, 12000, 12000); ctx.clip(); };

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  const dust = C.ss(C.prog(t, 32.3, 0.7)) * (1 - 0.72 * C.ss(C.prog(t, 33.0, 1.5)));
  // ---- gök ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -200, 1000));
  cam.layer(ctx, 0.05, () => K.skyLayer(ctx, 'fog', { t: lt, sky: false, drift: 7, cloudCol: '#C9C5D3', clouds: [[60, 300, 300, 15, 0.6], [180, 330, 150, 10, 0.5], [650, 230, 280, 14, 0.55], [740, 258, 120, 9, 0.45], [420, 470, 260, 10, 0.4]] }));
  cam.layer(ctx, 0.08, () => {
    C.fillProfileGrad(ctx, RIDGE, -1600, 2800, 1500, '#ACB2C2', '#CBD0D8', 640, 760);
    K.fog(ctx, { y: 690, h: 110, col: HZF, a: 0.85, t: lt, speed: 5, dir: -1, n: 5, seed: 4 });
  });
  // ---- uzak şehir silueti (p=0.15) → dalgadan sonra yok ----
  cam.layer(ctx, 0.15, () => {
    const sx = swapX(cam, t, 0.15);
    ctx.save(); clipL(ctx, sx);
    const c = '#B4B9C5';
    ctx.fillStyle = c;
    for (const [x, w, h] of [[-160, 150, 80], [520, 200, 64], [1180, 190, 76]]) ctx.fillRect(x, 772 - h, w, h + 200);
    for (const [x, h, b] of [[60, 150, 0], [96, 110, 1], [330, 170, 0], [372, 140, 1], [412, 160, 0], [760, 130, 1], [1100, 160, 0], [1142, 120, 1]]) G.column(ctx, { x, y: 772, h, w: 14, broken: b, seed: x, lit: '#B8BDC8', sh: '#B0B5C1' });
    for (const [x, w, h] of [[240, 70, 110], [650, 90, 130], [1010, 70, 100]]) { const P = new C.Path2D(); P.rect(x - w / 2 - 18, 772 - h - 34, w + 36, h + 240); K.archPath(x, 792, w, h, P); ctx.fill(P, 'evenodd'); }
    ctx.restore();
    K.fog(ctx, { y: 700, h: 120, col: HZ, a: 0.85, t: lt, speed: 6, dir: -1, n: 6, seed: 7 });
  });
  // ---- orta tepeler + sütun dizisi (p=0.32) → dalgadan sonra daha iri, boş tepeler ----
  cam.layer(ctx, 0.32, () => {
    const sx = swapX(cam, t, 0.32);
    ctx.save(); clipL(ctx, sx);
    for (const [x, h, b] of [[150, 220, 0], [235, 250, 0], [320, 180, 1], [405, 235, 0], [930, 150, 1], [1010, 210, 0]])
      G.column(ctx, { x, y: 840, h, w: 22, broken: b, seed: x, lit: '#A9AFBA', sh: '#9AA0AC' });
    ctx.fillStyle = '#9AA0AC'; ctx.fillRect(140, 840 - 266, 280, 14); ctx.fillStyle = '#A9AFBA'; ctx.fillRect(140, 840 - 266, 280, 5);
    K.dunes(ctx, Object.assign({ lit: '#B8B4B6', shade: '#A6A1A7', light: L, bottom: 1500, x0: -420, x1: 1520 }, MIDD));
    ctx.restore();
    if (sx < 5e4) { ctx.save(); clipR(ctx, sx);
      // gömülmüş şehrin uçları: tepelerin ardında yalnız başlıklar ve kırık uçlar görünür
      for (const [x, y, h, b, rot] of [[250, 740, 62, 0, 0.05], [330, 760, 46, 1, -0.04], [610, 770, 70, 0, -0.1], [680, 778, 44, 1, 0.06], [60, 790, 50, 0, 0.12]]) G.column(ctx, { x, y, h, w: 24, broken: b, seed: x, rot, lit: '#A9AAB2', sh: '#979AA6' });
      K.dunes(ctx, Object.assign({ lit: '#B7B1B1', shade: '#A39CA1', light: L, bottom: 1500, x0: -420, x1: 1520, t: lt, crest: { a: 0.45, len: 110, col: '#D8D3D1', n: 5, th: 2.6, rate: 0.45 }, wind: -1 }, MIDD2)); ctx.restore(); }
    K.fog(ctx, { y: 772, h: 110, col: HZ, a: 0.86, t: lt, speed: 8, dir: -1, n: 7, seed: 9 });
  });
  // ---- yıkıntıların arasından sürüklenen sis şeritleri (p=0.45): yatayda yapılı, farklı hızlarda; şehir sisin içinde ----
  cam.layer(ctx, 0.45, () => K.fog(ctx, { y: 790, h: 120, col: '#D3D8DE', a: 0.95, t: lt, speed: 30, dir: -1, n: 9, seed: 52, wa: 0.85, len: 560, x0: -1600, x1: 2800, base: false }));
  // ---- yakın yıkıntılar + kum + KUM DALGASI (p=0.62) ----
  cam.layer(ctx, 0.62, () => {
    const sx = swapX(cam, t, 0.62);
    ctx.save(); clipL(ctx, sx);
    G.column(ctx, Object.assign({ x: 1000, y: PRE + 10, h: 240, w: 34, broken: 1, seed: 3 }, RU));
    G.column(ctx, Object.assign({ x: 870, y: PRE + 10, h: 330, w: 36, broken: 0, seed: 5 }, RU));
    G.ruinArch(ctx, Object.assign({ x: 640, y: PRE + 10, w: 150, h: 250, pier: 54, wallTop: 345, breakL: 0.8, seed: 2, inner: '#AAB0BB' }, RU));
    G.column(ctx, Object.assign({ x: 432, y: PRE + 10, h: 290, w: 34, broken: 1, seed: 8 }, RU));
    G.column(ctx, Object.assign({ x: 270, y: PRE + 10, h: 160, w: 30, broken: 1, seed: 11 }, RU));
    G.column(ctx, Object.assign({ x: LASTX, y: PRE + 10, h: LASTH, w: 38, broken: 0, seed: 13, rot: lastRot(t) }, RU));
    G.drum(ctx, { x: 540, y: PRE + 4, w: 70, h: 30, rot: 0.06, lit: '#A2A6B0', sh: '#878C98', end: '#B3B7C0' });
    ctx.restore();
    if (sx < 5e4) {
      // dalganın arkasında: şehrin yerinde düz kum tepeleri
      ctx.save(); clipR(ctx, sx);
      G.column(ctx, { x: 262, y: 872, h: 150, w: 36, broken: 0, seed: 5, rot: -0.1, lit: '#A9A8AC', sh: '#86858F' });
      G.column(ctx, { x: 196, y: 872, h: 78, w: 34, broken: 1, seed: 8, rot: 0.08, lit: '#A9A8AC', sh: '#86858F' });
      K.dunes(ctx, Object.assign({ lit: '#B1A9A5', shade: '#8F8786', light: L, bottom: 1600, x0: -420, x1: 1520, t: lt, ripples: { n: 4, a: 0.3, speed: 0.4, amp: 3, col: '#9A9290' }, crest: { a: 0.72, len: 170, col: '#DAD4CF', n: 9, th: 3.6, rate: 0.6 }, wind: -1 }, POSTD));
      K.fog(ctx, { y: 790, h: 110, col: HZ, a: 0.7, t: lt, speed: 10, dir: -1, n: 7, seed: 41 });
      ctx.restore();
    }
    // yerdeki kum şeridi (yıkıntıların ve tepelerin dibini örter)
    const pre = new C.Path2D(); pre.moveTo(-1600, 1600); for (let x = -1600; x <= 2800; x += 8) pre.lineTo(x, x < sx ? preProf(x) : PRE + 4 - 6 * Math.sin(x * 0.006)); pre.lineTo(2800, 1600); pre.closePath();
    ctx.fillStyle = '#AEA6A2'; ctx.fill(pre);
    ctx.save(); ctx.clip(pre); K.rippleField(ctx, { x0: -800, x1: 2200, y0: PRE + 8, y1: PRE + 210, rows: 5, t: lt, speed: -5, col: '#968E8C', a: 0.4, thick: 2, amp: 3, len: 220, seed: 2, persp: 1 }); ctx.restore();
  });
  // ---- KUM DALGASI: yolcunun sırtının ardından, şehrin önünden geçer (tabanı sırtın arkasında kalır; altı hiç kesik görünmez) ----
  const xf = xfAt(t);
  if (xf < 5e4 && xf > -1480) {
    const by = cam.toScreen(0, 1010, 0.9)[1];
    if (xf > -700) { // yaklaşan duvarın yere düşen gölgesi
      const ga = ctx.createLinearGradient(xf - 520, 0, xf + 40, 0); ga.addColorStop(0, 'rgba(82,74,84,0)'); ga.addColorStop(1, 'rgba(82,74,84,0.42)');
      const yy = cam.toScreen(0, PRE - 6, 0.62)[1]; ctx.fillStyle = ga; ctx.fillRect(Math.max(0, xf - 520), yy, 1200, 400);
    }
    G.haboob(ctx, { xf, base: by + 26, H: 800, t: lt });
    // cephenin önünde, yerde koşan kum
    K.sandVeil(ctx, { y: by - 40, x0: xf - 520, x1: xf + 160, t: lt, k: 1, wind: -1, n: 30, h: 120, col: '#DDD3C9', a: 0.8, speed: 760, seed: 21, lenK: 1.7, thK: 2.2 });
  }
  // ---- dalganın ardında çöken toz ----
  if (dust > 0.002) cam.layer(ctx, 0.66, () => {
    ctx.save(); ctx.globalAlpha = dust;
    K.fog(ctx, { y: 610, h: 330, col: '#C6BEBA', a: 0.62, t: lt, speed: 60, dir: -1, n: 11, seed: 31, wa: 0.75, len: 760, x0: -1600, x1: 2800 });
    ctx.restore();
  });
  // fırtınadan sonra havada asılı kalan yüksek toz şeritleri (gök boş kalmaz; yavaşça sola akar)
  const hang = C.ss(C.prog(t, 32.5, 0.9));
  if (hang > 0.002) cam.layer(ctx, 0.2, () => {
    K.fog(ctx, { y: 470, h: 190, col: '#BFB3AE', a: 0.7 * hang, t: lt, speed: 26, dir: -1, n: 8, seed: 71, wa: 0.95, len: 620, x0: -1200, x1: 2200, base: false });
    K.fog(ctx, { y: 610, h: 130, col: '#B8ADAA', a: 0.7 * hang, t: lt, speed: 36, dir: -1, n: 8, seed: 77, wa: 0.95, len: 560, x0: -1200, x1: 2200, base: false });
  });
  // ---- yuvarlanan sis kütlesi (29.4): sağdan yuvarlanarak gelir, yolcuyu sarar, sola akıp dağılır ----
  const fk = C.ss(C.prog(t, EV.fog, 0.3)) * (1 - C.ss(C.prog(t, 30.35, 0.75)));              // önündeki ince tülün yoğunluğu
  const ff = C.lerp(1130, -260, 1 - Math.pow(1 - C.prog(t, EV.fog, 1.5), 1.45)) - 240 * C.prog(t, 30.5, 1.0);
  // opak, alçak bir sis yığını: saydamlaşarak değil, çökerek ve sola akarak biter
  const sink = 1 - C.ss(C.prog(t, 30.15, 1.17));   // sonda yavaşlayarak yere yayılır (birden yok olmaz)
  if (t >= EV.fog && sink > 0.01) G.haboob(ctx, { xf: ff, base: cam.toScreen(0, 1016, 0.9)[1] + 30, H: 290 * sink, t: lt * 0.8, scale: 0.46, sx: 1.5, tailK: 1.7, rows: FOG_ROWS, hazeCol: '#C9D0D8', hazeA: 0.5, ground: '#CBD1D8', fadeBase: 70 });
  // ---- ODAK: sırt + yolcu ----
  cam.layer(ctx, 1.0, () => {
    const x0 = -500, x1 = 1600;
    const top = Z.body(silh, x0, x1, 1700); ctx.fillStyle = '#B9AFA7'; ctx.fill(top);
    ctx.save(); ctx.clip(top); ctx.strokeStyle = 'rgba(146,136,132,0.5)'; ctx.lineWidth = 2;
    for (let k = 1; k <= 4; k++) { ctx.beginPath(); for (let x = SUM + 60; x <= x1; x += 10) { const f = k / 5, y = silh(x) + (crest(x) - silh(x)) * f + Math.sin(x * 0.03 + lt * 0.8 + k) * 1.8 * f; if (x === SUM + 60) ctx.moveTo(x, y); else ctx.lineTo(x, y); } ctx.stroke(); }
    ctx.restore();
    for (const [x, w, h] of [[760, 30, 18], [1010, 40, 24], [-280, 30, 18]]) G.block(ctx, { x, y: silh(x) + 8, w, h, light: L, lit: '#C6BDB6', mid: '#9C9493', sh: '#7A7275', sand: '#B9AFA7' });
    // gölgeli yüz (yazının zemini): üstte serin leylak, altta kumdan yansıyan ılık ton; içinde zirveden kıvrılıp inen ikinci sırt
    Z.face(ctx, { prof: crest, x0, x1, bottom: 2100, yTop: 975, yMid: 1200, yBot: 1560, c0: '#6B6473', c1: '#5A5361', c2: '#776C6C', t: lt,
      rim: { col: '#D2C8C0', w: 4, ph: 1.1 },
      inside: q => {
        q.fillStyle = C.rgba('#484251', 0.34); q.beginPath(); q.moveTo(SUM - 4, 960); q.bezierCurveTo(SUM + 40, 1060, SUM + 260, 1120, SUM + 290, 1240); q.bezierCurveTo(SUM + 330, 1370, SUM + 520, 1430, SUM + 620, 1700); q.lineTo(-900, 1700); q.lineTo(-900, 900); q.closePath(); q.fill();
        Z.slopeRipples(q, { prof: crest, x0: -400, x1: 1500, d0: 52, d1: 560, rows: 8, flat: 0.45, flatY: 1010, t: lt, speed: -7, col: '#3F3948', a: 0.3, thick: 3.4, amp: 5, len: 400, seed: 6, persp: 1.15 });
      } });
    // sırtı yalayan ince kum akıntıları (rüzgâr sağdan; yazı kutusunun üstünde kalır)
    K.sandVeil(ctx, { prof: x => crest(x) - 6, x0: -500, x1: 1700, t: lt, k: 0.85, wind: -1, n: 26, h: 36, col: '#DCD4CD', a: 0.42, speed: 260, seed: 15, thK: 1.4, lenK: 1.4 });
    K.sandVeil(ctx, { prof: x => silh(x) - 2, x0: -500, x1: 1700, t: lt + 1.7, k: 0.8, wind: -1, n: 26, h: 34, col: '#E6DFD9', a: 0.5, speed: 240, seed: 25, thK: 1.4, lenK: 1.4 });
    const tx = travX(lt);
    ctx.fillStyle = 'rgba(70,62,72,0.6)';
    for (let x = tx + 12; x < tx + 300; x += 9.5) { const k = Math.round((x - tx) / 9.5); ctx.beginPath(); ctx.ellipse(x, crest(x) - 1 + (k % 2) * 1.3, 2.6, 1.0, 0, 0, 6.283); ctx.fill(); }
    const slope = (crest(tx + 8) - crest(tx - 8)) / 16;
    F.standing(ctx, { x: tx, y: crest(tx) + 1.2, s: WS, dir: -1, light: L, walk: F.walkPhase(490 - tx, WS), staff: true, lean: -slope * 0.3, headTilt: 0.16, breathe: lt, haze: [HZ, 0.16] });
  });
  // ---- ön sis tülü (sis kütlesiyle birlikte yolcuyu sarar) ----
  cam.layer(ctx, 1.08, () => K.fog(ctx, { y: 900, h: 110, col: HZ, a: 0.14 + 0.6 * fk, t: lt, speed: 14, dir: -1, n: 7, seed: 17, wa: 0.7, len: 420, x0: -1600, x1: 2800, base: false }));
  // ---- dalga geçerken yolcunun önünden de savrulan toz (yolcu tozun içinde solar, yürümeyi sürdürür) ----
  const wv = C.ss(C.prog(t, 31.75, 0.45)) * (1 - C.ss(C.prog(t, 32.75, 1.1)));
  if (wv > 0.002) {
    const y1 = cam.toScreen(0, 978, 1)[1];
    K.fog(ctx, { y: y1 - 190, h: 190, col: '#BDB1A7', a: 0.6 * wv, t: lt, speed: 420, dir: -1, n: 9, seed: 5, wa: 0.8, len: 620, x0: -700, x1: 1800, hold: 0, out: 55 });
    K.sandVeil(ctx, { y: y1 - 6, x0: -300, x1: 1400, t: lt, k: wv, wind: -1, n: 40, h: 230, col: '#E4DAD0', a: 0.62, speed: 820, seed: 61, thK: 2.2, lenK: 2.0 });
  }
  // ---- ön yamaçlar: iki kumul çapraz kesişir; şehrin taşları kuma yarı gömülü ----
  const yS = 1300 - 70 * C.camEase((lt - 3.5) / 3.2), gust = 0.75 + 0.35 * C.ss(C.prog(t, EV.wave + 0.2, 0.5)) * (1 - C.ss(C.prog(t, 32.9, 0.9)));
  Z.haze(ctx, { y: yS + 90, h: 460, col: '#9C908E', a: 0.3, t: lt, x0: -100, x1: 1180 });
  Z.near(ctx, cam, 1.35, 1400, yS, q => {
    const a = q.toW(-60), b = q.toW(1140);
    Z.hump(ctx, { prof: H1, peak: 1640, light: L, x0: a, x1: b, lit: '#BDB2A9', shade: '#8D8382', shade2: '#75696E', rs: 160, t: lt, gh: 620,
      shRipples: { d0: 34, d1: 560, rows: 10, flat: 0.4, flatY: 1640, speed: -9, col: '#5F5560', a: 0.45, thick: 5.5, amp: 7, len: 360, seed: 23, persp: 1.3, x0: a - 100, x1: b + 100 },
      rim: { col: '#DDD4CB', w: 7, ph: 0.6, x0: a, x1: b } });
    { const b0 = x => H1(965) + 92 - (x - 965) * 0.42; G.sunk(ctx, { x: 965, y: H1(965) + 80, w: 92, bury: b0 }, () => G.column(ctx, { x: 1000, y: H1(965) + 128, h: 104, w: 80, broken: 0, seed: 5, rot: -0.62, lit: '#BDB4AE', sh: '#7C737B' })); }
    G.sunk(ctx, { x: 690, y: H1(690) + 96, w: 63, bury: x => H1(690) + 96 - 9 + (x - 690) * -0.38 }, () => G.block(ctx, { x: 690, y: H1(690) + 96, w: 84, h: 52, rot: -0.3, light: L, lit: '#C0B7B0', mid: '#968D8D', sh: '#655D67' }));
    G.sunk(ctx, { x: 1210, y: H1(1210) + 120, w: 48, bury: x => H1(1210) + 120 - 7 + (x - 1210) * -0.45 }, () => G.block(ctx, { x: 1210, y: H1(1210) + 120, w: 64, h: 42, rot: -0.36, light: L, lit: '#C0B7B0', mid: '#968D8D', sh: '#655D67' }));
    Z.tuft(ctx, { x: 830, y: H1(830) + 12, s: 1.15, t: lt, light: L, seed: 5, n: 9, h: 62, col: '#6A6350', colLit: '#B5AB85', sway: 1.7 });
    Z.tuft(ctx, { x: 560, y: H1(560) + 60, s: 1.0, t: lt + 0.7, light: L, seed: 8, n: 8, h: 58, col: '#6A6350', colLit: '#B5AB85', sway: 1.7 });
    K.sandVeil(ctx, { prof: x => H1(x) + 6, x0: a, x1: b, t: lt + 1, k: gust, wind: -1, n: 34, h: 60, col: '#E2D9D1', a: 0.5, speed: 280, seed: 31, thK: 1.6, lenK: 1.4 });
    Z.hump(ctx, { prof: H2, peak: -760, light: L, x0: a, x1: b, lit: '#BEB3A9', lit2: '#A3978F', shade: '#7F7577', rs: 170, t: lt, gh: 640,
      ripples: { d0: 28, d1: 620, rows: 12, flat: 0.5, flatY: 1640, speed: -10, col: '#847A78', a: 0.55, colLit: '#DDD3C9', aLit: 0.6, thick: 6, amp: 7, len: 350, seed: 9, persp: 1.35, x0: a - 100, x1: b + 100 },
      rim: { col: '#E8DFD6', w: 5, ph: 1.2, x0: Math.max(a, -740), x1: b } });
    G.lyingColumn(ctx, { x: 300, y: H2(300) + 74, len: 330, r: 52, rot: 0.2, seed: 3, bury: x => H2(300) + 96 + (x - 300) * 0.34, lit: '#CFC5BB', sh: '#857B80', end: '#D9CFC5' });
    { const b0 = x => H2(-210) + 118 + (x + 210) * 0.44; G.sunk(ctx, { x: -210, y: H2(-210) + 90, w: 100, bury: b0 }, () => G.column(ctx, { x: -250, y: H2(-210) + 158, h: 122, w: 88, broken: 0, seed: 5, rot: 0.55, lit: '#CDC3BA', sh: '#877E84' })); }
    G.sunk(ctx, { x: 30, y: H2(30) + 150, w: 69, bury: x => H2(30) + 150 - 9 + (x - 30) * 0.38 }, () => G.block(ctx, { x: 30, y: H2(30) + 150, w: 92, h: 54, rot: 0.3, light: L, lit: '#D0C6BD', mid: '#A2988F', sh: '#776F74' }));
    G.sunk(ctx, { x: 560, y: H2(560) + 44, w: 43, bury: x => H2(560) + 44 - 6 + (x - 560) * 0.25 }, () => G.block(ctx, { x: 560, y: H2(560) + 44, w: 58, h: 38, rot: 0.2, light: L, lit: '#D0C6BD', mid: '#A2988F', sh: '#776F74' }));
    for (const [x, d, sc, sd] of [[-330, 60, 1.2, 31], [-60, 34, 1.15, 33], [150, 190, 1.3, 35], [520, 150, 1.15, 37], [700, 60, 1.0, 39]]) Z.tuft(ctx, { x, y: H2(x) + d, s: sc, t: lt + sd * 0.21, light: L, seed: sd, n: 9, h: 62, col: '#77705A', colLit: '#C2B78F', sway: 1.8 });
    Z.pebbles(ctx, { x: 640, y: H2(640) + 96, s: 1.1, light: L, seed: 4, col: '#BDB3AB', colSh: '#7C7378' });
    Z.pebbles(ctx, { x: -420, y: H2(-420) + 150, s: 1.2, light: L, seed: 8, col: '#BDB3AB', colSh: '#7C7378' });
    K.sandVeil(ctx, { prof: x => H2(x) + 6, x0: a, x1: b, t: lt, k: gust, wind: -1, n: 28, h: 66, col: '#EDE5DD', a: 0.6, speed: 300, seed: 7, thK: 1.6, lenK: 1.5 });
    K.sandVeil(ctx, { prof: x => H2(x) + 190, x0: a, x1: b, t: lt + 0.9, k: gust, wind: -1, n: 26, h: 120, col: '#E6DDD4', a: 0.5, speed: 360, seed: 19, thK: 2.0, lenK: 1.8 });
    K.grains(ctx, { prof: x => H2(x) + 40, x0: a, x1: b, t: lt, n: 44, wind: -1, speed: 140, col: '#EDE5DC', a: 0.6, hop: 8, size: 1.3, seed: 3 });
  });
  Z.near(ctx, cam, 2.1, 1920, 1920, q => {
    const dry = { col: '#5B5448', colLit: '#A89E80' };
    G.deadBranch(ctx, { x: 1215, y: 1950, s: 2.0, t: lt, seed: 4, ang: -0.34, h: 62, w: 10, col: '#4A434D', colLit: '#8F8683', sway: 1.4 });
    G.deadBranch(ctx, { x: -330, y: 1955, s: 2.1, t: lt, seed: 9, ang: 0.3, h: 64, w: 10, col: '#4A434D', colLit: '#8F8683', sway: 1.4 });
    for (const [x, y, sc, n, sd] of [[1310, 1955, 2.9, 14, 14], [395, 1960, 2.5, 13, 11], [-60, 1965, 2.2, 11, 17], [-440, 1955, 2.8, 14, 19]])
      Z.tuft(ctx, Object.assign({ x, y, s: sc, t: lt + sd * 0.37, light: L, seed: sd, n, h: 108, spread: 74, sway: 1.7, shadow: false }, dry));
  });
}

module.exports = {
  draw, camAt,
  _geo: { crest, silh, H1, H2 },
  events: [
    { t: 27.00, k: 'cut' },
    { t: 29.40, k: 'fogroll', sfx: 'wind' },
    { t: 31.10, k: 'sandwave', sfx: 'sand' },
  ],
};
