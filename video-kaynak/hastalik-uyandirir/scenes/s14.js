// S14 — "burada ticaret ile ebedî daimî bir hayatın saadetine çalışmak için gelmiştir." (51.70–58.50)
// Mecaz maddileştirilmez: "ticaret" = ömrü iyiliklerle geçirmek. Pazar/sikke yok; gerçek iyilikler gösterilir.
// "burada" (52.08): yol kenarında taşa oturmuş yorgun yaşlı bir yolcu; adam eğilip yolcunun ağır çuvalını sırtına alır,
// yaşlı adam rahatlar, elini göğsüne koyup teşekkür eder; adam gülümseyip selam verir.
// "ebedî" (53.82): kamera yavaşça yukarı eğilir: yolun sonunda, yüksek dağın tepesinde uzak ebedî bahçe (kavram simgesi).
// "saadetine" (55.16): bahçe yumuşakça çiçeklenir, güvercinler döner (ışın patlaması yok).
// "çalışmak için gelmiştir" (56.34): adam yol kenarına diz çöküp yol boyunca elinde taşıdığı fidanı toprağa diker (sadaka-i câriye),
// kalkıp bahçeye doğru kararlı adımlarla yürümeyi sürdürür. İyiliklerden ışık akmaz.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s13_lib');
const Wd = require('./_s13_world');
const { seg, E, lerp, clamp, rgba, mix, shade, TAU, rng } = C;
const d = C.deg;
const { GATE, STALL } = Wd;

// ---------------- kamera ----------------
const T_TILT0 = 52.75, T_TILT1 = 54.5;
const CAM_STALL = { zoom: 1.42, cx: 620, cy: 2250 }, CAM_WIDE = { zoom: 1.0, cx: 540, cy: 962 }, CAM_WORK = { zoom: 1.66, cx: 370, cy: 902 };
function cam(t) {
  // eğilme: önce zoom korunarak yukarı kayar (tezgâh kadrajdan hızla çıkar), geri çekilme sonra gelir
  const x1 = seg(t, T_TILT0, T_TILT1), k1 = E.inOutSine(x1), kz = E.inOutSine(seg(x1, 0.3, 1));
  const k2 = E.inOutSine(seg(t, 54.95, 56.35));
  const drift = seg(t, 51.6, T_TILT0) * 0.04;
  let zoom = lerp(CAM_STALL.zoom + drift, CAM_WIDE.zoom, kz);
  let cx = lerp(CAM_STALL.cx, CAM_WIDE.cx, k1), cy = lerp(CAM_STALL.cy - drift * 300, CAM_WIDE.cy, k1);
  zoom = lerp(zoom, CAM_WORK.zoom, k2) + 0.04 * seg(t, 56.35, 58.9);
  // adamı izler; kapı (x≈566) hep kadrajda kalır
  cx = lerp(cx, CAM_WORK.cx, k2) + 230 * E.inOutSine(seg(t, 56.55, 58.9)) * k2;
  cy = lerp(cy, CAM_WORK.cy, k2);
  // yarı-yol: zoom 1'in altına inmesin (kenar payı 60 px). Yumuşak üst sınır: sert max, eğilmenin sonunda kamerayı ani durduruyor,
  // 55.1'de de ani kaldırıyordu (hız kırığı); bu biçim hep max'tan büyük-eşittir, kenar payı korunur.
  const ZF = 1.012, ZK = 0.02;
  return { zoom: (zoom + ZF + Math.sqrt((zoom - ZF) * (zoom - ZF) + ZK * ZK)) / 2, cx, cy };
}

// ---------------- bulutlar ----------------
function cloudSprite(key, s, seed) {
  return R.cached('s14:cloud' + key, s * 2.4, s * 1.3, (x) => R.cloud(x, s * 1.2, s * 0.85, s, seed, { lightAng: -2.0 }));
}

// ---------------- iyilik: yorgun yaşlı yolcunun yükünü sırtlanmak ----------------
const SM = { x: 374, y: STALL.ground, h: 520 };
const OM = { x: Wd.ROCK.x - 10, y: STALL.ground, h: 500, dir: -1, age: 1 };
const SACK0 = [SM.x + 0.33 * SM.h, STALL.ground];             // yerdeki çuvalın tabanı (dünya)
const SW = 0.15, SH = 0.21;                                    // çuval boyutu (h oranı)
const T_D = { bend0: 51.95, grab: 52.3, lift0: 52.4, lift1: 52.85, thank: 52.62, nod: 52.85, rise0: 52.92, rise1: 53.28, walk: 53.26 };
const SW_S = 0.28, OW_S = 0.2;             // adım uzunlukları (genç, yaşlı)
const FD = L.FLAT_DROP;
// sabit ayak izleriyle çömelme/doğrulma (ayaklar kaymaz): H = kalça yüksekliği (h=1)
function legsTo(p, H, aN, aF) {
  const hip = [0, -H];
  const n = L.legIK(hip, [aN, -FD]), f = L.legIK(hip, [aF, -FD]);
  return Object.assign(p, { py: H - 0.5, thighN: n.th, kneeN: n.kn, footN: -n.sa, thighF: f.th, kneeF: f.kn, footF: -f.sa });
}
// çuvalın merkezi (yerel, h=1) zamana göre: yerde → kaldırılır → sırtta (omuzda)
function sackLocal(t, p) {
  const ground = [(SACK0[0] - SM.x) / SM.h, -SH * 0.5];
  const k = E.inOutSine(seg(t, T_D.lift0, T_D.lift1));
  const s = M.skeleton(p, 1);
  const back = [s.sh[0] - 0.085, s.sh[1] + 0.07];
  const mid = [lerp(ground[0], back[0], 0.55) + 0.05, Math.min(ground[1], back[1]) - 0.12];
  // ikinci dereceden Bezier
  const a = [lerp(ground[0], mid[0], k), lerp(ground[1], mid[1], k)], b = [lerp(mid[0], back[0], k), lerp(mid[1], back[1], k)];
  return { c: [lerp(a[0], b[0], k), lerp(a[1], b[1], k)], k, rot: lerp(0, -0.5, k) };
}
function deedPose(t) { return t > T_D.walk ? walkCarry(t).p : deedPoseStatic(t); }
function deedPoseStatic(t) {
  const br = Math.sin(t * 2.3);
  let p = M.pose({ torso: d(3) + d(0.5) * br, neck: d(6), head: d(16), eye: 0.95, brow: 0.45, armN: d(6), elbowN: d(14), armF: d(-2), elbowF: d(12) });
  // eğilir (çömelir), çuvalı kavrar, doğrulup sırtına alır
  const bend = E.inOutSine(seg(t, T_D.bend0, T_D.grab)) * (1 - E.inOutSine(seg(t, T_D.lift0, T_D.lift1 - 0.05)));
  const H = lerp(0.5 - 0.004, 0.33, bend);
  legsTo(p, H, 0.6 * SW_S, -0.4 * SW_S);
  p.torso = lerp(p.torso, d(58), bend); p.head = lerp(p.head, d(20), bend); p.neck = lerp(p.neck, d(2), bend);
  const sk = sackLocal(t, p);
  const top = [sk.c[0] + Math.sin(sk.rot) * SH * 0.5, sk.c[1] - Math.cos(sk.rot) * SH * 0.5];
  const hold = E.inOutSine(seg(t, T_D.grab - 0.15, T_D.grab));
  if (hold > 0) {
    p = L.reach(p, [top[0] - 0.01, top[1] + 0.012], 'N', hold, d(150));
    p = L.reach(p, [top[0] + 0.03, top[1] + 0.02], 'F', hold, d(160));
    p.grip = 0.75 * hold;
  }
  // yük sırtta: hafif öne eğik taşıma duruşu
  const carry = E.inOutSine(seg(t, T_D.lift1 - 0.1, T_D.lift1 + 0.25));
  p.torso += d(6) * carry;
  // yaşlı adama bakar, gülümser, başıyla selam verir
  p.head -= d(10) * carry; p.mouth = 0.3 * E.inOutSine(seg(t, T_D.thank, T_D.thank + 0.3));
  p.head += d(8) * Math.sin(Math.PI * seg(t, T_D.nod, T_D.nod + 0.35));
  p.brow = lerp(p.brow, 0.1, carry);
  if (t > 52.03 && t < 52.1) p.eye = 0.1;
  return p;
}
// ---------------- yaşlı yolcu ----------------
// Baston hep SAĞ elindedir: yüzü soldayken bu uzak el (baston gövdenin arkasında, ayaklarının önünde yere dayalı; çuvala değmez),
// sağa döndükten sonra yakın el olur (ayna yok: dönüşte bastonlu el gövdenin solunda kalır, sonra öne geçer).
// Sol (yakın) eli dizinde durur, teşekkürde göğsüne gider, kalkarken dizine dayanır.
const OLD_LOOK = { shirt: '#9A6A44', pants: '#4E4038', age: 1 };     // toprak tonlu yelek/ceket: iki adam bir bakışta ayrılsın
const OT = { rise0: 52.95, rise1: 53.38, turn0: 53.38, turn1: 53.8 };
const LC = 0.5, CANE_GRIP = 0.035;          // baston boyu; tutan bileğin bastonun tepesinden (gövde boyunca) uzaklığı
const CANE_B = [0.34, 0];                   // oturuş/kalkışta bastonun yere dayandığı yer (yerel, yüzü sola)
const OLD_HIP_STAND = 0.17;                 // kalkınca kalça yerel x (yüzü sola)
const SIT_H = 0.264;
const OA_N = [0.235, -FD], OA_F = [0.19, -FD];   // oturuşta ayaklar yerde ve düz (uzak ayak biraz geride: ayakkabılar üst üste binmez)
function legsAt(p, hip, aN, aF, faN = 0, faF = 0) {
  const n = L.legIK(hip, aN), f = L.legIK(hip, aF);
  return Object.assign(p, { px: hip[0], py: -hip[1] - 0.5, thighN: n.th, kneeN: n.kn, footN: faN - n.sa, thighF: f.th, kneeF: f.kn, footF: faF - f.sa });
}
const OLD_SIT = legsAt(M.pose({ torso: d(20), spine: 0.7, neck: d(12), head: d(20), armN: d(22), elbowN: d(48), handN: d(10), armF: d(14), elbowF: d(44), eye: 0.45, brow: 0.7, mouth: -0.3 }), [0, -SIT_H], OA_N, OA_F);
const HANG = { armN: d(6), elbowN: d(18), handN: d(8) };
function caneAt(a) { const T = [CANE_B[0] - LC * Math.sin(a), -LC * Math.cos(a)]; return { T, B: CANE_B, w: [T[0] + CANE_GRIP * Math.sin(a), T[1] + CANE_GRIP * Math.cos(a)] }; }
// oturuş → teşekkür → kalkış (yüzü sola). Baston yere dayalı kalır; kalkarken tepesi elle birlikte hafifçe döner.
function oldBody(t) {
  const k = seg(t, OT.rise0, OT.rise1), ke = E.inOutSine(k);
  const br = Math.sin(t * 3.4);
  const p = Object.assign({}, OLD_SIT);
  const up = E.inOutSine(seg(t, T_D.lift0, T_D.lift0 + 0.3));
  p.torso = lerp(OLD_SIT.torso + d(2.2) * br * (1 - seg(t, 52.6, 53.0) * 0.6), d(10), up);
  p.head = lerp(p.head, d(-6), up); p.eye = lerp(p.eye, 0.95, up); p.brow = lerp(p.brow, 0.15, up); p.spine = lerp(0.7, 0.5, up);
  p.mouth = lerp(-0.3, 0.4, E.inOutSine(seg(t, T_D.thank, T_D.thank + 0.25)));
  p.head += d(9) * Math.sin(Math.PI * seg(t, T_D.nod, T_D.nod + 0.3));
  // kalkış: ayaklar yerinde, kalça öne ve yukarı; gövde ortada öne eğilir
  const hx = lerp(0, OLD_HIP_STAND, ke), H = lerp(SIT_H + 0.003 * br, 0.47, E.inOutSine(seg(k, 0.15, 1)));
  legsAt(p, [hx, -H], OA_N, OA_F);
  p.torso = lerp(p.torso, d(10), k) + d(30) * Math.sin(Math.PI * k);
  // uzak (sağ) el bastonun sapında
  const a = d(6) + d(5) * Math.sin(Math.PI * k) - d(2) * ke;
  const cn = caneAt(a);
  let q = L.reach(p, cn.w, 'F', 1, a + d(14));
  // yakın (sol) el: dizinde → teşekkürde göğsünde → kalkarken dizine dayanır → bırakıp yanına sarkar
  for (const kk in HANG) q[kk] = lerp(OLD_SIT[kk], HANG[kk], ke);
  const sk = M.skeleton(q, 1);
  q = L.reach(q, [sk.legN.knee[0] - 0.02, sk.legN.knee[1] - 0.05], 'N', 1 - E.inOutSine(seg(k, 0.55, 1)), d(95));
  const th = E.inOutSine(seg(t, T_D.thank, T_D.thank + 0.25)) * (1 - E.inOutSine(seg(t, OT.rise0 - 0.06, OT.rise0 + 0.16)));
  if (th > 0) { const s2 = M.skeleton(q, 1); q = L.reach(q, [s2.sh[0] + 0.07, s2.sh[1] + 0.08], 'N', th, d(200)); }
  q.grip = 0.45;
  return { p: q, x: OM.x, dir: -1, sx: 1, hipW: OM.x - q.px * OM.h, hdir: -1, hsx: 1, cane: { hand: 'F', T: cn.T, B: cn.B } };
}
// yürüyüş (sağa, genç adamla birlikte); u başta yavaş başlar
function oldWalkPose(dt) {
  const u = 0.95 * dt - 0.12 * (1 - Math.exp(-dt * 8));
  const D = 2 * OW_S * u;
  const r = L.evalWalker({ D, legs: L.steadyLegs(u, OW_S, 0), age: 1, legOpts: { lift: 0.035 } });
  r.pose.mouth = 0.3; r.pose.head += d(4);
  return { r, D };
}
// Ayakta, yerinde dönüş (sola → sağa, 0.42 sn): gövde kalça ekseni çevresinde yatayda daralır (önden görünüşe yaklaşır) ve en dar
// anında yön değiştirir; baş biraz önden gider ve daha az daralır, dönüşün ortasında göz kırpar. Sağ ayak dönme adımı atar,
// sol ayak yerinde döner; ağırlık hafifçe sağ ayağa geçer. Bastonlu sağ el gövdenin solunda kalır, sonra öne (yürüyüş yönüne) geçer.
const OLD_STAND = oldBody(OT.rise1);
const HIP_W0 = OM.x - OLD_HIP_STAND * OM.h;
const W0 = oldWalkPose(0).r;
const LEFT_X = HIP_W0 - (OA_N[0] - OLD_HIP_STAND) * OM.h, RIGHT_X0 = HIP_W0 - (OA_F[0] - OLD_HIP_STAND) * OM.h;
const HIP_WALK = LEFT_X - W0.legs[1].ankle[0] * OM.h;              // sol ayak (yürüyüşte uzak ayak) yerinden oynamaz
const RIGHT_X1 = HIP_WALK + W0.legs[0].ankle[0] * OM.h;
const smth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const bez = (a, m, b, u) => { const c = 2 * m - 0.5 * (a + b); return (1 - u) * (1 - u) * a + 2 * u * (1 - u) * c + u * u * b; };   // u=0.5'te m'den geçer
const TURN = (() => {
  const S = OLD_STAND.p, ss = M.skeleton(S, 1), sw = M.skeleton(W0.pose, 1);
  const A = [-(ss.armF.wrist[0] - OLD_HIP_STAND), ss.armF.wrist[1]];          // dönüş başı: bastonlu bilek (dünya yönünde, kalçaya göre)
  const Bw = [sw.armN.wrist[0], sw.armN.wrist[1]];                              // dönüş sonu: yürüyüşteki yakın bilek
  const T0 = [-(OLD_STAND.cane.T[0] - OLD_HIP_STAND), OLD_STAND.cane.T[1]], B0 = [-(OLD_STAND.cane.B[0] - OLD_HIP_STAND), OLD_STAND.cane.B[1]];
  const T1 = [Bw[0] + 0.005, Bw[1] - 0.03], B1 = [Bw[0] + 0.05, 0];
  return { S, A, Bw, hA0: d(4) + d(14), hA1: sw.armN.handA,
    o0: [T0[0] - A[0], T0[1] - A[1]], a0: Math.atan2(B0[0] - T0[0], B0[1] - T0[1]), L0: Math.hypot(B0[0] - T0[0], B0[1] - T0[1]),
    o1: [T1[0] - Bw[0], T1[1] - Bw[1]], a1: Math.atan2(B1[0] - T1[0], B1[1] - T1[1]), L1: Math.hypot(B1[0] - T1[0], B1[1] - T1[1]) };
})();
function oldTurn(t) {
  const k = seg(t, OT.turn0, OT.turn1), u = smth(k);
  const tb = Math.PI * E.inOutSine(k), th = Math.min(Math.PI, tb + d(40) * Math.sin(Math.PI * k));
  const post = tb >= Math.PI / 2, sg = post ? 1 : -1;        // yerel x = sg * (dünya x - kalça)
  const S = TURN.S, Wp = W0.pose;
  const hipW = lerp(HIP_W0, HIP_WALK, u);
  const H = lerp(0.5 + S.py, W0.hipH, u) - 0.012 * Math.sin(Math.PI * k);
  const p = M.pose({});
  // en dar anda dik duruş (baş tam kalçanın üstünde: yön değişirken yerinden oynamaz)
  const MID = { torso: 0, neck: d(1), head: 0, spine: 0.6 };
  for (const key of ['torso', 'neck', 'head', 'spine', 'mouth', 'brow']) p[key] = bez(S[key], key in MID ? MID[key] : lerp(S[key], Wp[key], 0.5), Wp[key], u);
  p.eye = lerp(lerp(S.eye, Wp.eye, u), 0.06, 1 - smth((Math.abs(th - Math.PI / 2) - d(28)) / d(30)));
  p.grip = lerp(0.45, Wp.grip ?? 0, u);
  // ayaklar
  const rk = smth(seg(k, 0.2, 0.9));
  const toL = (X) => sg * (X - hipW) / OM.h;
  const lk = smth(seg(k, 0.55, 1));                         // sol ayak: yürüyüşün ilk anındaki topuk kalkışına geçer
  const lft = [toL(LEFT_X), lerp(-FD, W0.legs[1].ankle[1], lk)], rgt = [toL(lerp(RIGHT_X0, RIGHT_X1, rk)), lerp(-FD, W0.legs[0].ankle[1], rk) - 0.035 * Math.sin(Math.PI * rk)];
  const faR = lerp(0, W0.legs[0].fa, smth(seg(k, 0.6, 1))), faL = lerp(0, W0.legs[1].fa, lk);
  if (post) legsAt(p, [0, -H], rgt, lft, faR, faL); else legsAt(p, [0, -H], lft, rgt, 0, 0);
  p.px = 0;
  // serbest (sol) kol: önce yakın, dönünce uzak; en dar anda gövdenin sağında
  const fr = post ? 'F' : 'N';
  p['arm' + fr] = sg * bez(-S.armN, d(10), Wp.armF, u);
  p['elbow' + fr] = bez(S.elbowN, d(2), Wp.elbowF, u);
  p['hand' + fr] = bez(S.handN, 0, Wp.handF, u);
  // bastonlu (sağ) kol: önce uzak, dönünce yakın; en dar anda gövdenin solunda
  const cw = post ? 'N' : 'F';
  const wr = [bez(TURN.A[0], -0.1, TURN.Bw[0], u), bez(TURN.A[1], -0.5, TURN.Bw[1], u)];
  let q = L.reach(p, [sg * wr[0], wr[1]], cw, 1, bez(TURN.hA0, 0, TURN.hA1, u));
  // uç: yürüyüş pozuna tam otursun
  q = M.lerpPose(q, Wp, smth(seg(k, 0.9, 1)));
  q.px = 0;
  // baston elde asılı: tepe bileğin hemen üstünde, açı ve boy uçlardaki duruşlara geçer; yere girmez
  const sk = M.skeleton(q, 1), wl = sk['arm' + cw].wrist, ww = [sg * wl[0], wl[1]];
  const o = [bez(TURN.o0[0], 0, TURN.o1[0], u), bez(TURN.o0[1], -CANE_GRIP, TURN.o1[1], u)];
  const ca = bez(TURN.a0, 0, TURN.a1, u), cl = bez(TURN.L0, LC, TURN.L1, u);
  const T = [ww[0] + o[0], ww[1] + o[1]];
  let B = [T[0] + cl * Math.sin(ca), T[1] + cl * Math.cos(ca)];
  if (B[1] > 0) B = [T[0] + Math.sign(ca || 1) * Math.sqrt(Math.max(0, cl * cl - T[1] * T[1])), 0];
  return { p: q, x: hipW, dir: sg, sx: lerp(0.45, 1, Math.abs(Math.cos(tb))), hipW, hdir: th >= Math.PI / 2 ? 1 : -1, hsx: lerp(0.72, 1, Math.abs(Math.cos(th))),
    cane: { hand: cw, T: [sg * T[0], T[1]], B: [sg * B[0], B[1]] } };
}
function oldWalk(t) {
  const { r, D } = oldWalkPose(t - OT.turn1);
  const p = r.pose, w = M.skeleton(p, 1).armN.wrist, x = HIP_WALK + D * OM.h;
  return { p, x, dir: 1, sx: 1, hipW: x, hdir: 1, hsx: 1, cane: { hand: 'N', T: [w[0] + 0.005, w[1] - 0.03], B: [w[0] + 0.05, 0] } };
}
function oldState(t) { return t < OT.turn0 ? oldBody(t) : t < OT.turn1 ? oldTurn(t) : oldWalk(t); }
// çizim: gövde ve baş ayrı çizilir (baş dönüşte kendi ekseninde daralıp gövdeden önce döner). Astar kenarı motorla aynı.
const OLD_BODY_PARTS = ['armF', 'legF', 'legN', 'torso', 'armN'];
function torsoPtsOf(s, h, p) {
  const up = s.td, fw = [Math.cos(p.torso), Math.sin(p.torso)], hunch = p.spine;
  const at = (k, f) => [s.hip[0] + up[0] * k * M.L.torso * h + fw[0] * f * h, s.hip[1] + up[1] * k * M.L.torso * h + fw[1] * f * h];
  return P.smoothPts([at(-0.2, -0.055), at(0.15, -0.062), at(0.55, -0.068 - hunch * 0.02), at(0.86, -0.06 - hunch * 0.035), at(1.02, -0.035 - hunch * 0.02),
    at(1.06, 0.0), at(1.0, 0.035), at(0.82, 0.066), at(0.6, 0.064), at(0.35, 0.056), at(0.05, 0.062), at(-0.2, 0.058)], true, 6);
}
function manRimFull(ctx, p, o) {
  const h = o.h, s = M.skeleton(p, h), cap = M.capsule;
  const sil = [cap(s.armF.shoulder, s.armF.elbow, 0.062 * h, 0.05 * h), cap(s.armF.elbow, s.armF.wrist, 0.05 * h, 0.042 * h),
    cap(s.legF.hip, s.legF.knee, 0.085 * h, 0.06 * h), cap(s.legF.knee, s.legF.ankle, 0.06 * h, 0.045 * h),
    cap(s.legN.hip, s.legN.knee, 0.085 * h, 0.06 * h), cap(s.legN.knee, s.legN.ankle, 0.06 * h, 0.045 * h), torsoPtsOf(s, h, p),
    cap(s.armN.shoulder, s.armN.elbow, 0.062 * h, 0.05 * h), cap(s.armN.elbow, s.armN.wrist, 0.05 * h, 0.042 * h)];
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(o.dir, 1);
  ctx.strokeStyle = P.UNDERPAINT; ctx.lineWidth = Math.max(1.4, h * 0.0052); ctx.lineJoin = 'round';
  ctx.setLineDash([h * 0.04, h * 0.15, h * 0.02, h * 0.2, h * 0.06, h * 0.12]);
  ctx.translate(h * 0.003, h * 0.002);
  for (const q of sil) ctx.stroke(P.pathOf(q));
  ctx.restore();
}
function caneShape(ctx, T, B, h, la) {
  M.partShade(ctx, M.capsule([T[0] * h, T[1] * h], [B[0] * h, B[1] * h], 0.016 * h, 0.014 * h, 4), '#7A4A2A', '#4E2C18', '#A8703F', la, 0.4);
}
function drawOld(ctx, st) {
  const h = OM.h, y = OM.y, la = st.dir > 0 ? -2.3 : Math.PI + 2.3;
  ctx.save();
  if (st.sx !== 1) { ctx.translate(st.hipW, 0); ctx.scale(st.sx, 1); ctx.translate(-st.hipW, 0); }
  const o = Object.assign({ x: st.x, y, h, dir: st.dir, light: -2.3 }, OLD_LOOK);
  manRimFull(ctx, st.p, o);
  // uzak eldeki baston gövdenin ve bacakların arkasında; uzak el onu üstten kavrar
  if (st.cane.hand === 'F') o.behind = (c2, s, hh) => caneShape(c2, st.cane.T, st.cane.B, hh, la);
  const s = M.drawMan(ctx, st.p, Object.assign(o, { parts: OLD_BODY_PARTS }));
  if (st.cane.hand === 'N') {
    // yakın elde: motorun bastonuyla aynı çizim (baston üstte, tutan el yeniden en üstte)
    ctx.save(); ctx.translate(st.x, y); ctx.scale(st.dir, 1);
    caneShape(ctx, st.cane.T, st.cane.B, h, la);
    M.partShade(ctx, M.handPts(s.armN.wrist, s.armN.tip, h, 0.8, true), M.LOOK.skin, M.LOOK.skinDark, M.LOOK.skinLight, la, 0.25);
    ctx.restore();
  }
  const hc = st.hipW + st.sx * (st.x + st.dir * s.headC[0] - st.hipW);
  ctx.restore();
  ctx.save();
  if (st.hsx !== 1) { ctx.translate(hc, 0); ctx.scale(st.hsx, 1); ctx.translate(-hc, 0); }
  M.drawMan(ctx, st.p, Object.assign({ x: hc - st.hdir * s.headC[0], y, h, dir: st.hdir, light: -2.3, parts: ['head'] }, OLD_LOOK));
  ctx.restore();
}
// yük sırtta yürüyüş (adım başlangıcı duruşun ayak izleriyle aynı yerde: ayak kaymaz)
function walkCarry(t) {
  const dt = Math.max(0, t - T_D.walk);
  const u = 1.05 * dt - 0.13 * (1 - Math.exp(-dt * 8));
  const D = 2 * SW_S * u;
  const r = L.evalWalker({ D, legs: L.steadyLegs(u, SW_S, 0), lean: d(7), legOpts: { lift: 0.045 }, armAmp: d(10) });
  const stand = deedPoseStatic(T_D.walk);
  let p = M.lerpPose(stand, r.pose, E.inOutSine(seg(t, T_D.walk, T_D.walk + 0.22)));
  const sk = sackLocal(t, p);
  const top = [sk.c[0] + Math.sin(sk.rot) * SH * 0.5, sk.c[1] - Math.cos(sk.rot) * SH * 0.5];
  p = L.reach(p, [top[0] - 0.01, top[1] + 0.012], 'N', 1, d(150));
  p = L.reach(p, [top[0] + 0.03, top[1] + 0.02], 'F', 1, d(160));
  p.grip = 0.75; p.mouth = 0.3; p.head = d(6);
  return { p, x: SM.x + D * SM.h };
}
function drawSack(ctx, c, rot, h) {
  ctx.save(); ctx.translate(c[0], c[1]); ctx.rotate(rot);
  const w = SW * h, hh = SH * h;
  const pts = P.smoothPts([[-w * 0.42, hh * 0.5], [-w * 0.52, 0], [-w * 0.36, -hh * 0.36], [-w * 0.12, -hh * 0.46], [0, -hh * 0.56], [w * 0.12, -hh * 0.46], [w * 0.38, -hh * 0.34], [w * 0.52, 0.02 * hh], [w * 0.44, hh * 0.5]], true, 6);
  P.toneShape(ctx, pts, { base: '#B5813F', dark: '#7A4E2A', light: '#E0B070', seed: 1601, rimW: Math.max(1.5, h * 0.004), shadowW: 0.2, texture: 0.4, dabs: 3, highlights: 1 });
  ctx.strokeStyle = '#6B3E26'; ctx.lineWidth = Math.max(1.5, h * 0.008); ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-w * 0.14, -hh * 0.4); ctx.lineTo(w * 0.14, -hh * 0.38); ctx.stroke();
  ctx.restore();
}
function drawDeed(ctx, t) {
  // yaşlı yolcu: taşta oturur → teşekkür eder → bastonunu alıp kalkar → birlikte yürürler
  drawOld(ctx, oldState(t));
  const p = deedPose(t);
  const mx = t > T_D.walk ? walkCarry(t).x : SM.x;
  const sk = sackLocal(t, p);
  const onBack = sk.c[0] < M.skeleton(p, 1).hip[0] - 0.02;
  const sackCb = (ctx2, s, h) => drawSack(ctx2, [sk.c[0] * h, sk.c[1] * h], sk.rot, h);
  const bag = bagCallbacks(SM.h, 0, t, 1480);      // heybenin ağzı kapalı: fidan dışarı taşmaz (yolda elinde taşıdığı fidanla çelişmesin)
  const o = { x: mx, y: SM.y, h: SM.h, light: -2.3,
    behind: (c2, s, h) => { bag.behind(c2, s, h); if (onBack) sackCb(c2, s, h); },
    mid: (c2, s, h) => { bag.mid(c2, s, h); if (!onBack && sk.k > 0) sackCb(c2, s, h); } };
  if (sk.k <= 0) drawSack(ctx, [SACK0[0], SACK0[1] - SH * 0.5 * SM.h], 0, SM.h);
  ctx.save(); ctx.fillStyle = rgba('#1E3A2A', 0.25); ctx.beginPath(); ctx.ellipse(mx + 10, SM.y + 4, 0.2 * SM.h, 0.03 * SM.h, 0, 0, TAU); ctx.fill(); ctx.restore();
  M.drawMan(ctx, p, o);
  // kaldırırken toprakta küçük toz
  const dk = seg(t, T_D.lift0 - 0.02, T_D.lift0 + 0.4);
  if (dk > 0 && dk < 1) { const r = rng(1602); for (let i = 0; i < 9; i++) { const a = r.range(Math.PI * 1.05, Math.PI * 1.95); const rr = 20 + 70 * E.outCubic(dk) * r.range(0.6, 1); ctx.fillStyle = rgba('#D8B48A', 0.5 * (1 - dk)); ctx.beginPath(); ctx.arc(SACK0[0] + Math.cos(a) * rr, SACK0[1] - 4 + Math.sin(a) * rr * 0.35, r.range(4, 9), 0, TAU); ctx.fill(); } }
}

// heybe: sırtta, kalçada; fidanlar ağzından çıkar. n = içindeki fidan sayısı (kesirli = biri yeni giriyor)
function bagCallbacks(h, n, t, seedBase) {
  const bag = (s) => { const c = [lerp(s.sh[0], s.hip[0], 0.62) - 0.092 * h, lerp(s.sh[1], s.hip[1], 0.62) + 0.01 * h]; return c; };
  return {
    behind: (ctx, s) => {
      const c = bag(s);
      // fidanlar (heybenin arkasından yukarı)
      for (let i = 0; i < Math.ceil(n - 1e-6); i++) {
        const g = clamp(n - i);
        L.sapling(ctx, c[0] - 0.02 * h + i * 0.032 * h, c[1] - 0.05 * h, 0.13 * h, E.outBack(g, 1.6), t, seedBase + i, { real: true, leaves: 3, lean: -0.15 + i * 0.12 });
      }
      const bw = 0.11 * h, bh = 0.125 * h;
      const pts = P.smoothPts([[c[0] - bw * 0.5, c[1] - bh * 0.42], [c[0] + bw * 0.42, c[1] - bh * 0.46], [c[0] + bw * 0.52, c[1] + bh * 0.2], [c[0] + bw * 0.36, c[1] + bh * 0.5], [c[0] - bw * 0.38, c[1] + bh * 0.5], [c[0] - bw * 0.56, c[1] + bh * 0.18]], true, 6);
      P.toneShape(ctx, pts, { base: '#3F6FA8', dark: '#28427A', light: '#6E9ED0', seed: 1470, rimW: Math.max(1.5, h * 0.004), shadowW: 0.2, texture: 0.35, dabs: 2, highlights: 1 });
      // kapak ve kilim şeridi
      const flap = [[c[0] - bw * 0.52, c[1] - bh * 0.44], [c[0] + bw * 0.44, c[1] - bh * 0.48], [c[0] + bw * 0.4, c[1] - bh * 0.02], [c[0] - bw * 0.48, c[1] + bh * 0.02]];
      P.toneShape(ctx, flap, { base: '#B8342E', dark: '#7A1E2A', light: '#D85A44', seed: 1471, rim: false, shadowW: 0.2, texture: 0.3, dabs: 0, highlights: 0 });
      ctx.strokeStyle = rgba('#F2D08A', 0.9); ctx.lineWidth = Math.max(1, h * 0.006);
      ctx.beginPath(); ctx.moveTo(c[0] - bw * 0.46, c[1] - bh * 0.12); ctx.lineTo(c[0] + bw * 0.4, c[1] - bh * 0.15); ctx.stroke();
    },
    mid: (ctx, s) => {
      const c = bag(s), a = [s.sh[0] + 0.012 * h, s.sh[1] - 0.012 * h], b = [c[0] + 0.03 * h, c[1] - 0.06 * h];
      ctx.strokeStyle = '#6B3E26'; ctx.lineWidth = Math.max(1.5, 0.012 * h); ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.quadraticCurveTo(lerp(a[0], b[0], 0.5) + 0.05 * h, lerp(a[1], b[1], 0.5) + 0.02 * h, b[0], b[1]); ctx.stroke();
    },
  };
}
function bagWorld(p, o) { const s = M.skeleton(p, o.h); const c = [lerp(s.sh[0], s.hip[0], 0.62) - 0.092 * o.h, lerp(s.sh[1], s.hip[1], 0.62) - 0.04 * o.h]; return M.toWorld(c, o, s, p); }

// ---------------- adam (yolda, uzak plan): yürür ve fidan diker ----------------
const WM = { y: 1340, h: 345, S: 0.32 };
const D0 = 0.731;
// faz: [t0, t1, u0, u1, kolaylık]
// ilk evre: yolun dirseğinden (kadraj dışından, solda) sabit adımla yürüyerek gelirler — kamera geri çekilirken kadraja girerler;
// sonra yavaşlayıp fidan dikilecek yerde dururlar. (u < RU_B iken sabit hız: t ne kadar erken olursa o kadar soldadırlar.)
const RV = 0.8, RT_B = 55.42, RU_B = -0.2, RT_S = 56.12;      // hız (u/sn), yavaşlamanın başı, durma anı (u = 0.08)
const SEGS = [[RT_B, RT_S, RU_B, 0.08, 'out'], [56.12, 56.75, 0.08, 0.08, 'hold'], [56.75, 59.3, 0.08, 2.7, 'in']];
// dikiş: fidan yol boyunca yakın elindedir (sapı avucunda, kökü avucun altında, gövdenin önünde dik); durunca çömelir (t0),
// kökü toprağa bastırır (rel, "çalışmak" 56.34), elini açıp bırakır, doğrulur (t1). Fidan bir yerden belirmez/kaybolmaz.
const PLANTS = [{ t0: 56.12, rel: 56.36, pop: 56.38, t1: 56.75 }];
const PLANT_PT = [412.17, 1295.15];                 // dikildiği yer: yolun ötesindeki çimenli kenar (önceki kurgudaki yerinde)
const SAP_S = 0.24, SAP_GD = 0.11, SAP_GH = 0.045;  // fidan boyu; avuçtan köke uzaklık; avucun bilekten uzaklığı (h oranı)
const CARRY_G = [0.205, -0.55];                     // taşırken avucun yeri (yerel, kemer hizası, gövdenin önü)
function phaseU(t) {
  if (t <= SEGS[0][0]) return RU_B - RV * (RT_B - t);
  for (const [a, b, u0, u1, k] of SEGS) {
    if (t > b) continue;
    const x = (t - a) / (b - a);
    if (k === 'out') return u0 + RV * (b - a) * (x - x * x / 2);     // sabit hızdan yumuşakça durur (u1 = u0 + RV*(b-a)/2)
    const e = k === 'io' ? E.inOutSine(x) : k === 'in' ? (x < 0.35 ? (x * x) / (2 * 0.35) / (1 - 0.35 / 2) : (x - 0.35 / 2) / (1 - 0.35 / 2)) : 0;
    return lerp(u0, u1, e);
  }
  return SEGS[SEGS.length - 1][3];
}
function bendK(t) { let b = 0; for (const pl of PLANTS) b = Math.max(b, E.inOutSine(seg(t, pl.t0 - 0.02, pl.rel - 0.02)) * (1 - E.inOutSine(seg(t, pl.t1 - 0.24, pl.t1 + 0.02)))); return b; }
function walkerState(t) {
  const u = phaseU(t);
  const D = D0 + 2 * WM.S * u;
  const legs = L.steadyLegs(u, WM.S, D0);
  const b = bendK(t);
  const moving = clamp((phaseU(t + 0.02) - phaseU(t - 0.02)) / 0.04 / RV);   // öne eğilme hızla birlikte yumuşakça değişir
  const r = L.evalWalker({ D, legs, lean: d(4) * moving, legOpts: { lift: 0.05 }, hipDrop: 0.22 * b, armAmp: d(22) * (1 - b) });
  let p = r.pose;
  if (b > 0) p = Object.assign({}, p, { torso: lerp(p.torso, d(66), b), neck: lerp(p.neck, d(4), b), head: lerp(p.head, d(16), b), armF: lerp(p.armF, d(24), b), elbowF: lerp(p.elbowF, d(30), b) });
  // yakın el fidanı taşır (adımla hafifçe sallanır); çömelirken avuç gövdeyle birlikte düz bir yolla dikim yerine iner
  // (avuç aşağı döner), kök toprağa değince elini açıp bırakır; doğrulurken kol serbest salınıma döner
  const pl = PLANTS[0], ph = TAU * legs[0].loc;
  const cG = [CARRY_G[0] + 0.012 * Math.sin(ph), CARRY_G[1] + 0.006 * Math.cos(2 * ph)];
  const pG = [(PLANT_PT[0] - D * WM.h) / WM.h, (PLANT_PT[1] - WM.y) / WM.h - SAP_GD];
  const kG = t < pl.rel ? b : 1, wG = t < pl.rel ? 1 : b;
  const G = [lerp(cG[0], pG[0], kG), lerp(cG[1], pG[1], kG) - 0.03 * Math.sin(Math.PI * kG)], hA = lerp(d(90), d(10), kG);
  if (wG > 0) p = L.reach(p, [G[0] - SAP_GH * Math.sin(hA), G[1] - SAP_GH * Math.cos(hA)], 'N', wG, hA);
  p.grip = 0.7 * (1 - E.inOutSine(seg(t, pl.rel, pl.rel + 0.3)));
  // bahçeye bakış (yürürken başını kaldırır)
  const up = E.inOutSine(seg(t, 55.3, 55.8)) * (1 - E.inOutSine(seg(t, 56.1, 56.35)));
  p.head -= d(16) * up; p.neck -= d(6) * up;
  return { p, x: D * WM.h, b };
}
// yaşlı yolcu yolda da yanında yürür (biraz geride). Yürürken mesafe adamınkini birebir izler (eski eşleme: oMap). Adam
// yavaşlayınca o da kendi eğrisiyle yavaşlar; son adımı kısa bir toparlanma adımıdır: yakın ayağı uzak ayağının hemen önüne
// basar, iki ayak da yere düz basar, ağırlık ortaya oturur (tek ayak havada donmaz). Dururken hafifçe nefes alır (bastonlu el
// yerinde kalır). Adam yürümeye başlayınca bu duruştan kısa bir ilk adımla (yakın ayak) çıkar ve sabit adımlara bağlanır.
// Kalça ve ayak izleri aynı v fazından gelir (kalça = 2*OS*v): ayaklar kaymaz.
const OH = WM.h * 0.96, OS = 0.24, OFF = -0.42;
const oMap = (t) => (D0 + 2 * WM.S * phaseU(t) + OFF) * WM.h / OH / (2 * OS);
const OV = (() => {
  const tA = RT_B, vA = oMap(tA), sp = RV * 2 * WM.S * WM.h / OH / (2 * OS);   // yavaşlama başı; o andaki faz hızı (sabit)
  const fF = 2 * OS * 0.8, nC = fF + 0.05;                 // uzak ayağın durduğu iz (steadyLegs, k=1); yakın ayağın toparlanma izi
  const vS = ((fF + nC) / 2 - 0.008) / (2 * OS);           // duruşta kalça: iki ayağın ortasının biraz gerisi (baston önde)
  const tS = tA + 2 * (vS - vA) / sp;                      // sabit yavaşlamayla durma anı
  return { tA, vA, sp, fF, nC, vS, tS, tR: SEGS[2][0], vTO: 0.6, vL: vS - 0.042, vRT: vS + 0.02 };
})();
function oldV(t) {
  if (t <= OV.tA) return oMap(t);
  if (t < OV.tS) { const x = (t - OV.tA) / (OV.tS - OV.tA); return OV.vA + (OV.vS - OV.vA) * (1 - (1 - x) * (1 - x)); }
  if (t < OV.tR) return OV.vS;
  return OV.vS + oMap(t) - oMap(OV.tR);
}
// bacak başına ayar alabilen evalWalker (L.evalWalker'ın aynısı; legs[i].o o bacağın legOpts'una eklenir)
const LLEN = M.L.thigh + M.L.shin;
function walkerL(spec) {
  const age = spec.age ?? 0;
  const tg = spec.legs.map((g) => L.legTarget(g.loc, g.fpA, g.fpB, Object.assign({}, spec.legOpts || {}, g.o || {})));
  const cap = L.FLAT_DROP + LLEN * (spec.ext ?? lerp(0.988, 0.962, age));
  const feas = tg.map((g) => { const dx = g.ankle[0] - spec.D, ll = LLEN * (g.stance ? 0.997 : 0.985); return -g.ankle[1] + Math.sqrt(Math.max(1e-6, ll * ll - dx * dx)); });
  const H = L.smin(L.smin(feas[0], feas[1], 0.006), cap, 0.008) - (spec.hipDrop ?? 0);
  const lg = tg.map((g) => { const ik = L.legIK([0, -H], [g.ankle[0] - spec.D, g.ankle[1]]); return { th: ik.th, kn: ik.kn, ft: g.fa - ik.sa }; });
  const armAmp = spec.armAmp ?? d(20) * (1 - 0.6 * age);
  const sw = Math.cos(TAU * ((spec.armU ?? spec.legs[0].loc) - 0.04)), aN = -armAmp * sw, aF = armAmp * sw;
  return M.pose({ px: 0, py: H - 0.5, thighN: lg[0].th, kneeN: lg[0].kn, footN: lg[0].ft, thighF: lg[1].th, kneeF: lg[1].kn, footF: lg[1].ft,
    armN: aN + d(1), armF: aF + d(1), elbowN: d(12 + 12 * age) + Math.max(0, aN) * 0.8, elbowF: d(12 + 12 * age) + Math.max(0, aF) * 0.8,
    torso: d(4) + age * d(15), spine: age, neck: d(4) + age * d(10), head: -age * d(9) });
}
// yakın bacak: sabit adım → kısa toparlanma adımı (nC'ye, yumuşak iniş) → duruş → kalkışta kısa ilk adım (nC → sabit iz) → sabit adım
function oldLegs(v, post) {
  const lg = L.steadyLegs(v, OS, 0), { vTO, vL, vS, vRT, nC } = OV, soft = { heelStrike: d(7) }, lift0 = { heelRise: 0.35 };
  if (!post && v >= vTO) {
    if (v < vL) lg[0] = { loc: 0.6 + 0.4 * (v - vTO) / (vL - vTO), fpA: 2 * OS * 0.3, fpB: nC, o: soft };
    else { const q = clamp((v - vL) / (vS - vL)); lg[0] = { loc: 0.25 * q * q, fpA: nC, fpB: nC, o: soft }; }
  } else if (post && v < 1) {
    if (v < vRT) lg[0] = { loc: 0.372 + 0.228 * clamp((v - vS) / (vRT - vS)), fpA: nC, fpB: 2 * OS * 1.3, o: lift0 };
    else lg[0] = { loc: 0.6 + 0.4 * (v - vRT) / (1 - vRT), fpA: nC, fpB: 2 * OS * 1.3, o: lift0 };
  }
  return lg;
}
function oldRoadPose(t, breath) {
  const post = t >= OV.tR, v = oldV(t);
  const hold = breath ? Math.pow(Math.sin(Math.PI * seg(t, OV.tS, OV.tR)), 2) : 0;   // duruşta tek, sakin bir nefes
  const spec = { D: 2 * OS * v, legs: oldLegs(v, post), armU: v, age: 1, legOpts: { lift: 0.035 } };
  let p = walkerL(spec);
  if (hold > 0) {
    // nefes: kalça ve gövde hafifçe kalkıp doğrulur; bastonlu el yerinde kalır (baston kaymaz, boyu değişmez)
    const A = M.skeleton(p, 1).armN, w0 = A.wrist, ha = A.handA;
    p = walkerL(Object.assign(spec, { hipDrop: -0.003 * hold }));
    p.torso -= d(1.2) * hold; p.head -= d(1.5) * hold;
    p = L.reach(p, w0, 'N', 1, ha);
  }
  return { p, x: 2 * OS * v * OH };
}
function oldRoad(t) {
  const { p, x } = oldRoadPose(t, true);
  // fidan dikilirken durup ona bakar, gülümser
  const w = E.inOutSine(seg(t, 56.15, 56.4)) * (1 - E.inOutSine(seg(t, 56.7, 56.95)));
  p.head += d(4) + d(12) * w; p.neck += d(5) * w; p.mouth = 0.3 + 0.1 * w;
  return { p, x };
}
// avucun dünya konumu (fidanın sapını tuttuğu yer)
function gripAt(st) { const s0 = M.skeleton(st.p, WM.h), A = s0.armN; return M.toWorld([A.wrist[0] + Math.sin(A.handA) * SAP_GH * WM.h, A.wrist[1] + Math.cos(A.handA) * SAP_GH * WM.h], { x: st.x, y: WM.y, h: WM.h }, s0, st.p); }
function plantPos() { return PLANT_PT; }

// ---------------- bahçe: kapı, çiçekler, güvercinler ----------------
const BLOOMS = (() => { const r = rng(1520), out = []; for (let i = 0; i < 22; i++) { const sx = r.chance(0.5) ? -1 : 1; out.push({ x: GATE.x + sx * r.range(75, 165), y: GATE.y - r.range(8, 52), t0: 55.15 + r.range(0, 0.7), c: r.pick(['#FFFFFF', '#FBD3E4', '#FFE16A', '#F6A9C8', '#E86A8E']), s: r.range(3.5, 6) }); } return out; })();
// sıradan kuşlar: gökte soldan sağa geçer (kapının çevresinde dönmez)
const BIRDS = (() => { const r = rng(1530), out = []; for (let i = 0; i < 4; i++) out.push({ x0: -120 - i * 70 + r.range(-30, 30), y: GATE.y - r.range(170, 290), sp: r.range(110, 140), fl: r.range(10, 13), s: r.range(9, 12), ph: r.range(0, TAU) }); return out; })();
function bird(ctx, x, y, s, flap) {
  const w = Math.sin(flap);
  ctx.strokeStyle = '#3E3F62'; ctx.lineWidth = Math.max(2, s * 0.28); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(x - s, y - s * 0.55 * w); ctx.quadraticCurveTo(x - s * 0.45, y - s * 0.2 - s * 0.3 * w, x, y); ctx.quadraticCurveTo(x + s * 0.45, y - s * 0.2 - s * 0.3 * w, x + s, y - s * 0.55 * w); ctx.stroke();
}
function drawGarden(ctx, t) {
  Wd.gateGarden(ctx, GATE.x, GATE.y, GATE.s);
  // "saadetine": bahçede çiçekler yumuşakça açılır (parıltı yok)
  for (const b of BLOOMS) {
    const k = E.outBack(seg(t, b.t0, b.t0 + 0.7), 1.1); if (k <= 0) continue;
    ctx.fillStyle = b.c; ctx.beginPath(); ctx.arc(b.x, b.y, b.s * k, 0, TAU); ctx.fill();
  }
  for (const q of BIRDS) { const x = q.x0 + (t - 54.6) * q.sp; if (x < -60 || x > 1140) continue; bird(ctx, x, q.y + Math.sin(t * 1.3 + q.ph) * 6, q.s, t * q.fl + q.ph); }
}

// ---------------- "sonsuz" anlamı okunurken: altındaki parlak çayır ve yol yumuşakça gölgelenir ----------------
// Geçen bir bulutun gölgesi: DÜNYAYA ait (yerde), yumuşak kenarlı, düzensiz, hafif soğuk ve az doygun bir koyuluk. Kamera
// eğilirken zeminle birlikte kayar (ekrana yapışık bant değil); eğilme yavaşlarken yazının altına oturur ve anlam görünür
// kaldıkça (geri çekilme ve yaklaşma boyunca) yazının altında kalacak kadar boyludur. Anlamla birlikte belirip söner, rüzgârla
// çok yavaş sağa kayar. Yalnız zemine düşer (figürlerden önce çizilir). Yazı çizilmez (anlamı motor yazar).
let _gS = null;
function glossShadeK(t) {
  if (_gS === null) { try { _gS = require('../engine/gloss').GL.find((g) => g.text === 'sonsuz') || false; } catch (e) { _gS = false; } }
  if (!_gS) return 0;
  const end = _gS.cut != null ? _gS.cut : _gS.off + (_gS.fout || 0.4);
  return E.inOutSine(seg(t, _gS.on - 0.15, _gS.on + 0.3)) * (1 - E.inOutSine(seg(t, end - 0.35, end + 0.1)));
}
const SHADE_C = [560, 1480];        // gölgenin dünyadaki merkezi (yerleşik geniş kadrajda yazı bandının altı: y≈1414–1493)
const SHADE_BLOBS = [[0, 0, 540, 220, 1], [-340, 50, 300, 160, 0.6], [350, -30, 290, 150, 0.55], [60, 150, 330, 110, 0.45]];   // [dx, dy, rx, ry, ağırlık] (dünya)
function drawGlossShade(ctx, t) {
  const a = glossShadeK(t); if (a <= 0.002) return;
  ctx.save();
  const drift = (t - 54.6) * 8;
  const pass = (op, col, amt) => {
    ctx.globalCompositeOperation = op;
    for (const [dx, dy, rx, ry, w] of SHADE_BLOBS) {
      ctx.save(); ctx.translate(SHADE_C[0] + dx + drift, SHADE_C[1] + dy); ctx.scale(rx / ry, 1);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, ry), k = amt * w * a;
      g.addColorStop(0, rgba(col, k)); g.addColorStop(0.5, rgba(col, k * 0.82)); g.addColorStop(0.8, rgba(col, k * 0.3)); g.addColorStop(1, rgba(col, 0));
      ctx.fillStyle = g; ctx.fillRect(-ry, -ry, 2 * ry, 2 * ry);
      ctx.restore();
    }
  };
  pass('saturation', '#808080', 0.26);     // biraz soldur
  pass('multiply', '#9AAFB4', 0.62);       // biraz koyulaştır (serin gölge)
  ctx.restore();
}

module.exports = {
  _walker: walkerState, _WM: WM,
  draw(ctx, t, lt) {
    const c = cam(t);
    const [bx, by] = R.breathe(t, 3, 14);
    R.camera(ctx, { zoom: c.zoom, cx: c.cx + bx, cy: c.cy + by });
    ctx.drawImage(Wd.worldCanvas(), -Wd.OX, -Wd.OY);
    ctx.drawImage(cloudSprite('a', 150, 1501), 60 + t * 7 - 400, 170);
    ctx.drawImage(cloudSprite('b', 110, 1502), 700 + t * 5 - 280, 330);
    ctx.drawImage(cloudSprite('c', 80, 1503), 300 + t * 6 - 330, 420);
    const vTop = c.cy - 960 / c.zoom, vBot = c.cy + 960 / c.zoom;
    if (vTop < 900) drawGarden(ctx, t);
    drawGlossShade(ctx, t);               // bulut gölgesi: zeminde, figürlerin altında
    // yolda yürüyen adam: diktiği fidan
    if (vTop < 1500) {
      const pl = PLANTS[0], pp = plantPos(0), st = walkerState(t);
      // elde taşınan fidan (adamın arkasında çizilir: avucu sapın üstünde kalır); rel anında kökü tam dikim yerindedir
      if (t < pl.rel) { const g = gripAt(st); L.sapling(ctx, g[0], g[1] + SAP_GD * WM.h, SAP_S * WM.h, 1, t, 1550, { real: true, leaves: 4 }); }
      if (t >= pl.rel) {
        // toprak tümseği + fidan yerleşir, yaprakları açılır
        ctx.save(); ctx.fillStyle = '#7A5236'; ctx.beginPath(); ctx.ellipse(pp[0], pp[1] + 2, 0.06 * WM.h, 0.018 * WM.h, 0, Math.PI, TAU); ctx.fill(); ctx.restore();
        L.sapling(ctx, pp[0], pp[1], lerp(SAP_S, 0.26, E.inOutSine(seg(t, pl.rel, pl.rel + 1.2))) * WM.h, 1, t, 1550, { real: true, leaves: 4 });
        const dk = seg(t, pl.rel, pl.rel + 0.45);
        if (dk < 1) { const r = rng(1603); for (let i = 0; i < 8; i++) { const a = r.range(Math.PI * 1.1, Math.PI * 1.9), rr = 8 + 40 * E.outCubic(dk) * r.range(0.6, 1); ctx.fillStyle = rgba('#8A5A3A', 0.7 * (1 - dk)); ctx.beginPath(); ctx.arc(pp[0] + Math.cos(a) * rr, pp[1] + Math.sin(a) * rr * 0.4, r.range(2, 4.5), 0, TAU); ctx.fill(); } }
      }
      // yaşlı yolcu (arkada, bir adım geride)
      const ol = oldRoad(t);
      ctx.save(); ctx.fillStyle = rgba('#5A4A3A', 0.22); ctx.beginPath(); ctx.ellipse(ol.x + 0.03 * OH, WM.y + 1, 0.17 * OH, 0.024 * OH, 0, 0, TAU); ctx.fill(); ctx.restore();
      M.drawMan(ctx, ol.p, Object.assign({ x: ol.x, y: WM.y - 2, h: OH, light: -2.3, cane: true }, OLD_LOOK));
      const bc = bagCallbacks(WM.h, 0, t, 1560);      // heybedeki fidan artık elinde
      // yaşlının çuvalı hâlâ sırtında: iple bağlı (eller fidan için serbest)
      const o = { x: st.x, y: WM.y, h: WM.h, light: -2.3,
        behind: (c2, sk, h) => {
          // çuval sırtın çizgisini izler (eğilince de sırtta kalır)
          const tr = st.p.torso, td = [Math.sin(tr), -Math.cos(tr)], bn = [-Math.cos(tr), -Math.sin(tr)];
          drawSack(c2, [sk.sh[0] - td[0] * 0.11 * h + bn[0] * 0.075 * h, sk.sh[1] - td[1] * 0.11 * h + bn[1] * 0.075 * h], tr * 0.9 - 0.15, h);
          bc.behind(c2, sk, h); },
        mid: (c2, sk, h) => { bc.mid(c2, sk, h); c2.strokeStyle = '#7A5A3A'; c2.lineWidth = Math.max(1.5, 0.011 * h); c2.lineCap = 'round';
          c2.beginPath(); c2.moveTo(sk.sh[0] - 0.005 * h, sk.sh[1] - 0.015 * h); c2.quadraticCurveTo(sk.sh[0] + 0.05 * h, sk.sh[1] + 0.05 * h, sk.sh[0] + 0.02 * h, sk.sh[1] + 0.12 * h); c2.stroke(); } };
      ctx.save(); ctx.fillStyle = rgba('#5A4A3A', 0.25); ctx.beginPath(); ctx.ellipse(st.x + 0.03 * WM.h, WM.y + 3, 0.18 * WM.h, 0.026 * WM.h, 0, 0, TAU); ctx.fill(); ctx.restore();
      M.drawMan(ctx, st.p, o);
    }
    if (vBot > 1980) drawDeed(ctx, t);
  },
  sfx: [
    { t: 52.0, type: 'rustle', gain: 0.18 },
    { t: 52.42, type: 'thud', gain: 0.14 },
    { t: 53.0, type: 'step', gain: 0.12 },
    { t: 53.7, type: 'wind', gain: 0.14 },
    { t: 55.2, type: 'birds', gain: 0.2 },
    { t: 56.36, type: 'rustle', gain: 0.22 },
  ],
};
