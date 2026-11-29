// S16 — "Eğer hastalık olmazsa sıhhat ve âfiyet gaflet verir, dünyayı hoş gösterir, âhireti unutturur." (62.50–71.50)
// Güneşli ağaçlı patika; tek, sürekli sahne: kamera sağa yürüyen adamla birlikte kayar (ayak izi tabanlı yürüyüş).
// Mecaz maddileştirilmez (VIDEO-KURALLARI.md): sağlık = dinç, enerjik adım ve küçük bir sekiş (65.02);
// gaflet = gerçek davranış: yol kenarındaki ağaçtan elma koparıp keyifle ısırır, önüne/uzağa bakmaz, dalgın ve tasasız (66.30);
// "dünyayı hoş gösterir" = çevresi göz alıcı güzelleşir: ağaçlar çiçek açar, renkli meyveler, kelebekler, çiçekler (67.58);
// "âhireti unutturur" = uzak tepedeki ebedî bahçe kapısı (kavram simgesi) arkasında görünür; adam hiç dönüp bakmaz, kamera onunla
// uzaklaşırken kapı odaktan çıkıp kadrajdan kayar (69.70–71.5). Sis/peçe/aura YOK.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const Wk = require('./_s16_walk');
const L = require('./_s16_lib');
const { rng, clamp, lerp, mix, shade, rgba, TAU, E, seg, deg } = C;
const { W, H } = C;

const T = { eger: 63.06, sih: 65.02, gaf: 66.30, dun: 67.58, ahi: 69.70, unu: 70.36 };
const MAN = { h: 600, gy: 1215, S: 0.34, T0: 61.9 };
const LIGHT = -2.3;
const TA = 61.9, TB = 71.7; // çizilebilir aralık (geçişler dahil)
const sm = L.sm;

// ---------- adam: faz, konum ----------
function uOf(t) { return (t - MAN.T0) + 0.12 * L.rampInt(t, 64.85, 65.25) - 0.36 * L.rampInt(t, 65.85, 66.85); }
function manX(t) { return 2 * MAN.S * uOf(t) * MAN.h; }

// ---------- kamera ----------
function camOf(t) {
  t = clamp(t, TA, TB);
  // 65–69: adama yumuşak itme (sağlık ve gaflet davranışı telefonda okunsun); 69.3–69.9 hafif geri çekilip arkadaki
  // kapıyı gösterir; 70.3'ten sonra kamera adamın önüne geçer, kapı sola kayıp kadrajdan çıkar.
  const push = E.inOutSine(seg(t, 64.85, 66.6));
  const back = E.inOutSine(seg(t, 68.55, 69.5));
  const pull = E.inOutSine(seg(t, 69.3, 69.95));
  const lead = E.inOutSine(seg(t, 70.25, 71.5));
  const pk = push * (1 - back);
  const z = 1 + 0.16 * pk - 0.045 * pull;
  const SX = 430 + 60 * pull - 170 * lead;
  const [bx, by] = R.breathe(t, 3, 16);
  const x = manX(t) - (SX - W / 2) / z + bx;
  const y = 960 - 30 * pk - 18 * pull + by;
  return { x, y, z };
}

// katmanların gerekli genişliği (kamera yolundan)
function layerBounds(f, y0, y1) {
  let x0 = Infinity, x1 = -Infinity;
  for (let t = TA; t <= TB + 1e-6; t += 0.05) {
    const c = camOf(t);
    const a = L.fromScreen(c, f, 0, 0), b = L.fromScreen(c, f, W, H);
    x0 = Math.min(x0, a[0]); x1 = Math.max(x1, b[0]);
  }
  x0 = Math.floor(x0 - 60); x1 = Math.ceil(x1 + 60);
  return { x0, x1, w: x1 - x0, y0, y1, h: y1 - y0 };
}

// ---------- uzak tepeler (f=0.14) ve kapı tepesi ----------
const FF = 0.14, FM = 0.4;
let GATE = null; // { lx, ly } orta katman (f=0.4) koordinatı: ebedî bahçe kapısı, uzak bir tepede
function gateSpot() {
  if (GATE) return GATE;
  // 69.8'de kapı ekranın solunda, adamın arkasında
  const c = camOf(69.8);
  const [lx] = L.fromScreen(c, FM, 205, 0);
  GATE = { lx, ly: 0 };
  GATE.ly = midTop(lx) + 4;
  return GATE;
}
function farTop(lx) {
  return 936 - 16 * Math.sin(lx * 0.0062 + 0.8) - 10 * Math.sin(lx * 0.017 + 2.1);
}
function farLayer() {
  const B = layerBounds(FF, 640, 1200);
  return { B, cv: R.cached('s16:far', B.w, B.h, (x) => {
    const r = rng(1601);
    const top = []; for (let i = 0; i <= 200; i++) { const lx = B.x0 + B.w * i / 200; top.push([lx - B.x0, farTop(lx) - B.y0]); }
    const poly = top.concat([[B.w, B.h], [0, B.h]]);
    x.save(); x.strokeStyle = rgba(P.UNDERPAINT, 0.45); x.lineWidth = 4; x.setLineDash([80, 150, 30, 200]); x.translate(1.5, -1.5); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#8CC9C8'; x.fillRect(0, 0, B.w, B.h); x.restore();
    P.bandFill(x, poly, { x0: 0, y0: 0, x1: B.w, y1: B.h, w: B.w, h: B.h }, ['#CDEBE0', '#9BD2CA', '#7BB9BE', '#6AA6B6'], { seed: 1602, wMin: 14, wMax: 26, lMin: 60, lMax: 200, stops: [0, 0.2, 0.55, 1], angle: 0.02 });
    for (let i = 0; i < 26; i++) {
      const k = r.int(2, 194), p0 = top[k], p1 = top[k + r.int(2, 5)];
      P.stroke(x, p0[0], p0[1] + r.range(8, 16), p1[0], p1[1] + r.range(8, 16), r.range(7, 12), rgba('#D9F0E2', r.range(0.35, 0.7)), r.int(1, 1e9), { detail: 0.4 });
    }
  }) };
}
// ---------- orta tepeler (f=0.4) ----------
function midTop(lx) { const bump = GATE ? 175 * Math.exp(-Math.pow(Math.abs(lx - GATE.lx) / 250, 4)) : 0; return 1002 - 22 * Math.max(0, Math.sin(lx * 0.0042 - 0.3)) ** 1.5 - 9 * Math.sin(lx * 0.019 + 2.1) - bump; }
function midLayer() {
  gateSpot();
  const B = layerBounds(FM, 760, 1250);
  return { B, cv: R.cached('s16:mid', B.w, B.h, (x) => {
    const r = rng(1611);
    const top = []; for (let i = 0; i <= 240; i++) { const lx = B.x0 + B.w * i / 240; top.push([lx - B.x0, midTop(lx) - B.y0]); }
    const poly = top.concat([[B.w, B.h], [0, B.h]]);
    x.save(); x.strokeStyle = rgba(P.UNDERPAINT, 0.6); x.lineWidth = 4; x.setLineDash([70, 140, 30, 220, 50, 160]); x.translate(1.5, -1.5); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#58B07E'; x.fillRect(0, 0, B.w, B.h); x.restore();
    P.bandFill(x, poly, { x0: 0, y0: 0, x1: B.w, y1: B.h, w: B.w, h: B.h }, ['#A3D978', '#6FC07C', '#3E9A6E', '#2F8A6A'], { seed: 1612, wMin: 14, wMax: 24, lMin: 60, lMax: 180, stops: [0, 0.15, 0.45, 1], angle: 0.02 });
    for (let i = 0; i < 40; i++) {
      const k = r.int(1, 234), p0 = top[k], p1 = top[k + r.int(2, 5)];
      P.stroke(x, p0[0], p0[1] + r.range(7, 14), p1[0], p1[1] + r.range(7, 14), r.range(6, 11), rgba('#B9E486', r.range(0.4, 0.8)), r.int(1, 1e9), { detail: 0.4 });
    }
    // sırtta minik serviler, yuvarlak ağaçlar, evler
    let lx = B.x0 + 30;
    while (lx < B.x1) {
      const kind = Math.abs(lx - GATE.lx) < 170 ? 'g' : r.pick(['c', 'c', 't', 't', 'h', 'g']);
      const gy = midTop(lx) - B.y0 + 6, gx = lx - B.x0;
      if (kind === 'c') R.cypress(x, gx, gy, r.range(46, 70), r.int(1, 99), { base: '#2C7A55', dark: '#185440', light: '#5CA867' });
      else if (kind === 't') {
        const s = r.range(22, 30);
        x.fillStyle = '#6B4A2E'; x.fillRect(gx - 2.5, gy - s * 0.5, 5, s * 0.5 + 2);
        const list = [P.blobPts(gx, gy - s * 1.15, s * 0.8, s * 0.66, r.int(1, 99), 0.12, 20), P.blobPts(gx - s * 0.45, gy - s * 0.8, s * 0.5, s * 0.42, r.int(1, 99), 0.12, 16), P.blobPts(gx + s * 0.48, gy - s * 0.82, s * 0.5, s * 0.42, r.int(1, 99), 0.12, 16)];
        P.toneUnion(x, list, { base: '#4AA059', dark: '#26704A', light: '#9ED46A', seed: r.int(1, 99), rimW: 2.5, dabs: 3, highlights: 2, texture: 0.3 });
      } else if (kind === 'h') {
        const s = r.range(22, 28);
        P.toneShape(x, P.rectPts(gx - s * 0.5, gy - s * 0.62, s, s * 0.62), { base: '#F6EBDD', dark: '#B9AEC9', light: '#FFFFFF', seed: r.int(1, 99), rim: false, shadowW: 0.28, dabs: 0, texture: 0.25, highlights: 0 });
        P.toneShape(x, [[gx - s * 0.62, gy - s * 0.6], [gx, gy - s * 1.05], [gx + s * 0.62, gy - s * 0.6]], { base: '#D9583B', dark: '#8E2E3A', light: '#F2875A', seed: r.int(1, 99), rim: false, shadowW: 0.3, dabs: 0, texture: 0.25, highlights: 0 });
        x.fillStyle = '#4A3A6A'; x.fillRect(gx - s * 0.1, gy - s * 0.32, s * 0.2, s * 0.32);
      }
      lx += r.range(40, 120);
    }
  }) };
}
// ---------- gök (f=0.03) ----------
const FS = 0.03;
function skyLayer() {
  const B = layerBounds(FS, -260, 1140);
  return { B, cv: R.cached('s16:sky', B.w, B.h, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, B.w, B.h);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: B.w, y1: B.h, w: B.w, h: B.h },
      ['#1C4FB0', '#2662C4', '#2E86CE', '#46ADD6', '#8FD3E4', '#CDEDEA', '#FBEFCF'],
      { seed: 1621, stops: [0, 0.18, 0.36, 0.54, 0.72, 0.86, 1], wMin: 22, wMax: 42, lMin: 90, lMax: 280, mixJitter: 0.06 });
  }) };
}
// ---------- zemin: patika + çayır (f=1) ----------
const PATH_TOP = (wx) => 1138 + 5 * Math.sin(wx * 0.013) + 3 * Math.sin(wx * 0.041 + 1);
const PATH_BOT = (wx) => 1290 + 6 * Math.sin(wx * 0.011 + 2) + 3 * Math.sin(wx * 0.037);
function groundLayer() {
  const B = layerBounds(1, 1100, 2040);
  return { B, cv: R.cached('s16:ground', B.w, B.h, (x) => {
    const r = rng(1631);
    const N = Math.ceil(B.w / 12);
    const topL = [], botL = [];
    for (let i = 0; i <= N; i++) { const wx = B.x0 + B.w * i / N; topL.push([wx - B.x0, PATH_TOP(wx) - B.y0]); botL.push([wx - B.x0, PATH_BOT(wx) - B.y0]); }
    // uzak kenar çimen şeridi (ağaç diplerini örter)
    const fr = topL.map(([a, b]) => [a, b - 22 - 6 * Math.sin(a * 0.05)]);
    const frPoly = fr.concat(topL.slice().reverse().map(([a, b]) => [a, b + 4]));
    x.fillStyle = '#5DB257'; x.fill(P.pathOf(frPoly));
    P.bandFill(x, frPoly, { x0: 0, y0: 0, x1: B.w, y1: 70, w: B.w, h: 70 }, ['#9ED64A', '#5DB257', '#3E9A55'], { seed: 1632, wMin: 8, wMax: 14, lMin: 30, lMax: 90 });
    for (let i = 0; i < B.w / 7; i++) {
      const k = r.int(0, N - 1), px = fr[k][0] + r.range(-6, 6), py = fr[k][1] + r.range(2, 18), hh = r.range(10, 24), a = r.range(-0.4, 0.4);
      P.stroke(x, px, py + 6, px + Math.sin(a) * hh, py - hh, r.range(3, 5), r.pick(['#9ED64A', '#C2E453', '#6DBA4C', '#3E9A55']), r.int(1, 1e9), { detail: 0, taper1: 0.3 });
    }
    // patika
    const pathPoly = topL.concat(botL.slice().reverse());
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 5; x.setLineDash([140, 60, 50, 120]); x.stroke(P.pathOf(botL, false)); x.restore();
    x.fillStyle = '#F2D08A'; x.fill(P.pathOf(pathPoly));
    P.bandFill(x, pathPoly, { x0: 0, y0: 30, x1: B.w, y1: 200, w: B.w, h: 170 }, ['#FBEBC2', '#F6DC9C', '#EFC67E', '#DDA864'], { seed: 1633, wMin: 12, wMax: 22, lMin: 60, lMax: 220, stops: [0, 0.3, 0.65, 1], angle: 0.01 });
    // çakıllar ve tekerlek izi darbeleri
    x.save(); x.clip(P.pathOf(pathPoly));
    for (let i = 0; i < B.w / 9; i++) {
      const wx = r.range(0, B.w), yy = lerp(PATH_TOP(wx + B.x0), PATH_BOT(wx + B.x0), r.range(0.1, 0.95)) - B.y0;
      if (r.chance(0.5)) { const s = r.range(2.5, 6); x.fillStyle = rgba(r.pick(['#C98E58', '#FFF4DA', '#B98A6A', '#E9B97A']), 0.9); x.beginPath(); x.ellipse(wx, yy, s * 1.4, s, 0, 0, TAU); x.fill(); }
      else P.stroke(x, wx, yy, wx + r.range(30, 90), yy + r.range(-2, 2), r.range(4, 8), rgba(r.pick(['#E1AE6C', '#FFF2CF']), 0.7), r.int(1, 1e9), { detail: 0.3 });
    }
    x.restore();
    // çayır
    const mPoly = botL.concat([[B.w, B.h], [0, B.h]]);
    x.fillStyle = '#5DB257'; x.fill(P.pathOf(mPoly));
    P.bandFill(x, mPoly, { x0: 0, y0: 180, x1: B.w, y1: B.h, w: B.w, h: B.h - 180 }, ['#B4E058', '#86CC50', '#5DB257', '#45A253', '#34914E', '#2A7D48'], { seed: 1634, wMin: 18, wMax: 34, lMin: 80, lMax: 260, stops: [0, 0.07, 0.25, 0.48, 0.72, 1], angle: 0.015 });
    // yakın kenar çimeni (patikanın önünde)
    for (let i = 0; i < B.w / 5; i++) {
      const k = r.int(0, N - 1), px = botL[k][0] + r.range(-6, 6), py = botL[k][1] + r.range(-2, 14), hh = r.range(12, 30), a = r.range(-0.45, 0.45);
      P.stroke(x, px, py + 8, px + Math.sin(a) * hh, py - hh * 0.8, r.range(3.5, 6), r.pick(['#9ED64A', '#C2E453', '#6DBA4C', '#4E9E4C']), r.int(1, 1e9), { detail: 0, taper1: 0.3 });
    }
    // çayırda seyrek beyaz-sarı benekler: yalnız patika dibinde ve alt kenarda (anlam bandı sakin kalsın)
    for (let i = 0; i < B.w / 6; i++) {
      const wx = r.range(0, B.w);
      const band = r.chance(0.45) ? r.range(1305, 1345) : r.range(1600, 1980);
      const s = r.range(2.5, 5.5) * (band > 1600 ? 1.4 : 1);
      x.fillStyle = rgba(r.pick(['#FFF6E2', '#FFF6E2', '#F7D54A', '#F59AC0', '#FFFFFF']), 0.9);
      x.beginPath(); x.ellipse(wx, band - B.y0, s * 1.3, s, 0, 0, TAU); x.fill();
    }
  }) };
}
// ---------- yol ağaçları (f=1) ----------
const TREE_T = [59.6, 61.35, 63.05, 64.45, 67.7, 72.1]; // gövdenin adamın arkasından geçtiği anlar
let TREES = null;
function trees() {
  if (TREES) return TREES;
  const variants = [
    { s: 280, seed: 31, trunkH: 770, leaf: '#3E9B4F', leafDark: '#17573A', leafLight: '#9ED64A' },
    { s: 262, seed: 37, trunkH: 800, leaf: '#46A24E', leafDark: '#1E5E3C', leafLight: '#B0DE52' },
    { s: 296, seed: 43, trunkH: 750, leaf: '#379350', leafDark: '#145238', leafLight: '#8FD04C' },
  ];
  TREES = TREE_T.map((tc, i) => {
    const v = variants[i % 3];
    const spr = L.alleyTree('s16v' + (i % 3), v.s, v);
    const X = manX(tc) + 10;
    return { X, spr, flip: i % 2 ? -1 : 1, i };
  });
  // çiçek açma ve meyveler ("dünyayı hoş gösterir")
  for (const tr of TREES) {
    const r = rng(1700 + tr.i);
    const v = variants[tr.i % 3];
    const ccx = 0, ccy = -(v.trunkH + 0.42 * v.s); // taç merkezi (çapaya göre)
    const sx0 = L.toScreen(camOf(T.dun), 1, tr.X, 0)[0];
    const wave = (dx) => T.dun - 0.08 + 0.0006 * Math.abs(sx0 + dx - 430) + r.range(0, 0.18);
    tr.blossoms = [];
    for (let j = 0; j < 38; j++) {
      const a = r.range(0, TAU), d = Math.sqrt(r.next()) * 0.95;
      const dx = ccx + Math.cos(a) * v.s * 0.98 * d, dy = ccy + Math.sin(a) * v.s * 0.5 * d;
      tr.blossoms.push({ dx, dy, ci: r.int(0, 2), sc: r.range(1.1, 1.6), rot: r.range(-0.5, 0.5), tPop: wave(dx) });
    }
    tr.fruits = [];
    for (let j = 0; j < 8; j++) {
      const u = (j + 0.5) / 8 * 1.5 - 0.75 + r.range(-0.05, 0.05);
      const dx = u * 0.85 * v.s, dy = ccy + v.s * (0.1 + 0.2 * Math.sqrt(1 - u * u)) + r.range(-10, 6);
      tr.fruits.push({ dx, dy, len: r.range(10, 20), ci: (tr.i + j) % 4, ph: r.range(0, TAU), tPop: wave(dx) + 0.12 });
    }
  }
  return TREES;
}
// ---------- POP eden çiçekler (f=1) ----------
let FLW = null;
function flowers() {
  if (FLW) return FLW;
  const r = rng(1801);
  const c0 = camOf(T.dun), c1 = camOf(TB);
  const xa = L.fromScreen(c0, 1, -80, 0)[0], xb = L.fromScreen(c1, 1, W + 80, 0)[0];
  FLW = [];
  const add = (wx, wy, s, row) => {
    const sx0 = L.toScreen(c0, 1, wx, wy)[0];
    FLW.push({ wx, wy, s, ci: r.int(0, 4), seed: r.int(1, 40), row, tPop: T.dun - 0.05 + 0.0007 * Math.abs(sx0 - 430) + r.range(0, 0.1), tilt: r.range(-0.12, 0.12) });
  };
  for (let wx = xa; wx < xb; wx += r.range(60, 110)) add(wx, PATH_TOP(wx) - 6, 26, 0);
  for (let wx = xa; wx < xb; wx += r.range(80, 140)) add(wx, PATH_BOT(wx) + 12, 38, 1);
  for (let wx = xa; wx < xb; wx += r.range(110, 190)) add(wx, r.range(1650, 1720), 56, 2);
  FLW.sort((a, b) => a.wy - b.wy);
  return FLW;
}

// ---------- ön plan öbekleri (f=1.3) ----------
const FG = 1.3;
let FGC = null;
function fgClumps() {
  if (FGC) return FGC;
  const B = layerBounds(FG, 0, 0), r = rng(1711);
  FGC = [];
  for (let x = B.x0; x < B.x1; x += r.range(260, 520)) FGC.push({ x, y: 1990 + r.range(-20, 30), s: r.range(300, 380), v: r.int(0, 2), flip: r.sign() });
  return FGC;
}
// ---------- gök nesneleri ----------
function sunSpr() { return L.sprite('s16sun2', 600, 600, 300, 300, (x) => L.cleanSun(x, 300, 300, 82, { seed: 4 })); }
function cloudSpr(k, s, seed) { return L.sprite('s16cl' + k, s * 2.6, s * 1.5, s * 1.3, s * 0.95, (x) => R.cloud(x, s * 1.3, s * 0.95, s, seed, { lightAng: -2.0 })); }

// ---------- adam pozu ----------
// elma eli (yakın kol) hedefleri: yerel, boy=1
function appleArm(t, p, mxw) {
  const sk = M.skeleton(p, 1);
  const sh = sk.armN.shoulder, hc = sk.headC;
  const AP = appleSpot();
  const tgtA = [(AP.x - 18 - mxw) / MAN.h, (AP.y + 6 - MAN.gy) / MAN.h];
  const mouth = [hc[0] + 0.068, hc[1] + 0.083];      // bilek: elma ağız kenarında, el alt yarısını kavrar
  const chest = [sh[0] + 0.15, sh[1] + 0.2 + 0.006 * Math.sin(t * 4.4)];
  const e = (a, b) => E.inOutSine(seg(t, a, b));
  let tg, ha;
  if (t < T_PICK) { tg = tgtA; ha = deg(95); }
  else if (t < 66.42) { const k = e(T_PICK, 66.42); tg = [lerp(tgtA[0], mouth[0], k), lerp(tgtA[1], mouth[1], k)]; ha = lerp(deg(95), deg(165), k); }
  else if (t < 66.68) { tg = mouth; ha = deg(165); }
  else if (t < 69.86) { const k = e(66.68, 67.0); tg = [lerp(mouth[0], chest[0], k), lerp(mouth[1], chest[1], k)]; ha = lerp(deg(165), deg(120), k); }
  else if (t < 70.06) { const k = e(69.86, 70.06); tg = [lerp(chest[0], mouth[0], k), lerp(chest[1], mouth[1], k)]; ha = lerp(deg(120), deg(165), k); }
  else if (t < 70.36) { tg = mouth; ha = deg(165); }
  else { const k = e(70.36, 70.66); tg = [lerp(mouth[0], chest[0], k), lerp(mouth[1], chest[1], k)]; ha = lerp(deg(165), deg(120), k); }
  const w = sm((t - 65.86) / 0.24);
  if (w <= 0.001) return p;
  const q = Wk.reach(p, tg, 'N', w, ha);
  q.grip = Math.max(q.grip ?? 0, 0.55 * sm((t - (T_PICK - 0.04)) / 0.08));
  return q;
}
function manPose(t) {
  const u = uOf(t), S = MAN.S;
  const D = 2 * S * u;
  const legs = Wk.steadyLegs(u, S, 0);
  const health = sm((t - 64.85) / 0.3) * (1 - sm((t - 65.8) / 0.4));
  const carefree = sm((t - 66.0) / 0.6);
  const bite = (a, b) => sm((t - a) / 0.1) * (1 - sm((t - b) / 0.12));
  const biting = Math.max(bite(66.4, 66.66), bite(70.04, 70.34));
  const lookUp = sm((t - 67.45) / 0.5) * (1 - sm((t - 69.2) / 0.6));
  const lookApple = Math.max(sm((t - 66.05) / 0.25) * (1 - sm((t - 66.75) / 0.3)), sm((t - 69.75) / 0.2) * (1 - sm((t - 70.45) / 0.3)), 0.35 * sm((t - 70.6) / 0.5));
  const res = Wk.evalWalker({
    D, legs, age: 0,
    armAmp: deg(30) + deg(8) * health - deg(14) * carefree,
    lean: deg(3) + deg(2) * health - deg(4) * carefree,
    legOpts: { lift: 0.06 + 0.02 * health - 0.01 * carefree },
  });
  let p = res.pose;
  p.head = p.head - deg(6) - deg(4) * health - deg(2) * carefree - deg(15) * lookUp + deg(12) * lookApple;
  p.neck = p.neck - deg(3) * health - deg(6) * lookUp + deg(4) * lookApple;
  p.mouth = 0.42 + 0.25 * health + 0.2 * carefree + 0.1 * lookUp;
  if (biting > 0.01) p.mouth = lerp(p.mouth, 0.05, biting);
  // çiğneme: ısırıktan sonra kısa ağız hareketi
  const chew = Math.max(seg(t, 66.7, 67.4) < 1 && t > 66.7 ? 1 : 0, seg(t, 70.4, 71.1) < 1 && t > 70.4 ? 1 : 0);
  if (chew) p.mouth += 0.18 * Math.sin(t * 22);
  p.eye = lerp(1, 0.72, carefree) * (1 - 0.6 * biting) + 0.25 * lookUp;
  p.brow = -0.1 * carefree;
  p.elbowF += deg(4) * carefree;
  p = appleArm(t, p, D * MAN.h);
  // 65.02 "sıhhat": küçük, neşeli bir sekiş
  const hop = Math.sin(Math.PI * seg(t, 64.98, 65.36)) * 26;
  return { p, x: D * MAN.h, y: MAN.gy - hop, hop };
}

// ---------- çiçek kümesi ve meyve sprite'ları ----------
const BLOSSOM = [['#F9C6DA', '#D9789E', '#FFE36A'], ['#FFF4F8', '#C9A6D6', '#FFD24A'], ['#F7A8C8', '#B4507E', '#FFE9A0']];
function blossomSpr(ci) {
  return L.sprite('s16bl' + ci, 70, 60, 35, 30, (x) => {
    const c = BLOSSOM[ci], r = rng(1740 + ci);
    for (let i = 0; i < 4; i++) R.flower(x, 35 + r.range(-18, 18), 30 + r.range(-12, 12), r.range(9, 13), 1741 + ci * 7 + i, { petals: 5, color: c[0], dark: c[1], inner: c[2], tilt: r.range(-0.4, 0.4) });
  });
}
const FRUIT = [['#F59A2E', '#B4561A', '#FFC872'], ['#E2384A', '#8E1830', '#FF8A8A'], ['#F2C94A', '#B48A1A', '#FFE9A0'], ['#9A4AB8', '#53206E', '#D29AF0']];
function fruitSpr(ci, rr = 17) {
  return L.sprite('s16fr' + ci, rr * 3, rr * 3.2, rr * 1.5, rr * 0.5, (x) => {
    const c = FRUIT[ci], cx = rr * 1.5, cy = rr * 0.5 + rr * 0.35 + rr;
    x.strokeStyle = '#5A3A22'; x.lineWidth = Math.max(2, rr * 0.12); x.beginPath(); x.moveTo(cx, rr * 0.5); x.lineTo(cx + rr * 0.05, cy - rr * 0.9); x.stroke();
    R.leaf(x, cx + rr * 0.05, cy - rr * 0.85, rr * 0.9, -0.5, 1750 + ci, { base: '#3E9B4F', dark: '#1F6B3A', light: '#9ED64A' });
    P.toneShape(x, P.ellipsePts(cx, cy, rr, rr * 0.95, 32), { base: c[0], dark: c[1], light: c[2], rimW: 2.5, shadowW: 0.24, lightW: 0.16, texture: 0.25, dabs: 2, highlights: 0, seed: 1755 + ci });
    P.curveStroke(x, [[cx - rr * 0.55, cy - rr * 0.15], [cx - rr * 0.45, cy - rr * 0.45], [cx - rr * 0.2, cy - rr * 0.62]], rr * 0.14, 'rgba(255,255,255,0.75)', 1758 + ci, { taper: true, bristles: 0, detail: 0 });
  });
}
// ---------- elma ağacı (yol kenarı) ve elma ----------
const T_PICK = 66.12;
let APPLE = null;
function appleSpot() {
  if (APPLE) return APPLE;
  APPLE = { x: manX(T_PICK) + 160, y: 836 };
  return APPLE;
}
function appleSpr(bite = 0) {
  const rr = 21;
  return L.sprite('s16apple' + bite, rr * 3, rr * 3, rr * 1.5, rr * 1.6, (x) => {
    const cx = rr * 1.5, cy = rr * 1.6;
    x.strokeStyle = '#5A3A22'; x.lineWidth = 3; x.beginPath(); x.moveTo(cx + 1, cy - rr * 0.8); x.lineTo(cx + 4, cy - rr * 1.25); x.stroke();
    R.leaf(x, cx + 4, cy - rr * 1.15, rr * 0.8, -0.4, 1761, { base: '#3E9B4F', dark: '#1F6B3A', light: '#9ED64A' });
    const body = P.smoothPts([[cx, cy - rr * 0.78], [cx + rr * 0.7, cy - rr * 0.95], [cx + rr * 1.0, cy - rr * 0.2], [cx + rr * 0.7, cy + rr * 0.8], [cx, cy + rr * 0.92], [cx - rr * 0.7, cy + rr * 0.8], [cx - rr * 1.0, cy - rr * 0.2], [cx - rr * 0.7, cy - rr * 0.95]], true, 6);
    P.toneShape(x, body, { base: '#D8323E', dark: '#8A1830', light: '#FF7A6A', rimW: 2.5, shadowW: 0.22, lightW: 0.16, texture: 0.25, dabs: 2, highlights: 0, seed: 1762 });
    P.curveStroke(x, [[cx - rr * 0.6, cy - rr * 0.1], [cx - rr * 0.5, cy - rr * 0.45], [cx - rr * 0.25, cy - rr * 0.65]], rr * 0.15, 'rgba(255,255,255,0.75)', 1763, { taper: true, bristles: 0, detail: 0 });
    if (bite > 0) {
      // ısırık: sağ üstte açık sarı iç ve kıvrık kenar
      const br = rr * (bite > 1 ? 0.62 : 0.45);
      const bx = cx - rr * 0.95, by = cy - rr * 0.1;
      x.save(); x.clip(P.pathOf(body));
      x.fillStyle = '#FFF2C8'; x.beginPath(); x.arc(bx, by, br, 0, TAU); x.fill();
      x.strokeStyle = '#E8D296'; x.lineWidth = 2; x.beginPath(); x.arc(bx, by, br * 0.92, -Math.PI * 0.45, Math.PI * 0.45); x.stroke();
      x.restore();
      x.save(); x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.arc(bx - br * 0.55, by, br * 0.62, 0, TAU); x.fill(); x.restore();
    }
  });
}
function appleTreeSpr() {
  return L.sprite('s16appletree', 460, 520, 230, 514, (x) => {
    const r = rng(1771), bx = 230, by = 514;
    const trunk = P.smoothPts([[bx - 16, by], [bx - 11, by - 150], [bx - 26, by - 250], [bx - 6, by - 246], [bx + 4, by - 170], [bx + 20, by - 250], [bx + 30, by - 240], [bx + 12, by - 150], [bx + 17, by]], true, 5);
    P.toneShape(x, trunk, { base: '#7A4A2E', dark: '#46261A', light: '#A8703F', seed: 1772, shadowW: 0.3, texture: 0.5, strokeAng: Math.PI / 2, dabs: 4, rimW: 3 });
    const cy = by - 300, list = [];
    for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU + r.range(-0.2, 0.2), rr = r.range(62, 80); list.push(P.blobPts(bx + Math.cos(a) * 118, cy + Math.sin(a) * 76, rr, rr * 0.88, 1773 + i, 0.14, 26)); }
    list.push(P.blobPts(bx, cy - 8, 132, 98, 1790, 0.1, 30));
    P.toneUnion(x, list, { base: '#4AA552', dark: '#1E5E3C', light: '#B0DE52', seed: 1791, shadowW: 0.16, lightW: 0.07, strokeAng: -0.5, dabs: 22, rimW: 4 });
    for (let i = 0; i < 60; i++) {
      const a = r.range(0, TAU), d = r.range(0.2, 0.9), px = bx + Math.cos(a) * 170 * d, py = cy + Math.sin(a) * 110 * d;
      const lit = Math.cos(a + 2.3) > 0.1, ang = a + Math.PI / 2 + r.range(-0.4, 0.4), len = r.range(14, 30);
      P.stroke(x, px - Math.cos(ang) * len / 2, py - Math.sin(ang) * len / 2, px + Math.cos(ang) * len / 2, py + Math.sin(ang) * len / 2, r.range(7, 12), lit ? (r.chance(0.5) ? '#B0DE52' : '#CFEA6A') : (r.chance(0.5) ? '#1E5E3C' : '#2A7044'), r.int(1, 1e9), { detail: 0.5, taper1: 0.5 });
    }
    for (let i = 0; i < 11; i++) {
      const a = r.range(0, TAU), d = r.range(0.35, 0.85), px = bx + Math.cos(a) * 160 * d, py = cy + Math.sin(a) * 100 * d;
      P.toneShape(x, P.ellipsePts(px, py, 12, 11.5, 18), { base: '#D8323E', dark: '#8A1830', light: '#FF7A6A', rim: false, shadowW: 0.28, lightW: 0.2, texture: 0.2, dabs: 0, highlights: 0, seed: 1795 + i });
      x.fillStyle = 'rgba(255,255,255,0.8)'; x.beginPath(); x.arc(px - 4, py - 4, 2.6, 0, TAU); x.fill();
    }
  });
}
// ---------- kelebek ----------
function butterfly(ctx, x, y, s, phase, cols) {
  const f = Math.abs(Math.cos(phase)) * 0.85 + 0.15;
  const [c1, c2, tip] = cols;
  ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(phase * 0.3) * 0.25);
  for (const sg of [-1, 1]) {
    const up = P.smoothPts([[0, -0.05], [sg * 0.35 * f, -0.55], [sg * 0.85 * f, -0.62], [sg * 0.92 * f, -0.2], [sg * 0.4 * f, 0.02]], true, 5).map(([a, b]) => [a * s, b * s]);
    const lo = P.smoothPts([[0, 0.02], [sg * 0.55 * f, 0.08], [sg * 0.62 * f, 0.45], [sg * 0.25 * f, 0.5]], true, 5).map(([a, b]) => [a * s, b * s]);
    ctx.fillStyle = shade(c1, -0.06); ctx.fill(P.pathOf(lo));
    ctx.fillStyle = c1; ctx.fill(P.pathOf(up));
    ctx.save(); ctx.clip(P.pathOf(up));
    ctx.fillStyle = c2; ctx.beginPath(); ctx.ellipse(sg * 0.42 * f * s, -0.28 * s, 0.2 * f * s + 0.5, 0.17 * s, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = tip; ctx.beginPath(); ctx.ellipse(sg * 0.9 * f * s, -0.62 * s, 0.25 * f * s + 0.5, 0.22 * s, 0, 0, TAU); ctx.fill();
    ctx.restore();
  }
  ctx.strokeStyle = tip; ctx.lineWidth = Math.max(1.5, s * 0.1); ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, -0.25 * s); ctx.lineTo(0, 0.42 * s); ctx.stroke();
  ctx.restore();
}
const BFLY = [[['#F59A2E', '#FFD45A', '#3A2350'], 0.0, 260, -380], [['#F07BB2', '#FFE0F0', '#4A2350'], 1.7, -180, -470], [['#4FA8E8', '#CFF0FF', '#23305A'], 3.1, 380, -560]];

// ---------- ebedî bahçe kapısı (orta katman, uzak tepe) ----------
// sade, güneşli bir bahçe kapısı: alçak taş duvar, kemerli kapı, ardında meyve ağaçları (ışıma, hale, hüzme YOK)
function gardenSpr() {
  return L.sprite('s16garden', 460, 330, 230, 310, (x) => {
    const r = rng(1811), base = 310;
    const stone = '#E6CFA2', stoneD = '#A8928E', stoneL = '#FFF0CC';
    // duvarın ardındaki meyve ağaçları
    const trees = [[55, 175, 62], [128, 150, 70], [205, 138, 58], [292, 146, 72], [372, 162, 64], [430, 186, 48]];
    for (const [tx, ty, ts] of trees) {
      x.fillStyle = '#6B4A2E'; x.fillRect(tx - 4, ty, 8, base - ty);
      const list = [P.blobPts(tx, ty, ts, ts * 0.8, 1812 + tx, 0.14, 24), P.blobPts(tx - ts * 0.5, ty + ts * 0.3, ts * 0.55, ts * 0.45, 1813 + tx, 0.14, 18), P.blobPts(tx + ts * 0.5, ty + ts * 0.28, ts * 0.55, ts * 0.45, 1814 + tx, 0.14, 18)];
      P.toneUnion(x, list, { base: '#4AA552', dark: '#24683E', light: '#A8DA58', seed: 1815 + tx, rimW: 3, dabs: 6, highlights: 3, texture: 0.35 });
      for (let i = 0; i < 6; i++) { const a = r.range(0, TAU), d = r.range(0.2, 0.75); const fx = tx + Math.cos(a) * ts * d, fy = ty + Math.sin(a) * ts * 0.7 * d; x.fillStyle = r.pick(['#E2384A', '#F59A2E', '#F2C94A']); x.beginPath(); x.arc(fx, fy, r.range(5, 7), 0, TAU); x.fill(); x.fillStyle = 'rgba(255,255,255,0.7)'; x.beginPath(); x.arc(fx - 1.6, fy - 1.6, 1.6, 0, TAU); x.fill(); }
    }
    // alçak bahçe duvarı
    const wallTop = base - 64;
    P.toneShape(x, P.rectPts(12, wallTop, 436, 64), { base: stone, dark: stoneD, light: stoneL, seed: 1820, shadowW: 0.18, lightW: 0.1, dabs: 8, strokeAng: 0, rimW: 3 });
    x.strokeStyle = rgba('#9A826E', 0.55); x.lineWidth = 2;
    for (let i = 0; i < 12; i++) { const sx = 28 + i * 36; x.beginPath(); x.moveTo(sx, wallTop + (i % 2 ? 6 : 34)); x.lineTo(sx, wallTop + (i % 2 ? 32 : 62)); x.stroke(); }
    x.beginPath(); x.moveTo(14, wallTop + 33); x.lineTo(446, wallTop + 33); x.stroke();
    P.toneShape(x, P.roundRectPts(6, wallTop - 10, 448, 14, 5), { base: '#F2DDB2', dark: stoneD, light: '#FFF6DC', seed: 1821, rim: false, shadowW: 0.3, dabs: 3 });
    // kemerli kapı: dış kemer + içte bahçe görünümü
    const cx = 230, ow = 132, oh = 206, iw = 78, ih = 160;
    const outer = P.smoothPts([[cx - ow / 2, base], [cx - ow / 2, base - oh * 0.62], [cx - ow * 0.34, base - oh * 0.93], [cx, base - oh], [cx + ow * 0.34, base - oh * 0.93], [cx + ow / 2, base - oh * 0.62], [cx + ow / 2, base]], false, 6).concat([[cx + ow / 2, base]]);
    P.toneShape(x, outer, { base: stone, dark: stoneD, light: stoneL, seed: 1822, shadowW: 0.16, lightW: 0.1, dabs: 6, strokeAng: Math.PI / 2, rimW: 3 });
    const inner = P.smoothPts([[cx - iw / 2, base], [cx - iw / 2, base - ih * 0.62], [cx - iw * 0.32, base - ih * 0.92], [cx, base - ih], [cx + iw * 0.32, base - ih * 0.92], [cx + iw / 2, base - ih * 0.62], [cx + iw / 2, base]], false, 6).concat([[cx + iw / 2, base]]);
    x.save(); x.clip(P.pathOf(inner));
    x.fillStyle = '#9ED8E6'; x.fillRect(cx - iw, base - ih - 4, iw * 2, ih);
    x.fillStyle = '#7CC45C'; x.fillRect(cx - iw, base - ih * 0.42, iw * 2, ih);
    x.fillStyle = '#5DB257'; x.fillRect(cx - iw, base - ih * 0.25, iw * 2, ih);
    P.toneUnion(x, [P.blobPts(cx - 8, base - ih * 0.62, 34, 28, 1823, 0.14, 20), P.blobPts(cx + 22, base - ih * 0.5, 26, 22, 1824, 0.14, 18)], { base: '#4AA552', dark: '#24683E', light: '#A8DA58', seed: 1825, rim: false, dabs: 3, highlights: 2, texture: 0.3 });
    x.fillStyle = '#E2384A'; for (const [fx, fy] of [[cx - 18, base - ih * 0.66], [cx + 2, base - ih * 0.56], [cx + 26, base - ih * 0.52]]) { x.beginPath(); x.arc(fx, fy, 5, 0, TAU); x.fill(); }
    x.fillStyle = '#F2D9A0'; x.beginPath(); x.moveTo(cx - 8, base - ih * 0.25); x.lineTo(cx + 8, base - ih * 0.25); x.lineTo(cx + iw * 0.4, base); x.lineTo(cx - iw * 0.4, base); x.closePath(); x.fill();
    x.restore();
    x.strokeStyle = rgba('#8E7A6A', 0.7); x.lineWidth = 2.5; x.stroke(P.pathOf(inner, false));
    // kemer taşları (ince derzler)
    for (let i = 1; i < 8; i++) { const a = Math.PI + (i / 8) * Math.PI; const r0 = iw * 0.5 + 2, r1 = ow * 0.5 - 2; const yc = base - ih * 0.62; x.beginPath(); x.moveTo(cx + Math.cos(a) * r0, yc + Math.sin(a) * r0 * 1.35); x.lineTo(cx + Math.cos(a) * r1, yc + Math.sin(a) * r1 * 1.12); x.stroke(); }
  });
}
function drawGate(ctx, t, cam) {
  const G = gateSpot();
  const gA = sm((t - 69.4) / 0.4);
  if (gA <= 0.003) return;
  const away = sm((t - 70.45) / 0.95);           // adam uzaklaştıkça odaktan çıkar
  ctx.save(); L.view(ctx, cam, FM);
  if (away > 0.02) ctx.filter = `blur(${(4.5 * away).toFixed(2)}px)`;
  ctx.globalAlpha = gA * (1 - 0.3 * away);
  L.put(ctx, gardenSpr(), G.lx, G.ly + 6, 0.8);
  ctx.restore();
}

module.exports = {
  _dbg: { camOf, manX, uOf, gateSpot, trees },
  init() { skyLayer(); farLayer(); midLayer(); groundLayer(); trees(); flowers(); fgClumps(); sunSpr(); appleTreeSpr(); for (let i = 0; i < 3; i++) appleSpr(i); for (let i = 0; i < 3; i++) blossomSpr(i); for (let i = 0; i < 4; i++) fruitSpr(i); },
  draw(ctx, t) {
    const tc = clamp(t, TA, TB);
    const cam = camOf(tc);
    // gök
    const sky = skyLayer();
    ctx.save(); L.view(ctx, cam, FS);
    ctx.drawImage(sky.cv, sky.B.x0, sky.B.y0);
    L.put(ctx, sunSpr(), 200, 300, 1, tc * 0.04);
    for (const [k, s, seed, x0, y0, v] of [['a', 120, 3, 760, 470, 8], ['b', 80, 8, 350, 620, 5], ['c', 64, 12, 1000, 700, 10], ['d', 96, 21, 1450, 520, 6]]) L.put(ctx, cloudSpr(k, s, seed), x0 + v * (tc - 62) + FS * 0 , y0);
    ctx.restore();
    // kuşlar (ekran)
    ctx.save(); ctx.strokeStyle = '#2A3A6A'; ctx.lineCap = 'round'; ctx.lineWidth = 3;
    for (let i = 0; i < 4; i++) {
      const bx = 1150 - (tc - 62.0) * (55 + i * 7) - i * 52, by = 560 + Math.sin(i * 2.1) * 30 + Math.sin(tc * 2 + i) * 4;
      if (bx < -40) continue;
      const fl = Math.sin(tc * 10 + i * 1.7) * 6, s = 11 - i;
      ctx.beginPath(); ctx.moveTo(bx - s, by - fl * 0.6); ctx.quadraticCurveTo(bx - s * 0.4, by - 4, bx, by); ctx.quadraticCurveTo(bx + s * 0.4, by - 4, bx + s, by - fl * 0.6); ctx.stroke();
    }
    ctx.restore();
    // uzak tepeler + kapı + sis
    const far = farLayer();
    ctx.save(); L.view(ctx, cam, FF); ctx.drawImage(far.cv, far.B.x0, far.B.y0); ctx.restore();
    const mid = midLayer();
    ctx.save(); L.view(ctx, cam, FM); ctx.drawImage(mid.cv, mid.B.x0, mid.B.y0); ctx.restore();
    drawGate(ctx, tc, cam);

    // ---- dünya (f=1) ----
    ctx.save(); L.view(ctx, cam, 1);
    const vx0 = L.fromScreen(cam, 1, 0, 0)[0], vx1 = L.fromScreen(cam, 1, W, 0)[0];
    const TR = trees();
    for (const tr of TR) {
      if (tr.X < vx0 - 400 || tr.X > vx1 + 400) continue;
      const sway = Math.sin(tc * 0.9 + tr.i) * 0.004;
      L.put(ctx, tr.spr, tr.X, 1134, 1, sway, 1, tr.flip);
    }
    const g = groundLayer();
    ctx.drawImage(g.cv, g.B.x0, g.B.y0);
    // çiçek açan taçlar ve renkli meyveler
    for (const tr of TR) {
      if (tr.X < vx0 - 400 || tr.X > vx1 + 400) continue;
      for (const b of tr.blossoms) {
        if (tc < b.tPop) continue;
        L.put(ctx, blossomSpr(b.ci), tr.X + b.dx, 1134 + b.dy, b.sc * C.pop(tc, b.tPop, 0.45, 2.2), b.rot + Math.sin(tc * 1.3 + b.dx) * 0.05);
      }
      for (const f of tr.fruits) {
        if (tc < f.tPop) continue;
        const pk = C.pop(tc, f.tPop, 0.5, 2.0), ang = 0.06 * Math.sin(tc * 2.1 + f.ph);
        const ax = tr.X + f.dx, ay = 1134 + f.dy, len = f.len * Math.min(1, pk);
        ctx.strokeStyle = '#5A3A22'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(ax + Math.sin(ang) * len, ay + Math.cos(ang) * len); ctx.stroke();
        L.put(ctx, fruitSpr(f.ci), ax + Math.sin(ang) * len, ay + Math.cos(ang) * len, pk, -ang);
      }
    }
    // yol kenarındaki elma ağacı (koparılacak elma ayrıca)
    const AP = appleSpot();
    L.put(ctx, appleTreeSpr(), AP.x + 70, 1134, 1, Math.sin(tc * 1.1) * 0.006);
    if (tc < T_PICK) L.put(ctx, appleSpr(0), AP.x, AP.y, 1, Math.sin(tc * 2) * 0.05);
    // patikada adamın gölgesi + POP eden çiçekler (arka sıra)
    const ms = manPose(tc);
    const FL = flowers();
    const drawFlowers = (row) => {
      for (const f of FL) {
        if (f.row !== row || tc < f.tPop || f.wx < vx0 - 100 || f.wx > vx1 + 100) continue;
        const pk = C.pop(tc, f.tPop, 0.5, 2.3);
        L.put(ctx, L.flowerSpr(f.ci, 40, f.seed), f.wx, f.wy, (f.s / 40) * pk, f.tilt + Math.sin(tc * 1.8 + f.wx) * 0.04);
        const k = seg(tc, f.tPop, f.tPop + 0.6);
        if (k > 0 && k < 1) for (let i = 0; i < 4; i++) { const a = i * 1.57 + f.seed, d = f.s * (1.2 + k * 1.2); L.star4(ctx, f.wx + Math.cos(a) * d, f.wy - f.s * 1.9 + Math.sin(a) * d, f.s * 0.35 * Math.sin(Math.PI * k), Math.sin(Math.PI * k), '#FFF6D6'); }
        ctx.globalAlpha = 1;
      }
    };
    drawFlowers(0);
    ctx.fillStyle = rgba('#7A5A3A', 0.22 * (1 - ms.hop / 60)); ctx.beginPath(); ctx.ellipse(ms.x + 8, MAN.gy + 4, MAN.h * 0.15 * (1 - ms.hop / 120), 11, 0, 0, TAU); ctx.fill();
    // adam (elinde elma)
    // elma, yakın koldan ÖNCE çizilir (mid): el elmanın alt yarısını kavrar, önkol dirsekten ele görünür
    const holdApple = (c, sk2) => {
      if (tc < T_PICK) return;
      const wr = sk2.armN.wrist, tp = sk2.armN.tip;
      L.put(c, appleSpr(tc > 70.18 ? 2 : tc > 66.6 ? 1 : 0), lerp(wr[0], tp[0], 0.92), lerp(wr[1], tp[1], 0.92) - 4, 1, 0.1);
    };
    M.drawMan(ctx, ms.p, { x: ms.x, y: ms.y, h: MAN.h, light: LIGHT, mid: holdApple });
    // kelebekler (adamın çevresinde, 67.58'den sonra)
    const bA = sm((tc - 67.5) / 0.4);
    if (bA > 0.01) for (const [cols, ph, ox, oy] of BFLY) {
      const bx = ms.x + ox + Math.sin(tc * 1.3 + ph) * 70 + Math.sin(tc * 3.7 + ph) * 16, by = ms.y + oy + Math.sin(tc * 2.1 + ph * 2) * 40;
      ctx.save(); ctx.globalAlpha = bA; butterfly(ctx, bx, by, 31, tc * 21 + ph * 5, cols); ctx.restore();
    }
    drawFlowers(1);
    drawFlowers(2);
    ctx.restore();
    // ön plan öbekleri (f=1.3)
    ctx.save(); L.view(ctx, cam, FG);
    const fx0 = L.fromScreen(cam, FG, -200, 0)[0], fx1 = L.fromScreen(cam, FG, W + 200, 0)[0];
    for (const c of fgClumps()) {
      if (c.x < fx0 || c.x > fx1) continue;
      L.put(ctx, L.clumpSpr('s16fg' + c.v, c.s, 1720 + c.v), c.x, c.y, 1, Math.sin(tc * 1.6 + c.x) * 0.025, 1, c.flip);
    }
    ctx.restore();

    // "dünyayı hoş gösterir": sıcak, tatlı renk ve hafif parıltı (üslup)
    const sw = sm((tc - 67.5) / 0.6) * (1 - 0.85 * sm((tc - 69.2) / 0.4));
    if (sw > 0.003) {
      ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha = 0.4 * sw;
      const gr = ctx.createLinearGradient(0, 0, 0, H);
      gr.addColorStop(0, '#FFD3EC'); gr.addColorStop(0.5, '#FFE7A6'); gr.addColorStop(1, '#FFC9E4');
      ctx.fillStyle = gr; ctx.fillRect(0, 0, W, H); ctx.restore();
      L.glitter(ctx, tc, sw * 0.8, 1681, [0, 40, W, 1260], 40, { scale: 1.2 });
    }
  },
  sfx: [
    { t: 62.9, type: 'birds', gain: 0.2 },
    { t: 63.1, type: 'step', gain: 0.18 },
    { t: 65.0, type: 'step', gain: 0.22 },
    { t: 66.1, type: 'rustle', gain: 0.25 },
    { t: 67.55, type: 'sparkle', gain: 0.25 },
    { t: 67.7, type: 'pop', gain: 0.2 },
    { t: 69.6, type: 'chime', gain: 0.14 },
  ],
};
