// S24 — "İşte hastalık bu nokta-i nazardan hiç aldatmaz bir nâsih ve ikaz edici bir mürşiddir." (97.60–106.00)
// s19/s20/s25/s26'nın odası (_room + _s19_bed: aynı yatak, pencere, kandil, yorgan; s20'deki komodin ve kum saati,
// burada 75 px sağda ki okunan kitap kum saatinin önüne düşmesin). Gece sonu → şafak öncesi ilk ılıklık (mood 0.16→0.42,
// sahne boyunca sürekli ve yavaş; hiçbir vuruşa bağlı değil). Adam yatağın ortasında doğrulmuş oturur (s20'deki gibi).
// Mecaz maddileşmez: hastalığın "nasihati / ikazı / rehberliği" yalnız adamın gerçek davranışıyla gösterilir
// (fener, ışın, parıltı, yanıp sönme, gökten inen ışık YOK; kum saatine ve kitaba sihirli hiçbir şey olmaz).
//  97.15–98.6  giriş: yorgun, yarı kapalı gözler, hafif ateş kızarıklığı, yavaş nefes (kamera kuruluş planı).
//  98.56 "İşte hastalık": hastalık dalgası — yüzünü buruşturur (gözler sıkılı, kaşlar kalkık), öne büzülür, eli
//         göğsüne yapışık yükselip (parmaklar yukarı) alnına gider; yanak kızarıklığı nabız gibi atar; yavaş, derin bir nefes.
//  99.52 "bu nokta-i nazardan": (yalnız niteleme; kendi olayı yok) eli aynı yoldan kucağına iner, yüz ve nefes
//         yatışır, 100.05–100.95 uzun bir soluk veriş; kamera yalnız yavaşça iter.
// 100.94 "hiç aldatmaz": bakışını komodindeki kum saatine çevirir (kum sabit hızla akar), berrak ve sakin;
//         101.3–101.76 hafif baş onayı.
// 101.58 "bir nâsih": eli kucaktan komodinin solundan yükselip kitabın üstüne iner, 102.14'te kapalı kitabı (Risale
//         rengi #D68661) kavrar, kaldırır; uzak eli arkadan sağ kenarı tutar; 102.66–102.98 kitap açılır ve 3/4 ona
//         döner (sayfalar yüzüne bakar); başı eğik, dikkatle okur (sayfalarda yazı yok, yalnız soluk gri çizgiler).
// 103.36 "ve ikaz edici": okumayı bırakır, gözlerini kitaptan komodindeki kum saatine kaldırır, kitap biraz iner; gözler
//         açılır, kaşlar sessiz bir farkındalıkla kalkar; 104.0–104.46 küçük bir baş onayı (uyarıyı kalbine alır).
// 104.4 "bir mürşiddir": yakın eli sol yaprağın kenarına gider, 104.66–105.0 kitabı yavaşça kapatır; 104.98–105.48
//         kitabı kucağına indirir (iki eli üstünde); başını kaldırıp sakin bir kararlılıkla ileri bakar, hafif tebessüm
//         (~105.7'den itibaren dingin son duruş; s25'in açılışı gibi oturuş, eller kucakta, kadraj ve baş konumu yakın).
// Kamera: kuruluş planından tek, kesintisiz yavaş itme (1.6→2.3, tekdüze), zumla birlikte yumuşak sağa-yukarı kayma
// (kum saati ve kitap kadraja girer). Anlam bandı (y≈1400–1520) hep yorganın/karyolanın koyu tonlarına düşer.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const B = require('./_s19_bed');
const { seg, E, lerp, clamp, rgba, mix, TAU } = C;
const d = C.deg;

// ---------- vuruşlar ----------
const T_ISTE = 98.68, T_HAST = 98.94, T_BU = 99.52, T_HIC = 101.04, T_ALD = 101.36, T_NASIH = 102.18;
const T_VE = 103.32, T_EDICI = 103.96, T_MURSID = 104.48;
const T_REACH = 101.58, T_GRAB = 102.14;           // kitaba uzanma → kavrama
const T_UP = 102.7, T_OPEN0 = 102.66, T_OPEN1 = 102.98;
const T_EDGE0 = 104.4, T_EDGE1 = 104.7;
const T_CLOSE0 = 104.66, T_CLOSE1 = 105.0, T_LAP0 = 104.98, T_LAP1 = 105.48;

const HIP = B.LIE_HIP, H = B.H, WORLD_LIGHT = -2.4;
const DX = 75;                                     // komodin s20'dekinden biraz sağda (kitap kum saatinin önüne düşmesin)
const STAND_TOP = B.STAND.top - 4;                 // komodin tablasının üst yüzü (1146)
const STAND_L = B.STAND.x + DX - 82;               // tablanın sol kenarı
const HG = { x: B.HG.x + DX, y: B.HG.y, s: B.HG.s };

function moodAt(t) { return lerp(0.16, 0.42, E.inOutSine(seg(t, 97.1, 106.4))); }

// ---------- kitap ----------
// yerel: köken sırtın alt köşesi, x ön kenara doğru, y aşağı. beta: 0.17 yatık (kapak üstte, ön yüz görünür) → π/2 bize dönük.
// open: 0 kapalı → 1 açık (sol yaprak sırt çevresinde sola döner). Yazı yok.
const BK = { w: 58, h: 78, T: 12 };
const FLAT = 0.17, FACE = Math.PI / 2;
const LEATHER = '#D68661', LEATHER_D = '#9A5638', LEATHER_L = '#F0AE84', SPINE = '#A85E3E';
const PAGE = '#FBF3E2', PAGE_L = '#F6EBD2', PAGE_EDGE = '#F1E4C6';

// kitabın dünyadaki hâli: A = kapalı kitabın alt kenar ortası (açıkken sırtın altı), r, beta, open
const A_STAND = [STAND_L + 7 + BK.w / 2 - 22, STAND_TOP];
const A_LIFT = [A_STAND[0] - 12, STAND_TOP - 26];
const A_READ = [812, 1098];
const A_LAP = [762, 1163];
const LAP_BETA = 1.12;                            // kucakta: alt kenarı dizlerinde, karnına hafif yaslı
const R_READ = 0.08;                             // okurken düzlem içi eğim
// okurken kitap yüzüne dönük (3/4): sayfalar dikey eksen çevresinde YAW_TH kadar ona döner; iki sayfa sırtta hafif V
// açar (YAW_DL), bu yüzden ona yakın sol sayfa daha geniş, uzaktaki sağ sayfa daha dar görünür. Yalnız yatay kısalma.
const YAW_TH = d(56), YAW_DL = d(10);
function yawScale(yaw) { const th = YAW_TH * yaw, dl = YAW_DL * yaw; return [Math.cos(th - dl), Math.cos(th + dl)]; }
function bookAt(t) {
  let A = A_STAND.slice(), r = 0, beta = FLAT;
  const k1 = E.inOutSine(seg(t, T_GRAB, T_GRAB + 0.24));
  const k2 = E.inOutSine(seg(t, T_GRAB + 0.14, T_UP));
  if (k1 > 0) { A = [lerp(A[0], A_LIFT[0], k1), lerp(A[1], A_LIFT[1], k1)]; beta = lerp(FLAT, 0.62, k1); r = lerp(0, -0.1, k1); }
  if (k2 > 0) { A = [lerp(A[0], A_READ[0], k2), lerp(A[1], A_READ[1], k2)]; beta = lerp(beta, FACE, k2); r = lerp(r, R_READ, k2); }
  // okurken nefesle hafifçe iner-kalkar
  const hold = E.smooth(seg(t, T_UP, T_UP + 0.3)) * (1 - E.smooth(seg(t, T_LAP0, T_LAP0 + 0.2)));
  A[1] += 1.6 * Math.sin(t * 2.3) * hold;
  // açılırken yer çekimiyle biraz daha eğilir
  const op = E.inOutSine(seg(t, T_OPEN0, T_OPEN1));
  r -= 0.08 * Math.sin(Math.PI * op);
  // "ikaz edici": bakışını kaldırırken kitap biraz iner
  const lo = E.inOutSine(seg(t, T_VE + 0.06, T_VE + 0.64));
  A[1] += 12 * lo; r += 0.08 * lo;
  // kapanış ve kucağa bırakış
  const cl = E.inOutSine(seg(t, T_CLOSE0, T_CLOSE1));
  const lap = E.inOutSine(seg(t, T_LAP0, T_LAP1));
  if (lap > 0) { A = [lerp(A[0], A_LAP[0], lap), lerp(A[1], A_LAP[1], lap)]; r = lerp(r, -0.14, lap); beta = lerp(beta, LAP_BETA, E.smooth(lap)); }
  const open = op * (1 - cl);
  // açılırken ona döner; kapanıp kucağa inerken yeniden bize döner
  const yaw = E.inOutSine(seg(t, T_OPEN0 - 0.04, T_OPEN1 + 0.18)) * (1 - E.inOutSine(seg(t, T_CLOSE0 + 0.08, T_LAP1 - 0.08)));
  return { A, r, beta, open, yaw };
}
// yerel nokta → dünya (köken: sırtın altı; açık kitap sırtı A'da, kapalı kitap A'da ortalanır)
// (yaw: yerel x, sırtın solunda sL, sağında sR ile kısalır)
function bookXf(bk) {
  const c = Math.cos(bk.r), s = Math.sin(bk.r);
  const [sL, sR] = yawScale(bk.yaw || 0);
  const ox = -BK.w * sR / 2 * (1 - bk.open);
  const O = [bk.A[0] + ox * c, bk.A[1] + ox * s];
  const mx = (x) => x * (x < 0 ? sL : sR);
  return { O, sL, sR, toW: (x, y) => { x = mx(x); return [O[0] + x * c - y * s, O[1] + x * s + y * c]; }, dir: (x, y) => [x * c - y * s, x * s + y * c] };
}
// kapak yüzündeki bir nokta (u: sırttan ön kenara 0..1, v: alt kenardan üste 0..1) → yerel
function coverPt(bk, u, v) {
  const st = BK.T * Math.cos(bk.beta), fh = BK.h * Math.sin(bk.beta);
  return [u * BK.w, -st - v * fh];
}
function drawBook(ctx, bk) {
  const { w, h, T } = BK;
  const st = T * Math.cos(bk.beta), fh = h * Math.sin(bk.beta);
  const top = -st - fh, fb = -st;
  const xf = bookXf(bk);
  const la = WORLD_LIGHT - bk.r;
  const tone = (pts, base, dark, light, seed, o = {}) => P.toneShape(ctx, pts, Object.assign({ base, dark, light, lightAng: la, rim: false, shadowW: 0.14, lightW: 0.1, dabs: 0, highlights: 0, texture: 0.3, seed }, o));
  ctx.save(); ctx.translate(xf.O[0], xf.O[1]); ctx.rotate(bk.r);
  const th = bk.open * Math.PI, c = Math.cos(th), sn = Math.sin(th);
  const lift = sn * h * 0.05;
  ctx.save(); ctx.scale(xf.sR, 1);                 // sırtın sağı (kapalı kitap, sağ yarı, sağdaki sol yaprak)
  // alt yüz (yatıkken görünen ön kenar): kapakların kenarı + sayfa bloğu
  if (st > 0.5) {
    tone(P.rectPts(0, -st, w, st), LEATHER_D, '#6E3A24', LEATHER, 2401);
    P.flat(ctx, P.rectPts(w * 0.07, -st * 0.78, w * 0.9, st * 0.56), PAGE_EDGE);
    ctx.strokeStyle = rgba('#C8B48E', 0.7); ctx.lineWidth = 0.8;
    for (let i = 1; i < 3; i++) { const y = -st * 0.78 + st * 0.56 * i / 3; ctx.beginPath(); ctx.moveTo(w * 0.08, y); ctx.lineTo(w * 0.96, y); ctx.stroke(); }
  }
  // kapalıyken sağdaki sayfa kenarı (hacim)
  const sliver = (1 - clamp(bk.open * 6)) * clamp((fh - 10) / 30);
  if (sliver > 0.01) {
    ctx.save(); ctx.globalAlpha *= sliver;
    P.flat(ctx, [[w, top + 3], [w + T * 0.32, top + 5], [w + T * 0.32, fb - 1], [w, fb]], PAGE_EDGE);
    ctx.strokeStyle = rgba('#C8B48E', 0.8); ctx.lineWidth = 0.8;
    ctx.beginPath(); ctx.moveTo(w + T * 0.16, top + 5); ctx.lineTo(w + T * 0.16, fb - 1); ctx.stroke();
    ctx.restore();
  }
  // sağ yarı: arka kapak kenarı + sağ sayfa (yaprak kalkınca görünür)
  const lines = (x0, x1, a, skew) => {
    if (a <= 0.01) return;
    ctx.strokeStyle = rgba('#8E8A86', 0.32 * a); ctx.lineWidth = 1.2; ctx.lineCap = 'round';
    for (let i = 0; i < 7; i++) {
      const v = 0.16 + i * 0.105, y = top + fh * v;
      const xa = lerp(x0, x1, 0.12), xb = lerp(x0, x1, i === 6 ? 0.55 : 0.86);
      ctx.beginPath(); ctx.moveTo(xa, y + skew * 0.12); ctx.lineTo(xb, y + skew * 0.86); ctx.stroke();
    }
  };
  if (bk.open > 0.002) {
    // ona dönükken sağ yarının sayfa bloğunun dış kenarı (ön kesim) bize görünür: sayfanın sağında ince bir şerit
    const ew = BK.T * 0.85 * Math.sin(YAW_TH * (bk.yaw || 0)) / xf.sR * clamp(bk.open * 3);
    if (ew > 0.4) {
      tone([[w * 0.99, top], [w * 0.99 + ew + 1.5, top + 1], [w * 0.99 + ew + 1.5, fb + 1], [w * 0.99, fb + 1.5]], '#B4683F', '#7E4228', '#D88A5E', 2407, { texture: 0.2 });
      P.flat(ctx, [[w * 0.97, top + 2], [w * 0.97 + ew, top + 2.5], [w * 0.97 + ew, fb - 1.5], [w * 0.97, fb - 2]], PAGE_EDGE);
      ctx.strokeStyle = rgba('#C8B48E', 0.75); ctx.lineWidth = 0.7;
      for (let i = 1; i < 4; i++) { const x = w * 0.97 + ew * i / 4; ctx.beginPath(); ctx.moveTo(x, top + 3); ctx.lineTo(x, fb - 2.5); ctx.stroke(); }
    }
    tone([[0, top - 1.5], [w * 1.03, top - 2], [w * 1.03, fb + 1.5], [0, fb + 1.5]], '#C27450', '#8A4A30', '#DE9468', 2402, { texture: 0.25 });
    tone([[0, top + 2], [w * 0.97, top + 1], [w * 0.97, fb - 2], [0, fb - 2]], PAGE, '#DCCDB0', '#FFFAF0', 2403, { shadowW: 0.1, texture: 0.2 });
    lines(0, w * 0.97, 1, -1);
  }
  // sol yaprak (ön kapak + yarı sayfalar)
  if (c >= 0) {
    const x1 = w * c;
    const leaf = [[0, top], [x1, top - lift], [x1, fb - lift], [0, fb]];
    if (x1 > 0.8) {
      tone(leaf, LEATHER, LEATHER_D, LEATHER_L, 2404);
      // sırt şeridi ve süs çerçevesi (yazı yok)
      const m = (u, v) => [u * x1, lerp(top, fb, v) - lift * u];
      P.flat(ctx, [m(0, 0), m(0.14, 0), m(0.14, 1), m(0, 1)], SPINE);
      ctx.strokeStyle = rgba('#F6D6A0', 0.8 * clamp(fh / 40)); ctx.lineWidth = 1.5;
      ctx.beginPath(); const fr = [m(0.26, 0.13), m(0.86, 0.13), m(0.86, 0.87), m(0.26, 0.87)];
      fr.forEach(([a, b], i) => (i ? ctx.lineTo(a, b) : ctx.moveTo(a, b))); ctx.closePath(); ctx.stroke();
    }
    // yaprak dik dururken kalınlığı görünür
    if (bk.open > 0.002) {
      const tw = T * 0.7 * sn;
      if (tw > 0.6) P.flat(ctx, [[x1, top - lift], [x1 + tw, top - lift + 1], [x1 + tw, fb - lift - 1], [x1, fb - lift]], PAGE_EDGE);
    }
  }
  ctx.restore();
  if (c < 0) {
    ctx.save(); ctx.scale(xf.sL, 1);               // sırtın solu: açık sol yaprak
    const x1 = w * c;
    tone([[0, top - 1.5], [x1 * 1.03, top - 2 - lift], [x1 * 1.03, fb + 1.5 - lift], [0, fb + 1.5]], '#C27450', '#8A4A30', '#DE9468', 2405, { texture: 0.25 });
    tone([[0, top + 2], [x1 * 0.97, top + 1 - lift], [x1 * 0.97, fb - 2 - lift], [0, fb - 2]], PAGE_L, '#D8C8A8', '#FFFAF0', 2406, { shadowW: 0.1, texture: 0.2 });
    lines(0, x1 * 0.97, -c, -lift);
    ctx.restore();
  }
  if (bk.open > 0.002) { ctx.strokeStyle = rgba('#B8A07A', 0.8); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(0, top + 2); ctx.lineTo(0, fb - 2); ctx.stroke(); }
  ctx.restore();
}

// ---------- adam ----------
// yorgun oturuş (s20'deki gibi yatağın ortasında; eller kucakta)
const REST = { up: 1, torso: d(10), spine: 0.15, neck: d(10), head: d(16), armN: d(-12), elbowN: d(54), handN: d(22), armF: d(-6), elbowF: d(58), handF: d(20), armFollow: 0, eye: 0.55, brow: 0.5, mouth: -0.15, grip: 0.2 };
const HAND_L = M.L.hand * H;
function face(q, f, k) { if (k <= 0) return q; for (const key in f) q[key] = lerp(q[key], f[key], k); return q; }
// kavrama: el ortası (k=0.42) hedefte, yön dir
function gripIK(q, side, g, dir, w) {
  if (w <= 0.001) return q;
  const L = Math.hypot(dir[0], dir[1]) || 1, u = [dir[0] / L, dir[1] / L];
  const len = HAND_L * (1 - (q.grip ?? 0) * 0.35);
  return B.armIK(q, [g[0] - u[0] * len * 0.42, g[1] - u[1] * len * 0.42], u, side, w, { hip: HIP });
}
function angDir(a) { return [Math.cos(a), Math.sin(a)]; }
function angOf(w, tp) { return Math.atan2(tp[1] - w[1], tp[0] - w[0]); }
// çizilen elin (grip ile kısalan) kavrama noktası: gripIK'nin tersi
function gripOf(w, tp, grip) { const a = angOf(w, tp), len = HAND_L * (1 - grip * 0.35) * 0.42; return [w[0] + Math.cos(a) * len, w[1] + Math.sin(a) * len]; }
function bez2(a, b, c, u) { const v = 1 - u; return [v * v * a[0] + 2 * v * u * b[0] + u * u * c[0], v * v * a[1] + 2 * v * u * b[1] + u * u * c[1]]; }
function mixAng(a, b, k) { let dd = b - a; while (dd > Math.PI) dd -= TAU; while (dd < -Math.PI) dd += TAU; return a + dd * k; }

function manState(t) {
  let q = Object.assign({}, REST);
  // nefes (hastalık dalgasında derin ve yavaş)
  const br = Math.sin(t * 2.3);
  // ---- "İşte hastalık": büzülme, alına el
  const wv = E.inOutSine(seg(t, T_ISTE - 0.08, T_ISTE + 0.4)) * (1 - E.inOutSine(seg(t, T_BU, T_BU + 0.7)));
  face(q, { torso: d(17), spine: 0.32, neck: d(14), head: d(10), eye: 0, brow: 1, mouth: -0.5 }, wv);
  const deep = Math.sin(Math.PI * seg(t, T_HAST + 0.1, T_BU + 0.25));
  q.torso -= d(3.5) * deep; q.head -= d(3) * deep; q.mouth += 0.15 * deep;
  // ---- "bu nokta-i nazardan": yatışma
  const st = E.inOutSine(seg(t, T_BU, T_BU + 0.65));
  face(q, { torso: d(9), spine: 0.12, neck: d(8), head: d(12), eye: 0.62, brow: 0.35, mouth: -0.08 }, st * (1 - wv));
  const exhale = Math.sin(Math.PI * seg(t, 100.05, 100.95));
  q.torso += d(1.6) * exhale; q.head += d(2) * exhale;
  // ---- "hiç aldatmaz": kum saatine bakış + onay
  const hg = E.inOutSine(seg(t, T_HIC - 0.1, T_HIC + 0.42));
  // kaş değerleri başın eğimini telafi eder: baş ~45° önde iken düşük kaş değeri dünyada burna doğru inen sert bir çizgi
  // olur; burada kaşlar dünyada düz/yumuşak kalsın diye yüksek tutulur (sakin kabul, sert değil)
  face(q, { torso: d(11), neck: d(14), head: d(15), eye: 0.84, brow: 0.95, mouth: 0.14 }, hg);
  const nod = Math.sin(Math.PI * seg(t, T_ALD - 0.06, T_ALD + 0.4));
  q.head += d(7) * nod; q.neck += d(2) * nod;
  // ---- uzanma, kaldırma, okuma (baş kitabı izler)
  const rd = E.inOutSine(seg(t, T_REACH + 0.1, T_UP));
  q.torso += d(4) * Math.sin(Math.PI * seg(t, T_REACH, T_GRAB + 0.3));
  face(q, { torso: d(13), spine: 0.12, neck: d(18), head: d(30), eye: 0.6, brow: 1.22, mouth: 0.06 }, rd);
  // ---- "ikaz edici": bakışını kitaptan komodindeki kum saatine (üst hazneye) kaldırır, gözler açılır, kaşlar kalkar,
  // küçük onay (farkındalığın bir nesnesi olsun; duvara boş bakış değil)
  const up = E.inOutSine(seg(t, T_VE + 0.04, T_VE + 0.64));
  face(q, { torso: d(8), spine: 0.08, neck: d(9), head: d(15), eye: 1, brow: 1.38, mouth: -0.02 }, up);
  const nod2 = Math.sin(Math.PI * seg(t, T_EDICI + 0.04, T_EDICI + 0.5));
  q.head += d(8) * nod2; q.neck += d(2) * nod2;
  const set = E.smooth(seg(t, T_EDICI, T_EDICI + 0.5));
  q.brow = lerp(q.brow, 1.05, set * up);
  // ---- "mürşiddir": kitaba bakıp kapatır, sonra başını kaldırıp sakin ileri bakar
  const cdown = E.inOutSine(seg(t, T_EDGE0, T_CLOSE0 + 0.16));
  face(q, { torso: d(9), neck: d(10), head: d(28), eye: 0.62, brow: 1.18, mouth: 0.12 }, cdown);
  const res = E.inOutSine(seg(t, T_LAP0, T_LAP1 + 0.22));
  face(q, { torso: d(5), spine: 0.06, neck: d(4), head: d(-1), eye: 0.84, brow: 0.04, mouth: 0.3 }, res);
  // göz kırpmaları
  for (const tb of [97.9, 100.62, 105.9]) if (t > tb && t < tb + 0.12) q.eye = Math.min(q.eye, 0.08);
  q.torso += d(0.8) * br * (1 - wv * 0.6); q.head -= d(0.5) * br;
  q.up = 1;

  // ---- kollar
  // Kollar IK ile dünya hedeflerine gider. Her hareket, kolun o anki FK duruşunun kavrama noktasından başlar
  // (IK orada FK ile birebir aynıdır), böylece ağırlık karışımına gerek kalmaz ve sıçrama olmaz.
  const bk = bookAt(t);
  const xf = bookXf(bk);
  const pr = B.probe(q, { hip: HIP });           // kollar henüz dinlenme (FK) duruşunda
  // yakın el: alın — el göğsün önünden yükselir (kol öne uzanıp komodine değmesin), aynı yoldan iner
  const fore = E.inOutSine(seg(t, T_ISTE - 0.12, T_ISTE + 0.48)) * (1 - E.inOutSine(seg(t, T_BU + 0.02, T_BU + 0.74)));
  if (fore > 0) {
    const u = M.L.head * H;
    q.grip = lerp(q.grip, 0.05, fore);
    const g1 = [pr.forehead[0] + pr.hf[0] * 0.3 * u + pr.hu[0] * 0.02 * u, pr.forehead[1] + pr.hf[1] * 0.3 * u + pr.hu[1] * 0.02 * u];
    const a1 = Math.atan2(-pr.hf[1] * 0.8 + pr.hu[1] * 0.6, -pr.hf[0] * 0.8 + pr.hu[0] * 0.6);
    const a0 = angOf(pr.wrist, pr.tip);
    // bilek yolu (dünya): kucaktaki FK bileğinden başlar, gövdenin önüne yapışık yükselir (karın → göğüs), en son
    // alına gelir; el erkenden parmakları yukarı dönük olur (öne, komodine uzanıyormuş gibi okunmasın)
    const len1 = HAND_L * (1 - 0.05 * 0.35) * 0.42;
    const w1 = [g1[0] - Math.cos(a1) * len1, g1[1] - Math.sin(a1) * len1];
    const tdx = pr.sh[0] - pr.hip[0], tdy = pr.sh[1] - pr.hip[1], tl = Math.hypot(tdx, tdy) || 1;
    const td = [tdx / tl, tdy / tl], nf = [-td[1], td[0]];
    const onT = (k, f) => [pr.hip[0] + td[0] * tl * k + nf[0] * f, pr.hip[1] + td[1] * tl * k + nf[1] * f];
    const c1 = onT(0.42, 78), c2 = onT(0.9, 92);   // gövdenin biraz önünden: dirsek sırt çizgisinin gerisine kaçmaz
    const v = 1 - fore, wr = [
      v * v * v * pr.wrist[0] + 3 * v * v * fore * c1[0] + 3 * v * fore * fore * c2[0] + fore * fore * fore * w1[0],
      v * v * v * pr.wrist[1] + 3 * v * v * fore * c1[1] + 3 * v * fore * fore * c2[1] + fore * fore * fore * w1[1]];
    B.armIK(q, wr, angDir(mixAng(a0, a1, E.inOutSine(seg(fore, 0, 0.6)))), 'N', 1, { hip: HIP });
  }
  // yakın el: kitap
  if (t > T_REACH) {
    const gr = lerp(0.55, 0.15, E.inOutSine(seg(t, T_LAP0, T_LAP1)));
    // kavrama noktası (kitap yerelinde): yatıkken üst yüzün sırt tarafı, kalkınca alt kenarın altı (avuç altta)
    const bf = clamp((bk.beta - FLAT) / (FACE - FLAT));
    let gl = [lerp(BK.w * 0.3, BK.w * 0.32, bf), lerp(-BK.T * Math.cos(bk.beta) - BK.h * Math.sin(bk.beta) * 0.5, 9, E.smooth(bf))];
    let ga = lerp(1.2, 0.18, bf);                     // elin kitap yerelindeki açısı
    // kapanış: yaprağın serbest kenarını tutup sağa çevirir; kucakta el kapağın üstünde
    const toEdge = E.inOutSine(seg(t, T_EDGE0, T_EDGE1));
    if (toEdge > 0) {
      const th = bk.open * Math.PI;
      const edge = [BK.w * Math.cos(th) * 0.92, -BK.T * Math.cos(bk.beta) - BK.h * Math.sin(bk.beta) * 0.42 - Math.sin(th) * BK.h * 0.05];
      gl = [lerp(gl[0], edge[0], toEdge), lerp(gl[1], edge[1], toEdge)];
      ga = mixAng(ga, -0.25, toEdge);
    }
    const onTop = E.inOutSine(seg(t, T_LAP0, T_LAP1));
    if (onTop > 0) {
      const cp = coverPt(bk, 0.55, 0.5);
      gl = [lerp(gl[0], cp[0], onTop), lerp(gl[1], cp[1] + 2, onTop)];
      ga = mixAng(ga, 0.12, onTop);
    }
    let g = xf.toW(gl[0], gl[1]);
    let dir = xf.dir(Math.cos(ga), Math.sin(ga));
    // uzanma yolu: kucaktan komodinin solundan yükselir, sonra kitabın üstüne iner
    const ap = seg(t, T_REACH, T_GRAB);
    if (ap < 1) {
      const k = E.inOutSine(ap);
      const grk = lerp(q.grip, gr, k);
      const s0 = gripOf(pr.wrist, pr.tip, grk), a0 = angOf(pr.wrist, pr.tip);
      g = bez2(s0, [STAND_L - 44, STAND_TOP - 120], g, k);
      dir = angDir(mixAng(a0, Math.atan2(dir[1], dir[0]), E.smooth(seg(ap, 0.3, 1))));
      q.grip = grk;
    } else q.grip = gr;
    gripIK(q, 'N', g, dir, 1);
  }
  // uzak el: kitabın sağ kenarını arkadan tutar (kitap kalkınca gelir, sona dek bırakmaz)
  const fw = E.inOutSine(seg(t, T_GRAB + 0.1, T_UP + 0.1));
  if (fw > 0) {
    const gB = xf.toW(BK.w * 0.86, -BK.h * Math.sin(bk.beta) * 0.42);
    const g0 = gripOf(pr.wristF, pr.tipF, q.grip);
    gripIK(q, 'F', [lerp(g0[0], gB[0], fw), lerp(g0[1], gB[1], fw)], angDir(mixAng(angOf(pr.wristF, pr.tipF), Math.atan2(xf.dir(Math.cos(-1.2), Math.sin(-1.2))[1], xf.dir(Math.cos(-1.2), Math.sin(-1.2))[0]), fw)), 1);
  }
  return { q, bk };
}

// ---------- ateş kızarıklığı (yalnız yüzde; halka/ışık YOK) ----------
function feverAmp(t) {
  const base = lerp(0.42, 0.0, E.smooth(seg(t, 99.6, 104.2)));
  const wave = E.smooth(seg(t, T_ISTE - 0.1, T_ISTE + 0.3)) * (1 - E.smooth(seg(t, T_BU, T_BU + 1.2)));
  const ph = ((t - T_HAST) % 0.8 + 0.8) % 0.8;
  const beat = Math.exp(-ph * 7);
  return base + wave * (0.35 + 0.3 * beat);
}
function fever(ctx, info, amp) {
  if (amp <= 0.01) return;
  const hc = info.head, u = 0.13 * H;
  const at = (a, c) => [hc[0] + info.hf[0] * a * u + info.hu[0] * c * u, hc[1] + info.hf[1] * a * u + info.hu[1] * c * u];
  ctx.save();
  ctx.beginPath(); ctx.arc(hc[0] + info.hf[0] * 0.06 * u, hc[1] + info.hf[1] * 0.06 * u, 0.4 * u, 0, TAU); ctx.clip();
  for (const [p, rr, al] of [[at(0.28, 0.2), 0.3, 0.24], [at(0.3, -0.06), 0.24, 0.34]]) {
    const g = ctx.createRadialGradient(p[0], p[1], 0, p[0], p[1], rr * u);
    g.addColorStop(0, rgba('#FF3A2A', al * amp)); g.addColorStop(1, rgba('#FF3A2A', 0));
    ctx.fillStyle = g; ctx.fillRect(p[0] - u, p[1] - u, 2 * u, 2 * u);
  }
  ctx.restore();
}

// ---------- kamera ----------
// Tek, kesintisiz, yavaş itme: zum tek bir yumuşak eğriyle 1.6→2.3 (tekdüze artar; ara anahtarlarda durmaz), merkez
// sabit bir odağa doğru kayar (zumla birlikte, yine tekdüze: sağa ve yukarı). Odak, son kadrajı (748,1018) verecek
// biçimde seçildi; 101.0'da kum saati, okurken kitap ve kum saati kadrajda; anlam bandı (y≈1400–1520) üç anlamda da
// (99.6–101.6, 102.14–104.14, 104.44–105.63) yorganın koyu tonlarına düşer.
const CAM_T0 = 97.1, CAM_T1 = 106.4, Z0 = 1.6, Z1 = 2.3, C0 = [704, 1082], C1 = [748, 1018];
const CAM_F = [(C1[0] - C0[0] * Z0 / Z1) / (1 - Z0 / Z1), (C1[1] - C0[1] * Z0 / Z1) / (1 - Z0 / Z1)];
function camAt(t) {
  const u = seg(t, CAM_T0, CAM_T1);
  const k = 0.25 * u + 0.75 * E.inOutSine(u);
  const z = lerp(Z0, Z1, k), rr = Z0 / z;
  return [z, CAM_F[0] + (C0[0] - CAM_F[0]) * rr, CAM_F[1] + (C0[1] - CAM_F[1]) * rr];
}

module.exports = {
  draw(ctx, t) {
    const mood = moodAt(t);
    const [zoom, cx, cy] = camAt(t);
    const [bx, by] = R.breathe(t, 2, 24);
    ctx.save();
    R.camera(ctx, { zoom, cx: cx + bx, cy: cy + by });
    B.drawRoom(ctx, t, { mood, clockSpeed: 1, noClock: true });
    B.rug(ctx);
    B.slippers(ctx);
    const { q, bk } = manState(t);
    const info = B.bedMan(ctx, q, { mood, hip: HIP, armOver: true, cover: 0.12, stripes: 'none' });
    fever(ctx, B.probe(q, { hip: HIP }), feverAmp(t));
    // komodin, kitap, kum saati (kum yavaşça azalır, akış sabit)
    ctx.save(); ctx.translate(DX, 0); B.stand(ctx, mood); ctx.restore();
    drawBook(ctx, bk);
    R.hourglass(ctx, HG.x, HG.y, HG.s, lerp(0.46, 0.43, seg(t, 97.1, 106.4)), t, { seed: 3 });
    // yakın kol en üstte (komodinin gövdesinin önünde kalan kısmı hariç: el oradayken komodinin arkasındadır)
    ctx.save();
    ctx.beginPath(); ctx.rect(-500, -500, STAND_L + 500, 3000); ctx.rect(STAND_L, -500, 2000, STAND_TOP + 500); ctx.clip();
    M.drawMan(ctx, info.p, Object.assign({}, info.mo, { parts: ['armN'] }));
    ctx.restore();
    ctx.restore();
  },
  sfx: [
    { t: 98.7, type: 'heartbeat', gain: 0.2 },
    { t: 98.74, type: 'rustle', gain: 0.12 },
    { t: 99.4, type: 'wind', gain: 0.05 },
    { t: 101.62, type: 'rustle', gain: 0.13 },
    { t: 102.7, type: 'paper', gain: 0.2 },
    { t: 104.72, type: 'paper', gain: 0.14 },
    { t: 105.04, type: 'rustle', gain: 0.1 },
  ],
};
