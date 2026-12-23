// S05 (16.25–27.00) "visal, yani Bâki-i Zülcelal'in rızası dairesinde livechillah bir saniye visal, değil yalnız böyle bir sene,
//                    belki daimî bir pencere-i visaldir."
// Altın saat (güneş alçak, kadraj dışında sağda; gökte disk YOK): sade kubbeli küçük bir kervansaray mescidinin avlusunda
// iki yolcu (PAL soldan, PAL2 sağdan) karşılıklı yürüyerek buluşur; uzun gölgeleri sola düşer.
// Olaylar: 16.25 kesme (ikisi yürüyor) · 18.60 durup yüz yüze gelirler · 19.15 musafaha + hafif baş eğme (grpStep, cloth)
//          22.50 kamera yolculuğu: geri çekilir (22.5–25.0); sahnenin, gölgedeki sıcak taş duvarda uzun sivri kemerli bir
//          pencereden görüldüğü ortaya çıkar (duvar p=4 katmanı kenarlardan girer) (whoosh). Pencere içi sıcak ve canlı kalır.
// Edep: 17.29–21.49 arası hiçbir ışık/gök/simge olayı yok; gökte güneş diski hiç görünmez; kamera hiç yukarı kalkmaz
//       (cam.y yalnız artar); görsel iki insanda.
// Katmanlar (p): gök 0 · bulut 0.06 · uzak lila sırt 0.1 · gül tepeler 0.18 · şeftali tepeler + uzak hurmalar 0.3 ·
//   arka hurmalar 0.5 · mescit (mazgalda güvercinler) + avlunun uzak zemini 0.6 · ODAK zemin + yolcular 1.0 ·
//   gölgedeki yakın zemin 1.15 (MANA BANDI) · ön zemin 1.5 · İÇ DUVAR + PENCERE + saksı 4.0 (22.5'ten sonra)
// Mana bandı: önce gölgedeki avlu zemini (#7A504F→#865A55; kenarı içinde durduğumuz yapının mazgallı gölgesi, dişler bandın üstünde),
//   pencere açılınca kemerin altındaki koyu, kesme taş duvar (çok düşük kontrastlı taş sıraları). Musafahada iki el tek kavrayış
//   kütlesi olarak üst üste (yumruk tokuşturma gibi okunmasın). İç mekân: minderli sedir, kilim, iki çay bardaklı tepsi (ince buhar).
'use strict';
const C = require('../core');
const K = require('../kit');
const Z = require('../zemin');
const G = require('./lib_G2');
const F = G.F;

const T0 = 16.25, T1 = 27.0;
const EV = { stop: 18.60, shake: 19.15, pull: 22.50, pullEnd: 25.0 };
const L = 1;                                    // ışık sağdan
const SKY = [[0, '#7EAED6'], [0.16, '#A2C5E2'], [0.3, '#D5DBE4'], [0.4, '#F3E2CD'], [0.5, '#F8D6B0']];
const HZ = '#F5DDC0';
const WS = 1.15;                                // yolcu ölçeği
const FY = 903;                                 // ayak tabanı (dünya, p=1)
const MX = 478;                                 // buluşma noktası
const AX = MX - 60, BX = MX + 60;               // duruş yerleri
const WALK = { t0: T0, stop: 18.85, dec: 0.55, v: 70 };
const DIST = G.walkTotal(WALK.t0, WALK.stop, WALK.dec, WALK.v);
const PH0 = -F.walkPhase(DIST, WS);              // son faz tam döngüye denk gelir (çift basış, ayak kaymaz)
const WIN = { x: 478, y: 1010, w: 560, h: 730 }; // son karede pencere (ekran ≈ dünya, p=4)
const PW = 4;

// ---- kamera ----  (y hiç azalmaz: kamera göğe kalkmaz)
const CAM0 = { x: 486, y: 892, z: 1.42 }, CAMS = { x: 526, y: 903, z: 1.78 }, CAMM = { x: 526, y: 955, z: 1.05 };
// CAMS: ekranın tamamı açıklığın temiz iç bölgesinde (söve yüzü ve saksı dahil hiçbir duvar öğesi 22.5'te görünmez; pay 24 px, sayısal arandı)
function camAt(lt) {
  const t = lt + T0;
  if (t <= EV.pull) {
    const u = (t - T0) / (EV.pull - T0), e = 1 - Math.pow(1 - u, 1.6);       // itme, sona doğru yavaşlar (dönüşte hız 0)
    return new C.Cam(C.lerp(CAM0.x, CAMS.x, e), C.lerp(CAM0.y, CAMS.y, e), C.lerp(CAM0.z, CAMS.z, e));
  }
  if (t <= EV.pullEnd) {
    const e = C.camEase((t - EV.pull) / (EV.pullEnd - EV.pull));
    return new C.Cam(C.lerp(CAMS.x, CAMM.x, e), C.lerp(CAMS.y, CAMM.y, e), C.lerp(CAMS.z, CAMM.z, e));
  }
  const d = t - EV.pullEnd, r = d - 0.35 * (1 - Math.exp(-d / 0.35));      // yumuşak başlayan yavaş devam
  return new C.Cam(CAMM.x + 8.5 * r, CAMM.y + 3.0 * r, CAMM.z - 0.0303 * r);    // 27.0'da ≈ (540, 960, 1)
}

// ---- sabit geometri ----
const RIDGE = C.ridgeFn(690, 46, 7, { freq: 0.003, waves: 3, bumps: [[120, 220, 40], [860, 260, 52]] });
const D1 = { base: 740, items: [{ x: -80, w: 280, h: 70, a: 1.4 }, { x: 360, w: 300, h: 84, a: 1.6 }, { x: 820, w: 280, h: 76, a: 1.4 }, { x: 1250, w: 300, h: 80 }] };
const D2 = { base: 792, items: [{ x: 90, w: 230, h: 66, a: 1.6 }, { x: 560, w: 260, h: 58, a: 1.7, rs: 0.45 }, { x: 1010, w: 240, h: 74, a: 1.5 }] };
// yakın zemindeki gölge: içinde bulunduğumuz yapının (sonradan pencereli duvar olarak görünür) gölgesi. Kenarı düz ve hafif eğik;
// üstünde mazgal dişlerinin gölgesi (alçak güneş sağdan: dişler uzağa ve hafifçe sola eğik uzanır). Dişler bandın üstünde kalır.
const shadeEdge = x => 915.5 + 0.006 * (x - 478);
const MERLON = { step: 84, w: 44, h: 12, sk: -8, x0: -1600 };
function shadePath() {
  const p = new C.Path2D(); p.moveTo(-1600, 2600); p.lineTo(-1600, shadeEdge(-1600));
  for (let x = MERLON.x0; x <= 2800; x += MERLON.step) {
    const a = x + 20, b = a + MERLON.w;
    p.lineTo(a, shadeEdge(a)); p.lineTo(a + MERLON.sk, shadeEdge(a) - MERLON.h); p.lineTo(b + MERLON.sk, shadeEdge(b) - MERLON.h); p.lineTo(b, shadeEdge(b));
  }
  p.lineTo(2800, shadeEdge(2800)); p.lineTo(2800, 2600); p.closePath(); return p;
}

let REST = null;   // yürüyüş sonu pozunda yakın elin yeri (dünya), init'te ölçülür
function figOpts(who, t) {
  const isA = who === 'A';
  const d = G.walkStop(t, WALK.t0, WALK.stop, WALK.dec, WALK.v);
  const x = isA ? AX - DIST + d : BX + DIST - d;
  const o = { x, y: FY, s: WS, dir: isA ? 1 : -1, light: L, pal: isA ? F.PAL : F.PAL2, walk: F.walkPhase(d, WS) + PH0, breathe: t + (isA ? 0 : 1.3), haze: [HZ, 0.04] };
  // yürürken baş hafif önde; durunca kalkar (yüz yüze), musafahada eğilir
  const look = 0.05 * (1 - C.ss(C.prog(t, EV.stop - 0.1, 0.5)));
  const bowK = C.ss(C.prog(t, EV.shake + 0.22, 0.55));
  const ease = C.ss(C.prog(t, 21.2, 1.2)) * bowK;
  o.headTilt = look + 0.2 * bowK - 0.07 * ease;
  o.bow = 0.07 * bowK - 0.03 * ease;
  return o;
}
function applyShake(A, B, t) {
  const k = C.prog(t, EV.shake, 0.48), e = C.ss(k);
  if (k <= 0 || !REST) return;
  const M = { x: MX, y: FY - 110 * WS };
  const pu = C.clamp((t - EV.shake - 0.48) / 1.3);
  const pump = t > EV.shake + 0.48 ? Math.sin(pu * Math.PI * 2) * 4.5 * (1 - pu) : 0;
  for (const [P, R] of [[A, REST.A], [B, REST.B]]) {
    P.reachF = { x: C.lerp(R.x, M.x, e), y: C.lerp(R.y, M.y, e) - Math.sin(Math.PI * e) * 7 + pump };
    if (e > 0.9) P.handF = 'rest';   // iki damla el aynı noktada üst üste: tek kavrayış kütlesi (yumruk tokuşturma gibi iki ayrı top değil)
  }
}

function init() {
  const cv = C.createCanvas(8, 8), cx = cv.getContext('2d');
  const tEnd = WALK.stop + 0.01;
  const a = figOpts('A', tEnd), b = figOpts('B', tEnd);
  a.out = {}; b.out = {}; F.standing(cx, a); F.standing(cx, b);
  REST = { A: a.out.handF, B: b.out.handF };
}

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  // ---- gök (güneş kadraj dışında sağda: yalnız sıcak pus) ----
  cam.layer(ctx, 0, () => {
    C.sky(ctx, SKY, -200, 1000);
    const g = ctx.createRadialGradient(1500, 760, 60, 1500, 760, 900); g.addColorStop(0, 'rgba(255,224,178,0.5)'); g.addColorStop(1, 'rgba(255,224,178,0)');
    ctx.fillStyle = g; ctx.fillRect(-1000, -1000, 4000, 3000);
  });
  cam.layer(ctx, 0.06, () => K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 12, cloudCol: '#FBF1E6', clouds: [[40, 330, 280, 18, 0.85], [60, 362, 150, 12, 0.7], [660, 262, 260, 17, 0.8], [780, 292, 120, 10, 0.6], [600, 520, 230, 11, 0.45], [-60, 470, 200, 10, 0.45]] }));
  // ---- uzak sırtlar ----
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, RIDGE, -1600, 2700, 1400, '#C5BCD8', '#EADBD9', 630, 750);
    K.fog(ctx, { y: 672, h: 110, col: '#F1E2DA', a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 3 });
  });
  cam.layer(ctx, 0.18, () => {
    K.dunes(ctx, Object.assign({ lit: '#EBC8B8', shade: '#D6ACA8', light: L, bottom: 1500, x0: -1600, x1: 2700 }, D1));
    K.fog(ctx, { y: 704, h: 100, col: HZ, a: 0.82, t: lt, speed: 6, dir: -1, n: 6, seed: 6 });
  });
  cam.layer(ctx, 0.3, () => {
    K.dunes(ctx, Object.assign({ lit: '#F0C69A', shade: '#DBA486', light: L, bottom: 1500, x0: -1600, x1: 2700, t: lt, crest: { a: 0.35, len: 80, col: '#FBEBD8', n: 4, th: 2.2, rate: 0.4 }, wind: -1 }, D2));
    const pc = '#DDBCA2';
    [[-60, 0.2, 1], [-28, 0.24, 2], [4, 0.17, 3], [1010, 0.22, 4], [1046, 0.18, 5]].forEach(([x, s, sd]) =>
      K.palm(ctx, { x, y: D2.base - 50, s, h: 250, t: lt, flat: true, col: pc, seed: sd, sway: 0.6, lean: 0.06 * (sd % 2 ? 1 : -1) }));
    K.fog(ctx, { y: 752, h: 96, col: HZ, a: 0.86, t: lt, speed: 8, dir: -1, n: 7, seed: 9 });
  });
  // ---- arka hurmalar (mescidin iki yanında, pencereden de görünür) ----
  cam.layer(ctx, 0.5, () => {
    K.palm(ctx, { x: 250, y: 800, s: 0.66, h: 300, t: lt, light: L, seed: 3, lean: -0.12, sway: 1.9, haze: [HZ, 0.26] });
    K.palm(ctx, { x: 716, y: 800, s: 0.6, h: 300, t: lt + 1.1, light: L, seed: 5, lean: 0.14, sway: 1.9, haze: [HZ, 0.28] });
  });
  // ---- mescit + avlunun uzak zemini ----
  cam.layer(ctx, 0.6, () => {
    const g = ctx.createLinearGradient(0, 806, 0, 1000); g.addColorStop(0, '#EFCA9E'); g.addColorStop(1, '#EDBB88');
    ctx.fillStyle = g; ctx.fillRect(-1600, 806, 4400, 1400);
    G.mescid(ctx, { x: MX, y: 812, s: 0.92, light: L, haze: [HZ, 0.08], dome: '#86B5AE', domeSh: '#5B8A88' });
    // revak mazgallarında güvercinler (yerinde gagalanır, baş sallar; uçuş olayı yok)
    for (const [x, d, ph] of [[300, 1, 0.3], [336, -1, 1.5], [640, -1, 2.2]]) G.pigeon(ctx, { x, y: 812 - 124 * 0.92, s: 0.62, t: lt, dir: d, ph, haze: [HZ, 0.12] });
  });
  // ---- ODAK: avlu zemini, gölgeler, yolcular ----
  cam.layer(ctx, 1.0, () => {
    ctx.fillStyle = '#EDB985'; ctx.fillRect(-1600, 858, 4400, 1400);
    G.pavers(ctx, { cx: MX, yh: 618, y0: 862, y1: 938, h0: 12, grow: 1.22, U: 70, x0: -1600, x1: 2800, fill: '#EEBB87', alt: '#E9B27E', joint: '#DDA273', lit: '#F8D2A4', litA: 0.5, seed: 4 });
    const A = figOpts('A', t), B = figOpts('B', t);
    applyShake(A, B, t);
    G.figureShadow(ctx, B, '#C98F6C');
    G.figureShadow(ctx, A, '#C98F6C');
    F.standing(ctx, A); F.standing(ctx, B);
  });
  // ---- gölgedeki yakın zemin (mana bandı) ----
  cam.layer(ctx, 1.15, () => {
    const p = shadePath();
    ctx.fillStyle = '#7A504F'; ctx.fill(p);
    ctx.save(); ctx.clip(p);
    G.pavers(ctx, { cx: MX, yh: 640, y0: 900, y1: 1500, h0: 17, grow: 1.16, U: 96, x0: -1600, x1: 2800, fill: '#7D5351', alt: '#80564F', joint: '#704749', lit: '#8E625A', litA: 0.55, seed: 9 });
    // mana bandına düşen kısımda derzler neredeyse kaybolur (bant sakin), aşağıda belirginleşir
    const g = ctx.createLinearGradient(0, 914, 0, 1250); g.addColorStop(0, 'rgba(122,80,79,0.82)'); g.addColorStop(0.55, 'rgba(124,82,80,0.7)'); g.addColorStop(1, 'rgba(124,82,80,0)');
    ctx.fillStyle = g; ctx.fillRect(-1600, 896, 4400, 364);
    ctx.restore();
  });
  // ---- ön zemin (p=1.5): taş aralarında ot, yem arayan iki güvercin, rüzgârın sürüklediği kum ve kuru yapraklar ----
  cam.layer(ctx, 1.5, () => {
    // bandın altında derzler belirginleşir (paralaks bu dokudan okunur)
    ctx.save(); ctx.beginPath(); ctx.rect(-1600, 1150, 4400, 1200); ctx.clip();
    G.pavers(ctx, { cx: MX, yh: 640, y0: 1150, y1: 1500, h0: 34, grow: 1.12, U: 150, x0: -1600, x1: 2800, fill: '#83574F', alt: '#7C5150', joint: '#62403F', lit: '#9C6E62', litA: 0.6, seed: 13 });
    const g = ctx.createLinearGradient(0, 1150, 0, 1230); g.addColorStop(0, 'rgba(126,84,81,1)'); g.addColorStop(1, 'rgba(126,84,81,0)');
    ctx.fillStyle = g; ctx.fillRect(-1600, 1150, 4400, 80);
    ctx.restore();
    G.courtPot(ctx, { x: 316, y: 1290, s: 1.0, t: lt, light: L, seed: 4 });
    // taşların üstünde yatan kuru yapraklar + derzlerde küçük otlar (yerinde; sahne boyunca aynı)
    for (const [x, y, a, l, c] of [[392, 1268, 1.9, 17, 0], [421, 1287, -1.2, 14, 1], [352, 1311, 2.5, 18, 1], [560, 1306, 1.1, 15, 0], [688, 1286, -2.1, 17, 1], [478, 1246, 2.0, 12, 0], [604, 1330, -1.0, 18, 0], [262, 1322, 1.4, 17, 0], [724, 1240, 1.7, 13, 1]]) G.restLeaf(ctx, x, y, a, l, c);
    K.grass(ctx, { x: 420, y: 1239, s: 0.62, t: lt + 0.4, light: L, seed: 13, n: 6, h: 40, col: '#56603F', colLit: '#8A955B', sway: 1.6 });
    K.grass(ctx, { x: 560, y: 1222, s: 0.5, t: lt + 1.4, light: L, seed: 15, n: 5, h: 40, col: '#5A5F42', colLit: '#84895A', sway: 1.6 });
    K.grass(ctx, { x: 742, y: 1300, s: 1.7, t: lt + 0.7, light: L, seed: 6, n: 11, h: 60, spread: 46, col: '#56603F', colLit: '#8A955B', sway: 1.6 });
    K.grass(ctx, { x: 470, y: 1334, s: 1.3, t: lt + 1.9, light: L, seed: 8, n: 7, h: 46, col: '#56603F', colLit: '#8A955B', sway: 1.6 });
    K.rock(ctx, { x: 384, y: 1304, w: 34, h: 13, light: L, col: '#8D6158', colSh: '#6A4446', seed: 3 });
    G.pigeon(ctx, { x: 610, y: 1262, s: 1.8, t: lt + 0.6, dir: -1, ph: 0.9, col: '#6E6470', colLit: '#8C8290', dk: '#4D4552', light: L });
    G.pigeon(ctx, { x: 668, y: 1250, s: 1.7, t: lt + 2.1, dir: 1, ph: 0.2, col: '#6E6470', colLit: '#8C8290', dk: '#4D4552', light: L });
    K.grains(ctx, { y0: 1180, y1: 1360, x0: -300, x1: 1500, t: lt, n: 60, wind: -1, speed: 140, col: '#C99C7C', a: 0.7, hop: 6, size: 1.7, seed: 5 });
    K.sandVeil(ctx, { y: 1345, x0: -300, x1: 1500, t: lt, k: 0.9, wind: -1, n: 30, h: 170, col: '#C99A7C', a: 0.42, speed: 250, seed: 11, thK: 1.9, lenK: 1.6 });
    G.driftLeaves(ctx, { x0: -200, x1: 1400, y0: 1220, y1: 1350, t: lt, n: 6, s: 1.8, speed: 90 });
  });
  // ---- iç duvar + pencere (kamera geri çekilince kenarlardan girer) ----
  if (t >= EV.pull) cam.layer(ctx, PW, () => {
    G.interiorWall(ctx, Object.assign({ t: lt }, WIN));
    G.sillPlant(ctx, { x: WIN.x - WIN.w / 2 + 58, y: WIN.y - 10, s: 1.05, t: lt });
  });
}

module.exports = {
  draw, init, camAt,
  _geo: { shadeEdge, WIN, PW, FY },
  events: [
    { t: 16.25, k: 'cut' },
    { t: 18.60, k: 'meet', sfx: 'none' },
    { t: 19.15, k: 'handshake', sfx: 'cloth', grpStep: true },
    { t: 22.50, k: 'camera', sfx: 'whoosh' },
  ],
};
