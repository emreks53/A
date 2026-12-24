// S07 (34.45–44.40) "O sözden daha meşhur şu söz var: (ardu'l-felâti mea'l-a'dâi fincânun / semmu'l-hiyâti mea'l-ahbâbi
// meydânun) hükmümüzü teyid ediyor."  Pasajın kendi iki temsili, tek kesintisiz kamera yolculuğuyla:
//   1) 34.45 geniş, beyaz-sıcak öğle çölü; yolcu asasıyla sırtta yalnız yürür (kamera onunla kayar: paralaks). 35.45 / 35.90 /
//      36.35 üç düşman atlı silueti sırtların ardından yükselir (kademeli grup; brief 35.10'dan +0,35: kesmeyle ≥1 sn kuralı).
//   2) 38.10 kamera yolcuya çapalı geri çekilir (38.10–38.92): ufuk çizgisi fincanın arka dudağına, bütün çöl fincanın ağzına
//      dönüşür. Porselen dudak ve iç duvar disk daha kadrajı keserken (38.22–38.62) ufkun çevresinden yükselir; fincan altın
//      halkasıyla 38.33'ten itibaren yakın kumulun sırtı ardından çıkar (çöl hiçbir karede çepersiz görünmez), 38.70 kulp açılır.
//   3) 39.25 kamera sağa, pusun içinde büyük bir kum tepesinin gölgesinde dik duran gümüş iğneye kayar (39.25–41.0) ve kesintisiz
//      iğne deliğine iter (41.0–42.6): delik bir pencere, içinde güneşli yeşil çayır; deliğin kenarları kadrajdan çıkınca çayır
//      kareyi doldurur: ağaç altında karşılıklı oturan iki dost (PAL, PAL2). 44.00 kuş çifti ağaca konar (çayır açılırken uçmakta
//      olan kuşların konuşu: yolculuk grubunun son adımı, grpStep — S08 kesmesine 0,4 sn).
// Dünyalar: D (fincandaki çöl; açılışta ekran) · O (dış dünya; 38.92'de ekranla 1:1) · M (iğne deliğindeki çayır; 42.6'da 1:1).
//   Kamera: lib_G3.LCam (katman ölçeği z^p). Çayır, göz ekran noktasına çapalı; ölçeği sm = exp(0.35·(ln z − 5.3)).
// Mana zemini: sahne boyunca ekranda duran yakın kumulun gölge yüzü (frontLayer); iğne deliğinden taşan çayır 41.65–42.45'te onu
//   yeşertir. Ön yamaçlar H1/H2a/H2b çaprazdır ve gerçek paralaksla kayar.
// Edep: bu aralıkta Allah'a dair söz yok; ışık huzmesi, hale, simge yok. Kamera göğe dönmez/kalkmaz: geri çekilme yolcuya,
//   itiş iğne deliğine çapalıdır (çapa ekranda sabit; kayma yatay; çayırda kamera hafifçe aşağı iner).
'use strict';
const C = require('../core');
const K = require('../kit');
const G = require('./lib_G3');
const Z = require('../zemin');
const F = G.F;
const { W, H } = C;
const TAU = Math.PI * 2;

const T0 = 34.45, T1 = 44.40;
const EV = { r: [35.45, 35.90, 36.35], reveal: 38.10, travel: 39.25, birds: 44.00 };
const RV = { z1: 38.92, rim0: 38.22, rim1: 38.62, rise0: 38.33, rise1: 39.06, h0: 38.70, h1: 39.12 };
const L = 1;
const HZ = '#F7F1E8';

// ================= D: fincanın içindeki çöl (açılışta ekran) =================
const YH = 380, FRD = 1932;                         // ağız elipsinin üst (ufuk) ve alt (ön dudak) kenarı, D'de
const CK = 0.32;                                   // ağız elipsi b/a (bakış açısı)
const DC = [540, (YH + FRD) / 2], BD = (FRD - YH) / 2, AD = BD / CK;
const CUPA = 210, CUPH = 376, S0 = AD / CUPA;       // fincan ağzı yarıçapı (O), yükseklik; D→O ölçek
// iç kamera: yavaş itme + sağa kayma (yolcuya doğru); 38.10'dan sonra da çok yavaş sürer
// iç kamera: yolcuyla aynı hızda sağa kayma (gerçek paralaks) + hafif itme + çok hafif iniş (göğe asla değil)
const WALKV = 44, WALK0 = 392;
const travX = lt => WALK0 + WALKV * lt;
function innerCam(lt) {
  return new C.Cam(512 + WALKV * lt, 960 + 6 * lt, 1.0 + 0.022 * lt);
}
const TRAV = { s: 0.6 };
const SUM = 606;
const ss3 = u => { u = C.clamp(u); return u * u * (3 - 2 * u); };
// yolcunun sırtı (barkan): zirve yolcunun altında; sağa doğru sırt izleyiciye iner, arkasındaki ışıklı yamaç kama olur
const CREST_D = Z.spline([[-2400, 1130], [-1300, 1060], [-560, 1016], [-120, 990], [220, 976], [470, 960], [SUM, 954], [760, 966], [900, 990], [1060, 1034], [1240, 1078], [1480, 1112], [2000, 1140], [3300, 1200]]);
const crestD = x => CREST_D(x) + 2.2 * Math.sin(x * 0.019 + 0.5);
const silhD = x => crestD(x) - (x < SUM ? Math.max(0, 4 * Math.sin(x * 0.011 + 1.3) + 1) : 82 * ss3((x - SUM) / 760) + 1);
const IR0 = { base: 468, items: [{ x: -700, w: 300, h: 40 }, { x: -200, w: 280, h: 52, a: 1.3 }, { x: 260, w: 300, h: 46 }, { x: 700, w: 280, h: 56, a: 1.4 }, { x: 1150, w: 300, h: 44 }, { x: 1650, w: 300, h: 54 }, { x: 2150, w: 300, h: 46 }] };
const IR1 = { base: 590, items: [{ x: -820, w: 280, h: 66, a: 1.4 }, { x: -320, w: 270, h: 74 }, { x: 140, w: 260, h: 62, a: 1.5, rs: 0.45 }, { x: 600, w: 280, h: 84, a: 1.5, rs: 0.42 }, { x: 1060, w: 260, h: 70 }, { x: 1560, w: 300, h: 80, a: 1.4 }, { x: 2060, w: 280, h: 66 }] };
const IR2 = { base: 722, items: [{ x: -760, w: 300, h: 92, a: 1.5 }, { x: -230, w: 270, h: 84 }, { x: 255, w: 250, h: 90, a: 1.6, rs: 0.45 }, { x: 640, w: 270, h: 112, a: 1.6, rs: 0.42 }, { x: 1090, w: 270, h: 96 }, { x: 1600, w: 300, h: 100, a: 1.5 }, { x: 2100, w: 300, h: 90 }] };
const IR3 = { base: 858, items: [{ x: -700, w: 320, h: 120, a: 1.5 }, { x: -170, w: 290, h: 110 }, { x: 150, w: 260, h: 132, a: 1.6, rs: 0.45 }, { x: 905, w: 280, h: 140, a: 1.7, rs: 0.42 }, { x: 1420, w: 300, h: 120 }, { x: 1960, w: 320, h: 126, a: 1.5 }] };
const IR4 = { base: 952, items: [{ x: -560, w: 330, h: 70, a: 1.4 }, { x: -60, w: 300, h: 64 }, { x: 330, w: 300, h: 58, a: 1.5, rs: 0.45 }, { x: 760, w: 310, h: 92, a: 1.6, rs: 0.42 }, { x: 1250, w: 300, h: 74 }, { x: 1760, w: 320, h: 80 }] };
// diziler fincanın ağız elipsini (D'de x ≈ −1885…2965) iki yandan taşar: son kumulun gölge yüzü disk içinde dik kesilmesin
for (const [R, w, h] of [[IR0, 300, 48], [IR1, 280, 72], [IR2, 290, 96], [IR3, 300, 124], [IR4, 310, 76]]) {
  const a = R.items[0].x, b = R.items[R.items.length - 1].x;
  R.items = [3, 2, 1].map(k => ({ x: a - 480 * k - 30 * (k % 2), w, h: h * (1 - 0.14 * (k % 2)), a: 1.5 })).filter(d => d.x > -2700).concat(R.items, [1, 2, 3].map(k => ({ x: b + 490 * k + 26 * (k % 2), w, h: h * (1 - 0.16 * (k % 2)), a: 1.5, rs: 0.42 })).filter(d => d.x < 3700));
}
const P_IR2 = K.duneProfile(IR2), P_IR3 = K.duneProfile(IR3);
const RIDERS = [
  { t: EV.r[0], x: 150, row: 3, s: 0.62, dir: 1, col: '#5A4954', ph: 0.3 },
  { t: EV.r[1], x: 905, row: 3, s: 0.58, dir: -1, col: '#5C4B56', ph: 1.7 },
  { t: EV.r[2], x: 640, row: 2, s: 0.44, dir: -1, col: '#76646F', ph: 2.9 },
];
const RISE = 0.95, TIP = 134;   // çıkış süresi; mızrak ucunun yerel yüksekliği
function drawRider(ctx, R, t, lt) { // sırtın ardındaki yokuşu tırmanıp zirveye çıkar: önce mızrak ucu, sonra binici, en son at (kumul önde çizildiği için örter)
  const a = t - R.t; if (a <= 0) return;
  const prof = R.row === 3 ? P_IR3 : P_IR2, u = C.clamp(a / RISE), e = 1 - Math.pow(1 - u, 1.8);
  const run = 62 * R.s * 1.6, dist = run * e + 9 * a, rx = R.x - R.dir * (run - 2) + R.dir * dist;
  const y0 = prof(R.x) + 3 + TIP * R.s, y = C.lerp(y0, prof(rx) + 3, e);
  G.rider(ctx, { x: rx, y: Math.max(y, prof(rx) + 3), s: R.s, dir: R.dir, col: R.col, t: lt * 1.6, ph: R.ph, step: dist / (30 * R.s) + R.ph });
}
// sırttan savrulan ince kum: iki ucu da sıfıra incelen, tabanı sırt eğrisine oturan mercekler (rüzgâr sağdan). f: sırt çizgisi (x → y)
function crestWisps(ctx, f, cx, k, lt, col, sd) {
  for (let j = 0; j < 3; j++) {
    const ph = (lt * (0.42 + 0.11 * j) + C.hash(sd + cx * 0.001 + j)) % 1, a = 0.42 * k * Math.sin(Math.PI * ph), len = 90 * (0.4 + ph), N = 14; if (a < 0.01) continue;
    const up = [], lo = [], off = 16 * j;
    for (let i = 0; i <= N; i++) { const u = i / N, x = cx - off - len * u, b = f(x) - (1.5 + 3 * j) * u * (0.6 + ph), w = (1.1 + 0.5 * j) * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.7)), 1.1); up.push([x, b - w * 1.5]); lo.push([x, b + w * 0.4]); }
    ctx.fillStyle = C.rgba(col, a); ctx.beginPath(); ctx.moveTo(up[0][0], up[0][1]); for (const p of up) ctx.lineTo(p[0], p[1]); for (let i = N; i >= 0; i--) ctx.lineTo(lo[i][0], lo[i][1]); ctx.closePath(); ctx.fill();
  }
}
// iç dünya. det: ayrıntı görünürlüğü (ölçek küçülünce ince dokular söner; bant geçişinde parlak çizgi kalmaz)
// vis: D ekranında görünen x aralığı (çizim maliyeti: görünmeyen tepe öğeleri çizilmez); st: profil adımı (D küçülünce iri)
function drawInner(ctx, t, lt, det, vis = [-200, 1280], st = 5) {
  const ic = innerCam(lt);
  const X0 = -2200, X1 = 3300;
  const vr = p => { const zz = 1 + (ic.z - 1) * p, mx = 540 + (ic.x - 540) * p; return [mx + (vis[0] - 540) / zz - 80, mx + (vis[1] - 540) / zz + 80]; };
  const cull = (o, p) => { const r = vr(p); return Object.assign({}, o, { items: o.items.filter(d => d.x + d.w * 3.3 > r[0] && d.x - d.w * 3.3 < r[1]), x0: Math.max(X0, r[0]), x1: Math.min(X1, r[1]), step: st }); };
  // ufkun ardı (ağız elipsinin üst yayı = ufuk): pus
  { const g = ctx.createLinearGradient(0, YH - 4, 0, YH + 90); g.addColorStop(0, '#D2C9D8'); g.addColorStop(1, HZ); ctx.fillStyle = g; ctx.fillRect(X0, YH - 300, X1 - X0, 500); }
  ic.layer(ctx, 0.08, () => {
    K.dunes(ctx, Object.assign({ lit: '#E6DEDF', shade: '#DAD0D7', light: L, bottom: 2600 }, cull(IR0, 0.08)));
    K.fog(ctx, { y: YH + 6, h: 110, col: HZ, a: 0.9, t: lt, speed: 4, dir: -1, n: 6, seed: 3, x0: X0, x1: X1 });
    
  });
  ic.layer(ctx, 0.18, () => {
    K.dunes(ctx, Object.assign({ lit: '#EDDDCB', shade: '#DDC7B8', light: L, bottom: 2600, t: lt, crest: { a: 0.25, len: 60, col: '#FBF3E8', n: 3, th: 1.8, rate: 0.35 }, wind: -1 }, cull(IR1, 0.18)));
    K.fog(ctx, { y: 552, h: 100, col: HZ, a: 0.82, t: lt, speed: 6, dir: -1, n: 7, seed: 6, x0: X0, x1: X1 });
    // sıcak pus (serap): ince, dalgalı, yavaş kayan açık çizgiler
    if (det > 0.05) {
      ctx.lineCap = 'round';
      for (let i = 0; i < 12; i++) {
        const r1 = C.hash(i * 3.1 + 1), r2 = C.hash(i * 5.7 + 2), r3 = C.hash(i * 9.3 + 4);
        const span = X1 - X0, x = X0 + ((r1 * span + lt * (16 + 12 * r2)) % span), y = 612 + r2 * 60, len = 90 + 170 * r3;
        ctx.strokeStyle = C.rgba('#FFFDF7', det * 0.55 * (0.55 + 0.45 * Math.sin(lt * 1.3 + i))); ctx.lineWidth = 2.2;
        ctx.beginPath(); for (let k = 0; k <= 10; k++) { const xx = x + len * k / 10, yy = y + Math.sin(k * 0.9 + lt * 2.4 + i) * 1.8; if (k === 0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy); } ctx.stroke();
      }
    }
  });
  ic.layer(ctx, 0.32, () => {
    drawRider(ctx, RIDERS[2], t, lt);
    K.dunes(ctx, Object.assign({ lit: '#F2D6B2', shade: '#DFB797', light: L, bottom: 2600, t: lt, crest: { a: 0.35, len: 90, col: '#FCEEDC', n: 4, th: 2.2, rate: 0.42 }, wind: -1 }, cull(IR2, 0.32)));
    K.fog(ctx, { y: 688, h: 96, col: HZ, a: 0.7, t: lt, speed: 8, dir: -1, n: 7, seed: 9, x0: X0, x1: X1, wa: 0.7 });
  });
  ic.layer(ctx, 0.55, () => {
    drawRider(ctx, RIDERS[0], t, lt); drawRider(ctx, RIDERS[1], t, lt);
    K.dunes(ctx, Object.assign({ lit: '#F3CEA0', shade: '#D9A47C', light: L, bottom: 2600, t: lt, ripples: { n: 3, a: 0.26 * det, speed: 0.4, amp: 3 }, crest: { a: 0.45, len: 120, col: '#FCEBD5', n: 5, th: 2.8, rate: 0.5 }, wind: -1 }, cull(IR3, 0.55)));
    K.fog(ctx, { y: 826, h: 90, col: HZ, a: 0.62, t: lt, speed: 11, dir: -1, n: 8, seed: 12, x0: X0, x1: X1, wa: 0.7 });
  });
  ic.layer(ctx, 0.75, () => {
    K.dunes(ctx, Object.assign({ lit: '#F1C695', shade: '#D49870', light: L, bottom: 2600, t: lt, ripples: { n: 3, a: 0.3 * det, speed: 0.4, amp: 3 }, crest: { a: 0.5 * det, len: 130, col: '#FCE8CF', n: 5, th: 3, rate: 0.5 }, wind: -1 }, cull(IR4, 0.75)));
    K.fog(ctx, { y: 920, h: 84, col: HZ, a: 0.5, t: lt, speed: 13, dir: -1, n: 8, seed: 15, x0: X0, x1: X1, wa: 0.7 });
  });
  // ---- yolcunun sırtı (p=1): ışıklı rüzgâr yamacı (kama) + gölgedeki büyük kayma yüzü (MANA BANDI) ----
  ic.layer(ctx, 1.0, () => {
    const bot = 2700;
    const top = new C.Path2D(); top.moveTo(X0, bot); for (let x = X0; x <= X1; x += 6) top.lineTo(x, silhD(x)); top.lineTo(X1, bot); top.closePath();
    ctx.fillStyle = '#F0BE88'; ctx.fill(top);
    ctx.save(); ctx.clip(top);
    ctx.strokeStyle = C.rgba('#D99A68', 0.5 * det); ctx.lineWidth = 2.2; ctx.lineCap = 'round';
    for (let k = 1; k <= 4; k++) { ctx.beginPath(); for (let x = SUM + 40; x <= 1500; x += 8) { const f = k / 5; const y = silhD(x) + (crestD(x) - silhD(x)) * f + Math.sin(x * 0.03 + lt * 0.9 + k * 1.7) * 2 * f; if (x === SUM + 40) ctx.moveTo(x, y); else ctx.lineTo(x, y); } ctx.stroke(); }
    ctx.restore();
    const face = new C.Path2D(); face.moveTo(X0, bot); for (let x = X0; x <= X1; x += 6) face.lineTo(x, crestD(x)); face.lineTo(X1, bot); face.closePath();
    ctx.fillStyle = C.mix(FACE0, '#A9715F', 0.8 * C.ss((t - EV.reveal) / 0.34)); ctx.fill(face);   // çöl küçülürken yakın kumuldan tonca ayrılır (ona yapışmaz);   // biçim ve dalgacıklar ön yüz katmanında (frontLayer) çizilir
    // sırt çizgisinde savrulan ince kum (rüzgâr sağdan)
    for (const [cx, k] of [[SUM + 6, 0.8], [140, 0.5], [880, 0.55]]) crestWisps(ctx, x => crestD(x) - 1, cx, k, lt, '#FBE3C4', 1);
    // yolcunun öğle gölgesi (kısa) ve ardındaki ayak izleri
    const tx = travX(lt), ty = crestD(tx);
    ctx.fillStyle = C.rgba('#A0664C', 0.55);
    for (let x = WALK0 - 220; x < tx - 12; x += 11.3) { const k = Math.round((x - WALK0) / 11.3); ctx.beginPath(); ctx.ellipse(x, crestD(x) - 1.2 + (k % 2) * 1.5, 3.3, 1.2, 0, 0, TAU); ctx.fill(); }
    const slope = (crestD(tx + 8) - crestD(tx - 8)) / 16;
    F.standing(ctx, { x: tx, y: ty + 1.5, s: TRAV.s, dir: 1, light: L, walk: F.walkPhase(tx - WALK0, TRAV.s), staff: true, lean: slope * 0.35, haze: [HZ, 0.04] });
  });
}

// ================= O: dış dünya =================
// Fincan, dış sırtın düz üst yüzüne ağzına dek gömülü durur (ağız = kum yüzeyinde bir elips); sırtın ön kenarı ağzın altında
// ağzın ön yayını izleyen bir çanak çizer. Fincan yükselirken çanak dolar (kum oturur), tabak düz sırta oturur.
let CREST = 966;                                     // dış sırtın ön kenarı (ağız merkezi hizası)
// fincanın çevresinde dalgasız (ağız yayına tam oturur), uzakta hafif dalgalı
const crestBase = x => CREST + 4 * Math.sin(x * 0.0047 + 0.9) + 2 * Math.sin(x * 0.017 + 0.3);
const crestO = crestBase;
const plateauBack = x => CREST - 62 + 9 * Math.sin(x * 0.0046 + 2.1) + 3 * Math.sin(x * 0.017);
const NEEDLE = { x: 1180, top: 364, bot: 1060, w: 25, eyeY: 446, eyeW: 10.8, eyeH: 86 };
const EYE = [NEEDLE.x, NEEDLE.eyeY];
// iç dünya haritası: kum elipsi merkezi + (D - DC)·(kum a / AD)
let TDS = null, M_PRE = null, MY_FIN = null;
function init() {
  const ic = innerCam(EV.reveal - T0);
  const tx = travX(EV.reveal - T0); const [sx, sy] = ic.toScreen(tx, crestD(tx) - 60 * TRAV.s, 1);   // çapa: yolcunun göğsü
  TDS = [sx, sy];
  M_PRE = [TDS[0] - (TDS[0] - DC[0]) / S0, TDS[1] - (TDS[1] - DC[1]) / S0];
  const probe = { x: 0, y: 0, a: CUPA, h: CUPH, k: CK };
  const S = G.saucerGeom(probe);
  MY_FIN = CREST + 1 - (S.y + S.B * 0.985 + S.th * 0.62);
}
const SKY_O = [[0, '#7DB2DA'], [0.14, '#9FC6E2'], [0.27, '#CADDE9'], [0.36, '#ECEEEA'], [0.46, '#F5EFE6'], [0.62, '#E9DCD5'], [1, '#D8C6C2']];
// uzak lila sırtlar (p=0.15): açılışta iç ufkun üstünde, son karede fincanın ardında
const OF1 = C.ridgeFn(600, 70, 21, { freq: 0.0034, waves: 3, bumps: [[-60, 220, 46], [300, 260, 30], [760, 300, 52]] });
const OD2 = { base: 900, items: [{ x: -620, w: 300, h: 80 }, { x: -120, w: 280, h: 92, a: 1.4 }, { x: 330, w: 300, h: 76 }, { x: 760, w: 260, h: 84, a: 1.5 }, { x: 1250, w: 300, h: 80 }, { x: 1750, w: 300, h: 90 }] };
// omuz: iğnenin hemen ardında yükselen gölgeli büyük kum tepesi (p=0.95). İğneye itişte iğnenin çevresini (ve bandı) koyu tutar.
const SHP = 0.95;
const SHX = 1440;
const SH = Z.spline([[-2600, 1010], [-300, 990], [40, 950], [320, 880], [580, 772], [820, 622], [1010, 480], [1180, 372], [1320, 316], [SHX, 298], [1580, 318], [1800, 404], [2080, 560], [2420, 740], [2900, 880], [3600, 960]]);
const shoulder = x => SH(x) + 3 * Math.sin(x * 0.011 + 1.2);
const shoulderLit = x => shoulder(x) - 26 * ss3((x - 420) / 420) * (1 - ss3((x - SHX + 150) / 150)) - 1.5;

function cupState(t) {
  const rk = C.ss((t - RV.rim0) / (RV.rim1 - RV.rim0));
  const up = C.easeInOut(C.clamp((t - RV.rise0) / (RV.rise1 - RV.rise0)));
  const hk = t < RV.h0 ? 0 : G.easeSettle((t - RV.h0) / (RV.h1 - RV.h0), 1.4);
  const y = C.lerp(M_PRE[1] - 0.145 * CUPH * rk, MY_FIN, up);   // kum yerinde durur, çeper onun çevresinde yükselir
  return { x: M_PRE[0], y, a: CUPA, h: CUPH, k: CK, L, sx: -1, rimK: rk, handle: hk, up };
}

// ================= kamera =================
// 34.45–38.10: dış kamera sabit (z = S0, ekran = D); iç kamera itme+kayma. 38.10–38.92: yolcuya çapalı geri çekilme z: S0→1.
// 38.92–: iğne gözüne çapa; ekran x'i 872→470 (39.25–41.0), ln z Hermite (kayma sırasında yavaş, itişte hızlanır, çayırda yavaşlar)
const JK = [[RV.z1, 0, 0], [39.25, 0.012, 0.025], [40.5, 0.05, 0.03], [41.0, 0.12, 0.6], [41.85, 3.2, 3.9], [42.6, 5.3, 0.7], [44.4, 5.72, 0.1]];
const JEND = 5.3, KM = 0.35, EYE_S = [470, NEEDLE.eyeY];
// iğne gözünün ekran x'i: 38.92'de durgun, fincana bakarken yavaşça sağa kayma, 39.25'te yolculuk (hızlanıp yavaşlayarak oturur)
const SXK = [[RV.z1, NEEDLE.x, 0], [39.25, NEEDLE.x - 26, -70], [40.15, NEEDLE.x - 420, -520], [41.0, EYE_S[0], -12], [44.4, EYE_S[0] - 10, 0]];
function camAt(lt) {
  const t = T0 + lt;
  if (!TDS) init();
  if (t < RV.z1) {
    const e = t < EV.reveal ? 0 : C.camEase((t - EV.reveal) / (RV.z1 - EV.reveal));
    const z = Math.exp(Math.log(S0) * (1 - e));
    return { cam: new G.LCam(TDS[0], TDS[1], TDS[0], TDS[1], z), z, lnz: Math.log(z), E: null, phase: t < EV.reveal ? 0 : 1 };
  }
  const lnz = G.herm(JK, t), z = Math.exp(lnz);
  // 38.92–39.25 fincana çok yavaş yaklaşma (sağa hafif kayma); 39.25–41.0 iğneye yatay kayma (camEase)
  const sx = G.herm(SXK, t);
  const cam = new G.LCam(EYE[0], EYE[1], sx, EYE[1], z);
  return { cam, z, lnz, E: [sx, EYE[1]], phase: 2 };
}

// ================= M: iğne deliğindeki çayır =================
const SKY_M = [[0, '#86BEE4'], [0.18, '#A9D0EA'], [0.33, '#DCEBEF'], [0.44, '#F4F1E4']];
const HZM = '#EEF2EA';
const FARM = C.ridgeFn(690, 50, 12, { freq: 0.003, waves: 3, bumps: [[160, 260, 36], [900, 300, 44]] });
const TEAL = { base: 764, items: [{ x: -560, w: 300, h: 56 }, { x: -20, w: 280, h: 70, a: 1.4 }, { x: 520, w: 300, h: 52 }, { x: 1010, w: 280, h: 68 }, { x: 1520, w: 300, h: 58 }] };
const HILLS = { base: 846, items: [{ x: -420, w: 330, h: 70, a: 1.4 }, { x: 160, w: 330, h: 82, a: 1.5, rs: 0.45 }, { x: 780, w: 340, h: 72 }, { x: 1300, w: 330, h: 84, a: 1.5 }] };
const browY = x => 950 + 0.00022 * (x - 520) * (x - 520) + 3 * Math.sin(x * 0.008 + 1.0);
const knollTop = x => browY(x) - 52 + 0.00006 * (x - 520) * (x - 520) + 3 * Math.sin(x * 0.011 + 0.5);
const TREE = { x: 424, y: 926, s: 1.34, seed: 5 };
const FR = [{ x: 540, y: 940, dir: 1, pal: 'PAL' }, { x: 690, y: 940, dir: -1, pal: 'PAL2' }];
// kuşlar sağdan, güneşin çok altından (uzak tepelerin üstünden) süzülür; ağacın sağ dalına konar (dal salınımını izler)
const BIRDS = [{ land: EV.birds, from: [1300, 548], u: 0.9, s: 1.2, ph: 0 }, { land: EV.birds + 0.16, from: [1390, 600], u: 0.58, s: 1.1, ph: 0.4 }];
let PERCH = [[660, 690], [620, 694]];   // ağacın yan dalı (G.tree döndürür; dal salınımını izler)
const BIRD_FLY = 2.0;
function birdAt(B, t) {
  const fly = BIRD_FLY, u = C.clamp((t - (B.land - fly)) / fly);
  const e = 1 - Math.pow(1 - u, 1.7), to = PERCH[B.u > 0.8 ? 0 : 1];
  const x = C.lerp(B.from[0], to[0], e), y = C.lerp(B.from[1], to[1], e) - Math.sin(Math.PI * e) * 34 + Math.sin(t * 3 + B.ph) * 2 * (1 - u);
  const k = C.clamp((t - B.land + 0.06) / 0.3);
  const hop = k > 0 && k < 1 ? -Math.sin(Math.PI * k) * 5 : 0;
  return { x, y: y + hop, k: G.ss(k) };
}
// mc: LCam (çayır dünyası, E çapası). Ön plan katmanı yaklaşırken bandın altında tutulur (yakın nesne kadraj dışından girer).
function meadowWorld(ctx, t, lt, mc) {
  const X0 = -1400, X1 = 2500;
  mc.layer(ctx, 0, () => C.sky(ctx, SKY_M, -300, 1100));
  mc.layer(ctx, 0.03, () => { C.sunDisc(ctx, 868, 250, 150, 'rgba(0,0,0,0)', '#FFF6DE', 3.0, 0.4); C.sunDisc(ctx, 868, 250, 42, '#FFFCF0', '#FCEBC4', 4.2, 0.6); });
  mc.layer(ctx, 0.06, () => K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 6, cloudCol: '#FFFFFF', clouds: [[30, 150, 300, 20, 0.9], [120, 186, 170, 13, 0.75], [560, 96, 250, 18, 0.85], [680, 126, 120, 10, 0.6], [380, 440, 280, 12, 0.5], [-40, 520, 200, 10, 0.45]] }));
  mc.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, FARM, X0, X1, 2400, '#BFC0DE', '#E4E7EC', 620, 760);
    K.fog(ctx, { y: 672, h: 120, col: HZM, a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 3, x0: X0, x1: X1 });
  });
  mc.layer(ctx, 0.2, () => {
    K.dunes(ctx, Object.assign({ lit: '#A6CCBF', shade: '#94BCB2', light: L, bottom: 2400, x0: X0, x1: X1 }, TEAL));
    for (const [x, s, sd] of [[60, 0.2, 1], [92, 0.26, 2], [126, 0.18, 3], [880, 0.22, 4], [912, 0.17, 5], [1180, 0.2, 6]]) K.palm(ctx, { x, y: TEAL.base - 46 + (sd % 3) * 4, s, h: 250, t: lt, flat: true, col: '#8DB3A9', seed: sd, sway: 0.6, lean: 0.06 * (sd % 2 ? 1 : -1) });
    K.fog(ctx, { y: 738, h: 100, col: HZM, a: 0.8, t: lt, speed: 7, dir: -1, n: 6, seed: 5, x0: X0, x1: X1 });
  });
  mc.layer(ctx, 0.36, () => {
    K.dunes(ctx, Object.assign({ lit: '#92C784', shade: '#78AF71', light: L, bottom: 2400, x0: X0, x1: X1 }, HILLS));
    K.fog(ctx, { y: 820, h: 84, col: HZM, a: 0.6, t: lt, speed: 10, dir: -1, n: 6, seed: 8, x0: X0, x1: X1, wa: 0.6 });
  });
  mc.layer(ctx, 0.6, () => {
    const pl = new C.Path2D(); pl.moveTo(X0, 2400); for (let x = X0; x <= X1; x += 10) pl.lineTo(x, 900 + 9 * Math.sin(x * 0.006 + 2)); pl.lineTo(X1, 2400); pl.closePath();
    ctx.fillStyle = '#84C272'; ctx.fill(pl);
    ctx.save(); ctx.clip(pl);
    K.rippleField(ctx, { x0: X0, x1: X1, y0: 912, y1: 1040, rows: 5, t: lt, speed: -4, col: '#6DAE61', a: 0.5, thick: 2, amp: 2, len: 220, seed: 3, persp: 1.2 });
    ctx.restore();
    G.tree(ctx, { x: 24, y: 914, s: 0.4, t: lt, light: L, seed: 7, haze: [HZM, 0.3], lod: 1 });
    G.tree(ctx, { x: 968, y: 916, s: 0.34, t: lt + 1, light: L, seed: 9, haze: [HZM, 0.35], lod: 1 });
    G.tree(ctx, { x: 1086, y: 908, s: 0.26, t: lt + 2, light: L, seed: 11, haze: [HZM, 0.4], lod: 1 });
  });
  // ---- tepecik: ışıklı üst yüz (dostların yeri), gölgedeki ön yüz (ön yüz katmanıyla AYNI ekran degradesi: dikişsiz) ----
  mc.layer(ctx, 1.0, () => {
    const top = new C.Path2D(); top.moveTo(X0, 3200); for (let x = X0; x <= X1; x += 6) top.lineTo(x, knollTop(x)); top.lineTo(X1, 3200); top.closePath();
    ctx.fillStyle = '#7CC069'; ctx.fill(top);
    ctx.save(); ctx.clip(top);
    Z.slopeRipples(ctx, { prof: knollTop, x0: -300, x1: 1400, d0: 8, d1: 60, rows: 4, flat: 0, t: lt, speed: -3, col: '#5EA855', a: 0.5, thick: 3, amp: 3, len: 200, seed: 6, persp: 1 });
    ctx.fillStyle = C.rgba('#4D8F4E', 0.55); ctx.beginPath(); ctx.ellipse(TREE.x + 70, TREE.y + 12, 340, 24, 0.03, 0, TAU); ctx.fill(); ctx.restore();
    const face = new C.Path2D(); face.moveTo(X0, 3200); for (let x = X0; x <= X1; x += 6) face.lineTo(x, browY(x)); face.lineTo(X1, 3200); face.closePath();
    ctx.fillStyle = '#A5D682'; ctx.save(); ctx.translate(0, -4); ctx.fill(face); ctx.restore();   // sırtta ince ışık
    // iğne kadrajdayken delikten görünen zemin, öne yayılan çimden bir ton açıktır (iki ayrı yer); delik açılınca aynı tona iner (dikişsiz)
    const far = 0.62 * (1 - ss3((t - 42.14) / 0.26));
    ctx.save(); ctx.clip(face); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = faceGrad(ctx, far > 0 ? GREEN.map(([y, c]) => [y, C.mix(c, '#63A765', far)]) : GREEN); ctx.fillRect(0, 0, W, H); ctx.restore();
    const pr = G.tree(ctx, { x: TREE.x, y: TREE.y, s: TREE.s, t: lt, light: L, seed: TREE.seed, perchSide: 1 }); PERCH = [pr.perch, pr.perch2];
    for (const f of FR) F.seated(ctx, { x: f.x, y: f.y, s: 1.2, dir: f.dir, light: L, pal: F[f.pal], breathe: lt + (f.dir > 0 ? 0.4 : 1.9), headTilt: f.dir > 0 ? 0.04 : 0.08 });
    // tepecikte küçük otlar ve çiçekler (dostların çevresi)
    for (const [x, d, k, sd] of [[-40, 30, 0.62, 1], [150, 26, 0.7, 2], [262, 40, 0.55, 3], [806, 36, 0.6, 4], [905, 30, 0.72, 5], [1050, 34, 0.6, 6]]) Z.tuft(ctx, { x, y: knollTop(x) + d, s: k, t: lt + sd * 0.4, light: L, seed: sd, n: 9, h: 60, col: '#3C8F4B', colLit: '#A3D67E', shadow: false });
    for (const [x, d, k, sd] of [[90, 44, 0.42, 1], [206, 30, 0.36, 2], [300, 50, 0.4, 3], [850, 44, 0.42, 4], [768, 30, 0.34, 5], [960, 48, 0.44, 6]]) Z.flower(ctx, { x, y: knollTop(x) + d, s: k, stem: 46, t: lt + sd, light: L, seed: sd, pet: sd % 3 ? '#FFFFFF' : '#F9C7D3', petSh: sd % 3 ? '#E6DAE2' : '#EDA3B6', leaf: '#3C8F4B', leafLit: '#8CCB72' });
    for (const B of BIRDS) { if (t < B.land - BIRD_FLY) continue; const b = birdAt(B, t); G.songbird(ctx, { x: b.x, y: b.y, s: B.s, dir: -1, k: b.k, t: t + B.ph, flap: 6.5 }); }
  });
}
function meadowCam(t, cm) {
  // çayır kamerası: iğne gözü ekran noktası E'ye çapalı; ölçek sm = exp(KM·(ln z − JEND)) (pencere içeriği çerçeveden yavaş büyür)
  const sm = Math.exp(KM * (cm.lnz - JEND));
  const drift = 34 * Math.max(0, t - 42.3);
  return new G.LCam(EYE_S[0] + drift, EYE_S[1] + 1.6 * drift, cm.E[0], cm.E[1], sm);
}

// ================= ÖN KATMAN: üç dünyanın önünde duran yakın kumul (mana yazısının zemini) =================
// Ekranda yerini korur; ardındaki her şey (fincana dönüşen çöl, iğne, çayır) onun kavisli sırtının üstünde olup biter.
//   34.45–38.10  sırtı, yolcunun üzerinde yürüdüğü sırtın ta kendisidir (iç kamera ile aynı hareket).
//   38.10–38.92  çöl küçülüp uzaklaşırken bu yüz yerinde kalır; sırtı dış dünyanın yakın kumuluna döner (fincan ardından yükselir).
//   39.25–41.0   yolculukla birlikte gerçek paralaksla kayar (p 1.1 / 1.3 / 1.7 / 2.1).
//   41.65–42.45  iğne deliğinden taşan çayır, bu yüzün üstüne yayılır: kum yeşerir, otlar ve çiçekler açılır.
const FACE0 = '#86595F';
const SAND = [[930, '#86595F'], [1010, '#86595F'], [1150, '#845559'], [1320, '#8E5F5B'], [1520, '#A36E5E'], [1760, '#B47C62']];
const GREEN = [[930, '#2C6049'], [1010, '#2C6049'], [1150, '#2F644B'], [1320, '#376F50'], [1520, '#3F7D55'], [1760, '#48895A']];
function faceGrad(ctx, S) { const a = S[0][0], b = S[S.length - 1][0], g = ctx.createLinearGradient(0, a, 0, b); for (const [y, c] of S) g.addColorStop((y - a) / (b - a), c); return g; }
const FXK = [[T0, 512, WALKV], [EV.reveal, 512 + WALKV * (EV.reveal - T0), WALKV], [RV.z1, 700, 14], [T1, 712, 0]];
const FZK = [[T0, 1, 0.022], [EV.reveal, 1 + 0.022 * (EV.reveal - T0), 0.022], [RV.z1, 0.95, 0], [41.0, 0.985, 0.05], [41.9, 1.1, 0.17], [42.6, 1.19, 0.06], [T1, 1.25, 0.03]];
const smoothPlus = u => (u <= 0 ? 0 : u < 1 ? u * u / 2 : u - 0.5);
function frontCam(t) {
  const x = G.herm(FXK, t) + (t > RV.z1 ? 1.1 * (NEEDLE.x - G.herm(SXK, t)) : 0) + 34 * smoothPlus(t - 41.4), z = G.herm(FZK, t);
  const ya = t < EV.reveal ? 960 + (20 - 6 * (t - T0)) * z : C.lerp(960 + (20 - 6 * (EV.reveal - T0)) * 1.0803, 960, ss3((t - EV.reveal) / 0.8));
  return { x, z, ya };
}
const FCR = Z.spline([[-900, 900], [-300, 930], [60, 962], [330, 990], [590, 999], [840, 986], [1010, 946], [1170, 916], [1290, 930], [1420, 968], [1600, 984], [1800, 962], [2000, 926], [2300, 900], [2900, 940]]);
// ön yamaçlar: H1 (p 1.3) sağda yükselir, tepesi yolculukta önden geçer, iğnede soldan iner; H2a/H2b (p 1.7) çapraz karşı yönde
const H1 = Z.spline([[-600, 1850], [-200, 1748], [200, 1628], [560, 1510], [900, 1396], [1180, 1328], [1400, 1312], [1580, 1330], [1800, 1392], [2060, 1482], [2360, 1566], [2800, 1640], [3300, 1680]]);
const H2a = Z.spline([[-900, 1470], [-420, 1490], [-160, 1534], [80, 1602], [340, 1690], [620, 1782], [960, 1876], [1400, 1960], [2200, 2060], [4200, 2100]]);
const H2b = Z.spline([[600, 2080], [1300, 2010], [1660, 1950], [1980, 1862], [2280, 1748], [2560, 1622], [2800, 1530], [3060, 1486], [3300, 1500], [3800, 1600]]);
const REG0 = 62;                                     // delik yarı genişliği bu boya gelince çayır taşmaya başlar
function regionOf(cm, ridge) { // çayırın ön yüze yayılan alanı (ekran): deliğin tam altındaki sırttan başlar, iki yana ve aşağı açılır
  if (!cm.E) return null; const ew = cm.z * NEEDLE.eyeW / 2; if (ew <= REG0) return null;
  const rx = ew * 1.02 + (ew - REG0) * 0.64, ry = (ew - REG0) * 1.45; return { x: cm.E[0], y: ridge(cm.E[0]) - 2, rx, ry, full: ((620 / rx) ** 2 + (980 / ry) ** 2) < 0.8 };
}
// kenar: hafif dalgalı; sırt çizgisi boyunca iki yana incelerek uzar (köşeli bitmez)
const regR = (R, a) => 1 + 0.022 * Math.sin(a * 5 + 1) + 0.014 * Math.sin(a * 11 + 2.2) + 0.2 * Math.exp(-((Math.sin(a) / 0.34) ** 2));
// iğnenin dibine yığılan kum: yakın kumulun sırtında, iğneyle birlikte yer değiştiren alçak kabarık (dünya x → yükseklik)
function pileOf(t, cm, fc) {
  if (!cm.E || t < 39.8 || t > 42.3) return null;
  const hw = cm.z * NEEDLE.w * 0.55 / fc.z, wx = fc.x + (cm.E[0] - 540) / fc.z, A = Math.min(26, 5 + hw * 0.2) * ss3((t - 39.9) / 0.7) * (1 - ss3((t - 41.95) / 0.3)), c = hw * 0.62, w = hw * 0.5 + 15;
  return x => A * (0.86 * Math.exp(-(((x - wx + c + 5) / (w * 1.15)) ** 2)) + Math.exp(-(((x - wx - c) / w) ** 2)));   // iki kolun dibinde birer yığın
}
const FCRP = (t, cm, fc) => { const p = pileOf(t, cm, fc); return p ? x => FCR(x) - p(x) : FCR; };
function regionK(R, sx, sy) { const dx = (sx - R.x) / R.rx, dy = (sy - R.y) / R.ry; return (1 - Math.hypot(dx, dy)) * R.rx; }   // kenardan içeri uzaklık (px)
function visIn(q, pad = 60) { return (x, y, len) => { const [sx, sy] = q.toS(x, y); return sx > -len * q.zz * 0.6 - pad && sx < W + len * q.zz * 0.6 + pad && sy < H + 40; }; }
function humpV(ctx, q, o) { // görünen aralıkla sınırlı yamaç
  const x0 = q.toW(-30), x1 = q.toW(W + 30), v = visIn(q), R = r => r && Object.assign({ x0: -900, x1: 3600, vis: v }, r);
  Z.hump(ctx, Object.assign({}, o, { x0, x1, bottom: 2700, ripples: R(o.ripples), shRipples: R(o.shRipples), rim: o.rim && Object.assign({ f: x => 0.45 + 0.4 * Math.sin(x * 0.0052 + (o.rim.ph || 0)) }, o.rim, { x0: x0 - 200, x1: x1 + 200 }) }));
}
const on = (q, x, y, pad) => { const sx = q.toS(x, y)[0]; return sx > -pad && sx < W + pad; };

function frontFace(ctx, t, lt, fc, prof, S, dk, warm, fk = 1) {
  const X = sx => fc.x + (sx - 540) / fc.z, b = new C.Path2D(), sy = y => fc.ya + (y - 980) * fc.z;
  b.moveTo(-10, H + 10); for (let sx = -10; sx <= W + 10; sx += 6) b.lineTo(sx, sy(prof(X(sx)))); b.lineTo(W + 10, H + 10); b.closePath();
  ctx.fillStyle = faceGrad(ctx, S); ctx.fill(b);
  ctx.save(); ctx.clip(b);
  ctx.translate(540, fc.ya); ctx.scale(fc.z, fc.z); ctx.translate(-fc.x, -980);
  const x0 = X(-60), x1 = X(W + 60);
  // yüzün içinde ikinci sırtlar: zirvelerden S çizerek inen yumuşak ayrımlar; her dilim kendi ayrımına doğru hafifçe koyulur (iki yakın ton)
  const curve = (px, k, first) => { if (first) ctx.moveTo(px, 860); else ctx.lineTo(px, 860); ctx.bezierCurveTo(px + 20 * k, 1010, px + 210 * k, 1050, px + 250 * k, 1190); ctx.bezierCurveTo(px + 290 * k, 1330, px + 470 * k, 1390, px + 600 * k, 1700); };
  const RG = [[-260, 0.9], [612, 1], [1172, 0.94], [2020, 1.05]];
  for (let i = 0; i < RG.length; i++) {
    const [px, k] = RG[i], pv = i ? RG[i - 1] : [-1300, 1]; if (px + 620 < x0 || pv[0] - 40 > x1) continue;
    const gx = ctx.createLinearGradient(pv[0] + 260, 0, px + 200, 0); gx.addColorStop(0, C.rgba(dk, 0)); gx.addColorStop(1, C.rgba(dk, 0.36 * fk));
    ctx.fillStyle = gx; ctx.beginPath(); curve(px, k, true); ctx.lineTo(px + 600 * k, 2400); ctx.lineTo(pv[0] + 600 * pv[1], 2400); ctx.lineTo(pv[0] + 600 * pv[1], 1700);
    { const p = pv[0], q = pv[1]; ctx.bezierCurveTo(p + 470 * q, 1390, p + 290 * q, 1330, p + 250 * q, 1190); ctx.bezierCurveTo(p + 210 * q, 1050, p + 20 * q, 1010, p, 860); } ctx.closePath(); ctx.fill();
  }
  Z.slopeRipples(ctx, { prof, x0: -900, x1: 3200, d0: 70, d1: 700, rows: 9, flat: 0.45, flatY: 980, t: lt, speed: -6, col: warm, a: 0.26, thick: 3.6, amp: 5, len: 400, seed: 2, persp: 1.15, vis: (x, y, l) => x > x0 - l * 0.6 && x < x1 + l * 0.6 });
  ctx.restore();
  return { X, sy };
}
function frontLayer(ctx, t, lt, cm) {
  const fc = frontCam(t), cam = { x: fc.x, z: fc.z }, e = C.ss((t - EV.reveal) / 0.8), base = FCRP(t, cm, fc), ridge = sx => fc.ya + (base(fc.x + (sx - 540) / fc.z) - 980) * fc.z, R = regionOf(cm, ridge);
  const push = 34 * ss3((t - 41.0) / 1.6), yS = 1400 + push;
  const prof = t < EV.reveal ? x => crestD(x) + 2 : (e < 1 ? x => C.lerp(crestD(x) + 2, FCR(x), e) : base);
  if (!R || !R.full) {
    if (e > 0) { // sırtın ışık alan ince kenarı (geri çekilmede belirir)
      const X = sx => fc.x + (sx - 540) / fc.z; ctx.fillStyle = C.rgba('#F3C79C', e); ctx.beginPath(); ctx.moveTo(-10, 1100);
      for (let sx = -10; sx <= W + 10; sx += 6) ctx.lineTo(sx, fc.ya + (prof(X(sx)) - 980) * fc.z - 2 - 2.6 * Math.max(0, 0.5 + 0.5 * Math.sin(X(sx) * 0.0062 + 0.8))); ctx.lineTo(W + 10, 1100); ctx.closePath(); ctx.fill();
    }
    frontFace(ctx, t, lt, fc, prof, SAND, '#6E4450', '#5E3A44');
    if (e > 0) for (const [cx, k] of [[1170, 0.7], [640, 0.5], [2000, 0.6]]) crestWisps(ctx, sx => fc.ya + (prof(fc.x + (sx - 540) / fc.z) - 980) * fc.z - 2, 540 + (cx - fc.x) * fc.z, k * e, lt, '#FBE3C4', cx);   // sırttan savrulan ince kum
    if (cm.E && t > 39.6) for (const [dx, s, sd] of [[-96, 0.62, 3], [-58, 0.86, 7], [54, 0.95, 5], [88, 0.6, 9], [-250, 0.7, 11], [286, 0.75, 12]]) { // iğnenin iki yanında, sırtta kuru ot tutamları; çayır yayılınca yeşerir
      const f0 = frontCam(41.55), wx = f0.x + (EYE_S[0] + dx * 1.45 - 540) / f0.z, sx = 540 + (wx - fc.x) * fc.z; if (sx < -60 || sx > W + 60) continue;
      const g = R ? C.clamp((R.rx * 1.12 - Math.abs(sx - R.x)) / 60) : 0; if (g >= 1) continue;
      Z.tuft(ctx, { x: sx, y: ridge(sx) + 5, s: s * fc.z * (1 - ss3(g)), t: lt + sd, light: L, seed: sd, n: 9, h: 58, spread: 44, col: '#7A6A3E', colLit: '#D6BE78', sway: 1.4, shadow: false });
    }
    sandSlopes(ctx, t, lt, cam, yS);
  }
  if (R) meadowFront(ctx, t, lt, fc, cam, yS, R, cm, base, ridge);
}
function sandSlopes(ctx, t, lt, cam, yS) {
  Z.haze(ctx, { y: yS + 40, h: 420, col: '#D9A183', a: 0.24, t: lt, x0: -20, x1: 1100 });
  Z.near(ctx, cam, 1.3, 1400, yS, q => {
    humpV(ctx, q, { prof: H1, peak: 1400, light: L, lit: '#F2C291', lit2: '#E3A776', shade: '#C58A6A', shade2: '#A96B52', rs: 230, gh: 560,
      ripples: { d0: 26, d1: 620, rows: 12, flat: 0.5, flatY: 1560, t: lt, speed: -9, col: '#BC7C52', a: 0.55, colLit: '#FFE6C2', aLit: 0.55, thick: 6, amp: 7, len: 360, seed: 9, persp: 1.35 },
      shRipples: { d0: 30, d1: 640, rows: 11, flat: 0.45, flatY: 1600, t: lt, speed: -9, col: '#935843', a: 0.45, thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3 },
      rim: { col: '#FFEACB', w: 6, ph: 1.2 } });
    for (const [x, d, s, sd] of [[130, 60, 1.3, 3], [420, 150, 1.5, 4], [790, 70, 1.15, 5], [1010, 190, 1.5, 6], [1240, 60, 1.1, 7], [1560, 150, 1.4, 8], [1830, 50, 1.15, 9], [2050, 170, 1.5, 10], [2290, 70, 1.2, 12]])
      if (on(q, x, 1400, 120)) Z.tuft(ctx, { x, y: H1(x) + d, s, t: lt + sd * 0.21, light: L, seed: sd, n: 10, h: 62, col: '#857743', colLit: '#DCC67E', sway: 1.4 });
    for (const [x, d, s, sd] of [[600, 120, 1.25, 4], [900, 230, 1.0, 8], [1330, 110, 1.2, 5], [1720, 90, 1.1, 9], [2160, 90, 1.2, 4]]) if (on(q, x, 1400, 120)) Z.pebbles(ctx, { x, y: H1(x) + d, s, light: L, seed: sd, col: '#D09C78', colSh: '#93603F' });
    K.sandVeil(ctx, { prof: x => H1(x) + 118 + 40 * Math.sin(x * 0.004), x0: -500, x1: 2700, t: lt, k: 0.85, wind: -1, n: 40, h: 60, col: '#FFF0DA', a: 0.42, speed: 280, seed: 7, thK: 1.6, lenK: 1.5 });
    K.grains(ctx, { prof: x => H1(x) + 50, x0: -400, x1: 2700, t: lt, n: 70, wind: -1, speed: 120, col: '#FBE0BC', a: 0.5, hop: 8, size: 1.2, seed: 3 });
  });
  Z.near(ctx, cam, 1.7, 1400, yS, q => {
    if (q.toW(-30) < 1100) {
      humpV(ctx, q, { prof: H2a, peak: -900, light: L, lit: '#EDB581', lit2: '#D99464', shade: null, rs: 200, gh: 700,
        ripples: { d0: 26, d1: 420, rows: 7, flat: 0.4, flatY: 1760, t: lt, speed: -10, col: '#B06E48', a: 0.55, colLit: '#FFDFB4', aLit: 0.55, thick: 7, amp: 8, len: 380, seed: 19, persp: 1.3 }, rim: { col: '#FFE6BF', w: 7, ph: 0.4 } });
      Z.agave(ctx, { x: 150, y: H2a(150) + 34, s: 1.55, t: lt, light: L, seed: 2, col: '#55776A', colLit: '#A9C29A' });
      Z.tuft(ctx, { x: 420, y: H2a(420) + 40, s: 1.35, t: lt + 0.4, light: L, seed: 16, n: 11, h: 70, col: '#7C7040', colLit: '#D2B66E' });
    }
    if (q.toW(W + 30) > 1300) {
      humpV(ctx, q, { prof: H2b, peak: 3060, light: L, lit: '#EDB581', lit2: '#D99464', shade: '#AD6C53', shade2: '#8F5446', rs: 240, gh: 560,
        ripples: { d0: 26, d1: 420, rows: 6, flat: 0.4, flatY: 1700, t: lt, speed: -10, col: '#B06E48', a: 0.5, thick: 6, amp: 8, len: 380, seed: 29, persp: 1.3 },
        shRipples: { d0: 34, d1: 560, rows: 9, flat: 0.35, flatY: 1760, t: lt, speed: -9, col: '#7C4438', a: 0.42, thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3 }, rim: { col: '#FFDCAE', w: 7, ph: 0.4 } });
      Z.agave(ctx, { x: 2330, y: H2b(2330) + 44, s: 1.6, t: lt, light: L, seed: 5, col: '#4C6F5E', colLit: '#9DB98B' });
      Z.tuft(ctx, { x: 2080, y: H2b(2080) + 40, s: 1.3, t: lt + 0.4, light: L, seed: 26, n: 11, h: 70, col: '#7C7040', colLit: '#D2B66E' });
    }
  });
  Z.near(ctx, cam, 2.1, 1920, 1920, q => {
    for (const [x, y, s, n, sd] of [[30, 1955, 2.7, 14, 11], [1010, 1950, 3.1, 16, 14], [1420, 1975, 2.4, 12, 17], [1900, 1960, 2.8, 15, 19], [2110, 1955, 3.0, 15, 22], [2960, 1955, 3.1, 16, 25]])
      if (on(q, x, y, 330)) Z.tuft(ctx, { x, y, s, t: lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 74, col: '#6A5A33', colLit: '#C9A45C', sway: 1.5, shadow: false });
  });
}
// ---- çayırın ön yüzü ve ön yamaçları (S-135 ön planı: iri beyaz-pembe çiçekler, oval yapraklı dallar) ----
// Bitkiler son kadrajdaki (T=43.4) ekran yerleriyle verilir; kendi derinliklerinde (p) paralaksla kayarlar.
const PT = 43.4;
const MF = { // [tür, p, ekranX, ekranY, ölçek, tohum, ...]
  back: [ // H1 (p 1.3) üstünde: orta boy, öbek öbek
    ['tuft', 70, 1372, 1.5, 1], ['fl', 168, 1424, 1.15, 2, 96, 'w'], ['fl', 226, 1470, 0.85, 9, 74, 'p'], ['tuft', 286, 1462, 1.2, 3], ['tuft', 520, 1548, 1.55, 6], ['fl', 452, 1590, 1.25, 5, 84, 'w'], ['fl', 566, 1622, 0.95, 4, 80, 'p'], ['fl', 400, 1640, 0.8, 10, 60, 'w'], ['tuft', 690, 1582, 1.1, 8], ['fl', 330, 1760, 1.3, 12, 70, 'w'], ['tuft', 250, 1700, 1.5, 13], ['tuft', 610, 1760, 1.35, 11],
  ],
  mid: [ // H2b (p 1.7)
    ['leafy', 1040, 1712, 1.5, 1, 0.16, 250], ['leafy', 905, 1772, 1.35, 2, -0.3, 215], ['fl', 836, 1800, 1.6, 3, 120, 'w'], ['tuft', 760, 1822, 1.8, 4], ['fl', 720, 1868, 1.3, 5, 84, 'p'], ['tuft', 1000, 1730, 2.0, 6], ['fl', 980, 1700, 1.35, 8, 120, 'p'],
  ],
  near: [ // p 2.1, köşeler ve alt kenar
    ['leafy', 20, 1830, 2.3, 11, -0.06, 280], ['leafy', 150, 1900, 2.1, 12, 0.3, 165], ['leafy', -20, 1960, 2.4, 13, -0.2, 230], ['tuft', 60, 1960, 3.2, 14], ['fl', 118, 1880, 2.9, 15, 74, 'w'], ['leafy', 330, 1985, 1.9, 16, -0.45, 150], ['fl', 322, 1960, 2.2, 17, 62, 'p'], ['tuft', 450, 1990, 2.6, 18],
    ['fl', 560, 1985, 2.5, 19, 58, 'w'], ['leafy', 690, 1990, 1.9, 20, 0.5, 150], ['tuft', 800, 1985, 2.8, 21], ['leafy', 1052, 1850, 2.2, 22, -0.1, 270], ['leafy', 960, 1960, 2.1, 23, -0.5, 190], ['fl', 930, 1930, 3.1, 24, 78, 'w'], ['tuft', 1030, 1970, 3.0, 25], ['fl', 780, 1990, 1.9, 26, 60, 'p'],
  ],
};
function meadowFront(ctx, t, lt, fc, cam, yS, R, cm, base, ridge) {
  const reg = new C.Path2D(), N = 96;
  if (!R.full) { for (let i = 0; i <= N; i++) { const a = i / N * TAU, k = regR(R, a), x = R.x + Math.cos(a) * R.rx * k, y = R.y + Math.sin(a) * R.ry * k; if (i) reg.lineTo(x, y); else reg.moveTo(x, y); } reg.closePath(); }
  ctx.save(); if (!R.full) ctx.clip(reg);
  const sink = ss3((t - 42.52) / 0.5);   // delik kadrajdan çıkınca sırt, tepeciğin aynı tondaki yüzünün altına iner (dikişsiz)
  const rimK = 1 - ss3((t - 42.16) / 0.2);   // sırtta taze çimin ışıklı kenarı: delikteki zeminle ön yüzü ayırır; iki uçta sıfıra incelir
  if (rimK > 0) {
    ctx.fillStyle = '#A5D682'; ctx.beginPath(); ctx.moveTo(-10, H); for (let sx = -10; sx <= W + 10; sx += 6) ctx.lineTo(sx, ridge(sx) - 7 * fc.z - 5.5 * rimK * C.clamp((R.rx * 1.2 - Math.abs(sx - R.x)) / 160)); ctx.lineTo(W + 10, H); ctx.closePath(); ctx.fill();
  }
  frontFace(ctx, t, lt, fc, x => base(x) - 7 + 130 * sink + 40 * sink * Math.sin(x * 0.004), GREEN, '#1F4C3C', '#1E4B39', ss3((t - 42.0) / 0.6));
  Z.haze(ctx, { y: yS + 60, h: 420, col: '#7FC27A', a: 0.16, t: lt, x0: -20, x1: 1100 });
  Z.near(ctx, cam, 1.3, 1400, yS, q => humpV(ctx, q, { prof: H1, peak: 1400, light: L, lit: '#7CC667', lit2: '#58A652', shade: '#4C9A52', shade2: '#3A8248', rs: 230, gh: 560,
    ripples: { d0: 26, d1: 620, rows: 11, flat: 0.5, flatY: 1560, t: lt, speed: -5, col: '#4B9748', a: 0.5, colLit: '#A9E08A', aLit: 0.5, thick: 5, amp: 7, len: 330, seed: 9, persp: 1.35 }, rim: { col: '#CDEFA4', w: 6, ph: 1.2 } }));
  ctx.restore();
  plants(ctx, t, lt, cam, 1.3, 1400, yS, MF.back, R);
  ctx.save(); if (!R.full) ctx.clip(reg);
  Z.near(ctx, cam, 1.7, 1400, yS, q => humpV(ctx, q, { prof: H2b, peak: 3060, light: L, lit: '#66B45B', lit2: '#4C9A4B', shade: '#3C8B4C', shade2: '#2B7040', rs: 240, gh: 560,
    shRipples: { d0: 34, d1: 560, rows: 9, flat: 0.35, flatY: 1760, t: lt, speed: -5, col: '#28693C', a: 0.5, thick: 5, amp: 7, len: 340, seed: 23, persp: 1.3 }, rim: { col: '#B4E08E', w: 7, ph: 0.4 } }));
  ctx.restore();
  if (!R.full) { // çayırın ilerleyen kenarı: ışık alan taze çim şeridi; sırta yaklaştıkça sıfıra incelir (küt uç yok)
    const kw = C.clamp(R.rx / 420, 0.35, 1), pts = [];
    for (let i = 0; i <= N; i++) { const a = i / N * Math.PI, k = regR(R, a), x = R.x + Math.cos(a) * R.rx * k, y = R.y + Math.sin(a) * R.ry * k, dep = y - ridge(x); if (dep > -4) pts.push([x, y, ss3(dep / (150 * kw + 30))]); }
    ctx.save(); ctx.clip(reg);
    for (const [col, w] of [['#2F6845', 30], ['#3B7B4D', 14]]) {
      ctx.fillStyle = col; ctx.beginPath(); pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y + 1) : ctx.moveTo(x, y + 1)));
      for (let i = pts.length - 1; i >= 0; i--) { const [x, y, q] = pts[i], dx = R.x - x, dy = R.y - y, l = Math.hypot(dx, dy) || 1; ctx.lineTo(x + dx / l * w * kw * q, y + dy / l * w * kw * q); }
      ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
  // sırttaki çim tutamları: iğnenin iki kolunun dibini sarar (kol çimin içinden çıkar), aralarda seyrek; delik kadrajdan çıkınca çekilir
  const tk = 1 - ss3((t - 42.22) / 0.2);
  if (tk > 0.02) {
    const X = sx => fc.x + (sx - 540) / fc.z, ew = cm.z * NEEDLE.eyeW / 2, hw = cm.z * NEEDLE.w * 0.55;
    for (let i = Math.floor(X(-60) / 30); i <= X(W + 60) / 30; i++) {
      const wx = i * 30 + 16 * C.hash(i * 1.9), sx = 540 + (wx - fc.x) * fc.z, d = Math.abs(sx - cm.E[0]), arm = d > ew - 26 && d < hw + 30; if (!arm && C.hash(i * 3.3 + 1) > 0.4) continue;
      const g = C.clamp((R.rx * 1.12 - d) / 80) * tk; if (g < 0.15) continue;
      Z.tuft(ctx, { x: sx, y: ridge(sx) + 5, s: (arm ? 0.8 + 0.55 * C.hash(i * 7.7) : 0.6 + 0.3 * C.hash(i * 7.7)) * g, t: lt + i * 0.37, light: L, seed: (i & 63) + 90, n: 8, h: 58, spread: 46, col: '#256A41', colLit: C.hash(i * 5.1) > 0.5 ? '#7CC667' : '#5BAA58', sway: 1.4, shadow: false });
    }
  }
  if (!R.full) for (let i = 0; i < 60; i++) { // yayılan çayırın kenarında uç veren otlar
    const a = (i + 0.5 * C.hash(i)) / 60 * TAU, k = regR(R, a), x = R.x + Math.cos(a) * R.rx * k, y = R.y + Math.sin(a) * R.ry * k;
    if (Math.sin(a) < 0.12 || x < -40 || x > W + 40 || y > H + 60 || y < ridge(x) + 14) continue;
    const s = C.lerp(0.5, 1.7, C.clamp((y - 960) / 900)) * C.clamp(R.rx / 160, 0.3, 1); Z.tuft(ctx, { x, y: y + 6, s, t: lt + i, light: L, seed: i + 40, n: 6, h: 56, spread: 48, col: '#2F7446', colLit: y > 1330 ? '#7CC667' : '#468A52', shadow: false });
  }
  plants(ctx, t, lt, cam, 1.7, 1400, yS, MF.mid, R);
  plants(ctx, t, lt, cam, 2.1, 1920, 1920, MF.near, R);
}
// Bitki, yeşilin cephesi ona ulaşınca KENDİ süresinde büyür (~0,4 sn). Büyüme cephenin o anki hızına bağlanmaz:
// cephe sonda çok hızlandığı için çiçekler tek karede tam boy çıkıyordu.
const ARR = new Map();
function arriveT(key, p, yRef, x, y) {
  let v = ARR.get(key); if (v != null) return v; v = 42.5;
  for (let tt = 41.5; tt < 42.5; tt += 1 / 60) {
    const cm = camAt(tt - T0), fc = frontCam(tt), base = FCRP(tt, cm, fc), ridge = sx => fc.ya + (base(fc.x + (sx - 540) / fc.z) - 980) * fc.z, R = regionOf(cm, ridge); if (!R) continue;
    const S = Z.near(null, { x: fc.x, z: fc.z }, p, yRef, yRef === 1400 ? 1400 + 34 * ss3((tt - 41.0) / 1.6) : yRef).toS(x, y);
    if (regionK(R, S[0], Math.min(S[1], 1800)) > 8) { v = tt; break; }
  }
  ARR.set(key, v); return v;
}
let PCAM = null;
function plants(ctx, t, lt, cam, p, yRef, yScr, list, R) {
  if (!PCAM) { const f = frontCam(PT); PCAM = { x: f.x, z: f.z }; }
  const q0 = Z.near(null, PCAM, p, yRef, yRef === 1400 ? 1434 : yRef);
  Z.near(ctx, cam, p, yRef, yScr, q => {
    for (const [ty, sx, sy, s0, sd, a, b] of list) {
      const x = q0.toW(sx), y = yRef + (sy - (yRef === 1400 ? 1434 : yRef)) / q0.zz, S = q.toS(x, y);
      const g = C.clamp((t - arriveT(p + '|' + sd + '|' + sx, p, yRef, x, y) - 0.07 * C.hash(sd * 1.7 + p)) / (0.36 + 0.12 * C.hash(sd * 2.9 + p))); if (g <= 0) continue;
      const s = s0 * C.easeBack(g) / q0.zz, tt = lt + sd * 0.43;
      if (ty === 'tuft') Z.tuft(ctx, { x, y, s, t: tt, light: L, seed: sd + 60, n: 12, h: 84, spread: 56, col: '#1F7F40', colLit: '#5DBB62', sway: 1.6, shadow: false });
      else if (ty === 'leafy') Z.leafy(ctx, { x, y, s, h: b, n: Math.round(b / 27), ang: a, t: tt, light: L, seed: sd, col: '#1C7A3E', colLit: '#46AE5D', stem: '#4E9E58', bud: '#F0859E', lw: 50, sway: 1.6 });
      else Z.flower(ctx, { x, y, s, stem: a, r: 30, rot: sd * 1.3, t: tt, light: L, seed: sd, pet: b === 'p' ? '#FBC9D6' : '#FFFFFF', petSh: b === 'p' ? '#EFA5B9' : '#E8DCE6', ring: b === 'p' ? '#E77C98' : '#F29DB4', leaf: '#1F7F40', leafLit: '#4FB45F', sway: 1.5 });
    }
  });
}

// ================= dış dünyanın çizimi =================
// iğnenin dibindeki temas gölgesi: sırtın hemen üstünde, sırt eğrisini izleyen düz koyu bant (deliğin içine taşmaz)
function needleFoot(ctx, t, cm) {
  if (!cm.E || t < 39.8) return; const fc = frontCam(t), base = FCRP(t, cm, fc), hw = cm.z * NEEDLE.w * 0.55, h = C.clamp(hw * 0.42, 9, 54), x0 = Math.max(-10, cm.E[0] - hw * 1.3), x1 = Math.min(W + 10, cm.E[0] + hw * 1.3), g = ss3((t - 41.68) / 0.3);
  if (cm.z * (NEEDLE.bot - NEEDLE.eyeY) < 200) return;
  const p = G.needlePath(NEEDLE); G.stadium(NEEDLE.x, NEEDLE.eyeY, NEEDLE.eyeW, NEEDLE.eyeH, p);
  ctx.save(); ctx.clip(p, 'evenodd'); ctx.setTransform(1, 0, 0, 1, 0, 0);
  { const k = 0.62, a = 0.42;
    ctx.fillStyle = C.rgba(C.mix('#33272F', '#173A2E', g), a); ctx.beginPath(); ctx.moveTo(x0, H);
    for (let sx = x0; sx <= x1 + 6; sx += 6) ctx.lineTo(sx, fc.ya + (base(fc.x + (sx - 540) / fc.z) - 980) * fc.z - h * k * (1 + 0.28 * Math.sin((sx - cm.E[0]) / (hw + 40) * 2.2 + 2.4))); ctx.lineTo(x1 + 6, H); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}
const needleDraw = (ctx, t, lt, cm) => { needleBody(ctx, t, lt, cm); needleFoot(ctx, t, cm); };
const needleBody = (ctx, t, lt, cm) => G.needle(ctx, Object.assign({}, NEEDLE, { L, inner: () => { if (!cm.E) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); meadowWorld(ctx, t, lt, meadowCam(t, cm)); ctx.restore(); } }));
function drawOuter(ctx, t, lt, cm) {
  const cam = cm.cam;
  const det = C.clamp((cm.phase === 0 ? 1 : 1 - (Math.log(S0) - cm.lnz) / (Math.log(S0) * 0.25)));
  const X0 = -2400, X1 = 3600;
  if (cm.z * 11.6 > 640) { cam.layer(ctx, 1, () => needleDraw(ctx, t, lt, cm)); return; }   // iğnenin gövdesi kadrajı kapladı
  cam.layer(ctx, 0, () => {
    C.sky(ctx, SKY_O, -100, 1400);
    C.sunDisc(ctx, 906, 150, 170, 'rgba(0,0,0,0)', '#FFFDF2', 3.0, 0.5); C.sunDisc(ctx, 906, 150, 46, '#FFFFFB', '#FFF6DF', 4.6, 0.75);
  });
  cam.layer(ctx, 0.05, () => K.skyLayer(ctx, 'noon', { t: lt, sky: false, drift: 6, cloudCol: '#FFFFFF', clouds: [[30, 204, 300, 18, 0.85], [130, 236, 160, 12, 0.7], [600, 270, 250, 16, 0.75], [700, 300, 130, 10, 0.55], [-80, 340, 220, 10, 0.5]] }));
  cam.layer(ctx, 0.15, () => {
    C.fillProfileGrad(ctx, OF1, X0, X1, 3000, '#BEB2CB', '#E6DEE2', 470, 700);
    K.fog(ctx, { y: 640, h: 150, col: '#EFE6E2', a: 0.8, t: lt, speed: 4, dir: -1, n: 6, seed: 2, x0: X0, x1: X1 });
  });
  const open0 = cm.phase === 0;   // açılış: iç çöl ekranı kaplar; ardındaki dış katmanlar görünmez (çizilmez)
  if (!open0) cam.layer(ctx, 0.28, () => {
    const r0 = cam.toWorld(0, 960, 0.28)[0] - 80, r1 = cam.toWorld(W, 960, 0.28)[0] + 80;
    K.dunes(ctx, Object.assign({ lit: '#E2C9BC', shade: '#C9AAA8', light: L, bottom: 3000 }, OD2, { items: OD2.items.filter(d => d.x + d.w * 3.3 > r0 && d.x - d.w * 3.3 < r1), x0: Math.max(X0, r0), x1: Math.min(X1, r1) }));
    K.fog(ctx, { y: 850, h: 110, col: '#EADAD3', a: 0.75, t: lt, speed: 7, dir: -1, n: 7, seed: 4, x0: X0, x1: X1 });
  });
  // omuz (p=0.95): ışıklı ince sırt şeridi + gölgedeki büyük yüz (iğnenin ardı)
  const shUp = 300 * (1 - C.ss((t - 38.16) / 0.72));   // geri çekilmede ufkun ardından yükselerek yerine oturur
  if (!open0 && shUp < 299) cam.layer(ctx, SHP, () => {
    ctx.translate(0, shUp);
    const bot = 3200;
    const lit = new C.Path2D(); lit.moveTo(X0, bot); for (let x = X0; x <= X1; x += 5) lit.lineTo(x, shoulderLit(x)); lit.lineTo(X1, bot); lit.closePath();
    ctx.fillStyle = '#F2D0AE'; ctx.fill(lit);
    const face = new C.Path2D(); face.moveTo(X0, bot); for (let x = X0; x <= X1; x += 5) face.lineTo(x, shoulder(x)); face.lineTo(X1, bot); face.closePath();
    const g = ctx.createLinearGradient(0, 260, 0, 1000); g.addColorStop(0, '#B38A86'); g.addColorStop(0.75, '#BD938A'); g.addColorStop(1, '#C9A093');
    ctx.fillStyle = g; ctx.fill(face);
    ctx.save(); ctx.clip(face);
    // ışığa (sağa) bakan yamaç: zirveden ayağa kıvrılan keskin ayrımla açık; gölge yanda düşük kontrastlı dalgacıklar
    const lf = new C.Path2D(); lf.moveTo(SHX, 200); lf.lineTo(SHX, 298); lf.bezierCurveTo(SHX + 30, 380, SHX + 190, 440, SHX + 210, 590); lf.bezierCurveTo(SHX + 226, 720, SHX + 330, 820, SHX + 420, 1100); lf.lineTo(X1, 1100); lf.lineTo(X1, 100); lf.closePath();
    ctx.fillStyle = '#EBC29B'; ctx.fill(lf);
    // gölge yüzün içinde ikinci, yumuşak kıvrım (iki yakın ton)
    ctx.fillStyle = C.rgba('#9C737A', 0.26); ctx.beginPath(); ctx.moveTo(1010, 470); ctx.bezierCurveTo(1030, 600, 1160, 660, 1180, 780); ctx.bezierCurveTo(1200, 880, 1290, 940, 1330, 1100); ctx.lineTo(-900, 1100); ctx.lineTo(-900, 470); ctx.closePath(); ctx.fill();
    const rl = { t: lt, x0: 100, x1: 2500, vis: (x, y, l) => { const q = cam.toScreen(x, y, SHP); return q[0] > -l * cm.z && q[0] < W + l * cm.z && q[1] > -80 && q[1] < 1060; } };
    ctx.save(); ctx.clip(lf); Z.slopeRipples(ctx, Object.assign({}, rl, { prof: shoulder, d0: 40, d1: 560, rows: 8, flat: 0.4, flatY: 420, speed: -6, col: '#C9966F', a: 0.5, thick: 4, amp: 5, len: 300, seed: 9, persp: 1.2 })); ctx.restore();
    Z.slopeRipples(ctx, Object.assign({}, rl, { x1: SHX + 120, prof: shoulder, d0: 50, d1: 620, rows: 8, flat: 0.45, flatY: 420, speed: -5, col: '#8E6872', a: 0.3, thick: 3.6, amp: 5, len: 340, seed: 4, persp: 1.2 }));
    ctx.restore();
    K.sandVeil(ctx, { prof: x => shoulderLit(x) + 26, x0: 640, x1: 1560, t: lt, k: 0.9, wind: -1, n: 16, h: 64, col: '#F7E6D6', a: 0.42, speed: 230, seed: 21, thK: 1.5, lenK: 1.5 });
    for (const [cx, k] of [[980, 0.55], [1200, 0.7], [SHX - 10, 0.8]]) crestWisps(ctx, shoulderLit, cx, k, lt, '#F6E2D0', cx);
  });
  // ---- odak düzlemi (p=1): sırt üst yüzü → iğne → fincan gövdesi → sırt ön yüzü (MANA BANDI) → ağız içi (iç çöl) → dudak ----
  cam.layer(ctx, 1.0, () => {
    const o = cupState(t);
    const bot = 3400;
    // sırtın düz üst yüzü (ışıkta; fincanın ve iğnenin durduğu yer)
    if (!open0) {
    const top = new C.Path2D(); top.moveTo(X0, bot); for (let x = X0; x <= X1; x += 6) top.lineTo(x, plateauBack(x)); top.lineTo(X1, bot); top.closePath();
    ctx.fillStyle = '#EBC49A'; ctx.fill(top);
    ctx.save(); ctx.clip(top);
    ctx.fillStyle = '#E2B68C'; ctx.beginPath(); ctx.moveTo(X0, CREST - 22); for (let x = X0; x <= X1; x += 12) ctx.lineTo(x, CREST - 22 + 6 * Math.sin(x * 0.01 + lt * 0.3)); ctx.lineTo(X1, bot); ctx.lineTo(X0, bot); ctx.closePath(); ctx.fill();
    // büyük kum tepesinin gölgesi (iğnenin durduğu yer gölgede): keskin, hafif kavisli kenar
    ctx.fillStyle = '#B98B78'; ctx.beginPath(); ctx.moveTo(860, CREST - 90); ctx.bezierCurveTo(880, CREST - 40, 925, CREST - 8, 1010, CREST + 60); ctx.lineTo(X1, CREST + 300); ctx.lineTo(X1, CREST - 90); ctx.closePath(); ctx.fill();
    ctx.restore();
    // fincanın gövdesi ve tabağı (yükselene dek sırtın ardında gizli); tabak üst yüzü sırtın üst yüzüne oturur
    if (t >= RV.rise0 - 0.02) {
      // tabağın sırta düşen kısa öğle gölgesi
      const S = G.saucerGeom(o);
      ctx.fillStyle = C.rgba('#B98463', 0.45 * C.clamp(o.up)); ctx.beginPath(); ctx.ellipse(S.x - 18, CREST + 1, S.A * 1.02, 9, 0, 0, TAU); ctx.fill();
    }
    if (cam.toScreen(NEEDLE.x - NEEDLE.w, NEEDLE.eyeY, 1)[0] < W + 4) needleDraw(ctx, t, lt, cm);
    // iğnenin sırta girdiği yer: küçük kum kabarığı
    ctx.fillStyle = '#AE806F'; ctx.beginPath(); ctx.ellipse(NEEDLE.x, crestBase(NEEDLE.x) - 2, 22, 5, 0, Math.PI, 0); ctx.fill();
    if (t >= RV.rise0 - 0.02) G.cupBack(ctx, Object.assign({}, o, { mouth: false }));
    }
    if (cam.toScreen(o.x + CUPA * 1.7, o.y, 1)[0] < -10) return;   // fincan kadrajın dışında
    // ağız içi: iç duvar + kum (iç çöl) + dudak
    if (t >= EV.reveal) G.cupMouth(ctx, o);
    const se = G.sandEllipse(o), k0 = G.cupK(o, 0), lipT = 0.03 * o.a * C.clamp(o.rimK);
    ctx.save();
    const m = new C.Path2D(); m.ellipse(o.x, o.y, o.a - lipT, (o.a - lipT) * k0, 0, 0, TAU);
    // açılışta (dış dünya çizilmez) ağız elipsinin alt köşelerde kalan dışı da iç çölle dolsun (köşede gök rengi sızmasın)
    if (open0) m.rect(o.x - o.a * 2, o.y, o.a * 4, o.a * 2);
    ctx.clip(m);
    const clip = new C.Path2D(); clip.ellipse(se.x, se.y, se.a, se.b, 0, 0, TAU); if (open0) clip.rect(o.x - o.a * 2, o.y, o.a * 4, o.a * 2); ctx.clip(clip);
    const sc = se.a / AD;
    ctx.translate(se.x, se.y); ctx.scale(sc, sc); ctx.translate(-DC[0], -DC[1]);
    {
      // D'de görünen x aralığı ve profil adımı (D ekrana sc·z ölçeğiyle çizilir)
      const w0 = cam.toWorld(0, 960, 1)[0], w1 = cam.toWorld(W, 960, 1)[0];
      const dx0 = Math.max(DC[0] - AD - 60, DC[0] + (w0 - se.x) / sc), dx1 = Math.min(DC[0] + AD + 60, DC[0] + (w1 - se.x) / sc);
      drawInner(ctx, t, lt, det, [dx0, dx1], Math.round(C.clamp(1.6 / (sc * cm.z), 6, 20)));
    }
    ctx.restore();
    if (t >= EV.reveal) G.cupRim(ctx, o);
  });
  // ---- pus tülleri (önde; kamera pusun içinden geçer). Bandın üstünde. ----
  if (!open0) cam.layer(ctx, 1.3, () => K.fog(ctx, { y: 700, h: 170, col: '#F2E6DD', a: 0.34, t: lt, speed: 18, dir: -1, n: 6, seed: 31, x0: X0, x1: X1, base: false, wa: 0.6, len: 640 }));
}

function draw(ctx, t, lt) {
  const cm = camAt(lt);
  let cover = false;
  if (cm.E) {
    const ew = cm.z * NEEDLE.eyeW / 2, eh = cm.z * (NEEDLE.eyeH / 2 - NEEDLE.eyeW / 2);
    cover = ew >= Math.max(cm.E[0], W - cm.E[0]) + 60 && eh >= Math.max(cm.E[1], 1060 - cm.E[1]);
  }
  if (cover) meadowWorld(ctx, t, lt, meadowCam(t, cm)); else drawOuter(ctx, t, lt, cm);
  frontLayer(ctx, t, lt, cm);
}

module.exports = {
  draw, camAt, T0, init,
  _geo: { crestD, FCR, H1, H2a, H2b, frontCam, shoulder, knollTop, browY, S0, EV, RV, DC, AD, NEEDLE, meadowCam, cupState, get CREST() { return CREST; } },
  events: [
    { t: 34.45, k: 'cut' },
    { t: EV.r[0], k: 'riders', sfx: 'none' },
    { t: EV.r[1], k: 'riders', sfx: 'none', grpStep: true },
    { t: EV.r[2], k: 'riders', sfx: 'none', grpStep: true },
    { t: EV.reveal, k: 'cup', sfx: 'whoosh' },
    { t: EV.travel, k: 'needle-travel', sfx: 'whoosh' },
    { t: EV.birds, k: 'birds', sfx: 'wing', grpStep: true },
  ],
};
