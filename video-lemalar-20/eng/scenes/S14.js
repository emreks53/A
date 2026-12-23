// S14 (91.00–102.60) "Şu mesele münasebetiyle deriz: Ey insanlar! Fâni, kısa, faydasız ömrünüzü; bâki, uzun, faydalı,
// meyvedar yapmak ister misiniz?"
// Berrak sabah. Ön-solda çıplak kumda kısa, kuru bir çalı; arkadaki sırtta bir kervan (deve + yolcular = insanlar).
// Sağda bir pınarın yanında fidan. Işık soldan (sabah güneşi sol üstte), rüzgâr soldan sağa.
// Olaylar: 91.00 kesme · 93.30 kervan sırtı aşar: üç yolcu 0,4 sn arayla tepe omzunun ardından yürüyerek çıkar (tek olay) (none)
//          · 95.70 çalı kurur, büzülür, kuru yaprakları rüzgârla sağa savrulur (95.7–96.8) (wind)
//          · 97.05 kamera yolculuğu SAĞA + geri çekilme (97.05–99.3), pınarın yanındaki fidana (whoosh)
//          · 99.40 fidan boylu bir ağaca dönüşür, taç açılır, yere gölge düşer (99.4–100.3) (grow)
//          · 100.60 meyveler 3 adımda (100.6 / 101.0 / 101.4; 2.,3. adım grpStep) (pop)
//          · 101.80 iki kuş dala konar (wing) — meyve grubunun 4. adımı (grpStep): brief'teki 102.00'dan −0,2 sn; 102.60 kesmesiyle
//            bağımsız olay arası 1 sn kuralı için kademeli grubun adımı yapıldı.
// Katmanlar (p): gök 0 · güneş 0.03 · bulut 0.06 · uzak sırt 0.1 · gül tepeler 0.17 · şeftali tepeler 0.28 · KERVAN SIRTI 0.55 ·
//   ODAK 1.0 (solda kuru tepe + çalı, sağda yeşeren tepe + pınar + fidan/ağaç; gölgeli yüzleri mananın zemini) · ön yamaçlar 1.35 / 1.75 (solda kurak, sağda çayır) · kuru ot/dal ve çiçek öbekleri 2.1
// Kamera hiç durmaz; göğe kalkmaz (y yalnız artar). 91–97.05: kervan yönünde yanal kayma (46 px/sn) + hafif itme + iniş;
//   2. tur: pınarlı tepe 220 px sağa alındı → ilk yarıda kare bütünüyle kurak, yolculukla yeşile geçilir.
//   çalı açılışta ortada, kuruma anında (95.7–96.8) sol üçte birde (x≈330→265), yaprakları boş ortaya savrulur; kervanın başı x≤835.
//   99.3 sonrası ağaç x≈600→420'ye kayar; kuşların dalı güvenli alanda (x≈750–800). Ölçüm: kamera %100, yerel %4,3.
// Eleştirmen düzeltmeleri: çalı yuvarlak öbekli "mantar/brokoli" biçiminden ince çatallı dal + tek tek kopan sivri yapraklara;
//   kamera çalıyı olay anında kenara itiyordu; savrulan yaprak bulutu 98 sn'ye dek fidanın çevresinde asılı kalıyordu;
//   ön zemindeki gölge şeklinin düz üst/dik sağ kenarı kadraja giriyordu; ağaç gölgesi pınarın üstüne çiziliyordu.
'use strict';
const G = require('./lib_G6');
const { C, K, F, Z } = G;

const T0 = 91.0, DUR = 11.6;
const T = { rise: 93.3, dry: 95.7, travel: 97.05, travelEnd: 99.3, grow: 99.4, fr: [100.6, 101.0, 101.4], birds: 101.8 };
const L = -1;                                         // ışık soldan
const SKY = [[0, '#7CB4DE'], [0.2, '#A1CAE7'], [0.36, '#D0E3EE'], [0.48, '#F1EDE3'], [0.57, '#F7E6CD']];
const HZ = '#F5E5CF', HZF = '#E8E4E8';

// ---- geometri ----
const R1 = C.ridgeFn(668, 60, 11, { freq: 0.0032, waves: 3, bumps: [[-80, 200, 50], [520, 260, 34], [1180, 220, 58]] });
const R2 = { base: 742, items: [{ x: -260, w: 280, h: 86, a: 0.7 }, { x: 170, w: 300, h: 104, a: 0.65 }, { x: 640, w: 260, h: 82, a: 0.7 }, { x: 1120, w: 300, h: 110, a: 0.62 }, { x: 1600, w: 280, h: 92 }] };
const R3 = { base: 812, items: [{ x: -120, w: 230, h: 92, a: 0.6 }, { x: 330, w: 250, h: 104, a: 0.62, rs: 0.45 }, { x: 830, w: 240, h: 90, a: 0.6 }, { x: 1300, w: 260, h: 110, a: 0.6 }, { x: 1760, w: 240, h: 96 }] };
// kervan sırtı (p=0.55): uzun, yumuşak eğimli tepe çizgisi (yol) + iki omuz
const bumpG = (x, c, w, h) => h * Math.exp(-(((x - c) / w) ** 2));
const crestC = x => 806 + 0.035 * (x - 600) + 3 * Math.sin(x * 0.012 + 0.7) - bumpG(x, -120, 260, 34) - bumpG(x, 1700, 300, 40);
const SH = { base: 850, items: [{ x: 120, w: 210, h: 150, a: 0.62, rs: 0.5 }, { x: 1480, w: 240, h: 136, a: 0.6, rs: 0.45 }, { x: -620, w: 220, h: 140, a: 0.62 }, { x: 2300, w: 240, h: 130, a: 0.6 }] };
// ODAK (p=1): solda çıplak kum tepesi (çalı), sağda pınarın yeşerttiği tepe (fidan → ağaç); ikisi arasında çukur
const dryE = Z.spline([[-900, 1210], [-450, 1120], [-120, 1066], [180, 1046], [420, 1050], [660, 1080], [900, 1138], [1200, 1235], [1600, 1380]]);    // gölge yüzünün başı
const dryB = Z.spline([[-900, 1190], [-450, 1076], [-120, 1004], [160, 972], [380, 966], [620, 994], [860, 1070], [1080, 1176], [1300, 1282], [1600, 1379]]);  // tepenin ufuk çizgisi
const oasE = Z.spline([[380, 1800], [640, 1330], [780, 1200], [910, 1100], [1050, 1052], [1220, 1036], [1400, 1040], [1600, 1062], [1840, 1100], [2220, 1160], [2920, 1220]]);
const oasB = Z.spline([[380, 1800], [640, 1329], [780, 1199], [910, 1096], [1020, 1018], [1150, 972], [1300, 956], [1480, 964], [1680, 996], [1920, 1052], [2320, 1130], [2920, 1200]]);
// ön yamaçlar: D1 kuru kumul (tepesi görünür: ışıklı yüz + keskin kıvrımlı gölge yüz) · V1 yeşeren yamaç sağa yükselir · D2/V2 köşe yamaçları
const D1 = Z.spline([[-900, 1700], [-450, 1610], [-80, 1486], [230, 1372], [450, 1322], [620, 1334], [820, 1432], [1060, 1586], [1340, 1730], [1800, 1850]]);
const V1 = Z.spline([[797, 1980], [1057, 1830], [1277, 1690], [1517, 1534], [1767, 1400], [2017, 1318], [2217, 1296], [2497, 1340], [2997, 1500]]);
const D2 = Z.spline([[-900, 1560], [-420, 1600], [-120, 1672], [160, 1762], [420, 1836], [800, 1890], [1500, 1960]]);
const V2 = Z.spline([[685, 1960], [945, 1860], [1185, 1690], [1365, 1590], [1515, 1556], [1675, 1590], [1885, 1690], [2145, 1800], [2485, 1880], [3085, 1930]]);

const BUSH = { x: 320, y: 1030, s: 2.5, seed: 2 };
const TREE = { x: 1200, y: 1010, s: 1.78, seed: 3 };
const POOL = { x: 1366, y: 1014, w: 100, h: 15 };

// ---- kervan (p=0.55 katman koordinatı) ----
const V = 40;                                         // yürüyüş hızı (px/sn)
const SC = 0.46, SCM = 0.52;                          // yolcu ve deve ölçeği
const PAL_B = Object.assign({}, F.PAL, { robe: '#77684C', robeLit: '#988865', robeDk: '#574B36', sash: '#C9A25E', sashSh: '#A27F45' });
const PAL_C = Object.assign({}, F.PAL, { robe: '#4E6470', robeLit: '#6C8794', robeDk: '#394A54', sash: '#D6C49C', sashSh: '#B19E76' });
const PAL_D = Object.assign({}, F.PAL, { robe: '#8A5844', robeLit: '#AA7559', robeDk: '#653F30', sash: '#DCC9A0', sashSh: '#B7A27A' });
// Sırtın solunda gerçek bir tepe omzu (KN): yol omzun ARDINDAN dolanıp sırta çıkar. Yolcular 93.3'ten itibaren 0,4 sn arayla omzun inen
// eğimi boyunca yürüyerek belirir (önce baş, ~1,8 sn'de ayak); hiç dikey hareketleri yoktur. Kervanın devesi de aynı yerden çıkmıştır.
const KN = { x: 184, h: 97, wl: 330, wr: 178 };
const knoll = x => { const u = (x - KN.x) / (x < KN.x ? KN.wl : KN.wr); return Math.abs(u) >= 1 ? 0 : KN.h * Math.pow(Math.cos(u * Math.PI / 2), 2); };
const ridgeC = x => crestC(x) - knoll(x);                // görünen sırt çizgisi
const WALK0 = 222;                                       // başın omzun üstünden ilk göründüğü x
const WALKERS = [{ ta: T.rise, v: 76, v1: 46, pal: PAL_B, ph: 0.3, s: 1 }, { ta: T.rise + 0.4, v: 67, v1: 41, pal: PAL_C, ph: 1.9, s: 0.97 }, { ta: T.rise + 0.8, v: 59, v1: 36, pal: PAL_D, ph: 3.1, s: 1.02 }];
const walkD = (R, u) => u < 1.6 ? R.v * u : R.v * 1.6 + R.v1 * (u - 1.6) + (R.v - R.v1) * 0.5 * (1 - Math.exp(-(u - 1.6) * 2));   // sırta çıkınca adım yavaşlar, aralar açılır
const VC = 64;                                        // deve biraz hızlı: ağaç büyüdüğünde gövdenin sağında, açıkta kalır
const camelX = t => 440 + VC * (t - T0);
const leadX = t => camelX(t) + 116;

// ---- kamera ----
const XS = 300, VX = 46, ZS = 1.10, X_END = 1150, Z_END = 0.97;
function camAt(lt) {
  const t = lt + T0;
  const a = Math.min(t, T.travel) - T0;
  let x = XS + VX * a, z = ZS + 0.02 * a, y = 971 + 6 * a;
  if (t > T.travel) {
    const e = C.camEase((t - T.travel) / (T.travelEnd - T.travel));
    const b = Math.max(0, t - T.travelEnd);
    x = C.lerp(x, X_END, e) + 52 * b; z = C.lerp(z, Z_END, e) + 0.021 * b; y = C.lerp(y, 986, e) + 3 * b;
  }
  return new C.Cam(x, y, z);
}

// yerden ve havadan kum tülü (rüzgâr soldan): kuruma anında güçlenir
const gustK = t => C.ss(C.prog(t, T.dry - 0.15, 0.45)) * (1 - C.ss(C.prog(t, T.dry + 0.9, 0.6)));

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  const gk = gustK(t);

  // ---- gök ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -260, 1000));
  cam.layer(ctx, 0.03, () => { C.sunDisc(ctx, 176, 262, 150, 'rgba(0,0,0,0)', '#FFF4DE', 3.0, 0.42); C.sunDisc(ctx, 176, 262, 42, '#FFFAEE', '#FDEBCB', 4.4, 0.62); });
  cam.layer(ctx, 0.06, () => K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 6, cloudCol: '#FCF8F1', clouds: [[520, 236, 290, 19, 0.9], [640, 268, 150, 11, 0.7], [-60, 470, 240, 12, 0.6], [760, 520, 320, 13, 0.55], [90, 196, 170, 12, 0.7], [1180, 330, 260, 15, 0.8]] }));

  // ---- uzak katmanlar ----
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, R1, -1600, 2800, 1300, '#C6C5DC', '#EAE4E5', 590, 730);
    K.fog(ctx, { y: 650, h: 120, col: HZF, a: 0.85, t: lt, speed: 4, dir: 1, n: 5, seed: 3 });
  });
  cam.layer(ctx, 0.17, () => {
    K.dunes(ctx, Object.assign({ lit: '#E6D2C9', shade: '#D6BBB8', light: L, bottom: 1400, x0: -1600, x1: 2800 }, R2));
    K.fog(ctx, { y: 700, h: 112, col: HZ, a: 0.82, t: lt, speed: 6, dir: 1, n: 6, seed: 6 });
  });
  cam.layer(ctx, 0.28, () => {
    K.dunes(ctx, Object.assign({ lit: '#F0D6B3', shade: '#DEB89A', light: L, bottom: 1500, x0: -1600, x1: 2800, t: lt, crest: { a: 0.35, len: 80, col: '#FBEEDC', n: 4, th: 2.2, rate: 0.4 }, wind: 1 }, R3));
    K.fog(ctx, { y: 768, h: 104, col: HZ, a: 0.86, t: lt, speed: 8, dir: 1, n: 7, seed: 9 });
  });

  // ---- KERVAN SIRTI (p=0.55) ----
  cam.layer(ctx, 0.55, () => {
    const hzK = [HZ, 0.2];
    K.dunes(ctx, Object.assign({ lit: '#ECCBA4', shade: '#D8AC8E', light: L, bottom: 1400, x0: -1600, x1: 2800, t: lt, crest: { a: 0.35, len: 90, col: '#FBEEDC', n: 4, th: 2.4, rate: 0.45 }, wind: 1 }, SH));
    K.fog(ctx, { y: 760, h: 90, col: HZ, a: 0.5, t: lt, speed: 9, dir: 1, n: 5, seed: 17, base: false });
    // deve + önde yularını tutan yolcu + arkadan gelen üç yolcu: omzun hizasındayken sırt gövdesinden ÖNCE çizilir (omuz örter), çıkınca üstte
    const caravan = () => {
      const cx = camelX(t), lx = leadX(t);
      const lo = { x: lx, y: crestC(lx), s: SC, dir: 1, light: L, pal: F.PAL2, walk: F.walkPhase(VC * (t - T0) + 30, SC), haze: hzK, handF: 'fist', out: {} };
      const cm = G.camel(ctx, { x: cx, y: crestC(cx), s: SCM, dir: 1, light: L, dist: VC * (t - T0), haze: [HZ, 0.1], t: lt });
      F.standing(ctx, lo);
      // yular ipi (eldem başa, hafif sarkık)
      const hb = [lo.out.handF.x, lo.out.handF.y], ha = cm.halter;
      ctx.strokeStyle = C.rgba('#5A4232', 0.85); ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(ha[0], ha[1]); ctx.quadraticCurveTo((ha[0] + hb[0]) / 2, Math.max(ha[1], hb[1]) + 7, hb[0], hb[1]); ctx.stroke();
    };
    const front = [], camelBehind = camelX(t) < 440 + 66;
    if (camelBehind) caravan();
    for (const R of WALKERS) {
      const u = t - R.ta + 0.12; if (u <= 0) continue;
      const d = walkD(R, u), x = WALK0 + d, sc = SC * R.s;
      const o = { x, y: crestC(x), s: sc, dir: 1, light: L, pal: R.pal, walk: F.walkPhase(d, sc) + R.ph, staff: true, haze: hzK };
      if (x < KN.x + KN.wr + 34) F.standing(ctx, o); else front.push(o);
    }
    // sırt gövdesi: tepe çizgisinin altında hafif gölgeli dik yamaç, aşağıda ışıklı yüz; dibi pusa açılır
    const x0 = -1400, x1 = 2800, bot = 1500;
    const sil = new C.Path2D(); sil.moveTo(x0, bot); for (let x = x0; x <= x1; x += 6) sil.lineTo(x, ridgeC(x)); sil.lineTo(x1, bot); sil.closePath();
    const g = ctx.createLinearGradient(0, 790, 0, 975); g.addColorStop(0, '#E2A678'); g.addColorStop(0.7, '#E9BC92'); g.addColorStop(1, '#F0D0AC');
    ctx.fillStyle = g; ctx.fill(sil);
    ctx.save(); ctx.clip(sil);
    // omuz: ışık soldan → sol yanı aydınlık, sağ yanı (yolcuların önünden indiği yüz) keskin kıvrımla gölgede
    if (cam.x < 1000) {
      const kx = KN.x, ky = ridgeC(kx), gl = ctx.createLinearGradient(0, ky, 0, ky + 170); gl.addColorStop(0, '#F0C699'); gl.addColorStop(1, 'rgba(233,185,142,0)');
      ctx.fillStyle = gl; ctx.fillRect(x0, ky - 4, kx + 330 - x0, 176);
      ctx.fillStyle = '#CB8E69'; ctx.beginPath(); ctx.moveTo(kx, ky - 6); for (let x = kx; x <= kx + KN.wr + 120; x += 6) ctx.lineTo(x, ridgeC(x) - 3);
      const ex = kx + KN.wr + 120, ey = crestC(ex); ctx.lineTo(ex, ey + 8); ctx.bezierCurveTo(kx + 190, ey + 24, kx + 120, ey + 30, kx + 74, ey + 48); ctx.bezierCurveTo(kx + 60, ey + 8, kx + 40, ey - 34, kx + 20, ey - 56); ctx.bezierCurveTo(kx + 6, ey - 72, kx + 2, ky + 14, kx, ky - 6); ctx.closePath(); ctx.fill();
    }
    // tepe çizgisinin hemen altında ince, keskin bir gölge şeridi (dik yamaç)
    ctx.fillStyle = '#CF916B'; ctx.beginPath();
    const xk = KN.x + KN.wr;   // omzun sağından başlar, incelerek
    for (let x = xk; x <= x1; x += 8) ctx.lineTo(x, crestC(x) - 1);
    for (let x = x1; x >= xk; x -= 8) ctx.lineTo(x, crestC(x) + 9 + 5 * Math.sin(x * 0.006 + 1.3) + 4 * Math.sin(x * 0.017));
    ctx.closePath(); ctx.fill();
    K.rippleField(ctx, { x0: -800, x1: 2400, y0: 828, y1: 944, rows: 5, t: lt, speed: 5, col: '#C98B63', a: 0.35, thick: 2, amp: 3, len: 240, seed: 4, persp: 1.2 });
    ctx.restore();
    if (!camelBehind) caravan();
    for (const o of front) F.standing(ctx, o);
    K.fog(ctx, { y: 918, h: 90, col: HZ, a: 0.62, t: lt, speed: 11, dir: 1, n: 8, seed: 14, wa: 0.6 });
  });

  // ---- ODAK (p=1): solda çıplak kum tepesi (çalı), sağda pınarın yeşerttiği tepe (fidan → ağaç) ----
  cam.layer(ctx, 1.0, () => {
    const vx0 = cam.x - 570 / cam.z, vx1 = cam.x + 570 / cam.z;
    const slab = (top, bot, xa, xb, fill) => { const p = new C.Path2D(); p.moveTo(xa, bot(xa)); for (let x = xa; x <= xb; x += 6) p.lineTo(x, top(x)); for (let x = xb; x >= xa; x -= 6) p.lineTo(x, bot(x)); p.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(p); } return p; };
    // --- kuru tepe ---
    if (vx0 < 1600) {
      const x1 = Math.min(1600, vx1);
      Z.face(ctx, { prof: dryE, x0: vx0, x1, bottom: 2400, yTop: 1040, yMid: 1190, yBot: 1600, c0: '#7E5A66', c1: '#76505A', c2: '#A27062', t: lt, inside: c => {
        c.fillStyle = C.rgba('#925F62', 0.42); c.beginPath(); c.moveTo(420, 1000); c.bezierCurveTo(330, 1110, 180, 1150, 150, 1270); c.bezierCurveTo(120, 1390, -80, 1450, -160, 1640); c.lineTo(-1200, 1640); c.lineTo(-1200, 1000); c.closePath(); c.fill();
        Z.slopeRipples(c, { prof: dryE, x0: vx0 - 100, x1: x1 + 100, d0: 46, d1: 620, rows: 9, flat: 0.45, flatY: 1070, t: lt, speed: 6, col: '#583A44', a: 0.28, thick: 3.6, amp: 5, len: 420, seed: 5, persp: 1.15 });
      } });
      const gt = ctx.createLinearGradient(0, 960, 0, 1110); gt.addColorStop(0, '#F5E0C2'); gt.addColorStop(1, '#ECBE8A');
      const top = slab(dryB, dryE, vx0, x1, gt);
      ctx.save(); ctx.clip(top); Z.slopeRipples(ctx, { prof: dryB, x0: vx0 - 60, x1: x1 + 60, d0: 14, d1: 74, rows: 5, flat: 0, t: lt, speed: 9, col: '#D09A6C', a: 0.5, thick: 2.6, amp: 3, len: 220, seed: 8, persp: 1.2 }); ctx.restore();
      ctx.fillStyle = '#CB906C'; ctx.beginPath(); for (let x = vx0; x <= x1; x += 6) ctx.lineTo(x, dryE(x) - 0.5); for (let x = x1; x >= vx0; x -= 6) ctx.lineTo(x, dryE(x) + 4.5 + 2.5 * Math.sin(x * 0.012)); ctx.closePath(); ctx.fill();
    }
    // --- yeşeren tepe ---
    if (vx1 > 400) {
      const x0 = Math.max(400, vx0);
      Z.face(ctx, { prof: oasE, x0, x1: vx1, bottom: 2400, yTop: 1030, yMid: 1180, yBot: 1600, c0: '#8A616A', c1: '#805A64', c2: '#A87866', t: lt, rim: { col: '#C9D98C', w: 5, f: x => C.clamp((830 - x) / 200) }, inside: c => {
        // tepenin sol yanı ışıkta (açık yeşil, sırt çizgisine kadar dolu), sağ yanı keskin bir kıvrımla gölgede: tek, bütün bir tepe
        const gf = c.createLinearGradient(0, 1030, 0, 1650); gf.addColorStop(0, '#93A565'); gf.addColorStop(0.45, '#7C955B'); gf.addColorStop(1, '#6A8F58'); c.fillStyle = gf; c.fillRect(300, 980, 900, 900);
        const tongue = d => { c.beginPath(); c.moveTo(930 + d, 980); c.bezierCurveTo(1010 + d, 1110, 960 + d, 1190, 900 + d, 1290); c.bezierCurveTo(850 + d, 1380, 890 + d, 1470, 830 + d, 1700); c.lineTo(3000, 1700); c.lineTo(3000, 980); c.closePath(); c.fill(); };
        const gg = c.createLinearGradient(0, 1030, 0, 1600); gg.addColorStop(0, '#376450'); gg.addColorStop(0.27, '#33604D'); gg.addColorStop(1, '#4C8A5C');
        c.fillStyle = '#5B8560'; tongue(-142); c.fillStyle = gg; tongue(-135);   // sınır "kalıcı" yazısı belirmeden (98.07) kutunun soluna geçer
        c.fillStyle = C.rgba('#274F41', 0.4); c.beginPath(); c.moveTo(1230, 1000); c.bezierCurveTo(1340, 1110, 1460, 1150, 1490, 1270); c.bezierCurveTo(1520, 1390, 1680, 1460, 1760, 1640); c.lineTo(3000, 1640); c.lineTo(3000, 1000); c.closePath(); c.fill();
        Z.slopeRipples(c, { prof: oasE, x0: x0 - 100, x1: vx1 + 100, d0: 46, d1: 620, rows: 8, flat: 0.4, flatY: 1070, t: lt, speed: 4, col: '#264A3C', a: 0.28, thick: 4, amp: 5, len: 420, seed: 7, persp: 1.15 });
        G.meadow(c, { prof: oasE, x0: Math.max(870, vx0), x1: vx1, d0: 26, d1: 540, rows: 8, gap: 128, h: 15, flat: 0.4, flatY: 1070, t: lt, light: L, seed: 3, col: C.rgba('#264E3E', 0.55), colLit: C.rgba('#5A9468', 0.5), persp: 1.2, sway: 0.8 });
      } });
      const gt = ctx.createLinearGradient(740, 0, 1100, 0); gt.addColorStop(0, '#DDBF86'); gt.addColorStop(0.45, '#A9C678'); gt.addColorStop(1, '#82BE68');
      const top = slab(oasB, oasE, x0, vx1, gt);
      ctx.save(); ctx.clip(top); G.meadow(ctx, { prof: oasB, x0: Math.max(960, vx0), x1: vx1, d0: 14, d1: 86, rows: 5, gap: 60, h: 15, flat: 0, t: lt, light: L, seed: 9, col: '#5DA657', colLit: '#B6DE8E', persp: 1.1 }); ctx.restore();
      ctx.fillStyle = '#A8D682'; ctx.beginPath(); for (let x = Math.max(760, x0); x <= vx1; x += 6) ctx.lineTo(x, oasE(x) - 0.5); for (let x = vx1; x >= Math.max(760, x0); x -= 6) ctx.lineTo(x, oasE(x) + (4 + 2.5 * Math.sin(x * 0.012)) * C.clamp((x - 760) / 120)); ctx.closePath(); ctx.fill();
    }
    // ---- ağacın gölgesi + ağaç (fidan → boylu ağaç → meyve) ----
    const gw = C.prog(t, T.grow, 0.97);
    const grow = gw <= 0 ? 0 : C.lerp(gw, C.ss(gw), 0.35);   // düzgün hızlanıp yavaşlar: her öbeğin açılışı görülür
    G.treeShadow(ctx, { x: TREE.x, y: TREE.y + 3, s: TREE.s, light: L, k: C.ss(C.prog(t, T.grow + 0.5, 0.45)), col: '#3F7D4C', a: 0.5, w: 0.86, h: 1.0 });
    K.pool(ctx, { x: POOL.x, y: POOL.y, w: POOL.w, h: POOL.h, t: lt, light: L, water: '#9ACBE6', waterDeep: '#6FA6CF', rim: '#C9B084', rimSh: '#5F8F55', rimW: 6, shimmer: 7, rings: ringList(lt) });
    K.rock(ctx, { x: POOL.x + 84, y: POOL.y - 6, w: 44, h: 25, light: L, col: '#CDAA8D', colSh: '#8E6E5A', seed: 2 }); K.rock(ctx, { x: POOL.x + 112, y: POOL.y + 2, w: 24, h: 13, light: L, col: '#CDAA8D', colSh: '#8E6E5A', seed: 4 });
    Z.reeds(ctx, { x: POOL.x + 66, y: POOL.y - 8, s: 0.95, n: 9, h: 92, t: lt, light: L, seed: 5, col: '#3F8A4F', colLit: '#8FCB74', sway: 1.4 });
    for (const [x, y, s, sd, n] of [[1082, 1016, 0.9, 3, 8], [1032, 1040, 0.8, 4, 7], [1250, 1032, 0.8, 7, 7], [1502, 1024, 1.05, 8, 10], [1590, 1036, 1.0, 10, 9], [1700, 1052, 1.1, 12, 9]]) Z.tuft(ctx, { x, y, s, t: lt + sd * 0.3, light: L, seed: sd, n, h: 50, col: '#358A4C', colLit: '#8CCB74', sway: 1.5 });
    for (const [x, y, s, st, sd, pk] of [[1120, 1036, 0.72, 40, 2, 0], [1146, 1040, 0.6, 30, 5, 1], [1476, 1036, 0.8, 46, 9, 0], [1536, 1040, 0.7, 40, 12, 1], [1624, 1050, 0.85, 48, 15, 0]]) Z.flower(ctx, { x, y, s, stem: st, r: 21, t: lt + sd * 0.4, light: L, seed: sd, pet: pk ? '#FAC9D5' : '#FFFFFF', petSh: pk ? '#EFA2B6' : '#EADCE6', sway: 1.4 });
    const fr = T.fr.map(f => C.prog(t, f, 0.16));
    const tb = { x: TREE.x, y: TREE.y, s: TREE.s, grow, t: lt, light: L, seed: TREE.seed, sway: 1.6 };
    const land = C.prog(t, T.birds + 0.42, 0.5), dip = 5 * Math.sin(Math.PI * land) * (1 - land);      // kuşlar konunca dal hafifçe esner
    const tr = G.perchBranch(ctx, Object.assign({ side: 1, dip }, tb)) || {};             // taçtan doğal kıvrımla çıkan yapraklı dal
    G.fruitTree(ctx, Object.assign({ fruits: fr, perch: false }, tb));
    // kuşlar (101.8): sağdan süzülüp dala konar
    if (tr.perch && t > T.birds - 0.05) {
      const tg = [tr.perch2, tr.perch];   // ilk kuş içeri, ikincisi uca: yolları kesişmez
      for (let i = 0; i < 2; i++) {
        const t0 = T.birds + i * 0.12, u = C.clamp((t - t0) / 0.55); if (t < t0) continue;
        const e = C.easeOut(u);
        const sx = tg[i][0] + 470 + i * 60, sy = tg[i][1] - 120 - i * 130;   // iki kuş ayrı yükseklikten gelir, dalda ayrı yere konar
        const x = C.lerp(sx, tg[i][0], e), y = C.lerp(sy, tg[i][1], e) - Math.sin(Math.PI * e) * 30;
        const k = C.ss((u - 0.8) / 0.2);        // kanat uçuş boyunca açık, ancak konarken kapanır
        G.songbird(ctx, { x, y, s: 1.75, dir: -1, k, t: t + i * 0.13, flap: 7, tilt: (1 - k) * 0.15 });
      }
    }
    // ---- kuru çalı ----
    const dry = 0.5 + 0.5 * C.ss(C.prog(t, T.dry, 0.55));
    const shrink = C.easeInOut(C.prog(t, T.dry + 0.1, 0.7));
    const loss = C.clamp((t - (T.dry + 0.3)) / 0.75);
    G.rootShadow(ctx, { x: BUSH.x, y: BUSH.y + 6, w: 52, len: 128, light: L, slope: 0.01, col: '#D9AC7F' });
    const leaves = G.dryBush(ctx, { x: BUSH.x, y: BUSH.y, s: BUSH.s, t: lt, light: L, seed: BUSH.seed, dry, shrink, loss, gust: gk, wind: 1 });
    G.rootMound(ctx, { x: BUSH.x + 4, y: BUSH.y + 3, w: 48, h: 17, light: L, slope: 0.01, lit: '#F3D4AC', sh: '#DDAF83' });   // kök kumun içinde
    // çalının dibinde birkaç çakıl
    K.rock(ctx, { x: BUSH.x + 58, y: BUSH.y + 4, w: 16, h: 8, light: L, col: '#CFA582', colSh: '#9A7257', seed: 6 });
    K.rock(ctx, { x: BUSH.x - 64, y: BUSH.y + 6, w: 11, h: 6, light: L, col: '#CFA582', colSh: '#9A7257', seed: 8 });
    G.flyingLeaves(ctx, { t, leaves, lossAt: thr => T.dry + 0.3 + thr * 0.75, wind: 1, s: BUSH.s, speed: 170, life: 0.8, maxY: 1060 });
    // rüzgâr: düzlük boyunca kum tülü (kuruma anında yoğunlaşır)
    K.sandVeil(ctx, { prof: x => dryB(x) + 48, x0: -300, x1: 860, t: lt, k: 0.5 + 0.5 * gk, wind: 1, n: 18, h: 70, col: '#FCEFDC', a: 0.55, speed: 280, seed: 21, thK: 1.6, lenK: 1.5 });
    K.grains(ctx, { prof: x => dryB(x) + 36, x0: -300, x1: 800, t: lt, n: 26, wind: 1, speed: 110 + 150 * gk, col: '#FBE6C8', a: 0.6, hop: 6, size: 1.1, seed: 31 });
  });

  // ---- ön yamaçlar: solda kuru kumul, sağda yeşeren yamaç; kamera kuraklıktan berekete geçer ----
  const yS = 1400;
  const grn = C.camEase((t - T.travel) / (T.travelEnd - T.travel));       // 0 kurak → 1 yeşermiş
  Z.haze(ctx, { y: yS + 80, h: 440, col: C.mix('#D6A27F', '#86BE8E', grn), a: 0.24, t: lt, x0: -100, x1: 1200 });
  const vis = (q, x, m = 260) => { const X = q.toS(x, 1400)[0]; return X > -m && X < 1080 + m; };
  const fl = (x, y, s, st, sd, r = 24) => { const pk = sd % 3 === 1; Z.flower(ctx, { x, y, s, stem: st, r, t: lt + sd * 0.3, light: L, seed: sd, pet: pk ? '#FAC9D5' : '#FFFFFF', petSh: pk ? '#EFA2B6' : '#EADCE6', sway: 1.6 }); };
  Z.near(ctx, cam, 1.35, 1400, yS, q => {
    const xa = q.toW(-60), xb = q.toW(1140);
    if (xa < 1900) {
      Z.hump(ctx, { prof: D1, peak: 470, light: L, x0: xa - 40, x1: xb + 40, bottom: 2500, lit: '#F0BC88', lit2: '#E2A26E', shade: '#BD7E5C', shade2: '#A4644B', rs: 230, cy: 620, gh: 620, t: lt,
        ripples: { d0: 26, d1: 640, rows: 12, flat: 0.5, flatY: 1600, speed: 9, col: '#B9744B', a: 0.55, colLit: '#FFE3BC', aLit: 0.55, thick: 6, amp: 7, len: 360, seed: 9, persp: 1.35, x0: xa - 200, x1: xb + 200 },
        shRipples: { d0: 34, d1: 560, rows: 9, flat: 0.4, flatY: 1640, speed: 8, col: '#8A4D3B', a: 0.45, thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3, x0: xa - 200, x1: xb + 200 },
        rim: { col: '#FFE9CB', w: 6, ph: 1.2, x0: xa - 20, x1: 640 } });
      K.sandVeil(ctx, { prof: x => D1(x) + 4, x0: xa, x1: Math.min(xb + 100, 1300), t: lt + 1, k: 0.85 + 0.15 * gk, wind: 1, n: 30, h: 76, col: '#FFE6C4', a: 0.62, speed: 260, seed: 31, thK: 1.7, lenK: 1.3 });
      const rooted = (x, d, w, h, lit, sh, shd, fn) => { const y = D1(x) + d, sl = (D1(x + 30) - D1(x - 30)) / 60, o = { x, y: y + 3, w, h, slope: sl * 0.8, light: L, lit, sh, col: shd }; G.rootShadow(ctx, Object.assign({}, o, { y: y + 5 })); fn(y); G.rootMound(ctx, o); };
      if (vis(q, -30)) rooted(-30, 40, 46, 17, '#F3C795', '#D3966A', '#CF9468', y => G.deadBranch(ctx, { x: -30, y, s: 1.9, h: 58, w: 5.5, ang: 0.3, seed: 5, t: lt, light: L, col: '#6B4A3A', colLit: '#B08563' }));
      if (vis(q, 770)) rooted(770, 34, 32, 12, '#CB8D68', '#A2664C', '#99604A', y => G.deadBranch(ctx, { x: 770, y, s: 1.2, h: 50, w: 5, ang: 0.3, seed: 2, t: lt, light: L, col: '#583A30', colLit: '#A0755A' }));
      Z.pebbles(ctx, { x: 150, y: D1(150) + 96, s: 1.25, light: L, seed: 4 }); Z.pebbles(ctx, { x: 560, y: D1(560) + 210, s: 1.1, light: L, seed: 8, n: 3, col: '#C08D6C', colSh: '#7A4A3A' });
      for (const [x, d, s, sd] of [[-250, 40, 1.1, 3], [300, 130, 1.15, 6], [-90, 230, 1.3, 13], [880, 60, 1.0, 9], [430, 330, 1.35, 16]]) if (vis(q, x)) Z.tuft(ctx, { x, y: D1(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 7, h: 52, dry: 0.75, col: '#8E8446', colLit: '#D1BE74', sway: 1.5 + gk });
      K.sandVeil(ctx, { prof: x => D1(x) + 120, x0: xa, x1: Math.min(xb + 100, 1200), t: lt, k: 0.8, wind: 1, n: 26, h: 100, col: '#FFF2E0', a: 0.5, speed: 300, seed: 7, thK: 1.5, lenK: 1.6 });
    }
    if (xb > 1000) {
      Z.hump(ctx, { prof: V1, peak: 2217, light: L, x0: Math.max(797, xa - 40), x1: xb + 40, bottom: 2500, lit: '#80C36C', lit2: '#57A65C', shade: '#2F7F4C', rs: 200, gh: 620, t: lt,
        ripples: { d0: 40, d1: 620, rows: 8, flat: 0.45, flatY: 1600, speed: 5, col: '#459450', a: 0.42, colLit: '#B3E08C', aLit: 0.45, thick: 8, amp: 8, len: 400, seed: 9, persp: 1.3, x0: xa - 100, x1: xb + 100 },
        rim: { col: '#DCF2AE', w: 7, ph: 1.2, x0: Math.max(817, xa - 20), x1: xb + 20 },
        inside: c => G.meadow(c, { prof: V1, x0: Math.max(917, xa), x1: xb, d0: 26, d1: 560, rows: 8, gap: 92, h: 24, flat: 0.45, flatY: 1600, t: lt, light: L, seed: 6, col: '#3F924E', colLit: '#AEDF88', persp: 1.3, sway: 1.5 }) });
      for (const [x, d, s, sd] of [[1227, 40, 1.0, 3], [1427, 30, 1.15, 6], [1587, 130, 1.3, 9], [1717, 26, 1.1, 12], [1937, 40, 1.3, 15], [2137, 30, 1.2, 18]]) if (vis(q, x)) Z.tuft(ctx, { x, y: V1(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 10, h: 62, col: '#2F8549', colLit: '#A2DA82', sway: 1.8 });
      for (const [x, d, s, st, sd] of [[1497, 84, 1.05, 54, 21], [1541, 104, 0.85, 40, 22], [1667, 70, 1.0, 52, 24], [1827, 78, 1.2, 60, 27], [1873, 100, 0.95, 42, 28], [1757, 220, 1.3, 60, 30], [2017, 120, 1.25, 58, 33], [1377, 190, 1.1, 50, 36]]) if (vis(q, x)) fl(x, V1(x) + d, s, st, sd);
    }
  });
  Z.near(ctx, cam, 1.75, 1400, yS, q => {
    const xa = q.toW(-60), xb = q.toW(1140);
    if (xa < 1300) {
      Z.hump(ctx, { prof: D2, peak: -900, light: L, x0: xa - 40, x1: Math.min(xb + 40, 1500), bottom: 2500, lit: '#EDB27E', shade: '#A9664C', shade2: '#8E5344', rs: 100, gh: 700, t: lt,
        shRipples: { d0: 30, d1: 420, rows: 7, flat: 0.35, flatY: 1760, speed: 9, col: '#7C4438', a: 0.45, thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3, x0: xa - 200, x1: xb + 200 },
        rim: { col: '#FFDDB0', w: 7, ph: 0.4, x0: xa - 20, x1: Math.min(xb + 20, 1400) } });
      for (const [x, d, s, sd] of [[-150, 26, 1.1, 21], [190, 30, 1.2, 24], [520, 26, 1.1, 27]]) if (vis(q, x)) Z.tuft(ctx, { x, y: D2(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 8, h: 58, dry: 0.7, col: '#86783F', colLit: '#D6BE76', sway: 1.6 + gk });
    }
    if (xb > 805) {
      Z.hump(ctx, { prof: V2, peak: 1515, light: L, x0: Math.max(685, xa - 40), x1: xb + 40, bottom: 2500, lit: '#63B163', lit2: '#459654', shade: '#33834D', shade2: '#266D43', rs: 200, gh: 420, t: lt,
        shRipples: { d0: 34, d1: 420, rows: 6, flat: 0.35, flatY: 1760, speed: 5, col: '#205F3B', a: 0.4, thick: 8, amp: 8, len: 400, seed: 25, persp: 1.3, x0: xa - 100, x1: xb + 100 },
        rim: { col: '#B9E592', w: 7, ph: 0.4, x0: Math.max(705, xa - 20), x1: xb + 20 },
        inside: c => G.meadow(c, { prof: V2, x0: Math.max(805, xa), x1: xb, d0: 24, d1: 380, rows: 5, gap: 96, h: 28, flat: 0.35, flatY: 1760, t: lt, light: L, seed: 8, col: '#22663F', colLit: '#74C070', persp: 1.3, sway: 1.5 }) });
      for (const [x, d, s, sd] of [[1145, 30, 1.1, 3], [1345, 26, 1.2, 6], [1715, 28, 1.3, 9], [2005, 26, 1.2, 12]]) if (vis(q, x)) Z.tuft(ctx, { x, y: V2(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 10, h: 64, col: '#22713F', colLit: '#84CC74', sway: 1.8 });
      for (const [x, d, s, st, sd] of [[1435, 70, 1.15, 56, 40], [1485, 92, 0.95, 42, 43], [1795, 76, 1.1, 52, 45]]) if (vis(q, x)) fl(x, V2(x) + d, s, st, sd);
    }
  });
  // ---- en ön (p=2.1): solda kuru ot ve dallar, sağda S-135 çiçek öbekleri ----
  Z.near(ctx, cam, 2.1, 1920, 1920, q => {
    for (const [x, y, s, n, sd] of [[-430, 1960, 2.7, 13, 11], [60, 1990, 2.0, 9, 29], [430, 1955, 2.8, 14, 17], [820, 1985, 2.2, 10, 31]]) if (vis(q, x, 420)) Z.tuft(ctx, { x, y, s, t: lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 74, dry: 0.35, col: '#6A5A33', colLit: '#C9A45C', sway: 1.5 + gk, shadow: false });
    if (vis(q, -330, 420)) G.deadBranch(ctx, { x: -330, y: 1960, s: 3.2, h: 60, w: 5, ang: 0.25, seed: 8, t: lt, light: L, col: '#4A322B', colLit: '#8E6650' });
    for (const o of BLOOMS) if (vis(q, o.x, 420)) G.bloom(ctx, Object.assign({}, o, { t: lt + o.seed * 0.5, light: L, sway: 1.5 }));
  });
}
// sağdaki (yeşeren) ön plan öbekleri (p=2.1 dünya x'i): kamera geldikçe girerler
const BLOOMS = [
  { x: 1652, y: 1985, s: 1.5, seed: 7, leaves: 8, spread: 70, len: 66, fl: [[10, -62, 29]], buds: [[-44, 130, -0.3]] },
  { x: 1902, y: 1960, s: 2.0, seed: 2, leaves: 10, spread: 82, len: 80, fl: [[-14, -96, 38], [58, -54, 28]], buds: [[-46, 190, -0.12]] },
  { x: 2232, y: 1990, s: 1.6, seed: 11, leaves: 8, spread: 74, len: 68, fl: [[-22, -54, 28], [40, -72, 32]], buds: [[62, 130, 0.3]] },
  { x: 2572, y: 1960, s: 2.2, seed: 5, leaves: 11, spread: 86, len: 86, fl: [[10, -98, 40], [-66, -58, 29], [70, -44, 26]], buds: [[-40, 172, -0.26], [48, 214, 0.1]] },
];
// pınar kaynağı: sağ kıyıdaki taşın dibinde düzenli, yavaş kabarcık halkaları
function ringList(lt) {
  const out = []; const per = 1.3;
  const k = Math.floor(lt / per);
  for (let i = k - 1; i <= k; i++) if (i >= 0) out.push({ t0: i * per, x: POOL.x + 46, y: POOL.y - 1, dur: 2.2, r: 34 });
  return out;
}

module.exports = {
  draw, camAt, T0,
  _geo: { n1: dryE, P: { n1: 1 } },
  events: [
    { t: 91.0, k: 'cut' },
    { t: T.rise, k: 'caravan', sfx: 'none' },
    { t: T.dry, k: 'bushDry', sfx: 'wind' },
    { t: T.travel, k: 'camera', sfx: 'whoosh' },
    { t: T.grow, k: 'treeGrow', sfx: 'grow' },
    { t: T.fr[0], k: 'fruit', sfx: 'pop' },
    { t: T.fr[1], k: 'fruit', sfx: 'pop', grpStep: true },
    { t: T.fr[2], k: 'fruit', sfx: 'pop', grpStep: true },
    { t: T.birds, k: 'birds', sfx: 'wing', grpStep: true },
  ],
};
