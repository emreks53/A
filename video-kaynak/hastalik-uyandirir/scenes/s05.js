// S05 — "ve mütemadiyen zeval ve firakta yuvarlanması şahittir." (12.50–17.30)
// Mecaz canlandırılmaz (çark yok): gerçek olgular gösterilir. Bir yamaç bahçesi hızlandırılmış zamanda:
// 12.96 "mütemadiyen": zaman akmaya başlar (güneş yol alır, bulutlar akar, tomurcuklar açar);
// 13.72 "zeval": çiçekler solup başını eğer, taç yaprakları dökülür, olgun meyve dalından düşer;
// 14.22 "firakta": daldaki iki kuş ayrı yönlere uçar; 14.62 "yuvarlanması": döngü hızlanarak sürer
// (yeni filizler açıp soluyor, yapraklar sararıp dökülüyor, gün akşama dönüyor);
// 15.62 "şahittir": kamera bütün vadiyi gösterecek kadar geri çekilir, güneş batar.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const L = require('./_s05_lib');
const { seg, E, lerp, clamp, rgba, mix, shade, TAU, rng } = C;

const M = 40, SS = 1.5, LA = -2.3;
const frac = (x) => x - Math.floor(x);

// ---------- hızlandırılmış zaman saati ----------
function speed(t) {
  let v = 0.1;
  v += 0.9 * E.inOutSine(seg(t, 12.9, 13.2));      // "mütemadiyen": zaman akmaya başlar
  v += 1.3 * E.inOutSine(seg(t, 14.55, 15.0));     // "yuvarlanması": hızlanır
  v -= 1.0 * E.inOutSine(seg(t, 15.8, 16.6));      // geri çekilirken sakinleşir
  return v;
}
const T0 = 11.8, T1 = 18.0, DT = 1 / 120;
let TL = null;
function buildClock() {
  const n = Math.ceil((T1 - T0) / DT) + 2; TL = new Float64Array(n); let a = 0;
  for (let i = 0; i < n; i++) { TL[i] = a; a += speed(T0 + (i + 0.5) * DT) * DT; }
}
function clock(t) { if (!TL) buildClock(); const f = clamp((t - T0) / DT, 0, TL.length - 1.001), i = Math.floor(f); return TL[i] + (TL[i + 1] - TL[i]) * (f - i); }

// güneş: sabahtan (sol) batışa (sağ, uzak sırtın ardında)
function sunAt(t) {
  const k = clamp(0.2 + 0.8 * (clock(t) - clock(12.5)) / (clock(16.45) - clock(12.5)));
  return { x: lerp(120, 790, k), y: 846 - 560 * Math.sin(Math.PI * clamp(k * 0.97 + 0.03)), R: lerp(74, 92, k), k };
}

// ---------- yerleşim ----------
const crestY = (x) => 1080 + 112 * Math.pow((x - 560) / 600, 2) + (C.noise1(x / 160, 64) - 0.5) * 8;
const TREE = { x: 300, base: crestY(300) };
const FLOWERS = [
  { x: 470, h: 250, col: { color: '#FBF6FF', dark: '#B8A9DA', inner: '#F07BB2' } },
  { x: 548, h: 312, col: { color: '#F7A3C2', dark: '#C0628E', inner: '#B83A6E' } },
  { x: 628, h: 268, col: { color: '#FFD34E', dark: '#D9952A', inner: '#E8682E' } },
  { x: 706, h: 330, col: { color: '#CDB9F5', dark: '#8C7FC0', inner: '#5B3E9E' } },
  { x: 786, h: 258, col: { color: '#FF9466', dark: '#C8542F', inner: '#8A2E2A' } },
  { x: 866, h: 300, col: { color: '#FBF6FF', dark: '#B8A9DA', inner: '#E8B23A' } },
];
// dal (kuşların tüneği): ikinci derece Bezier
const BR0 = [395, 716], BR1 = [545, 652], BR2 = [712, 672];
const brAt = (u) => [lerp(lerp(BR0[0], BR1[0], u), lerp(BR1[0], BR2[0], u), u), lerp(lerp(BR0[1], BR1[1], u), lerp(BR1[1], BR2[1], u), u)];
const PERCH = [brAt(0.62), brAt(0.8)];

// ---------- çiçek yaşamı ----------
// ilk açış ve "zeval" solgunluğu; kuru sap 0.35 sn'de büzülüp solar (yeni filizle üst üste biner)
function lifeB(i, t) {
  const open = lerp(0.3, 1, E.smooth(seg(t, 12.95 + i * 0.07, 13.45 + i * 0.07)));
  const wilt = E.smooth(seg(t, 13.66 + i * 0.03, 14.0 + i * 0.03));
  const fade = E.smooth(seg(t, 13.98 + i * 0.03, 14.3 + i * 0.03));
  const wither = E.smooth(seg(t, 14.32 + i * 0.05, 14.72 + i * 0.05));
  return { open, wilt, fade, grow: 1 - 0.45 * wither, alpha: 1 - wither, cyc: -1 };
}
function life(i, t) {
  if (t < 14.45) return lifeB(i, t);
  return lifeC(i, t);
}
function lifeC(i, t) {
  const st = 14.5 + i * 0.12;
  if (t < st) return { open: 0, wilt: 0, fade: 0, grow: 0, cyc: -1 };
  const x = t - st, uu = x * 1.25 + 0.16 * x * x, cyc = Math.floor(uu), u = uu - cyc;
  return {
    grow: E.outBack(seg(u, 0, 0.22), 1.3) * (1 - E.smooth(seg(u, 0.88, 1))),
    open: E.smooth(seg(u, 0.18, 0.42)), wilt: E.smooth(seg(u, 0.55, 0.75)), fade: E.smooth(seg(u, 0.72, 0.9)), cyc,
  };
}
function plantGeo(i, st) {
  const f = FLOWERS[i], g = clamp(st.grow, 0, 1.15), d = st.wilt;
  const by = crestY(f.x), H = f.h;
  const base = [f.x, by];
  const mid = [f.x + 10 * d * g, by - H * 0.58 * g];
  const head = [f.x + (44 * d) * g, by - H * (1 - 0.5 * d) * g];   // solunca baş öne ve aşağı sarkar
  return { base, mid, head, g };
}
function stemLine(pg, sway) {
  const out = [];
  for (let k = 0; k <= 10; k++) {
    const u = k / 10;
    const x = lerp(lerp(pg.base[0], pg.mid[0], u), lerp(pg.mid[0], pg.head[0], u), u) + sway * u * u;
    const y = lerp(lerp(pg.base[1], pg.mid[1], u), lerp(pg.mid[1], pg.head[1], u), u);
    out.push([x, y]);
  }
  return out;
}
const GREEN = { base: '#3E9B4F', dark: '#1F6B45', light: '#9ED64A' };
const BROWN = { base: '#A8763A', dark: '#6B4424', light: '#D9A55A' };
const mixCol = (a, b, k) => ({ base: mix(a.base, b.base, k), dark: mix(a.dark, b.dark, k), light: mix(a.light, b.light, k) });
function swayAt(i, t) { return Math.sin(t * 1.9 + i * 1.7) * 6 + Math.sin(clock(t) * 2.3 + i) * 4; }
function drawFlower(ctx, i, t) {
  if (t < 14.85 + i * 0.05) { const b = lifeB(i, t); if (b.alpha > 0.01) { ctx.save(); ctx.globalAlpha *= b.alpha; drawFlowerState(ctx, i, t, b); ctx.restore(); } }
  if (t >= 14.45) drawFlowerState(ctx, i, t, lifeC(i, t));
}
function drawFlowerState(ctx, i, t, st) {
  if (st.grow <= 0.01) return;
  const f = FLOWERS[i], pg = plantGeo(i, st), sway = swayAt(i, t);
  const line = stemLine(pg, sway);
  P.curveStroke(ctx, line, (u) => (7 - u * 2.6) * Math.min(1, pg.g * 1.3), mix('#3E8A45', '#8A6A3A', st.wilt * 0.85), 300 + i, { bristles: 1, detail: 0.5 });
  const leafCol = mixCol(GREEN, BROWN, st.wilt * 0.9);
  for (const [u, sd, len] of [[0.3, -1, 40], [0.52, 1, 34]]) {
    const q = line[Math.round(u * 10)];
    const ang = -Math.PI / 2 + sd * lerp(1.05, 2.15, st.wilt) + Math.sin(t * 2 + i) * 0.06;
    L.quickLeaf(ctx, q[0], q[1], len * Math.min(1, pg.g), ang, leafCol);
  }
  const hp = line[10];
  const a = 1 - E.smooth(seg(st.fade, 0.55, 1));
  if (a <= 0.01) return;
  const sc = Math.min(1, pg.g) * (1 - 0.45 * st.fade);
  ctx.save(); ctx.globalAlpha *= a;
  const budK = 1 - E.smooth(seg(st.open, 0.25, 0.5));
  if (budK > 0.01) {
    const bs = 22 * sc, tilt = sway * 0.01;
    const tr = (pts) => pts.map(([u, v]) => [hp[0] + u * Math.cos(tilt) - v * Math.sin(tilt), hp[1] + u * Math.sin(tilt) + v * Math.cos(tilt)]);
    ctx.save(); ctx.globalAlpha *= budK;
    L.blob(ctx, tr(P.smoothPts([[0, 2], [bs * 0.55, -bs * 0.4], [bs * 0.2, -bs * 1.1], [0, -bs * 1.35], [-bs * 0.2, -bs * 1.1], [-bs * 0.55, -bs * 0.4]], true, 4)), f.col.color === '#FBF6FF' ? '#F6C1D3' : f.col.color, { dark: f.col.dark, la: LA, size: bs * 0.8 });
    L.blob(ctx, tr(P.smoothPts([[0, 2], [bs * 0.6, -bs * 0.35], [bs * 0.25, -bs * 0.55], [0, -bs * 0.3], [-bs * 0.25, -bs * 0.55], [-bs * 0.6, -bs * 0.35]], true, 4)), '#3E9B4F', { dark: '#1F6B45', light: '#8CCB4C', la: LA, size: bs * 0.5 });
    ctx.restore();
  }
  if (st.open > 0.22) {
    R.flower(ctx, hp[0], hp[1], 44 * sc, 40 + i * 7 + Math.max(0, st.cyc) * 3, {
      open: st.open, wilt: st.wilt, color: mix(f.col.color, '#A87448', st.wilt * 0.55), dark: mix(f.col.dark, '#6E4A2E', st.wilt * 0.5),
      inner: mix(f.col.inner, '#5A3A22', st.wilt * 0.6), tilt: sway * 0.01 + st.wilt * 1.15,
    });
  }
  ctx.restore();
}

// ---------- parçacıklar ----------
let PETALS = null, LEAVES = null;
function buildParticles() {
  PETALS = []; LEAVES = [];
  for (let i = 0; i < FLOWERS.length; i++) {
    let pw = 0, pf = 0;
    for (let t = 12.3; t < 17.8; t += 1 / 120) {
      const st = life(i, t);
      if (pw < 0.3 && st.wilt >= 0.3) for (let k = 0; k < 2; k++) PETALS.push({ i, t0: t + k * 0.07, seed: i * 97 + Math.round(t * 120) + k });
      if (pf < 0.15 && st.fade >= 0.15) for (let k = 0; k < 6; k++) PETALS.push({ i, t0: t + k * 0.04, seed: i * 131 + Math.round(t * 120) + k * 7 });
      pw = st.wilt; pf = st.fade;
    }
    // "zeval" (13.72): her çiçekten bir patlama
    for (let k = 0; k < 4; k++) PETALS.push({ i, t0: 13.72 + i * 0.015 + k * 0.01, seed: 5000 + i * 11 + k, burst: true });
  }
  // ağaçtan düşen yapraklar: hız saatine bağlı sıklık (döngü hızlandıkça daha çok)
  const r = rng(77);
  let acc = 0;
  for (let t = 12.0; t < 17.8; t += 1 / 60) {
    acc += (0.9 + 2.6 * Math.max(0, speed(t) - 0.6)) / 60;
    while (acc >= 1) {
      acc -= 1;
      const a = r.range(0, TAU), rr = Math.sqrt(r.next());
      LEAVES.push({ t0: t + r.range(0, 1 / 60), x0: TREE.x + Math.cos(a) * 170 * rr, y0: 640 + Math.abs(Math.sin(a)) * 110 * rr + 20, vx: r.range(30, 120), sw: r.range(18, 40), fr: r.range(2.5, 4.5), spin: r.range(-4, 4), a0: r.range(0, TAU), len: r.range(24, 34), seed: r.int(1, 1e9), aut: r.next() });
    }
  }
}
function autumnAt(t) { return E.smooth(seg(t, 14.6, 16.2)) * 0.9; }
function drawPetals(ctx, t) {
  for (const p of PETALS) {
    const u = t - p.t0;
    if (u < 0 || u > 2.6) continue;
    const st = life(p.i, p.t0), pg = plantGeo(p.i, st), hp = stemLine(pg, swayAt(p.i, p.t0))[10];
    const r = rng(p.seed);
    const fr = r.range(3, 5.5), wob = r.range(10, 22);
    let x, y;
    if (p.burst) { const bvx = r.range(-160, 200), bvy = r.range(-230, -80), dmp = (1 - Math.exp(-2.6 * u)) / 2.6; x = hp[0] + bvx * dmp + 50 * u * u + Math.sin(u * fr + p.seed) * wob * 0.6; y = hp[1] + bvy * dmp + 170 * u * u; }
    else { x = hp[0] + r.range(20, 90) * u + 70 * u * u + Math.sin(u * fr + p.seed) * wob; y = hp[1] + 25 * u + 130 * u * u; }
    const gy = crestY(x) + 6;
    const a = (1 - E.smooth(seg(u, 1.9, 2.6))) * (1 - E.smooth(seg(y, gy - 20, gy + 20)));
    if (a <= 0.01) continue;
    const fl = FLOWERS[p.i].col, col = mix(fl.color, '#C9A27A', p.burst ? 0.15 : 0.4);
    const L2 = r.range(22, 30), W2 = L2 * 0.5, ang = u * r.range(-4, 4) + r.range(0, TAU);
    const fy = 0.35 + 0.65 * Math.abs(Math.cos(u * fr + p.seed)), ca = Math.cos(ang), sa = Math.sin(ang);
    const pts = P.smoothPts([[0, 0], [L2 * 0.35, -W2 * 0.55], [L2 * 0.82, -W2 * 0.42], [L2, 0], [L2 * 0.82, W2 * 0.42], [L2 * 0.35, W2 * 0.55]], true, 4)
      .map(([px, py]) => { const X = px - L2 / 2, Y = py * fy; return [x + X * ca - Y * sa, y + X * sa + Y * ca]; });
    ctx.save(); ctx.globalAlpha *= a;
    L.blob(ctx, pts, col, { dark: mix(fl.dark, '#8A6A4A', 0.4), light: shade(col, 0.08), la: LA, size: W2 * 0.9, ks: 0.4, kl: 0.15 });
    ctx.restore();
  }
}
function drawLeaves(ctx, t) {
  for (const lf of LEAVES) {
    const u = t - lf.t0;
    if (u < 0 || u > 3.2) continue;
    const x = lf.x0 + lf.vx * u + 40 * u * u + Math.sin(u * lf.fr + lf.seed) * lf.sw, y = lf.y0 + 60 * u + 70 * u * u;
    const gy = crestY(x) + 10;
    const a = (1 - E.smooth(seg(u, 2.5, 3.2))) * (1 - E.smooth(seg(y, gy - 16, gy + 24))) * E.smooth(seg(u, 0, 0.15));
    if (a <= 0.01) continue;
    const au = autumnAt(lf.t0), k = clamp(au * 1.2 + (lf.aut - 0.6));
    const col = k < 0.5 ? mixCol(GREEN, { base: '#D9B23A', dark: '#9A7020', light: '#F2D46A' }, k * 2) : mixCol({ base: '#D9B23A', dark: '#9A7020', light: '#F2D46A' }, { base: '#E3782E', dark: '#A8442A', light: '#F6A65A' }, (k - 0.5) * 2);
    ctx.save(); ctx.globalAlpha *= a;
    L.quickLeaf(ctx, x, y, lf.len * (0.8 + 0.2 * Math.abs(Math.cos(u * 5 + lf.seed))), lf.a0 + lf.spin * u, col);
    ctx.restore();
  }
}

// ---------- meyveler ----------
const FRUITS = [
  { x: 362, y: 752, r: 21, drop: 13.72, seed: 1 },
  { x: 236, y: 742, r: 18, drop: 15.02, seed: 2 },
  { x: 318, y: 706, r: 16, drop: 99, seed: 3 },
];
function drawFruits(ctx, t) {
  const ripe = E.smooth(seg(clock(t), clock(12.9), clock(13.6)));
  for (const f of FRUITS) {
    const u = t - f.drop;
    let x = f.x, y = f.y, rot = 0;
    const gy = crestY(f.x + 20) - f.r * 0.8;
    const fallT = Math.sqrt(2 * (gy - f.y) / 2600);
    if (u > 0) {
      if (u < fallT) { y = f.y + 1300 * u * u; x = f.x + 20 * (u / fallT); }
      else { const ub = u - fallT; y = gy - Math.abs(Math.sin(ub * 11)) * 26 * Math.exp(-ub * 6); x = f.x + 20 + 34 * (1 - Math.exp(-ub * 3)); rot = 1.4 * (1 - Math.exp(-ub * 3)); }
    } else {
      // dalda: hafif salınım; düşmeden hemen önce titrer
      x += Math.sin(t * 2.2 + f.seed) * 2 + (u > -0.15 ? Math.sin(t * 70) * 2 : 0);
    }
    const rot2 = u > fallT ? E.smooth(seg(u - fallT, 0.6, 1.8)) : 0;   // yerde çürür
    const base = mix(mix('#8FBF4A', '#C8402E', ripe), '#6A4A3A', rot2 * 0.7);
    if (u <= 0) { ctx.strokeStyle = '#5A3A24'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, y - f.r * 0.8); ctx.lineTo(x - 2, y - f.r - 14); ctx.stroke(); }
    const pts = P.blobPts(x, y, f.r * (1 - 0.12 * rot2), f.r * 0.95 * (1 - 0.18 * rot2), f.seed * 5, 0.08, 24);
    L.blob(ctx, pts, base, { dark: C.coolShadow(base, 0.22), light: C.warmLight(base, 0.16), la: LA, size: f.r * 1.4, ks: 0.32, kl: 0.15, rim: true, rimW: 2 });
    ctx.fillStyle = rgba('#FFF2DA', 0.7 * (1 - rot2)); ctx.beginPath(); ctx.ellipse(x - f.r * 0.38 * Math.cos(rot) , y - f.r * 0.4, f.r * 0.2, f.r * 0.12, -0.6 + rot, 0, TAU); ctx.fill();
    // taç (nar)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    ctx.fillStyle = C.coolShadow(base, 0.2); ctx.beginPath(); ctx.moveTo(-5, -f.r * 0.85); ctx.lineTo(-3, -f.r - 7); ctx.lineTo(0, -f.r * 0.92); ctx.lineTo(3, -f.r - 7); ctx.lineTo(5, -f.r * 0.85); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
}

// ---------- kuşlar ----------
const TAKE = 14.2;
function birds(ctx, t) {
  const s = 74;
  for (const [k, col, dir0] of [[0, L.BIRD_A, 1], [1, L.BIRD_B, -1]]) {
    const pr = PERCH[k];
    // dik tünemiş duruş: gövde ~26° kalkık, kuyruk aşağıda; ayaklar dalın üstünde
    const up = -dir0 * 0.46;
    const fu = 0.07 * dir0, fv = 0.31, cu = Math.cos(up), su = Math.sin(up);
    const perch = [pr[0] - s * (fu * cu - fv * su), pr[1] - s * (fu * su + fv * cu)];
    if (t < TAKE) {
      const cr = E.smooth(seg(t, TAKE - 0.22, TAKE - 0.02));
      const nuzzle = Math.sin(t * 3.1 + k * 2) * 0.03;
      const blink = (t > 12.95 && t < 13.05 && k === 0) || (t > 13.4 && t < 13.48 && k === 1) ? 1 : 0;
      L.bird(ctx, perch[0], perch[1] + cr * 3, s, { col, dir: dir0, rot: up * (1 - 0.6 * cr) + dir0 * nuzzle, crouch: cr, seed: 70 + k, blink, headDy: Math.sin(t * 4 + k) * 0.01 });
    } else {
      const u = t - TAKE, away = -dir0, p0 = perch;
      const q = [p0[0] + away * (170 * u + 250 * u * u) * (k === 0 ? 1 : 0.94), p0[1] - 170 * (1 - Math.exp(-u * 4.2)) + 50 * u * u + (k === 0 ? 0 : 14 * u)];
      const bob = Math.sin(u * TAU * 6.5) * 4;
      if (u < 1.8) L.bird(ctx, q[0], q[1] + bob, s * (1 + u * 0.1), { col, dir: dir0, sx: -1, flap: u * TAU * 6.5 + Math.PI * 0.5, rot: away * -0.32 * (1 - E.smooth(seg(u, 0.05, 0.7))) + 0.04 * away, seed: 70 + k });
    }
  }
  // kalkışta dal sallanır, bir tüy süzülür
  if (t > TAKE + 0.05 && t < TAKE + 2.6) {
    const u = t - TAKE - 0.05, p0 = brAt(0.71);
    const x = p0[0] + Math.sin(u * 3.2) * 26 + u * 22, y = p0[1] + u * 95;
    const a = 0.9 * (1 - E.smooth(seg(u, 1.8, 2.5))) * (1 - E.smooth(seg(y, crestY(x) - 20, crestY(x) + 10)));
    const ang = Math.sin(u * 3.2 + 1) * 0.6 + 0.4;
    ctx.save(); ctx.globalAlpha *= a;
    const pts = P.smoothPts([[0, 0], [6, -11], [4, -23], [0, -28], [-4, -23], [-6, -11]], true, 4).map(([u2, v2]) => [x + u2 * Math.cos(ang) - v2 * Math.sin(ang), y + u2 * Math.sin(ang) + v2 * Math.cos(ang)]);
    ctx.fillStyle = '#F7A2B6'; ctx.fill(P.pathOf(pts));
    ctx.restore();
  }
}
function branchKick(t) { return t > TAKE ? Math.exp(-(t - TAKE) * 5) * Math.sin((t - TAKE) * 30) * 5 : 0; }

// ---------- önbellekli katmanlar ----------
const SKY_DAY = ['#1C46A6', '#2A63C2', '#2E86CE', '#45B3CF', '#9FD7E2', '#F3E3B8'];
const SKY_DUSK = ['#2B1F63', '#4E2F86', '#9C4A94', '#E0607A', '#F58F55', '#FFC968'];
const SKY_H = 1000;
function skyCv(dusk) {
  const w = C.W + 2 * M, h = SKY_H + M;
  return L.hcache('s05bsky' + (dusk ? 'D' : 'N'), w, h, SS, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, w, h);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: w, y1: h, w, h }, dusk ? SKY_DUSK : SKY_DAY, { seed: 51, wMin: 22, wMax: 44, lMin: 90, lMax: 280, stops: [0, 0.2, 0.42, 0.62, 0.8, 1], mixJitter: 0.06 });
  });
}
const LAND_Y = 720;
function farTop(X) { return 812 - 34 * Math.sin(X / 170 + 0.6) - 18 * Math.sin(X / 63 + 2) - 26 * Math.exp(-Math.pow((X - 230) / 140, 2)); }
function midTop(X) { return 888 - 22 * Math.sin(X / 120 + 1.7) - 10 * Math.sin(X / 47); }
function landCv(dusk) {
  const w = C.W + 2 * M, h = C.H + 2 * M - LAND_Y;
  return L.hcache('s05bland' + (dusk ? 'D' : 'N'), w, h, SS, (x) => {
    x.translate(M, -LAND_Y);   // dünya koordinatı
    const X0 = -M, X1 = C.W + M;
    const line = (fn) => { const o = []; for (let X = X0; X <= X1; X += 12) o.push([X, fn(X)]); return o; };
    const tint = (pts, col, a) => { if (!dusk) return; x.save(); x.clip(P.pathOf(pts)); x.fillStyle = rgba(col, a); x.globalCompositeOperation = 'source-atop'; x.fillRect(X0, LAND_Y, X1 - X0, C.H + M); x.restore(); };
    // uzak sırt
    const ft = line(farTop), far = ft.concat([[X1, 1000], [X0, 1000]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 6; x.setLineDash([90, 50, 30, 70]); x.stroke(P.pathOf(ft, false)); x.restore();
    x.save(); x.clip(P.pathOf(far)); x.fillStyle = '#6FA6BE'; x.fillRect(X0, 700, X1 - X0, 320); x.restore();
    P.bandFill(x, P.pathOf(far), { x0: X0, y0: 740, x1: X1, y1: 1000, w: X1 - X0, h: 260 }, ['#86BCCB', '#6CA2BA', '#5A8EAA'], { seed: 61, wMin: 14, wMax: 26, lMin: 60, lMax: 200 });
    tint(far, '#7A4C8E', 0.62);
    // orta sırt
    const mt = line(midTop), mid = mt.concat([[X1, 1300], [X0, 1300]]);   // yamacın altına kadar uzansın (geri çekilince boşluk açılmasın)
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 5; x.setLineDash([70, 40, 40, 60]); x.stroke(P.pathOf(mt, false)); x.restore();
    x.save(); x.clip(P.pathOf(mid)); x.fillStyle = '#5E9E86'; x.fillRect(X0, 820, X1 - X0, 500); x.restore();
    P.bandFill(x, P.pathOf(mid), { x0: X0, y0: 860, x1: X1, y1: 1300, w: X1 - X0, h: 440 }, ['#7CB894', '#64A47E', '#9CC870', '#6AAE60'], { seed: 62, wMin: 12, wMax: 22, lMin: 50, lMax: 170, stops: [0, 0.3, 0.6, 1] });
    // nehir: vadiden yamacın ardına kıvrılır
    const riv = []; for (let k = 0; k <= 30; k++) { const u = k / 30; riv.push([lerp(700, 130, u) + Math.sin(u * 7.5) * 70 * u, lerp(900, 1120, u)]); }
    P.curveStroke(x, riv, (u) => 5 + u * 30, '#8FD0E0', 63, { bristles: 3, detail: 0.6 });
    x.save(); x.globalAlpha = 0.7; P.curveStroke(x, riv.slice(4, 26), (u) => 2 + u * 6, '#E6F6F6', 64, { bristles: 1, detail: 0.3 }); x.restore();
    const r = rng(65);
    for (let i = 0; i < 16; i++) {
      const tx = r.range(X0 + 20, X1 - 20), ty = r.range(midTop(tx) + 30, 1080);
      if (r.chance(0.45)) R.cypress(x, tx, ty, r.range(34, 54), r.int(1, 99), { base: '#2F7A5A', dark: '#1D5446', light: '#5FA87A' });
      else R.roundTree(x, tx, ty, r.range(15, 22), r.int(1, 99), { base: '#4E9A5E', dark: '#2A6448', light: '#8CC870', trunk: '#5A4A40' });
    }
    tint(mid, '#4A3478', 0.66);
    // önde, aşağıda uzanan vadi tabanı: tarla şeritleri, nehrin devamı, ağaçlar (geri çekilince görünür)
    const vb = [[X0, 1180], [X1, 1180], [X1, C.H + M], [X0, C.H + M]];
    x.save(); x.clip(P.pathOf(vb)); x.fillStyle = '#7DB85A'; x.fillRect(X0, 1180, X1 - X0, C.H); x.restore();
    const FIELDS = ['#9CCB5E', '#C9D46A', '#7DB85A', '#B8C25A', '#8CC064', '#D8C86A', '#6EAA56'];
    let fy = 1250;
    for (let i = 0; fy < C.H + M; i++) {
      const hh = 70 + i * 26, sk = (i % 2 ? 1 : -1) * 30;
      const strip = [[X0, fy + sk], [X1, fy - sk], [X1, fy - sk + hh], [X0, fy + sk + hh]];
      P.bandFill(x, P.pathOf(strip), { x0: X0, y0: fy - 40, x1: X1, y1: fy + hh + 40, w: X1 - X0, h: hh + 80 }, [FIELDS[i % FIELDS.length], shade(FIELDS[i % FIELDS.length], -0.05)], { seed: 200 + i, wMin: 16 + i * 2, wMax: 28 + i * 3, lMin: 80, lMax: 260, angle: sk / 1000 });
      fy += hh;
    }
    const riv2 = []; for (let k = 0; k <= 30; k++) { const u = k / 30; riv2.push([lerp(120, 860, u) + Math.sin(u * 5) * 90, lerp(1290, C.H + M, u)]); }
    P.curveStroke(x, riv2, (u) => 26 + u * 60, '#8FD0E0', 67, { bristles: 3, detail: 0.6 });
    x.save(); x.globalAlpha = 0.6; P.curveStroke(x, riv2.slice(2, 29), (u) => 4 + u * 12, '#E6F6F6', 68, { bristles: 1, detail: 0.3 }); x.restore();
    for (let i = 0; i < 12; i++) {
      const tx = r.range(X0 + 20, X1 - 20), ty = r.range(1420, 1900), sc = lerp(0.8, 1.8, (ty - 1400) / 500);
      if (r.chance(0.5)) R.cypress(x, tx, ty, r.range(40, 60) * sc, r.int(1, 99), { base: '#2F7A5A', dark: '#1D5446', light: '#5FA87A' });
      else R.roundTree(x, tx, ty, r.range(16, 24) * sc, r.int(1, 99), { base: '#4E9A5E', dark: '#2A6448', light: '#8CC870', trunk: '#5A4A40' });
    }
    tint(vb, '#4A3478', 0.68);
    // yamaç (bahçe): vadiden yükselen tepe
    const kt = line(crestY);
    const kbY = (X) => 1300 + 70 * Math.pow((X - 560) / 600, 2) + Math.sin(X / 90) * 10;
    const kb = []; for (let X = X1; X >= X0; X -= 12) kb.push([X, kbY(X)]);
    const knoll = kt.concat(kb);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 6; x.setLineDash([100, 50, 40, 80]); x.stroke(P.pathOf(kb, false)); x.restore();
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 7; x.setLineDash([120, 60, 40, 90]); x.translate(0, -3); x.stroke(P.pathOf(kt, false)); x.restore();
    const NC = dusk ? { fill: '#4A3A70', band: ['#9A6A94', '#74548C', '#56437A', '#423668', '#332C58'], ridge: '#C08AA0', g1: '#2E2650', g2: '#5E4880' }
      : { fill: '#3E9B4F', band: ['#8CCB4C', '#56AD50', '#3E9B4F', '#33904A', '#2A8246'], ridge: '#A8DA5E', g1: '#2F8A45', g2: '#7CC04B' };
    x.save(); x.clip(P.pathOf(knoll)); x.fillStyle = NC.fill; x.fillRect(X0, 1000, X1 - X0, 500); x.restore();
    P.bandFill(x, P.pathOf(knoll), { x0: X0, y0: 1060, x1: X1, y1: 1400, w: X1 - X0, h: 340 }, NC.band, { seed: 66, wMin: 18, wMax: 34, lMin: 80, lMax: 240, stops: [0, 0.15, 0.4, 0.7, 1] });
    for (let i = 0; i < 26; i++) { const k = r.int(2, kt.length - 4), p0 = kt[k], p1 = kt[k + 2]; P.stroke(x, p0[0], p0[1] + 10, p1[0], p1[1] + 10, r.range(8, 14), NC.ridge, r.int(1, 1e9), { detail: 0.5 }); }
    // ot öbekleri: sırtta ve anlam bandının altında (bant sakin kalsın)
    for (let i = 0; i < 14; i++) { const gx = r.range(X0 + 20, X1 - 20), gy = crestY(gx) + r.range(8, 40), gs = r.range(26, 42), sd = r.int(1, 999); R.grass(x, gx, gy, gs, sd, { c1: NC.g1, c2: NC.g2 }); }
    if (dusk) { x.save(); x.strokeStyle = rgba('#FFA868', 0.7); x.lineWidth = 5; x.setLineDash([140, 50, 60, 80]); x.stroke(P.pathOf(kt, false)); x.restore(); }
  });
}
// ağaç: gövde, dallar, taç ve kuş tüneği dalı (yeşil / güz sürümü)
function treeCv(aut) {
  const ox = 40, oy = 420, w = 720, h = 760;
  return L.hcache('s05btree' + (aut ? 'A' : 'G'), w, h, SS, (x) => {
    x.translate(-ox, -oy);
    const TB = TREE.base;
    const trunk = P.smoothPts([[282, TB + 4], [288, TB - 120], [280, TB - 250], [292, 760], [312, 760], [318, TB - 250], [312, TB - 120], [324, TB + 4]], true, 6);
    P.toneShape(x, trunk, { base: '#7A4A2E', dark: '#4A2A1C', light: '#A06A40', seed: 81, shadowW: 0.3, lightW: 0.12, texture: 0.5, strokeAng: Math.PI / 2, texAng: Math.PI / 2, dabs: 5 });
    P.curveStroke(x, [[300, 820], [260, 760], [200, 700]], (u) => 16 - u * 9, '#6E4128', 82, { bristles: 3 });
    P.curveStroke(x, [[304, 800], [350, 740], [395, 716]], (u) => 15 - u * 7, '#6E4128', 83, { bristles: 3 });
    const C1 = aut ? { base: '#E39A3A', dark: '#A8542A', light: '#F6C65A' } : { base: '#3E9B4F', dark: '#17573A', light: '#9ED64A' };
    const r = rng(84), list = [];
    // güzde taç seyrelir: daha küçük loblar, aralarından dallar görünür
    const kk = aut ? 0.78 : 1;
    if (aut) { for (const [a, b] of [[[300, 700], [220, 600]], [[300, 700], [380, 590]], [[300, 720], [300, 560]]]) P.curveStroke(x, [a, [(a[0] + b[0]) / 2 + 10, (a[1] + b[1]) / 2], b], (u) => 9 - u * 6, '#6E4128', 87 + a[0] + b[0], { bristles: 2 }); }
    for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU + r.range(-0.1, 0.1); list.push(P.blobPts(300 + Math.cos(a) * 150, 640 + Math.sin(a) * 105, r.range(78, 96) * kk, r.range(70, 84) * kk, 90 + i, 0.12, 28)); }
    if (!aut) list.push(P.blobPts(300, 640, 170, 120, 99, 0.1, 32));
    L.toneUnion2(x, list, { base: C1.base, dark: C1.dark, light: C1.light, seed: 85, shadowW: 0.15, lightW: 0.07, strokeAng: -0.6, dabs: 22, highlights: 4, texture: 0.45, size: 380 });
    // taç üstünde yaprak darbeleri (güzde sarı-turuncu-kızıl, iri ve bol)
    const AUT = [{ base: '#F2C24A', dark: '#B07A22', light: '#FFE08A' }, { base: '#E8782E', dark: '#A8442A', light: '#F6A65A' }, { base: '#C8402E', dark: '#7E2420', light: '#E8705A' }, { base: '#E39A3A', dark: '#A8542A', light: '#F6C65A' }];
    for (let i = 0; i < (aut ? 110 : 40); i++) { const a = r.range(0, TAU), rr = Math.sqrt(r.next()); L.quickLeaf(x, 300 + Math.cos(a) * 205 * rr, 640 + Math.sin(a) * 145 * rr, r.range(18, 26) * (aut ? 1.15 : 1), r.range(0, TAU), aut ? AUT[i % 4] : (r.chance(0.5) ? C1 : { base: shade(C1.base, 0.06), dark: C1.dark, light: C1.light })); }
    // tünek dalı
    const br = []; for (let k = 0; k <= 14; k++) br.push(brAt(k / 14));
    P.curveStroke(x, br, (u) => 13 - u * 8, '#6E4128', 86, { bristles: 3 });
    for (const [u, a, s] of [[0.35, -2.2, 24], [0.48, 0.9, 20], [0.92, -0.6, 22], [0.98, 0.5, 18]]) { const q = brAt(u); L.quickLeaf(x, q[0], q[1], s, a, C1); }
  });
}
// bulutlar (gündüz / akşam)
const CLOUDS = [{ x: 140, y: 205, s: 92, seed: 5 }, { x: 640, y: 120, s: 70, seed: 9 }, { x: 980, y: 330, s: 80, seed: 12 }];
function cloudCv(i, dusk) {
  const c = CLOUDS[i], w = c.s * 2.6, h = c.s * 1.6;
  return L.hcache('s05bcl' + i + (dusk ? 'D' : 'N'), w, h, 1.3, (x) => {
    L.cloud2(x, w / 2, h * 0.68, c.s, c.seed, dusk ? { base: '#F2B6C2', dark: '#9A6AA6', light: '#FFE2C8', lightAng: -0.6, curl: '#FFE6D6' } : { lightAng: -2.3 });
  });
}
function drawClouds(ctx, t, dk) {
  const tl = clock(t);
  for (let i = 0; i < CLOUDS.length; i++) {
    const c = CLOUDS[i], w = c.s * 2.6, h = c.s * 1.6;
    const span = C.W + 2 * M + w;
    const x = ((c.x + tl * 70 + M + w / 2) % span + span) % span - M - w / 2;
    ctx.drawImage(cloudCv(i, false), x - w / 2, c.y - h * 0.68, w, h);
    if (dk > 0.01) { ctx.save(); ctx.globalAlpha = dk; ctx.drawImage(cloudCv(i, true), x - w / 2, c.y - h * 0.68, w, h); ctx.restore(); }
  }
}

let LAYER = null;
module.exports = {
  init() { buildClock(); buildParticles(); },
  draw(ctx, t) {
    if (!TL) buildClock();
    if (!PETALS) buildParticles();
    // kamera: bahçe yakın planı → 15.55'te bütün vadiye geri çekilme
    const pull = E.inOutCubic(seg(t, 15.55, 16.8));
    const z0 = lerp(1.56, 1.5, E.inOutSine(seg(t, 12.3, 15.55)));
    const zoom = lerp(z0, 1.0, pull) - 0.014 * E.smooth(seg(t, 16.8, 17.8));
    const [bx, by] = R.breathe(t, 3, 55);
    R.camera(ctx, { zoom, cx: lerp(575 + 8 * Math.sin(t * 0.4), 540, pull) + bx, cy: lerp(915, 960, pull) + by });
    const dk = E.inOutSine(seg(t, 14.9, 16.4));
    ctx.drawImage(skyCv(false), -M, -M, C.W + 2 * M, SKY_H + M);
    if (dk > 0.003) { ctx.save(); ctx.globalAlpha = dk; ctx.drawImage(skyCv(true), -M, -M, C.W + 2 * M, SKY_H + M); ctx.restore(); }
    const sn = sunAt(t);
    L.sun2(ctx, sn.x, sn.y, sn.R, t, { glow: mix('#FFE9A0', '#FFB067', dk), ring: mix('#F6D23A', '#F7843A', dk), disk: mix('#FFF3C4', '#FFD08A', dk), seed: 4 });
    if (dk > 0.01) P.glow(ctx, sn.x, sn.y, sn.R * 4.2, '#FF9A5A', 0.32 * dk);
    drawClouds(ctx, t, dk);
    ctx.drawImage(landCv(false), -M, LAND_Y, C.W + 2 * M, C.H + 2 * M - LAND_Y);
    if (dk > 0.003) { ctx.save(); ctx.globalAlpha = dk; ctx.drawImage(landCv(true), -M, LAND_Y, C.W + 2 * M, C.H + 2 * M - LAND_Y); ctx.restore(); }
    // ağacın gölgesi güneşle birlikte döner (zamanın akışı)
    { const sx = clamp((TREE.x - sn.x) / 500, -1, 1);
      ctx.save(); ctx.globalCompositeOperation = 'multiply';
      ctx.fillStyle = rgba(mix('#5A7A9A', '#3A2A5A', dk), 0.38);
      ctx.beginPath(); ctx.ellipse(TREE.x + sx * 150, TREE.base + 8, 120 + Math.abs(sx) * 90, 20, 0, 0, TAU); ctx.fill(); ctx.restore(); }
    // ağaç (yeşilden güze), meyveler, çiçekler; akşam ışığı bunlara da düşsün diye ayrı katmanda tonlanır
    const fgDraw = (c2) => {
      const au = autumnAt(t), kick = branchKick(t);
      c2.save(); if (kick) { c2.translate(BR0[0], BR0[1]); c2.rotate(kick * 0.004); c2.translate(-BR0[0], -BR0[1]); }
      c2.drawImage(treeCv(false), 40, 420, 720, 760);
      if (au > 0.003) { c2.save(); c2.globalAlpha = au; c2.drawImage(treeCv(true), 40, 420, 720, 760); c2.restore(); }
      c2.restore();
      drawFruits(c2, t);
      for (let i = 0; i < FLOWERS.length; i++) drawFlower(c2, i, t);
    };
    if (dk <= 0.01) fgDraw(ctx);
    else {
      if (!LAYER) LAYER = require('@napi-rs/canvas').createCanvas(C.W, C.H);
      const lx = LAYER.getContext('2d');
      lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalCompositeOperation = 'source-over'; lx.globalAlpha = 1; lx.clearRect(0, 0, C.W, C.H);
      lx.setTransform(ctx.getTransform()); fgDraw(lx);
      lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalCompositeOperation = 'source-atop'; lx.fillStyle = rgba('#3A2A62', 0.36 * dk); lx.fillRect(0, 0, C.W, C.H);
      lx.globalCompositeOperation = 'source-over';
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(LAYER, 0, 0); ctx.restore();
    }
    drawLeaves(ctx, t);
    drawPetals(ctx, t);
    birds(ctx, t);
  },
  sfx: [
    { t: 12.96, type: 'wind', gain: 0.18 },
    { t: 13.72, type: 'rustle', gain: 0.28 },
    { t: 14.2, type: 'birds', gain: 0.32 },
    { t: 14.62, type: 'wind', gain: 0.3 },
    { t: 15.6, type: 'swell', gain: 0.22 },
  ],
};
