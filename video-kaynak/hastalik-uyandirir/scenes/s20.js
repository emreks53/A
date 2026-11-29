// S20 — "Vücuduna ve cesedine der ki:" (83.30–85.70)
// Oda (gece), s19'un son kadrajıyla aynı: adam yatağın ortasında doğrulmuş oturuyor, önünde komodin ve kum saati. ("der ki" mecazdır: hastalığın konuşması
// ses dalgası/ışık olarak gösterilmez; gerçek karşılığı: bedenin zayıflığının ona kendini hatırlatması.)
// 83.86 "Vücuduna": zayıf ellerini bakışının altına kaldırıp bakar; elleri titrer, onları çevirip sırtlarına bakar.
// 84.48 "cesedine": bir elini göğsüne koyar, başı eğik, kaşları kalkık; ötekisi kucağına iner.
// 84.96 "der ki": derin bir nefes; düşünceli, sessiz bekleyiş (s21'in iç sesine hazırlık).
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const B = require('./_s19_bed');
const { seg, E, lerp, clamp, rgba, mix, TAU } = C;
const d = C.deg;

const T_VUC = 83.86, T_CES = 84.48, T_DER = 84.96;
// s19'un son karesiyle aynı: yatağın ortasında oturuyor, eller kucakta, bakışı kum saatinde
const START = Object.assign({}, B.SIT_END);
// ellerine bakış: eller göğsünün önünde, bakışının altında (avuçlar yukarı); başı ellerine eğik
const LOOK = Object.assign({}, B.SIT_END, { torso: d(9), neck: d(15), head: d(30), grip: 0.08, eye: 0.85, brow: 0.62, mouth: -0.15 });
// bir eli göğsünde, öteki kucakta
const CHEST = Object.assign({}, B.SIT_END, { armN: d(-13), elbowN: d(147), handN: d(-112), grip: 0, armF: d(-6), elbowF: d(58), handF: d(20), torso: d(10), neck: d(14), head: d(26), eye: 0.6, brow: 0.8, mouth: -0.3 });

function handOf(q) {
  const pr = B.probe(q, { hip: B.LIE_HIP });
  const ang = (w, tp) => Math.atan2(tp[1] - w[1], tp[0] - w[0]) / C.deg(1);
  return { n: [...pr.wrist, ang(pr.wrist, pr.tip)], f: [...pr.wristF, ang(pr.wristF, pr.tipF)] };
}
// Eller. Kalkış ve iniş eklem uzayında tanımlı (üst kol açısı ua, önkol açısı fa; dikeyden ileri +, derece): üst kol
// hep omuzdan aşağı sarkık kalır (ua ≥ −19°), dirsek gövdenin yanında, sırt çizgisinin içinde; eller önkolun dirsek
// çevresinde dönmesiyle göğsün önüne kalkar. Bu eklem yolundan her karede dünya bilek hedefi hesaplanır ve IK'ya verilir
// (IK aynı açıları geri bulur). Göğüs önündeki bekleyiş ve göğse gidiş dünya yolu (KN). El açıları ayrı izde (ekran
// derecesi; 0 = ileri, 90 = aşağı): sarkık parmaklar önkol kalktıkça yavaşça avuç yukarıya döner (kare başına ≤ ~13°).
// Eller hiçbir karede komodine (üst tabla x ≥ 768, y 1146–1164; çekmece x ≥ 784) ve kum saatine (x ≥ 810,
// y 1032–1150) değmez: önkol yataya geldiğinde el aşağı sarkık ve bilek x ≤ ~750'dedir.
const M = require('../engine/man');
const AL = M.L.upper * B.H, BL = M.L.fore * B.H;
const dn = (a) => [Math.sin(d(a)), Math.cos(d(a))];
function shoulderOf(q) {
  const p = B.fullPose(q), s = M.skeleton(p, B.H);
  return M.toWorld(s.armN.shoulder, { x: B.LIE_HIP[0], y: B.LIE_HIP[1] + 0.5 * B.H }, s, p);
}
function jointWrist(sh, ua, fa) {
  const u = dn(ua), f = dn(fa);
  return [sh[0] + u[0] * AL + f[0] * BL, sh[1] + u[1] * AL + f[1] * BL];
}
// yakın kol kalkışı [t, ua, fa] (başlangıç = START'taki kol: armN −12, elbowN 54)
const JN = [
  [83.70, -12, 42],
  [83.80, -15, 57],
  [83.89, -20, 74],      // bilek tablanın hizasından geçerken dirsek biraz geride (sırt çizgisinin ~8 px içinde)
  [84.00, -20, 94],      // önkol yatay: el aşağı sarkık, komodinin üst tablasının solunda
  [84.10, -17, 112],
  [84.22, -14, 125],     // göğsünün önünde, bakışının altında
];
// uzak kol [t, ua, fa]: kalkış (yakın elin gerisinde), bekleyiş, kucağa iniş (bitiş = CHEST'teki kol: armF −6, elbowF 58)
const JF = [
  [83.74, -6, 52],
  [83.86, -14, 62],
  [83.96, -20, 80],
  [84.04, -20, 96],
  [84.14, -18, 108],
  [84.27, -15, 116],
  [84.69, -15, 116],     // parmaklar aşağı dönene kadar bilek göğüs hizasında kalır
  [84.78, -17.5, 106],
  [84.87, -20, 92],      // dik iner: dirsek sırtın içinde (gövdenin arkasında gizli), el tablanın solunda
  [84.95, -20, 76],
  [85.04, -13, 62],
  [85.14, -6, 52],
];
const T_JN = JN[JN.length - 1][0];
// el açıları [t, derece]
const AN = [
  [83.70, 26], [83.82, 58], [83.92, 86], [84.00, 88], [84.07, 84], [84.15, 60], [84.25, 26], [84.35, -10],
  [84.45, -38],          // ellerini çevirip sırtlarına bakar
  [84.57, -12], [84.98, 0],   // (son değer: göğüs eli, aşağıda HC ile)
];
const AF = [
  [83.74, 18], [83.86, 48], [83.96, 86], [84.04, 90], [84.11, 84], [84.19, 60], [84.28, 26], [84.37, -8],
  [84.44, -16],
  [84.54, 10], [84.64, 48], [84.74, 86], [84.84, 94], [84.93, 96], [85.14, 0],   // (son değer: kucaktaki el, aşağıda HC ile)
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
const dirOf = (deg) => [Math.cos(d(deg)), Math.sin(d(deg))];

// gövde/baş (kollar IK'dan önce)
function bodyState(t) {
  let q = Object.assign({}, START);
  // önce bir an kum saatine bakmayı sürdürür, sonra ellerine (yüz, baş, gövde)
  const lift = E.inOutCubic(seg(t, T_VUC - 0.16, T_VUC + 0.4));
  if (lift > 0) q = B.mixPose(q, LOOK, lift);
  // "cesedine": göğsüne dokunur
  const ch = E.inOutCubic(seg(t, T_CES + 0.02, T_CES + 0.5));
  if (ch > 0) q = B.mixPose(q, CHEST, ch);
  // "der ki": derin nefes, başı biraz kalkar, düşünceli
  const th = E.inOutSine(seg(t, T_DER, T_DER + 0.6));
  q.head -= d(12) * th; q.eye = lerp(q.eye, 0.7, th); q.brow = lerp(q.brow, 0.55, th);
  const deep = Math.sin(Math.PI * seg(t, T_DER + 0.05, T_DER + 1.0));
  q.torso -= d(2.2) * deep; q.head -= d(1.5) * deep;
  const br = Math.sin(t * 2.4) * (1 - deep);
  q.torso += d(0.7) * br; q.head -= d(0.5) * br;
  q.up = 1;
  // ellerini çevirip sırtlarına bakarken başı hafifçe eğilir
  q.head += d(2) * Math.sin(Math.PI * seg(t, 84.14, 84.52));
  return q;
}
// göğüs önündeki bekleyiş ve göğse gidiş (dünya): ilk nokta kalkışın bitişi
const HC = handOf(CHEST);
const KN = [
  [T_JN, ...jointWrist(shoulderOf(bodyState(T_JN)), JN[JN.length - 1][1], JN[JN.length - 1][2])],
  [84.50, 0, 0],
  [84.98, ...HC.n.slice(0, 2)],
];
KN[1][1] = KN[0][1] + 2; KN[1][2] = KN[0][2] - 3;
AN[AN.length - 1][1] = HC.n[2]; AF[AF.length - 1][1] = HC.f[2];
// uzak el kucağa indikten sonra yerinde kalır (gövde nefes alırken kucakta kaymaz)
const T_JF = JF[JF.length - 1][0];
const LAP_F = jointWrist(shoulderOf(bodyState(T_JF)), JF[JF.length - 1][1], JF[JF.length - 1][2]);

function manState(t) {
  const q = bodyState(t);
  // zayıflıktan hafif titreme (avuçlar yukarıyken)
  const trem = E.smooth(seg(t, 84.0, 84.2)) * (1 - E.smooth(seg(t, T_CES, T_CES + 0.3)));
  const sh = shoulderOf(q);
  const pN = t < T_JN ? jointWrist(sh, hermite(JN, t, 1), hermite(JN, t, 2)) : [hermite(KN, t, 1), hermite(KN, t, 2)];
  const pF = t < T_JF ? jointWrist(sh, hermite(JF, t, 1), hermite(JF, t, 2)) : LAP_F;
  const aN = hermite(AN, t, 1) + 1.6 * Math.sin(t * 54) * trem;
  const aF = hermite(AF, t, 1) + 1.4 * Math.sin(t * 49 + 1) * trem;
  // IK ağırlığı: kalkıştan önce devreye girer (o anda hedef = başlangıç pozunun bileği, fark yok)
  const w = E.smooth(seg(t, 83.62, 83.72));
  B.armIK(q, pN, dirOf(aN), 'N', w);
  B.armIK(q, pF, dirOf(aF), 'F', w);
  return q;
}

// kamera: s19'un son kadrajından (kesme fark edilmesin) yavaşça devam eder
const END_CAM = B.endCam();
function camera(ctx, t) {
  const k = E.inOutSine(seg(t, 83.3, 85.95));
  const [bx, by] = R.breathe(t, 2, 19);
  R.camera(ctx, { zoom: END_CAM.zoom + 0.08 * k, cx: END_CAM.cx - 10 * k + bx, cy: END_CAM.cy + 6 * k + by });
}

module.exports = {
  _state: manState,   // inceleme (prob) içindir; çizimi etkilemez
  draw(ctx, t) {
    ctx.save();
    camera(ctx, t);
    B.drawRoom(ctx, t, { mood: 0, lamp: 1, clockSpeed: 1, noClock: true });
    B.rug(ctx);
    B.slippers(ctx);
    const q = manState(t);
    B.bedMan(ctx, q, { mood: 0, hip: B.LIE_HIP, armOver: true, cover: 0.12, stripes: 'none' });
    B.stand(ctx, 0);
    B.hourglass(ctx, t);
    ctx.restore();
  },
  sfx: [
    { t: 83.86, type: 'rustle', gain: 0.22 },
    { t: 84.2, type: 'rustle', gain: 0.12 },
    { t: 84.5, type: 'heartbeat', gain: 0.24 },
  ],
};
