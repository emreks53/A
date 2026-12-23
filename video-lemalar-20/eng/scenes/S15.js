// S15 (102.60–108.25) "Madem istemek insaniyetin iktizasıdır, Bâki-i Hakiki'nin yoluna sarf ediniz."
// Altın sabah. Çölü soldan sağa kat eden dümdüz bir yol (yandan bakış); yolcu (PAL) belinde tohum kesesiyle yürür, tohum serper.
// Yol hiçbir ışığa varmaz: güneş kadraj dışında (sol üst, arkada); ufuk her yerde aynı nötr sıcak pus; parıltı, hale, huzme yok.
// Yolcunun arkasında (solda) yolun iki kıyısında daha önce serpilmiş tohumlar; önünde (sağda) yol çıplak.
// Olaylar: 102.60 kesme (yolcu duruyor) · 103.20 yürümeye başlar (cloth) — kesmeden 0,6 sn sonra: açılış kompozisyonunun devamı,
//          grpStep (bağımsız olay arası 1 sn kuralı) · 103.75 ilk serpme: kol savrulur, tohumlar kavisle yola düşer (grpStep, none)
//          · 106.60 arkasındaki yol boyunca filizler kademeli fışkırır (106.6–107.5; soldan yolcuya doğru) (grow)
// Eleştirmen düzeltmeleri: filizler küçük, seyrek ve yolcudan kopuk bir öbekte kalıyordu → sık, iri, üç yapraklı; dalga
//   106.6'da kadrajın solundan başlar, 107.5'te yolcunun hemen ardına yetişir ve sonra onu izler. Yakın kıyıdakiler yolcudan sonra çizilir.
// Edep: 105.33–108.24 (Bâki-i Hakiki) arasında hiçbir ışık/gök/simge olayı yok; görsel insanda ve topraktaki filizlerde kalır.
// Katmanlar (p): gök 0 · bulut 0.06 · uzak sırt 0.1 · tepeler 0.18 / 0.32 · orta tepeler 0.55 · ODAK DÜZLÜĞÜ + YOL 1.0 (yolcu) ·
//   kumulun gölgeli yüzü 1.0 (mana yazısının zemini) · ön yamaçlar 1.4 / 1.75 · iri ot 2.1.  Kamera yolcuyu izler (sağa kayma + yavaş itme), göğe kalkmaz.
'use strict';
const G = require('./lib_G6');
const { C, K, F, Z } = G;

const T0 = 102.6, DUR = 5.65;
const T = { walk: 103.2, sow: 103.75, sprout: 106.6, sproutEnd: 107.5 };
const L = -1;
const SKY = [[0, '#8BB9DB'], [0.2, '#AECFE4'], [0.36, '#E3E2DE'], [0.46, '#F6E6CF'], [0.56, '#F8DDBA']];
const HZ = '#F6DEC0', HZF = '#EFE2DA';

// ---- geometri ----
const R1 = C.ridgeFn(664, 58, 21, { freq: 0.003, waves: 3, bumps: [[200, 260, 40], [900, 240, 52]] });
const R2 = { base: 744, items: [{ x: -300, w: 280, h: 88, a: 0.66 }, { x: 160, w: 290, h: 100, a: 0.62 }, { x: 640, w: 270, h: 86, a: 0.7 }, { x: 1110, w: 300, h: 108, a: 0.62 }, { x: 1600, w: 280, h: 94 }, { x: 2080, w: 300, h: 100 }] };
const R3 = { base: 822, items: [{ x: -200, w: 240, h: 96, a: 0.6 }, { x: 260, w: 250, h: 110, a: 0.62, rs: 0.45 }, { x: 760, w: 240, h: 92, a: 0.6 }, { x: 1240, w: 260, h: 114, a: 0.6 }, { x: 1720, w: 240, h: 98 }, { x: 2200, w: 250, h: 104 }] };
const R4 = { base: 930, items: [{ x: -120, w: 230, h: 112, a: 0.6, rs: 0.5 }, { x: 380, w: 220, h: 96, a: 0.62 }, { x: 880, w: 260, h: 128, a: 0.58, rs: 0.45 }, { x: 1380, w: 230, h: 104, a: 0.6 }, { x: 1880, w: 250, h: 120 }, { x: 2380, w: 230, h: 100 }] };
// Yol kumulun sırtına oturur: sol alttan (yakın, geniş) tırmanır, tepenin kavisini izler, sağda incelerek öbür yana aşar.
const roadC = Z.spline([[-900, 1330], [-450, 1200], [-100, 1088], [180, 1022], [440, 984], [700, 960], [960, 948], [1220, 952], [1480, 972], [1800, 1016], [2300, 1110], [3000, 1260]]);
const hFar = Z.spline([[-900, 74], [-100, 50], [440, 33], [960, 26], [1480, 19], [2300, 12], [3000, 10]]);
const hNear = Z.spline([[-900, 100], [-100, 66], [440, 41], [960, 32], [1480, 23], [2300, 15], [3000, 12]]);
const ROAD = { far: x => roadC(x) - hFar(x) + 1.5 * Math.sin(x * 0.011), near: x => roadC(x) + hNear(x) + 2 * Math.sin(x * 0.009 + 1) };
const backE = Z.spline([[-900, 1236], [-450, 1108], [-100, 1010], [180, 958], [440, 926], [700, 905], [960, 896], [1220, 908], [1480, 938], [1800, 992], [2300, 1092], [3000, 1246]]);
const lipE = Z.spline([[-900, 60], [-300, 40], [300, 20], [620, 11], [960, 13], [1400, 20], [2000, 34], [3000, 40]]);   // yolun önündeki ışıklı kum payı (genişliği değişir)
const edgeF = x => ROAD.near(x) + lipE(x);
// ön yamaçlar: N1 soldan sağa inen gölgeli yüz · N2 sağdan yükselen ışıklı yüz
const N1 = Z.spline([[-700, 1236], [-300, 1262], [60, 1330], [380, 1436], [700, 1560], [1060, 1672], [1500, 1760], [2300, 1830]]);
const N2 = Z.spline([[-400, 2010], [100, 1960], [500, 1880], [860, 1760], [1180, 1624], [1480, 1500], [1760, 1420], [2000, 1400], [2400, 1450]]);
// ---- yolcu ----
const MS = 1.42, MX0 = 440, V = 104, RAMP = 0.55;
const dist = t => G.walkDist(t, T.walk, RAMP, V);
const manX = t => MX0 + dist(t);
const manY = t => roadC(manX(t)) + 6;                 // yolun ortasında, eğimi izler
const PH0 = 0.02 * Math.PI * 2;                       // duruş: çift basış anı (iki ayak yerde) — yürüyüş bu fazdan kesintisiz başlar
const SOW_P = 1.25, SOW_0 = T.walk;                   // serpme döngüsü: 103.20'de keseye uzanır, ~103.75'te kol dışa savrulur
const sowU = t => (t - SOW_0) / SOW_P;

// el konumu (serpme pozundan; tohumların çıkış noktası). Kalça/nefes ihmal; tohum küçük.
function handAt(t) {
  const u = sowU(t); const p = F.sowPose(((u % 1) + 1) % 1);
  const sy = -144 + 2 + 0;   // SHO_Y + 2
  const [, , jx, jy] = F.joint(5, sy, p.armF[0], F.UA, p.armF[1], F.FA + F.HO);
  // yürürken üst gövde kalçadan 0.035 rad öne eğik (figure.js bow): el noktasını aynı dönüşle çevir
  const b = 0.035, cy = -90.8, hx = jx * Math.cos(b) - (jy - cy) * Math.sin(b), hy = cy + jx * Math.sin(b) + (jy - cy) * Math.cos(b);
  return [manX(t) + hx * MS, manY(t) + hy * MS - 3, p.release];
}
// tohumlar: her savuruşta 9 tane; serbest bırakma anında elden çıkar, kavisle yolun iki kıyısına düşer
const SEEDS = [];
for (let c = 0; c < 6; c++) for (let i = 0; i < 9; i++) {
  const r1 = C.hash(c * 31 + i * 7.3), r2 = C.hash(c * 17 + i * 3.1 + 5), r3 = C.hash(c * 5 + i * 11.7 + 9);
  const ts = SOW_0 + (c + 0.56 + 0.2 * r1) * SOW_P;
  SEEDS.push({ ts, dx: 26 + 100 * r2, side: r3 < 0.5 ? 0 : 1, fl: 0.36 + 0.18 * r1, arc: 30 + 40 * r2, j: r3 });
}
// yolun kıyılarında önceden serpilmiş tohum noktaları ve filiz yerleri (yolcunun arkası)
const SPROUTS = [];
for (let x = -760; x < 1400; x += 36) for (const side of [0, 1]) {
  const jx = x + (side ? 17 : 0) + (C.hash(x * 0.37 + side) - 0.5) * 34;     // elle serpilmiş gibi: aralık, boy ve sıra dışına kayma düzensiz
  if (C.hash(x * 0.73 + side * 5) < 0.1) continue;
  SPROUTS.push({ x: jx, side, s: (side ? 2.35 : 1.75) * (0.66 + 0.68 * C.hash(jx * 0.11 + 3)), dy: (C.hash(jx * 0.29 + 7) - 0.4) * (side ? 17 : 13), seed: Math.round(jx) + side * 7 });
}
const roadY = (x, side, j = 0.5) => side ? ROAD.near(x) - 4 - 6 * j : ROAD.far(x) + 4 + 5 * j;

// ---- kamera: yolcuyu izler; yolcu kadrajda soldan (x≈350) sağa (x≈690) ilerler → arkasında filizlenecek uzun yol görünür ----
const camZ = lt => 1.0 + 0.036 * lt;
const manScr = lt => 330 + 44 * Math.pow(Math.max(0, 1 - lt / 1.2), 2) + 0.52 * dist(lt + T0);
function camAt(lt) {
  const t = lt + T0, z = camZ(lt);
  const x = manX(t) - (manScr(lt) - 540) / z;
  const y = 966 + 3 * lt;                              // hafifçe iner (yer ekranda biraz yükselir), göğe kalkmaz
  return new C.Cam(x, y, z);
}
// filiz kademesi: 106.6'da kadrajın sol kenarından başlar, 107.5'te yolcunun ardına varır
// 106.6–107.5: dalga kadrajın sol kenarından yolcunun hemen ardına (manX−GAP) yetişir; sonra yolcunun ardından onu izler.
const GAP = 64;
const SPR = (() => { const c = camAt(T.sprout - T0); const xl = c.x - 540 / c.z - 40; return { xl, xr: manX(T.sproutEnd) - GAP }; })();
const spT = x => {
  if (x <= SPR.xr) return T.sprout + (T.sproutEnd - T.sprout) * C.clamp((x - SPR.xl) / (SPR.xr - SPR.xl));
  return T.sproutEnd + (x - SPR.xr) / V;              // yolcu sabit hızda; ardındaki toprak ona yetişir
};

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  const mx = manX(t), vx0 = cam.x - 560 / cam.z, vx1 = cam.x + 560 / cam.z;     // odak katmanında görünen aralık

  // ---- gök: nötr sıcak ufuk (güneş kadraj dışında) ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -260, 1000));
  cam.layer(ctx, 0.06, () => K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 7, cloudCol: '#FCF5EA', clouds: [[80, 250, 300, 19, 0.85], [220, 284, 140, 11, 0.65], [640, 196, 250, 16, 0.8], [700, 420, 320, 13, 0.5], [-120, 520, 260, 12, 0.45], [1150, 300, 240, 14, 0.7]] }));
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, R1, -1600, 2800, 1300, '#CBC1D6', '#EEE2DC', 590, 730);
    K.fog(ctx, { y: 648, h: 120, col: HZF, a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 4 });
  });
  cam.layer(ctx, 0.18, () => {
    K.dunes(ctx, Object.assign({ lit: '#EACBB8', shade: '#D8B3AA', light: L, bottom: 1400, x0: -1600, x1: 2800 }, R2));
    K.fog(ctx, { y: 702, h: 112, col: HZ, a: 0.82, t: lt, speed: 6, dir: -1, n: 6, seed: 7 });
  });
  cam.layer(ctx, 0.32, () => {
    K.dunes(ctx, Object.assign({ lit: '#F1CFA2', shade: '#DDAE8A', light: L, bottom: 1500, x0: -1600, x1: 2800, t: lt, crest: { a: 0.35, len: 80, col: '#FCEBD4', n: 4, th: 2.2, rate: 0.4 }, wind: 1 }, R3));
    K.fog(ctx, { y: 776, h: 104, col: HZ, a: 0.86, t: lt, speed: 8, dir: -1, n: 7, seed: 10 });
  });
  cam.layer(ctx, 0.55, () => {
    K.dunes(ctx, Object.assign({ lit: '#EDB680', shade: '#CF8E62', light: L, bottom: 1600, x0: -1600, x1: 3000, t: lt, ripples: { n: 4, a: 0.3, speed: 0.4, amp: 3 }, crest: { a: 0.45, len: 110, col: '#FCE6CA', n: 5, th: 3, rate: 0.5 }, wind: 1 }, R4));
    K.fog(ctx, { y: 872, h: 100, col: HZ, a: 0.82, t: lt, speed: 12, dir: -1, n: 8, seed: 13, wa: 0.65 });
  });

  // ---- ODAK: düzlük + yol + yolcu; altında gölgeli şev (mana bandı) ----
  cam.layer(ctx, 1.0, () => {
    const x0 = vx0 - 20, x1 = vx1 + 20;
    Z.face(ctx, { prof: edgeF, x0, x1, bottom: 2400, yTop: 980, yMid: 1130, yBot: 1560, c0: '#7E5558', c1: '#744A4E', c2: '#A46C5A', t: lt,
      inside: c => { // tepeden sağa kıvrılarak inen ikinci sırt (iki yakın ton) + sırta paralel ince dalgacıklar
        c.fillStyle = C.rgba('#8E6059', 0.42); c.beginPath(); c.moveTo(1180, 900); c.bezierCurveTo(1230, 1040, 1120, 1120, 1150, 1230); c.bezierCurveTo(1180, 1360, 1000, 1430, 960, 1640); c.lineTo(3400, 1640); c.lineTo(3400, 900); c.closePath(); c.fill();
        Z.slopeRipples(c, { prof: edgeF, x0: x0 - 100, x1: x1 + 100, d0: 46, d1: 620, rows: 9, flat: 0.45, flatY: 1010, t: lt, speed: -6, col: '#55353B', a: 0.27, thick: 3.6, amp: 5, len: 420, seed: 5, persp: 1.15 });
      } });
    // düzlük üst yüzü
    const top = new C.Path2D(); top.moveTo(x0, edgeF(x0)); for (let x = x0; x <= x1; x += 6) top.lineTo(x, backE(x)); for (let x = x1; x >= x0; x -= 6) top.lineTo(x, edgeF(x)); top.closePath();
    const gt = ctx.createLinearGradient(0, 900, 0, 1100); gt.addColorStop(0, '#F3D9B4'); gt.addColorStop(1, '#EBB985');
    ctx.fillStyle = gt; ctx.fill(top);
    ctx.save(); ctx.clip(top);
    Z.slopeRipples(ctx, { prof: backE, x0: x0 - 60, x1: x1 + 60, d0: 9, d1: 26, rows: 3, flat: 0, t: lt, speed: -5, col: '#D49E70', a: 0.45, thick: 2, amp: 2, len: 200, seed: 8, persp: 1.2 });
    
    // YOL: sıkışmış toprak şerit; uzak kıyısı ince gölge, yakın kıyısı ışık alan dudak; iki silik tekerlek/ayak izi çizgisi
    const road = new C.Path2D(); road.moveTo(x0, ROAD.far(x0)); for (let x = x0; x <= x1; x += 8) road.lineTo(x, ROAD.far(x)); for (let x = x1; x >= x0; x -= 8) road.lineTo(x, ROAD.near(x)); road.closePath();
    const gr = ctx.createLinearGradient(0, 925, 0, 1080); gr.addColorStop(0, '#DDAF86'); gr.addColorStop(1, '#D6A47A');
    ctx.fillStyle = gr; ctx.fill(road);
    ctx.save(); ctx.clip(road);
    ctx.fillStyle = C.rgba('#C38E68', 0.55); ctx.beginPath(); for (let x = x0; x <= x1; x += 8) ctx.lineTo(x, ROAD.far(x) - 1); for (let x = x1; x >= x0; x -= 8) ctx.lineTo(x, ROAD.far(x) + 4 + 1.5 * Math.sin(x * 0.03)); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = C.rgba('#C99670', 0.5); ctx.lineWidth = 2;
    for (const k of [0.36, 0.7]) { ctx.beginPath(); for (let x = x0; x <= x1; x += 12) { const y = C.lerp(ROAD.far(x), ROAD.near(x), k) + Math.sin(x * 0.02 + k * 9) * 0.8; if (x === x0) ctx.moveTo(x, y); else ctx.lineTo(x, y); } ctx.stroke(); }
    ctx.restore();
    ctx.fillStyle = '#EFC596'; ctx.beginPath(); for (let x = x0; x <= x1; x += 8) ctx.lineTo(x, ROAD.near(x) - 1); for (let x = x1; x >= x0; x -= 8) ctx.lineTo(x, ROAD.near(x) + 2.6); ctx.closePath(); ctx.fill();
    // yolcunun ayak izleri (arkasında, yolun ortasında)
    ctx.fillStyle = C.rgba('#B98560', 0.5);
    const stepW = F.STEP_LEN * MS;
    for (let x = MX0 - 1200; x < mx - 20; x += stepW) { const k = Math.round((x - MX0) / stepW); ctx.beginPath(); ctx.ellipse(x + 8, roadC(x + 8) + 8 + (k % 2 ? -3 : 2), 7.5, 2.1, Math.atan((roadC(x + 14) - roadC(x)) / 14), 0, 6.283); ctx.fill(); }
    ctx.restore();
    // düzlükte ve yol kıyılarında çakıllar (zemine bağlı, iki ton)
    for (let i = 0; i < 120; i++) {
      const r1 = C.hash(i * 3.7 + 0.5), r2 = C.hash(i * 7.1 + 2.2), r3 = C.hash(i * 1.9 + 4.4);
      const x = -800 + r1 * 4000; if (x < x0 || x > x1) continue; const band = r2 < 0.5 ? 0 : 1;
      const y = band ? C.lerp(ROAD.near(x) + 5, edgeF(x) - 5, r3) : C.lerp(backE(x) + 6, ROAD.far(x) - 4, r3);
      const w = (5 + 7 * r2) * (0.55 + 0.5 * hNear(x) / 50);
      K.rock(ctx, { x, y, w, h: w * 0.55, light: L, col: '#D9AE86', colSh: '#A87A58', seed: i });
    }
    // yolun arkasındaki düzlükte rüzgârla akan ince kum (döngü)
    K.grains(ctx, { prof: x => backE(x) + 18, x0: 200, x1: 1500, t: lt, n: 24, wind: -1, speed: 120, col: '#FBE6C8', a: 0.6, hop: 5, size: 1.1, seed: 33 });
    K.sandVeil(ctx, { prof: x => backE(x) + 26, x0: 0, x1: 1600, t: lt, k: 0.6, wind: -1, n: 14, h: 40, col: '#FCEFDC', a: 0.5, speed: 260, seed: 27, thK: 1.4, lenK: 1.5 });
    // şevin ışık alan dudağı
    ctx.fillStyle = '#C78A68'; ctx.beginPath(); for (let x = x0; x <= x1; x += 6) ctx.lineTo(x, edgeF(x) - 0.5); for (let x = x1; x >= x0; x -= 6) ctx.lineTo(x, edgeF(x) + 4.5 + 2.5 * Math.sin(x * 0.012)); ctx.closePath(); ctx.fill();

    // ---- yolun kıyılarında tohumlar ve filizler (yolcunun arkası) ----
    // uzak kıyıdakiler yolcudan önce, yakın kıyıdakiler (yolcunun önünde kalır) ondan sonra çizilir
    const drawSprouts = side => { for (const q of SPROUTS) {
      if (q.side !== side) continue;
      if (q.x > mx - GAP + 30) continue;        // yalnız yolcunun ardındaki yol
      if (q.x < vx0 - 60) continue;
      const y = roadY(q.x, q.side) - (q.side ? q.dy : -q.dy);
      const t0 = spT(q.x) + (q.side ? 0.05 : 0);
      const k = C.clamp((t - t0) / 0.16);
      if (k <= 0) { ctx.fillStyle = C.rgba('#6E4A33', 0.7); ctx.beginPath(); ctx.ellipse(q.x, y - 1, 1.6 * q.s, 1.0 * q.s, 0, 0, 6.283); ctx.fill(); continue; }
      G.sproutPuff(ctx, { x: q.x, y, age: t - t0, s: q.s, col: '#C99A6E' });
      G.sprout(ctx, { x: q.x, y, s: q.s, k, t: lt, light: L, seed: q.seed, tall: 0.8 + 0.5 * C.hash(q.seed) });
    } };
    drawSprouts(0);
    // bu sahnede serpilen tohumlar (uçuşta / yerde)
    for (const sd of SEEDS) {
      if (t < sd.ts) continue;
      const [hx, hy] = handAt(sd.ts);
      const lx = hx + sd.dx, ly = roadY(lx, sd.side, sd.j);
      const u = C.clamp((t - sd.ts) / sd.fl);
      const x = C.lerp(hx, lx, u), y = C.lerp(hy, ly, u) - sd.arc * 4 * u * (1 - u);
      ctx.fillStyle = u < 1 ? '#8A5E3C' : C.rgba('#6E4A33', 0.8);
      ctx.beginPath(); ctx.ellipse(x, y - (u < 1 ? 0 : 1), u < 1 ? 3.2 : 2.8, u < 1 ? 2.2 : 1.6, u * 3, 0, 6.283); ctx.fill();
    }
    // yolcu
    const w = F.walkPhase(dist(t), MS) + PH0;
    const su = sowU(t);
    const o = { x: mx, y: manY(t), s: MS, dir: 1, light: L, walk: w, pouch: true, breathe: t, haze: [HZ, 0.04] };
    if (su > 0) { const p = F.sowPose(((su % 1) + 1) % 1); o.armF = p.armF; o.handF = p.handF; }
    F.standing(ctx, o);
    drawSprouts(1);
  });

  // ---- ön yamaçlar: solda gölgeli yüz sağa iner, sağda ışıklı kumul yükselir; altın sabah ----
  const yS = 1400;
  Z.haze(ctx, { y: yS + 90, h: 460, col: '#D99A72', a: 0.28, t: lt, x0: -100, x1: 1200 });
  Z.near(ctx, cam, 1.4, 1400, yS, q => {
    const xa = q.toW(-60), xb = q.toW(1140);
    Z.hump(ctx, { prof: N1, peak: -700, light: L, x0: xa - 40, x1: xb + 40, bottom: 2500, lit: '#E9AC74', shade: '#C27B55', shade2: '#A8604A', rs: 120, gh: 900, t: lt,
      shRipples: { d0: 30, d1: 620, rows: 11, flat: 0.5, flatY: 1560, speed: -8, col: '#8E4C38', a: 0.5, colLit: '#E3A277', aLit: 0.5, thick: 6, amp: 7, len: 360, seed: 9, persp: 1.35, x0: xa - 200, x1: xb + 200 },
      rim: { col: '#FFDCA8', w: 7, ph: 1.2, x0: xa - 20, x1: xb + 20 } });
    K.sandVeil(ctx, { prof: x => N1(x) + 4, x0: xa, x1: xb + 300, t: lt + 1, k: 0.9, wind: -1, n: 34, h: 70, col: '#FFDDB0', a: 0.6, speed: 260, seed: 31, thK: 1.7, lenK: 1.3 });
    for (const [x, d, s, sd] of [[150, 26, 1.2, 3], [440, 70, 1.25, 6], [820, 24, 1.1, 9], [1180, 60, 1.2, 12], [1420, 20, 1.0, 15]]) Z.tuft(ctx, { x, y: N1(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 9, h: 62, col: '#7C6E3C', colLit: '#DCC07A', sway: 1.6 });
    Z.pebbles(ctx, { x: 560, y: N1(560) + 96, s: 1.25, light: L, seed: 4, col: '#D69E76', colSh: '#86503C' });
    Z.pebbles(ctx, { x: 1040, y: N1(1040) + 60, s: 0.95, light: L, seed: 8, n: 3, col: '#D69E76', colSh: '#86503C' });
    K.sandVeil(ctx, { prof: x => N1(x) + 90, x0: xa, x1: xb + 300, t: lt, k: 0.8, wind: -1, n: 30, h: 90, col: '#FFEAD0', a: 0.45, speed: 300, seed: 7, thK: 1.5, lenK: 1.6 });
  });
  Z.near(ctx, cam, 1.75, 1400, yS, q => {
    const xa = q.toW(-60), xb = q.toW(1140);
    Z.hump(ctx, { prof: N2, peak: 2000, light: L, x0: xa - 40, x1: xb + 40, bottom: 2500, lit: '#F2B97F', lit2: '#E39F66', shade: '#B8704E', rs: 200, gh: 520, t: lt,
      ripples: { d0: 26, d1: 520, rows: 10, flat: 0.45, flatY: 1640, speed: -10, col: '#BC774A', a: 0.55, colLit: '#FFE4B8', aLit: 0.55, thick: 6, amp: 7, len: 360, seed: 19, persp: 1.35, x0: xa - 200, x1: xb + 200 },
      rim: { col: '#FFE9C4', w: 7, ph: 0.4, x0: xa - 20, x1: xb + 20 } });
    for (const [x, d, s, sd] of [[700, 40, 1.1, 21], [1010, 60, 1.35, 24], [1290, 34, 1.2, 27], [1540, 80, 1.4, 30], [1760, 40, 1.2, 33]]) Z.tuft(ctx, { x, y: N2(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 10, h: 64, col: '#87793F', colLit: '#E2CB82', sway: 1.6 });
    Z.agave(ctx, { x: 1420, y: N2(1420) + 96, s: 1.35, t: lt, light: L, seed: 4, col: '#4C7360', colLit: '#A3C295' });
    K.sandVeil(ctx, { prof: x => N2(x) + 6, x0: xa, x1: xb + 300, t: lt + 2, k: 0.85, wind: -1, n: 30, h: 80, col: '#FFF1DC', a: 0.55, speed: 300, seed: 41, thK: 1.7, lenK: 1.5 });
  });
  Z.near(ctx, cam, 2.1, 1920, 1920, q => {
    for (const [x, y, s, n, sd] of [[250, 1950, 2.9, 15, 11], [820, 1985, 2.2, 11, 17], [1180, 1955, 2.9, 15, 14], [1640, 1980, 2.3, 12, 19], [1960, 1955, 3.0, 15, 23]])
      Z.tuft(ctx, { x, y, s, t: lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 74, col: '#6A5A33', colLit: '#CDAA62', sway: 1.6, shadow: false, heads: 0.35, headCol: '#E3C88C' });
  });
}

module.exports = {
  draw, camAt, T0,
  _geo: { n1: edgeF, P: { n1: 1 } },
  _man: t => camAt(t - T0).toScreen(manX(t), manY(t), 1),
  events: [
    { t: 102.6, k: 'cut' },
    { t: T.walk, k: 'walk', sfx: 'cloth', grpStep: true },
    { t: T.sow, k: 'sow', sfx: 'none', grpStep: true },
    { t: T.sprout, k: 'sprouts', sfx: 'grow' },
  ],
};
