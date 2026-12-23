// S08 (44.40–54.90) "Meşhur evvelki sözün sahih bir manası budur ki: Fâni mevcudatın visali madem fânidir,
//                    ne kadar uzun da olsa yine kısa hükmündedir."
// Geç öğleden sonra, vaha kıyısı (karşıdan ışık): yolcu kıyıda oturur, yanında TEK bir çöl lalesi (mercan); hurmalar; güneş alçalır.
// Mana eşlemesi: açan lale + konan kelebek = fâni varlıkların kavuşması (visal); güneş batarken yaprak düşer, çiçek boynunu büker,
// kelebek gider = "ne kadar uzun da olsa yine kısa".
// Olaylar: 44.40 kesme · 45.00 tomurcuk açar (grow; kesmeyle kurulan açılış kompozisyonunun devamı → grpStep: kesmeden 0,6 sn
//          sonra, 45.84 penceresinden önce; ±0,2 kaydırma 1 sn aralığı sağlamadığı için ayrı olay sayılmadı)
//          47.20 kelebek kıyının ardından yükselip çiçeğe konar (wing) · 51.60 güneş ufka değer, sürekli batar (51.6–54.6) (none)
//          52.70 bir taç yaprak düşer (none) · 53.80 çiçek boynunu büker, kelebek kalkıp yolcunun üstünden sola uçar (wing)
// Katmanlar (p): gök + güneş (ekran) · bulut 0.06 · uzak lila sırt 0.1 · gül tepeler 0.17 · karşı kıyı + göl + yansımalar 0.28 ·
//   orta dil + hurmalar 0.55 · su kenarı sazlar 0.92 · ODAK kıyı 1.0 (ışıklı sırt, yolcu, lale, hurma) · gölgeli kıyı yüzü 1.0
//   (yazının zemini) · sağdan inen ışıklı kum yamacı 1.35 · soldan giren otlu tümsek 1.75 · köşe sazları 2.1
// Yazının zemini: kavisli kıyı kumulunun izleyiciye bakan gölge yüzü (mor → dipte ılık); alt kenarı çapraz ön yamaçlar.
// Kamera: sürekli sola kayma (≈22 px/sn) + itme (z 1.12→1.60) + iniş (80 px; çift karede yükselir); asla yukarı değil. Çift ekranda soldan sağa
//   süzülür; sonda lale batan güneşin tam altına gelir.
'use strict';
const G = require('./lib_G4');
const { C, K, F, Z } = G;

const T0 = 44.40, DUR = 10.5;
const T = { open: 45.00, fly: 47.20, land: 47.85, touch: 51.60, petal: 52.70, bend: 53.80 };
const L = 1;   // güneş sağda, karşıdan (ışıklı yarılar sağda)

const SKY_A = [[0, '#7DAED7'], [0.3, '#A9C8E0'], [0.55, '#E3D8D6'], [0.78, '#F7DBBA'], [1, '#F9D2A3']];
const SKY_B = [[0, '#5D70A6'], [0.3, '#968DB5'], [0.55, '#E2A79A'], [0.78, '#F4BF8E'], [1, '#F7CA96']];
const HZ_A = '#F5DCC4', HZ_B = '#EFC3A8';
const DUSK = '#9A7484';   // güneş batarken yakın yeşillerin döndüğü serin gül-mor (gök ışığı)

// ---- sabit geometri ----
const ridgeF = x => 662 - 70 * Math.exp(-(((x + 20) / 300) ** 2)) - 52 * Math.exp(-(((x - 1240) / 280) ** 2)) - 26 * Math.exp(-(((x - 420) / 170) ** 2)) + 3 * Math.sin(x * 0.011 + 0.7);
const DUNE2 = { base: 760, items: [{ x: -170, w: 250, h: 92, a: 1.4 }, { x: 250, w: 250, h: 74, a: 1.5, rs: 0.5 }, { x: 1170, w: 250, h: 88, a: 1.3 }, { x: 1520, w: 260, h: 90 }] };
const shoreF = x => 768 + 2.2 * Math.sin(x * 0.017 + 1.1) + 1.2 * Math.sin(x * 0.051);
const spitF = x => 912 + 0.0006 * (x + 120) * (x + 120) * (x > -120 ? 1 : 0) - 10 * Math.exp(-(((x + 60) / 120) ** 2));
const ss3 = u => { u = C.clamp(u); return u * u * (3 - 2 * u); };
// kıyı: yolcu ve lalenin oturduğu kavisli kumul sırtı; sağda suya doğru iner (düz raf değil)
const bank = Z.spline([[-900, 1190], [-420, 1130], [-120, 1070], [80, 1036], [260, 1032], [440, 1038], [620, 1046], [760, 1064], [900, 1100], [1050, 1148], [1250, 1196], [1600, 1226], [2300, 1236]]);
const rimH = x => 10 + 4 * Math.sin(x * 0.013 + 1.3) + 3 * Math.exp(-(((x - 430) / 90) ** 2));
const rimY = x => bank(x) - rimH(x);
// ön yamaçlar (Z.near; yRef 1400): sağdan inen ışıklı kum yamacı · soldan giren otlu, gölgeli tümsek
const H1 = Z.spline([[-900, 1900], [-200, 1790], [120, 1672], [350, 1580], [600, 1478], [790, 1398], [1000, 1308], [1200, 1236], [1450, 1180], [2100, 1150]]);
const H2 = Z.spline([[-900, 1330], [-400, 1352], [-150, 1384], [60, 1436], [240, 1506], [420, 1592], [620, 1680], [860, 1758], [1300, 1822], [2100, 1850]]);
const P = { bank: 1.0, ridge: 0.1, shore: 0.28 };

const TRX = 400, TUX = 615, TUS = 1.5, PALMX = 150, SUNX = 790, SUNR = 40;
const PETAL0 = {};
const MP = 30;   // ön katmanların ek yanal akışı (dünya px/sn, p−1 ile orantılı)

function camAt(lt) {
  const u = C.clamp(lt / DUR);
  return new C.Cam(C.lerp(704, 470, u), C.lerp(960, 1040, u), 1.12 * Math.exp(Math.log(1.6 / 1.12) * u));
}
// p katmanındaki dünya profili f'nin, ekran sx sütunundaki ekran y'si
function scrY(cam, f, sx, p) { const zz = 1 + (cam.z - 1) * p; const wx = (540 + (cam.x - 540) * p) + (sx - 540) / zz; return 960 + (f(wx) - (960 + (cam.y - 960) * p)) * zz; }
const Y_TOUCH = scrY(camAt(T.touch - T0), ridgeF, SUNX, P.ridge) - SUNR;
const sunY = lt => Y_TOUCH + 20 * (lt - (T.touch - T0)) + 8 * Math.min(0, lt - (T.touch - T0));   // 54.90 kesmesinde ince son dilim kalır (S09 bununla açılır)
const sunVis = lt => { const cam = camAt(lt); const top = scrY(cam, ridgeF, SUNX, P.ridge); const y = sunY(lt); return C.clamp((top - (y - SUNR)) / (2 * SUNR)); };

const PALMS_FAR = [[-170, 0.27, 1], [-110, 0.34, 2], [-50, 0.24, 3], [20, 0.31, 4], [96, 0.22, 5], [150, 0.29, 6], [232, 0.21, 7], [1000, 0.24, 8], [1058, 0.31, 9], [1126, 0.22, 10], [1190, 0.28, 11], [1270, 0.25, 12], [1330, 0.2, 13]];

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  const kS = C.ss(lt / DUR) * 0.95;                // akşamlaşma
  const HZ = C.mix(HZ_A, HZ_B, kS);
  const sv = sunVis(lt);

  // ---- gök + güneş (ekran) ----
  C.sky(ctx, G.skyMix(SKY_A, SKY_B, kS), -40, 770);
  const sy = sunY(lt);
  {
    const ridgeTop = scrY(cam, ridgeF, SUNX, P.ridge);
    C.sunDisc(ctx, SUNX, Math.min(sy, ridgeTop - 6), 150, 'rgba(0,0,0,0)', C.mix('#FFF0D2', '#FFD8A8', kS), 3.0, 0.42 * (0.35 + 0.65 * Math.sqrt(sv)));
    C.sunDisc(ctx, SUNX, sy, SUNR, C.mix('#FFF8E8', '#FFEACB', kS), C.mix('#FDE3B6', '#FFC890', kS), 4.2, 0.62 * (0.4 + 0.6 * sv));
  }
  cam.layer(ctx, 0.06, () => {
    K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 6, cloudCol: C.mix('#FBF3EA', '#F8CDB4', kS), clouds: [[40, 300, 300, 19, 0.85], [140, 334, 160, 12, 0.7], [560, 214, 260, 17, 0.8], [690, 246, 110, 10, 0.55], [-60, 470, 230, 11, 0.5], [380, 560, 230, 9, 0.38]] });
  });

  // ---- uzak sırt (ufuk; güneş bunun ardına batar) ----
  cam.layer(ctx, P.ridge, () => {
    C.fillProfileGrad(ctx, ridgeF, -1600, 2700, 1300, C.mix('#C2AECA', '#A893B8', kS), C.mix('#EED9CF', '#E9C5B9', kS), 590, 760);
    K.fog(ctx, { y: 668, h: 90, col: C.mix('#F1DED6', '#EDC9BC', kS), a: 0.8, t: lt, speed: 4, dir: -1, n: 5, seed: 2 });
  });
  cam.layer(ctx, 0.17, () => {
    K.dunes(ctx, Object.assign({ lit: C.mix('#E6C6BC', '#DDAFA8', kS), shade: C.mix('#D0AEAE', '#BE969F', kS), light: L, bottom: 1400, x0: -1600, x1: 2700 }, DUNE2));
    K.fog(ctx, { y: 712, h: 66, col: HZ, a: 0.84, t: lt, speed: 6, dir: -1, n: 6, seed: 5 });
  });
  // ---- karşı kıyı + göl (aynı katman: kıyı çizgisi her yerde aynı) ----
  const farCol = C.mix('#C9A6A6', '#B48E9A', kS);
  cam.layer(ctx, P.shore, () => {
    for (const [x, s, sd] of PALMS_FAR) K.palm(ctx, { x, y: shoreF(x) + 2, s, h: 250, t: lt, flat: true, col: farCol, seed: sd, sway: 0.5, lean: 0.07 * (sd % 2 ? 1 : -1) });
    for (const x of [-140, -40, 60, 170, 260, 980, 1100, 1220, 1310]) G.reeds(ctx, { x, y: shoreF(x) + 1, s: 0.32, n: 7, h: 90, t: lt, col: farCol, colLit: farCol, head: farCol, seed: x & 31 });
    // ince karşı kıyı şeridi (koyu kara + ışıklı kenar)
    const sh = new C.Path2D(); sh.moveTo(-1600, 900); for (let x = -1600; x <= 2700; x += 8) sh.lineTo(x, shoreF(x) - 3); sh.lineTo(2700, 900); sh.closePath();
    ctx.fillStyle = C.mix('#D5AFA6', '#C3989C', kS); ctx.fill(sh);
    const top = x => shoreF(x) + 3.5;
    const lake = new C.Path2D(); lake.moveTo(-1600, 1500); for (let x = -1600; x <= 2700; x += 8) lake.lineTo(x, top(x)); lake.lineTo(2700, 1500); lake.closePath();
    const g = ctx.createLinearGradient(0, 770, 0, 1060);
    g.addColorStop(0, C.mix('#F7D9B6', '#F4C69C', kS)); g.addColorStop(0.3, C.mix('#E9CFC2', '#DFB2AA', kS)); g.addColorStop(1, C.mix('#9DAACB', '#8885AC', kS));
    ctx.fillStyle = g; ctx.fill(lake);
    ctx.save(); ctx.clip(lake);
    // silüet yansımaları (ters, yavaş titrek)
    ctx.save(); ctx.globalAlpha = 0.26;
    for (const [x, s, sd] of PALMS_FAR) { ctx.save(); ctx.translate(0, 2 * 770 + 4); ctx.scale(1, -1); K.palm(ctx, { x: x + Math.sin(lt * 1.3 + sd) * 1.5, y: 770, s: s * 0.95, h: 250, t: lt, flat: true, col: C.mix(farCol, '#7D6A80', 0.25), seed: sd, sway: 0.5 }); ctx.restore(); }
    ctx.restore();
    // kıyı çizgisinin hemen altında ışıklı ince yansıma şeridi
    ctx.fillStyle = C.rgba('#FFF1DC', 0.32); ctx.beginPath(); for (let x = -1600; x <= 2700; x += 8) ctx.lineTo(x, top(x) + 0.5); for (let x = 2700; x >= -1600; x -= 8) ctx.lineTo(x, top(x) + 3); ctx.closePath(); ctx.fill();
    G.waterStreaks(ctx, { x0: -900, x1: 2200, y0: 776, y1: 1060, t: lt, n: 34, col: '#FFF6E8', a: 0.36, speed: 9, seed: 4 });
    G.waterStreaks(ctx, { x0: -900, x1: 2200, y0: 830, y1: 1060, t: lt + 3, n: 18, col: C.mix('#7E86AE', '#6E6A98', kS), a: 0.22, speed: -6, seed: 9 });
    ctx.restore();
  });
  // güneş ışıltı sütunu (güneşin altında; ekran uzayında, göl alanına kırpılı)
  {
    const shoreY = scrY(cam, shoreF, SUNX, P.shore) + 4;
    ctx.save(); ctx.beginPath(); ctx.rect(0, shoreY, C.W, 600); ctx.clip();
    G.glitter(ctx, { x: SUNX, y0: shoreY + 2, y1: shoreY + 230, w0: 14, w1: 130, t: lt, k: 0.2 + 0.8 * sv, col: '#FFF4D8', n: 52, seed: 3 });
    ctx.restore();
  }
  // ---- orta dil (solda) + hurmalar ----
  cam.layer(ctx, 0.55, () => {
    const hzK = [HZ, 0.42];
    K.palm(ctx, { x: -40, y: 908, s: 0.62, h: 300, t: lt + 1.1, light: L, haze: hzK, seed: 7, lean: 0.1 });
    K.palm(ctx, { x: 96, y: 900, s: 0.52, h: 280, t: lt + 2.3, light: L, haze: hzK, seed: 3, lean: -0.05 });
    C.fillProfile(ctx, spitF, -1600, 700, 1400, C.mix('#C99A82', '#B48474', kS), 6);
    ctx.save(); ctx.beginPath(); for (let x = -1600; x <= 700; x += 8) ctx.lineTo(x, spitF(x)); ctx.lineTo(700, 1400); ctx.lineTo(-1600, 1400); ctx.closePath(); ctx.clip();
    ctx.fillStyle = C.mix('#E6B58F', '#D79E80', kS); ctx.beginPath(); for (let x = -1600; x <= 700; x += 8) ctx.lineTo(x, spitF(x) - 1); for (let x = 700; x >= -1600; x -= 8) ctx.lineTo(x, spitF(x) + 7); ctx.closePath(); ctx.fill();
    ctx.restore();
    for (const [x, s, sd] of [[150, 0.55, 3], [215, 0.5, 6], [268, 0.42, 9]]) G.reeds(ctx, { x, y: spitF(x) + 4, s, n: 8, h: 110, t: lt, light: L, haze: [HZ, 0.35], seed: sd });
    K.palm(ctx, { x: 1180, y: 930, s: 0.66, h: 300, t: lt + 0.6, light: L, haze: [HZ, 0.38], seed: 5, lean: -0.12 });
    K.palm(ctx, { x: 1290, y: 936, s: 0.5, h: 280, t: lt + 1.7, light: L, haze: [HZ, 0.42], seed: 8, lean: 0.08 });
  });
  // ---- su kenarı sazları (odak kıyının hemen ardında; lalenin arkası boş kalır) ----
  cam.layer(ctx, 0.92, () => {
    for (const [x, s, sd] of [[-120, 0.8, 17], [10, 0.72, 2], [110, 0.86, 5], [860, 0.78, 8], [940, 0.9, 11], [1030, 0.8, 14], [1130, 0.86, 20]]) G.reeds(ctx, { x, y: bank(x) + 16, s, n: 10, h: 130, t: lt + sd * 0.3, light: L, col: C.mix('#4E7A4C', '#476A4C', kS), colLit: C.mix('#9DBB6E', '#C7A86A', kS), head: '#8E6B4E', seed: sd, sway: 1.6 });
  });

  // ---- ODAK KIYI (p=1) ----
  const tu = {};
  cam.layer(ctx, P.bank, () => {
    const x0 = -900, x1 = 2300, bot = 2400;
    const top = new C.Path2D(); top.moveTo(x0, bot); for (let x = x0; x <= x1; x += 5) top.lineTo(x, rimY(x)); top.lineTo(x1, bot); top.closePath();
    ctx.fillStyle = C.mix('#E9AD7E', '#E19A78', kS); ctx.fill(top);
    ctx.save(); ctx.clip(top);
    ctx.fillStyle = C.mix('#F6CB9C', '#F2B38E', kS); // ışıklı sırt ucu
    ctx.beginPath(); for (let x = x0; x <= x1; x += 5) ctx.lineTo(x, rimY(x) - 1); for (let x = x1; x >= x0; x -= 5) ctx.lineTo(x, rimY(x) + 3.2); ctx.closePath(); ctx.fill();
    ctx.restore();
    // gölgedeki yüz (izleyiciye bakan): üstte serin mor, dibe doğru kumdan yansıyan ılık ton; içinde zirveden inen ikinci sırt
    Z.face(ctx, { prof: bank, x0, x1, yTop: 1030, yMid: 1180, yBot: 1480, t: lt,
      c0: C.mix('#70505F', '#5E4358', kS), c1: C.mix('#74494F', '#633F4D', kS), c2: C.mix('#A06C5C', '#8E5A58', kS),
      inside: c => {
        G.fold(c, C.mix('#8A5F62', '#74505C', kS), 0.4, [520, 1040], [[600, 1090, 800, 1110, 850, 1200], [890, 1290, 1010, 1330, 1080, 1520]], 1);
        Z.slopeRipples(c, { prof: bank, x0: -500, x1: 1800, d0: 40, d1: 460, rows: 8, flat: 0.4, flatY: 1060, t: lt, speed: -6, col: C.mix('#4E3040', '#432B3C', kS), a: 0.26, thick: 3, amp: 5, len: 400, seed: 6, persp: 1.15 });
      } });
    // büyük hurma (sol; yolcunun ardında, kadrajı çerçeveler)
    K.palm(ctx, { x: PALMX, y: rimY(PALMX) + 8, s: 1.3, h: 330, t: lt + 0.4, light: L, seed: 4, lean: 0.07, dates: true, fl: 160, fronds: 12, sway: 1.5, haze: [DUSK, 0.3 * kS] });
    // kıyı otları (sırtta; bandın üstünde, lalenin çevresi boş)
    for (const [x, s, sd, n] of [[40, 0.8, 14, 9], [250, 0.7, 3, 8], [300, 0.5, 5, 6], [820, 0.72, 9, 9], [900, 0.6, 12, 7], [1010, 0.75, 16, 8]])
      K.grass(ctx, { x, y: rimY(x) + 6, s, t: lt + sd * 0.4, light: L, seed: sd, n, h: 52, col: C.mix('#4C7A45', '#4A6848', kS), colLit: C.mix('#A9C06A', '#D3AE6E', kS), sway: 1.2 });
    // yolcu: kıyıda oturur, laleye bakar (yaprak düşünce başı biraz daha eğilir)
    const ht = 0.2 + 0.1 * C.ss(C.prog(t, T.petal, 1.6));
    F.seated(ctx, { x: TRX, y: rimY(TRX) + 11, s: 1.7, dir: 1, light: L, headTilt: ht, bow: 0.05 + 0.03 * C.ss(C.prog(t, T.petal, 1.6)), breathe: lt + 0.8 });
    // lale
    const open = t < T.open ? 0 : 1.06 * C.easeOut(C.prog(t, T.open, 0.62)) - 0.06 * C.ss(C.prog(t, T.open + 0.55, 0.35));
    const wilt = 0.8 * C.easeInOut(C.prog(t, T.bend, 1.05));
    const lost = t >= T.petal ? 1 : 0;
    G.tulip(ctx, { x: TUX, y: rimY(TUX) + 11, s: TUS, t: lt, open, wilt, lost, light: L, seed: 2, out: tu });
    drawPetal(ctx, t, Object.assign({}, tu, PETAL0));
    drawButterfly(ctx, t, lt, tu);
  });

  // ---- ön yamaçlar: kıyı kumulunun eteğini çapraz kesen iki tepe. Kamera sola süzülürken sağdaki ışıklı yamaç çekilir,
  //      soldaki otlu tümsek girer; güneş battıkça ikisi de gül-mora döner ----
  const flow = MP * lt, dz = c => C.mix(c, DUSK, 0.46 * kS), rk = { light: L, col: C.mix('#B3A29C', '#9C848E', kS), colSh: C.mix('#6B5560', '#543F50', kS) };
  const yS = 1404 - 34 * C.ss(lt / DUR);
  G.near(ctx, cam, 1.35, yS, flow, q => {
    G.hump(ctx, q, { prof: H1, peak: 1450, light: L, lit: C.mix('#E9AC7B', '#D08A74', kS), lit2: C.mix('#D3906A', '#A8666A', kS), gh: 620, t: lt,
      ripples: { d0: 26, d1: 660, rows: 13, flat: 0.5, flatY: 1640, speed: -10, col: C.mix('#B0704F', '#8C5058', kS), a: 0.5, colLit: C.mix('#FFDDB2', '#F2B9A0', kS), aLit: 0.5, thick: 6, amp: 7, len: 360, seed: 9, persp: 1.35 },
      inside: c => G.fold(c, C.mix('#C27F5E', '#985962', kS), 0.42, [980, 1300], [[930, 1400, 760, 1440, 730, 1560], [700, 1690, 520, 1760, 470, 2000]], 1),
      rim: { col: C.mix('#FFE4BE', '#FFCBA6', kS), w: 6, ph: 1.2 } });
    for (const [x, d, s, sd] of [[250, 60, 1.1, 41], [470, 96, 1.35, 33], [660, 30, 1.0, 35], [900, 150, 1.4, 37], [1130, 60, 1.2, 39], [1010, 330, 1.5, 43], [600, 300, 1.45, 45]])
      if (q.on(x)) Z.tuft(ctx, { x, y: H1(x) + d, s, t: lt + sd * 0.21, light: L, seed: sd, n: 10, h: 60, col: dz('#5F7C42'), colLit: dz('#C2C46E'), sway: 1.5 });
    // yamacın sırtından savrulan ince kum (sağdan sola; yazı kutusunun dışında, alçak)
    K.sandVeil(ctx, { prof: x => H1(x) + 6, x0: 100, x1: 1500, t: lt + 1, k: 0.85, wind: -1, n: 26, h: 44, col: C.mix('#FFE2BC', '#FFD0B4', kS), a: 0.55 - 0.25 * kS, speed: 240, seed: 31, thK: 1.6, lenK: 1.2 });
    K.sandVeil(ctx, { prof: x => H1(x) + 90, x0: 0, x1: 1500, t: lt, k: 0.8, wind: -1, n: 26, h: 70, col: C.mix('#FFF0DC', '#FFD8C2', kS), a: 0.45 - 0.22 * kS, speed: 290, seed: 7, thK: 1.6, lenK: 1.6 });
    // taşlar tülden sonra (içlerinden kum çizgisi geçip saydam görünmesinler)
    Z.pebbles(ctx, Object.assign({ x: 800, y: H1(800) + 100, s: 1.3, seed: 4 }, rk));
    Z.pebbles(ctx, Object.assign({ x: 360, y: H1(360) + 96, s: 1.05, seed: 8, n: 3 }, rk));
    K.grains(ctx, { prof: x => H1(x) + 40, x0: 0, x1: 1500, t: lt, n: 50, wind: -1, speed: 120, col: '#FBDDB8', a: 0.55, hop: 8, size: 1.2, seed: 3 });
  });
  G.near(ctx, cam, 1.75, yS, flow, q => {
    G.hump(ctx, q, { prof: H2, peak: -300, light: L, lit: C.mix('#6F8B55', '#8A6E68', kS), lit2: C.mix('#46684A', '#5C4A60', kS), gh: 480, t: lt,
      ripples: { d0: 40, d1: 560, rows: 8, flat: 0.45, flatY: 1640, speed: -5, col: C.mix('#3C5C42', '#4E3E54', kS), a: 0.5, thick: 7, amp: 9, len: 420, seed: 19, persp: 1.3 },
      rim: { col: C.mix('#D6D88A', '#E8B088', kS), w: 7, ph: 0.4 } });
    for (const [x, d, s, sd, n] of [[-330, 24, 1.3, 71, 11], [-190, 130, 1.6, 73, 12], [-90, 22, 1.45, 75, 12], [60, 190, 1.5, 77, 12], [200, 260, 1.6, 79, 12], [40, 20, 1.5, 51, 12], [170, 26, 1.15, 53, 10], [300, 22, 1.5, 55, 12], [450, 24, 1.2, 57, 10], [590, 26, 1.6, 59, 12], [760, 24, 1.3, 61, 11], [930, 22, 1.5, 63, 12], [1130, 20, 1.3, 65, 11], [390, 170, 1.7, 67, 11], [820, 160, 1.6, 69, 12]])
      if (q.on(x)) Z.tuft(ctx, { x, y: H2(x) + d, s, t: lt + sd * 0.17, light: L, seed: sd, n, h: 62, col: dz('#3F6A42'), colLit: dz('#9DB662'), sway: 1.6 });
  });
  // ---- köşeler (p≈2.1): vaha sazları ve otlar; sahne boyunca soldan yenisi girer ----
  G.near(ctx, cam, 2.1, 1920, flow, q => {
    for (const [x, y, s, n, sd] of [[-560, 1960, 2.8, 14, 25], [-200, 1960, 2.9, 15, 21], [120, 1950, 2.6, 13, 11], [500, 1965, 3.0, 15, 17], [1210, 1960, 2.5, 13, 23]])
      if (q.on(x, 300)) G.reeds(ctx, { x, y, s, n, h: 132, t: lt + sd * 0.37, light: L, col: dz('#35563A'), colLit: dz('#97AE5E'), head: dz('#74523A'), seed: sd, sway: 1.7 });
    for (const [x, y, s, n, sd] of [[-420, 1985, 2.4, 13, 41], [-60, 1985, 2.4, 13, 31], [400, 1990, 2.3, 12, 33], [640, 1992, 2.1, 11, 35], [1110, 1985, 2.6, 13, 37], [1330, 1980, 2.7, 13, 39]])
      if (q.on(x, 300)) Z.tuft(ctx, { x, y, s, n, h: 96, spread: 66, t: lt + sd * 0.31, light: L, seed: sd, col: dz('#2F5238'), colLit: dz('#86A257'), sway: 1.6, shadow: false });
  }, 0.35, 1920);
}

// taç yaprak: 52.70'te sağ yan yaprak kopar, salınarak kıyıya iner (1,5 sn), orada kalır
function drawPetal(ctx, t, tu) {
  if (t < T.petal || !tu.s) return;
  const s = tu.s, u = t - T.petal, D = 1.5;
  const a0 = tu.ang0 != null ? tu.ang0 : 0;
  const sx = tu.hx0 + 8 * s, sy = tu.hy0 - 6 * s;
  const ex = TUX + 34 * s, ey = rimY(TUX + 34 * s) + 4;
  const k = C.clamp(u / D), e = k * k * (3 - 2 * k) * 0.35 + k * k * 0.65;
  const x = C.lerp(sx, ex, C.easeInOut(k)) + Math.sin(u * 4.2) * 12 * s * (1 - k);
  const y = C.lerp(sy, ey, e);
  const rot = C.lerp(a0 + 0.62, 1.42, C.easeInOut(k)) + Math.sin(u * 4.2 + 0.6) * 0.5 * (1 - k);
  G.tulipPetal(ctx, { x, y, s, rot, light: L, curl: C.lerp(0.7, 0.35, k), inner: k > 0.5 });
}
// kelebek: 47.20'de kıyı sırtının ardından yükselir, 47.85'te çiçeğe konar; 53.80'de kalkıp yolcunun üstünden sola uçar
function drawButterfly(ctx, t, lt, tu) {
  if (t < T.fly || !tu.s) return;
  const s = tu.s;
  const top = (hx, hy, ang) => [hx + Math.sin(ang) * 26 * s, hy - Math.cos(ang) * 26 * s];
  const [lx, ly] = top(tu.hx, tu.hy, tu.ang);
  const BS = 1.3;
  let x, y, rot = 0, open = 1;
  if (t < T.land) {
    const k = C.prog(t, T.fly, T.land - T.fly), e = C.easeOut(k);
    const b0 = [TUX + 190, bank(TUX + 190) + 26], b1 = [TUX + 230, bank(TUX + 190) - 170], b2 = [lx + 80, ly - 90], b3 = [lx, ly];
    const m = 1 - e; x = m * m * m * b0[0] + 3 * m * m * e * b1[0] + 3 * m * e * e * b2[0] + e * e * e * b3[0]; y = m * m * m * b0[1] + 3 * m * m * e * b1[1] + 3 * m * e * e * b2[1] + e * e * e * b3[1];
    rot = -0.25 * (1 - k); open = Math.abs(Math.cos(t * Math.PI * (9 - 4 * k)));
    // kıyı sırtının ardından çıkar: sırt çizgisinin altını kırp
    ctx.save(); ctx.beginPath(); ctx.moveTo(-900, -500); for (let xx = -900; xx <= 2300; xx += 6) ctx.lineTo(xx, rimY(xx)); ctx.lineTo(2300, -500); ctx.closePath(); ctx.clip();
    G.butterfly(ctx, { x, y, s: BS, rot, open, col: '#6F8CCB', colSh: '#3F5794' });
    ctx.restore();
    return;
  }
  if (t < T.bend) {
    // konmuş: kanatlar yavaşça açılıp kapanır (dinlenme)
    const age = t - T.land, a = Math.min(1, age * 3);
    x = lx; y = ly; rot = tu.ang * 0.6; open = (0.25 + 0.55 * (0.5 + 0.5 * Math.cos(age * 2.4))) * a + 0.5 * (1 - a);
  } else {
    const u = t - T.bend, k = C.clamp(u / 1.1), e = C.easeIn(k) * 0.55 + k * 0.45;
    x = lx - 420 * e + Math.sin(u * 7) * 6; y = ly - 260 * e - Math.sin(Math.PI * k) * 40; rot = -0.35 * k; open = Math.abs(Math.cos(t * Math.PI * 9));
  }
  G.butterfly(ctx, { x, y, s: BS, rot, open, col: '#6F8CCB', colSh: '#3F5794' });
}

// kopma anı için baş çerçevesini bir kez hesapla (açık, eğilmemiş lale)
function init() {
  const cv = C.createCanvas(4, 4), c = cv.getContext('2d'); const o = {};
  G.tulip(c, { x: TUX, y: rimY(TUX) + 11, s: TUS, t: T.petal - T0, open: 1, wilt: 0, light: L, seed: 2, out: o });
  PETAL0.hx0 = o.hx; PETAL0.hy0 = o.hy; PETAL0.ang0 = o.ang;
}

module.exports = {
  draw, init, camAt, T0,
  events: [{ t: 44.40, k: 'cut' }, { t: 45.00, k: 'bloom', sfx: 'grow', grpStep: true }, { t: 47.20, k: 'butterfly', sfx: 'wing' }, { t: 51.60, k: 'sunset', sfx: 'none' }, { t: 52.70, k: 'petal', sfx: 'none' }, { t: 53.80, k: 'wilt', sfx: 'wing' }],
};
