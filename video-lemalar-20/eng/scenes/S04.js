// S04 (13.60–16.25) "Ben bu fıkranın bütün bütün aksine diyorum ki"
// ŞAFAK, pastel ufuk: aynı kum saati bir kum sırtında, yakın plan. Bütün kum alt haznede (S03'te boşalmıştı).
// Olaylar: 13.60 kesme · 15.10 kum saati ters döner "aksine" (whoosh): hafifçe kalkıp havada 180°+8,6° döner (0,56 sn),
//          bir ayağının üstüne konar, o ayak kaymadan geri sallanıp düz oturur (0,3 sn); inişte ayakların dışından küçük kum tozu.
//          Dik oturunca kum ince ince akmaya başlar (döngü).
// Döngüler: sürüklenen sis, tepe tülleri, çapraz sırttan savrulan ince kum, taneler, ot/çiçek salınımı, uzak kuşlar.
// Kamera: yakın plan; kum saatine yavaş itme (z 1.12→1.20) + sağa kayma + çok hafif iniş (asla yukarı değil).
// Alt yarı: kum saatinin durduğu kubbe tepe (gölge yüzü: mananın zemini; şerit değil, sağa açılan kama) · H1 ışıklı şeftali yamaç · H2 sağdan gölge yüzü ·
//          kır çiçekleri, agave, ot. Temas kavisli kuma göre çözülür (clearance).
// Güneş sağda ufukta (kum saatinin ardında değil → hale gibi okunmaz). Yukarıdan inen ışık yok.
'use strict';
const C = require('../core');
const K = require('../kit');
const Z = require('../zemin');
const G = require('./lib_G1');
const { mix, rgba, lerp } = C;

const T0 = 13.6, DUR = 2.65;
const T = { flip: 15.1, turn: 0.56, settle: 0.3 };   // havada dönüş 0,56 sn + köşe üstünde sallanıp oturma 0,3 sn
const D0 = 0.15, FDIR = -1;                            // ~8,6° taşma; saat yönünün tersine (üst sola: güneşten uzağa)
const L = 1;
const HZ = '#F4DDD2';
const SKY = [[0, '#8EA3D0'], [0.24, '#B4BCDB'], [0.4, '#E2CCD0'], [0.52, '#F6DACB'], [0.62, '#FBE6D2']];
const HGX = 452, HGS = 2.0;

// ---- geometri ----
const RFAR = C.ridgeFn(760, 54, 5, { freq: 0.003, waves: 3, bumps: [[120, 260, 40], [640, 240, 30], [1000, 200, 46]] });
const D1 = { base: 812, items: [{ x: -100, w: 250, h: 76, a: 1.5 }, { x: 300, w: 290, h: 96, a: 1.6, rs: 0.45 }, { x: 760, w: 250, h: 80, a: 1.4 }, { x: 1180, w: 260, h: 90, a: 1.5 }] };
const D2 = { base: 880, items: [{ x: 40, w: 230, h: 90, a: 1.6, rs: 0.45 }, { x: 520, w: 270, h: 104, a: 1.7, rs: 0.42 }, { x: 980, w: 240, h: 96, a: 1.5 }] };
const D3 = { base: 965, items: [{ x: -80, w: 260, h: 118, a: 1.7 }, { x: 330, w: 230, h: 96, a: 1.6, rs: 0.5 }, { x: 860, w: 270, h: 132, a: 1.8, rs: 0.42 }, { x: 1300, w: 240, h: 120, a: 1.6 }] };
// odak tepesi: kum saati belirgin kavisli bir kubbenin doruğunda; sırt iki yana çapraz iner.
const BY = 1028;                                                              // ayak tabanı
const crest = G.domeProf(HGX, BY, { sl: 0.23, sr: 0.27, far: 2200, bulge: 16 });
// arkada pusun içinden yükselen iki orta kumul (p 0.78)
const ML = Z.spline([[-1200, 1120], [-620, 1030], [-330, 984], [-270, 980], [-200, 990], [40, 1052], [300, 1120], [900, 1210]]);
const MR = Z.spline([[-200, 1220], [260, 1130], [560, 1066], [790, 1000], [930, 962], [985, 956], [1060, 966], [1300, 1030], [1900, 1120]]);
// ön yamaçlar (Z.near): H1 zirvesi solda (kum saatiyle hizalanmaz: koyu yüz sağa açılan bir kama olur), uzun ışıklı yüzü sağa iner; H2 sağdan yükselen gölge yüzü
const H1 = Z.spline([[-900, 1700], [-500, 1560], [-240, 1440], [-40, 1346], [70, 1306], [120, 1300], [180, 1311], [400, 1398], [680, 1524], [980, 1640], [1300, 1732], [1900, 1820]]);
const H2 = Z.spline([[-100, 2090], [260, 1930], [520, 1800], [760, 1664], [980, 1536], [1200, 1446], [1420, 1410], [1900, 1480]]);
function camAt(lt) {
  const u = lt / DUR;
  return new C.Cam(lerp(370, 570, u), lerp(960, 990, u), lerp(1.12, 1.2, u));   // yakın plan: kum saatine yavaş itme + sola kayma
}
// Dönüş: önce hafifçe kalkar, havada 180°+8,6° döner (merkez yere yakın kalır: kum saatinin tepeye en yakın noktası hep ~hop kadar yukarıda),
// bir ayağının üstüne konar ve o ayak kaymadan (temas noktası sabit) geri sallanıp düz oturur. Hiç süzülme/kayma yok.
const pinDx = (rot) => { const gc = G.groundContact(rot); const side = Math.sign(gc.x) || 1; return side * G.HG.postX - gc.x; };  // temas ayağını dinlenme yerinde tutan merkez kayması
const DX_LAND = pinDx(FDIR * (Math.PI + D0));
// kavisli tepede temas: dış örtünün her noktası kendi altındaki kum yüzeyine göre ölçülür → merkezin gereken yüksekliği (yerel birim)
function clearance(rot, dx) {
  const c = Math.cos(rot), s = Math.sin(rot); let h = -1e9;
  for (const [px, py] of G.HULL) { const rx = px * c - py * s, ry = px * s + py * c; h = Math.max(h, ry - (crest(HGX + (dx + rx) * HGS) - BY) / HGS); }
  return h;
}
const REST = clearance(0, 0);
function flipState(t) {
  const e = t - T.flip;
  let rot = 0, hop = 0, dx = 0;
  if (e > 0 && e < T.turn) {
    const a = e / T.turn;
    rot = FDIR * (Math.PI + D0) * C.easeInOut(a);
    hop = 9 * Math.sin(Math.PI * Math.min(1, a * 1.04));
    dx = DX_LAND * C.ss(a);
  } else if (e >= T.turn) {
    const b = C.clamp((e - T.turn) / T.settle);
    const d = D0 * (1 - C.easeInOut(b));
    rot = FDIR * (Math.PI + d);
    dx = pinDx(rot) * C.ss(d / 0.02);   // sonda (d→0) iki ayak birden değer: kayma sıfıra iner
  }
  const lift = clearance(rot, dx) - REST + hop;              // en yakın nokta kavisli zeminde (+hop)
  // kum: önce hepsi alt haznede (B); döndükten sonra B üstte. Dik oturur oturmaz ince akış başlar.
  const after = e - (T.turn + T.settle * 0.6);
  const flowK = C.ss(after / 0.3);
  const flowed = after > 0 ? 0.03 * after : 0;
  const fB = 0.72 - flowed, fA = 0.72 - fB;
  return { rot, lift, dx, hop, fA, fB, crater: 0 /* akış yeni başladı: yüzey düz */, cone: e > T.turn * 0.5 ? 0 : 0.75, stream: after > 0 ? 0.42 * flowK : 0, landed: e - (T.turn + T.settle) };
}
function draw(ctx, t, lt) {
  const cam = camAt(lt);
  // ---- gök ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -300, 1100));
  cam.layer(ctx, 0.03, () => { C.sunDisc(ctx, 884, 690, 150, 'rgba(0,0,0,0)', '#FCE4CF', 3.0, 0.4); C.sunDisc(ctx, 884, 690, 40, '#FFF7EA', '#FAD6BE', 4.4, 0.62); });
  cam.layer(ctx, 0.06, () => {
    K.skyLayer(ctx, 'dawn', { t: lt, sky: false, drift: 7, cloudCol: '#FBEDE6', clouds: [[60, 470, 320, 20, 0.85], [150, 506, 170, 12, 0.7], [600, 380, 270, 18, 0.8], [700, 410, 130, 10, 0.6], [520, 640, 300, 12, 0.5], [-60, 610, 190, 10, 0.45]] });
  });
  // uzak kuşlar: sol üstte, kum saatinin üstünden yavaşça sağa süzülür (güneşin önünden geçmez)
  cam.layer(ctx, 0.2, () => {
    for (let i = 0; i < 3; i++) { const x = 70 + lt * 30 + i * 32, y = 336 - i * 10 + Math.sin(lt * 1.2 + i) * 3; C.bird(ctx, x, y, 9 - i * 1.4, lt * 0.95 + i * 0.27, '#8E7E96', i * 2.1); }
  });
  // ---- uzak katmanlar ----
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, RFAR, -1600, 2700, 1300, '#C2BEDA', '#EBDDE2', 700, 820);
    K.fog(ctx, { y: 736, h: 120, col: HZ, a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 2 });
  });
  cam.layer(ctx, 0.18, () => {
    K.dunes(ctx, Object.assign({ lit: '#E2C9D0', shade: '#CDB0C0', light: L, bottom: 1400, x0: -1600, x1: 2700 }, D1));
    K.fog(ctx, { y: 774, h: 110, col: HZ, a: 0.82, t: lt, speed: 6, dir: -1, n: 6, seed: 5 });
  });
  cam.layer(ctx, 0.3, () => {
    K.dunes(ctx, Object.assign({ lit: '#EDCBB6', shade: '#D4A9A0', light: L, bottom: 1500, x0: -1600, x1: 2700, t: lt, crest: { a: 0.4, len: 90, col: '#FDEDE2', n: 4, th: 2.4, rate: 0.4 }, wind: -1 }, D2));
    K.fog(ctx, { y: 838, h: 104, col: HZ, a: 0.84, t: lt, speed: 8, dir: -1, n: 7, seed: 8 });
  });
  cam.layer(ctx, 0.52, () => {
    K.dunes(ctx, Object.assign({ lit: '#E9B99C', shade: '#C38D7E', light: L, bottom: 1600, x0: -1600, x1: 2700, t: lt, ripples: { n: 4, a: 0.3, speed: 0.4, amp: 3 }, crest: { a: 0.62, len: 130, col: '#FDEBDF', n: 6, th: 3.2, rate: 0.55 }, wind: -1 }, D3));
    // sis bandı ve altı tek degrade: bant dibinden sonra aynı yoğunlukta sürer → yakın sırt pusun içinden yükselir
    // (iki ayrı dolgu arasında dikiş/sert yatay çizgi kalmaz)
    { const y0 = 918, h = 96, y1 = 1900, gq = ctx.createLinearGradient(0, y0, 0, y1), k = h / (y1 - y0);
      gq.addColorStop(0, rgba(HZ, 0)); gq.addColorStop(0.55 * k, rgba(HZ, 0.8 * 0.55)); gq.addColorStop(k, rgba(HZ, 0.8)); gq.addColorStop(1, rgba(HZ, 0.8));
      ctx.fillStyle = gq; ctx.fillRect(-3000, y0, 9000, y1 - y0); }
    K.fog(ctx, { y: 918, h: 96, col: HZ, a: 0.8, t: lt, speed: 12, dir: -1, n: 8, seed: 11, wa: 0.7, base: false });
  });

  // ---- ORTA KUMULLAR (p 0.78): pusun içinden yükselir ----
  cam.layer(ctx, 0.78, () => {
    Z.hump(ctx, { prof: ML, x0: -320, x1: 1330, peak: -270, light: L, lit: '#ECB397', lit2: '#EFC9B2', shade: '#C48C7E', shade2: '#D9AC9A', gh: 210, rs: 120, cy: 260, bottom: 2200, t: lt,
      ripples: { d0: 14, d1: 150, rows: 5, flat: 0.3, flatY: 1130, speed: -5, col: '#CF9179', a: 0.4, thick: 2.6, amp: 4, len: 220, seed: 3, x0: -500, x1: 700 }, rim: { col: '#FFE9D4', w: 3.5, ph: 1.4, x0: -300, x1: 600 } });
    Z.hump(ctx, { prof: MR, x0: -320, x1: 1330, peak: 985, light: L, lit: '#F0B48F', lit2: '#EEC3A8', shade: '#C0857A', shade2: '#D3A08F', gh: 210, rs: -150, cy: 260, bottom: 2200, t: lt,
      ripples: { d0: 14, d1: 150, rows: 5, flat: 0.3, flatY: 1130, speed: -5, col: '#CF8E74', a: 0.4, thick: 2.6, amp: 4, len: 220, seed: 5, x0: 700, x1: 1700 }, rim: { col: '#FFE9D4', w: 3.5, ph: 2.2, x0: 420, x1: 1500 } });
    Z.tuft(ctx, { x: 742, y: MR(742) + 5, s: 0.6, t: lt, light: L, seed: 52, n: 8, h: 60, col: '#9A7F62', colLit: '#D8BC90' });
    Z.tuft(ctx, { x: -30, y: ML(-30) + 5, s: 0.55, t: lt + 1, light: L, seed: 54, n: 7, h: 60, col: '#9A7F62', colLit: '#D8BC90' });
  });
  Z.haze(ctx, { y: 1090, h: 210, col: HZ, a: 0.42, t: lt, x0: -200, x1: 1300 });

  // ---- ODAK TEPESİ (p=1): kum saati; gölgedeki yüz mananın zemini ----
  const fs = flipState(t);
  const by = BY, hx = HGX + fs.dx * HGS;
  cam.layer(ctx, 1.0, () => {
    // Gölge lekesi yok: izleyiciye bakan yüz zaten gölgede (güneş arkada-sağda, alçak); temas, ayakları örten kum yığınlarıyla okunur.
    G.duneFace(ctx, { prof: crest, t: lt, hx: HGX, sc: HGS, heap: G.footHeap(HGX, HGS, 3.0), yTop: 1000, yBot: 1640, mid: 0.3, c0: '#966270', c1: '#80515A', c2: '#A06C62',
      rim: '#FFD9BC', rimW: x => 1 + 4.2 * C.ss((x - 640) / 260) + 1.6 * Math.max(0, Math.sin(x * 0.012 + 2)), heapLit: rgba('#F2C2A2', 0.8),
      object: c => G.hourglass(c, { x: hx, y: by, s: HGS, light: L, t: lt, pal: G.HG_PAL.dawn, rot: fs.rot, lift: fs.lift, fA: fs.fA, fB: fs.fB, crater: fs.crater, cone: fs.cone, stream: fs.stream }),
      forms: [
        { col: '#A87068', a: 0.36, p: [690, crest(690) - 14], c: [[740, 1110, 850, 1150, 872, 1240], [900, 1350, 1050, 1420, 1120, 1600]], side: 1 },
        { col: '#6A414E', a: 0.3, p: [236, crest(236) - 14], c: [[200, 1120, 60, 1170, 40, 1270], [10, 1390, -160, 1450, -220, 1640]], side: -1 },
      ],
      ripples: { d0: 60, d1: 600, rows: 9, flat: 0.45, flatY: 1130, speed: -6, col: '#5E3A44', a: 0.22, thick: 3.2, amp: 5, len: 400, seed: 5, persp: 1.15 } });
    // sırttan savrulan ince kum (rüzgâr sağdan)
    G.crestDrift(ctx, crest, HGX + 360, lt, '#FBE6D6', 0.42); G.crestDrift(ctx, crest, 130, lt, '#FBE6D6', 0.32);
    // inişte ayakların dışından küçük kum tozu: yuvarlak, düz renkli birkaç küçük bulut; dışa ve hafif yukarı açılıp söner
    const la = fs.landed;
    if (la > -0.04 && la < 0.85) {
      const u = C.clamp((la + 0.04) / 0.85), a = Math.sin(Math.PI * Math.min(1, u * 3)) ** 0.6 * (1 - u) ** 1.4 * 0.55;
      for (const sd of [-1, 1]) {
        const pu = new C.Path2D();   // tek yol (birleşim): üst üste binen bulutlar kabarcık gibi çizgi bırakmaz
        for (let j = 0; j < 4; j++) {
          const r = (4 + 11 * C.easeOut(u)) * (1 - 0.13 * j) * (0.85 + 0.3 * C.hash(j * 3.1 + sd));
          const px = hx + sd * (G.HG.postX * HGS + 8 + (16 + 64 * C.easeOut(u)) * (0.3 + 0.27 * j));
          const py = crest(px) - 2 - (2 + 10 * C.easeOut(u)) * (0.8 + 0.4 * C.hash(j * 1.7 + sd * 2)) - r * 0.35;
          pu.ellipse(px, py, r * 1.45, r, 0, 0, Math.PI * 2); pu.closePath();
        }
        ctx.fillStyle = rgba('#FBE4D6', a); ctx.fill(pu, 'nonzero');
      }
    }
  });

  // ---- ÖN YAMAÇLAR ----
  Z.haze(ctx, { y: 1470, h: 420, col: '#D9A08C', a: 0.3, t: lt, x0: -200, x1: 1300 });
  const PL = { col: '#7E6E4C', colLit: '#D8BC82' };
  Z.near(ctx, cam, 1.35, 1400, 1400, q => {
    const vis = G.visIn(q);
    Z.hump(ctx, { prof: H1, x0: -320, x1: 1330, peak: 120, light: L, lit: '#F4BE9E', lit2: '#E8A88C', shade: '#CE8C80', shade2: '#B8746E', gh: 520, rs: 210, cy: 560, t: lt,
      ripples: { d0: 26, d1: 600, rows: 13, flat: 0.5, flatY: 1560, speed: -11, col: '#CC8674', a: 0.5, colLit: '#FFE6D2', aLit: 0.6, thick: 6, amp: 7, len: 350, seed: 9, persp: 1.35, x0: 100, x1: 1900, vis },
      shRipples: { d0: 34, d1: 520, rows: 9, flat: 0.35, flatY: 1640, speed: -9, col: '#955A58', a: 0.4, thick: 5.5, amp: 7, len: 360, seed: 23, persp: 1.25, x0: -700, x1: 900, vis },
      rim: { col: '#FFF0DE', w: 5.5, x0: -300, x1: 1500, f: x => 0.35 + 0.65 * Math.exp(-(((x - 210) / 300) ** 2)) } });
    Z.tuft(ctx, Object.assign({ x: 340, y: H1(340) + 16, s: 1.15, t: lt, light: L, seed: 3, n: 10, h: 62 }, PL));
    Z.pebbles(ctx, { x: 470, y: H1(470) + 84, s: 1.2, light: L, seed: 4, col: '#D8A08A', colSh: '#9A6460' });
    Z.tuft(ctx, Object.assign({ x: 640, y: H1(640) + 26, s: 1.1, t: lt + 0.7, light: L, seed: 6, n: 9, h: 60, sway: 1.5 }, PL));
    Z.tuft(ctx, Object.assign({ x: 268, y: H1(268) + 215, s: 1.4, t: lt + 1.3, light: L, seed: 9, n: 11, h: 68, sway: 1.6 }, PL));
    Z.tuft(ctx, Object.assign({ x: -90, y: H1(-90) + 110, s: 1.35, t: lt + 2.1, light: L, seed: 12, n: 10, h: 66, sway: 1.6 }, PL));
    Z.tuft(ctx, Object.assign({ x: 640, y: H1(640) + 170, s: 1.2, t: lt + 2.4, light: L, seed: 43, n: 10, h: 64, sway: 1.6 }, PL));
    K.sandVeil(ctx, { prof: x => H1(x) + 6, x0: -300, x1: 1700, t: lt, k: 0.9, wind: -1, n: 34, h: 70, col: '#FFF0E2', a: 0.55, speed: 270, seed: 7, thK: 1.6, lenK: 1.3 });
    K.grains(ctx, { prof: x => H1(x) + 36, x0: -300, x1: 1800, t: lt, n: 54, wind: -1, speed: 120, col: '#FFEADB', a: 0.6, hop: 8, size: 1.3, seed: 3 });
  });
  Z.near(ctx, cam, 1.72, 1400, 1400, q => {
    Z.hump(ctx, { prof: H2, x0: -320, x1: 1330, peak: 1420, light: L, lit: '#F0B494', lit2: '#E3A084', shade: '#B4716C', shade2: '#8E5458', gh: 620, rs: 160, t: lt,
      shRipples: { d0: 40, d1: 520, rows: 8, flat: 0.3, flatY: 1760, speed: -10, col: '#784450', a: 0.42, thick: 6, amp: 7, len: 370, seed: 19, persp: 1.25, x0: -100, x1: 1700, vis: G.visIn(q) },
      rim: { col: '#FFDFC4', w: 6.5, ph: 0.9, x0: 60, x1: 1500 } });
    Z.agave(ctx, { x: 846, y: H2(846) + 88, s: 1.7, t: lt, light: L, seed: 5, col: '#5C7A70', colLit: '#A9C3A4', sway: 1.6 });
    Z.tuft(ctx, Object.assign({ x: 610, y: H2(610) + 40, s: 1.3, t: lt + 0.4, light: L, seed: 16, n: 10, h: 68, sway: 1.6 }, PL));
  });
  // köşe bitkileri (p 2.1): solda kır çiçekleriyle ot, sağda iri ot
  Z.near(ctx, cam, 2.1, 1920, 1920, () => {
    const G1 = { col: '#6A5A44', colLit: '#C9A878' };
    Z.tuft(ctx, Object.assign({ x: -190, y: 1962, s: 2.9, t: lt + 4.1, light: L, seed: 11, n: 14, h: 112, spread: 74, sway: 1.8, shadow: false }, G1));
    for (const [x, y, s2, st, sd, ln] of [[205, 1990, 1.35, 150, 5, -0.16], [262, 1985, 1.1, 128, 8, 0.12], [150, 2000, 1.0, 108, 3, -0.3]])
      Z.flower(ctx, { x, y, s: s2, stem: st, t: lt, light: L, seed: sd, lean: ln, r: 27, rot: sd, pet: '#FFF6F1', petSh: '#EBCFD0', ring: '#EE9AA4', core: '#E9A233', leaf: '#5F7F5C', leafLit: '#9DB583', sway: 1.7 });
    Z.tuft(ctx, Object.assign({ x: 232, y: 1968, s: 2.0, t: lt + 6.2, light: L, seed: 17, n: 11, h: 104, spread: 70, sway: 1.8, shadow: false }, G1));
    Z.tuft(ctx, Object.assign({ x: 720, y: 1968, s: 2.7, t: lt + 5.2, light: L, seed: 14, n: 14, h: 112, spread: 76, sway: 1.8, shadow: false }, G1));
    Z.tuft(ctx, Object.assign({ x: 1090, y: 1960, s: 2.8, t: lt + 7.0, light: L, seed: 19, n: 13, h: 112, spread: 76, sway: 1.8, shadow: false }, G1));
  });
}
module.exports = { draw, camAt, T0, _geo: { crest, clearance, REST, flipState }, events: [{ t: 13.6, k: 'cut' }, { t: 15.1, k: 'flip', sfx: 'whoosh', dur: 0.86 }] };
