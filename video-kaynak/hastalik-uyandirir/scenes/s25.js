// S25 — "Ondan şekva değil belki bu cihette ona teşekkür etmek," (105.60–110.50)
// Oda, şafak (mood 0.5→0.8: oda ısınır, pencerede şafak). Adam yatakta doğrulmuş oturuyor.
// Şikâyet ve onun reddi yalnız davranışla (başın üstünde bulut/simge YOK): 106.16 "Ondan": kaşlarını çatar, yakın eli
// yorganın üstünde yumruk olur; 106.52 "şekva": iç çeker, başını iki yana sallar; 106.98 "değil": yüzü ve omuzları
// gevşer, eli açılır.
// 107.74 "belki bu cihette": başını pencereye ve saksıya çevirir (sıradan sabah ışığı sahne boyunca vardır). 109.0 "ona teşekkür etmek":
// elini kalbine koyar, gözleri kapalı sakin bir gülümseme; pervazdaki saksıda çiçekler sırayla açar.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const B = require('./_s19_bed');
const { seg, E, lerp, clamp, rgba, mix, TAU, rng } = C;
const d = C.deg;

const T_ONDAN = 106.16, T_SEKVA = 106.52, T_DEGIL = 106.98, T_BELKI = 107.74, T_ONA = 109.0;
const REST = Object.assign({}, B.SIT);

function manState(t) {
  let q = Object.assign({ up: 1 }, REST);
  q.head = d(6); q.eye = 0.9; q.brow = 0.2; q.mouth = -0.05;
  // "Ondan": şikâyet — kaşlar çatılır, ağız düşer, yakın el yorganın üstünde gerilip yumruk olur
  const sour = E.smooth(seg(t, T_ONDAN - 0.06, T_ONDAN + 0.26)) * (1 - E.smooth(seg(t, T_DEGIL - 0.04, T_DEGIL + 0.42)));
  q.brow = lerp(q.brow, 1, sour); q.mouth = lerp(q.mouth, -0.55, sour); q.head += d(6) * sour; q.eye = lerp(q.eye, 0.7, sour);
  q.grip = lerp(q.grip ?? 0.15, 0.9, sour); q.torso += d(2) * sour; q.elbowN -= d(6) * sour;
  // "şekva": iç çekiş (göğüs kalkıp iner) ve başını iki yana sallar
  const sigh = Math.sin(Math.PI * seg(t, T_SEKVA - 0.04, T_SEKVA + 0.5));
  q.torso -= d(4) * sigh; q.head -= d(6) * sigh; q.eye = lerp(q.eye, 0.25, sigh * 0.8);
  const shake = seg(t, T_SEKVA + 0.06, T_DEGIL + 0.08);
  if (shake > 0 && shake < 1) { const env = Math.sin(Math.PI * shake); q.head += d(5) * env * Math.sin(shake * TAU * 2.5); q.neck += d(2.5) * env * Math.sin(shake * TAU * 2.5 + 1); }
  // "değil": yüz ve omuzlar gevşer, el açılır, hafif gülümser
  const calm = E.smooth(seg(t, T_DEGIL, T_DEGIL + 0.5));
  q.brow = lerp(q.brow, 0.02, calm); q.mouth = lerp(q.mouth, 0.2, calm); q.torso += d(3) * calm * (1 - E.smooth(seg(t, T_BELKI, T_BELKI + 0.5)));
  q.grip = lerp(q.grip, 0.1, calm);
  const relax = Math.sin(Math.PI * seg(t, T_DEGIL + 0.02, T_DEGIL + 0.7));
  q.torso += d(2) * relax; q.head += d(3) * relax;
  // "belki bu cihette": başını pencereye ve saksıya çevirir
  const look = E.inOutCubic(seg(t, T_BELKI - 0.1, T_BELKI + 0.5)) * (1 - E.inOutCubic(seg(t, T_ONA - 0.1, T_ONA + 0.4)));
  q.head -= d(14) * look; q.neck -= d(4) * look; q.eye = lerp(q.eye, 1, look);
  // "ona teşekkür": eli kalbinde, gözler kapalı, sakin gülümseme
  const h = E.inOutCubic(seg(t, T_ONA - 0.12, T_ONA + 0.42));
  if (h > 0) q = B.mixPose(q, Object.assign({}, B.HEART, { up: 1, head: d(5), eye: q.eye, brow: q.brow, mouth: q.mouth, neck: q.neck }), h);
  const shut = E.smooth(seg(t, T_ONA + 0.12, T_ONA + 0.4));
  q.eye = lerp(q.eye, 0, shut); q.mouth = lerp(q.mouth, 0.55, shut); q.brow = lerp(q.brow, -0.05, shut);
  q.up = 1;
  const br = Math.sin(t * 2.2);
  q.torso += d(0.7) * br; q.head -= d(0.4) * br;
  return q;
}

function heartK(t) { return E.smooth(seg(t, T_ONA + 0.18, T_ONA + 0.42)); }
function bloomOf(t) {
  return [0, 1, 2].map((i) => E.outBack(clamp((t - (T_ONA + 0.05 + i * 0.24)) / 0.55), 1.4));
}

module.exports = {
  draw(ctx, t) {
    const mood = B.dawnMood(t);
    ctx.save();
    B.applyDawnCam(ctx, t);
    // güneş: s26 ile aynı, sabit yavaş hızla tepelerin üstünde (hiçbir vuruşa bağlı değil)
    B.drawRoom(ctx, t, { mood, clockSpeed: 1, pillow: true });
    B.flowerPot(ctx, t, { mood, bloom: bloomOf(t) });
    const q = manState(t);
    // eli kalbinde: düz duran, parmakları okunan el (mitten küçülür, üstüne çizilir)
    const hh = heartK(t);
    if (hh > 0) q.grip = lerp(q.grip ?? 0, 1, hh);
    B.bedMan(ctx, q, { mood });
    if (hh > 0) B.heartHand(ctx, B.probe(q), hh);
    // sıradan sabah ışığı: pencereden odaya, şafak ilerledikçe yavaşça artar (hiçbir vuruşa bağlı değil)
    B.dawnBeam(ctx, t, 0.6);   // sabit, yumuşak sabah ışığı
    ctx.restore();
  },
  sfx: [
    { t: 106.16, type: 'rustle', gain: 0.14 },
    { t: 106.55, type: 'wind', gain: 0.1 },
    { t: 107.74, type: 'birds', gain: 0.12 },
    { t: 109.0, type: 'rustle', gain: 0.18 },
    { t: 109.3, type: 'pop', gain: 0.12 },
  ],
};
