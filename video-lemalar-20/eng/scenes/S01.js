// S01 (0.00–5.95) "Meşhur böyle bir söz var ki: [sinetü'l-firâk…]"
// Altın öğleden sonra: ışıklı pusun içinde uzaklaşan kum tepeleri; yolcu asasıyla bir sırt boyunca sağa (ileriye) yürür.
// Olaylar: 0.00 açılış · 1.00 kuş çifti girer (wing; 0.80'den +0.2 kaydırıldı: kesmeyle arası ≥1 sn olsun)
//          2.20 sırttan kum tülü savrulur (sand) · 3.60 kamera yolculuğu: yolcuya itme 3.6–5.6 (whoosh)
// Katmanlar (p): gök 0 · güneş 0.03 · bulut 0.06 · uzak lila sırt 0.1 · gül tepeler 0.17 · şeftali tepeler + uzak vaha 0.28 ·
//                orta tepeler 0.5 (tepe tülü) · ODAK barkanı 1.0 (yolcu) · loş pus 1.1 · yakın gölge yüzü 1.2 (MANA BANDI) ·
//                ışıklı ön zemin 1.45 (dalgacık, ot, taş, akan kum) · seyrek iri ot kümeleri 2.0
// Mana bandı (y 1075–1345): yakın gölge yüzü (serin mor-kahve #6E4749→#80544F), sakin; yüzün tepe çizgisi ≤1075, ön zemin ≥1345
//   bütün sahne boyunca (her 0,25 sn sayısal denetlendi: STYLE_NOTES §3). Kamera: yanal kayma + itme + hafif iniş; asla yukarı değil.
'use strict';
const C = require('../core');
const F = require('../figure');
const K = require('../kit');
const Z = require('../zemin');

const T = { birds: 1.0, gust: 2.2, travel: 3.6 };
const SKY = [[0, '#83B5DB'], [0.17, '#A6CAE4'], [0.3, '#D3DDE6'], [0.4, '#F4E9DA'], [0.5, '#F9E2C4']];
const HZ = '#F6E3CA', HZF = '#EEE4E2';   // sıcak pus, uzak serin-sıcak pus
const L = 1;                              // ışık sağdan (güneş sağ üstte)

// ---- sabit geometri ----
const R1 = C.ridgeFn(655, 70, 3, { freq: 0.0034, waves: 3, bumps: [[140, 170, 62], [620, 230, 40], [1010, 200, 70]] });
const R2 = { base: 742, items: [{ x: -120, w: 260, h: 92, a: 1.5 }, { x: 330, w: 300, h: 118, a: 1.6 }, { x: 820, w: 260, h: 96, a: 1.4 }, { x: 1260, w: 300, h: 110, a: 1.5 }] };
const R3 = { base: 806, items: [{ x: 60, w: 220, h: 92, a: 1.6 }, { x: 520, w: 260, h: 108, a: 1.7, rs: 0.45 }, { x: 990, w: 230, h: 100, a: 1.5 }, { x: 1400, w: 260, h: 96 }] };
const R4 = { base: 905, items: [{ x: -60, w: 230, h: 120, a: 1.7 }, { x: 330, w: 210, h: 100, a: 1.6, rs: 0.5 }, { x: 760, w: 260, h: 150, a: 1.8, rs: 0.42 }, { x: 1230, w: 240, h: 130, a: 1.6 }] };
// odak sırtı: keskin tepe çizgisi; arkasındaki ışıklı yamaç yer yer tepe çizgisinin üstünde ince şerit olarak görünür
const ss3 = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
// odak sırtı (barkan): zirve yolcunun önünde (x≈500); sağa doğru keskin sırt izleyiciye doğru iner,
// arkasındaki ışıklı rüzgâr yamacı sırtın üstünde genişleyen bir kama olarak görünür (yolcuya götüren çapraz çizgi).
const SUM = 500;
const crest = x => (x < SUM ? 868 + 24 * (1 - Math.exp(-(((x - SUM) / 330) ** 2))) : 868 + 168 * ss3((x - SUM) / 640) + Math.max(0, x - 1140) * 0.04) + 3 * Math.sin(x * 0.021 + 0.5);
const silh = x => (x < SUM ? crest(x) - Math.max(0, 6 * Math.sin(x * 0.0125 + 1.0) + 1.5) : 868 + 58 * ss3((x - SUM) / 760) - 1.5 + 3 * Math.sin(x * 0.021 + 0.5) - 6 * Math.exp(-(((x - SUM) / 40) ** 2)));
const rimH = x => crest(x) - silh(x);
const n1 = x => 1062 - 22 * Math.exp(-(((x - 120) / 300) ** 2)) - 14 * Math.exp(-(((x - 960) / 260) ** 2)) - 5 * Math.sin(x * 0.011 + 2.0);
const n1rim = x => Math.max(0, 5 * Math.sin(x * 0.009 + 0.6) + 1.5);

const fg = x => 1358 + 24 * (1 - Math.exp(-(((x - 760) / 420) ** 2))) + 8 * Math.sin(x * 0.008 + 0.3) + 3 * Math.sin(x * 0.023);

const H1 = Z.spline([[-900, 1290], [-430, 1168], [-120, 1270], [60, 1376], [240, 1462], [480, 1556], [820, 1648], [1300, 1730], [1900, 1790]]);
const H2 = Z.spline([[150, 2040], [560, 1800], [860, 1640], [1150, 1520], [1560, 1428], [1900, 1500], [2500, 1660]]);

const WALK0 = 268, WALKV = 50, WS = 0.62;
const walkerX = lt => WALK0 + WALKV * lt;

// Kamera: 0–3.6 yolcuyla aynı yönde sürekli yanal kayma (≈4,8 %gen/sn; gerçek paralaks) + hafif itme;
// 3.6–5.6 yolculuk: yolcuya itme (z 1.08→1.5; yolcu ekranda sol üçte birde, önü açık). Kamera hiç yukarı kalkmaz.
function camAt(lt) {
  const pre = Math.min(lt, T.travel);
  const z0 = 1.0 + 0.045 * pre, x0 = 420 + 66 * pre, y0 = 960 + 10 * pre;
  const tr = C.camEase((lt - T.travel) / 2.0);
  const zt = 1.4 + 0.02 * Math.max(0, lt - 5.6);
  const wx = walkerX(lt), wy = crest(wx);
  const xt = wx + (540 - 330) / zt, yt = wy + (960 - 770) / zt;
  return new C.Cam(C.lerp(x0, xt, tr), Math.max(y0, C.lerp(y0, yt, tr)), C.lerp(z0, zt, tr));
}

function draw(ctx, t, lt) {
  const cam = camAt(lt);

  // ---- gök ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -260, 1000));
  cam.layer(ctx, 0.03, () => { C.sunDisc(ctx, 806, 418, 150, 'rgba(0,0,0,0)', '#FFF2D6', 3.2, 0.45); C.sunDisc(ctx, 806, 418, 44, '#FFF9EC', '#FCE0B0', 4.6, 0.7); });
  cam.layer(ctx, 0.06, () => {
    K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 7, cloudCol: '#FBF5EC', clouds: [[70, 318, 300, 20, 0.9], [150, 352, 170, 13, 0.75], [612, 238, 250, 18, 0.85], [720, 268, 120, 10, 0.6], [470, 560, 330, 13, 0.55], [-40, 470, 210, 11, 0.5]] });
  });

  // ---- uzak sırtlar (hava perspektifi: soluk, pusa açılan) ----
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, R1, -1600, 2700, 1300, '#C6C2DB', '#E9E1E4', 560, 720);
    K.fog(ctx, { y: 636, h: 120, col: HZF, a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 2 });
  });
  cam.layer(ctx, 0.17, () => {
    K.dunes(ctx, Object.assign({ lit: '#E6CAC2', shade: '#D4B3B1', light: L, bottom: 1400, x0: -1600, x1: 2700 }, R2));
    K.fog(ctx, { y: 700, h: 110, col: HZ, a: 0.82, t: lt, speed: 6, dir: -1, n: 6, seed: 5 });
  });
  cam.layer(ctx, 0.28, () => {
    K.dunes(ctx, Object.assign({ lit: '#EFCDA5', shade: '#DDAF90', light: L, bottom: 1500, x0: -1600, x1: 2700, t: lt, crest: { a: 0.4, len: 90, col: '#FBEBD8', n: 4, th: 2.4, rate: 0.4 }, wind: -1 }, R3));
    // ufukta uzak vaha: pusun içinde soluk hurma siluetleri (yolculuğun gideceği yer)
    const pc = '#D9BDA4';
    [[912, 0.2, 1], [944, 0.25, 2], [975, 0.17, 3], [1003, 0.22, 4], [1040, 0.15, 5]].forEach(([x, s, sd]) =>
      K.palm(ctx, { x, y: R3.base - 64 + (x - 912) * 0.05, s, h: 250, t: lt, flat: true, col: pc, seed: sd, sway: 0.6, lean: 0.06 * (sd % 2 ? 1 : -1) }));
    K.fog(ctx, { y: 752, h: 104, col: HZ, a: 0.86, t: lt, speed: 8, dir: -1, n: 7, seed: 8 });
  });
  cam.layer(ctx, 0.5, () => {
    K.dunes(ctx, Object.assign({ lit: '#EFBC88', shade: '#D19069', light: L, bottom: 1600, x0: -1600, x1: 2700, t: lt, ripples: { n: 4, a: 0.32, speed: 0.4, amp: 3 }, crest: { a: 0.5, len: 120, col: '#FCEAD2', n: 5, th: 3, rate: 0.5 }, wind: -1 }, R4));
    K.fog(ctx, { y: 830, h: 96, col: HZ, a: 0.8, t: lt, speed: 12, dir: -1, n: 8, seed: 11, wa: 0.7 });
  });
  // kuş çifti: sağdan girer, sola süzülür (1.0 – )
  cam.layer(ctx, 0.36, () => {
    const b = lt - T.birds; if (b <= 0) return;
    for (let i = 0; i < 2; i++) {
      const x = 1068 - b * 80 + i * 40, y = 300 + b * 6 + i * 18 + Math.sin(b * 1.4 + i * 1.3) * 5;
      C.bird(ctx, x, y, 12.5 - i * 1.5, lt * 0.95 + i * 0.21, '#6E6676', i * 1.9);
    }
  });

  // ---- ODAK SIRTI (p=1): yolcu, gölgedeki yüz mana bandını taşır ----
  cam.layer(ctx, 1.0, () => {
    const x0 = -900, x1 = 2200, bot = 2300;
    // arkadaki ışıklı rüzgâr yamacı (sırtın üstünde; sağda genişleyen kama)
    const top = new C.Path2D(); top.moveTo(x0, bot); for (let x = x0; x <= x1; x += 5) top.lineTo(x, silh(x)); top.lineTo(x1, bot); top.closePath();
    ctx.fillStyle = '#EFB781'; ctx.fill(top);
    ctx.save(); ctx.clip(top);
    ctx.strokeStyle = C.rgba('#D69564', 0.5); ctx.lineWidth = 2.4; ctx.lineCap = 'round';
    for (let k = 1; k <= 5; k++) { // kama boyunca sırta paralel dalgacıklar (yavaş kayar)
      ctx.beginPath(); for (let x = SUM + 40; x <= 1500; x += 8) { const f = k / 6; const y = silh(x) + (crest(x) - silh(x)) * f + Math.sin(x * 0.03 + lt * 0.9 + k * 1.7) * 2.2 * f; if (x === SUM + 40) ctx.moveTo(x, y); else ctx.lineTo(x, y); } ctx.stroke();
    }
    ctx.restore();
    // gölge yüzü (izleyiciye bakan kayma yüzü)
    const face = new C.Path2D(); face.moveTo(x0, bot); for (let x = x0; x <= x1; x += 5) face.lineTo(x, crest(x)); face.lineTo(x1, bot); face.closePath();
    const g = ctx.createLinearGradient(0, 870, 0, 1500); g.addColorStop(0, '#8D626C'); g.addColorStop(0.34, '#835457'); g.addColorStop(0.72, '#91605A'); g.addColorStop(1, '#AD7560');
    ctx.fillStyle = g; ctx.fill(face);
    ctx.save(); ctx.clip(face);
    // yüzün içinde ikinci bir sırt: zirveden sağa kıvrılarak inen yumuşak kıvrım (iki yakın ton)
    ctx.fillStyle = C.rgba('#6E4450', 0.34); ctx.beginPath(); ctx.moveTo(SUM + 6, 860); ctx.bezierCurveTo(560, 950, 760, 1010, 800, 1130); ctx.bezierCurveTo(840, 1250, 1000, 1330, 1120, 1560); ctx.lineTo(1120, 2300); ctx.lineTo(-900, 2300); ctx.lineTo(-900, 860); ctx.closePath(); ctx.fill();
    Z.slopeRipples(ctx, { prof: crest, x0: -500, x1: 1700, d0: 60, d1: 640, rows: 9, flat: 0.5, flatY: 930, t: lt, speed: -6, col: '#5E3A44', a: 0.24, thick: 3.4, amp: 5, len: 420, seed: 2, persp: 1.15 });
    ctx.restore();
    // tepe çizgisinde savrulan ince kum (rüzgâr sağdan)
    for (const [cx, k] of [[SUM + 10, 0.8], [120, 0.5]]) {
      for (let j = 0; j < 3; j++) {
        const ph = ((lt * (0.42 + 0.11 * j) + C.hash(cx + j)) % 1);
        const a = 0.42 * k * Math.sin(Math.PI * ph); const len = 90 * (0.4 + ph);
        // sırt eğrisine oturur; iki ucu da sıfır kalınlığa iner (küt kenar yok)
        const N = 14, th = 4.4 + j * 1.5, up = j * 1.7, f = i => Math.pow(Math.sin(Math.PI * i / N), 1.3) * (1.25 - 0.5 * i / N);
        ctx.fillStyle = C.rgba('#FBE3C4', a); ctx.beginPath();
        for (let i = 0; i <= N; i++) { const q = cx - len * i / N; ctx.lineTo(q, crest(q) + 0.6 - (up + th) * f(i)); }
        for (let i = N; i >= 0; i--) { const q = cx - len * i / N; ctx.lineTo(q, crest(q) + 0.6 - up * f(i)); }
        ctx.closePath(); ctx.fill();
      }
    }
    // ayak izleri (yolcunun ardında)
    const wx = walkerX(lt);
    ctx.fillStyle = C.rgba('#A86A4C', 0.55);
    for (let x = WALK0 - 160; x < wx - 10; x += 11.3) { const k = Math.round((x - WALK0) / 11.3); ctx.beginPath(); ctx.ellipse(x, crest(x) - 1.5 + (k % 2) * 1.6, 3.4, 1.3, 0, 0, 6.283); ctx.fill(); }
    // savrulan kum tülü (olay 2.2): yolcunun sağındaki sırttan kopar, sola doğru üstünden geçer
    const gk = C.prog(lt, T.gust, 1.8);
    if (gk > 0 && gk < 1) {
      const env = Math.sin(Math.PI * Math.min(1, gk * 1.25)) * (gk < 0.8 ? 1 : (1 - gk) / 0.2);
      K.sandVeil(ctx, { prof: x => silh(x), x0: wx - 420, x1: 1300, t: lt, k: env, wind: -1, n: 46, h: 130, col: '#FCEBD3', a: 0.8, speed: 340, seed: 4, lenK: 1.5, thK: 2.2 });
    }
    // yolcu
    const wy = crest(wx);
    const slope = (crest(wx + 8) - crest(wx - 8)) / 16;
    F.standing(ctx, { x: wx, y: wy + 1.5, s: WS, dir: 1, light: L, walk: F.walkPhase(wx - WALK0, WS), staff: true, lean: slope * 0.35, haze: [HZ, 0.05] });
  });

  // ---- ön yamaçlar: birbirini örten iki kumul, çapraz sırtlar (yatay şerit yok); aralarında alçak toz pusu ----
  const yS = 1400 - 130 * C.camEase((lt - T.travel) / 2.0);   // yolculukta kamera alçalır: ön yamaçlar hafifçe yükselir
  Z.haze(ctx, { y: yS + 60, h: 460, col: '#D79B7C', a: 0.3, t: lt, x0: -200, x1: 1300 });
  Z.near(ctx, cam, 1.35, 1400, yS, q => {
    Z.hump(ctx, { prof: H1, peak: -430, light: L, lit: '#EDB27E', lit2: '#E09E6A', shade: '#B9775A', rs: 150, t: lt,
      ripples: { d0: 26, d1: 640, rows: 13, flat: 0.55, flatY: 1560, speed: -9, col: '#B9744B', a: 0.55, colLit: '#FFE0B4', aLit: 0.55, thick: 6, amp: 7, len: 360, seed: 9, persp: 1.35, x0: -500, x1: 2000 },
      rim: { col: '#FFE3BC', w: 5, ph: 1.2, x0: -420, x1: 1500 } });
    Z.tuft(ctx, { x: 92, y: H1(92) + 10, s: 1.25, t: lt, light: L, seed: 3, n: 10, h: 64, col: '#8E8446', colLit: '#D9C67C' });
    Z.pebbles(ctx, { x: 330, y: H1(330) + 70, s: 1.25, light: L, seed: 4 });
    Z.tuft(ctx, { x: 620, y: H1(620) + 26, s: 1.0, t: lt + 0.7, light: L, seed: 6, n: 8, h: 58, col: '#8E8446', colLit: '#D9C67C' });
    Z.pebbles(ctx, { x: 860, y: H1(860) + 60, s: 0.9, light: L, seed: 8, n: 3 });
    // sırttan savrulan kum: koyu yüzün önünde ışıklı ince tüller (rüzgâr sağdan)
    K.sandVeil(ctx, { prof: x => H1(x) + 4, x0: -300, x1: 1900, t: lt + 1, k: 0.9, wind: -1, n: 40, h: 74, col: '#FFDDB0', a: 0.62, speed: 260, seed: 31, thK: 1.7, lenK: 1.3 });
    for (const [x, d, s, sd] of [[-70, 120, 1.0, 31], [190, 210, 1.5, 33], [455, 150, 1.2, 35], [760, 130, 1.35, 37], [1010, 60, 1.1, 39]]) Z.tuft(ctx, { x, y: H1(x) + d, s, t: lt + sd * 0.21, light: L, seed: sd, n: 9, h: 62, col: '#8A7A42', colLit: '#DCC57A', sway: 1.4 });
    K.sandVeil(ctx, { prof: x => H1(x) + 60, x0: -300, x1: 1900, t: lt, k: 0.8, wind: -1, n: 34, h: 70, col: '#FFF2E0', a: 0.5, speed: 300, seed: 7, thK: 1.5, lenK: 1.6 });
    K.grains(ctx, { prof: x => H1(x) + 30, x0: -300, x1: 1800, t: lt, n: 50, wind: -1, speed: 120, col: '#FBE0BC', a: 0.55, hop: 8, size: 1.2, seed: 3 });
  });
  Z.near(ctx, cam, 1.75, 1400, yS, q => {
    Z.hump(ctx, { prof: H2, peak: 1560, light: L, lit: '#F0B682', lit2: '#E3A26C', shade: '#A9664C', shade2: '#8E5344', rs: 200, t: lt,
      ripples: { d0: 24, d1: 520, rows: 9, flat: 0.5, flatY: 1560, speed: -10, col: '#B9744B', a: 0.5, colLit: '#FFE0B4', aLit: 0.5, thick: 6, amp: 7, len: 360, seed: 19, persp: 1.35, x0: 1300, x1: 2600 },
      shRipples: { d0: 40, d1: 560, rows: 9, flat: 0.35, flatY: 1640, speed: -9, col: '#7C4438', a: 0.42, thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3, x0: 100, x1: 1900 },
      rim: { col: '#FFD9A6', w: 7, ph: 0.4, x0: 480, x1: 1600 } });
    Z.agave(ctx, { x: 1010, y: H2(1010) + 46, s: 1.5, t: lt, light: L, seed: 2, col: '#4C6F5E', colLit: '#9DB98B' });
    Z.tuft(ctx, { x: 1130, y: H2(1130) + 34, s: 1.3, t: lt + 0.4, light: L, seed: 16, n: 11, h: 70, col: '#7C7040', colLit: '#D2B66E' });
  });
  Z.near(ctx, cam, 2.1, 1920, 1920, q => {
    for (const [x, y, s, n, sd] of [[60, 1950, 3.0, 15, 11], [760, 1965, 2.3, 12, 17], [1180, 1945, 3.1, 16, 14], [1640, 1960, 2.6, 13, 19]])
      Z.tuft(ctx, { x, y, s, t: lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 74, col: '#6A5A33', colLit: '#C9A45C', sway: 1.5, shadow: false });
  });
}
module.exports = { draw, camAt, _geo: { n1, fg, crest, P: { n1: 1.2, fg: 1.45 } }, events: [{ t: 0.0, k: 'cut' }, { t: 1.0, k: 'birds', sfx: 'wing' }, { t: 2.2, k: 'gust', sfx: 'sand' }, { t: 3.6, k: 'camera', sfx: 'whoosh' }] };
