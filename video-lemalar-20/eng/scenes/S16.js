// S16 (108.25–113.40) "Çünkü Bâki'ye müteveccih olan şey, bekanın cilvesine mazhar olur."
// Geniş final: S15'te serpilen yol, ufka dek uzanan meyveli ağaçlarla (S14'teki AYNI tür) dolu yeşil bir hat olmuş;
// hattın sağında dar bir sulama arkı (açık mavi su, ~%30 kırık yansıma); onun sağında, kumun içinde S15'te ekilen YOL: iki kenarı filizli,
// üstünde ayak izleri. Yolcu (PAL) küçük, ARKADAN görünür (G.backWalker), bu yolda ufka doğru yürüyor
// (ağaç sırasının önünde kalır: yakın taçlar başını örtmez).
// Bakış: yol kameranın baktığı yöne paralel, kameranın solunda → yeşil hat sol alttan sağ ortadaki ufuk noktasına (x≈760) uzanır.
// Ufuk nötr: güneş kadraj dışında (sol üst, ışık soldan); ufuk noktasında parıltı/hale yok (edep: 108.41–110.0 Bâki'ye).
// Olay: 108.25 kesme; başka olay yok (mana pencereleri). Döngüler: yaprak salınımı, uçuşan yapraklar, derede akan ışıltı,
//   kuşlar, sis, yürüyen yolcu. Kamera yavaş geri çekilir (3B: ZC 0.16→−0.10, ~%4/sn; 2B z 1.06→1.0) ve hafifçe
//   kayar/aşağı iner; göğe kalkmaz. Ölçüm: kamera %100, yerel %4,1.
// Eleştirmen düzeltmeleri: geri çekilirken yakın ağaçlar görünürlük eşiğinde (rz 0.74) birden beliriyordu (109.17'de büyük taç
//   "pat" diye giriyordu) → rz>0.3'ten itibaren çizilir, önbellekten büyük çizilecek yakın ağaç vektör olarak çizilir (bulanıklaşmaz);
//   ağaç gövdelerinden çivi gibi çıkan konma dalı kaldırıldı (perch:false); ovadaki kum tepelerinin gövdesi ovayla aynı tonda olduğu
//   için yalnız gölge hilalleri görünüyordu → gövde açık tonla okunur, dibi ovaya karışır; savrulan yapraklar sabit kaynak ağaçlardan.
// 112.95–113.7 render kapanış fotoğrafına çapraz geçer.
// Katmanlar (p): gök 0 · bulut 0.06 · uzak sırt 0.1 · tepeler 0.2 / 0.36 · VADİ (perspektif düzlem: hat, yol, dere, ağaçlar,
//   yolcu, düzlükteki kum tepeleri) 0.85 · gölgedeki çayır yüzü 1.2 (mana yazısının zemini) · ışıklı çayır 1.5 · gölgeli yamaç 1.8 · S-135 çiçek öbekleri 2.1
'use strict';
const G = require('./lib_G6');
const { C, K, F, Z } = G;

const T0 = 108.25, DUR = 5.45;
const L = -1;
const SKY = [[0, '#86B7DA'], [0.2, '#A9CCE4'], [0.33, '#DCE2E4'], [0.43, '#F5E8D6'], [0.52, '#F8E2C2']];
const HZ = '#F6E2C6', HZF = '#EFE4DC';

// ---- perspektif düzlem (vadi katmanı p=0.85): yanal w (yol ekseni 0), derinlik Z (≥1) ----
const VPX = 770, HY = 548, FK = 504, CAMW = 610 / 480;   // kamera yolun sağında (w=1.27), yükseklik 1
// kamera 3B'de geri çekilir (ZC azalır) ve hafifçe yana kayar (CW): yakın ağaçlar küçülüp ufuk noktasına akar → gerçek derinlik paralaksı
let ZC = 0, CW = CAMW;
const rz = Z => Z - ZC;
const PX = (w, Z) => VPX + 480 * (w - CW) / rz(Z);
const PY = Z => HY + FK / rz(Z);
const camZC = lt => 0.16 - 0.05 * lt, camCW = lt => CAMW + 0.012 * lt;
const W = { verge0: -0.52, rowL: -0.31, road0: -0.1, road1: 0.1, rowR: 0.31, path: 1.0, str0: 0.5, str1: 0.76, verge1: 0.875 };   // dere dar bir sulama arkı; patika (S15'te ekilen yol) onun sağında, kumun içinde
// kıyılar cetvelle çizilmiş gibi durmasın: dere, patika ve çimen kenarı derinlik boyunca hafifçe kıvrılır (Z'ye bağlı yanal sapma)
// sapma genliği uzaklıkla söner (uzakta sıkışıp testere dişine dönmesin)
const far = Z => Math.exp(-Math.pow(Math.max(0, Z - 0.8) / 3.4, 1.4));
const mStr = Z => (0.045 * Math.sin(Z * 1.75 + 0.5) + 0.014 * Math.sin(Z * 3.6 + 1)) * far(Z);
const wStr0 = Z => W.str0 + mStr(Z) + 0.01 * Math.sin(Z * 5.1) * far(Z), wStr1 = Z => W.str1 + mStr(Z) + 0.014 * Math.sin(Z * 4.3 + 2) * far(Z);
const wPath = Z => W.path + (mStr(Z) * 0.9 + 0.012 * Math.sin(Z * 3.1)) * far(Z);
const wV1 = Z => W.verge1 + mStr(Z) + (0.022 * Math.sin(Z * 2.9 + 1.2) + 0.014 * Math.sin(Z * 6.1)) * far(Z), wV0 = Z => W.verge0 + (0.04 * Math.sin(Z * 2.3) + 0.02 * Math.sin(Z * 5.1 + 2)) * far(Z);
const add = (f, d) => Z => f(Z) + d;
const TREE_H = 0.92;                                   // ağaç boyu (dünya birimi; yolcu 0.3)
const ZSTEP = 0.36;
const hazeZ = Z => C.clamp((rz(Z) - 1.2) / 11) * 0.78;
// ağaç listesi (iki sıra), tohum ile hafif çeşitleme (aynı tür)
const TREES = [];
for (const [row, w] of [[0, W.rowL], [1, W.rowR]]) for (let i = 0; i < 30; i++) {
  const Z = 0.3 + i * ZSTEP + (row ? ZSTEP * 0.5 : 0);
  TREES.push({ row, w: w + (C.hash(i * 3.1 + row) - 0.5) * 0.04, Z, seed: 3 + ((i * 7 + row * 3) % 5), hk: 0.93 + 0.14 * C.hash(i * 1.7 + row * 5) });
}
// ova degradesi (ufuk → yakın) ve bir y'deki rengi
const PLAIN = ['#F3E0C6', '#F0CDA0', '#EBB57E'];
const plainAt = y => { const u = C.clamp((y - HY) / (1100 - HY)); return u < 0.3 ? C.mix(PLAIN[0], PLAIN[1], u / 0.3) : C.mix(PLAIN[1], PLAIN[2], (u - 0.3) / 0.7); };
// kıyı bitkileri: dere ve patika boyunca saz, ot ve küçük çiçekler (perspektifte)
const BANK = [];
for (let i = 0; i < 50; i++) {
  const r1 = C.hash(i * 4.1 + 2), r2 = C.hash(i * 2.7 + 9), r3 = C.hash(i * 8.3 + 5), Z = 0.95 + Math.pow(i / 50, 1.35) * 6.2;
  const side = i % 3;                                  // 0: iç kıyı, 1: dış kıyı, 2: çimenin dış kenarı
  // yolcunun arkasına (ekranda başının ardına) denk gelen derinliklerde patika yanında çiçek yok, yalnız alçak ot
  const clear = side !== 0 && Z > 1.55 && Z < 5.2;
  BANK.push({ Z, w: Z => (side === 0 ? wStr0(Z) - 0.05 : side === 1 ? wStr1(Z) + 0.035 + 0.015 * r2 : wV1(Z) - 0.03 + 0.02 * r2), kind: clear ? 'tuft' : side === 2 ? (r3 < 0.6 ? 'fl' : 'tuft') : (r3 < 0.24 ? 'reed' : r3 < 0.6 ? 'fl' : 'tuft'), k: (0.8 + 0.4 * r1) * (clear ? 0.62 : 1), seed: i + 3 });
}
function drawBank(ctx, q, lt) {
  const r = rz(q.Z), x = PX(q.w(q.Z), q.Z), y = PY(q.Z), s = q.k * 1.35 / r * C.ss((7 - r) / 1.1), h = [HZ, hazeZ(q.Z)]; if (x < -60 || x > 1140) return;
  if (q.kind === 'sp') { G.sprout(ctx, { x, y, s: s * 1.15, k: 1, t: lt + q.seed, light: L, seed: q.seed, tall: 1 + 0.5 * C.hash(q.seed), haze: h, soil: '#C08E62' }); return; }
  if (q.k * 1.35 / (q.Z - 0.16) < 0.6 && q.kind !== 'tuft') { // uzaktakiler (sahne boyunca sabit seçim): yalnız renk lekesi ve sap
    for (let j = 0; j < 3; j++) {   // küçük ama yapraklı biçim: beş taç yaprağı + göbek, sapın dibinde iki yaprak
      const xx = x + (j - 1) * 13 * s, yy = y - (24 + 9 * (j % 2)) * s, R = 8.2 * s, pk = j % 2, a0 = q.seed + j * 1.3;
      ctx.fillStyle = C.mix('#3F8F4E', HZ, h[1]); ctx.fillRect(xx - 0.8 * s, yy, 1.8 * s, y - yy);
      ctx.beginPath(); for (const g of [-1, 1]) ctx.ellipse(xx + g * 4.4 * s, y - 7 * s, 5 * s, 2 * s, -g * 0.6, 0, 6.283); ctx.fill();
      const petals = (dx, dy, k) => { ctx.beginPath(); for (let m = 0; m < 5; m++) { const a = a0 + m * 1.2566, px = xx + dx + Math.cos(a) * R * 0.56, py = yy + dy + Math.sin(a) * R * 0.5; ctx.moveTo(px + R * 0.42 * k, py); ctx.ellipse(px, py, R * 0.42 * k, R * 0.38 * k, 0, 0, 6.283); } ctx.fill(); };
      ctx.fillStyle = C.mix(pk ? '#EE9DB2' : '#DCCFDC', HZ, h[1]); petals(R * 0.1, R * 0.12, 1.05); ctx.fillStyle = C.mix(pk ? '#F9C6D2' : '#FFFFFF', HZ, h[1]); petals(0, 0, 1);
      ctx.fillStyle = C.mix('#F0A63C', HZ, h[1]); ctx.beginPath(); ctx.arc(xx, yy, R * 0.26, 0, 6.283); ctx.fill();
    }
    return;
  }
  if (q.kind === 'reed') Z.reeds(ctx, { x, y, s: s * 0.8, n: 7, h: 78, t: lt + q.seed, light: L, seed: q.seed, haze: h, col: '#3F7F4A', colLit: '#8FC476' });
  else if (q.kind === 'tuft') Z.tuft(ctx, { x, y, s: s * 0.8, n: 6, h: 44, t: lt + q.seed, light: L, seed: q.seed, haze: h, col: '#2F7F48', colLit: '#86CB72', shadow: false, sway: 1.4 });
  else for (let j = 0; j < 3; j++) { const dx = (j - 1) * 15 * s, pk = (q.seed + j) % 3 === 0; Z.flower(ctx, { x: x + dx, y: y + (j % 2) * 3 * s, s: s * 0.62, stem: 34 + 12 * (j % 2), r: 15, t: lt + j, light: L, seed: q.seed + j, haze: h, pet: pk ? '#F9C6D2' : '#FFFFFF', petSh: pk ? '#EE9DB2' : '#EADDE6', sway: 1.5 }); }
}
// çölden çayıra geçiş: hattın sağında kuma yayılan ot ve çiçek öbekleri (yeşerme dışa doğru sürer), dışa ve uzağa seyrelir
for (let i = 0; i < 26; i++) { const r1 = C.hash(i * 3.3 + 1), r2 = C.hash(i * 6.1 + 4), Z = 1.0 + 5.4 * Math.pow((i + r2) / 26, 1.5), dw = 0.06 + 0.85 * Math.pow(r1, 1.8); BANK.push({ Z, w: Z => wPath(Z) + 0.17 + dw, kind: r2 < 0.45 ? 'sp' : 'tuft', k: (1.15 - 0.5 * r1) * (0.8 + 0.4 * r2), seed: i + 90 }); }
// S15'te ekilen filizler: patikanın iki kenarında sıra sıra (aynı G.sprout) → burası o yolculuğun yolu, dünya toprağı
for (let i = 0; i < 34; i++) { const r1 = C.hash(i * 5.3 + 2), r2 = C.hash(i * 2.9 + 7), Z = 0.95 * Math.pow(1.06, i), sd = i % 2 ? 1 : -1; if (sd < 0 && Z < 1.1) continue; BANK.push({ Z, w: Z => wPath(Z) + sd * (0.1 + 0.05 * r2), kind: 'sp', k: 1.0 + 0.35 * r1, seed: i + 200 }); }
// savrulan yaprakların kaynağı:
const LEAF_SRC = TREES.filter(q => (q.row === 1 && (Math.abs(q.Z - 1.2) < 0.01 || Math.abs(q.Z - 1.56) < 0.01)) || (q.row === 0 && (Math.abs(q.Z - 1.38) < 0.01 || Math.abs(q.Z - 1.74) < 0.01)));
// ovadaki kum tepeleri (hattın iki yanında, derinliğe göre boyut)
const PLAIN_DUNES = [[-2.4, 2.0, 0.3, 1.4], [-1.9, 4.0, 0.34, 1.5], [-3.4, 6.5, 0.42, 1.6], [-1.6, 9.5, 0.3, 1.3], [1.75, 1.5, 0.2, 0.8], [2.3, 2.3, 0.3, 1.0], [2.0, 4.4, 0.34, 1.2], [3.4, 6.6, 0.46, 1.5], [2.1, 10.5, 0.36, 1.4], [-5.5, 13, 0.5, 1.8], [5.0, 12, 0.5, 1.8], [1.8, 16, 0.3, 1.3], [4.2, 3.4, 0.5, 1.4]];

// ---- yolcu ----
const MAN_V = 0.17, MAN_Z = t => 1.72 + MAN_V * (t - T0);
const MAN_H = 0.325;

// ---- yakın sırt (bant) ve ön zemin ----
// n1: gölgedeki çayır yüzü (dereye doğru iner, sağda yükselen kavis) · M1: sağa yükselen ışıklı çayır · M2: sol alt köşeden inen gölgeli yamaç
const n1 = Z.spline([[-500, 900], [-160, 962], [60, 1000], [250, 1030], [430, 1040], [600, 1030], [780, 1000], [960, 968], [1120, 954], [1300, 966], [1700, 1040]]);
const M1 = Z.spline([[-500, 1940], [0, 1820], [300, 1705], [560, 1562], [800, 1428], [1020, 1330], [1220, 1280], [1420, 1270], [1700, 1320], [2200, 1460]]);
const M2 = Z.spline([[-700, 1360], [-250, 1400], [0, 1462], [240, 1566], [480, 1690], [760, 1805], [1100, 1880], [1700, 1930]]);

function camAt(lt) {
  const u = C.clamp(lt / DUR);
  const z = C.lerp(1.06, 1.0, C.easeOut(u * 0.92)) - 0.004 * lt;
  return new C.Cam(520 + 14 * lt, 958 + 4 * lt, z);
}

// vadi zemini çokgeni: w0..w1 şeridi (sayı ya da Z→w), Z0..Z1 (kameraya göre derinlik; uzakta ufuk noktasına yaklaşır)
function strip(w0, w1, Z0, Z1, n = 24) {
  Z0 += ZC; Z1 += ZC; const f0 = typeof w0 === 'function' ? w0 : () => w0, f1 = typeof w1 === 'function' ? w1 : () => w1;
  const p = new C.Path2D(), zs = [];
  for (let i = 0; i <= n; i++) zs.push(ZC + (Z0 - ZC) * Math.pow((Z1 - ZC) / (Z0 - ZC), i / n));
  zs.forEach((z, i) => i ? p.lineTo(PX(f0(z), z), PY(z)) : p.moveTo(PX(f0(z), z), PY(z)));
  for (let i = zs.length - 1; i >= 0; i--) p.lineTo(PX(f1(zs[i]), zs[i]), PY(zs[i]));
  p.closePath(); return p;
}
// Ağaçlar bir kez (tohum × pus düzeyi) ayrı tuvale çizilip önbelleğe alınır; her karede ölçeklenip hafif eğilerek (salınım) basılır.
// (Kare süresi ≤150 ms sınırı için; ağaç biçimi S14'tekiyle aynı fonksiyondan, aynı tür.)
const _tc = {};
const HL = 10, CS = 1.6, MIPS = 5;
function treeBitmap(seed, hl) {
  const key = seed + '_' + hl;
  if (_tc[key]) return _tc[key];
  const w = 640, h = 760, ox = w / 2, oy = h - 24;
  const base = C.createCanvas(w, h), bx = base.getContext('2d');
  G.fruitTree(bx, { x: ox, y: oy, s: CS, grow: 1, t: 0, light: L, seed, fruits: [1, 1, 1], sway: 0, perch: false, haze: [HZ, hl / HL * 0.9] });
  // yarıya inen ölçek basamakları (her basamak bir öncekinden yüksek kaliteyle küçültülür)
  const mips = [{ cv: base, k: 1 }];
  for (let i = 1; i < MIPS; i++) {
    const prev = mips[i - 1].cv, k = Math.pow(0.5, i);
    const cv = C.createCanvas(Math.ceil(w * k), Math.ceil(h * k)), cx = cv.getContext('2d');
    cx.imageSmoothingQuality = 'high'; cx.drawImage(prev, 0, 0, cv.width, cv.height);
    mips.push({ cv, k });
  }
  return (_tc[key] = { mips, ox, oy });
}
function drawTree(ctx, tr, t, extra = {}) {
  const Z = tr.Z, x = PX(tr.w, Z), y = PY(Z);
  const hpx = FK * TREE_H * tr.hk / rz(Z), s = hpx / 395;
  if (x + hpx * 0.75 < -40 || x - hpx * 0.75 > 1120) return;          // kadraj dışında
  const hl = Math.min(HL, Math.round(hazeZ(Z) / 0.9 * HL));
  const sk = K.wob(t + tr.seed * 0.7, 3.6, tr.seed * 1.7) * 0.011 * (extra.sway == null ? 1 : extra.sway);
  const r = s / CS;                                  // istenen küçültme oranı
  if (r > 0.98) {
    // önbellekteki görüntüden büyük çizilecek yakın ağaç: büyütüp yumuşatmak yerine aynı fonksiyonla vektör olarak çiz
    ctx.save(); ctx.translate(x, y); ctx.transform(1, 0, sk, 1, 0, 0);
    G.fruitTree(ctx, { x: 0, y: 0, s, grow: 1, t: 0, light: L, seed: tr.seed, fruits: [1, 1, 1], sway: 0, perch: false, haze: [HZ, hl / HL * 0.9] });
    ctx.restore();
    return;
  }
  const b = treeBitmap(tr.seed, hl);
  let m = b.mips[0]; for (const q of b.mips) if (q.k >= r) m = q;
  ctx.save(); ctx.translate(x, y); ctx.transform(1, 0, sk, 1, 0, 0); ctx.scale(r / m.k, r / m.k);
  ctx.imageSmoothingQuality = 'low';
  ctx.drawImage(m.cv, -b.ox * m.k, -b.oy * m.k);
  ctx.restore();
}

// Derenin yansıması ayrı tuvalde: gök + ağaçların taban çizgisine göre dikey aynası; sonra yatay dilimler halinde dalgayla kaydırılır.
// Dere önce SU olarak okunur: açık mavi zemin baskın; ağaç taçları tek düz tonda (iç biçim ve meyve yok), ~%30, yatay kırık bantlar halinde.
const RX0 = 190, RY0 = 546, RW = 640, RH = 510; let _ra = null, _rb = null;
function reflection(ctx, t, lt) {
  if (!_ra) { _ra = C.createCanvas(RW, RH); _rb = C.createCanvas(RW, RH); }
  const a = _ra.getContext('2d'), b = _rb.getContext('2d');
  const g = ctx.createLinearGradient(0, RY0, 0, RY0 + RH); g.addColorStop(0, '#E6EDEB'); g.addColorStop(0.12, '#C6E2EE'); g.addColorStop(0.45, '#9DD0EC'); g.addColorStop(1, '#78B9E2');
  ctx.fillStyle = g; ctx.fillRect(RX0, RY0, RW, RH);
  a.clearRect(0, 0, RW, RH); a.save(); a.translate(-RX0, -RY0); a.fillStyle = '#2F8068';
  for (const tr of REFL) {
    if (rz(tr.Z) > 9 || rz(tr.Z) < 0.72) continue; const x = PX(tr.w, tr.Z), y = PY(tr.Z), hp = FK * TREE_H * tr.hk / rz(tr.Z);
    a.fillRect(x - hp * 0.022, y - 2, hp * 0.044, hp * 0.42); a.beginPath(); for (const [dx, dy, rr] of [[-0.06, 0.6, 0.25], [-0.2, 0.54, 0.18], [0.1, 0.52, 0.17], [-0.02, 0.76, 0.15]]) { a.moveTo(x + (dx + rr) * hp, y + dy * hp); a.ellipse(x + dx * hp, y + dy * hp, rr * hp, rr * hp * 0.9, 0, 0, 6.283); } a.fill();
  }
  a.restore();
  // yatay kırılma: satırlar derinliğe göre kayar, akışla birlikte ilerleyen bantlarda yansıma bütünüyle kesilir (açık su çizgileri)
  const id = a.getImageData(0, 0, RW, RH), src = new Uint32Array(id.data.buffer, id.data.byteOffset, RW * RH), od = b.createImageData(RW, RH), dst = new Uint32Array(od.data.buffer, od.data.byteOffset, RW * RH);
  for (let y = 0; y < RH; y++) {
    const v = y / RH, d = Math.max(5, y + RY0 - HY), p = 15 * Math.log(d);          // p: derinlikte eşit aralıklı dalga fazı
    if (Math.sin(p * 2.1 - lt * 1.7) + 0.7 * Math.sin(p * 3.7 + 1.3 - lt * 2.6) > 0.28) continue;
    const dx = Math.round((2 + 26 * v) * (0.6 * Math.sin(p * 2.9 - lt * 2.4) + 0.4 * Math.sin(p * 5.3 - lt * 3.3)));
    const r = y * RW; if (dx >= 0) dst.set(src.subarray(r, r + RW - dx), r + dx); else dst.set(src.subarray(r - dx, r + RW), r);
  }
  b.putImageData(od, 0, 0);
  ctx.save(); ctx.globalAlpha = 0.32; ctx.drawImage(_rb, RX0, RY0); ctx.restore();
}
const REFL = TREES.filter(q => q.row === 1).sort((a, b) => b.Z - a.Z);

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  ZC = camZC(lt); CW = camCW(lt);

  // ---- gök (nötr; güneş kadraj dışında) ----
  cam.layer(ctx, 0, () => C.sky(ctx, SKY, -260, 980));
  cam.layer(ctx, 0.06, () => K.skyLayer(ctx, 'golden', { t: lt, sky: false, drift: 7, cloudCol: '#FCF6EC', clouds: [[60, 232, 300, 19, 0.85], [190, 266, 150, 11, 0.65], [620, 180, 260, 16, 0.8], [760, 360, 300, 13, 0.55], [-140, 430, 250, 12, 0.5], [1100, 270, 240, 14, 0.7]] }));
  // uzak kuşlar (sağdan sola, yüksekte; döngü)
  cam.layer(ctx, 0.2, () => {
    for (let i = 0; i < 3; i++) { const b = lt + 0.6 * i; const x = 980 - b * 46 + i * 34, y = 300 + i * 16 + Math.sin(b * 1.3 + i) * 5; C.bird(ctx, x, y, 10 - i, lt * 0.9 + i * 0.3, '#7A6E78', i * 1.7); }
  });
  cam.layer(ctx, 0.1, () => {
    const R1 = x => 538 - 26 * Math.exp(-(((x - 120) / 260) ** 2)) - 30 * Math.exp(-(((x - 1080) / 300) ** 2)) - 12 * Math.sin(x * 0.006 + 1);
    C.fillProfileGrad(ctx, R1, -1600, 2800, 1300, '#CEC4D8', '#EFE6E0', 495, 590);
    K.fog(ctx, { y: 514, h: 80, col: HZF, a: 0.85, t: lt, speed: 4, dir: -1, n: 5, seed: 5 });
  });
  cam.layer(ctx, 0.2, () => {
    K.dunes(ctx, { base: 560, items: [{ x: -200, w: 220, h: 50, a: 0.64 }, { x: 170, w: 200, h: 44, a: 0.62 }, { x: 1020, w: 220, h: 52, a: 0.62 }, { x: 1400, w: 240, h: 48 }], lit: '#EBD1BE', shade: '#DDBBAE', light: L, bottom: 1200, x0: -1600, x1: 2800 });
    K.fog(ctx, { y: 536, h: 60, col: HZ, a: 0.8, t: lt, speed: 6, dir: -1, n: 5, seed: 8 });
  });

  // ---- VADİ (p=0.85) ----
  cam.layer(ctx, 0.85, () => {
    { const gh = ctx.createLinearGradient(0, HY - 46, 0, HY); gh.addColorStop(0, C.rgba(PLAIN[0], 0)); gh.addColorStop(1, C.rgba(PLAIN[0], 0.92)); ctx.fillStyle = gh; ctx.fillRect(-1500, HY - 46, 4500, 47); }   // ufuk pusa açılır (kesik çizgi yok)
    // kum düzlüğü: ufukta puslu, yakında sıcak
    const g = ctx.createLinearGradient(0, HY, 0, 1100); g.addColorStop(0, PLAIN[0]); g.addColorStop(0.3, PLAIN[1]); g.addColorStop(1, PLAIN[2]);
    ctx.fillStyle = g; ctx.fillRect(-1500, HY - 1, 4500, 900);
    // ovadaki kum tepeleri (uzaktan yakına): ışık soldan, gölge yüzü sağda
    const pd = PLAIN_DUNES.slice().sort((a, b) => b[1] - a[1]);
    for (const [w, Z, hh, ww] of pd) {
      if (rz(Z) < 0.8) continue;
      const x = PX(w, Z), y = PY(Z) + 6, hp = FK * hh / rz(Z), wp = FK * ww / rz(Z), hk = hazeZ(Z) * 0.9;
      // güneşe bakan yamaç düz ovadan belirgin biçimde açık (gövde okunur), kayma yüzü gölgede; ayrım keskin sırt çizgisi
      const lit = C.mix('#FCE7C8', HZ, hk), sh = C.mix('#DB9F70', HZ, hk);
      const prof = xx => y - hp * Math.exp(-Math.pow(Math.abs((xx - x) / (wp * ((xx - x) < 0 ? 0.66 : 0.42))), 2.1));
      // dipte ova rengine (ve pusa) yumuşakça karışır: S-135'te her katman sisten yükselir
      const base = plainAt(y), gl = ctx.createLinearGradient(0, y - hp, 0, y); gl.addColorStop(0, lit); gl.addColorStop(0.55, C.mix(lit, base, 0.35)); gl.addColorStop(1, base);
      const gs = ctx.createLinearGradient(0, y - hp, 0, y); gs.addColorStop(0, sh); gs.addColorStop(0.55, C.mix(sh, base, 0.25)); gs.addColorStop(1, base);
      ctx.fillStyle = gl; ctx.beginPath(); ctx.moveTo(x - wp * 1.7, y); for (let xx = x - wp * 1.7; xx <= x + wp * 1.3; xx += 4) ctx.lineTo(xx, prof(xx)); ctx.closePath(); ctx.fill();
      ctx.fillStyle = gs; ctx.beginPath(); ctx.moveTo(x, y - hp); for (let xx = x; xx <= x + wp * 1.3; xx += 4) ctx.lineTo(xx, prof(xx)); ctx.lineTo(x + wp * 0.34, y); ctx.bezierCurveTo(x + wp * 0.3, y - hp * 0.25, x + wp * 0.1, y - hp * 0.55, x, y - hp); ctx.closePath(); ctx.fill();
    }
    // yeşil hat (çimen): kenarları kıvrımlı ve keskin; uzakta pusa karışır
    const verge = strip(wV0, wV1, 0.9, 400, 170);
    const gv = ctx.createLinearGradient(0, HY, 0, 1080); gv.addColorStop(0, '#C7D3AE'); gv.addColorStop(0.12, '#97C48A'); gv.addColorStop(0.4, '#6CB36A'); gv.addColorStop(1, '#4E9E5B');
    ctx.fillStyle = gv; ctx.fill(verge);
    ctx.fillStyle = C.rgba('#A6D886', 0.75); ctx.fill(strip(add(wV1, -0.028), wV1, 0.9, 400, 170));   // ışık alan dış kenar
    ctx.fillStyle = C.rgba('#9BD07E', 0.8); ctx.fill(strip(wV0, add(wV0, 0.05), 0.9, 400, 90));
    // kıyı patikası (yolcunun yürüdüğü ince iz)
    // S15'teki yol: sıkışmış açık toprak, sol kenarında ince gölge, sağ kenarında kum dudağı; üstünde yolcunun ayak izleri
    { const pg = (c0, c1, c2) => { const q = ctx.createLinearGradient(0, HY, 0, 1080); q.addColorStop(0, c0); q.addColorStop(0.3, c1); q.addColorStop(1, c2); return q; };
      ctx.fillStyle = pg('#F0DEC4', '#E0B988', '#D39C68'); ctx.fill(strip(add(wPath, -0.096), add(wPath, 0.09), 0.9, 400, 140));
      ctx.fillStyle = pg('#F5E8D2', '#F2D9B2', '#EFCB98'); ctx.fill(strip(add(wPath, -0.08), add(wPath, 0.078), 0.9, 400, 140));
      const mz0 = MAN_Z(t); for (let i = 0; i < 60; i++) { const z = 1.72 + MAN_V * 6 - i * 0.076; if (z > mz0 - 0.03 || rz(z) < 0.9) continue; const q = 1 / rz(z), fx = PX(wPath(z) + (i % 2 ? 0.019 : -0.019), z), fy = PY(z);
        ctx.fillStyle = C.mix('#C08E60', HZ, hazeZ(z)); ctx.beginPath(); ctx.ellipse(fx, fy, 7.2 * q, 3.9 * q, 0, 0, 6.283); ctx.fill(); } }
    // yol (serpilen yol): toprak; uzakta puslu
    const road = strip(W.road0, W.road1, 0.9, 400, 40);
    const gr = ctx.createLinearGradient(0, HY, 0, 1080); gr.addColorStop(0, '#EEDCC2'); gr.addColorStop(0.3, '#E4C49A'); gr.addColorStop(1, '#DCAE7E');
    ctx.fillStyle = gr; ctx.fill(road);
    ctx.fillStyle = C.rgba('#C99A70', 0.5); ctx.fill(strip(W.road1 - 0.018, W.road1, 0.9, 400, 30));
    // ağaç gölgeleri (zeminde, sağa uzanan yassı elips)
    for (const tr of TREES) {
      if (rz(tr.Z) > 9 || rz(tr.Z) < 0.3) continue;
      const x = PX(tr.w, tr.Z), y = PY(tr.Z), sc = FK / rz(tr.Z);
      ctx.fillStyle = C.rgba(C.mix('#3E7F4A', HZ, hazeZ(tr.Z)), 0.45); ctx.beginPath(); ctx.ellipse(x + sc * 0.12, y + sc * 0.004, sc * 0.2, sc * 0.022, 0, 0, 6.283); ctx.fill();
    }
    // DERE: göğü ve ağaçları gerçekten yansıtır
    const st = strip(wStr0, wStr1, 0.9, 400, 170);
    ctx.fillStyle = '#3F8A52'; ctx.fill(strip(add(wStr0, -0.045), add(wStr1, 0.02), 0.9, 400, 170));   // iç kıyı: gölgeli çimen
    ctx.fillStyle = '#C9B27E'; ctx.fill(strip(add(wStr1, -0.01), add(wStr1, 0.028), 0.9, 400, 170));     // dış kıyı: ince ıslak kum dudağı
    ctx.save(); ctx.clip(st);
    reflection(ctx, t, lt);
    // kıyının suya düşen koyu yansıması (ince)
    ctx.fillStyle = C.rgba('#3B7F86', 0.5); ctx.fill(strip(add(wStr0, -0.01), add(wStr0, 0.022), 0.9, 400, 170));
    // akan ışıltı: akış yönünde (uzaktan yakına) kayan, uçları incelen yatay çizgiler
    for (let i = 0; i < 54; i++) {
      const r1 = C.hash(i * 2.3 + 1), r2 = C.hash(i * 5.7 + 3), ph = ((r1 + lt * 0.13) % 1), r = 14 / (1 + ph * 14.5), z = ZC + r;
      const w = C.lerp(wStr0(z) + 0.03, wStr1(z) - 0.02, r2), x = PX(w, z), y = PY(z), len = (22 + 30 * r1) / r + 2, a = 0.7 * Math.sin(Math.PI * Math.min(1, ph * 1.1)) * (0.55 + 0.45 * Math.sin(lt * 2.1 + i * 1.7));
      if (a < 0.04) continue;
      Z.taper(ctx, x - len, len * 2, () => y, Math.max(0.6, 2.7 / r), 1, C.rgba('#FFFEF8', a), 8);
    }
    ctx.restore();
    // uzak hat: ufka dek sıralanan taç uçları (tek tek ağaç yerine küçük yuvarlak öbekler)
    for (const w of [W.rowL, W.rowR]) for (let Zr = 10.2; Zr < 90; Zr *= 1.045) {
      const Z = Zr + ZC;
      const x = PX(w, Z), y = PY(Z), hp = FK * TREE_H / Zr, hk = Math.min(0.92, hazeZ(Z) + 0.1);
      const col = C.mix('#3F9258', HZ, hk), lit = C.mix('#6CB36A', HZ, hk);
      ctx.fillStyle = C.mix('#6B4A36', HZ, hk); ctx.fillRect(x - hp * 0.02, y - hp * 0.45, hp * 0.04, hp * 0.45);
      ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(x, y - hp * 0.66, hp * 0.36, hp * 0.3, 0, 0, 6.283); ctx.fill();
      ctx.fillStyle = lit; ctx.beginPath(); ctx.ellipse(x - hp * 0.08, y - hp * 0.72, hp * 0.26, hp * 0.22, 0, 0, 6.283); ctx.fill();
    }
    // yakın ağaçlar + yolcu: derinliğe göre (uzaktan yakına)
    const mz = MAN_Z(t);
    const items = TREES.filter(q => rz(q.Z) <= 10.2 && rz(q.Z) > 0.3).map(q => ({ Z: q.Z, tr: q }));
    items.push({ Z: mz, man: true });
    for (const q of BANK) if (rz(q.Z) > 0.86 && rz(q.Z) < 7) items.push({ Z: q.Z, bank: q });
    items.sort((a, b) => b.Z - a.Z);
    for (const it of items) {
      if (it.man) {
        const x = PX(wPath(mz), mz), y = PY(mz), s = FK * MAN_H / rz(mz) / 192;
        // kısa gölge
        ctx.fillStyle = C.mix('#C08E60', HZ, hazeZ(mz)); ctx.beginPath(); ctx.moveTo(x - 24 * s, y + 1); ctx.quadraticCurveTo(x + 10 * s, y - 9 * s, x + 96 * s, y - 7 * s); ctx.quadraticCurveTo(x + 40 * s, y + 7 * s, x - 24 * s, y + 1); ctx.closePath(); ctx.fill();
        // arkadan görünür: derinliğe, yolun gittiği yöne yürür
        G.backWalker(ctx, { x, y, s, light: L, walk: F.walkPhase(MAN_V * (t - T0) / MAN_H * 192, 1), pouch: true, haze: [HZ, hazeZ(mz) + 0.03] });
      } else if (it.bank) drawBank(ctx, it.bank, lt); else drawTree(ctx, it.tr, t);
    }
    // savrulan birkaç yaprak (yakın ağaçlardan, sağa doğru süzülür; bandın üstünde kalır)
    for (let i = 0; i < 7; i++) {
      const per = 3.2, ph = ((lt + i * per / 7) % per) / per;
      const tr = LEAF_SRC[i % LEAF_SRC.length];          // sabit kaynak ağaçlar (liste kareden kareye değişmez → yaprak sıçramaz)
      const x0 = PX(tr.w, tr.Z), y0 = PY(tr.Z) - FK * TREE_H / rz(tr.Z) * 0.6;
      const x = x0 + ph * 260 + Math.sin(ph * 9 + i) * 14, y = y0 + ph * 90 + Math.sin(ph * 6 + i * 2) * 10;
      const fa = C.clamp((1044 - y) / 24); if (fa <= 0) continue;
      ctx.globalAlpha = Math.sin(Math.PI * ph) * 0.95 * fa;
      G.leafShape(ctx, x, y, 13, 4.4 * Math.abs(Math.cos(ph * 11 + i)) + 0.6, ph * 9 + i, '#74BC6E', '#3E9A5F');
      ctx.globalAlpha = 1;
    }
    K.fog(ctx, { y: HY - 8, h: 46, col: HZ, a: 0.6, t: lt, speed: 5, dir: -1, n: 6, seed: 12, base: false });
  });

  // ---- gölgedeki çayır yüzü (p=1.2): mana yazısının zemini ----
  cam.layer(ctx, 1.2, () => {
    Z.face(ctx, { prof: n1, x0: -300, x1: 1500, bottom: 2300, yTop: 950, yMid: 1130, yBot: 1620, c0: '#2B5A4A', c1: '#2C6148', c2: '#3F8456', t: lt,
      rim: { col: '#8CCB74', w: 9, f: x => 0.55 + 0.45 * Math.sin(x * 0.008 + 1) },
      inside: c => {
        // yüzün içinde ikinci sırt: sağdaki tepeden sola kıvrılarak inen yumuşak kat (iki yakın ton)
        c.fillStyle = C.rgba('#3A7455', 0.5); c.beginPath(); c.moveTo(1130, 940); c.bezierCurveTo(1010, 1040, 930, 1090, 905, 1210); c.bezierCurveTo(880, 1340, 700, 1400, 560, 1640); c.lineTo(1600, 1640); c.lineTo(1600, 900); c.closePath(); c.fill();
        Z.slopeRipples(c, { prof: n1, x0: -300, x1: 1500, d0: 50, d1: 620, rows: 9, flat: 0.5, flatY: 1010, t: lt, speed: -4, col: '#214B3C', a: 0.26, thick: 4.2, amp: 5, len: 420, seed: 4, persp: 1.15 });
        G.meadow(c, { prof: n1, x0: -120, x1: 1300, d0: 26, d1: 560, rows: 6, gap: 140, h: 15, flat: 0.5, flatY: 1010, t: lt, light: L, seed: 3, col: C.rgba('#234F3F', 0.55), colLit: C.rgba('#4A8A62', 0.5), persp: 1.2, sway: 0.8 });
      } });
    // sırtın üstünde ot ve çiçekler: dereyi iki yandan çerçeveler
    for (const [x, s, sd, h] of [[-40, 1.3, 3, 58], [96, 1.0, 5, 50], [236, 0.8, 7, 42], [716, 0.8, 9, 42], [905, 1.0, 11, 50], [1090, 1.25, 13, 56], [1230, 1.0, 15, 50]]) Z.tuft(ctx, { x, y: n1(x) + 5, s, t: lt + sd * 0.3, light: L, seed: sd, n: 9, h, col: '#256B45', colLit: '#7CC46C', sway: 1.5, shadow: false });
    for (const [x, d, s, st, sd, pk] of [[20, 14, 1.0, 62, 2, 0], [58, 22, 0.8, 44, 5, 1], [168, 14, 0.75, 46, 8, 0], [800, 12, 0.7, 42, 11, 0], [962, 16, 0.95, 60, 14, 1], [1010, 24, 1.05, 48, 17, 0], [1150, 18, 0.9, 58, 20, 0]])
      Z.flower(ctx, { x, y: n1(x) + d, s, stem: st, r: 23, t: lt + sd * 0.4, light: L, seed: sd, pet: pk ? '#FAC9D5' : '#FFFFFF', petSh: pk ? '#EFA2B6' : '#EADCE6', sway: 1.4 });
  });

  // ---- ön çayırlar: çapraz iki yamaç, birbirini örter; aralarında ince pus ----
  const yS = 1400;
  Z.haze(ctx, { y: yS + 120, h: 420, col: '#8FC79A', a: 0.16, t: lt, x0: -100, x1: 1200 });
  Z.near(ctx, cam, 1.5, 1400, yS, q => {
    const xa = q.toW(-60), xb = q.toW(1140);
    Z.hump(ctx, { prof: M1, peak: 1420, light: L, x0: xa - 40, x1: xb + 40, bottom: 2500, lit: '#74BE66', lit2: '#4DA158', shade: '#2F7F4C', rs: 160, gh: 620, t: lt,
      ripples: { d0: 40, d1: 620, rows: 8, flat: 0.45, flatY: 1560, speed: -5, col: '#3F8F4E', a: 0.42, colLit: '#A9DC86', aLit: 0.45, thick: 8, amp: 8, len: 400, seed: 9, persp: 1.3, x0: xa - 100, x1: xb + 100 },
      rim: { col: '#D6F0A8', w: 7, ph: 1.2, x0: xa - 20, x1: xb + 20 },
      inside: c => G.meadow(c, { prof: M1, x0: xa, x1: xb, d0: 26, d1: 560, rows: 7, gap: 104, h: 24, flat: 0.45, flatY: 1560, t: lt, light: L, seed: 6, col: '#3A8E4C', colLit: '#A5DA82', persp: 1.3, sway: 1.5 }) });
    for (const [x, d, s, sd] of [[330, 30, 1.0, 3], [585, 26, 1.15, 6], [700, 120, 1.3, 9], [905, 26, 1.2, 12], [1120, 40, 1.3, 15], [470, 170, 1.4, 18]]) Z.tuft(ctx, { x, y: M1(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 10, h: 62, col: '#2A7C46', colLit: '#9AD67C', sway: 1.8 });
    for (const [x, d, s, st, sd, pk] of [[640, 60, 1.15, 58, 21, 0], [682, 78, 0.9, 40, 24, 1], [812, 70, 1.0, 54, 27, 0], [980, 74, 1.25, 60, 30, 0], [1026, 96, 1.0, 42, 33, 1], [860, 190, 1.35, 62, 36, 0], [560, 150, 1.2, 56, 39, 0], [1110, 180, 1.4, 60, 42, 0]])
      Z.flower(ctx, { x, y: M1(x) + d, s, stem: st, r: 24, t: lt + sd * 0.3, light: L, seed: sd, pet: pk ? '#FAC9D5' : '#FFFFFF', petSh: pk ? '#EFA2B6' : '#EADCE6', sway: 1.6 });
  });
  Z.near(ctx, cam, 1.8, 1400, yS, q => {
    const xa = q.toW(-60), xb = q.toW(1140);
    Z.hump(ctx, { prof: M2, peak: -700, light: L, x0: xa - 40, x1: xb + 40, bottom: 2500, lit: '#3B8E52', shade: '#36874F', shade2: '#256C42', rs: 100, gh: 1000, t: lt,
      shRipples: { d0: 34, d1: 420, rows: 6, flat: 0.35, flatY: 1760, speed: -5, col: '#205F3B', a: 0.4, thick: 8, amp: 8, len: 400, seed: 23, persp: 1.3, x0: xa - 100, x1: xb + 100 },
      rim: { col: '#A9DC84', w: 7, ph: 0.4, x0: xa - 20, x1: xb + 20 },
      inside: c => G.meadow(c, { prof: M2, x0: xa, x1: xb, d0: 24, d1: 380, rows: 5, gap: 96, h: 28, flat: 0.35, flatY: 1760, t: lt, light: L, seed: 8, col: '#1F6240', colLit: '#5FB267', persp: 1.3, sway: 1.5 }) });
    for (const [x, d, s, sd] of [[60, 20, 1.3, 3], [330, 24, 1.2, 6], [600, 30, 1.2, 9]]) Z.tuft(ctx, { x, y: M2(x) + d, s, t: lt + sd * 0.4, light: L, seed: sd, n: 10, h: 64, col: '#1F6B40', colLit: '#74C46E', sway: 1.8 });
  });
  // ---- en ön (p≈2.1): S-135 çiçek öbekleri köşeleri çerçeveler ----
  Z.near(ctx, cam, 2.1, 1920, 1920, q => {
    const w = 1;
    for (const o of BLOOMS) G.bloom(ctx, Object.assign({}, o, { t: lt + o.seed * 0.5, light: L, sway: 1.5 * w }));
  });
  // yaprak ve taç yaprağı: ön çayırın üstünden sağa süzülür (yazı kutusunun altında)
  for (let i = 0; i < 6; i++) {
    const per = 4.6, ph = ((lt + i * per / 6) % per) / per, x = -60 + ph * 1250, y = 1440 + 60 * i + 70 * Math.sin(ph * 5 + i * 1.7) - 40 * ph, a = Math.sin(Math.PI * ph);
    ctx.globalAlpha = a; K.petal(ctx, { x, y, s: 1.1 + 0.25 * (i % 3), rot: ph * 8 + i, col: i % 2 ? '#FFFFFF' : '#FBD0DA', colSh: i % 2 ? '#EADCE6' : '#EFA9BB' }); ctx.globalAlpha = 1;
  }
}
// ön plan öbekleri (p=2.1 dünya x'i; taban y≈1950)
const BLOOMS = [
  { x: 40, y: 1950, s: 2.15, seed: 2, leaves: 11, spread: 84, len: 84, fl: [[-18, -112, 40], [58, -62, 31], [-74, -48, 27]], buds: [[-46, 214, -0.12], [44, 180, 0.24]] },
  { x: 390, y: 1985, s: 1.7, seed: 7, leaves: 9, spread: 74, len: 72, fl: [[14, -70, 34], [-56, -40, 24]], buds: [[52, 136, 0.35]] },
  { x: 700, y: 1980, s: 1.65, seed: 11, leaves: 9, spread: 76, len: 70, fl: [[-26, -58, 30], [44, -78, 35]], buds: [[-62, 128, -0.35]] },
  { x: 1045, y: 1955, s: 2.25, seed: 5, leaves: 11, spread: 86, len: 86, fl: [[10, -98, 41], [-66, -58, 30], [70, -44, 27]], buds: [[-40, 176, -0.26], [48, 224, 0.1]] },
  { x: 1400, y: 1975, s: 1.9, seed: 13, leaves: 10, spread: 80, len: 76, fl: [[-10, -80, 36], [56, -46, 26]], buds: [[-50, 170, -0.2]] },
];

// önbelleği baştan doldur (ilk karelerde gecikme olmasın): sahne boyunca görünecek (tohum, pus düzeyi) çiftleri
function init() {
  for (let lt = 0; lt <= DUR; lt += 0.2) {
    ZC = camZC(lt); CW = camCW(lt);
    for (const q of TREES) { const r = rz(q.Z); if (r > 0.3 && r <= 10.2) treeBitmap(q.seed, Math.min(HL, Math.round(hazeZ(q.Z) / 0.9 * HL))); }
  }
}
module.exports = { draw, camAt, T0, init, events: [{ t: 108.25, k: 'cut' }] };
