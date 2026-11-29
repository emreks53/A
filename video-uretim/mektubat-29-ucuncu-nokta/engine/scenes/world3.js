// world3.js — shots A–G (0 … 35.6 s), v3 under the client's depiction rules:
// deeds are simple points of light (a concept symbol), the journey is horizontal (dünya → berzah → âhiret), berzah is a quiet
// Muslim cemetery, âhiret is a garden beneath which rivers flow (no sun, no clouds-as-ground, no halos), no literalized metaphors
// ("meyve verir" = the light multiplies; "meyvesini yemek" = an infographic of a lasting line vs. a spent flash), no ornate rings,
// no ghosts (the rejected reaction is a pencil sketch on a separate card that is erased).
// v4 (sourced guide GORSEL_REHBER.md): no sun disc and no 'hikmet lines' from the sky (hikmet = a bee working flower to flower at
// ground level); deeds' lights come from the act, travel low and horizontally, rest on a grave in berzah and low on the bank in
// the garden (never in the sky, never in the fruit trees); berzah is a soft overcast afternoon (no stars, no moon); the Cennet
// close-up has no hand and no regrowth: the branch with its pair of pomegranates simply stays full while a tray with the same fruit
// comes into view; the 'spent' light just goes out (no flare, no dust); no light flood at the end.
import { W, H, P, css, mix, lerp, clamp, invlerp, smooth, E, env, rng, noise1, fbm1, TAU, fillG, rough, ellipsePts, rectPts, crPts, bezPts, roughen, toPath, brushDab, strokeG, sprite, ringHalo, applyCam, camAt } from '../core.js';
import { drawMan, STAND, walkPose, mixPose, LEG, resolveArms } from '../rig.js';
import { on } from '../timing.js';
import * as WE from './world_env.js';
import * as Z from './world3_env.js';

const SIZE = 470;
const MAN_X = 600;
const KNEEL_X = 640;
const MAN_X2 = 500;
const SAP = [872, 22];
const SEED = [752, 14];        // the stone on the path (removed in shot C)
const STONE_REL = 11.7;      // the stone leaves his hand, set down on the verge beside the path
const CAN_REST = [975, -84];
const SUN = [250, -1085];
const FLOOD = '#F2D79A';
const T = {
  bu: on('bu'), hikmet: on('darülhikmettir'), hizmet: on('darülhizmettir'), ucret: on('darülücret'), mukafat: on('mükafat'), degil: on('değil'),
  buradaki1: on('buradaki'), amal1: on('amal'), berzah1: on('berzahta'), ahiret1: on('ahirettedir'),
  buradaki2: on('buradaki', 2), amal2: on('amal', 2), berzah2: on('berzahta', 2), ahiret2: on('ahirette'), meyve: on('meyve'), verir: on('verir'),
  madem: on('madem'), amali: on('amali'), neticeleri: on('neticeleri'), dunyada: on('dünyada'), istememek: on('istememek'), gerektir: on('gerektir'),
  verilse: on('verilse'), memnunane: on('memnunane'), degil2: on('değil', 2), mahzunane: on('mahzunane'),
  kopardikca: on('kopardıkça'), sirriyla: on('sırrıyla'),
  baki: on('baki'), ameli: on('ameli'), bu2: on('bu', 2), fani: on('fani'), surette: on('surette'), yemek: on('yemek'), kari: on('karı'), degildir: on('değildir'),
};
const hipY = () => -(LEG * 0.975) * SIZE;
const legsAt = (x) => ({ legN: { ik: [x + 24, 0], ft: 0 }, legF: { ik: [x - 20, 0], ft: 0 } });
const POSE = {
  holdCan: { ...STAND, armN: { sh: 0.38, el: 0.55, wr: -0.35, hand: 'grip' } },
  pour: { ...STAND, torso: 0.07, neck: 0.2, head: 0.08, armN: { sh: 0.95, el: 0.2, wr: -0.45, hand: 'grip' } },
  tend: { ...STAND, neck: 0.18, head: 0.06, armN: { sh: 0.32, el: 0.6, wr: -0.35, hand: 'grip' } },
  kneelHigh: { torso: 0.45, neck: 0.2, head: 0.1, armN: { sh: 0.55, el: 0.6, wr: -0.2, hand: 'grip' }, armF: { sh: 0.1, el: 1.2, wr: 0.2, hand: 'relaxed' }, legN: { ik: [KNEEL_X + 40, 0], ft: 0 }, legF: { ik: [KNEEL_X - 150, 0], ft: 1.25 } },
  kneel: { torso: 0.86, neck: 0.1, head: 0.08, armN: { ik: [SEED[0] - 2, SEED[1] - 16], bend: 1, hand: 'grip' }, armF: { sh: 0.1, el: 1.2, wr: 0.2, hand: 'relaxed' }, legN: { ik: [KNEEL_X + 40, 0], ft: 0 }, legF: { ik: [KNEEL_X - 150, 0], ft: 1.25 } },
  lift: { torso: 0.5, neck: 0.15, head: 0.05, armN: { sh: 0.85, el: 0.55, wr: -0.3, hand: 'grip' }, armF: { sh: 0.1, el: 1.2, wr: 0.2, hand: 'relaxed' }, legN: { ik: [KNEEL_X + 40, 0], ft: 0 }, legF: { ik: [KNEEL_X - 150, 0], ft: 1.25 } },
  toss: { torso: 0.42, neck: 0.1, head: 0.05, armN: { sh: 1.35, el: 0.12, wr: 0.1, hand: 'open' }, armF: { sh: 0.1, el: 1.2, wr: 0.2, hand: 'relaxed' }, legN: { ik: [KNEEL_X + 40, 0], ft: 0 }, legF: { ik: [KNEEL_X - 150, 0], ft: 1.25 } },
  liftK: { torso: 0.62, neck: 0.16, head: 0.05, armN: { ik: [SEED[0] + 14, SEED[1] - 78], bend: 1, hand: 'grip' }, armF: { sh: 0.1, el: 1.2, wr: 0.2, hand: 'relaxed' }, legN: { ik: [KNEEL_X + 40, 0], ft: 0 }, legF: { ik: [KNEEL_X - 150, 0], ft: 1.25 } },
  placeK: { torso: 0.95, neck: 0.12, head: 0.06, armN: { ik: [785, -18], bend: 1, hand: 'grip' }, armF: { sh: 0.1, el: 1.2, wr: 0.2, hand: 'relaxed' }, legN: { ik: [KNEEL_X + 40, 0], ft: 0 }, legF: { ik: [KNEEL_X - 150, 0], ft: 1.25 } },
  stand: { ...STAND },
  lookUp: { ...STAND, neck: -0.32, head: -0.12 },
  lookLight: { ...STAND, neck: -0.05, head: -0.04 },
  declinePalm: { ...STAND, neck: 0.12, head: 0.03, armN: { sh: 0.7, el: 1.05, wr: 1.15, hand: 'open' } },   // polite open palm, hand upright at chest height
  lookSoil: { ...STAND, neck: 0.34, head: 0.1, armN: { sh: 0.38, el: 0.55, wr: -0.35, hand: 'grip' }, armF: { sh: 0.3, el: 1.0, wr: -1.05, hand: 'open' } },   // looks at the bare soil, free hand open: nothing comes
  handChest: { ...STAND, neck: 0.36, head: 0.1, armN: { ik: [MAN_X2 + 40, 0], bend: 1, hand: 'open' } }, // ik set at runtime
  cupUp: { ...STAND, neck: 0.02, head: 0.0, armN: { sh: 0.62, el: 0.85, wr: -0.6, hand: 'cup' }, armF: { sh: 0.55, el: 0.92, wr: -0.6, hand: 'cup' } },
  cup: { ...STAND, neck: 0.1, head: 0.05, armN: { sh: 0.5, el: 1.0, wr: -0.65, hand: 'cup' }, armF: { sh: 0.44, el: 1.06, wr: -0.65, hand: 'cup' } },
  sad: { ...STAND, torso: 0.1, neck: 0.62, head: 0.2, armN: { sh: 0.18, el: 1.55, wr: -0.75, hand: 'cup' }, armF: { sh: 0.12, el: 1.62, wr: -0.75, hand: 'cup' } },
  keep: { ...STAND, torso: 0.04, neck: 0.2, head: 0.06, armN: { sh: 0.3, el: 1.45, wr: -0.75, hand: 'cup' }, armF: { sh: 0.24, el: 1.52, wr: -0.75, hand: 'cup' } },
  joy: { ...STAND, torso: -0.06, neck: -0.25, head: -0.1, armN: { sh: 2.7, el: 0.28, wr: 0.2, hand: 'open' }, armF: { sh: 2.45, el: 0.35, wr: 0.2, hand: 'open' } },
};
POSE.handChest.armN = { ik: [MAN_X2 + 0.09 * SIZE, hipY() - 0.165 * SIZE], bend: 1, wr: 1.15, hand: 'open' };   // elbow low, open hand on the upper chest
const RA = (p, hip) => resolveArms({ ...p, hip }, SIZE);
function keyed(keys, t, hip) {
  const get = (k) => RA(POSE[k[1]] || k[1], hip);
  if (t <= keys[0][0]) return get(keys[0]);
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b[0]) return mixPose(get(a), get(b), (b[2] || E.inOutCubic)(invlerp(a[0], b[0], t)));
  }
  return get(keys[keys.length - 1]);
}
const WALK_A = 1.05, START_X = MAN_X - 3.06 * 2 * 0.34 * SIZE;   // one more gait cycle than before (same plant geometry)
const PLANT_N = START_X + 3 * 2 * 0.34 * SIZE + 0.62 * 0.34 * SIZE;   // ≈ 680, the last near-foot plant of the walk-in
const LEGS_A = { legN: { ik: [PLANT_N, 0], ft: 0 }, legF: { ik: [MAN_X - 20, 0], ft: 0 } };
const KEYS_A = [[3.27, 'holdCan'], [3.52, 'pour', E.inOutQuad], [4.1, 'pour'], [4.5, 'holdCan'], [T.degil - 0.5, 'holdCan'], [T.degil - 0.05, 'lookSoil', E.inOutSine], [T.degil + 0.85, 'lookSoil'], [T.degil + 1.3, 'holdCan', E.inOutSine], [9, 'holdCan']];
const KEYS_D = [
  [17.0, 'stand'], [T.dunyada - 0.1, 'stand'], [T.dunyada + 0.35, 'lookLight'], [T.istememek - 0.05, 'lookLight'], [T.istememek + 0.35, 'declinePalm', E.outCubic],
  [T.gerektir - 0.05, 'declinePalm'], [T.gerektir + 0.5, 'handChest', E.inOutCubic], [T.verilse - 0.1, 'handChest'], [T.verilse + 0.42, 'cupUp', E.inOutCubic],
  [T.memnunane - 0.1, 'cup', E.inOutSine], [T.mahzunane - 0.05, 'cup'], [T.mahzunane + 0.75, 'sad', E.inOutSine], [31.4, 'sad'], [32.2, 'keep', E.inOutSine],
];
function manState(t) {
  const walkA = WALK_A, walkB = 2.95, settle = 0.32, stride = 0.34;
  const startX = START_X;
  if (t < walkB + settle) {
    const d = (MAN_X - startX) * E.outSine(invlerp(walkA, walkB, t));
    const wp = walkPose(d, { size: SIZE, x0: startX, ground: () => 0, stride, lean: 0.05, armN: { sh: 0.38, el: 0.55, wr: -0.35, hand: 'grip' } });
    if (t <= walkB) return { pose: wp, can: 1, x: MAN_X };
    const k = E.inOutSine(invlerp(walkB, walkB + settle, t));
    const st = { ...POSE.holdCan, ...LEGS_A, hip: [MAN_X, hipY()] };
    const p = mixPose(wp, st, k);
    p.legN = { ik: [PLANT_N, 0], ft: 0 };   // the planted foot stays where the walk put it
    p.legF = { ik: [lerp(wp.legF.ik[0], MAN_X - 20, k), -Math.sin(Math.PI * k) * 22], ft: lerp(wp.legF.ft, 0, k) };
    return { pose: p, can: 1, x: MAN_X };
  }
  if (t < 10.6) return { pose: { ...keyed(KEYS_A, t, [MAN_X, hipY()]), ...LEGS_A, hip: [MAN_X, hipY()] }, can: t < 9 ? 1 : 0, x: MAN_X };
  const standHip = [KNEEL_X, hipY()], kneelHip = [KNEEL_X, -0.255 * SIZE];
  if (t < 12.85) {
    const st = RA({ ...POSE.stand, ...legsAt(KNEEL_X) }, standHip);
    const kh = RA(POSE.kneelHigh, kneelHip), kn = RA(POSE.kneel, kneelHip), lf = RA(POSE.liftK, kneelHip), pl = RA(POSE.placeK, kneelHip);
    const rel = { ...pl, armN: { ...pl.armN, hand: 'open' } };
    let p;
    if (t < 10.95) p = mixPose(st, kh, E.inOutCubic(invlerp(10.35, 10.95, t)));
    else if (t < 11.25) p = mixPose(kh, kn, E.inOutCubic(invlerp(10.95, 11.25, t)));
    else if (t < 11.45) p = mixPose(kn, lf, E.inOutCubic(invlerp(11.25, 11.45, t)));
    else if (t < 11.68) p = mixPose(lf, pl, E.inOutCubic(invlerp(11.45, 11.68, t)));
    else if (t < 11.78) p = rel;
    else p = mixPose(rel, st, E.inOutCubic(invlerp(11.78, 12.5, t)));
    return { pose: p, can: 0, stoneInHand: t >= 11.25 && t < STONE_REL, x: KNEEL_X };
  }
  if (t < 17.0) return { pose: { ...POSE.stand, ...legsAt(KNEEL_X), hip: standHip, breath: Math.sin(t * 1.6) }, can: 0, x: KNEEL_X };
  const p = keyed(KEYS_D, t, [MAN_X2, hipY()]);
  const sag = 7 * smooth(invlerp(T.mahzunane, T.mahzunane + 0.8, t)) * (1 - smooth(invlerp(31.6, 32.2, t)));
  return { pose: { ...p, ...legsAt(MAN_X2), hip: [MAN_X2, hipY() + sag], breath: Math.sin(t * 1.6) * 0.5 + 0.5 }, can: 0, x: MAN_X2 };
}

const NULLCTX = new OffscreenCanvas(4, 4).getContext('2d');
const jointsAt = (t) => drawMan(NULLCTX, manState(t).pose, { size: SIZE });
const inHands = (j) => [(j.handN[0] + j.handF[0]) / 2 + 6, (j.handN[1] + j.handF[1]) / 2 - 22];
function drawFruit(ctx, x, y, r, { glow: gl = 1, dull = 0, bites = 0, seed = 0, t = 0, ring = 0, leaf = true, alpha = 1, halo = true, haloA = 0.45, haloR = 1.7 } = {}) {
  if (r <= 0.5 || alpha <= 0) return;
  ctx.save(); if (alpha < 1) ctx.globalAlpha *= alpha;
  if (halo && ring > 0.01) ringHalo(ctx, x, y, r * 2.15 * 1.18, ['#F4D592', '#F9E6B8'], { seed: 410, amp: 1.5, spread: 1.0, alpha: 0.35 * ring });
  if (halo && gl > 0.01) ringHalo(ctx, x, y, r * haloR, ['#F7C66B', '#F9E2AE'], { seed: 300 + seed, amp: 1.0, spread: 1.45, alpha: haloA * Math.min(gl, 1.2) * (0.85 + 0.15 * Math.sin(t * 3 + seed)) });
  const bodyPts = roughen(ellipsePts(x, y, r, r * 0.96, 30), { amp: 0.9 * Math.min(1, r / 30), seed: 310 + seed, step: 3 });
  const body = toPath(bodyPts);
  ctx.save();
  if (bites > 0) {
    const clip = new Path2D(); clip.rect(x - r * 3, y - r * 3, r * 6, r * 6);
    BITES(x, y, r).slice(0, bites).forEach(([bx, by, br], k) => toPath(roughen(ellipsePts(bx, by, br, br, 18), { amp: 0.6, seed: 900 + k }), true, clip));
    ctx.clip(clip, 'evenodd');
  }
  const d = dull * 0.8;
  const base = mix(mix('#EE8E3C', '#F2B048', 0.35), '#B98C64', d), shadeC = mix('#C2592A', '#7E5E46', d), lightC = mix('#FBD889', '#D9BE96', d), rim = mix('#F0A050', '#B08A6A', d);
  fillG(ctx, body, css(shadeC), { tex: 0.3, dir: 0.5, scale: 0.25 });
  ctx.save(); ctx.clip(body);
  fillG(ctx, rough(ellipsePts(x + r * 0.12, y - r * 0.12, r * 0.92, r * 0.9, 28), { amp: 0.7, seed: 320 + seed }), css(base), { tex: 0.35, dir: 0.5, scale: 0.25 });
  strokeG(ctx, ellipsePts(x, y, r * 0.93, r * 0.9, 40).slice(14, 27), Math.max(1.5, r * 0.07), css(rim), { tex: 0, taper: true, alpha: 0.8 });
  fillG(ctx, rough(ellipsePts(x + r * 0.36, y - r * 0.38, r * 0.24, r * 0.18, 16, -0.6), { amp: 0.4, seed: 330 + seed }), css(lightC), { tex: 0.2, dir: -0.6, scale: 0.2 });
  if (bites > 0) BITES(x, y, r).slice(0, bites).forEach(([bx, by, br], k) => fillG(ctx, rough(ellipsePts(bx, by, br + r * 0.14, br + r * 0.14, 18), { amp: 0.5, seed: 950 + k }), '#F4E3BE', { tex: 0.2 }));
  ctx.restore();
  ctx.restore();
  // dimple + stalk + leaf
  fillG(ctx, rough(ellipsePts(x + r * 0.04, y - r * 0.86, r * 0.16, r * 0.07, 12), { amp: 0.3, seed: 335 + seed }), css(shadeC), { tex: 0, alpha: 0.8 });
  if (leaf) {
    strokeG(ctx, [[x + r * 0.04, y - r * 0.86], [x + r * 0.1, y - r * 1.25]], r * 0.13, '#5C4334', { tex: 0, taper: false });
    const a = -0.6; const L = r * 0.95, Wd = r * 0.42;
    const pp = [[0, 0], [L * 0.35, -Wd * 0.5], [L * 0.8, -Wd * 0.3], [L, 0], [L * 0.8, Wd * 0.3], [L * 0.35, Wd * 0.5]].map(([px, py]) => [x + r * 0.08 + px * Math.cos(a) - py * Math.sin(a), y - r * 1.2 + px * Math.sin(a) + py * Math.cos(a)]);
    fillG(ctx, rough(crPts(pp, true, 4), { amp: 0.5, seed: 340 + seed }), css(mix('#5E9A55', '#8A8F80', d)), { tex: 0.3, dir: a, scale: 0.2 });
  }
  ctx.restore();
  if (ring > 0.01) eternityRing(ctx, x, y, r * 2.15, ring, t);
}
const BITES = (x, y, r) => [[x + r * 0.95, y - r * 0.2, r * 0.5], [x + r * 0.62, y + r * 0.62, r * 0.46], [x - r * 0.1, y + r * 0.95, r * 0.46]];
function drawWateringCan(ctx, x, y, ang, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  fillG(ctx, rough(crPts([[-20, 18], [62, 18], [66, 84], [-24, 84]], true, 5), { amp: 0.8, seed: 501 }), '#4F7F8E', { tex: 0.4, dir: Math.PI / 2, scale: 0.3 });
  fillG(ctx, rough([[-22, 50], [-24, 84], [64, 84], [63, 64]], { amp: 0.7, seed: 502 }), '#3C6575', { tex: 0.3, scale: 0.3, alpha: 0.85 });
  strokeG(ctx, [[60, 70], [92, 40], [118, 12]], 9, '#4F7F8E', { tex: 0.3, taper: false });
  fillG(ctx, rough(ellipsePts(121, 9, 9, 6, 12, -0.8), { amp: 0.4, seed: 503 }), '#3C6575', { tex: 0 });
  const arcP = []; for (let i = 0; i <= 14; i++) { const a = Math.PI + (i / 14) * Math.PI; arcP.push([20 + Math.cos(a) * 36, 18 + Math.sin(a) * 30]); }
  strokeG(ctx, arcP, 7, '#3C6575', { tex: 0.2, taper: false });
  fillG(ctx, rough(rectPts(-22, 14, 88, 8), { amp: 0.5, seed: 504 }), '#6E9AA6', { tex: 0.2 });
  ctx.restore();
  const c = Math.cos(ang) * s, sn = Math.sin(ang) * s;
  return [x + 121 * c - 9 * sn, y + 121 * sn + 9 * c];
}
function drawWater(ctx, from, to, k, t) {
  if (k <= 0) return;
  const R = rng(510);
  for (let i = 0; i < 34; i++) {
    const u = ((t * 2.4 + i / 34) % 1); const sp = (R() - 0.5) * 18 * u;
    const px = lerp(from[0], to[0], u) + sp, py = lerp(from[1], to[1], u) - Math.sin(u * Math.PI) * 26;
    strokeG(ctx, [[px, py - 12], [px + 2, py + 12]], 8, '#7FAFC9', { tex: 0, taper: true, alpha: 0.9 * k });
    strokeG(ctx, [[px, py - 10], [px + 2, py + 10]], 5, i % 3 ? '#C4DDEC' : '#EEF6F9', { tex: 0, taper: true, alpha: 0.95 * k });
  }
  for (let i = 0; i < 6; i++) { const a = -Math.PI * (0.15 + 0.7 * R()); const u = (t * 3 + R()) % 1; fillG(ctx, rough(ellipsePts(to[0] + Math.cos(a) * u * 34, to[1] + 24 + Math.sin(a) * u * 24, 3.5, 3.5, 8), { amp: 0.3, seed: 515 + i }), '#CFE3EE', { tex: 0, alpha: k * (1 - u) }); }
}
// ------------------------------------------------------------------ ghost (the hypothetical self): rendered opaque offscreen, then shown translucent and warm
let GHOST = null;
const CU = { stalk: [590, 640], fruit: [560, 860], r: 150 };
function drawLeafBig(ctx, x, y, L, a, seed, c1 = '#4C8A4F', c2 = '#2F6A45', c3 = '#8DBE6E') {
  const Wd = L * 0.42;
  const tr = (pts) => pts.map(([px, py]) => [x + px * Math.cos(a) - py * Math.sin(a), y + px * Math.sin(a) + py * Math.cos(a)]);
  fillG(ctx, rough(crPts(tr([[0, 0], [L * 0.3, -Wd * 0.5], [L * 0.75, -Wd * 0.34], [L, 0], [L * 0.75, Wd * 0.34], [L * 0.3, Wd * 0.5]]), true, 5), { amp: 1, seed }), c1, { tex: 0.45, dir: a, scale: 0.35 });
  fillG(ctx, rough(crPts(tr([[0, 0], [L * 0.3, Wd * 0.5], [L * 0.75, Wd * 0.34], [L, 0], [L * 0.6, Wd * 0.05], [L * 0.2, Wd * 0.04]]), true, 5), { amp: 0.8, seed: seed + 1 }), c2, { tex: 0.4, dir: a, scale: 0.35 });
  fillG(ctx, rough(crPts(tr([[L * 0.25, -Wd * 0.12], [L * 0.45, -Wd * 0.32], [L * 0.72, -Wd * 0.22], [L * 0.6, -Wd * 0.08]]), true, 4), { amp: 0.6, seed: seed + 2 }), c3, { tex: 0.35, dir: a, scale: 0.3, alpha: 0.85 });
  strokeG(ctx, tr([[2, 0], [L * 0.92, 0]]), 3, '#2A5A3A', { tex: 0, taper: true });
}
function cuBackground() {
  return sprite('cu_bg5', W, H, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0, '#E6ECD4'); gr.addColorStop(0.55, '#DCE6C8'); gr.addColorStop(1, '#CFDDB8');
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    const p0 = new Path2D(); p0.rect(0, 0, W, H); fillG(g, p0, 'rgba(0,0,0,0)', { tex: 0.25, kind: 'dabs', scale: 0.9 });
    // far, muted garden: a faint köşk tier and soft tree masses (low contrast)
    fillG(g, rough(rectPts(620, 980, 360, 170), { amp: 1.2, seed: 1690 }), '#E9E2CB', { tex: 0.3, alpha: 0.7 });
    for (let i = 0; i < 4; i++) fillG(g, rough(rectPts(650 + i * 82, 1020, 26, 130), { amp: 0.8, seed: 1691 + i }), '#CDBF9A', { tex: 0.2, alpha: 0.55 });
    const mid = new Path2D();
    [[160, 1180, 210], [420, 1240, 170], [930, 1210, 200], [1060, 1080, 180], [80, 980, 160]].forEach(([x, y, r], i) => toPath(roughen(ellipsePts(x, y, r, r * 0.8, 36), { amp: 3, seed: 1700 + i }), true, mid));
    fillG(g, mid, '#9DB884', { tex: 0.4, dir: -0.6, scale: 0.6, alpha: 0.85 });
    // deep shade canopy along the top and the sides (55:64 'koyu yeşil'); the top of the frame is canopy, not sky
    const dark = new Path2D(), dark2 = new Path2D();
    const masses = [[-60, -40, 330], [260, -120, 300], [560, -150, 300], [860, -110, 320], [1140, -30, 320], [-90, 420, 260], [1170, 430, 260], [-110, 820, 230], [1190, 800, 240], [-80, 1500, 280], [1160, 1560, 280]];
    masses.forEach(([x, y, r], i) => { toPath(roughen(ellipsePts(x, y, r, r * 0.86, 44), { amp: 4, seed: 1710 + i }), true, dark); toPath(roughen(ellipsePts(x + r * 0.15, y + r * 0.25, r * 0.7, r * 0.55, 36), { amp: 3, seed: 1730 + i }), true, dark2); });
    fillG(g, dark, '#2F5A3A', { tex: 0.45, dir: -0.6, scale: 0.6 });
    fillG(g, dark2, '#41704A', { tex: 0.4, dir: -0.6, scale: 0.6, alpha: 0.9 });
    // a few far pomegranates in the side canopy
    [[150, 520, 22], [960, 600, 24], [110, 900, 20], [990, 980, 22]].forEach(([x, y, r], i) => { fillG(g, rough(ellipsePts(x, y, r, r * 0.95, 18), { amp: 0.8, seed: 1750 + i }), '#B5434A', { tex: 0.2 }); fillG(g, rough(ellipsePts(x + r * 0.25, y - r * 0.25, r * 0.4, r * 0.32, 12), { amp: 0.5, seed: 1760 + i }), '#D9786E', { tex: 0.1, alpha: 0.8 }); });
  });
}
function cuBranch(ctx, t, layer) {
  const sw = Math.sin(t * 0.9) * 6;
  const br = crPts([[1240, 120], [1010, 300], [800, 470], [CU.stalk[0] + sw * 0.3, CU.stalk[1]]], false, 14);
  if (layer === 'back') {
    [[[700, 600], 250, 2.35], [[640, 690], 230, 1.75], [[760, 640], 240, 0.55], [[520, 640], 210, -2.7]].forEach(([[x, y], L, a], i) => drawLeafBig(ctx, x + sw * 0.4, y, L, a + Math.sin(t * 1.0 + i) * 0.03, 1820 + i * 5, '#3F7A45', '#285A36', '#6FA65A'));
    strokeG(ctx, br, (u) => lerp(70, 24, u), '#7A5B45', { tex: 0.45, taper: false, seed: 1750 });
    strokeG(ctx, br.map(([x, y]) => [x + 5, y + 14]), (u) => lerp(24, 8, u), '#5C4334', { tex: 0.3, taper: false, seed: 1751 });
    strokeG(ctx, br.map(([x, y]) => [x - 3, y - 16]), (u) => lerp(14, 4, u), '#A3836A', { tex: 0.3, taper: false, seed: 1752, alpha: 0.8 });
    [[0.1, 260, -2.4], [0.18, 280, 0.65], [0.3, 250, -2.05], [0.42, 270, 0.95], [0.55, 240, -1.8], [0.66, 230, 1.25]].forEach(([u, L, a], i) => { const [x, y] = br[Math.floor(u * (br.length - 1))]; drawLeafBig(ctx, x, y, L, a + Math.sin(t * 1.1 + i) * 0.04, 1760 + i * 5); });
  } else {
    [[[CU.stalk[0] + 6, CU.stalk[1] + 10], 200, 0.35], [[CU.stalk[0] - 4, CU.stalk[1] + 6], 190, 2.75]].forEach(([[x, y], L, a], i) => drawLeafBig(ctx, x + sw * 0.3, y, L, a + Math.sin(t * 1.2 + i) * 0.04, 1850 + i * 5));
  }
  return [CU.stalk[0] + sw * 0.3, CU.stalk[1]];
}
// Cennet close-up ("Cennet'in meyveleri gibi, kopardıkça yerine aynı gelmek sırrıyla"), per the sourced guide: no hand (no people of
// Cennet), no regrowth animation. A low branch (69:23, 76:14) holds a pair of pomegranates (55:52, 55:68) and never empties
// (56:33, 13:35); as the camera tilts down, a plain gold tray (43:71) on the grass below comes into view holding the same fruit.
const PAIR = [[440, 872, 116, 0.12], [700, 920, 108, -0.1], [575, 1098, 98, 0.04]];   // three single fruits, each on its own stalk
function drawPomegranate(ctx, x, y, r, rot, seed, lying = false) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  const body = rough(ellipsePts(0, 0, r, r * 0.95, 34), { amp: 0.9 * Math.min(1, r / 30), seed: 2300 + seed });
  fillG(ctx, body, '#7E1F2A', { tex: 0.3, dir: 0.5, scale: 0.25 });
  ctx.save(); ctx.clip(body);
  fillG(ctx, rough(ellipsePts(r * 0.12, -r * 0.1, r * 0.92, r * 0.88, 30), { amp: 0.7, seed: 2310 + seed }), '#B5343C', { tex: 0.35, dir: 0.5, scale: 0.25 });
  fillG(ctx, rough(ellipsePts(r * 0.22, -r * 0.22, r * 0.6, r * 0.55, 24), { amp: 0.6, seed: 2315 + seed }), '#C9483F', { tex: 0.3, dir: 0.5, scale: 0.25, alpha: 0.9 });
  fillG(ctx, rough(ellipsePts(r * 0.38, -r * 0.4, r * 0.2, r * 0.14, 14, -0.6), { amp: 0.3, seed: 2320 + seed }), '#EE9A84', { tex: 0.2, alpha: 0.9 });
  const R = rng(2330 + seed); for (let i = 0; i < 26; i++) { const a = R() * TAU, d = Math.sqrt(R()) * r * 0.85; fillG(ctx, rough(ellipsePts(Math.cos(a) * d, Math.sin(a) * d, r * 0.022, r * 0.018, 6), { amp: 0.1, seed: 2340 + i }), R() < 0.5 ? '#D86A5C' : '#8E2630', { tex: 0, alpha: 0.6 }); }
  ctx.restore();
  // crown (calyx) at the far end from the stem
  const cy = r * 0.93;
  fillG(ctx, rough(rectPts(-r * 0.17, cy - r * 0.06, r * 0.34, r * 0.16), { amp: 0.4, seed: 2350 + seed }), '#8A2A2C', { tex: 0.2 });
  for (let k = 0; k < 6; k++) { const a = Math.PI / 2 + (k - 2.5) * 0.36, L = r * 0.2; const bx = Math.cos(a) * r * 0.16 * 0 + (k - 2.5) * r * 0.062; fillG(ctx, rough([[bx - r * 0.045, cy + r * 0.08], [bx + Math.cos(a) * L * 0.4, cy + r * 0.08 + Math.sin(a) * L], [bx + r * 0.045, cy + r * 0.08]], { amp: 0.2, seed: 2360 + k + seed }), k % 2 ? '#9E3633' : '#7A2329', { tex: 0 }); }
  ctx.restore();
}
function drawTray(ctx, x, y, s) {
  // a plain shallow gold tray, restrained (no glitter)
  fillG(ctx, rough(ellipsePts(x + 10, y + 34 * s, 330 * s, 52 * s, 40), { amp: 1, seed: 2401 }), 'rgba(40,60,30,0.28)', { tex: 0 });
  fillG(ctx, rough(ellipsePts(x, y, 320 * s, 78 * s, 48), { amp: 1, seed: 2402 }), '#A7803F', { tex: 0.3, dir: 0, scale: 0.4 });
  fillG(ctx, rough(ellipsePts(x, y - 4 * s, 300 * s, 68 * s, 48), { amp: 0.8, seed: 2403 }), '#D9B66C', { tex: 0.3, dir: 0, scale: 0.4 });
  fillG(ctx, rough(ellipsePts(x + 6 * s, y + 2 * s, 250 * s, 50 * s, 44), { amp: 0.8, seed: 2404 }), '#C79F55', { tex: 0.3, dir: 0, scale: 0.4 });
  strokeG(ctx, ellipsePts(x, y - 4 * s, 286 * s, 62 * s, 60).slice(34, 58), 4 * s, '#F0D79A', { tex: 0, taper: true, alpha: 0.7 });
}
function drawCloseup(ctx, t, zExtra = 1) {
  ctx.drawImage(cuBackground(), 0, 0);
  const z = lerp(1.0, 1.04, E.inOutSine(invlerp(24.6, 29.2, t))) * zExtra;
  const mv = E.inOutCubic(invlerp(T.kopardikca - 0.12, T.kopardikca + 0.75, t));   // done just after 'yerine'
  const tilt = 480 * mv, back = lerp(1, 0.9, mv);
  ctx.save(); ctx.translate(540, 700); ctx.scale(back, back); ctx.translate(-540, -700);
  ctx.translate(CU.fruit[0], CU.fruit[1]); ctx.scale(z, z); ctx.translate(-CU.fruit[0], -CU.fruit[1] - tilt);
  const stalk = cuBranch(ctx, t, 'back');
  const sw = Math.sin(t * 0.9) * 6;
  PAIR.forEach(([fx, fy, r, rot], i) => {
    const x = fx + sw * 0.5, top = [x + Math.sin(rot) * r * 0.93, fy - Math.cos(rot) * r * 0.93];
    strokeG(ctx, [stalk, [lerp(stalk[0], top[0], 0.55) + (i ? 10 : -10), lerp(stalk[1], top[1], 0.55) - 8], top], 13, '#5C4334', { tex: 0, taper: false });
    drawPomegranate(ctx, x, fy, r, rot, i);
  });
  cuBranch(ctx, t, 'front');
  // the grass under the tree and the tray with the same fruit (below the frame until the tilt)
  const gy = 1965;
  const bank = []; for (let x = -40; x <= W + 40; x += 30) bank.push([x, gy + Math.sin(x * 0.01) * 14]); bank.push([W + 40, gy + 900], [-40, gy + 900]);
  fillG(ctx, rough(bank, { amp: 2, seed: 2410 }), '#7FAE63', { tex: 0.45, kind: 'dabs', scale: 0.7 });
  const bank2 = bank.map(([x, y]) => [x, y + 60]); fillG(ctx, rough(bank2, { amp: 2, seed: 2411 }), '#6E9F57', { tex: 0.45, kind: 'dabs', scale: 0.7 });
  WE.drawGrassTufts(ctx, -160, W + 160, t, gy + 8, 30, 2420, 1.3);
  drawTray(ctx, 560, gy + 150, 1);
  // the same fruit on the tray (lying, crown to the left), with a short stalk and a leaf like the ones on the branch
  strokeG(ctx, [[560 + 104, gy + 92 - 30], [560 + 132, gy + 92 - 44]], 9, '#5C4334', { tex: 0, taper: false });
  drawLeafBig(ctx, 560 + 128, gy + 92 - 44, 70, -0.5, 2440);
  drawPomegranate(ctx, 560, gy + 92, 108, -Math.PI / 2 - 0.25, 7);
  // the stream beneath, in front of the bank (rivers flowing beneath the trees)
  const top = [], bot = [];
  for (let x = -200; x <= W + 200; x += 30) { top.push([x, gy + 300 + Math.sin(x * 0.006) * 10]); bot.push([x, gy + 420 + Math.sin(x * 0.005 + 1) * 12]); }
  fillG(ctx, rough([...top, ...bot.reverse()], { amp: 1.5, seed: 2450 }), '#8FC3C8', { tex: 0.35, dir: 0, scale: 0.6 });
  const RR = rng(2451);
  for (let i = 0; i < 26; i++) { const u = (RR() + t * (0.05 + RR() * 0.03)) % 1; const x = -200 + u * (W + 400), y = gy + 320 + RR() * 80; strokeG(ctx, [[x, y], [x + 50 + RR() * 30, y + (RR() - 0.5) * 3]], 3, RR() < 0.5 ? '#C9E4E4' : '#6FA8AE', { tex: 0, taper: true, alpha: 0.85 }); }
  ctx.restore();
}

// ------------------------------------------------------------------ big foreground blossoms
function drawFlowerBig(ctx, x, y, s, seed, t) {
  const R = rng(seed); const sw = Math.sin(t * 1.2 + seed) * 5 * s;
  const top = [x + sw, y - 150 * s];
  strokeG(ctx, [[x, y + 40 * s], [x + sw * 0.4, y - 60 * s], top], 7 * s, '#3E6A3A', { tex: 0.3, taper: false });
  [[-1, 0.35], [1, 0.55], [-1, 0.75]].forEach(([side, u], i) => drawLeafBig(ctx, lerp(x, top[0], u), lerp(y + 40 * s, top[1], u), 70 * s, side > 0 ? -0.5 : -2.6, seed + 10 + i * 4, '#3F7A45', '#285A36', '#6FA65A'));
  const pr = 26 * s;
  for (let k = 0; k < 5; k++) {
    const a = (k / 5) * TAU + R();
    fillG(ctx, rough(ellipsePts(top[0] + Math.cos(a) * pr * 0.75, top[1] + Math.sin(a) * pr * 0.75, pr * 0.78, pr * 0.62, 18, a), { amp: 0.8, seed: seed + 30 + k }), '#FAF5EA', { tex: 0.35, dir: a, scale: 0.3 });
    fillG(ctx, rough(ellipsePts(top[0] + Math.cos(a) * pr * 0.55 - 3, top[1] + Math.sin(a) * pr * 0.55 + 4, pr * 0.4, pr * 0.28, 12, a), { amp: 0.5, seed: seed + 40 + k }), '#D9D2DE', { tex: 0.25, dir: a, alpha: 0.75 });
  }
  fillG(ctx, rough(ellipsePts(top[0], top[1], pr * 0.32, pr * 0.32, 14), { amp: 0.5, seed: seed + 50 }), '#E2A43A', { tex: 0.25 });
  for (let k = 0; k < 8; k++) { const a = (k / 8) * TAU; fillG(ctx, rough(ellipsePts(top[0] + Math.cos(a) * pr * 0.5, top[1] + Math.sin(a) * pr * 0.5, 2.2 * s, 2.2 * s, 6), { amp: 0.2, seed: seed + 60 + k }), '#C8574F', { tex: 0 }); }
}
function drawBudVine(ctx, x, y, s, seed, t) {
  const sw = Math.sin(t * 1.1 + seed) * 6 * s;
  const pts = crPts([[x, y + 40 * s], [x + 8 * s, y - 120 * s], [x - 6 * s + sw * 0.5, y - 240 * s], [x + sw, y - 330 * s]], false, 8);
  strokeG(ctx, pts, 5 * s, '#3E6A3A', { tex: 0.2, taper: false });
  [0.3, 0.5, 0.7, 0.88].forEach((u, i) => { const p = pts[Math.floor(u * (pts.length - 1))]; drawLeafBig(ctx, p[0], p[1], 46 * s, i % 2 ? -0.4 : -2.7, seed + i * 3, '#3F7A45', '#285A36', '#6FA65A'); if (i % 2) fillG(ctx, rough(ellipsePts(p[0] + (i % 2 ? 18 : -18) * s, p[1] - 10 * s, 7 * s, 10 * s, 12), { amp: 0.4, seed: seed + 20 + i }), '#E7A9B0', { tex: 0.2 }); });
}

// ------------------------------------------------------------------ main
// big foreground flowers (fixed layout; the bee visits them)
const BIGF = (() => { const R2 = rng(91); const out = []; for (let i = 0; i < 10; i++) { const fx = -160 + i * 150 + R2() * 70, fy = 520 + (R2() - 0.5) * 220, sc = 0.8 + R2() * 1.0; if (i % 4 === 1) out.push({ vine: true, fx, fy, s: 1.2 + R2() * 0.4, seed: 1950 + i }); else out.push({ vine: false, fx, fy, sc, seed: 1800 + i * 13 }); } return out; })();
const ftop = (i, t) => { const f = BIGF[i]; return [f.fx + Math.sin(t * 1.2 + f.seed) * 5 * f.sc, f.fy - 150 * f.sc - 6]; };
// "dâru'l-hikmet": hikmet shown through its works at ground level: a bee going flower to flower (no lines from the sky)
const BEE = [[0.7, 'in'], [1.2, 3], [1.7, 3], [2.05, 4], [2.45, 4], [2.95, 6], [3.35, 6], [4.3, 'out']];
function beeAt(t) {
  const pos = (k) => (k === 'in' ? [40, 150] : k === 'out' ? [1420, 230] : ftop(k, t));
  if (t <= BEE[0][0]) return { p: pos('in'), v: 1, sit: 0 };
  for (let i = 0; i < BEE.length - 1; i++) {
    const [ta, ka] = BEE[i], [tb, kb] = BEE[i + 1];
    if (t <= tb) {
      const pa = pos(ka), pb = pos(kb);
      if (ka === kb) return { p: [pa[0] + Math.sin(t * 9) * 2, pa[1] + Math.sin(t * 7) * 1.5], v: 1, sit: 1 };
      const u = E.inOutSine(invlerp(ta, tb, t)), hump = Math.sin(Math.PI * u) * (40 + Math.abs(pb[0] - pa[0]) * 0.12);
      return { p: [lerp(pa[0], pb[0], u) + Math.sin(t * 11) * 3, lerp(pa[1], pb[1], u) - hump + Math.sin(t * 13) * 3], v: Math.sign(pb[0] - pa[0]) || 1, sit: 0 };
    }
  }
  return { p: pos('out'), v: 1, sit: 0 };
}
function drawBee(ctx, t) {
  if (t < 0.6 || t > 4.35) return;
  const { p: [x, y], v, sit } = beeAt(t);
  ctx.save(); ctx.translate(x, y); ctx.scale(2 * v, 2); ctx.rotate(sit ? 0.12 : -0.08);
  const flap = sit ? 0.55 + 0.1 * Math.sin(t * 20) : 0.35 + 0.65 * Math.abs(Math.sin(t * 70));
  [[-4, -12, -0.5], [4, -13, -0.25]].forEach(([wx, wy, a], i) => fillG(ctx, rough(ellipsePts(wx, wy, 13, 8 * flap, 14, a), { amp: 0.3, seed: 2100 + i }), '#F4F2EC', { tex: 0, alpha: 0.62 }));
  const body = rough(ellipsePts(0, 0, 16, 10.5, 18), { amp: 0.4, seed: 2110 });
  fillG(ctx, body, '#E1A63B', { tex: 0.25, scale: 0.2 });
  ctx.save(); ctx.clip(body);
  [-6, 3].forEach((bx, i) => fillG(ctx, rough(rectPts(bx - 2.6, -12, 5.2, 24), { amp: 0.3, seed: 2120 + i }), '#3A2C22', { tex: 0 }));
  fillG(ctx, rough(ellipsePts(-11, 0, 6, 9, 10), { amp: 0.2, seed: 2125 }), '#3A2C22', { tex: 0 });
  ctx.restore();
  fillG(ctx, rough(ellipsePts(16, -1, 6.5, 6.5, 12), { amp: 0.2, seed: 2130 }), '#3A2C22', { tex: 0 });
  strokeG(ctx, [[19, -6], [24, -13]], 1.6, '#3A2C22', { tex: 0, taper: true });
  ctx.restore();
}

function eternityRing() {} // removed under the rules (no ornate rings); kept as a no-op for drawFruit
let STONE_P = null;
function stoneRest() { if (!STONE_P) { const h = jointsAt(STONE_REL - 0.001).handN; STONE_P = [h[0] + 6, h[1] + 18]; } return STONE_P; }
function drawStone(ctx, x, y, s = 1) {
  fillG(ctx, rough(ellipsePts(x, y - 14 * s, 30 * s, 18 * s, 18), { amp: 1, seed: 7001 }), '#8C8780', { tex: 0.4, scale: 0.3 });
  fillG(ctx, rough(ellipsePts(x + 8 * s, y - 20 * s, 14 * s, 8 * s, 12), { amp: 0.6, seed: 7002 }), '#ABA69E', { tex: 0.3 });
  fillG(ctx, rough(ellipsePts(x - 6 * s, y - 8 * s, 18 * s, 6 * s, 12), { amp: 0.6, seed: 7003 }), '#6E6A64', { tex: 0.3, alpha: 0.8 });
}
function drawPath(ctx, x0, x1) {
  // a beaten earth path through the world garden (continues towards the cemetery)
  const a = Math.max(x0, -600), b = Math.min(x1, 2900); if (b <= a) return;
  const top = [], bot = [];
  for (let x = a - 30; x <= b + 30; x += 24) { top.push([x, 12 + noise1(x * 0.01, 77) * 4]); bot.push([x, 48 + noise1(x * 0.012, 78) * 5]); }
  fillG(ctx, rough([...top, ...bot.reverse()], { amp: 1.2, seed: 7010 }), '#C9AE84', { tex: 0.45, kind: 'dabs', scale: 0.6 });
}
// a deed: a simple, modest point of light (concept symbol, not magic)
function deedLight(ctx, x, y, r, a = 1, t = 0, seed = 0) {
  if (a <= 0.01) return;
  // one soft warm falloff (no rings, no flicker, no sparkle) and a small core
  r *= 1 + 0.035 * Math.sin(t * 1.3 + seed * 1.7);
  const g = ctx.createRadialGradient(x, y, 0, x, y, r * 3.2);
  g.addColorStop(0, css('#F4CF7E', 0.5 * a)); g.addColorStop(0.35, css('#F4CF7E', 0.22 * a)); g.addColorStop(1, css('#F4CF7E', 0));
  ctx.save(); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 3.2, 0, TAU); ctx.fill(); ctx.restore();
  fillG(ctx, rough(ellipsePts(x, y, r, r, 14), { amp: 0.4, seed: 570 + seed }), '#FFF3D2', { tex: 0, alpha: a });
}

// ------------------------------------------------------------------ deeds' lights: positions over time (world coordinates)
// the grave in berzah: lights rest on the back-row grave (drawn inside the cemetery so the rows in front occlude naturally)
const BZ = Z.ZONE.berzah;
const GRAVE_SPOTS = Z.GRAVE_REST;   // on the fresh mound in the back row (index 0 always on)
// the garden: low on the bank in front of the trees (never in the trees, never in the sky)
const GSPOT = (() => { const R = rng(6800); return Array.from({ length: 16 }, (_, i) => [Z.ZONE.ahiret - 600 + i * 78 + (R() - 0.5) * 50, -8 + R() * 42]); })();
// the triptych's multiplied lights in the garden: a loose cluster on the bank around the panel centre (all inside the panel)
const GSPOT2 = (() => { const R = rng(6900); return Array.from({ length: 13 }, (_, i) => [Z.ZONE.ahiret - 260 + i * 36 + (R() - 0.5) * 22, -6 + R() * 38]); })();
// the service's deeds: small lights where the water met the soil. They do not fly anywhere (no orbs drifting through the
// cemetery): the camera moves on, and the same small light is simply found resting on the grave and on the garden bank.
const DEEDS = [[SAP[0] - 30, 12], [SAP[0] - 2, 16], [SAP[0] + 26, 13]];
let camRef = null;
function screenToWorld(cam, sx, sy) { return [cam.x + (sx - W / 2) / cam.z, cam.y + (sy - H / 2) / cam.z]; }
function worldLights(t, cam) {
  const L = [];   // [x, y, r, alpha, seed, restsOnGrave]
  DEEDS.forEach(([x, y], i) => {
    const appear = smooth(invlerp(T.amal1 - 0.12 + i * 0.09, T.amal1 + 0.3 + i * 0.09, t)) * (t < 10.6 ? 1 : 0);   // only in the first world visit
    if (appear > 0) L.push([x, y, 13, appear, i, false]);
  });
  L.push([GRAVE_SPOTS[0][0], GRAVE_SPOTS[0][1], 12, 1, 3, true]);
  L.push([GSPOT[6][0], GSPOT[6][1], 12, 1, 4, false], [GSPOT[9][0], GSPOT[9][1], 12, 1, 5, false]);
  // shot C: the deed of removing harm from the path; its light at the spot, then in berzah (x3) and in âhiret (x13)
  const ck = smooth(invlerp(11.72, 11.95, t)) * (t < 15.6 ? 1 : 0);
  if (ck > 0) L.push([SEED[0], SEED[1] + 2, 12, ck, 50, false]);   // stays on the cleared spot (seen in the world panel)
  const tGb = [T.berzah2 + 0.05, T.meyve - 0.02, T.meyve + 0.16];
  for (let k = 0; k < 3; k++) { const a = smooth(invlerp(tGb[k], tGb[k] + 0.22, t)) * (t < 15.6 ? 1 : 0); if (a > 0) L.push([GRAVE_SPOTS[1 + k][0], GRAVE_SPOTS[1 + k][1], 11, a, 60 + k, true]); }
    for (let k = 0; k < 13; k++) { const t0 = k === 0 ? T.ahiret2 + 0.05 : T.meyve + 0.05 + (k - 1) * 0.04; const a = smooth(invlerp(t0, t0 + 0.2, t)); if (a > 0) L.push([GSPOT2[k][0], GSPOT2[k][1], 10 + (k % 3), a, 70 + k, false]); }
  return L;
}

// ------------------------------------------------------------------ camera (world views; cuts are step keys)
let CAM = null;
const TRI_END = T.madem + 0.7;               // the garden panel has opened to the full frame
const GRAVE_CAM = [2272, -252];  // berzah framing: the fresh grave where the light rests (Z.GRAVE_REST)
const STEP = (u) => (u > 0 ? 1 : 0);
function buildCam() {
  const fc = (F, z) => ({ x: F[0] - (560 - 540) / z, y: F[1] - (860 - 960) / z, z });
  CAM = [
    { t: 0.0, x: 650, y: -262, z: 0.95 },
    { t: 1.6, x: 650, y: -242, z: 1.0, ease: E.inOutSine },
    { t: 3.2, x: 720, y: -190, z: 1.22, ease: E.inOutCubic },
    { t: 4.6, x: 720, y: -196, z: 1.22, ease: E.inOutSine },
    { t: 6.4, x: 712, y: -214, z: 1.12, ease: E.inOutSine },
    // "buradaki a'mâl ve hizmetlerin": hold on him and the small lights on the wet soil (slow drift)
    { t: 8.6, x: 760, y: -206, z: 1.2, ease: E.inOutSine },
    // "ücretleri berzahta": cut to the cemetery, framed on the grave where a light rests; slow push-in
    { t: 8.6001, x: GRAVE_CAM[0], y: GRAVE_CAM[1], z: 1.18, ease: STEP },
    { t: 9.3, x: GRAVE_CAM[0] + 8, y: GRAVE_CAM[1] + 6, z: 1.28, ease: E.inOutSine },
    // "ve âhirettedir": cut to the garden; slow push-in towards the bank
    { t: 9.3001, x: Z.ZONE.ahiret + 40, y: -250, z: 1.04, ease: STEP },
    { t: 10.6, x: Z.ZONE.ahiret + 50, y: -236, z: 1.12, ease: E.inOutSine },
    { t: 10.6001, x: 700, y: -170, z: 1.3, ease: STEP },
    { t: 11.86, x: 704, y: -174, z: 1.32, ease: E.inOutSine },
    // 11.86 … TRI_END: triptych (screen space); then the âhiret full view (matches the expanded panel exactly)
    { t: TRI_END, x: Z.ZONE.ahiret, y: -280, z: 1.0, ease: STEP },
    { t: 18.05, x: Z.ZONE.ahiret + 40, y: -250, z: 1.1, ease: E.inOutSine },
    { t: 18.0501, x: 640, y: -196, z: 1.16, ease: STEP },
    { t: 20.3, x: 640, y: -190, z: 1.2, ease: E.inOutSine },
    { t: 24.6, x: 620, y: -182, z: 1.3, ease: E.inOutSine },
  ];
}
const camWorld = (t) => camAt(CAM, t);
const CUTS = [];   // hard cuts only (a dissolve would put a see-through man inside the garden)

// ------------------------------------------------------------------ the world painting at a given camera (used full-screen and inside panels)
function drawWorld(ctx, t, cam, opts = {}) {
  applyCam(ctx, cam);
  Z.setCamX(cam.x);
  if (opts.offset) { const m = ctx.getTransform(); ctx.setTransform(m.a, m.b, m.c, m.d, m.e + opts.offset[0], m.f + opts.offset[1]); }
  const hw = W / 2 / cam.z, hh = H / 2 / cam.z;
  const x0 = cam.x - hw - 20, x1 = cam.x + hw + 20, y0 = cam.y - hh - 20, y1 = cam.y + hh + 20;
  Z.drawSkyH(ctx, x0, x1, y0, y1);
  const inWorld = x0 < 1900, inBerzah = x1 > 1400 && x0 < 3200, inAhiret = x1 > 2900;
  const zw = Z.weights();
  if (inWorld && zw[0] > 0.01) {
    ctx.save(); ctx.globalAlpha *= zw[0];
    const cd = t * 6;
    if (!opts.noClouds) { WE.drawCloud(ctx, 700 + cd, -940, 360, 110, 11); WE.drawCloud(ctx, 1020 + cd * 0.7, -620, 280, 90, 12); WE.drawCloud(ctx, 110 + cd * 0.5, -520, 210, 66, 13); }
    WE.drawHills(ctx, x0, Math.min(x1, 1700), cam.y, t);
    ctx.restore();
  }
  Z.drawGroundH(ctx, x0, x1);
  drawPath(ctx, x0, x1);
  const lr = opts.panel ? Math.max(1, 0.99 / cam.z) : 1;
  const lights = opts.noLights ? [] : worldLights(t, opts.lightCam || cam);
  if (inBerzah) Z.drawCemetery(ctx, Z.ZONE.berzah, t, x0, x1, (row) => { if (row === 0) for (const [x, y, r, a, sd, g] of lights) if (g) deedLight(ctx, x, y, r * lr, a, t, sd); });
  if (inAhiret) Z.drawGarden(ctx, Z.ZONE.ahiret, t, x0, x1);
  if (inWorld) {
    WE.drawSapling(ctx, SAP[0], SAP[1], 0.8, t);
    if (t > 9) drawWateringCan(ctx, CAN_REST[0], CAN_REST[1], 0, 0.95);
    // the stone on the path (shot C: removed)
    if (t < 11.25) drawStone(ctx, SEED[0], SEED[1] + 4);
    else if (t >= STONE_REL) { const P = stoneRest(); drawStone(ctx, P[0], P[1], 0.9); }
    drawManAndProps(ctx, t);
    WE.drawGrassTufts(ctx, x0, Math.min(x1, 1700), t, 34, 30, 40, 1);
    const R = rng(77);
    for (let i = 0; i < 10; i++) { const fx = lerp(x0 + 30, x1 - 30, R()); if (fx > 430 && fx < 1000 || fx > 1600) continue; WE.drawFlowerSmall(ctx, fx, 60 + R() * 70, 1.1, R() < 0.6 ? '#FBF3E4' : '#F2C7C0', '#E8B33E', 780 + i, t); }
    const fgA = opts.panel ? (opts.fg ?? 0) : 1;
    if (fgA > 0.01) { ctx.save(); ctx.globalAlpha *= fgA; BIGF.forEach((f) => (f.vine ? drawBudVine(ctx, f.fx, f.fy + 40, f.s, f.seed, t) : drawFlowerBig(ctx, f.fx, f.fy, f.sc, f.seed, t))); drawBee(ctx, t); ctx.restore(); }
  }
  // deeds' lights
  for (const [x, y, r, a, sd, g] of lights) if (!g) deedLight(ctx, x, y, r * lr, a, t, sd);
  // hüzün: a cool wash while he accepts it sorrowfully (the light in his hands stays warm)
  const sadK = smooth(invlerp(T.mahzunane, T.mahzunane + 0.9, t)) * (1 - smooth(invlerp(23.9, 24.5, t)));
  if (sadK > 0 && !opts.panel) {
    const m = ctx.getTransform();
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = 0.28 * sadK; ctx.fillStyle = '#8FA3C4'; ctx.fillRect(0, 0, W, H); ctx.restore();
    ctx.setTransform(m);
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

// ------------------------------------------------------------------ "neticeleri dünyada istememek … verilse de": a neighbour brings a covered bread basket
// (the worldly return of his service — gratitude, a gift; guide C2-4/5). He declines (open palm, hand on chest); it is given
// anyway and he accepts it with lowered head. No light, nothing from the sky.
const NB_COL = { shirt: '#C9CFD2', shirtShade: '#A7AFB4', vest: '#59654B', vestShade: '#47513C', trousers: '#4D433A', trousersShade: '#3D352E', hair: '#3B3431', skin: '#C99A78', skinShade: '#B08262' };
const NB_X0 = 1230, NB_D1 = 330, NB_D2 = 490;   // walk distances end with both feet planted (gait phase ≈ 0.03 / 0.53)
const NB_T = { w1a: 18.2, w1b: 19.0, w2a: T.verilse - 0.05, w2b: T.verilse + 0.45, give0: T.verilse + 0.42, give1: T.verilse + 0.78, free: T.verilse + 1.15 };
function nbDist(t) {
  if (t < NB_T.w1b) return NB_D1 * E.outSine(invlerp(NB_T.w1a, NB_T.w1b, t));
  if (t < NB_T.w2a) return NB_D1;
  return lerp(NB_D1, NB_D2, E.inOutSine(invlerp(NB_T.w2a, NB_T.w2b, t)));
}
function neighbourState(t) {
  const d = nbDist(t), x = NB_X0 - d;
  const wp = walkPose(d, { size: SIZE, x0: NB_X0, facing: -1, ground: () => 0, stride: 0.34, lean: 0.03 });
  // after the last step he brings his feet together (each foot lifts while it moves; the hip stays)
  const ks = E.inOutSine(invlerp(NB_T.w2b + 0.05, NB_T.w2b + 0.45, t));
  if (ks > 0) {
    const sN = [x - 22, 0], sF = [x + 18, 0], lN = wp.legN.ik, lF = wp.legF.ik;
    const mv = (a, b, kk) => [lerp(a[0], b[0], kk), lerp(a[1], b[1], kk) - (Math.abs(a[0] - b[0]) > 14 ? Math.sin(Math.PI * kk) * 20 : 0)];
    wp.legN = { ik: mv(lN, sN, smooth(clamp(ks * 2))), ft: 0 };
    wp.legF = { ik: mv(lF, sF, smooth(clamp(ks * 2 - 1))), ft: 0 };
    wp.torso = lerp(wp.torso, 0.01, ks);
    wp.hip = [wp.hip[0], lerp(wp.hip[1], hipY(), ks)];   // stands up straight once the feet are together
  }
  const hip = wp.hip || [x, hipY()];
  // basket held in front at waist height; a small offering push while he declines
  const offer = 22 * env(t, NB_T.w1b - 0.1, T.gerektir + 0.1, 0.35, 0.4);
  const B = [x - 0.2 * SIZE - offer, hipY() - 0.03 * SIZE];
  const hold = { ...wp, armN: { ik: [B[0] + 30, B[1] - 6], bend: 1, hand: 'grip' }, armF: { ik: [B[0] + 16, B[1] - 2], bend: 1, hand: 'grip' } };
  let pose = hold;
  if (t > NB_T.give1) {
    const k = E.inOutSine(invlerp(NB_T.give1, NB_T.free, t));
    const relaxed = { ...wp, armN: { sh: -0.06, el: 0.16, wr: 0.05, hand: 'relaxed' }, armF: { sh: 0.05, el: 0.2, wr: 0.05, hand: 'relaxed' } };
    const a = resolveArms({ ...hold, hip }, SIZE, -1), b = resolveArms({ ...relaxed, hip }, SIZE, -1);
    pose = { ...wp, armN: mixPose(a, b, k).armN, armF: mixPose(a, b, k).armF };
  }
  const nod = 0.16 * env(t, NB_T.free + 0.1, NB_T.free + 0.9, 0.3, 0.4);
  pose = { ...pose, neck: (pose.neck ?? 0) + nod };
  return { pose, B };
}
function basketAt(t, j, nb) {
  const mine = [inHands(j)[0] - 2, inHands(j)[1] - 8];
  if (t < NB_T.give0) return nb.B;
  if (t > NB_T.give1) return mine;
  return [lerp(nb.B[0], mine[0], E.inOutSine(invlerp(NB_T.give0, NB_T.give1, t))), lerp(nb.B[1], mine[1], E.inOutSine(invlerp(NB_T.give0, NB_T.give1, t)))];
}
function drawBasket(ctx, x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  // wicker body
  const body = rough([[-60, -4], [60, -4], [47, 58], [-47, 58]], { amp: 0.8, seed: 2501 });
  fillG(ctx, body, '#B88A50', { tex: 0.4, dir: 0, scale: 0.3 });
  ctx.save(); ctx.clip(body);
  for (let k = 0; k < 7; k++) strokeG(ctx, [[-62, 4 + k * 8.5], [62, 4 + k * 8.5]], 2.2, '#8E6538', { tex: 0, taper: false, alpha: 0.7 });
  for (let k = -6; k <= 6; k++) strokeG(ctx, [[k * 9.5, -4], [k * 7.6, 60]], 1.4, '#9C7444', { tex: 0, taper: false, alpha: 0.45 });
  fillG(ctx, rough([[-60, 30], [60, 30], [47, 58], [-47, 58]], { amp: 0.5, seed: 2502 }), '#8E6538', { tex: 0.2, alpha: 0.35 });
  ctx.restore();
  fillG(ctx, rough(ellipsePts(0, -4, 63, 11, 30), { amp: 0.6, seed: 2503 }), '#A57943', { tex: 0.3 });
  // a loaf peeking at one side, then the cream cloth over the top
  fillG(ctx, rough(ellipsePts(34, -14, 26, 15, 18, -0.2), { amp: 0.6, seed: 2504 }), '#D29A55', { tex: 0.3 });
  strokeG(ctx, [[24, -22], [32, -8]], 2, '#A8733A', { tex: 0, taper: true }); strokeG(ctx, [[36, -24], [44, -10]], 2, '#A8733A', { tex: 0, taper: true });
  const cloth = rough(crPts([[-58, -2], [-46, -22], [-14, -30], [16, -24], [22, -6], [8, 12], [-20, 16], [-50, 8]], true, 6), { amp: 0.6, seed: 2505 });
  fillG(ctx, cloth, '#F1E9D6', { tex: 0.3, dir: 0.3, scale: 0.3 });
  strokeG(ctx, [[-40, -14], [-20, -4], [-6, 8]], 2.2, '#D9CDB4', { tex: 0, taper: true }); strokeG(ctx, [[-22, -26], [-8, -12]], 2, '#D9CDB4', { tex: 0, taper: true });
  ctx.restore();
}
function drawManAndProps(ctx, t) {
  const st = manState(t);
  const nb = t > 18.0 && t < CU_T0 ? neighbourState(t) : null;
  if (nb) drawMan(ctx, nb.pose, { size: SIZE, facing: -1, col: NB_COL, seed: 21 });
  const j = drawMan(ctx, st.pose, { size: SIZE });
  if (nb) { const B = basketAt(t, j, nb); drawBasket(ctx, B[0], B[1], 0.95); }
  if (st.can) {
    const ang = -0.05 + 0.58 * E.inOutQuad(invlerp(3.3, 3.56, t)) - 0.58 * E.inOutQuad(invlerp(4.1, 4.4, t));
    const tip = drawWateringCan(ctx, j.wristN[0] + 4, j.wristN[1] - 2, ang, 0.95);
    drawWater(ctx, tip, [SAP[0] - 22, SAP[1] - 26], env(t, 3.48, 4.16, 0.08, 0.15), t);
  }
  if (st.stoneInHand) drawStone(ctx, j.handN[0] + 6, j.handN[1] + 18, 0.9);
}
let SK = null;
const SKX = MAN_X2 + 340, SKS = 0.6, SKG = -150;  // card centre x, sketch scale, card ground y   // the hypothetical reaction lives on its own paper card beside him (clearly a drawing, not a double)
function drawSketch(ctx, pose, alpha, wipe) {
  if (!SK) SK = [new OffscreenCanvas(W, H), new OffscreenCanvas(W, H), new OffscreenCanvas(W, H)];
  const [A, B, C] = SK; const a = A.getContext('2d'), b = B.getContext('2d'), c = C.getContext('2d');
  [a, b, c].forEach((g) => { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, W, H); });
  a.setTransform(ctx.getTransform()); a.translate(SKX, SKG - 200); a.rotate(-0.05); a.translate(-SKX, -(SKG - 200)); drawMan(a, pose, { size: SIZE * SKS, seed: 13 }); a.setTransform(1, 0, 0, 1, 0, 0);
  // outline: dilate the silhouette in dark graphite, cut the inside out
  b.fillStyle = '#5C5650'; b.fillRect(0, 0, W, H); b.globalCompositeOperation = 'destination-in'; b.drawImage(A, 0, 0); b.globalCompositeOperation = 'source-over';
  for (const [dx, dy] of [[3, 0], [-3, 0], [0, 3], [0, -3], [2, 2], [-2, 2], [2, -2], [-2, -2]]) c.drawImage(B, dx, dy);
  c.globalCompositeOperation = 'destination-out'; c.drawImage(A, 0, 0); c.globalCompositeOperation = 'source-over';
  // pale paper fill inside
  b.globalCompositeOperation = 'source-over'; b.clearRect(0, 0, W, H); b.fillStyle = '#EFE8D8'; b.fillRect(0, 0, W, H); b.globalCompositeOperation = 'destination-in'; b.drawImage(A, 0, 0); b.globalCompositeOperation = 'source-over';
  const m = ctx.getTransform();
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (wipe > 0) { const r = new Path2D(); r.rect(lerp(0, W, wipe), 0, W, H); ctx.clip(r); }
  // the card (paper, pencil border, a pencil ground line)
  ctx.setTransform(m);
  ctx.translate(SKX, SKG - 200); ctx.rotate(-0.05); ctx.translate(-SKX, -(SKG - 200));
  const card = rough(rectPts(SKX - 118, SKG - 470, 236, 500), { amp: 1.2, seed: 2201 });
  ctx.save(); ctx.globalAlpha = alpha * 0.96; ctx.shadowColor = 'rgba(40,30,20,0.18)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 6;
  fillG(ctx, card, '#F4EEE1', { tex: 0.25, kind: 'dabs', scale: 0.6 }); ctx.restore();
  ctx.save(); ctx.globalAlpha = alpha * 0.8; ctx.lineWidth = 3; ctx.strokeStyle = '#6B645C'; ctx.stroke(card); ctx.restore();
  strokeG(ctx, [[SKX - 90, SKG + 3], [SKX + 90, SKG + 5]], 2.5, '#6B645C', { tex: 0, taper: true, alpha: alpha * 0.8 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = alpha * 0.12; ctx.drawImage(B, 0, 0); ctx.globalAlpha = alpha * 0.95; ctx.drawImage(C, 0, 0);
  ctx.restore();
}
function drawHoverAndGive(ctx, t) {
  // "dünyada … istememek": a result comes near within reach (from the right); he declines it; it goes back.
  const HOV = [MAN_X2 + 255, hipY() - 0.2 * SIZE];
  if (t > T.dunyada - 0.2 && t < T.verilse) {
    const inn = E.outCubic(invlerp(T.dunyada - 0.2, T.dunyada + 0.45, t)), back = E.inOutCubic(invlerp(T.gerektir - 0.15, T.gerektir + 0.75, t));
    const x = lerp(HOV[0] + 520, HOV[0], inn) + back * 620, y = HOV[1] + Math.sin(t * 2.2) * 6;
    deedLight(ctx, x, y, 11, 1, t, 91);
  }
  const u = invlerp(T.verilse - 0.05, T.verilse + 0.65, t);
  if (u > 0 && u < 1) {
    const F = inHands(jointsAt(T.verilse + 0.65)), e = E.inOutSine(u);
    deedLight(ctx, lerp(F[0] + 620, F[0], e), lerp(F[1] - 60, F[1], e) - Math.sin(Math.PI * e) * 30, 11, 1, t, 92);
  }
}

// ------------------------------------------------------------------ triptych: dünya · berzah · âhiret side by side (11.86 … 16.9)
const PANELS = (() => { const m = 40, g = 24, pw = Math.floor((W - 2 * m - 2 * g) / 3), ph = 1150, y = 150; return [0, 1, 2].map((i) => ({ x: m + i * (pw + g), y, w: pw, h: ph })); })();
const PCAM0 = [{ x: 600, y: -200, z: 0.7 }, { x: GRAVE_CAM[0] + 10, y: -200, z: 0.7 }, { x: Z.ZONE.ahiret - 60, y: -200, z: 0.7 }];   // world panel excludes the sapling
let PCAM = PCAM0;
const pcamAt = (t) => { const k = 1 + 0.06 * E.inOutSine(invlerp(12.4, TRI_END, t)); return PCAM0.map((c) => ({ ...c, z: c.z * k })); };   // a slow push-in keeps the board alive
let PBUF = null;
function panelPaint(ctx, t, rect, cam, k = 1, extra = {}) {
  if (!PBUF) PBUF = new OffscreenCanvas(W, H);
  const g = PBUF.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H);
  // render the world so that cam centre maps to the rect centre
  const off = [rect.x + rect.w / 2 - W / 2, rect.y + rect.h / 2 - H / 2];
  drawWorld(g, t, cam, { offset: off, panel: true, ...extra });
  ctx.save(); ctx.globalAlpha *= k;
  const clip = rough(rectPts(rect.x, rect.y, rect.w, rect.h, 18), { amp: 1.5, seed: 7100 + (rect.x | 0) });
  ctx.save(); ctx.clip(clip); ctx.drawImage(PBUF, 0, 0); ctx.restore();
  // painted frame
  ctx.lineWidth = 5; ctx.strokeStyle = `rgba(92,78,60,${(0.55 * (extra.frameA ?? 1)).toFixed(3)})`; ctx.stroke(clip);
  ctx.restore();
}
const toPanel = (i, wx, wy, rect = PANELS[i], cam = PCAM[i]) => [rect.x + rect.w / 2 + (wx - cam.x) * cam.z, rect.y + rect.h / 2 + (wy - cam.y) * cam.z];
function drawTriptych(ctx, t) {
  PCAM = pcamAt(t);
  const bg = new Path2D(); bg.rect(0, 0, W, H);
  fillG(ctx, bg, '#EADFC8', { tex: 0.35, kind: 'dabs', scale: 0.9 });
  const shrink = E.inOutCubic(invlerp(11.86, 12.2, t));
  const expand = E.inOutCubic(invlerp(T.madem, TRI_END, t));
  // left panel grows out of the full frame (the big foreground flowers fade as it shrinks)
  const full = { x: 0, y: 0, w: W, h: H };
  const lr = { x: lerp(full.x, PANELS[0].x, shrink), y: lerp(full.y, PANELS[0].y, shrink), w: lerp(full.w, PANELS[0].w, shrink), h: lerp(full.h, PANELS[0].h, shrink) };
  const lcam = { x: lerp(704, PCAM[0].x, shrink), y: lerp(-174, PCAM[0].y, shrink), z: Math.exp(lerp(Math.log(1.32), Math.log(PCAM[0].z), shrink)) };
  const fade = 1 - smooth(invlerp(T.madem, T.madem + 0.4, t));
  if (fade > 0.01) panelPaint(ctx, t, lr, lcam, fade, { fg: 1 - smooth(invlerp(11.86, 12.05, t)), frameA: shrink });
  const inK = smooth(invlerp(12.0, 12.3, t));
  if (inK > 0 && fade > 0.01) panelPaint(ctx, t, { ...PANELS[1], y: PANELS[1].y + (1 - inK) * 60 }, PCAM[1], inK * fade);
  // right panel: appears, later opens to the full frame (âhiret with its lights)
  const inR = smooth(invlerp(12.12, 12.42, t));
  if (inR > 0) {
    const r0 = { ...PANELS[2], y: PANELS[2].y + (1 - inR) * 60 };
    const rr = { x: lerp(r0.x, 0, expand), y: lerp(r0.y, 0, expand), w: lerp(r0.w, W, expand), h: lerp(r0.h, H, expand) };
    const rc = { x: lerp(PCAM[2].x, Z.ZONE.ahiret, expand), y: lerp(PCAM[2].y, -280, expand), z: Math.exp(lerp(Math.log(PCAM[2].z), Math.log(1.0), expand)) };
    panelPaint(ctx, t, rr, rc, inR, { frameA: 1 - expand });
  }
}

// ------------------------------------------------------------------ infographic: lasting vs. spent (29.1 … 35.6)
// The lights sit on the ground strips of the painted panels (the garden bank / the world path), never in a tree or in the sky.
const LIGHT0 = [150, 772], LIGHT1 = [635, 1240];   // LIGHT1 = the sapling's wet soil in the world panel (the place of the deed)
const TOPCAM = { x: Z.ZONE.ahiret + 260, y: -250, z: 0.5 }, LOWCAM = { x: 700, y: -250, z: 0.55 };
function drawInfographic(ctx, t, k) {
  ctx.save(); ctx.globalAlpha *= k;
  const bg = new Path2D(); bg.rect(0, 0, W, H);
  fillG(ctx, bg, '#EADFC8', { tex: 0.35, kind: 'dabs', scale: 0.9 });
  // upper row: a calm band of the garden (no lights of its own), the lasting light on its bank
  const top = { x: 60, y: 430, w: 960, h: 420 };
  panelPaint(ctx, 17.6, top, TOPCAM, 0.55 * smooth(invlerp(29.0, 29.6, t)), { noLights: true });
  const [lx, ly] = LIGHT0;
  // "bu dünyada … yemek": the same light is taken out of the garden row and appears in the world row (a swap, nothing flies);
  // at "kâr-ı akıl değildir" the lasting one comes back, emphasised
  const away = smooth(invlerp(T.bu2, T.bu2 + 0.45, t)) * (1 - smooth(invlerp(T.kari - 0.05, T.kari + 0.45, t)));
  const ext = E.inOutCubic(invlerp(T.baki - 0.05, T.baki + 0.9, t));
  if (ext > 0) {
    const x1 = lerp(lx + 30, W + 80, ext);
    ctx.save(); ctx.globalAlpha *= 1 - away;
    strokeG(ctx, [[lx + 30, ly], [x1, ly]], 13, '#9C7330', { tex: 0, taper: false });
    strokeG(ctx, [[lx + 30, ly - 3], [x1, ly - 3]], 5, '#E2BC6A', { tex: 0, taper: false });
    for (let i = 0; i < 24; i++) { const px = lx + 80 + i * 44 - ((t * 36) % 44); if (px > x1 - 12 || px < lx + 60) continue; fillG(ctx, rough(ellipsePts(px, ly, 6, 6, 10), { amp: 0.3, seed: 7200 + i }), '#F3D58C', { tex: 0 }); }
    for (let c = 0; c < 2; c++) { const cx = W - 70 + c * 26 - ((t * 20) % 26); if (ext < 0.95) break; strokeG(ctx, [[cx - 12, ly - 16], [cx, ly], [cx - 12, ly + 16]], 5, '#9C7330', { tex: 0, taper: false, alpha: 0.8 }); }
    ctx.restore();
    if (away > 0.01) { for (let x = lx + 34; x < x1; x += 30) strokeG(ctx, [[x, ly], [Math.min(x + 16, x1), ly]], 5, '#9C9285', { tex: 0, taper: false, alpha: 0.85 * away }); }
  }
  deedLight(ctx, lx, ly, 26, 1 - 0.78 * away, t, 96);
  // lower row: "bu dünyada … fâni bir surette": the same light on the world's path; its line is short; it dims and goes out
  const vk = smooth(invlerp(T.bu2 - 0.15, T.bu2 + 0.3, t)) * (1 - 0.65 * smooth(invlerp(T.degildir - 0.05, T.degildir + 0.4, t)));
  if (vk > 0) {
    const R = { x: 60, y: 900, w: 960, h: 380 };
    panelPaint(ctx, 6.0, R, LOWCAM, vk * 0.75, { noLights: true, noClouds: true });
    const [bx, by] = LIGHT1;
    const appear = smooth(invlerp(T.bu2, T.bu2 + 0.45, t));
    const gone = smooth(invlerp(T.yemek, T.yemek + 0.4, t));
    const len = 150 * E.inOutCubic(invlerp(T.fani, T.fani + 0.5, t));
    if (len > 2) { strokeG(ctx, [[bx + 30, by], [bx + 30 + len, by]], 11, '#8E8172', { tex: 0, taper: false, alpha: vk * (1 - gone) }); strokeG(ctx, [[bx + 30 + len, by - 18], [bx + 30 + len, by + 18]], 5, '#8E8172', { tex: 0, taper: false, alpha: vk * (1 - gone) }); }
    if (appear > 0) deedLight(ctx, bx, by, 26 * (1 - 0.5 * gone), vk * appear * (1 - gone), t, 97);
  }
  // "kâr-ı akıl değildir": the lasting line is emphasised
  const em = env(t, T.kari, 35.6, 0.3, 0.1);
  if (em > 0 && ext > 0) strokeG(ctx, [[lx + 30, ly], [W + 80, ly]], 13 + 6 * em, '#D9A441', { tex: 0, taper: false, alpha: 0.55 * em });
  ctx.restore();
}

// ------------------------------------------------------------------ main
export async function init() { buildCam(); }
let CUTBUF = null;
const CU_T0 = 24.62;   // cut to the Cennet close-up (just before 'çünkü')
function drawWorldWithCuts(ctx, t) {
  drawWorld(ctx, t, camWorld(t));
  for (const [tc, d] of CUTS) {
    if (t >= tc && t < tc + d) {
      if (!CUTBUF) CUTBUF = new OffscreenCanvas(W, H);
      const g = CUTBUF.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
      drawWorld(g, t, camWorld(tc - 0.0002));
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1 - smooth((t - tc) / d); ctx.drawImage(CUTBUF, 0, 0); ctx.restore();
    }
  }
}
export function draw(ctx, t) {
  const triK = t >= 11.86 && t < TRI_END;
  const cuOut = smooth(invlerp(28.85, 29.25, t));
  const cuK = t < CU_T0 ? 0 : (t < 28.85 ? 1 : 1 - cuOut);   // hard cut in (no dissolve of the man into Cennet)
  const infK = smooth(invlerp(28.85, 29.25, t));
  if (triK) { ctx.setTransform(1, 0, 0, 1, 0, 0); drawTriptych(ctx, t); }
  else if (t < CU_T0) drawWorldWithCuts(ctx, t);
  if (cuK > 0) {
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = cuK;
    drawCloseup(ctx, t, 1);
    ctx.restore();
  }
  if (infK > 0) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    drawInfographic(ctx, t, infK);
  }
}
