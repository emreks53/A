// S19 — "Hastalık ise birden gözünü açtırır." (79.70–83.30)
// Gece, s01'in odası. Adam yatakta hasta ve bitkin: alında/yanaklarda ateş kızarıklığı, ter damlaları, yarı kapalı
// dalgın gözler. Yatağın önündeki küçük komodinde kum saati durur, kumu akar. ("gözünü açtırır" = fark ettirir,
// uyandırır: gözlerin gerçekten açılması ya da ışık/patlama YOK.)
// 80.42 "Hastalık ise": ateş nabız gibi atar, huzursuzlanır. 81.56 "birden": bakışı kum saatine düşer ve orada kalır.
// 82.0 "gözünü açtırır": yüzü ciddileşir, düşünceli bir farkındalık; kum saatine bakarak yavaşça doğrulup oturur.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const B = require('./_s19_bed');
const { seg, E, lerp, clamp, rgba, mix, TAU, rng } = C;
const d = C.deg;

const T_HAST = 80.42, T_BIRDEN = 81.56, T_GOZ = 82.0;

// ---------------------------------------------------------------- adam
// yatarken kum saatine bakış: çene göğse doğru (baş yastıktan çok az kalkar)
const LOOK_LIE = { up: 0.03, neck: d(22), head: d(22) };
// doğrulma: 82.0–82.55 (yakın el kalçanın yanında döşeğe dayanıp iter), 82.55–83.25 öne eğilip ellerini kucağına alır
const RISE0 = 82.0, RISE1 = 82.9;   // ~0.9 sn'lik yumuşak doğrulma
function riseK(t) { return E.inOutCubic(seg(t, RISE0, RISE1)); }
const PLANT = [528, B.ROOM.mattressY - 16];      // bileğin döşekteki yeri (kalçanın gerisinde)
function manState(t) {
  let q = Object.assign({ up: 0, armFollow: 0 }, B.LIE);
  // bitkin, dalgın; "Hastalık ise" ile huzursuz
  const uneasy = E.smooth(seg(t, T_HAST - 0.05, T_HAST + 0.5));
  q.eye = lerp(0.34, 0.26, uneasy) + 0.03 * Math.sin(t * 1.5);
  q.mouth = lerp(-0.1, -0.3, uneasy);
  q.brow = lerp(0.25, 0.75, uneasy);
  q.head = d(2) - d(4) * Math.sin(seg(t, T_HAST, T_HAST + 1.0) * Math.PI) * uneasy;
  // "birden": bakışı kum saatine düşer ve orada kalır
  const look = E.inOutCubic(seg(t, T_BIRDEN - 0.06, T_BIRDEN + 0.42));
  if (look > 0) {
    q.up = lerp(0, LOOK_LIE.up, look); q.neck = lerp(q.neck, LOOK_LIE.neck, look); q.head = lerp(q.head, LOOK_LIE.head, look);
    q.eye = lerp(q.eye, 0.62, look); q.brow = lerp(q.brow, 0.35, look); q.mouth = lerp(q.mouth, -0.05, look);
  }
  // "gözünü açtırır": ciddi, düşünceli farkındalık
  const real = E.smooth(seg(t, T_GOZ - 0.04, T_GOZ + 0.4));
  const face = { eye: lerp(q.eye, 0.82, real), brow: lerp(q.brow, 0.5, real), mouth: lerp(q.mouth, -0.18, real) };
  // doğrulma: gövde kalçadan döner, sırt kıvrık, çene göğüste
  const r = riseK(t);
  if (r > 0) {
    q.up = lerp(q.up, 1, r);
    q.spine = 0.55 * Math.sin(Math.PI * r) + 0.12 * r;
    q.neck = lerp(q.neck, d(26), Math.sin(Math.PI * Math.min(1, r * 1.2)) * 0.8) ;
    q.torso = d(-6) * Math.sin(Math.PI * r);
  }
  // öne eğilip kucağa
  const lean = E.inOutSine(seg(t, RISE1 - 0.12, 83.27));
  if (lean > 0) q = B.mixPose(q, B.SIT_END, lean);
  Object.assign(q, face);
  // yakın el: yorganın altından döşeğe dayanır (IK; el yorganın kenarının altında kalır, yorgan kaydıkça açılır),
  // doğrulunca elini döşekten kaldırıp yorganın üstünden kucağına koyar
  const nt = nearTarget(t);
  if (nt.w > 0) B.armIK(q, nt.p, nt.d, 'N', nt.w);
  // nefes
  const br = Math.sin(t * 2.4);
  q.up += 0.004 * br * (1 - r * 0.5); q.head -= d(0.6) * br;
  return q;
}
// yakın elin yolu (dünya): döşek (PLANT) → döşekten kalkış (yorganın köşesinin üstü) → kucak (SIT_END'deki bilek)
const LAP = (() => {
  const pr = B.probe(B.SIT_END, { hip: B.LIE_HIP });
  return { p: pr.wrist, a: Math.atan2(pr.tip[1] - pr.wrist[1], pr.tip[0] - pr.wrist[0]) };
})();
const PLANT_A = Math.atan2(0.24, 0.97);
// kalkış: el yorganın kenarının altından geriye kayarak çıkar, bilekten kalkar (parmaklar sarkık), yorganın köşesinin
// üstünden geçip kucağa iner. [t, x, y, el açısı (ekran, derece)]
const LIFT_K = [
  [82.56, PLANT[0], PLANT[1], PLANT_A / C.deg(1)],
  [82.64, 506, 1226, 48],
  [82.71, 513, 1188, 72],
  [82.86, 600, 1166, 56],
  [83.00, 690, 1192, 36],
  [83.12, LAP.p[0], LAP.p[1], LAP.a / C.deg(1)],
];
function hermite(K, t, j) {
  if (t <= K[0][0]) return K[0][j];
  const n = K.length - 1;
  if (t >= K[n][0]) return K[n][j];
  let i = 0; while (t > K[i + 1][0]) i++;
  const t0 = K[i][0], t1 = K[i + 1][0], h = t1 - t0, u = (t - t0) / h;
  const slope = (a, b) => (K[b][j] - K[a][j]) / (K[b][0] - K[a][0]);
  const m0 = (i === 0 ? 0 : slope(i - 1, i + 1)) * h, m1 = (i + 1 === n ? 0 : slope(i, i + 2)) * h;
  const u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * K[i][j] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * K[i + 1][j] + (u3 - u2) * m1;
}
function nearTarget(t) {
  const win = E.smooth(seg(t, RISE0 + 0.14, RISE0 + 0.44)) * (1 - E.smooth(seg(t, 83.06, 83.26)));
  const p = [hermite(LIFT_K, t, 1), hermite(LIFT_K, t, 2)];
  const a = d(hermite(LIFT_K, t, 3));
  return { w: win, p, d: [Math.cos(a), Math.sin(a)] };
}
// yakın kol yorganın altından üstüne bu anda geçer: kol yorgana hiç değmiyor (82.633–82.733 arası her karede kol∩yorgan=0),
// bu yüzden geçiş görünmez (alttan/üstten çizim piksel piksel aynı)
const ARM_OVER = 82.685;
function coverAt(t) { return lerp(0.86, 0.12, E.smooth(seg(t, RISE0 + 0.1, RISE1 + 0.25))); }

// ---------------------------------------------------------------- ateş: kızarıklık, ter, titreşim (halka YOK)
function beatFn(x) { const ph = ((x % 0.72) + 0.72) % 0.72; return Math.exp(-ph * 9) + 0.6 * Math.exp(-Math.max(0, ph - 0.2) * 11) * (ph > 0.2 ? 1 : 0); }
const HEAD_U = 0.13 * B.H;
function fever(ctx, t, info) {
  const strong = E.smooth(seg(t, T_HAST - 0.08, T_HAST + 0.25));
  const b = beatFn(t - T_HAST) * strong;
  // doğrulunca ateş belirtileri söner (s20'ye kesmede sıçrama olmasın)
  const calm = (0.6 + 0.4 * (1 - E.smooth(seg(t, T_GOZ, T_GOZ + 1.0)))) * (1 - E.smooth(seg(t, 82.5, 83.25)));
  const amp = (0.55 + 0.1 * Math.sin(t * 4) + 0.45 * strong + 0.5 * b) * calm;
  const hc = info.head, u = HEAD_U;
  const at = (a, c) => [hc[0] + info.hf[0] * a * u + info.hu[0] * c * u, hc[1] + info.hf[1] * a * u + info.hu[1] * c * u];
  ctx.save();
  ctx.beginPath(); ctx.arc(hc[0] + info.hf[0] * 0.06 * u, hc[1] + info.hf[1] * 0.06 * u, 0.4 * u, 0, TAU); ctx.clip();   // yalnız yüzün içinde
  for (const [p, rr, al] of [[at(0.3, 0.22), 0.36, 0.38], [at(0.3, -0.12), 0.2, 0.3]]) {
    const g = ctx.createRadialGradient(p[0], p[1], 0, p[0], p[1], rr * u * (1 + 0.25 * b));
    g.addColorStop(0, rgba('#FF3A2A', al * amp)); g.addColorStop(1, rgba('#FF3A2A', 0));
    ctx.fillStyle = g; ctx.fillRect(p[0] - u, p[1] - u, 2 * u, 2 * u);
  }
  ctx.restore();
  const fh = at(0.3, 0.2);
  const drops = [[0.34, 0.3, 0.0], [0.14, 0.26, 0.12], [0.04, 0.14, 0.24]];
  drops.forEach(([a, c, dl], i) => {
    const k = C.pop(t, T_HAST + 0.05 + dl, 0.35, 2.0) * calm;
    if (k <= 0.01) return;
    const slide = 6 * E.smooth(seg(t, T_HAST + 0.4 + dl, T_HAST + 1.6 + dl));
    const [px, py] = at(a, c);
    const sz = (4.4 + i * 0.8) * k;
    ctx.save(); ctx.translate(px, py + slide);
    ctx.fillStyle = rgba('#DDF2FF', 0.92); ctx.beginPath(); ctx.moveTo(0, -sz * 1.7); ctx.quadraticCurveTo(sz, -sz * 0.2, sz * 0.9, sz * 0.35); ctx.arc(0, sz * 0.35, sz * 0.9, 0, Math.PI); ctx.quadraticCurveTo(-sz, -sz * 0.2, 0, -sz * 1.7); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.95)'; ctx.beginPath(); ctx.arc(-sz * 0.3, sz * 0.15, sz * 0.28, 0, TAU); ctx.fill();
    ctx.strokeStyle = rgba('#7FA8D0', 0.6); ctx.lineWidth = 1; ctx.stroke();
    ctx.restore();
  });
  // sıcaklık titreşimi (yalnız yatarken, ince dalgalı çizgiler)
  const sh = strong * (1 - E.smooth(seg(t, T_BIRDEN, T_BIRDEN + 0.4)));
  if (sh > 0.01) {
    ctx.save(); ctx.lineCap = 'round';
    for (let i = 0; i < 3; i++) {
      const ph = ((t - T_HAST) * 0.9 + i / 3) % 1;
      const x0 = fh[0] - 26 + i * 26, y0 = fh[1] - 30 - ph * 70;
      ctx.strokeStyle = rgba('#FFC8A0', 0.5 * Math.sin(Math.PI * ph) * sh); ctx.lineWidth = 3;
      ctx.beginPath();
      for (let k = 0; k <= 10; k++) { const yy = y0 - k * 4; const xx = x0 + Math.sin(k * 0.9 + t * 9 + i) * 4; k ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); }
      ctx.stroke();
    }
    ctx.restore();
  }
}

// ---------------------------------------------------------------- kamera
// açılış: baş solda (ekran x≈330), komodindeki kum saati sağda; döşeme büyük ölçüde kadraj dışında
const END_CAM = B.endCam();
function camera(ctx, t) {
  const slow = E.inOutSine(seg(t, 79.4, 81.6));
  let zoom = lerp(1.54, 1.58, slow), cx = lerp(546, 544, slow), cy = lerp(1166, 1164, slow);
  const g = E.inOutSine(seg(t, T_BIRDEN, T_BIRDEN + 0.9));
  zoom += 0.02 * g; cx += 4 * g;
  // doğrulurken onunla birlikte yükselir; 83.25'te s20'nin ilk kadrajına oturur
  const k = E.inOutSine(seg(t, RISE0 - 0.05, 83.25));
  zoom = lerp(zoom, END_CAM.zoom, k); cx = lerp(cx, END_CAM.cx, k); cy = lerp(cy, END_CAM.cy, k);
  const [bx, by] = R.breathe(t, 2, 19);
  R.camera(ctx, { zoom, cx: cx + bx, cy: cy + by });
}

module.exports = {
  draw(ctx, t) {
    ctx.save();
    camera(ctx, t);
    B.drawRoom(ctx, t, { mood: 0, lamp: 1, clockSpeed: 1, noClock: true });
    B.rug(ctx);
    B.slippers(ctx);
    const q = manState(t);
    const info = B.probe(q, { hip: B.LIE_HIP });
    // yatarken kollar yorganın altında; doğrulurken yakın kol dışarı çıkıp döşeğe dayanır
    B.bedMan(ctx, q, { mood: 0, hip: B.LIE_HIP, armOver: t >= ARM_OVER, armSplit: true, cover: coverAt(t), stripes: 'chest', stripeA: 1 - E.smooth(seg(t, RISE0, RISE0 + 0.3)) });
    fever(ctx, t, info);
    B.stand(ctx, 0);
    B.hourglass(ctx, t);
    ctx.restore();
  },
  sfx: [
    { t: 80.42, type: 'heartbeat', gain: 0.32 },
    { t: 81.14, type: 'heartbeat', gain: 0.24 },
    { t: 81.56, type: 'sand', gain: 0.22 },
    { t: 82.06, type: 'rustle', gain: 0.24 },
  ],
};
