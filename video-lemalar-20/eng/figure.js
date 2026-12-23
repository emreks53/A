// Yolcu: sade, ayrıntısız ama hatasız erkek figürü. Düz iki ton (ışık/gölge keskin ayrımlı), eklem noktalarından dönen parçalar.
// ---------------------------------------------------------------------------------------------------------------
// YEREL BİRİM: ayak tabanı y=0, ayakta boy ~192 (s=1). dir=+1 sağa bakar, dir=-1 sola. light=+1 ışık DÜNYADA sağdan, -1 soldan.
// Kol açıları (eski API korunur): a1 = omuzdan aşağı yöne göre açı (pozitif = öne), a2 = dirsek bükümü (pozitif = öne/yukarı).
//   Örn. [0.08,0.12] yanda sarkık · [0.45,0.9] önde dirsek kırık · [1.25,0.15] öne uzanmış. Elle açı vermek yerine reachF/IK önerilir.
//
// standing(ctx, o)  ayakta / yürüyen.  o: {
//   x, y        ayak tabanı (dünya), s ölçek, dir ±1, light ±1, pal (PAL|PAL2), haze:[renk,k] (pus karışımı 0..1)
//   walk        yürüme fazı (radyan, null = duruyor). Kaymasız yürüyüş için fazı mesafeden al: walk = F.walkPhase(yol, s)
//   staff       true: yakın elde asa (yürürken asanın ucu uzak ayakla birlikte yere basar, kaymaz)
//   lean        bütün gövdenin ayak etrafında eğimi (rad, + öne) · bow: üst gövdenin kalçadan öne eğilmesi (rad, 0.1–0.35)
//   headTilt    başın boyundan öne eğilmesi (rad, + öne/aşağı) · breathe: saniye (verilirse 3,6 sn'lik nefes döngüsü)
//   armF, armB  [a1,a2] yakın / uzak kol (verilmezse poza göre) · reachF, reachB: {x,y} DÜNYA noktası → kol IK ile oraya uzanır
//   handF, handB  el biçimi: 'rest' | 'open' (avuç yukarı) | 'fist'
//   hold(ctx,hx,hy,ang)  yakın elde tutulan nesne (elden önce çizilir; hazır: F.cup(), F.flower(), F.sandHandful())
//   holdB       uzak el için aynısı · pouch: true → belde tohum kesesi · stance: [önAyakX, arkaAyakX] duruşta
//   heart       0..1 göğüste sıcak ışık (insanın hali; sade) · heartCol
//   out         {} verilirse doldurulur: handF, handB, head, heart, footF, footB (çağrıdaki koordinat uzayında) }
// seated(ctx, o)    bağdaş kurup oturan (yandan). o: aynı alanlar (walk/staff/stance hariç) + bow (rad, öne eğilme)
//   Varsayılan: iki el dizlerde.
//
// Yardımcılar
//   F.walkPhase(mesafe, s)        → yürüme fazı (ayak kaymaz). Gövde yarım döngüde F.STEP_LEN*s birim ilerler.
//   F.handshake(A, B, k)          → iki standing seçeneğini (yüz yüze) musafahaya hazırlar: k 0..1, k=1'de eller aynı noktada.
//   F.sowPose(u)                  → tohum serpme kol savuruşu (u 0..1 bir savuruş) → {armF, handF, release 0..1}
//   F.POSE.palmsUp(k, oturan) · F.POSE.holdCup(k, oturan) · F.POSE.restKnee() · F.POSE.sandHand(oturan)
//   F.cup({steam:t}) · F.flower({open,wilt,col}) · F.sandHandful({t,pour})  → hold fonksiyonu üretir
// ---------------------------------------------------------------------------------------------------------------
'use strict';
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp } = require('./core');

const PAL = {
  robe: '#3E4E72', robeLit: '#5B70A0', robeDk: '#2C3954',
  inner: '#E8DBC2', innerSh: '#CBB997',
  sash: '#C99B55', sashSh: '#A57B3E',
  skin: '#C68B66', skinSh: '#A36D4F',
  beard: '#3A2A23',
  turban: '#F3EADA', turbanSh: '#D6C7AC',
  shoe: '#3A2C26', staff: '#8A6342', staffSh: '#5E412A',
  pouch: '#9A6B43', pouchSh: '#74502F',
  glow: '#FFD596',
};
const PAL2 = Object.assign({}, PAL, { robe: '#6A4B37', robeLit: '#8D6849', robeDk: '#4B3426', sash: '#DCC9A0', sashSh: '#B7A27A', beard: '#2E241F', skin: '#BA8263', skinSh: '#9A6A4F', turban: '#EEE5D4' });

function withHaze(pal, hz, k) { if (!hz || !k) return pal; const o = {}; for (const key in pal) o[key] = /^#/.test(pal[key]) ? mix(pal[key], hz, k) : pal[key]; return o; }

// ---------- iskelet ölçüleri ----------
const UA = 40, FA = 35, HO = 7;            // üst kol, ön kol, bilekten el merkezine
const TH = 46, SH = 44;                     // uyluk, baldır
const HIP_Y = -92, ANK_Y = -5;              // kalça, ayak bileği yüksekliği
const SHO_Y = -144;                         // omuz eklemi
const STRIDE = 27;                          // ayağın gövdeye göre ileri/geri yarım genliği
const BETA = 0.56;                          // basma oranı (çift destekli an)
const STEP_LEN = 2 * STRIDE / BETA * 0.5;   // yarım döngüde gövdenin aldığı yol (yerel birim)

function joint(x, y, a1, l1, a2, l2) { const ex = x + Math.sin(a1) * l1, ey = y + Math.cos(a1) * l1; const hx = ex + Math.sin(a1 + a2) * l2, hy = ey + Math.cos(a1 + a2) * l2; return [ex, ey, hx, hy]; }
// İki kemikli IK. bend=+1: kolda dirsek geride (ön kol öne bükülür); bend=-1: bacakta diz önde.
function ik(sx, sy, tx, ty, l1, l2, bend = 1) {
  const dx = tx - sx, dy = ty - sy; let d = Math.hypot(dx, dy);
  d = clamp(d, Math.abs(l1 - l2) + 0.5, l1 + l2 - 0.01);
  const phi = Math.atan2(dx, dy);
  const al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const ga = Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1));
  return bend > 0 ? [phi - al, Math.PI - ga] : [phi + al, -(Math.PI - ga)];
}
function walkPhase(dist, s = 1) { return dist / (STEP_LEN * 2 * s) * Math.PI * 2; }

// ---------- küçük çizim yardımcıları ----------
function capsuleP(p, ax, ay, bx, by, wa, wb) {
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  p.moveTo(ax + nx * wa, ay + ny * wa); p.lineTo(bx + nx * wb, by + ny * wb);
  p.arc(bx, by, wb, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true);
  p.lineTo(ax - nx * wa, ay - ny * wa); p.arc(ax, ay, wa, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) + Math.PI, true); p.closePath();
}
function capsule(ctx, ax, ay, bx, by, wa, wb) { ctx.beginPath(); const p = new Path2D(); capsuleP(p, ax, ay, bx, by, wa, wb); ctx.fill(p); }
// segmentin ışığa bakan yarısını açık tonla doldur (keskin ayrım). Lx: ışığın yerel x yönü
function litSegment(ctx, path, ax, ay, bx, by, Lx, colLit, off = 0.5) {
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1; let nx = -dy / L, ny = dx / L;
  if (nx * Lx - ny * 0.35 < 0) { nx = -nx; ny = -ny; } // ışık yandan ve biraz yukarıdan
  ctx.save(); ctx.clip(path); ctx.fillStyle = colLit; ctx.beginPath();
  const ox = nx * off, oy = ny * off, ext = 60;
  ctx.moveTo(ax - dx / L * ext + ox, ay - dy / L * ext + oy); ctx.lineTo(bx + dx / L * ext + ox, by + dy / L * ext + oy);
  ctx.lineTo(bx + dx / L * ext + nx * 80, by + dy / L * ext + ny * 80); ctx.lineTo(ax - dx / L * ext + nx * 80, ay - dy / L * ext + ny * 80); ctx.closePath(); ctx.fill();
  ctx.restore();
}

// kol: omuzdan yen (cübbe kolu, bilekte hafif genişler) + el. Döner: [elX, elY, açı, dirsekX, dirsekY]
function arm(ctx, sx, sy, a, pal, front, L, handKind = 'rest', hold = null) {
  const [ex, ey, wx, wy] = joint(sx, sy, a[0], UA, a[1], FA);
  const fdx = wx - ex, fdy = wy - ey, fl = Math.hypot(fdx, fdy) || 1, ux = fdx / fl, uy = fdy / fl;
  const hx = wx + ux * HO, hy = wy + uy * HO, ang = Math.atan2(uy, ux);
  const base = front ? pal.robe : mix(pal.robe, pal.robeDk, 0.62);
  const up = new Path2D(); capsuleP(up, sx, sy, ex, ey, 9.2, 8.2);
  const nx = -uy, ny = ux;
  const fo = new Path2D();
  fo.moveTo(ex + nx * 8.2, ey + ny * 8.2); fo.lineTo(wx + nx * 9.6 - ux * 1, wy + ny * 9.6 - uy * 1);
  fo.quadraticCurveTo(wx + ux * 2.2, wy + uy * 2.2, wx - nx * 9.6 - ux * 1, wy - ny * 9.6 - uy * 1);
  fo.lineTo(ex - nx * 8.2, ey - ny * 8.2); fo.arc(ex, ey, 8.2, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) + Math.PI, false); fo.closePath();
  if (hold) hold(ctx, hx, hy, ang);
  drawHand(ctx, hx, hy, ang, front ? pal.skin : pal.skinSh, front ? pal.skinSh : mix(pal.skinSh, '#000000', 0.12), handKind);
  if (front) { ctx.save(); ctx.translate(-L * 2.2, 1.6); ctx.fillStyle = rgba(pal.robeDk, 0.5); ctx.fill(up); ctx.fill(fo); ctx.restore(); }
  ctx.fillStyle = base; ctx.fill(up); ctx.fill(fo);
  if (front) {
    litSegment(ctx, up, sx, sy, ex, ey, L, pal.robeLit, 1.2);
    litSegment(ctx, fo, ex, ey, wx, wy, L, pal.robeLit, 1.2);
    ctx.save(); ctx.clip(fo); ctx.strokeStyle = rgba(pal.robeDk, 0.55); ctx.lineWidth = 1.6; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(ex + ux * 6 - nx * 3, ey + uy * 6 - ny * 3); ctx.quadraticCurveTo(ex + ux * 13, ey + uy * 13, ex + ux * 20 + nx * 2, ey + uy * 20 + ny * 2); ctx.stroke(); ctx.restore();
    ctx.save(); ctx.clip(fo); ctx.strokeStyle = pal.innerSh; ctx.lineWidth = 2.2; ctx.beginPath();
    ctx.moveTo(wx + nx * 9.2 - ux * 2.4, wy + ny * 9.2 - uy * 2.4); ctx.quadraticCurveTo(wx + ux * 0.4, wy + uy * 0.4, wx - nx * 9.2 - ux * 2.4, wy - ny * 9.2 - uy * 2.4); ctx.stroke(); ctx.restore();
  }
  return [hx, hy, ang, ex, ey];
}
// el: sade parmaksız biçim. rest: damla · open: avuç yukarı (çanak, yere paralel) · fist: kapalı
function drawHand(ctx, x, y, ang, col, colSh, kind) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = col;
  if (kind === 'open') {
    const p = new Path2D();
    p.moveTo(-8.5, -2.5); p.quadraticCurveTo(-7, 5.2, 1, 5.4); p.quadraticCurveTo(8.5, 5, 10.5, -2.2);
    p.quadraticCurveTo(10.8, -4.2, 9.2, -3.8); p.quadraticCurveTo(2, -1.2, -6, -3.6); p.quadraticCurveTo(-8.4, -4.2, -8.5, -2.5); p.closePath();
    ctx.fill(p);
    ctx.save(); ctx.clip(p); ctx.fillStyle = colSh; ctx.fillRect(-12, 1.6, 24, 6); ctx.restore();
  } else if (kind === 'fist') {
    ctx.rotate(ang);
    ctx.beginPath(); ctx.ellipse(0, 0, 6.4, 5.8, 0, 0, 6.283); ctx.fill();
    ctx.fillStyle = colSh; ctx.beginPath(); ctx.ellipse(-0.5, 2.4, 5.2, 3, 0, 0, Math.PI); ctx.fill();
  } else {
    ctx.rotate(ang);
    ctx.beginPath(); ctx.moveTo(-4.5, -4.6); ctx.quadraticCurveTo(4, -6.4, 7.2, -1.2); ctx.quadraticCurveTo(8.2, 4.4, 2.6, 5.6); ctx.quadraticCurveTo(-3.6, 6.2, -5, 3.6); ctx.closePath(); ctx.fill();
    ctx.fillStyle = colSh; ctx.beginPath(); ctx.moveTo(-4.6, 2.2); ctx.quadraticCurveTo(2, 4.2, 7.4, 1.6); ctx.quadraticCurveTo(6.2, 5.6, 2.6, 5.6); ctx.quadraticCurveTo(-3.6, 6.2, -4.6, 2.2); ctx.fill();
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(1.5, -4.4, 3.2, 2.1, 0.5, 0, 6.283); ctx.fill();
  }
  ctx.restore();
}

// ---------- baş ----------
// (x,y) baş merkezi (yerel); tilt: boyun dibinden öne eğilme. L>0: ışık yüzün önünden.
function head(ctx, x, y, pal, tilt, L) {
  ctx.save(); ctx.translate(x, y + 14); ctx.rotate(tilt || 0); ctx.translate(0, -14);
  ctx.fillStyle = pal.skinSh; ctx.beginPath(); ctx.moveTo(-6.5, 4); ctx.lineTo(6, 6); ctx.lineTo(5.5, 22); ctx.lineTo(-6.5, 22); ctx.closePath(); ctx.fill();
  const face = new Path2D();
  face.moveTo(-12, -2); face.bezierCurveTo(-12.5, -13, -4, -15.5, 3, -14.5);
  face.bezierCurveTo(9.5, -13.5, 12.4, -8, 12, -3.2);
  face.quadraticCurveTo(16.4, 0.6, 15.8, 2.4); face.quadraticCurveTo(14.6, 3.6, 12.2, 3.6);
  face.quadraticCurveTo(12.6, 9.5, 8.5, 12.6); face.quadraticCurveTo(2, 15.4, -4, 12.4);
  face.quadraticCurveTo(-11.5, 8, -12, -2); face.closePath();
  ctx.fillStyle = pal.skin; ctx.fill(face);
  ctx.save(); ctx.clip(face); ctx.fillStyle = pal.skinSh;
  if (L > 0) { ctx.beginPath(); ctx.moveTo(-20, -20); ctx.lineTo(-3.5, -20); ctx.quadraticCurveTo(-6.5, 0, -2.5, 20); ctx.lineTo(-20, 20); ctx.fill(); }
  else { ctx.beginPath(); ctx.moveTo(30, -20); ctx.lineTo(4.5, -20); ctx.quadraticCurveTo(2, -4, 6.5, 0.5); ctx.quadraticCurveTo(9, 8, 4, 20); ctx.lineTo(30, 20); ctx.fill(); }
  ctx.restore();
  ctx.fillStyle = L > 0 ? mix(pal.skinSh, '#000000', 0.08) : pal.skinSh; ctx.beginPath(); ctx.ellipse(-3.2, -0.6, 2.6, 3.8, 0.15, 0, 6.283); ctx.fill();
  ctx.fillStyle = pal.beard; ctx.beginPath();
  ctx.moveTo(-6.2, 0.5); ctx.quadraticCurveTo(-6.8, 9.5, -1, 15.8); ctx.quadraticCurveTo(6, 19, 11.2, 13.4);
  ctx.quadraticCurveTo(14.6, 9.2, 13.6, 4.6); ctx.quadraticCurveTo(12.4, 5.2, 10.6, 5.6);
  ctx.quadraticCurveTo(10.2, 8.4, 7.4, 8.6); ctx.quadraticCurveTo(3.6, 8.6, 1.5, 6.2); ctx.quadraticCurveTo(-1.6, 3.4, -6.2, 0.5); ctx.fill();
  ctx.beginPath(); ctx.moveTo(8.2, 4.6); ctx.quadraticCurveTo(12, 3.4, 14.2, 4.6); ctx.quadraticCurveTo(12.4, 6.6, 9, 6.4); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba(pal.beard, 0.92); ctx.lineCap = 'round'; ctx.lineWidth = 1.7;
  ctx.beginPath(); ctx.moveTo(5.6, -3.4); ctx.lineTo(8.6, -3.6); ctx.stroke();
  ctx.lineWidth = 1.4; ctx.strokeStyle = rgba(pal.beard, 0.6); ctx.beginPath(); ctx.moveTo(4.6, -7.2); ctx.quadraticCurveTo(7.6, -8.4, 10.2, -7.2); ctx.stroke();
  // sarık: alında oturan, arkası dolgun sargı; çapraz sargı kıvrımları
  const tb = new Path2D();
  tb.moveTo(-14.2, -4.6); tb.bezierCurveTo(-18.4, -14.5, -12.5, -25.2, -1.5, -25.6);
  tb.bezierCurveTo(9.8, -26, 16.4, -18.2, 14.4, -8.2);
  tb.quadraticCurveTo(13.8, -5.4, 11.4, -5.8); tb.quadraticCurveTo(0.5, -9.6, -10.2, -2.6);
  tb.quadraticCurveTo(-13.4, -1.2, -14.2, -4.6); tb.closePath();
  ctx.fillStyle = pal.turban; ctx.fill(tb);
  ctx.save(); ctx.clip(tb); ctx.fillStyle = pal.turbanSh;
  if (L > 0) { ctx.beginPath(); ctx.moveTo(-20, -30); ctx.lineTo(-7.5, -30); ctx.quadraticCurveTo(-11.5, -14, -6.5, 2); ctx.lineTo(-20, 2); ctx.fill(); }
  else { ctx.beginPath(); ctx.moveTo(20, -30); ctx.lineTo(5.5, -30); ctx.quadraticCurveTo(10, -15, 4.5, 2); ctx.lineTo(20, 2); ctx.fill(); }
  ctx.strokeStyle = pal.turbanSh; ctx.lineWidth = 1.5; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(13.6, -8.4); ctx.bezierCurveTo(6, -13, -4, -20, -12.4, -17.4); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(13.8, -14.8); ctx.bezierCurveTo(6, -18.6, -2, -23.4, -8.6, -23.2); ctx.stroke();
  ctx.restore();
  ctx.restore();
}

// ---------- bacak + ayakkabı ----------
function shoe(ctx, x, y, rot, col) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.fillStyle = col; ctx.beginPath();
  ctx.moveTo(-6.5, -4.2); ctx.quadraticCurveTo(-8.6, 2.6, -4.5, 3.2); ctx.lineTo(13.5, 3.2);
  ctx.quadraticCurveTo(18.4, 2.6, 17.4, -0.8); ctx.quadraticCurveTo(11, -2.2, 6.4, -5.4); ctx.quadraticCurveTo(0, -7.6, -6.5, -4.2); ctx.closePath(); ctx.fill();
  ctx.restore();
}
function legPts(hx, hy, ax, ay) { const [a1, a2] = ik(hx, hy, ax, ay, TH, SH, -1); const [kx, ky, bx, by] = joint(hx, hy, a1, TH, a2, SH); return { kx, ky, bx, by }; }
function drawLeg(ctx, hx, hy, ft, colLeg, colShoe, clipY = -1e4) {
  const p = legPts(hx, hy, ft.x, ft.y);
  ctx.save(); ctx.beginPath(); ctx.rect(-200, clipY, 400, 400); ctx.clip();
  ctx.fillStyle = colLeg; capsule(ctx, hx, hy, p.kx, p.ky, 9, 7.4); capsule(ctx, p.kx, p.ky, p.bx, p.by, 7.4, 5.6);
  ctx.restore();
  shoe(ctx, p.bx, p.by + 1.6, ft.rot || 0, colShoe);
  return p;
}
// yürüme döngüsünde tek ayak: u 0..1 (0 = ayak önde yere basıyor)
function footCycle(u) {
  u = ((u % 1) + 1) % 1;
  if (u < BETA) { const k = u / BETA; return { x: STRIDE - 2 * STRIDE * k, y: ANK_Y, rot: 0, lift: 0 }; }
  const k = (u - BETA) / (1 - BETA); const e = k * k * (3 - 2 * k);
  const lift = Math.sin(Math.PI * k);
  return { x: -STRIDE + 2 * STRIDE * e, y: ANK_Y - 7.5 * lift, rot: 0.3 * Math.sin(Math.PI * Math.min(1, k * 1.3)) * (k < 0.6 ? 1 : 0.35), lift };
}

// ---------- ayakta / yürüyen ----------
function standing(ctx, o) {
  const pal = withHaze(o.pal || PAL, o.haze && o.haze[0], o.haze && o.haze[1]);
  const dir = o.dir || 1, L = (o.light || 1) * dir, s = o.s || 1;
  const base = ctx.getTransform();
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * dir, s); ctx.rotate(o.lean || 0);
  const walking = o.walk != null;
  const u = walking ? (((o.walk / (Math.PI * 2)) % 1) + 1) % 1 : 0;
  let fF, fB;
  if (walking) { fF = footCycle(u); fB = footCycle(u + 0.5); }
  else { fF = { x: 7, y: ANK_Y, rot: 0 }; fB = { x: -5, y: ANK_Y, rot: 0 }; if (o.stance) { fF.x = o.stance[0]; fB.x = o.stance[1]; } }
  const bob = walking ? -1.5 * Math.cos(4 * Math.PI * (u - BETA / 2)) - 0.6 : 0;
  const br = o.breathe != null ? Math.sin(o.breathe * 2 * Math.PI / 3.6) : 0;
  const hipY = HIP_Y + bob + 1.2;
  let staff = null;
  if (o.staff) {
    if (walking) { const sc = footCycle(u + 0.5); staff = { bx: 41 + sc.x * 0.9, by: (sc.y - ANK_Y) * 0.8 }; }
    else staff = { bx: o.staffX != null ? o.staffX : 37, by: 0 };
  }
  // üst gövde çerçevesi: kalça etrafında bow
  const bow = (o.bow || 0) + (walking ? 0.035 : 0);
  const torso = () => { ctx.translate(0, hipY); ctx.rotate(bow); ctx.translate(0, -hipY); };
  const sY = SHO_Y - br * 0.8 + (hipY - HIP_Y);
  const shF = [5, sY + 2], shB = [-5, sY + 2];
  ctx.save(); torso();
  const toLocal = (P) => { const m = ctx.getTransform().inverse().multiply(base); const q = m.transformPoint({ x: P.x, y: P.y }); return [q.x, q.y]; };
  let aB = o.armB, aF = o.armF;
  if (o.reachB) { const [tx, ty] = toLocal(o.reachB); aB = ik(shB[0], shB[1], tx, ty, UA, FA + HO, 1); }
  if (o.reachF) { const [tx, ty] = toLocal(o.reachF); aF = ik(shF[0], shF[1], tx, ty, UA, FA + HO, 1); }
  let grip = null, staffBase = null;
  if (staff) {
    // asa tabanı kalça çerçevesinden bu (eğik) çerçeveye
    const cb = Math.cos(-bow), sb = Math.sin(-bow), X = staff.bx, Y = staff.by - hipY;
    staffBase = { x: X * cb - Y * sb, y: X * sb + Y * cb + hipY };
    if (!aF && !o.reachF) {
      grip = { x: walking ? 18 + 0.55 * staffBase.x : staffBase.x - 3, y: -98 + (hipY - HIP_Y) };
      aF = ik(shF[0], shF[1], grip.x, grip.y, UA, FA + HO, 1);
    }
  }
  // asalı yürüyüşte yakın kol asayı tutar; uzak kolun öne salınışı kısılır (yoksa eli yakın ön kolun altından cübbenin
  // önüne kopuk bir el gibi çıkar). Salınım çoğunlukla geriye; el gövdenin arkasında kalır.
  if (!aB) aB = walking ? (staff ? [-0.2 * Math.sin(o.walk) - 0.1, 0.2 + 0.1 * Math.max(0, -Math.sin(o.walk))]
    : [-0.24 * Math.sin(o.walk) - 0.02, 0.24 + 0.2 * Math.max(0, -Math.sin(o.walk))]) : [-0.03, 0.16];
  if (!aF) aF = walking ? [0.28 * Math.sin(o.walk) + 0.02, 0.24 + 0.24 * Math.max(0, Math.sin(o.walk))] : [0.06, 0.16];
  // uzak kol en arkada (etek ve gövdenin arkasında)
  const rb = arm(ctx, shB[0], shB[1], aB, pal, false, L, o.handB || 'rest', o.holdB);
  const rbW = wpt(ctx, base, rb[0], rb[1]);
  ctx.restore();
  const pB = drawLeg(ctx, -2, hipY, fB, pal.innerSh, mix(pal.shoe, '#000000', 0.18), -24);
  const pF = drawLeg(ctx, 2, hipY, fF, pal.inner, pal.shoe, -24);
  if (o.out) { o.out.footF = wpt(ctx, base, pF.bx, pF.by); o.out.footB = wpt(ctx, base, pB.bx, pB.by); }
  // etek: kalça çerçevesinde (eğilmez), ön/arka kenarı bacaklara göre açılır
  ctx.save(); ctx.translate(0, hipY);
  const hemAbs = -14;
  const atHem = p => {
    const segs = [[0, hipY, p.kx, p.ky], [p.kx, p.ky, p.bx, p.by]];
    for (const [ax, ay, bx, by] of segs) if ((hemAbs - ay) * (hemAbs - by) <= 0 && by !== ay) return ax + (bx - ax) * (hemAbs - ay) / (by - ay);
    return p.bx;
  };
  const xs = [atHem(pF), atHem(pB)];
  const hf = Math.max(25, Math.max(...xs) + 9), hb = Math.min(-25, Math.min(...xs) - 9);
  const swing = walking ? Math.sin(o.walk) : 0;
  drawSkirt(ctx, pal, L, hf, hb, hemAbs - hipY, swing);
  ctx.restore();
  ctx.save(); torso();
  drawBodice(ctx, pal, L, sY, br, hipY);
  if (o.pouch) drawPouch(ctx, pal, L, hipY);
  head(ctx, 3, sY - 23, pal, o.headTilt, L);
  if (staffBase) {
    const g = grip || (() => { const [, , wx, wy] = joint(shF[0], shF[1], aF[0], UA, aF[1], FA + HO); return { x: wx, y: wy }; })();
    drawStaff(ctx, pal, staffBase.x, staffBase.y, g.x, g.y, L);
  }
  const rf = arm(ctx, shF[0], shF[1], aF, pal, true, L, o.handF || (staff ? 'fist' : 'rest'), o.hold);
  if (o.heart) heartGlow(ctx, 9, sY + 30, o.heart, o.heartCol || pal.glow);
  if (o.out) { o.out.handF = wpt(ctx, base, rf[0], rf[1]); o.out.handB = rbW; o.out.head = wpt(ctx, base, 3, sY - 23); o.out.heart = wpt(ctx, base, 9, sY + 30); o.out.armF = aF; o.out.armB = aB; }
  ctx.restore();
  ctx.restore();
}
function wpt(ctx, base, x, y) { const m = base.inverse().multiply(ctx.getTransform()); const q = m.transformPoint({ x, y }); return { x: q.x, y: q.y }; }

function drawStaff(ctx, pal, bx, by, gx, gy, L) {
  const dx = gx - bx, dy = gy - by, d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d;
  const len = 194; const tx = bx + ux * len, ty = by + uy * len;
  ctx.lineCap = 'round';
  ctx.strokeStyle = pal.staffSh; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(tx, ty); ctx.stroke();
  const o = L > 0 ? 1.1 : -1.1;
  ctx.strokeStyle = pal.staff; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(bx + o, by - 2); ctx.lineTo(tx + o, ty + 2); ctx.stroke();
}

function drawSkirt(ctx, pal, L, hf, hb, hemY, swing) {
  // kalça çerçevesi: y=0 kalça. bel (top) → etek ucu (hemY)
  const top = -8;
  const sk = new Path2D();
  sk.moveTo(-19.5, top);
  sk.bezierCurveTo(-21.5, top + 26, hb + 2, hemY - 32, hb, hemY - 1.5);
  sk.quadraticCurveTo(hb + 1, hemY + 1.8, hb + 4, hemY + 1.6);
  sk.quadraticCurveTo((hb + hf) / 2, hemY + 4.2, hf - 3, hemY + 1.2);
  sk.quadraticCurveTo(hf, hemY + 1, hf, hemY - 2);
  sk.bezierCurveTo(hf - 6, hemY - 30, 22, top + 30, 20.5, top);
  sk.closePath();
  ctx.fillStyle = pal.robe; ctx.fill(sk);
  ctx.save(); ctx.clip(sk);
  ctx.fillStyle = pal.robeLit; ctx.beginPath();
  if (L > 0) { ctx.moveTo(5, top - 2); ctx.bezierCurveTo(6, top + 30, hf * 0.25 + 4, hemY - 30, hf * 0.32 + 3 + swing * 2, hemY + 6); ctx.lineTo(80, hemY + 6); ctx.lineTo(80, top - 2); }
  else { ctx.moveTo(-6, top - 2); ctx.bezierCurveTo(-7, top + 30, hb * 0.3 - 4, hemY - 30, hb * 0.4 - 3 + swing * 2, hemY + 6); ctx.lineTo(-80, hemY + 6); ctx.lineTo(-80, top - 2); }
  ctx.closePath(); ctx.fill();
  const fold = (x0, x1, w, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x0, top + 16); ctx.quadraticCurveTo(x1 - w * 0.6, hemY * 0.62, x1 - w, hemY + 6); ctx.lineTo(x1 + w, hemY + 6); ctx.quadraticCurveTo(x1 + w * 0.2, hemY * 0.62, x0 + 0.6, top + 16); ctx.closePath(); ctx.fill(); };
  fold(L > 0 ? -7 : 7, (L > 0 ? hb * 0.5 : hf * 0.45) - swing * 3, 2.6, rgba(pal.robeDk, 0.7));
  fold(L > 0 ? 12 : -12, (L > 0 ? hf * 0.62 : hb * 0.6) + swing * 2, 2.1, rgba(pal.robe, 0.85));
  ctx.fillStyle = L > 0 ? pal.inner : pal.innerSh; ctx.beginPath();
  ctx.moveTo(15.5, top); ctx.bezierCurveTo(17, top + 30, hf - 10, hemY - 28, hf - 8.5, hemY + 6); ctx.lineTo(hf + 4, hemY + 6); ctx.bezierCurveTo(hf - 2, hemY - 28, 23, top + 30, 22, top); ctx.closePath(); ctx.fill();
  ctx.restore();
}
function drawBodice(ctx, pal, L, sY, br, hipY) {
  const wY = hipY + 6; // bel kesimi (kuşak altında)
  const b = new Path2D();
  b.moveTo(-6, sY - 9.5);
  b.quadraticCurveTo(-15.5, sY - 8.5, -18.5, sY + 2);
  b.bezierCurveTo(-21.5, sY + 22, -19.5, wY - 26, -20.5, wY);
  b.lineTo(21.5, wY);
  b.bezierCurveTo(21.5, wY - 20, 22.5 + br * 0.4, sY + 26, 19, sY + 6);
  b.quadraticCurveTo(17, sY - 4, 9, sY - 8);
  b.quadraticCurveTo(1, sY - 11, -6, sY - 9.5); b.closePath();
  ctx.fillStyle = pal.robe; ctx.fill(b);
  ctx.save(); ctx.clip(b);
  ctx.fillStyle = pal.robeLit; ctx.beginPath();
  if (L > 0) { ctx.moveTo(3, sY - 14); ctx.bezierCurveTo(4.5, sY + 14, 4, wY - 24, 5, wY + 4); ctx.lineTo(40, wY + 4); ctx.lineTo(40, sY - 14); }
  else { ctx.moveTo(-4, sY - 14); ctx.bezierCurveTo(-6, sY + 14, -6, wY - 24, -7, wY + 4); ctx.lineTo(-40, wY + 4); ctx.lineTo(-40, sY - 14); }
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = L > 0 ? pal.inner : pal.innerSh; ctx.beginPath();
  ctx.moveTo(8.5, sY - 8.4); ctx.quadraticCurveTo(13.5, sY + 6, 15.5, sY + 24); ctx.bezierCurveTo(16.5, wY - 30, 16, wY - 14, 15.5, wY);
  ctx.lineTo(23, wY); ctx.bezierCurveTo(22.5, wY - 20, 23, sY + 26, 19, sY + 6); ctx.quadraticCurveTo(16, sY - 4, 8.5, sY - 8.4); ctx.closePath(); ctx.fill();
  const kY = hipY - 6;
  ctx.fillStyle = pal.sash; ctx.fillRect(-30, kY, 70, 10);
  ctx.fillStyle = pal.sashSh; if (L > 0) ctx.fillRect(-30, kY, 26, 10); else ctx.fillRect(7, kY, 40, 10);
  ctx.fillStyle = rgba(pal.sashSh, 0.85); ctx.fillRect(-30, kY + 8, 70, 1.6);
  ctx.restore();
}
function drawPouch(ctx, pal, L, hipY) {
  ctx.save(); ctx.translate(9, hipY + 5);
  ctx.fillStyle = pal.pouch; ctx.beginPath(); ctx.moveTo(-6.5, -2); ctx.quadraticCurveTo(-10, 12, 0, 15.5); ctx.quadraticCurveTo(10, 12, 6.5, -2); ctx.closePath(); ctx.fill();
  ctx.fillStyle = pal.pouchSh; ctx.beginPath();
  if (L > 0) { ctx.moveTo(-6.5, -2); ctx.quadraticCurveTo(-10, 12, 0, 15.5); ctx.quadraticCurveTo(-3, 8, -1, -2); } else { ctx.moveTo(6.5, -2); ctx.quadraticCurveTo(10, 12, 0, 15.5); ctx.quadraticCurveTo(3, 8, 1, -2); }
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = pal.sashSh; ctx.fillRect(-7, -4, 14, 3.2);
  ctx.restore();
}
function heartGlow(ctx, x, y, k, col) {
  k = clamp(k);
  if (k <= 0.002) return;
  ctx.save(); ctx.globalCompositeOperation = 'screen';
  const R = 30;
  const g = ctx.createRadialGradient(x, y, 0, x, y, R);
  g.addColorStop(0, rgba(col, 0.9 * k)); g.addColorStop(0.18, rgba(col, 0.6 * k)); g.addColorStop(0.5, rgba(col, 0.18 * k)); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, R, 0, 6.283); ctx.fill();
  ctx.globalCompositeOperation = 'source-over';
  const g2 = ctx.createRadialGradient(x, y, 0, x, y, 6); g2.addColorStop(0, rgba(mix(col, '#FFFFFF', 0.5), 0.8 * k)); g2.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(x, y, 6, 0, 6.283); ctx.fill();
  ctx.restore();
}

// ---------- bağdaş oturan ----------
function seated(ctx, o) {
  const pal = withHaze(o.pal || PAL, o.haze && o.haze[0], o.haze && o.haze[1]);
  const dir = o.dir || 1, L = (o.light || 1) * dir, s = o.s || 1;
  const base = ctx.getTransform();
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s * dir, s);
  const br = o.breathe != null ? Math.sin(o.breathe * 2 * Math.PI / 3.6) : 0;
  const sY = -104 - br * 0.8;
  const bow = (o.bow || 0) + 0.03;
  const torsoFrame = () => { ctx.translate(-4, -26); ctx.rotate(bow); ctx.translate(4, 26); };
  ctx.save(); torsoFrame();
  const shF = [5, sY + 2], shB = [-5, sY + 2];
  const toLocal = (P) => { const m = ctx.getTransform().inverse().multiply(base); const q = m.transformPoint({ x: P.x, y: P.y }); return [q.x, q.y]; };
  let aF = o.armF, aB = o.armB;
  if (o.reachF) { const [tx, ty] = toLocal(o.reachF); aF = ik(shF[0], shF[1], tx, ty, UA, FA + HO, 1); }
  if (o.reachB) { const [tx, ty] = toLocal(o.reachB); aB = ik(shB[0], shB[1], tx, ty, UA, FA + HO, 1); }
  if (!aF) aF = ik(shF[0], shF[1], 37, -37, UA, FA + HO, 1);
  if (!aB) aB = ik(shB[0], shB[1], 28, -39, UA, FA + HO, 1);
  const rb = arm(ctx, shB[0], shB[1], aB, pal, false, L, o.handB || 'rest', o.holdB);
  const t = new Path2D();
  t.moveTo(-6, sY - 9.5); t.quadraticCurveTo(-15.5, sY - 8.5, -18.5, sY + 2);
  t.bezierCurveTo(-22, sY + 26, -25, -50, -24, -22); t.lineTo(22, -22);
  t.bezierCurveTo(22.5, -50, 22 + br * 0.4, sY + 26, 19, sY + 6); t.quadraticCurveTo(17, sY - 4, 9, sY - 8); t.quadraticCurveTo(1, sY - 11, -6, sY - 9.5); t.closePath();
  ctx.fillStyle = pal.robe; ctx.fill(t);
  ctx.save(); ctx.clip(t); ctx.fillStyle = pal.robeLit; ctx.beginPath();
  if (L > 0) { ctx.moveTo(3, sY - 14); ctx.bezierCurveTo(4.5, sY + 14, 4, -64, 6, -20); ctx.lineTo(40, -20); ctx.lineTo(40, sY - 14); }
  else { ctx.moveTo(-4, sY - 14); ctx.bezierCurveTo(-6, sY + 14, -7, -64, -9, -20); ctx.lineTo(-40, -20); ctx.lineTo(-40, sY - 14); }
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = L > 0 ? pal.inner : pal.innerSh; ctx.beginPath();
  ctx.moveTo(8.5, sY - 8.4); ctx.quadraticCurveTo(13.5, sY + 6, 15.5, sY + 24); ctx.bezierCurveTo(16.5, -70, 16, -40, 15.5, -22);
  ctx.lineTo(23, -22); ctx.bezierCurveTo(22.5, -50, 23, sY + 26, 19, sY + 6); ctx.quadraticCurveTo(16, sY - 4, 8.5, sY - 8.4); ctx.closePath(); ctx.fill();
  ctx.fillStyle = pal.sash; ctx.fillRect(-30, -58, 70, 9); ctx.fillStyle = pal.sashSh; if (L > 0) ctx.fillRect(-30, -58, 25, 9); else ctx.fillRect(7, -58, 40, 9);
  ctx.fillStyle = rgba(pal.sashSh, 0.85); ctx.fillRect(-30, -50.6, 70, 1.6);
  ctx.restore();
  if (o.pouch) drawPouch(ctx, pal, L, -48);
  ctx.restore();
  // bağdaş: kalçadan dize uyluk, önde çaprazlanmış baldırlar; cübbe üstünü örter
  const lap = new Path2D();
  lap.moveTo(-27, 0);
  lap.bezierCurveTo(-30, -14, -27, -30, -14, -33);
  lap.bezierCurveTo(6, -37, 30, -35, 44, -30);
  lap.bezierCurveTo(56, -26, 59, -14, 55, -6);
  lap.quadraticCurveTo(52, 0, 44, 0);
  lap.closePath();
  ctx.fillStyle = pal.robe; ctx.fill(lap);
  ctx.save(); ctx.clip(lap);
  ctx.fillStyle = pal.robeLit; ctx.beginPath();
  if (L > 0) { ctx.moveTo(-40, -40); ctx.lineTo(70, -40); ctx.lineTo(70, -14); ctx.quadraticCurveTo(50, -26, 30, -27); ctx.quadraticCurveTo(0, -28, -40, -26); }
  else { ctx.moveTo(-40, -40); ctx.lineTo(70, -40); ctx.lineTo(70, -28); ctx.quadraticCurveTo(20, -29, -6, -27); ctx.quadraticCurveTo(-20, -24, -40, -8); }
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = rgba(pal.robeDk, 0.8);
  ctx.beginPath(); ctx.moveTo(40, -24); ctx.quadraticCurveTo(34, -12, 26, -4); ctx.lineTo(29, -3); ctx.quadraticCurveTo(37, -12, 43, -23); ctx.closePath(); ctx.fill();
  ctx.fillStyle = rgba(pal.robeDk, 0.5); ctx.fillRect(-40, -5, 110, 6);
  ctx.restore();
  shoe(ctx, 30, -3.2, -0.08, pal.shoe);
  ctx.save(); torsoFrame();
  head(ctx, 3, sY - 23, pal, o.headTilt, L);
  const rf = arm(ctx, shF[0], shF[1], aF, pal, true, L, o.handF || 'rest', o.hold);
  if (o.heart) heartGlow(ctx, 9, sY + 30, o.heart, o.heartCol || pal.glow);
  if (o.out) { o.out.handF = wpt(ctx, base, rf[0], rf[1]); o.out.handB = wpt(ctx, base, rb[0], rb[1]); o.out.head = wpt(ctx, base, 3, sY - 23); o.out.heart = wpt(ctx, base, 9, sY + 30); o.out.armF = aF; o.out.armB = aB; }
  ctx.restore();
  ctx.restore();
}

// ---------- pozlar ----------
const ss3 = k => { k = clamp(k); return k * k * (3 - 2 * k); };
const POSE = {
  // avuçları açıp kaldırma (k: 0 dizde/yanda → 1 göğüs önünde açık avuç)
  palmsUp(k = 1, seatedPose = true) {
    const sy = (seatedPose ? -104 : SHO_Y) + 2;
    const restF = seatedPose ? [37, -37] : [9, sy + 74], restB = seatedPose ? [28, -39] : [-4, sy + 74];
    const upF = [35, sy + 40], upB = [42, sy + 37];
    const e = ss3(k);
    return { armF: ik(5, sy, lerp(restF[0], upF[0], e), lerp(restF[1], upF[1], e), UA, FA + HO, 1), armB: ik(-5, sy, lerp(restB[0], upB[0], e), lerp(restB[1], upB[1], e), UA, FA + HO, 1), handF: k > 0.45 ? 'open' : 'rest', handB: k > 0.45 ? 'open' : 'rest' };
  },
  // çay bardağını kaldırma (k: 0 kucak önü → 1 ağız hizası önünde)
  holdCup(k = 0, seatedPose = true) {
    const sy = (seatedPose ? -104 : SHO_Y) + 2;
    const a = seatedPose ? [34, -46] : [26, sy + 62], b = [26, sy + 8];
    const e = ss3(k);
    return { armF: ik(5, sy, lerp(a[0], b[0], e), lerp(a[1], b[1], e), UA, FA + HO, 1), handF: 'fist' };
  },
  restKnee() { return { armF: ik(5, -102, 37, -37, UA, FA + HO, 1), armB: ik(-5, -102, 28, -39, UA, FA + HO, 1) }; },
  // avuçta kum (yakın el önde, avuç yukarı)
  sandHand(seatedPose = false) { const sy = (seatedPose ? -104 : SHO_Y) + 2; return { armF: ik(5, sy, 36, sy + 56, UA, FA + HO, 1), handF: 'open' }; },
};
// tohum serpme: u 0..1 tek savuruş (0–0.32 keseye uzanır, 0.32–0.7 önden dışa yay çizer, 0.7–1 dinlenmeye döner)
function sowPose(u, seatedPose = false) {
  const sy = (seatedPose ? -104 : SHO_Y) + 2;
  u = ((u % 1) + 1) % 1;
  const P = [[0, 8, sy + 74], [0.3, 10, sy + 64], [0.46, 26, sy + 56], [0.64, 46, sy + 32], [0.78, 42, sy + 40], [1, 8, sy + 74]];
  let i = 1; while (i < P.length - 1 && u > P[i][0]) i++;
  const [u0, x0, y0] = P[i - 1], [u1, x1, y1] = P[i]; const e = ss3((u - u0) / (u1 - u0));
  return { armF: ik(5, sy, lerp(x0, x1, e), lerp(y0, y1, e), UA, FA + HO, 1), handF: u > 0.56 && u < 0.86 ? 'open' : 'fist', release: u > 0.54 && u < 0.8 ? Math.sin(Math.PI * (u - 0.54) / 0.26) : 0 };
}
// musafaha: A ve B yüz yüze ayakta (A.dir = -B.dir). k 0..1 → k=1'de iki el aynı noktada buluşur.
// Döner: buluşma noktası (dünya). İki seçenek nesnesine reachF (ve k=1'de handF:'fist') yazar. Baş eğme için A.headTilt / A.bow ekleyin.
function handshake(A, B, k = 1) {
  const sA = A.s || 1, sB = B.s || 1;
  const yA = A.y + (HIP_Y - 8) * sA, yB = B.y + (HIP_Y - 8) * sB;
  const M = { x: (A.x + B.x) / 2, y: (yA + yB) / 2 };
  const ee = ss3(k);
  const rest = (P) => { const s = P.s || 1, d = P.dir || 1; return { x: P.x + d * s * 9, y: P.y + (SHO_Y + 2 + 74) * s }; };
  const rA = rest(A), rB = rest(B);
  A.reachF = { x: lerp(rA.x, M.x, ee), y: lerp(rA.y, M.y, ee) - Math.sin(Math.PI * ee) * 6 * sA };
  B.reachF = { x: lerp(rB.x, M.x, ee), y: lerp(rB.y, M.y, ee) - Math.sin(Math.PI * ee) * 6 * sB };
  if (ee > 0.9) { A.handF = 'fist'; B.handF = 'fist'; }
  return M;
}

// ---------- tutulan nesneler (hold fonksiyonu üretir) ----------
// ince belli çay bardağı (amber çay, ışıltı, tabak). steam: saniye verilirse buhar
function cup(opt = {}) {
  return (ctx, x, y) => {
    ctx.save(); ctx.translate(x + 1.5, y - 3);
    const g = new Path2D(); g.moveTo(-5.4, -13); g.lineTo(5.4, -13); g.quadraticCurveTo(3, -5, 4.4, 1); g.quadraticCurveTo(5.4, 5, 3, 5.6); g.lineTo(-3, 5.6); g.quadraticCurveTo(-5.4, 5, -4.4, 1); g.quadraticCurveTo(-3, -5, -5.4, -13); g.closePath();
    ctx.fillStyle = 'rgba(250,240,225,0.6)'; ctx.fill(g);
    ctx.save(); ctx.clip(g); ctx.fillStyle = opt.tea || '#B4542B'; ctx.fillRect(-8, -9.5, 16, 16); ctx.fillStyle = 'rgba(255,214,160,0.55)'; ctx.fillRect(1.2, -9.5, 2, 16); ctx.restore();
    if (opt.steam != null) {
      ctx.strokeStyle = 'rgba(255,250,242,0.55)'; ctx.lineWidth = 1.5; ctx.lineCap = 'round';
      for (let i = 0; i < 2; i++) { const ph = ((opt.steam * 0.45 + i * 0.5) % 1); ctx.globalAlpha = Math.sin(Math.PI * ph); ctx.beginPath(); const yy = -15 - ph * 16; ctx.moveTo(-1 + i * 2, yy); ctx.bezierCurveTo(-4 + i * 2, yy - 4, 3 + i * 2, yy - 7, 0 + i * 2, yy - 11); ctx.stroke(); }
      ctx.globalAlpha = 1;
    }
    ctx.restore();
  };
}
// elde çiçek (lale). open 0..1, wilt 0..1 (boyun bükümü + solma)
function flower(opt = {}) {
  const col = opt.col || '#E2574C', open = opt.open == null ? 1 : opt.open, wilt = opt.wilt || 0;
  return (ctx, x, y) => {
    ctx.save(); ctx.translate(x, y);
    const c = mix(col, '#8E6B57', wilt * 0.55), cs = mix(c, '#5A2A2A', 0.3);
    const tipX = 8 + wilt * 12, tipY = -46 + wilt * 14;
    ctx.strokeStyle = mix('#4F8A4A', '#8C8450', wilt * 0.7); ctx.lineWidth = 2.2; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(0, 4); ctx.quadraticCurveTo(3, -30, tipX, tipY); ctx.stroke();
    ctx.translate(tipX, tipY); ctx.rotate(wilt * 2.1);
    const w = 6 + open * 4;
    ctx.fillStyle = cs; ctx.beginPath(); ctx.moveTo(-w, -2); ctx.quadraticCurveTo(-w * 0.9, -14, 0, -16 - open * 2); ctx.quadraticCurveTo(w * 0.9, -14, w, -2); ctx.quadraticCurveTo(0, 4, -w, -2); ctx.fill();
    ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(-w * 0.15, 1.5); ctx.quadraticCurveTo(-w * 0.3, -12, w * 0.3, -17 - open * 2); ctx.quadraticCurveTo(w * 1.05, -10, w, -2); ctx.quadraticCurveTo(w * 0.5, 2, -w * 0.15, 1.5); ctx.fill();
    ctx.restore();
  };
}
// avuçta kum: küçük yığın; pour>0 ise ince akış (t: saniye)
function sandHandful(opt = {}) {
  const t = opt.t || 0, pour = opt.pour || 0, col = opt.col || '#E7BE8C', colSh = opt.colSh || '#C99568';
  return (ctx, x, y) => {
    ctx.save(); ctx.translate(x + 1, y - 1);
    ctx.fillStyle = colSh; ctx.beginPath(); ctx.ellipse(1, -2.2, 8.4, 4, 0, Math.PI, 0); ctx.fill();
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -2.6, 6.6, 3.6, 0, Math.PI, 0); ctx.fill();
    if (pour > 0) {
      ctx.fillStyle = rgba(col, 0.85 * pour); ctx.fillRect(-9.6, 2, 1.3, 14 * pour);
      for (let i = 0; i < 14; i++) { const ph = ((t * 1.6 + i / 14) % 1); ctx.fillRect(-9.8 + Math.sin(i * 7.1) * 0.8 - ph * 2, 4 + ph * 70, 1.4, 2.4); }
    }
    ctx.restore();
  };
}

module.exports = { PAL, PAL2, standing, seated, head, withHaze, joint, ik, walkPhase, footCycle, STRIDE, STEP_LEN, UA, FA, HO, POSE, sowPose, handshake, cup, flower, sandHandful, heartGlow };
