// S13 (84.40–91.00) "Maddî ve süflî muhabbetler için bütün mazi ve müstakbel, firakla doludur."
// Yandan bakış, puslu gün batımı: çölü soldan (geçmiş) sağa (gelecek) kat eden uzun bir yol; yolcu ortada durur, elinde
// S08'in lalesi (aynı tür ve renk), ona bakar. Yol boyunca geride ve ileride: solmuş laleler, terk edilmiş (çökmüş, yırtık)
// çadırlar, soğumuş ocaklar (kül, kömürleşmiş odun; alev/duman yok), kırık testiler. Işık soldan (geçmiş yanı sıcak pus),
// sağ ufuk serin pus; rüzgâr gelecekten geçmişe (sağdan sola) ince kum tülleri taşır.
// Olaylar: 84.40 kesme · 86.35 elindeki lale boynunu büker (none) · 87.35 kamera yolculuğu SOLA, geçmiş yola (87.35–89.0;
//          geri çekilerek: z 1.42→1.0) (whoosh) · 89.75 kamera yolculuğu SAĞA, gelecek yola (89.75–90.95) (whoosh)
// Katmanlar (p): gök 0 · sıcak ufuk pusu 0.03 · bulut 0.06 · uzak sırt 0.08 · tepeler 0.16/0.28 · orta tepeler 0.5 ·
//   YOL 1.0 (yolcu, kalıntılar; yol bir kumulun sırtından geçer) · kumulun gölge yüzü 1.0 (yazının zemini) · geçmiş yamacı (sol,
//   gölgede) + gelecek yamacı (sağ, ışıkta) 1.35 · en yakın tepe 1.8 · köşe otları 2.1. Ön yamaçların üstünde de solmuş laleler,
//   kırık testiler, sönmüş ocaklar: kamera iki yana kaydıkça hep yenileri girer = "doludur"
// Kamera: hiç durmaz. 84.4–87.35 yolcuya itme + hafif kayma (z 1.48→1.66) · geçmişe yolculuk geri çekilerek (z→1.25; yolcu sağ kenara)
//   · 89.0–89.75 yavaş kayma · geleceğe yolculuk (z→1.15; yolcu sol kenara). y yalnız artar (iniş), göğe dönmez.
'use strict';
const G = require('./lib_G4');
const { C, K, F, Z } = G;

const T0 = 84.40, DUR = 6.6;
const T = { bend: 86.35, left: 87.35, leftEnd: 89.0, right: 89.75, rightEnd: 90.95 };
const L = -1;     // ışık soldan (batan güneş geçmiş yanında, kadraj dışında)
const MP = 30;     // ön katmanların ek yanal akışı (dünya px/sn × (p−1))
const SKY = [[0, '#6E84B2'], [0.28, '#A3A0C2'], [0.5, '#DDB2A8'], [0.64, '#F0C9A6'], [0.74, '#F6DCBE']];
const HZ = '#F2D6C0', HZC = '#E2DCE2';   // sıcak pus (sol), serin pus (sağ)

// ---- geometri ----
const MANX = 540, MS = 1.35;
const roadTop = x => 1004 - 17 * Math.cos((x - 520) * 0.0050) + 2 * Math.sin(x * 0.013);   // yol kumulun sırtını izler: yolcu en yüksek yerde, iki yana iner
const RW = 36;                                    // yol yüzeyinin görünen kalınlığı
const ridgeF = x => 716 - 40 * Math.exp(-(((x + 300) / 420) ** 2)) - 30 * Math.exp(-(((x - 1200) / 380) ** 2)) - 14 * Math.exp(-(((x - 520) / 260) ** 2)) + 4 * Math.sin(x * 0.007);
const D1 = { base: 790, items: [{ x: -700, w: 300, h: 70, a: 1.4 }, { x: -200, w: 280, h: 62, a: 1.5 }, { x: 330, w: 300, h: 74, a: 1.4, rs: 0.5 }, { x: 860, w: 280, h: 60 }, { x: 1380, w: 300, h: 72, a: 1.5 }, { x: 1900, w: 280, h: 64 }] };
const D2 = { base: 868, items: [{ x: -900, w: 260, h: 84, a: 1.6 }, { x: -420, w: 250, h: 72, a: 1.5, rs: 0.5 }, { x: 80, w: 270, h: 90, a: 1.7 }, { x: 640, w: 250, h: 70, a: 1.5 }, { x: 1150, w: 280, h: 86, a: 1.6 }, { x: 1700, w: 260, h: 76 }] };
const D3 = { base: 990, items: [{ x: -1000, w: 260, h: 96, a: 1.7 }, { x: -520, w: 240, h: 84, a: 1.6, rs: 0.45 }, { x: -60, w: 260, h: 104, a: 1.8 }, { x: 420, w: 230, h: 80, a: 1.6 }, { x: 900, w: 260, h: 100, a: 1.7, rs: 0.45 }, { x: 1380, w: 240, h: 88 }, { x: 1860, w: 260, h: 96 }] };
const pD1 = K.duneProfile(D1), pD2 = K.duneProfile(D2);
// uzak terk edilmiş çadırlar [x, ölçek, ayna]: [0] p=0.28 (vadilerde), [1] p=0.16 (daha soluk)
const FAR_TENTS = [[[360, 0.36, 1], [895, 0.36, -1]], [[60, 0.24, 1], [1110, 0.24, -1]]];
// ön yamaçlar (yRef 1400): A geçmiş yanından iner, B gelecek yanına yükselir, C en yakın alçak tepe
const HA = Z.spline([[-1200, 1190], [-760, 1100], [-420, 1062], [-160, 1108], [0, 1190], [140, 1292], [300, 1392], [470, 1478], [700, 1560], [1000, 1612], [1600, 1650]]);
const HB = Z.spline([[-600, 1760], [200, 1680], [480, 1606], [680, 1506], [820, 1412], [960, 1318], [1100, 1222], [1260, 1132], [1420, 1096], [1700, 1130], [2200, 1240]]);
const HC = Z.spline([[-1200, 1700], [-700, 1560], [-420, 1486], [-200, 1472], [40, 1538], [280, 1652], [520, 1728], [740, 1700], [960, 1600], [1180, 1512], [1400, 1476], [1700, 1530], [2200, 1660]]);
const P = { road: 1.0 };

// kalıntılar (dünya x): geçmiş (sol) ve gelecek (sağ)
// her yanda bir terk edilmiş konak öbeği: arkada çökmüş çadır, önünde soğumuş ocak, kırık testi; yolcuya yakın solmuş laleler
const PAST = { tulips: [[392, 1.05, 3, 0.95], [414, 0.85, 5, 0.9], [-170, 0.9, 7, 1.0]], tent: [150, 1.55, 1], hearth: [262, 1.7], jug: [64, 1.4, 1] };
const FUT = { tulips: [[682, 1.0, 11, 0.9], [704, 0.82, 13, 1.0], [1240, 0.95, 15, 0.95]], tent: [930, 1.5, -1], hearth: [838, 1.7], jug: [1040, 1.35, -1] };

// ---- kamera ----
const camEase = C.camEase;
const XB = 540 - (735 - 540) / 1.25, XD = 540 + (540 - 300) / 1.15;   // geçmiş: yolcu ekranda sağda (elindeki lale güvenli alanda) · gelecek: solda
function camAt(lt) {
  const t = lt + T0;
  const xA = (z, sx) => 540 + (540 - sx) / z;
  let x, z;
  let y;
  if (t <= T.left) { const u = (t - T0) / (T.left - T0); z = 1.48 + 0.18 * u; x = xA(z, 584 - 126 * u); y = 962 + 28 * u; }
  else if (t <= T.leftEnd) { const e = camEase((t - T.left) / (T.leftEnd - T.left)); const x0 = xA(1.66, 458); z = C.lerp(1.66, 1.25, e); x = C.lerp(x0, XB, e) - 16 * (t - T.left); y = C.lerp(990, 1000, e); }
  else if (t <= T.right) { const u = (t - T.leftEnd) / (T.right - T.leftEnd); z = 1.25 - 0.02 * u; x = XB - 16 * (t - T.left) - 6 * u * u; y = 1000 + 3 * u; }
  else { const e = camEase((t - T.right) / (T.rightEnd - T.right)); const xc = XB - 16 * (T.right - T.left) - 6; z = C.lerp(1.23, 1.15, e) - 0.02 * (t - T.right); x = C.lerp(xc, XD, e) + 18 * (t - T.right); y = C.lerp(1003, 1010, e); }
  return new C.Cam(x, y, z);
}

function draw(ctx, t, lt) {
  const cam = camAt(lt);

  // ---- gök ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -200, 900));
  cam.layer(ctx, 0.03, () => {
    // geçmiş yanında (sol) sıcak ufuk pusu; sağda serin
    const g = ctx.createRadialGradient(-180, 720, 40, -180, 720, 900); g.addColorStop(0, C.rgba('#FFE3BC', 0.55)); g.addColorStop(0.5, C.rgba('#FCD7B2', 0.22)); g.addColorStop(1, C.rgba('#FCD7B2', 0));
    ctx.fillStyle = g; ctx.fillRect(-1500, 0, 4000, 1300);
    const g2 = ctx.createRadialGradient(1500, 760, 40, 1500, 760, 900); g2.addColorStop(0, C.rgba('#E4E2EC', 0.4)); g2.addColorStop(1, C.rgba('#E4E2EC', 0));
    ctx.fillStyle = g2; ctx.fillRect(-1500, 0, 4000, 1300);
  });
  cam.layer(ctx, 0.06, () => {
    K.skyLayer(ctx, 'sunset', { t: lt, sky: false, drift: 6, cloudCol: '#F8E2D2', clouds: [[-260, 330, 320, 18, 0.8], [-120, 362, 170, 11, 0.6], [420, 250, 260, 16, 0.75], [540, 280, 120, 10, 0.5], [960, 380, 300, 15, 0.7], [1080, 410, 150, 10, 0.5], [200, 520, 260, 10, 0.45], [1300, 220, 220, 13, 0.6], [-40, 150, 240, 14, 0.55], [700, 120, 200, 12, 0.5], [-500, 470, 260, 11, 0.45], [1500, 500, 240, 10, 0.45], [880, 600, 300, 8, 0.32], [330, 60, 280, 15, 0.6], [1150, 90, 260, 14, 0.6], [-420, 230, 300, 14, 0.6], [820, 300, 200, 10, 0.5], [1240, 330, 180, 9, 0.45], [60, 20, 220, 13, 0.55], [300, 470, 420, 10, 0.42], [-380, 600, 380, 8, 0.34]] });
  });
  // ---- uzak sırt + tepeler (hava perspektifi) ----
  cam.layer(ctx, 0.08, () => {
    C.fillProfileGrad(ctx, ridgeF, -2200, 3200, 1400, '#C4ADC6', '#EFD4CA', 650, 800);
    K.fog(ctx, { y: 700, h: 110, col: HZ, a: 0.8, t: lt, speed: 4, dir: -1, n: 6, seed: 2, x0: -2200, x1: 3200 });
  });
  cam.layer(ctx, 0.16, () => {
    K.dunes(ctx, Object.assign({ lit: '#E2BEB4', shade: '#CDA3A8', light: L, bottom: 1500, x0: -2200, x1: 3200 }, D1));
    // çok uzakta, pusun içinde terk edilmiş çadırlar: yol boyunca bütün geçmiş ve gelecek aynı ayrılıkla dolu
    for (const [x, sc, fl] of FAR_TENTS[1]) G.ruinedTent(ctx, { x, y: pD1(x) + 4, s: sc, t: lt, light: L, seed: 9, flip: fl, haze: [HZ, 0.72] });
    K.fog(ctx, { y: 748, h: 100, col: HZ, a: 0.82, t: lt, speed: 6, dir: -1, n: 7, seed: 5, x0: -2200, x1: 3200 });
  });
  cam.layer(ctx, 0.28, () => {
    K.dunes(ctx, Object.assign({ lit: '#ECC4A6', shade: '#D4A290', light: L, bottom: 1600, x0: -2200, x1: 3200, t: lt, crest: { a: 0.55, len: 110, col: '#FDEBD8', n: 5, th: 2.8, rate: 0.45 }, wind: -1 }, D2));
    // uzakta, pusun içinde birkaç hurma silüeti (sağ, gelecek yanı)
    for (const [x, sc, fl] of FAR_TENTS[0]) G.ruinedTent(ctx, { x, y: pD2(x) + 5, s: sc, t: lt, light: L, seed: 5, flip: fl, haze: [HZ, 0.55] });
    for (const [x, s, sd] of [[1250, 0.22, 1], [1282, 0.27, 2], [1318, 0.19, 3], [-760, 0.2, 4], [-732, 0.25, 5]]) K.palm(ctx, { x, y: D2.base - 58, s, h: 250, t: lt, flat: true, col: '#D8BCB0', seed: sd, sway: 0.5, lean: 0.06 * (sd % 2 ? 1 : -1) });
    K.fog(ctx, { y: 822, h: 104, col: HZ, a: 0.84, t: lt, speed: 9, dir: -1, n: 8, seed: 8, x0: -2200, x1: 3200 });
  });
  cam.layer(ctx, 0.5, () => {
    K.dunes(ctx, Object.assign({ lit: '#EAB68E', shade: '#CC8E72', light: L, bottom: 1700, x0: -2200, x1: 3200, t: lt, ripples: { n: 4, a: 0.3, speed: 0.4, amp: 3 }, crest: { a: 0.65, len: 150, col: '#FDECD8', n: 6, th: 3.4, rate: 0.55 }, wind: -1 }, D3));
    K.fog(ctx, { y: 930, h: 90, col: HZ, a: 0.8, t: lt, speed: 13, dir: -1, n: 9, seed: 11, wa: 0.7, x0: -2200, x1: 3200 });
  });

  // ---- YOL (p=1) ----
  cam.layer(ctx, P.road, () => {
    const half = 540 / cam.z + 50, x0 = Math.floor((cam.x - half) / 184) * 184, x1 = Math.ceil((cam.x + half) / 184) * 184, bot = 2600, step = 8, seen = (x, w) => x + w > x0 && x - w < x1; // yalnız görünen aralık
    // yol yüzeyi (ışıklı), izler
    const top = new C.Path2D(); top.moveTo(x0, bot); for (let x = x0; x <= x1; x += step) top.lineTo(x, roadTop(x)); top.lineTo(x1, bot); top.closePath();
    ctx.fillStyle = '#EBC49A'; ctx.fill(top);
    ctx.save(); ctx.clip(top);
    ctx.fillStyle = '#F6D9B2'; ctx.beginPath(); for (let x = x0; x <= x1; x += step) ctx.lineTo(x, roadTop(x) - 1); for (let x = x1; x >= x0; x -= step) ctx.lineTo(x, roadTop(x) + 3); ctx.closePath(); ctx.fill();
    // tekerlek/ayak izleri: iki uzun, yer yer kesilen koyu çizgi
    ctx.strokeStyle = C.rgba('#C49470', 0.75); ctx.lineWidth = 2.6; ctx.lineCap = 'round';
    for (const [dy, ph] of [[11, 0.3], [25, 1.7]]) {
      ctx.beginPath(); let pen = false;
      for (let x = x0; x <= x1; x += 8) { const on = Math.sin(x * 0.011 + ph) + 0.6 * Math.sin(x * 0.037 + ph * 2) > -0.9; const y = roadTop(x) + dy + 1.2 * Math.sin(x * 0.02 + ph); if (on) { if (pen) ctx.lineTo(x, y); else { ctx.moveTo(x, y); pen = true; } } else pen = false; }
      ctx.stroke();
    }
    ctx.fillStyle = C.rgba('#C08C68', 0.6);
    for (let x = x0; x < x1; x += 23) { const k = Math.round(x / 23); if (C.hash(k * 1.7) < 0.35) continue; ctx.beginPath(); ctx.ellipse(x, roadTop(x) + 18 + (k % 2) * 3, 3.6, 1.4, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
    // kumulun izleyiciye bakan gölge yüzü: üstte serin mor-kahve, dipte ılık; içinde sırttan inen ikinci kıvrımlar
    Z.face(ctx, { prof: x => roadTop(x) + RW, x0, x1, yTop: 1030, yMid: 1200, yBot: 1500, t: lt, c0: '#7C5260', c1: '#7A4C50', c2: '#A56E5C',
      inside: c => {
        G.fold(c, '#8F6262', 0.32, [640, 1030], [[700, 1090, 830, 1130, 870, 1220], [902, 1310, 970, 1370, 1000, 1560]], 1);
        G.fold(c, '#6A3F48', 0.22, [330, 1030], [[270, 1100, 150, 1130, 110, 1230], [80, 1320, -20, 1380, -60, 1560]], -1);
        Z.slopeRipples(c, { vis: (xm, ym, len) => seen(xm, len), prof: roadTop, x0: -1200, x1: 2600, d0: 70, d1: 500, rows: 8, flat: 0.4, flatY: 1040, t: lt, speed: -7, col: '#54333C', a: 0.25, thick: 3, amp: 5, len: 400, seed: 5, persp: 1.15 });
      } });
    // kalıntılar (yolun uzak kenarında) — geçmiş
    const R = roadTop;
    for (const [S, sd] of [[PAST, 3], [FUT, 7]]) {
      if (seen(S.tent[0], 260)) G.ruinedTent(ctx, { x: S.tent[0], y: R(S.tent[0]) + 4, s: S.tent[1], t: lt + sd * 0.4, light: L, seed: sd, flip: S.tent[2] });
      if (seen(S.hearth[0], 100)) G.coldHearth(ctx, { x: S.hearth[0], y: R(S.hearth[0]) + 14, s: S.hearth[1], light: L });
      if (seen(S.jug[0], 100)) G.brokenJug(ctx, { x: S.jug[0], y: R(S.jug[0]) + 18, s: S.jug[1], light: L, flip: S.jug[2] });
    }
    // solmuş laleler (yol kenarında; S08 lalesinin aynısı, solmuş ve soluk)
    for (const [x, s, sd, w] of PAST.tulips.concat(FUT.tulips))
      if (seen(x, 120)) G.tulip(ctx, { x, y: R(x) + 7, s, t: lt, open: 1, wilt: w, lost: 2, fade: 0.62, light: L, seed: sd, bendDir: sd % 2 ? 1 : -1 });
    // yolda sağdan sola akan ince kum tülü (gelecekten geçmişe)
    K.sandVeil(ctx, { prof: x => roadTop(x) + 26, x0: -200, x1: 1500, t: lt, k: 0.85, wind: -1, n: 32, h: 24, col: '#FFF2E0', a: 0.52, speed: 250, seed: 6, thK: 2.2, lenK: 1.7 });
    // yolcu: yolun ortasında durur, elindeki laleye bakar (86.35'te lale boynunu büker; başı biraz daha eğilir)
    const wk = C.easeInOut(C.prog(t, T.bend, 1.05));
    const hold = G.tulipHold({ s: 0.6, t: lt, open: 1, wilt: 0.85 * wk, light: L, lean: 0.1, h: 82, seed: 2 });
    F.standing(ctx, { x: MANX, y: roadTop(MANX) + 20, s: MS, dir: 1, light: L, armF: F.ik(5, -142, 33, -95, F.UA, F.FA + F.HO, 1), handF: 'fist', hold, headTilt: 0.24 + 0.1 * wk, bow: 0.03 * wk, breathe: lt + 0.6, haze: [HZ, 0.04] });
  });

  // ---- yolun yakın kenarında seyrek kuru ot tutamları (p=1.15; bandın üstünde, yolcunun ayaklarından uzak) ----
  cam.layer(ctx, 1.15, () => {
        for (const [x, s, sd] of [[-560, 0.7, 29], [-420, 0.85, 31], [-60, 0.75, 33], [150, 0.6, 45], [300, 0.7, 35], [760, 0.75, 37], [960, 0.6, 47], [1120, 0.85, 39], [1330, 0.65, 49], [1500, 0.75, 41]])
      if (Math.abs(x - (540 + (cam.x - 540) * 1.15)) < 620)
      K.grass(ctx, { x, y: roadTop(x) + RW * 0.9, s, t: lt + sd * 0.3, light: L, seed: sd, n: 9, h: 46, col: '#857440', colLit: '#D8C27C', dry: 0.5, sway: 1.8 });
  });
  // ---- ön yamaçlar: geçmişten inen gölgeli yamaç (sol) ile geleceğe yükselen ışıklı yamaç (sağ) ----
  const flow = MP * (lt - 3.3), yS = 1404, gC = { col: '#7E7040', colLit: '#D3B870' };
  const wT = (x, y, s, sd, tone, w = 0.95) => G.tulip(ctx, { x, y, s, t: lt + sd * 0.2, open: 1, wilt: w, lost: sd % 3, fade: 0.26, haze: tone, light: L, seed: sd, bendDir: sd % 2 ? 1 : -1, sway: 1.7 });
  // kalıntının dibine yığılmış kum: nesne yamacın üstünde yüzmez, yarı gömülüdür
  const drift = (x, y, w, h, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x - w, y + h); ctx.bezierCurveTo(x - w * 0.5, y + h * 0.5, x - w * 0.3, y - h * 0.7, x - w * 0.05, y - h * 0.5); ctx.bezierCurveTo(x + w * 0.3, y - h * 0.2, x + w * 0.5, y + h * 0.7, x + w, y + h); ctx.closePath(); ctx.fill(); };
  G.near(ctx, cam, 1.35, yS, flow, q => {
    G.hump(ctx, q, { prof: HA, peak: -420, light: L, lit: '#E2A077', lit2: '#C98260', shade: '#B0705A', shade2: '#8E5548', rs: 160, gh: 520, t: lt,
      shRipples: { d0: 30, d1: 560, rows: 11, flat: 0.45, flatY: 1600, speed: -9, col: '#8A5044', a: 0.45, colLit: '#D89A78', aLit: 0.3, thick: 6, amp: 7, len: 370, seed: 9, persp: 1.35 },
      rim: { col: '#FFD9AE', w: 6, ph: 1.2 } });
    const a1 = ['#A5674F'];
    for (const [x, d, s, sd] of [[-300, 70, 2.0, 21], [-160, 84, 1.7, 23], [52, 34, 1.7, 25], [388, 60, 1.5, 28], [120, 250, 1.8, 31]]) if (q.on(x)) wT(x, HA(x) + d, s, sd, ['#F0BE94', 0.3]);
    if (q.on(-20)) { G.brokenJug(ctx, { x: -34, y: HA(-34) + 142, s: 2.3, light: L, flip: 1 }); drift(-60, HA(-34) + 146, 78, 15, ...a1); }
    if (q.on(270)) G.coldHearth(ctx, { x: 268, y: HA(268) + 158, s: 1.9, light: L });
    for (const [x, d, s, sd] of [[-190, 20, 1.3, 41], [110, 24, 1.15, 43], [286, 22, 1.2, 45], [430, 40, 1.1, 47], [170, 260, 1.4, 49]]) if (q.on(x)) Z.tuft(ctx, Object.assign({ x, y: HA(x) + d, s, t: lt + sd * 0.2, light: L, seed: sd, n: 10, h: 58, sway: 1.7 }, gC));
    // gelecek yamacı: ışığa bakar
    G.hump(ctx, q, { prof: HB, peak: 1440, light: L, lit: '#EBAE7E', lit2: '#D28D66', shade: '#A9674E', rs: 200, gh: 600, t: lt,
      ripples: { d0: 26, d1: 640, rows: 13, flat: 0.5, flatY: 1640, speed: -10, col: '#B46F4C', a: 0.5, colLit: '#FFDDB2', aLit: 0.5, thick: 6, amp: 7, len: 360, seed: 19, persp: 1.35 },
      inside: c => G.fold(c, '#C5805C', 0.4, [1040, 1260], [[1000, 1380, 850, 1430, 820, 1550], [790, 1680, 640, 1750, 590, 2000]], 1),
      rim: { col: '#FFE6C2', w: 6, ph: 0.3 } });
    const b1 = ['#DA9870'];
    for (const [x, d, s, sd] of [[716, 44, 1.55, 35], [890, 130, 1.8, 37], [1096, 36, 1.8, 38], [1330, 60, 2.0, 40]]) if (q.on(x)) wT(x, HB(x) + d, s, sd, ['#7A3E30', 0.22]);
    if (q.on(1010)) { G.brokenJug(ctx, { x: 1236, y: HB(1236) + 170, s: 2.3, light: L, flip: -1 }); drift(1262, HB(1236) + 174, 80, 15, ...b1); }
    if (q.on(800)) G.coldHearth(ctx, { x: 1010, y: HB(1010) + 168, s: 2.0, light: L });
    for (const [x, d, s, sd] of [[570, 26, 1.1, 51], [700, 26, 1.25, 53], [850, 24, 1.15, 55], [980, 24, 1.3, 57], [1110, 26, 1.2, 59], [1270, 28, 1.4, 61], [780, 200, 1.4, 63]]) if (q.on(x)) Z.tuft(ctx, Object.assign({ x, y: HB(x) + d, s, t: lt + sd * 0.2, light: L, seed: sd, n: 10, h: 58, sway: 1.7 }, gC));
    // sırtlardan geçmişe doğru savrulan ince kum (alçak; yazı kutusunun altında)
    for (const [H, a, b, sd] of [[HA, -560, 520, 31], [HB, 700, 1640, 37]]) {
      K.sandVeil(ctx, { prof: x => H(x) + 8, x0: a, x1: b, t: lt + 1, k: 0.85, wind: -1, n: 18, h: 40, col: '#FFE2BC', a: 0.5, speed: 250, seed: sd, thK: 1.6, lenK: 1.2 });
      K.sandVeil(ctx, { prof: x => H(x) + 110, x0: a, x1: b, t: lt, k: 0.8, wind: -1, n: 18, h: 80, col: '#FFF0DC', a: 0.42, speed: 300, seed: sd + 2, thK: 1.6, lenK: 1.6 });
    }
    K.grains(ctx, { prof: x => Math.min(HA(x), HB(x)) + 44, x0: -500, x1: 1600, t: lt, n: 90, wind: -1, speed: 130, col: '#FBE0BC', a: 0.55, hop: 8, size: 1.2, seed: 3 });
  });
  // ---- en yakın alçak tepe: iri kalıntılar ----
  G.near(ctx, cam, 1.8, yS, flow, q => {
    G.hump(ctx, q, { prof: HC, peak: -2000, light: 1, lit: '#9A5C49', lit2: '#74443F', gh: 420, t: lt,
      ripples: { d0: 36, d1: 420, rows: 7, flat: 0.45, flatY: 1680, speed: -8, col: '#6E3F39', a: 0.45, thick: 7, amp: 9, len: 420, seed: 29, persp: 1.3 },
      rim: { col: '#FFCF9C', w: 7, ph: 0.9 } });
    const c1 = ['#92564A'];
    for (const [x, d, s, sd] of [[-190, 60, 2.7, 63], [196, 40, 2.2, 65], [700, 34, 2.2, 67], [1010, 50, 2.5, 70], [1390, 60, 2.7, 71]]) if (q.on(x, 260)) wT(x, HC(x) + d, s, sd, ['#F0BE94', 0.26]);
    if (q.on(20, 260)) { G.brokenJug(ctx, { x: 24, y: HC(24) + 110, s: 3.2, light: L, flip: -1 }); drift(60, HC(24) + 116, 110, 20, ...c1); }
    if (q.on(1200, 260)) G.coldHearth(ctx, { x: 1206, y: HC(1206) + 120, s: 2.9, light: L });
    for (const [x, d, s, sd] of [[-240, 30, 1.7, 73], [-90, 26, 1.5, 75], [290, 30, 1.6, 77], [420, 30, 1.5, 79], [620, 26, 1.6, 81], [780, 28, 1.7, 83], [960, 26, 1.6, 85], [1260, 26, 1.8, 87]]) if (q.on(x)) Z.tuft(ctx, { x, y: HC(x) + d, s, t: lt + sd * 0.17, light: L, seed: sd, n: 11, h: 62, sway: 1.8, col: '#6A5A33', colLit: '#C9A45C' });
  });
  // ---- köşeler (p≈2.1): kuru otlar, başakları dökülmüş ----
  G.near(ctx, cam, 2.1, 1920, flow, q => {
    for (const [x, y, s, n, sd] of [[-420, 1950, 2.7, 14, 21], [-60, 1965, 2.4, 13, 11], [230, 1950, 2.9, 15, 17], [560, 1985, 2.0, 11, 14], [860, 1955, 2.8, 14, 19], [1200, 1970, 2.4, 13, 23], [1490, 1950, 2.9, 15, 25]])
      if (q.on(x, 300)) Z.tuft(ctx, { x, y, s, t: lt + sd * 0.37, light: L, seed: sd, n, h: 108, spread: 74, col: '#5E4F2E', colLit: '#BF9A55', sway: 1.6, shadow: false, heads: 0.3, headCol: '#C9A668' });
  }, 0.35, 1920);
}

module.exports = {
  draw, camAt, T0,
  events: [{ t: 84.40, k: 'cut' }, { t: 86.35, k: 'flowerBend', sfx: 'none' }, { t: 87.35, k: 'camPast', sfx: 'whoosh' }, { t: 89.75, k: 'camFuture', sfx: 'whoosh' }],
};
