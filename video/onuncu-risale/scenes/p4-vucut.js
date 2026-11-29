// Perde 4 — Nimetler ve vücut (17.12 – 29.2):
// "bu kadar nimetleri ihsas ve ifaza etmek için insanın vücudunda yaratılan havass, hissiyat, cihazat, aza gibi
//  âlât ve edevatından anlaşılır ki"
'use strict';
(() => {
  const T0 = 17.12, T1 = 29.2; // yükselişte sahne ekranı tamamen terk edene dek (~28.8) çizilir
  const tWipe = 17.12;
  // silme adamın bölgesini 17.43'te tamamen boyar: adam (gölgesiyle) TEK PARÇA olarak saydamlıkla belirir, hiçbir karede yarım beden yok
  const MAN_IN = [17.45, 17.70];
  const tNimet = () => WT(28) - 0.05;   // nimetleri ~17.67 (belirme biraz önce başlar: "bu kadar" ile)
  const tIhsas = () => WT(29);          // hissettirmek
  const tIfaza = () => WT(31);          // feyizlendirmek
  const tInsan = () => WT(34) - 0.12;   // insanın
  const tHavass = () => WT(37);
  const tHis = () => WT(38);
  const tCihaz = () => WT(39);
  const tAza = () => WT(40);
  const tAlat = () => WT(42);
  const tAnla = () => WT(45);

  defSprite('p4-sicak', () => {
    const S = Paint.sprite(W, H, { seed: 404 });
    // başın çevresinde parlak odak yok (hale gibi okunmasın): geniş, çapraz, sıcak bir geçiş
    const f = (x, y) => clamp(0.34 + 0.42 * ((x * 0.3 + y * 0.7) / (W * 0.3 + H * 0.7)) + (NOISE(x * 0.0012 + 7, y * 0.0012) - 0.5) * 0.16);
    S.region(rectPath(0, 0, W, H), { ramp: ['#7E3A2E', '#A44C34', '#C4643A', '#DA8442', '#EAA552', '#F4C46A', '#F9DA8E'], shade: f, dir: (x, y) => -0.62 + (NOISE(x * 0.0025, y * 0.0025) - 0.5) * 0.55, len: [70, 140], wid: [16, 26], cover: 2.6, rim: false, jitter: 26, jitterFreq: 0.004, noise: 0.03 });
    return { canvas: S.finish({ emboss: 0.5 }), px: 0, py: 0 };
  });
  defSprite('p4-civit', () => {
    const S = Paint.sprite(W, H, { seed: 405 });
    const f = (x, y) => clamp(0.95 - Math.hypot((x - 540) / 760, (y - 860) / 1100) * 1.05);
    S.region(rectPath(0, 0, W, H), { ramp: ['#0F1638', '#141C45', '#1A2452', '#202D60', '#28386F', '#31447E'], shade: f, dir: (x, y) => -0.35 + (NOISE(x * 0.003, y * 0.003) - 0.5) * 0.5, len: [60, 130], wid: [16, 26], cover: 2.5, rim: false, jitter: 30, jitterFreq: 0.004, noise: 0.025, broken: 0.03 });
    return { canvas: S.finish({ emboss: 0.45 }), px: 0, py: 0 };
  });

  // ayakta adamın temas gölgesi: düz, üç basamaklı, soğuk soluk mor-kahve (ışık sol üstten → sağa uzar)
  defSprite('p4-golge', () => {
    const { shape, layer } = YIY; const rx = 178, ry = 26, pad = 12;
    const S = Paint.sprite(rx * 2 + pad * 2, ry * 2 + pad * 2, { seed: 4071, k: 1 }); const cx = pad + rx, cy = pad + ry;
    const step = (sx, sy, dx, cols, seed) => {
      const sh = shape(blobPts(cx + dx * rx, cy - ry * 0.08 * (1 - sy), rx * sx, ry * sy, 24, 0.035, seed, 0), 0.5);
      layer(S, { clip: sh.path, bb: sh.bb, cols, base: cols[0], dir: 0, dirJit: 0.05, len: [rx * sx * 0.4, rx * sx * 0.75], wid: [Math.max(3, ry * sy * 0.35), Math.max(4, ry * sy * 0.55)], cover: 1.4, rim: false, height: false });
    };
    step(1, 1, 0, ['#7A6480', '#745E7A'], 41);
    step(0.72, 0.64, -0.13, ['#584462', '#5E4868'], 43);
    step(0.48, 0.36, -0.22, ['#3C2A46', '#44304E'], 47);
    return { canvas: S.c, px: cx, py: cy, k: 1 };
  });

  // şemada kol: kendi açık tonu ve dış hattı olan ayrı bir uzuv (gövdeden ayrılsın)
  function armGeom() {
    const { axis, half } = adamStandArmGeom();
    const tb = adamTube(axis, half, { startCap: 1.08, endCap: 0.55 });
    const hg = adamHandRelaxedGeom(...adamStandHandPlace(), 1);
    return { axis, half, tb, sleeve: adamShape(tb), hand: hg.sh, thumb: hg.shT };
  }
  defSprite('p4-sema-kol', () => {
    const G = armGeom(), w = ADAM_ST.w, h = ADAM_ST.h;
    const S = Paint.sprite(w, h, { seed: 4081, k: 1 });
    // kolun gövdeye düşen soğuk gölgesi: ön (sağ) kenar boyunca dar koyu hilal (kolun dışında kalır)
    const out = new Path2D(); out.rect(-50, -50, w + 100, h + 100); out.addPath(G.sleeve.path); out.addPath(G.hand.path);
    S.x.save(); S.x.clip(out, 'evenodd'); S.x.globalAlpha = 0.55; S.x.fillStyle = '#0B1530';
    const sh = new Path2D(); sh.addPath(G.sleeve.path, new DOMMatrix().translate(8, 5)); sh.addPath(G.hand.path, new DOMMatrix().translate(7, 4)); S.x.fill(sh); S.x.restore();
    const R = ['#2E5A8C', '#36669A', '#3F74A8', '#4A84B6', '#5592C2'];
    S.region(G.sleeve.path, { ramp: R, shade: adamTubeShade(G.axis, G.half.map((v) => v * 1.05), { amb: 0.12 }), dir: adamAlong(G.axis, S, 0.16), len: [40, 80], wid: [11, 17], cover: 2.3, jitter: 10, noise: 0.03, rim: false, lJit: 0.02, hJit: 4, dry: 0.4, bbox: G.sleeve.bb });
    const hp = adamStandHandPlace(); const hAx = [[hp[0], hp[1]], [hp[0] + Math.cos(hp[2]) * 118, hp[1] + Math.sin(hp[2]) * 118]];
    S.region(G.hand.path, { ramp: R, shade: adamTubeShade(hAx, 26, { amb: 0.18 }), dir: () => hp[2] + (S.r() - 0.5) * 0.3, len: [14, 24], wid: [6, 9], cover: 2.4, jitter: 2, rim: false, lJit: 0.02, bbox: G.hand.bb });
    S.region(G.thumb.path, { ramp: R, shade: adamTubeShade(hAx, 26, { amb: 0.24 }), dir: () => hp[2] + (S.r() - 0.5) * 0.3, len: [10, 18], wid: [5, 8], cover: 2.4, jitter: 2, rim: false, lJit: 0.02, bbox: G.thumb.bb });
    return { canvas: S.finish({ emboss: 0.35 }), px: ADAM_ST.px, py: ADAM_ST.ground, k: 1 };
  });
  defSprite('p4-sema-kol-hat', () => {
    const G = armGeom(), w = ADAM_ST.w, h = ADAM_ST.h;
    const O = Paint.sprite(w, h, { seed: 4082, k: 1 });
    const loop = (s) => s.poly.concat([s.poly[0]]);
    // kol + elin BİRLEŞİK dış hattı: koyu ayırma bandı + açık camgöbeği çizgi, iç kısımları silinir (bilekte kutu kalmaz)
    O.x.save(); O.x.globalAlpha = 0.75; for (const s of [G.sleeve, G.hand]) O.line(loop(s), 15, '#0C1834', { edge: false }); O.x.restore();
    for (const s of [G.sleeve, G.hand]) O.line(loop(s), 8, '#8EEBE6', { edge: false });
    O.x.save(); O.x.globalCompositeOperation = 'destination-out'; O.x.fill(G.sleeve.path); O.x.fill(G.hand.path); O.x.restore();
    // iç çizgiler (yarı saydam): başparmak, bilek, dirsek kıvrımı — kolun bükülen bir uzuv olduğu okunsun
    const inner = (pts, wd, a) => { O.x.save(); O.x.globalAlpha = a; O.line(pts, wd, '#8EEBE6', { edge: false }); O.x.restore(); };
    inner(adamSub(G.thumb.poly, 0.05, 0.7), 2.4, 0.7);
    inner(adamCurve([[262, 472], [270, 487], [269, 503]], false), 2.4, 0.55);
    const ax = G.axis, n = ax.length, a0 = ax[n - 2], a1 = ax[n - 1], dl = Math.hypot(a1[0] - a0[0], a1[1] - a0[1]);
    const cx = lerp(a0[0], a1[0], 0.82), cy = lerp(a0[1], a1[1], 0.82), nx = -(a1[1] - a0[1]) / dl, ny = (a1[0] - a0[0]) / dl, hw = lerp(G.half[n - 2], G.half[n - 1], 0.82) - 2;
    inner([[cx + nx * hw, cy + ny * hw], [cx + (a1[0] - a0[0]) / dl * 3, cy + (a1[1] - a0[1]) / dl * 3], [cx - nx * hw, cy - ny * hw]], 2.2, 0.45);
    return { canvas: O.finish({ emboss: 0.2 }), px: ADAM_ST.px, py: ADAM_ST.ground, k: 1 };
  });

  // dalda öten küçük kuş (kulak → kuş sesi): sağa bakar, gagası hafif açık. Pivot: ayakların dala bastığı yer.
  defSprite('p4-kus', () => {
    const { crPts, polyShape, shape, layer, line, leaf, fill, dab, stepBody, withClip } = YIY;
    const S = Paint.sprite(440, 330, { seed: 4091, k: 1 });
    const LEAF = ['#08331F', '#0B4A2C', '#11633A', '#1C7E42', '#2E9A4C', '#5DB858', '#9ED64A'];
    const BARK = ['#2E1E10', '#4A3018', '#664422', '#86602E', '#A47E40'];
    // dal (kuşun arkasında): hafif kavisli, uca doğru incelir; küçük yan sürgün ve iki yaprak
    const twig = crPts([[30, 287], [110, 280], [220, 272], [320, 264], [430, 252]], 4);
    line(S, twig, 15, BARK[2], { w1: 8, rim: { w: 1.6, alpha: 0.85 } });
    line(S, twig.map(([x, y]) => [x, y - 3]), 4, BARK[4], { w1: 2, height: false, alpha: 0.7 });
    const side = crPts([[318, 264], [342, 246], [368, 232]], 3);
    line(S, side, 7, BARK[2], { w1: 4, rim: { w: 1.2, alpha: 0.8 } });
    leaf(S, 366, 233, -0.55, 74, 32, LEAF, { bend: -0.1, rim: { w: 1.4, alpha: 0.85 } });
    leaf(S, 58, 284, 2.62, 54, 25, LEAF, { bend: 0.12, rim: { w: 1.4, alpha: 0.85 } }); // ucu tuvalin içinde (kesik kenar yok)
    // kuyruk (gövdenin arkasında)
    const tail = polyShape(crPts([[156, 212], [116, 236], [74, 262], [50, 278], [58, 288], [96, 278], [142, 254], [172, 236]], 4, true));
    stepBody(S, tail.path, tail.bb, ['#2C2018', '#40302A', '#56423A'], (x, y) => clamp(0.75 - (x - 60) * -0.002 - (y - 230) * 0.008), () => -0.55 + (S.r() - 0.5) * 0.2, { len: [16, 28], wid: [6, 9], rim: { w: 1.6, alpha: 0.85 }, cover: 1.4 });
    // gövde + baş: tek kütle
    const body = polyShape(crPts([[334, 102], [322, 80], [298, 69], [272, 75], [252, 93], [222, 115], [182, 139], [148, 171], [128, 205], [140, 235], [170, 250], [214, 255], [256, 241], [290, 213], [314, 178], [330, 147], [338, 122]], 3, true));
    const ball = (cx, cy, r, amb = 0.1) => (x, y) => { const nx = (x - cx) / r, ny = (y - cy) / r; const nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny)); return clamp(amb + (1 - amb) * (0.5 + 0.5 * (nx * -0.55 + ny * -0.62 + nz * 0.56))); };
    const bodyV = (x, y) => Math.max(ball(222, 172, 128)(x, y), ball(300, 106, 52)(x, y) * 0.96);
    const along = (x, y) => -0.42 + (S.r() - 0.5) * 0.25;
    stepBody(S, body.path, body.bb, ['#3A2A20', '#57402E', '#76593F', '#957452'], bodyV, along, { thr: [0.3, 0.52, 0.74], len: [16, 30], wid: [7, 11], rim: { w: 2, alpha: 0.9 }, cover: 1.4 });
    // göğüs ve yüz: sıcak turuncu (kızılgerdan); kat sınırı fırça uçlarıyla kırık
    const breast = shape([[336, 100], [318, 94], [300, 104], [288, 124], [274, 150], [254, 178], [230, 206], [212, 236], [216, 256], [256, 241], [290, 213], [314, 178], [330, 147], [339, 122]], 0.5);
    withClip(S, body.path, () => stepBody(S, breast.path, breast.bb, ['#A8461C', '#CC5E24', '#E57A34', '#F39A52'], (x, y) => ball(262, 150, 120, 0.12)(x, y), (x, y) => Math.atan2(y - 120, x - 230) - 1.2 + (S.r() - 0.5) * 0.3, { thr: [0.3, 0.52, 0.76], len: [12, 22], wid: [6, 9], rim: false, cover: 1.5 }));
    // karın: soluk krem
    const belly = shape([[168, 250], [212, 258], [244, 248], [232, 240], [204, 243], [176, 240]], 0.5);
    withClip(S, body.path, () => layer(S, { clip: [body.path], inside: [belly.path], bb: belly.bb, cols: ['#C8AE94', '#D6C0A6'], dir: -0.15, len: [10, 18], wid: [5, 8], cover: 1.8, soft: true }));
    // kanat: koyu kahve, alt kenarda tüy uçları
    const wing = polyShape(crPts([[170, 150], [214, 130], [256, 136], [272, 160], [256, 194], [214, 214], [166, 224], [134, 222], [146, 190]], 3, true));
    stepBody(S, wing.path, wing.bb, ['#2E2018', '#46342A', '#5E4838', '#7A604A'], (x, y) => clamp(0.85 - Math.hypot(x - 200, y - 150) / 120), () => -0.36 + (S.r() - 0.5) * 0.2, { thr: [0.25, 0.5, 0.75], len: [14, 26], wid: [6, 9], rim: { w: 1.5, alpha: 0.8 }, cover: 1.4 });
    for (const [a, b, c] of [[[146, 214], [182, 210], [214, 200]], [[160, 222], [198, 216], [232, 204]], [[196, 190], [228, 184], [254, 170]]]) line(S, crPts([a, b, c], 3), 2.6, '#251912', { w1: 1, taper: true, height: false, alpha: 0.85 });
    line(S, crPts([[176, 152], [214, 136], [252, 142]], 3), 3, '#9C7C5C', { w1: 1.2, taper: true, height: false, alpha: 0.8 });
    // göz: koyu, küçük sıcak parıltı
    fill(S, ellipsePath(306, 100, 8.5, 8.5), '#1A100C', { h: 110 });
    fill(S, ellipsePath(303.5, 97, 2.6, 2.6), '#FFF4E4', { height: false });
    // gaga: hafif açık (öter); iç ağız koyu kızıl
    fill(S, YIY.poly([[333, 104], [358, 110], [334, 116]]), '#4A1C1C', { h: 120 });
    const up = shape([[332, 92], [352, 98], [370, 106], [352, 107], [334, 108]], 0.4); fill(S, up.path, '#3A2A20', { h: 150 });
    line(S, [[336, 95], [352, 100], [366, 105]], 1.8, '#7A604E', { w1: 0.6, height: false });
    const lo = shape([[334, 113], [350, 114], [364, 119], [348, 121], [334, 119]], 0.4); fill(S, lo.path, '#4A3628', { h: 140 });
    // bacaklar ve dala sarılan parmaklar
    for (const [x0, y0, x1, y1] of [[222, 250, 220, 270], [240, 247, 243, 268]]) line(S, [[x0, y0], [x1, y1]], 4.4, '#6E5040', { w1: 3.6, height: false });
    line(S, crPts([[208, 274], [220, 270], [234, 271]], 3), 3.4, '#6E5040', { w1: 2.4, height: false });
    line(S, crPts([[230, 271], [243, 267], [256, 268]], 3), 3.4, '#6E5040', { w1: 2.4, height: false });
    dab(S, 268, 112, -0.9, 18, 5, '#B0906A', { alpha: 0.55, dry: 1 });
    return { canvas: S.finish({ emboss: 0.42 }), px: 232, py: 268, k: 1 };
  });

  // nimetler: [ad, sıcak sahnede (x,y,ölçek), şema sahnesinde (x,y,ölçek), bağlı duyu]
  // Shorts güvenli alanı: her öğe x ≤ 900 (sağdaki düğme sütunu), önemliler y ≈ 1540'ın üstünde; alt yazı bandı boş
  const N = [
    ['nar', 186, 560, 0.44, 826, 350, 0.29, 'goz'],
    ['uzum', 808, 520, 0.5, 86, 250, 0.26, null],
    ['ekmek', 152, 910, 0.5, 830, 1040, 0.27, 'el'],
    ['bal', 810, 960, 0.46, 832, 850, 0.32, 'dil'],
    ['sut', 166, 1210, 0.48, 86, 1250, 0.26, null],
    ['su-testi', 815, 1200, 0.45, 86, 1010, 0.28, null],
    ['elma', 340, 352, 0.42, 300, 236, 0.24, null],
    ['incir', 752, 330, 0.45, 650, 215, 0.24, null],
    ['zeytin', 150, 1482, 0.44, 86, 760, 0.26, null],
    ['gul', 820, 760, 0.42, 845, 640, 0.32, 'burun'],
    ['hurma', 540, 300, 0.42, 520, 205, 0.24, null],
  ];
  // nimet sprite'larının pivottan görünür sınırları (sağ yarıçap ~ ölçek 1)
  const RAD = { nar: 200, uzum: 155, ekmek: 194, bal: 158, sut: 140, 'su-testi': 125, elma: 162, incir: 180, zeytin: 210, gul: 113, hurma: 142 };
  // kulak, şemada dalda öten bir kuşa bağlanır (testi bağsız bir nimet olarak kalır)
  const KUS = { x: 112, y: 600, sc: 0.38 }; // ayakların dal üstündeki yeri (dalın sol ucu kadrajın içinde kalır)
  const kusAt = (sx, sy, k = KUS.sc) => [KUS.x + (sx - 232) * k, KUS.y + (sy - 268) * k];
  // duyu madalyonları: [ad, sprite, ADAM anahtarı, madalyon yeri]
  const SENSES = [
    ['goz', 'duyu-goz', 'eye', 680, 480],
    ['kulak', 'duyu-kulak', 'ear', 300, 560],
    ['burun', 'duyu-burun', 'nose', 700, 650],
    ['dil', 'duyu-dil', 'mouth', 672, 830],
    ['el', 'duyu-el', 'hand', 775, 1205],
  ];
  // dokunma (el) duyusu "hissiyat"ın sonunda gelir: kamera yüzden organlara inerken el noktası alt yazı bandından geçer;
  // halka ve çizgi "duyular" satırı gittikten sonra (el bandın üstüne çıkınca) çizilir. Madalyon yazının sağında kalır.
  const senseSt = (i) => (SENSES[i][0] === 'el' ? WE(38) + 0.07 : tHavass() + i * 0.12);

  function manFrame() {
    const A = window.ADAM && ADAM.ayakta;
    if (!A) return null;
    const foot = A.foot || [A.w / 2, A.h - 16];
    return { A, ox: 520 - foot[0], oy: 1712 - foot[1] };
  }
  const keyPt = (A, key) => (key === 'hand' ? [lerp(A.palm[0], A.fingertip[0], 0.55), lerp(A.palm[1], A.fingertip[1], 0.55)] : A[key]);
  const P = (fr, key) => { const q = keyPt(fr.A, key); return [fr.ox + q[0], fr.oy + q[1]]; };
  const feet = (fr) => [fr.ox + fr.A.ground[0], fr.oy + fr.A.ground[1]];

  // "ihsas"a tepki: baş hafifçe kalkar, göğüs nefesle genişler (bütün beden birlikte ölçeklenir: parçalar arasında ek yeri yok)
  const lift = (t) => E.out3(inv(18.3, 18.72, t)) * (1 - 0.75 * E.io2(inv(18.78, 19.22, t))) * (1 - E.io2(inv(19.35, 20.05, t)));
  const manXf = (t) => { const l = lift(t); return { head: Math.sin(t * 0.9) * 0.01 - 0.06 * l, sx: 1 + 0.006 * l, sy: 1 + 0.013 * l }; };
  const HEADKEYS = ['eye', 'ear', 'nose', 'mouth'];
  function manPt(fr, key, t) {
    let [x, y] = P(fr, key); const m = manXf(t); const F = feet(fr);
    if (HEADKEYS.includes(key)) { const nx = fr.ox + fr.A.neck[0], ny = fr.oy + fr.A.neck[1]; const c = Math.cos(m.head), s = Math.sin(m.head); const dx = x - nx, dy = y - ny; x = nx + dx * c - dy * s; y = ny + dx * s + dy * c; }
    return [F[0] + (x - F[0]) * m.sx, F[1] + (y - F[1]) * m.sy];
  }

  // hangi nimet hangi duyuya "hissettirilir" (ihsas yayları bu noktalara gider)
  const FEEL = { nar: 'eye', uzum: 'mouth', ekmek: 'hand', bal: 'mouth', sut: 'mouth', 'su-testi': 'ear', elma: 'nose', incir: 'mouth', zeytin: 'mouth', gul: 'nose', hurma: 'mouth' };

  // ifaza (feyizlendirmek): nimetlerden 4-5'er küçük eş (toplam ~48; altta, bantla güvenli alan arasına sıkışan zeytine yer kalmaz)
  // kenarlarında fırlar, 140-260 px dışa ve aşağı süzülür; kadraj bollukla dolar. Hedefler belirlenimci: güvenli alan içinde,
  // adamın ve alt yazı bandının dışında, birbirine ve ana nimetlere binmeden.
  const COPIES = (() => {
    const r = rng(23); const out = []; const placed = [];
    const SAFE = [56, 112, 876, 1528];
    const AVOID = [[372, 556, 668, 1790], [0, 1286, W, 1462]]; // adam; alt yazı bandı (tam genişlik: yazının çevresi temiz)
    const ext = (nm, s) => RAD[nm] * s;
    const ok = (x, y, rad) => {
      if (x - rad < SAFE[0] || x + rad > SAFE[2] || y - rad < SAFE[1] || y + rad > SAFE[3]) return false;
      for (const b of AVOID) if (x + rad > b[0] && x - rad < b[2] && y + rad > b[1] && y - rad < b[3]) return false;
      for (const n of N) if (Math.hypot(x - n[1], y - n[2]) < ext(n[0], n[3]) * 0.92 + rad + 4) return false;
      for (const q of placed) if (Math.hypot(x - q[0], y - q[1]) < rad + q[2] + 2) return false;
      return true;
    };
    const cnt = N.map(() => 0);
    for (let k = 0; k < 5; k++) N.forEach((n, i) => { // sırayla: her nimet bir eş alır, sonra ikincisi...
      const [, x, y, s] = n; const o = Math.atan2(y - 980, x - 520); const pref = Math.atan2(Math.sin(o) + 0.75, Math.cos(o)); // dışa ve aşağı
      const cs = s * (0.34 + r() * 0.1); const rad = ext(n[0], cs) * 0.9;
      let best = null, bs = 1e9;
      for (let tr = 0; tr < 120; tr++) {
        const a = pref + (r() - 0.5) * 2 * Math.PI * Math.min(1, 0.2 + tr / 100); const d = 140 + r() * 120;
        const tx = x + Math.cos(a) * d, ty = y + Math.sin(a) * d; if (!ok(tx, ty, rad)) continue;
        const da = Math.abs(((a - pref + 3 * Math.PI) % (2 * Math.PI)) - Math.PI); const sc = da + r() * 0.3;
        if (sc < bs) { bs = sc; best = [tx, ty]; }
      }
      if (!best) return;
      placed.push([best[0], best[1], rad]);
      out.push({ i, k: cnt[i]++, dx: best[0] - x, dy: best[1] - y, s: cs, rot: (r() - 0.5) * 0.5, spin: (r() - 0.5) * 0.5, ph: r() * 6 });
    });
    return out;
  })();

  // kamera: hiç durmaz. "havass"ta yüze ve duyu madalyonlarına, "hissiyat/cihazat"ta organlara iner, bağlarda geniş;
  // son anahtar durmadan yukarı süzülür (içerik aşağı kayar) ve yükselişe el verir. z ≥ 1 (zeminler 1.09 ölçekli).
  function cam4(t) {
    return camSmooth([
      [17.12, { x: 540, y: 960, z: 1.0 }, { stop: true }],
      [19.4, { x: 544, y: 944, z: 1.02 }],
      [20.6, { x: 548, y: 925, z: 1.03 }],
      [21.4, { x: 556, y: 875, z: 1.05 }, { v: { x: 30, y: -150, z: 0.1 } }],
      [22.4, { x: 600, y: 700, z: 1.18 }, { v: { x: 22, y: -40, z: 0.05 } }],
      [23.9, { x: 560, y: 1000, z: 1.12 }, { v: { x: -16, y: 50, z: -0.07 } }],
      [25.3, { x: 540, y: 958, z: 1.0 }, { v: { x: -2, y: -12, z: 0 } }],
      [27.3, { x: 548, y: 944, z: 1.028 }, { v: { x: 4, y: -14, z: 0.012 } }],
      [27.9, { x: 550, y: 936, z: 1.032 }, { stop: true }],
    ], t);
  }
  const SWEEP = () => [tInsan() - 0.05, tInsan() + 0.95]; // normal → şema tarama çizgisi (zemin ve adam birlikte)
  // "anlaşılır ki": şema (zemin değil) vuruşla ~14 px çöker ve hafifçe basılır, sonra hızlanarak +8 px daha iner ve
  // yükselişe el verir (toplam ~22 px; hareket hiç durmaz, geri tepmez); basınç yükseliş hızlanırken bırakılır
  const dipY = (t) => 14 * E.out3(inv(tAnla(), tAnla() + 0.32, t)) + 8 * E.in2(inv(27.05, 27.55, t));
  const squash = (t) => 0.01 * E.out3(inv(tAnla(), tAnla() + 0.3, t)) * (1 - E.io2(inv(27.45, 27.85, t)));

  // UI.line ile aynı Catmull-Rom örneklemesi (boncuk tam çizginin üstünden gitsin)
  function crSample(pts) {
    const P0 = [], S = []; let acc = 0; const n = pts.length;
    for (let i = 0; i < n - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
      const m = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 2.5));
      for (let j = i ? 1 : 0; j <= m; j++) {
        const t = j / m, t2 = t * t, t3 = t2 * t;
        const q = [0, 1].map((c) => 0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3));
        if (P0.length) acc += Math.hypot(q[0] - P0[P0.length - 1][0], q[1] - P0[P0.length - 1][1]);
        P0.push(q); S.push(acc);
      }
    }
    return { P: P0, S, L: acc };
  }
  function atLen(sm, s) {
    const { P: Q, S } = sm; if (s <= 0) return Q[0]; if (s >= sm.L) return Q[Q.length - 1];
    let lo = 0, hi = S.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m] < s) lo = m; else hi = m; }
    const u = (s - S[lo]) / ((S[hi] - S[lo]) || 1); return [lerp(Q[lo][0], Q[hi][0], u), lerp(Q[lo][1], Q[hi][1], u)];
  }

  function drawMan(ctx, t, fr, ys) {
    const F = feet(fr);
    const drawNormal = () => {
      const m = manXf(t);
      ctx.save(); ctx.translate(F[0], F[1]); ctx.scale(m.sx, m.sy); ctx.translate(-F[0], -F[1]);
      drawPart(ctx, spr('adam-ayakta-govde'), fr.ox, fr.oy);
      drawPart(ctx, spr('adam-ayakta-bas'), fr.ox, fr.oy, 1, m.head);
      drawPart(ctx, spr('adam-ayakta-kol'), fr.ox, fr.oy, 1, Math.sin(t * 1.2) * 0.012);
      ctx.restore();
    };
    const drawSema = () => { if (hasSpr('adam-ayakta-sema')) { drawPart(ctx, spr('adam-ayakta-sema'), fr.ox, fr.oy); drawPart(ctx, spr('p4-sema-kol'), fr.ox, fr.oy, 1, 0, 0.92); } };
    // temas gölgesi: adamla birlikte belirir, tarama çizgisi ayaklardan geçerken çözülür (şema temiz kalır)
    const ga = ys == null ? 1 : 1 - E.io2(inv(1680, 1790, ys));
    if (ga > 0.01) drawSpr(ctx, spr('p4-golge'), F[0] + 36, F[1] + 1, 1, 0, 0.42 * ga);
    if (ys == null || ys <= -50) { drawNormal(); return; }
    if (ys >= H + 50) { drawSema(); return; }
    ctx.save(); ctx.beginPath(); ctx.rect(-200, ys, W + 400, H * 2); ctx.clip(); drawNormal(); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(-200, -H, W + 400, ys + H); ctx.clip(); drawSema(); ctx.restore();
  }

  // zemin (silme maskesiyle girer)
  function drawGround(ctx, t, sw, ys) {
    drawSpr(ctx, spr('p4-sicak'), -48, -170, 1.09, 0, 1); // zemin üstten taşar: yükselişte bulut kenarı arasından astar görünmesin
    if (sw >= 1) drawSpr(ctx, spr('p4-civit'), -48, -170, 1.09, 0, 1);
    else if (sw > 0) { ctx.save(); ctx.beginPath(); ctx.rect(-200, -400, W + 400, ys + 400); ctx.clip(); drawSpr(ctx, spr('p4-civit'), -48, -170, 1.09, 0, 1); ctx.restore(); }
  }

  // bağlı nimetin "anlaşılır" çarpması (boncuk varınca %10)
  const BEAD_T = 0.48;
  const bumpAt = (t, si) => { if (si < 0) return 0; const d = t - (tAnla() + si * 0.06 + BEAD_T); return d <= 0 || d >= 0.34 ? 0 : 0.1 * Math.sin((Math.PI * d) / 0.34); };

  function blessingPos(n, i, t, diag) {
    const e = E.io3(diag);
    const x = lerp(n[1], n[4], e), y = lerp(n[2], n[5], e), s = lerp(n[3], n[6], e);
    const bob = Math.sin(t * 1.6 + i * 1.3) * 7 * (1 - diag * 0.6);
    return [x, y + bob, s];
  }

  function drawBlessings(ctx, t, diag, fr) {
    const ih = tIhsas();
    // ifaza eşleri (ana nimetlerin arkasında)
    const fzOut = 1 - E.in2(inv(19.98, 20.3, t));
    if (fzOut > 0 && t > tIfaza()) {
      for (const c of COPIES) {
        const n = N[c.i]; if (!hasSpr(n[0])) continue;
        const tc = tIfaza() + c.i * 0.025 + c.k * 0.06; if (t < tc) continue;
        const pop = E.outBack(inv(tc, tc + 0.28, t), 1.7); const q = E.out2(inv(tc + 0.04, tc + 1.0, t));
        const [x, y] = blessingPos(n, c.i, t, 0);
        const fl = Math.sin(t * 1.9 + c.ph) * 4 * q;
        // eş, nimetin kenarında fırlar (görünür olsun), sonra dışa/aşağı süzülür
        const dl = Math.hypot(c.dx, c.dy) || 1, off = Math.min(RAD[n[0]] * n[3] * 0.72, dl * 0.4) / dl;
        const sx0 = x + c.dx * off, sy0 = y + c.dy * off;
        drawSpr(ctx, spr(n[0]), lerp(sx0, x + c.dx, q), lerp(sy0, y + c.dy, q) + fl, c.s * pop, c.rot + c.spin * q + Math.sin(t * 1.3 + c.ph) * 0.04, 0.8 * Math.min(1, inv(tc, tc + 0.1, t) * 1.5) * fzOut);
      }
    }
    N.forEach((n, i) => {
      const st = tNimet() + i * 0.085; const p = inv(st, st + 0.55, t); if (p <= 0) return;
      const pop = E.outBack(p, 1.6);
      const si = SENSES.findIndex((q) => q[0] === n[7]);
      const lk = n[7] ? E.io2(inv(tAlat() + si * 0.16 + 0.12, tAlat() + si * 0.16 + 0.5, t)) : 0; // aletle bağlanma (yumuşak)
      let [x, y, s] = blessingPos(n, i, t, diag);
      s *= (1 + 0.15 * lk) * (1 + bumpAt(t, si));
      const alpha = lerp(1, lerp(0.42, 1, lk), diag);
      // ihsas: nimetten ilgili duyuya akan belirgin noktalı yay (duyuya değmeden durur)
      const ap = E.out3(inv(ih + i * 0.04, ih + 0.65 + i * 0.04, t)) * (1 - E.in2(inv(tInsan() - 0.25, tInsan() + 0.15, t)));
      if (ap > 0 && window.UI && fr) {
        const key = FEEL[n[0]] || 'nose'; const [hx, hy] = manPt(fr, key, t);
        const dx = hx - x, dy = hy - y; const len = Math.hypot(dx, dy) || 1;
        const tx = x + dx * (1 - 46 / len), ty = y + dy * (1 - 46 / len);
        ctx.save(); ctx.globalAlpha = 0.95 * ap;
        UI.dots(ctx, x + dx / len * 64, y + dy / len * 64, tx, ty, ap, '#FFF6E2', { gap: 22, size: 6.4, size1: 4.2, bend: (i % 2 ? 1 : -1) * 60, offset: -Math.max(0, t - ih) * 60 });
        ctx.restore();
        if (ap > 0.6) { const k = (t - ih - 0.5 - i * 0.04); if (k > 0 && k < 0.6) UI.sparkle(ctx, tx, ty, 20, k, '#FFF6E2'); }
      }
      if (hasSpr(n[0])) drawSpr(ctx, spr(n[0]), x, y, s * pop, Math.sin(t * 1.1 + i) * 0.04, alpha);
    });
  }

  // aza: uzuvların dış hattı boyunca camgöbeği ışık çizgisi (omuz→dirsek→el, kalça→diz→ayak)
  let LIMBS = null;
  function limbPaths(fr) {
    if (LIMBS) return LIMBS;
    const G = armGeom(); const hp = G.hand.poly; let tip = 0, best = -1e9;
    const hgx = adamStandHandPlace(); const ca = Math.cos(hgx[2]), sa = Math.sin(hgx[2]);
    hp.forEach((q, j) => { const u = (q[0] - hgx[0]) * ca + (q[1] - hgx[1]) * sa; if (u > best) { best = u; tip = j; } });
    const leg = adamStandLeg(), shoe = adamStandShoe(0, 0);
    const back = adamCurve(G.tb.L, false).concat(hp.slice(0, tip + 1));
    const front = adamCurve(G.tb.R, false).concat(hp.slice(tip).reverse());
    const legB = adamCurve(leg.slice(0, 15).concat([shoe[3], shoe[2], shoe[1], shoe[0], shoe[14], shoe[13], shoe[12]]), false);
    const legF = adamCurve(leg.slice(16).reverse().concat([shoe[7], shoe[8], shoe[9], shoe[10], shoe[11], shoe[12]]), false);
    const thin = (pts) => { const o = [pts[0]]; for (const q of pts) { const l = o[o.length - 1]; if (Math.hypot(q[0] - l[0], q[1] - l[1]) >= 7) o.push(q); } o.push(pts[pts.length - 1]); return o; };
    const W2 = (pts) => thin(pts).map(([x, y]) => [fr.ox + x, fr.oy + y]);
    return (LIMBS = { arm: [W2(back), W2(front)], leg: [W2(legB), W2(legF)] });
  }
  function drawAza(ctx, t, fr) {
    if (!window.UI) return;
    const ta = tAza(); if (t < ta) return;
    const L = limbPaths(fr);
    const run = (paths, t0, keep) => {
      const p = E.io2(inv(t0, t0 + 0.25, t)); if (p <= 0) return;
      const fade = keep ? 1 : 1 - E.in2(inv(t0 + 0.55, t0 + 1.15, t)); if (fade <= 0) return;
      paths.forEach((pts, j) => {
        ctx.save(); ctx.globalAlpha = 0.3 * fade; UI.line(ctx, pts, p, '#7FE3E0', 16, 90 + j, { shadow: false, under: false, dry: 0 }); ctx.restore();
        ctx.save(); ctx.globalAlpha = fade; UI.line(ctx, pts, p, '#C8FFF8', 6.6, 94 + j, { shadow: false, under: false }); ctx.restore();
        if (p < 1) { const sm = crSample(pts); const [hx, hy] = atLen(sm, sm.L * p); UI.dab(ctx, hx, hy, 0, 19, '#F2FFFC', j, false); }
      });
    };
    run(L.arm, ta, false);
    run(L.leg, ta + 0.2, false);
  }

  function drawScene(ctx, t, wp) {
    const [s0, s1] = SWEEP(); const sw = inv(s0, s1, t);
    const ys = sw > 0 && sw < 1 ? lerp(-60, H + 60, E.io2(sw)) : (sw >= 1 ? H + 100 : -100);
    const diag = E.io2(inv(tInsan() - 0.15, tInsan() + 0.55, t));
    const fr = manFrame();
    const view = () => { ctx.translate(0, riseY(t)); camApply(ctx, cam4(t)); };
    // şema katmanı: "anlaşılır ki"de zeminden bağımsız çöker / basılır
    const diagXf = () => { const d = dipY(t), q = squash(t); if (d) ctx.translate(0, d); if (q) { const fy = fr ? feet(fr)[1] : 1740; ctx.translate(0, fy); ctx.scale(1, 1 - q); ctx.translate(0, -fy); } };

    // 1) zemin + nimetler: fırça silmesinin maskesinde
    ctx.save();
    if (wp < 1) ctx.clip(BrushWipe.mask(wp, 33));
    view(); drawGround(ctx, t, sw, ys);
    diagXf(); drawBlessings(ctx, t, diag, fr);
    ctx.restore();
    if (!fr) return;

    // 2) adam ve şema: silme maskesinin dışında (adamın bölgesi zaten boyanmışken tek parça belirir)
    ctx.save(); view(); diagXf();
    const ma = E.out2(inv(MAN_IN[0], MAN_IN[1], t));
    if (ma > 0) {
      const sc = lerp(0.97, 1, E.out3(inv(MAN_IN[0], MAN_IN[1] + 0.06, t))); const F = feet(fr);
      withAlpha(ctx, ma, (c) => {
        if (c !== ctx) c.setTransform(ctx.getTransform());
        c.save(); c.translate(F[0], F[1]); c.scale(sc, sc); c.translate(-F[0], -F[1]);
        drawMan(c, t, fr, sw > 0 ? ys : null); c.restore();
      }, 'p4adam');
    }
    // tarama çizgisi
    if (sw > 0 && sw < 1) { ctx.save(); ctx.globalAlpha = Math.sin(sw * Math.PI) * 0.9; ctx.fillStyle = '#9BF0E8'; ctx.shadowColor = '#7FE3E0'; ctx.shadowBlur = 24; ctx.fillRect(-100, ys - 2, W + 200, 4); ctx.restore(); }
    // organlar: kalp (hissiyat), akciğer + mide (cihazat)
    const organ = (name, key, t0, pulse) => {
      if (!hasSpr(name)) return; const a = E.out3(inv(t0, t0 + 0.45, t)); if (a <= 0) return;
      const [cx, cy] = P(fr, key); const sc = 0.85 + 0.15 * E.outBack(inv(t0, t0 + 0.5, t)) + (pulse || 0);
      if (window.UI) UI.glow(ctx, cx, cy, 120, '#FF9A7A', 0.17 * a + (pulse || 0) * 0.9);
      ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc); ctx.translate(-cx, -cy); drawPart(ctx, spr(name), fr.ox, fr.oy, 1, 0, a); ctx.restore();
    };
    const beat = (tt, b) => Math.exp(-Math.pow((tt - b) * 9, 2)) * 0.09;
    const hb = beat(t, tHis() + 0.25) + beat(t, tHis() + 0.62) + beat(t, tHis() + 1.3) * 0.6;
    organ('organ-akciger', 'lungs', tCihaz(), Math.sin((t - tCihaz()) * 2.4) * 0.015);
    organ('organ-mide', 'stomach', tCihaz() + 0.22, 0);
    organ('organ-kalp', 'heart', tHis(), hb);
    // şemada kolun kendi dış hattı (organların önünde: kol gövdenin önündedir); aza ışığından sonra belirginleşir
    if (sw > 0 && hasSpr('adam-ayakta-sema')) {
      const ka = lerp(0.5, 0.9, E.io2(inv(tAza() + 0.1, tAza() + 0.4, t)));
      ctx.save(); if (sw < 1) { ctx.beginPath(); ctx.rect(-200, -H, W + 400, ys + H); ctx.clip(); }
      drawPart(ctx, spr('p4-sema-kol-hat'), fr.ox, fr.oy, 1, 0, ka); ctx.restore();
    }
    drawAza(ctx, t, fr);
    drawSenses(ctx, t, fr);
    ctx.restore();
  }

  // duyular: halka + madalyon + bağ çizgisi; aletler: madalyondan nimete; "anlaşılır ki": bağlar sırayla altına döner
  function drawSenses(ctx, t, fr) {
    const tA = tAnla();
    SENSES.forEach((sn, i) => {
      const st = senseSt(i); const p = inv(st, st + 0.5, t); if (p <= 0) return;
      const [px, py] = P(fr, sn[2]); const mx = sn[3], my = sn[4];
      const face = ['eye', 'nose', 'mouth'].includes(sn[2]);
      const SL = [[px, py], [lerp(px, mx, 0.55), lerp(py, my, 0.2)], [mx, my]];
      // hedef: bağlı nimet ya da kuş
      const n = N.find((q) => q[7] === sn[0]);
      let tgt = null;
      if (n) { const s = n[6] * 1.15; tgt = { x: n[4], y: n[5], r: Math.min(RAD[n[0]] * s * 0.82, 64) }; }
      else if (sn[0] === 'kulak') { const c = kusAt(300, 160); tgt = { x: c[0], y: c[1], r: 40, bird: true }; }
      const lt = tAlat() + i * 0.16; const lp = E.io3(inv(lt, lt + 0.55, t));
      let LK = null, smS = null, smL = null;
      if (tgt) {
        const dx = tgt.x - mx, dy = tgt.y - my, d = Math.hypot(dx, dy) || 1;
        const ex = tgt.x - dx / d * tgt.r, ey = tgt.y - dy / d * tgt.r;
        LK = [[mx, my], [lerp(mx, ex, 0.5), lerp(my, ey, 0.5) - 10], [ex, ey]];
      }
      // anlaşılır: boncuk duyudan çıkar, madalyondan geçer, nimete varır; geçtiği yol altına döner ve kalınlaşır
      const tb0 = tA + i * 0.06; const bu = inv(tb0, tb0 + BEAD_T, t); let bs = -1;
      if (LK && bu > 0) { smS = crSample(SL); smL = crSample(LK); bs = E.io2(bu) * (smS.L + smL.L); }
      if (window.UI) {
        UI.ring(ctx, px, py, face ? 15 : 24, E.out3(p), bs > 0 ? '#FFE09A' : '#9BF0E8', face ? 3.4 : 4, 10 + i);
        ctx.save(); ctx.globalAlpha = E.out3(inv(st + 0.15, st + 0.55, t));
        UI.line(ctx, SL, E.out3(inv(st + 0.1, st + 0.55, t)), '#7FE3E0', 2.6, 20 + i);
        ctx.restore();
        if (bs > 0) UI.line(ctx, SL, clamp(bs / smS.L), '#FFD27A', 5.2, 60 + i);
      }
      if (LK && lp > 0 && window.UI) {
        ctx.save(); ctx.globalAlpha = 0.95; UI.line(ctx, LK, lp, '#FFD27A', 3, 40 + i);
        if (smS && bs > smS.L) UI.line(ctx, LK, clamp((bs - smS.L) / smL.L), '#FFD27A', 6, 70 + i);
        ctx.restore();
      }
      if (tgt && tgt.bird) drawBird(ctx, t, lt, i, mx, my);
      // boncuk: 2× büyük, kısa sivrilen kuyruklu, halesiz; düz basamaklı boya tonları
      if (bs > 0 && bu < 1) {
        const tot = smS.L + smL.L; const at = (q) => (q <= smS.L ? atLen(smS, q) : atLen(smL, q - smS.L));
        const fin = Math.min(1, bu / 0.08) * Math.min(1, (1 - bu) / 0.12);
        drawBead(ctx, at, bs, tot, fin);
      }
      // madalyon (boncuk geçerken hafifçe kabarır)
      const tm = smS ? tb0 + BEAD_T * (smS.L / (smS.L + smL.L)) : tA + 0.15;
      const pz = Math.exp(-Math.pow((t - tm) * 6, 2));
      const ms = E.outBack(inv(st + 0.2, st + 0.65, t), 1.5) * (1 + pz * 0.1);
      if (hasSpr(sn[1])) drawSpr(ctx, spr(sn[1]), mx, my, 0.6 * ms);
    });
  }

  function drawBead(ctx, at, bs, tot, fin) {
    const r = 12 * (0.45 + 0.55 * fin), tl = Math.min(bs, 74) * (0.5 + 0.5 * fin), n = 12;
    const pts = []; for (let j = 0; j <= n; j++) pts.push(at(clamp(bs - tl * (1 - j / n), 0, tot)));
    const tail = (wk, col, a) => {
      const L = [], R = [];
      for (let j = 0; j <= n; j++) {
        const p0 = pts[Math.max(0, j - 1)], p1 = pts[Math.min(n, j + 1)]; const dx = p1[0] - p0[0], dy = p1[1] - p0[1], l = Math.hypot(dx, dy) || 1;
        const w = r * wk * Math.pow(j / n, 1.3); L.push([pts[j][0] - (dy / l) * w, pts[j][1] + (dx / l) * w]); R.push([pts[j][0] + (dy / l) * w, pts[j][1] - (dx / l) * w]);
      }
      const p = new Path2D(); L.forEach((q, j) => (j ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]))); for (let j = n; j >= 0; j--) p.lineTo(R[j][0], R[j][1]); p.closePath();
      ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = col; ctx.fill(p); ctx.restore();
    };
    if (tl > 4) { tail(0.9, '#F2B84A', 0.55); tail(0.45, '#FFF0C8', 0.75); }
    const [x, y] = pts[n];
    const disc = (cx, cy, rr, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(cx, cy, rr, rr * 0.94, -0.5, 0, Math.PI * 2); ctx.fill(); };
    ctx.save(); disc(x + r * 0.08, y + r * 0.1, r * 1.04, '#C8862E'); disc(x, y, r, '#F4BE52'); disc(x - r * 0.16, y - r * 0.18, r * 0.72, '#FFE3A0'); disc(x - r * 0.3, y - r * 0.34, r * 0.3, '#FFFBEA'); ctx.restore();
  }

  // kuş: bağ ona ulaşırken dalıyla belirir; öterken başını kaldırır, gagasından madalyona doğru yumuşak ses yayları çıkar
  function drawBird(ctx, t, lt, si, mx, my) {
    if (!hasSpr('p4-kus')) return;
    const a = inv(lt + 0.05, lt + 0.45, t); if (a <= 0) return;
    const pop = E.outBack(a, 1.6) * (1 + bumpAt(t, si));
    // öter: her ötüşte baş hafifçe kalkar ve gagadan madalyona doğru üçlü ses yayı ")))" çıkar
    const t0 = lt + 0.45, CH = 0.72; const m = t > t0 ? Math.floor((t - t0) / CH) : -1; const ph = t > t0 ? (t - t0 - m * CH) : 1e9;
    const sing = ph < 0.4 ? Math.pow(Math.sin((Math.PI * ph) / 0.4), 2) : 0;
    const rot = -0.08 * sing + Math.sin(t * 2.3) * 0.015;
    if (window.UI && t > t0) {
      const k = KUS.sc * pop, ox = (368 - 232) * k, oy = (108 - 268) * k, cr = Math.cos(rot), sr = Math.sin(rot);
      const bx = KUS.x + ox * cr - oy * sr, by = KUS.y + ox * sr + oy * cr; const ang = Math.atan2(my - by, mx - bx);
      for (let mm = Math.max(0, m - 1); mm <= m; mm++) for (let j = 0; j < 3; j++) {
        const u = (t - t0 - mm * CH - j * 0.09) / 0.62; if (u <= 0 || u >= 1) continue;
        const R = lerp(12, 84, E.out2(u)); const al = Math.pow(1 - u, 1.2) * Math.min(1, u / 0.1);
        const pts = []; for (let q = 0; q <= 6; q++) { const aa = ang + (q / 6 - 0.5) * 1.05; pts.push([bx + Math.cos(aa) * R, by + Math.sin(aa) * R]); }
        ctx.save(); ctx.globalAlpha = 0.95 * al; UI.line(ctx, pts, 1, '#A6F4EC', lerp(5.5, 3.2, u), 110 + j, { shadow: false, under: false }); ctx.restore();
      }
    }
    drawSpr(ctx, spr('p4-kus'), KUS.x, KUS.y, KUS.sc * pop, rot, Math.min(1, a * 2));
  }

  Engine.add({
    name: 'p4', t0: T0, t1: T1, z: 4,
    draw(ctx, t) {
      // fırça silmesiyle giriş (maske zemine; adam silme bölgesini boyadıktan sonra bütün olarak belirir)
      const wp = inv(tWipe, tWipe + 0.62, t);
      drawScene(ctx, t, wp);
    },
  });
})();
