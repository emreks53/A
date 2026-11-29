/* s20 · 90.55–94.35 · "O muhabbet onun için hadsiz bela ve azaptır."
   Comes in from s19's closed dark water (surface at screen y ≈ 900; the same night sky, far world and stars).
   "O muhabbet" 90.97–91.6: a dim crimson glow under the water — his heart-light rises out of it (breaking the surface
     gradually), dark water dripping from its tip, but it is darkened: a sick dark crimson with a cold, dim glow (its
     wavering dark reflection below).
   "onun için" 91.79–92.3: it hangs there, beating weakly.
   "hadsiz" 92.43: dark washes start to swirl round it and spread past the frame without end (a turning spiral reads
     as an endless outward flow); thorny vines climb out of the dark water and wrap the heart tightly (across its
     face, round its rim and lobes, behind it); the far world goes under the spreading swirl (a wet wash rolls over
     it, the whole world at once — never see-through).
   "bela" 92.93 / "azaptır" 93.39: the torment is shown IN the heart: the vines cinch, the heart flinches, dark
     fissures open across its own surface from where the thorns bite, and dark ink blooms burst in the spiral beside
     and below it. No light effects at all here: no bolts, no cracks of light, no flash, nothing from above (rule 3;
     the torment is his own love turned dark, not a strike from outside). The image holds until the narration ends
     (93.87), then washes out to bare paper before the photoreal ending fades in (fade 94.35–95.35). */
(function () {
  const E = window.E;
  const PR = E.props;
  const T0 = 90.55;
  const lw = (i) => E.T(i) - T0;
  const TS = 3.95 + 4.15; // seconds of s18 + s19 before this shot (the night sky runs on continuously)

  // ---- local soft-wash helpers (workaround): E.softFill keeps the scaled camera transform while drawing its
  //      far-off shape, and in the accelerated slot canvases Chrome scales the shadow offset with it, so soft
  //      washes land OFF·(zoom−1) px away under a zoomed camera. Here the path is moved to device space and
  //      drawn with an identity transform (as props-a's shadowDraw does), which is exact at any zoom.
  const SOFF = 24000;
  function softFillD(ctx, path, color, blur) {
    const m = ctx.getTransform();
    const sc = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) || 1;
    const p2 = new Path2D();
    p2.addPath(path, new DOMMatrix([m.a, m.b, m.c, m.d, m.e - SOFF, m.f]));
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.shadowColor = color;
    ctx.shadowBlur = Math.max(0.5, blur * sc * 2);
    ctx.shadowOffsetX = SOFF;
    ctx.shadowOffsetY = 0;
    ctx.fillStyle = color;
    ctx.fill(p2);
    ctx.restore();
  }
  function wash(ctx, path, color, o = {}) {
    if (!o.soft || o.grad) { E.wash(ctx, path, color, o); return; }
    ctx.save();
    ctx.globalCompositeOperation = o.mode === 'over' ? 'source-over' : 'multiply';
    ctx.globalAlpha *= o.alpha ?? 1;
    softFillD(ctx, path, o.light ? E.shade(color, o.light) : color, o.soft);
    ctx.restore();
  }
  function lift(ctx, path, alpha = 1, soft = 0) {
    if (!soft) { E.lift(ctx, path, alpha); return; }
    ctx.save();
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha *= alpha;
    softFillD(ctx, path, '#ffffff', soft);
    ctx.restore();
  }
  function bloom(ctx, cx, cy, r, color, { seed = 3, alpha = 0.6, soft = 10, irr = 0.25 } = {}) {
    wash(ctx, E.blob(cx, cy, r, { seed, irr }), color, { alpha, soft });
  }

  const SURF = 900;           // water surface (world = screen at the start, = s19's last frame)
  const HX = 540, HY = 640;   // where the heart hangs
  const HR = 138;             // heart half-width

  const K = {
    glow0: 0.1,
    rise0: lw(168) - 0.12, rise1: lw(169) + 0.8,           // O muhabbet: rises out of the water
    dark0: lw(168) - 0.1, dark1: lw(169) + 0.6,             // turns sick dark crimson as it rises
    vort0: lw(172) - 0.15, vort1: lw(172) + 0.95,           // hadsiz: the endless spiral
    thorn0: lw(172) - 0.05, thorn1: lw(173) + 0.55,         // hadsiz: thorny vines climb out of the water and wrap it
    cov0: lw(172) - 0.15, cov1: lw(173),                    // hadsiz: the far world goes under the swirl
    bela: lw(173) - 0.04, azap: lw(175) - 0.04,             // bela, azaptır: dark blooms, fissures, the vines cinch
    say: E.Te(175) - T0,                                    // the narration ends ("azaptır" offset): hold until here
  };
  // the heart's rise: slow out of the water (it breaks the surface gradually, never pops), easing to a hang
  const riseAt = (lt) => E.ep(lt, K.rise0, K.rise1, 'inOutCubic');
  const heartY = (lt) => { const r = riseAt(lt); return E.lerp(SURF + 180, HY, r) + 6 * Math.sin(lt * 1.6) * r; };
  // brk: the lobes break the surface; tipOut: the tip has left the water (deterministic, found once)
  (() => {
    for (let lt = K.rise0; lt < K.rise1; lt += 0.002) {
      const y = heartY(lt);
      if (K.brk === undefined && y - 1.06 * HR <= SURF) K.brk = lt;
      if (K.tipOut === undefined && y + 0.95 * HR <= SURF - 6) { K.tipOut = lt; break; }
    }
  })();

  // ---------------------------------------------------------------- the night sky (continues s19's exactly)
  // The far world going under the swirl: the night's dark wash gathers over it — a soft cloud of dark wash that
  // drifts in clockwise (the way the spiral turns), grows and thickens until the world — sphere, han, lanterns, its
  // ink and its light — is wholly under it, as one piece: it dims under the wash, it never turns see-through (no sky
  // ever shows through it). Once it is under, the wash IS the darkened night (it is painted with the very colours the
  // sky ends on), so it melts into the sky without a seam, and the world is no longer there.
  const veilOf = (cv) => {
    const e = E.ep(cv, 0.02, 0.62, 'inOutSine');
    return { e, a: e * (1 - E.ep(cv, 0.68, 1.0, 'inOutSine')), gone: cv >= 0.64 };
  };
  /** the gathering cloud of dark wash over the world (sky coordinates): three overlapping soft lobes */
  function veilPath(bx, by, br, e, grow = 1) {
    const p = new Path2D();
    const dx = -0.42 * br * (1 - e), dy = -0.16 * br * (1 - e);   // drifts in from the upper left, settling on it
    const s = (0.72 + 0.28 * e) * grow;
    for (const [ox, oy, rx, ry, seed] of [[0, -0.28, 1.95, 1.9, 11], [-0.55, 0.15, 1.35, 1.3, 12], [0.5, -0.55, 1.3, 1.25, 13]]) {
      p.addPath(E.blob(bx + dx + ox * br * s, by + dy + oy * br * s, br * rx * s, { rx: br * rx * s, ry: br * ry * s, seed, irr: 0.12, n: 36 }));
    }
    return p;
  }
  /** the sky's moonlit halo round the far world; lost 0..1 darkens it into the night */
  function haloGrad(ctx, sx, sy, R, lost) {
    const gr = ctx.createRadialGradient(sx, sy - R * 0.2, 0, sx, sy - R * 0.2, R * 6);
    const hc = (c) => E.mix(c, '#3A4677', 0.8 * lost);
    gr.addColorStop(0, hc('#C2CAE6')); gr.addColorStop(1.05 / 6, hc('#B4BEDF')); gr.addColorStop(1.5 / 6, hc('#8692C2'));
    gr.addColorStop(2.4 / 6, hc('#525F94')); gr.addColorStop(1, '#2C3866');
    return gr;
  }
  function drawSky(L, T, sc, o) {
    E.camera(L, sc);
    const pnt = L.paint;
    const bx = 742, by = 300 + E.drift(T, 2, 0.3) * 3, br = 140;
    const cv = o.cover;
    const veil = veilOf(cv);
    if (!veil.gone) {
      PR.bigWorld(L, bx, by, br, { t: T + 8, decor: 1, gateGlow: 0.8 * o.gate, rotSpeed: 0.025, rot: 0.08, aura: 0.9 * o.aura });
      // its pencil lines and lantern light go under the wash with it, at the same rate (only the world is on these
      // layers yet, so this takes back exactly the world's ink and light, nothing else)
      if (veil.e > 0) for (const c of [L.ink, L.light]) { c.save(); c.globalCompositeOperation = 'destination-out'; c.globalAlpha = veil.e; softFillD(c, veilPath(bx, by, br, veil.e), '#000', 22); c.restore(); }
    }
    const m = pnt.getTransform();
    const sx = m.a * bx + m.c * by + m.e, sy = m.b * bx + m.d * by + m.f, R = br * Math.hypot(m.a, m.b);
    pnt.save();
    pnt.setTransform(1, 0, 0, 1, 0, 0);
    pnt.globalCompositeOperation = 'multiply';
    // as the far world is lost in the storm its moonlit halo goes too (no pale disc of light left in the sky)
    pnt.fillStyle = haloGrad(pnt, sx, sy, R, E.ep(cv, 0.2, 0.95, 'inOutSine')); pnt.fillRect(0, 0, E.W, E.H);
    const gt = pnt.createLinearGradient(0, 0, 0, 240);
    gt.addColorStop(0, '#6070A0'); gt.addColorStop(1, '#FFFFFF');
    pnt.fillStyle = gt; pnt.fillRect(0, 0, E.W, 240);
    pnt.restore();
    if (veil.a > 0.002) {
      // the dark wash over the world: opaque, painted in the night's final colours (soft wet edge, a slightly
      // deeper lobe where it gathers first, a faint pooled rim as it thickens)
      const vp = veilPath(bx, by, br, veil.e);
      const fill = (path, a, soft, style) => {
        pnt.save();
        pnt.globalCompositeOperation = 'source-over';
        pnt.globalAlpha *= a;
        const mm = pnt.getTransform();
        const p2 = new Path2D(); p2.addPath(path, new DOMMatrix([mm.a, mm.b, mm.c, mm.d, mm.e - SOFF, mm.f]));
        pnt.setTransform(1, 0, 0, 1, 0, 0);
        pnt.shadowColor = style; pnt.shadowBlur = soft; pnt.shadowOffsetX = SOFF;
        pnt.fillStyle = style; pnt.fill(p2);
        pnt.restore();
      };
      // (shadow colours cannot be gradients: the halo colour at the world's centre is used for the soft wide
      // margin, the exact gradient for the body itself)
      const c0 = E.mix('#C2CAE6', '#3A4677', 0.8);
      fill(veilPath(bx, by, br, veil.e, 1.18), 0.55 * veil.a, 60, c0);
      pnt.save();
      pnt.globalCompositeOperation = 'source-over';
      pnt.globalAlpha *= veil.a;
      pnt.clip(vp);
      pnt.setTransform(1, 0, 0, 1, 0, 0);
      pnt.fillStyle = haloGrad(pnt, sx, sy, R, 1);
      pnt.fillRect(0, 0, E.W, 1000);
      pnt.restore();
      fill(vp, veil.a, 14, c0);
    }
    bloom(pnt, 120, 260, 240, '#2A3460', { seed: 3, alpha: 0.35, soft: 60 });
    bloom(pnt, 90, 900, 300, '#3E3A66', { seed: 7, alpha: 0.25, soft: 70, irr: 0.3 });
    bloom(pnt, 980, 820, 240, '#2A3460', { seed: 4, alpha: 0.3, soft: 60 });
    lift(pnt, E.blob(540, 1040, 420, { seed: 5, irr: 0.3, rx: 700, ry: 150 }), 0.12, 70);
    // the rolling dark wash itself: a broad soft glaze trailing its front (the night darkening as the swirl
    // spreads), an opaque wet front and pigment pooled along its leading edge; it all moves with the front (no
    // fixed edges anywhere) and gives way to the darkened halo once the world is under
    if (cv > 0 && cv < 1) {
      // (strong while it crosses the world; it melts away once the world is under)
      const fa = E.clamp(Math.sin(Math.PI * cv) * 1.7) * (1 - E.ep(cv, 0.72, 0.92, 'inOutSine'));
      // (a bank of wash round the world's distance from the eye: it thins out well before the heart)
      const band = (b0, b1) => {
        const A = [], B = [];
        for (let rr = 290; rr <= 890; rr += 15) {
          const env = Math.sin(Math.PI * (rr - 290) / 600), envL = Math.min(1, env * 1.6), a = coverAng(cv, rr);
          const lead = b1 > 0 ? b1 * envL : b1 * env;
          A.push([CC[0] + Math.cos(a + lead / rr) * rr, CC[1] + Math.sin(a + lead / rr) * rr]);
          B.push([CC[0] + Math.cos(a + (b0 * env) / rr) * rr, CC[1] + Math.sin(a + (b0 * env) / rr) * rr]);
        }
        return E.smoothPath(A.concat(B.reverse()), true);
      };
      // the wet front: an opaque dark band over the soft edge (so the world goes under it, never half-faded),
      // melting back into the dark wash behind it …
      wash(pnt, band(-300, -10), '#3A4475', { alpha: 0.42 * fa, soft: 56 });
      wash(pnt, band(-130, -10), '#3A4475', { alpha: 0.35 * fa, soft: 36 });
      wash(pnt, band(-22, 42), '#465082', { mode: 'over', alpha: 0.95 * fa, soft: 8 });
      // … with darker pigment pooled along its leading edge (gone first once the world is under, so no thin
      // dark line is ever left drawn across the sky)
      wash(pnt, band(10, 40), '#1E2548', { alpha: 0.32 * fa * (1 - E.ep(cv, 0.64, 0.74, 'inOutSine')), soft: 10 });
    }
    E.glow(L.light, sx - R * 0.55, sy - R * 0.55, R * 0.9, '#C9D6FF', 0.12 * (1 - cv));
    const r = E.rng(1818);
    for (let i = 0; i < 56; i++) {
      const x = r() * 1080, y = r() * 980, s = 0.9 + r() * 1.9, ph = r() * 10, sp = 1.5 + r() * 2;
      if (Math.hypot(x - bx, y - by) < br * 1.7) continue;
      const tw = 0.55 + 0.45 * Math.sin(T * sp + ph);
      lift(pnt, E.blob(x, y, s, { seed: i, irr: 0.1, n: 10 }), 0.62 * o.stars);
      if (s > 2.0) E.glow(L.light, x, y, s * 5, '#DCE5FF', 0.3 * tw * o.stars);
    }
    PR.cloud(L, 140 + T * 8, 760, 260, { tone: 'night', seed: 9, t: T, alpha: 0.35 * o.cloud });
    return { sx, sy, R };
  }

  // ---------------------------------------------------------------- helpers
  function ring(ctx, x, y, rx, ry, color, width, alpha, mode = 'source-over') {
    if (alpha <= 0.01) return;
    ctx.save();
    ctx.globalCompositeOperation = mode;
    ctx.globalAlpha *= alpha;
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), 0, 0, E.TAU);
    ctx.stroke();
    ctx.restore();
  }
  function surfY(x, lt) {
    const em = E.ep(lt, K.brk - 0.04, K.brk + 0.22) * Math.exp(-Math.max(0, lt - K.brk - 0.22) * 1.8);
    const d = Math.abs(x - HX);
    const wake = em * 10 * Math.cos(d * 0.03 - lt * 7) * Math.exp(-d / 260);
    return SURF + 1.6 * Math.sin(x * 0.012 - lt * 2.0) + 0.8 * Math.sin(x * 0.031 + lt * 2.7 + 1.3) + wake;
  }
  function waterPath(lt) {
    const p = new Path2D();
    for (let x = -300, i = 0; x <= 1380; x += 12, i++) {
      const y = surfY(x, lt);
      if (i) p.lineTo(x, y); else p.moveTo(x, y);
    }
    p.lineTo(1380, 2900); p.lineTo(-300, 2900); p.closePath();
    return p;
  }
  /** the heart outline (same curve as the heart-light prop), half-width r, centred */
  const HB = (() => {
    const bez = (p0, p1, p2, p3, n) => {
      const o = [];
      for (let i = 0; i <= n; i++) {
        const t = i / n, a = (1 - t) ** 3, b = 3 * (1 - t) ** 2 * t, c = 3 * (1 - t) * t * t, d = t ** 3;
        o.push([a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]]);
      }
      return o;
    };
    const right = [...bez([0, -50], [14, -88], [62, -104], [90, -74], 14), ...bez([90, -74], [114, -48], [100, -6], [70, 30], 14).slice(1), ...bez([70, 30], [46, 58], [16, 80], [3, 92], 12).slice(1), [0, 95]];
    const left = right.slice(0, -1).reverse().map(([x, y]) => [-x, y]);
    return right.concat(left.slice(0, -1));
  })();
  function heartPath(x, y, r, rot = 0) {
    const k = r / 100, c = Math.cos(rot), s = Math.sin(rot);
    return E.smoothPath(HB.map(([px, py]) => [x + (px * c - py * s) * k, y + (px * s + py * c) * k]), true);
  }
  /** heart-local y of the heart's lower outline at heart-local x (|x| ≤ 70: the part round the tip) */
  const HLOW = HB.filter(([px, py]) => px >= 0 && py >= 25).sort((a, b) => a[0] - b[0]);
  function lowerY(x) {
    const ax = Math.min(70, Math.abs(x));
    for (let i = 0; i < HLOW.length - 1; i++) {
      const a = HLOW[i], b = HLOW[i + 1];
      if (ax <= b[0]) return a[1] + (b[1] - a[1]) * ((ax - a[0]) / ((b[0] - a[0]) || 1));
    }
    return HLOW[HLOW.length - 1][1];
  }

  // the heart outline as a perimeter (heart units: half-width 100, centred): s = 0 at the cleft, 0.5 at the tip,
  // clockwise on screen. Returns the point, its outward normal and its (smoothed) tangent.
  const HBC = (() => { const c = [0]; for (let i = 1; i <= HB.length; i++) { const a = HB[i - 1], b = HB[i % HB.length]; c.push(c[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1])); } return c; })();
  const HBL = HBC[HB.length];
  function edgeAt(s) {
    s = ((s % 1) + 1) % 1;
    const d = s * HBL, n = HB.length;
    let i = 0;
    while (i < n - 1 && HBC[i + 1] < d) i++;
    const a = HB[i], b = HB[(i + 1) % n];
    const f = (d - HBC[i]) / ((HBC[i + 1] - HBC[i]) || 1);
    const a2 = HB[(i - 2 + n) % n], b2 = HB[(i + 3) % n];
    let tx = b2[0] - a2[0], ty = b2[1] - a2[1];
    const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
    return { p: [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f], n: [ty, -tx], t: [tx, ty] };
  }
  /** the heart's frame (as the heart-light prop draws it: same beat/breath scale), heart units → px */
  function heartFrame(hx, hy, r, rot, t, dark, pulse) {
    const ph = (t * 0.8) % 1;
    const beat = 0.65 * Math.exp(-Math.pow((ph - 0.12) / 0.06, 2)) + 0.45 * Math.exp(-Math.pow((ph - 0.32) / 0.07, 2));
    const breathe = 0.5 + 0.5 * Math.sin(t * 1.9);
    const k = (r / 100) * (1 + pulse * (0.028 * beat + 0.012 * breathe) * (1 - 0.6 * E.clamp(dark)));
    const c = Math.cos(rot), s = Math.sin(rot);
    return { k, hx, hy, rot, P: (q) => [hx + (q[0] * c - q[1] * s) * k, hy + (q[0] * s + q[1] * c) * k] };
  }

  // ---------------------------------------------------------------- dark fissures opening in the heart itself
  //  (bela, azaptır) They open from the rim where the thorns bite and run a little way across the heart's own
  //  surface: dark crazing in the dark crimson, never light, never leaving the heart.
  const FISS = [
    { at: () => K.bela + 0.02, s: 0.19, turn: 0.35, len: 140, seed: 31, w: 5.0 },
    { at: () => K.azap, s: 0.795, turn: -0.3, len: 148, seed: 37, w: 5.2 },
    { at: () => K.azap + 0.16, s: 0.61, turn: 0.45, len: 112, seed: 43, w: 4.4 },
  ];
  const fissCache = {};
  function fissGeom(f) {
    if (fissCache[f.seed]) return fissCache[f.seed];
    const r = E.rng(f.seed);
    const e = edgeAt(f.s);
    const a0 = Math.atan2(-e.n[1], -e.n[0]) + f.turn;
    const walk = (x, y, a, len, nSeg, jit) => {
      const out = [[x, y]];
      let aa = a;
      for (let i = 0; i < nSeg; i++) {
        aa += (r() - 0.5) * jit;
        aa = aa * 0.75 + a * 0.25;                     // keeps its heading (crazing, not a curl)
        const L = (len / nSeg) * (0.7 + 0.6 * r());
        x += Math.cos(aa) * L; y += Math.sin(aa) * L;
        out.push([x, y]);
      }
      return out;
    };
    const main = walk(e.p[0] + e.n[0] * 3, e.p[1] + e.n[1] * 3, a0, f.len, 9, 1.1);
    const branches = [];
    for (let b = 0; b < 2; b++) {
      const i0 = 3 + Math.floor(r() * 4);
      const p = main[i0], q = main[i0 + 1];
      const a = Math.atan2(q[1] - p[1], q[0] - p[0]) + (b ? -1 : 1) * (0.55 + 0.4 * r());
      branches.push({ i0, pts: walk(p[0], p[1], a, f.len * (0.28 + 0.15 * r()), 4, 1.0) });
    }
    return (fissCache[f.seed] = { main, branches });
  }
  /** draws the fissures (paint + ink, clipped to the heart path hp); g(f) = growth 0..1 */
  function drawFissures(L, H, hp, lt) {
    const P = L.paint;
    const seg = (pts, g, w0, w1, fn) => {
      const n = pts.length - 1, upto = g * n;
      for (let i = 0; i < n && i < upto; i++) {
        const f = Math.min(1, upto - i);
        const a = H.P(pts[i]), b0 = H.P(pts[i + 1]);
        const b = [a[0] + (b0[0] - a[0]) * f, a[1] + (b0[1] - a[1]) * f];
        fn(a, b, E.lerp(w0, w1, (i + 0.5) / n));
      }
    };
    P.save(); P.clip(hp);
    L.ink.save(); L.ink.clip(hp);
    for (const f of FISS) {
      const u = lt - f.at();
      if (u <= 0) continue;
      const g = E.ease.outCubic(E.clamp(u / 0.5));
      const G = fissGeom(f);
      const parts = [[G.main, g, f.w, 0.7]];
      for (const br of G.branches) {
        const gb = E.clamp((g * (G.main.length - 1) - br.i0) / 3.5);
        if (gb > 0) parts.push([br.pts, gb, f.w * 0.55, 0.5]);
      }
      for (const [pts, gg, w0, w1] of parts) {
        P.lineCap = 'round'; P.lineJoin = 'round';
        // a dark bleed round the split (the wet pigment creeping into it) …
        P.globalCompositeOperation = 'multiply';
        P.strokeStyle = 'rgba(40,14,30,0.3)';
        seg(pts, gg, w0 * 3.2, w1 * 2.5, (a, b, w) => { P.lineWidth = w * H.k; P.beginPath(); P.moveTo(a[0], a[1]); P.lineTo(b[0], b[1]); P.stroke(); });
        // … a faint crimson lip on its upper side (the broken edge of the glaze) …
        P.globalCompositeOperation = 'source-over';
        P.strokeStyle = 'rgba(150,72,96,0.28)';
        seg(pts, gg, w0 * 0.5, w1 * 0.5, (a, b, w) => { P.lineWidth = Math.max(0.8, w * H.k); P.beginPath(); P.moveTo(a[0] - 1.6, a[1] - 1.6); P.lineTo(b[0] - 1.6, b[1] - 1.6); P.stroke(); });
        // … and the split itself, nearly black crimson, tapering inward
        P.strokeStyle = 'rgba(22,8,16,0.9)';
        seg(pts, gg, w0, w1, (a, b, w) => { P.lineWidth = Math.max(0.7, w * H.k); P.beginPath(); P.moveTo(a[0], a[1]); P.lineTo(b[0], b[1]); P.stroke(); });
      }
      const n = G.main.length - 1, vis = G.main.slice(0, Math.max(2, Math.ceil(g * n) + 1)).map(H.P);
      E.pencil(L.ink, vis, { w: 1.1, a: 0.3, double: false });
    }
    L.ink.restore();
    P.restore();
  }

  /** the endless vortex: spiral arms of wet dark wash turning round the heart and spreading outward (a rotating
      log spiral reads as an endless outward flow). Each arm: a soft wide wash (lost edges) + a narrower core with
      a found edge + a dry-brush streak; pale cold streaks of the night show between the arms. */
  const VB = 0.28, VR0 = 110, VSQ = 0.9;
  const vRot = (lt, rev) => -lt * 0.75 - Math.pow(rev, 0.6) * 1.4;
  function drawVortex(L, lt, rev, cx, cy) {
    if (rev <= 0) return;
    const pnt = L.paint;
    const ARMS = [
      { col: '#16172C', a: 0.72, d: 0.0, w: 1.25, seed: 1 },
      { col: '#3A1530', a: 0.66, d: E.TAU / 3, w: 1.05, seed: 2 },
      { col: '#1B1E3C', a: 0.7, d: (2 * E.TAU) / 3, w: 1.15, seed: 3 },
    ];
    const rot = vRot(lt, rev);
    const thMax = 0.5 + rev * 11.5;
    const spiral = (th, d, f = 1) => {
      const r = VR0 * Math.exp(VB * th) * f;
      return [cx + Math.cos(th + rot + d) * r, cy + Math.sin(th + rot + d) * r * VSQ];
    };
    const ga = E.clamp(rev * 2.2);
    for (const arm of ARMS) {
      const band = (wk, f0) => {
        const inner = [], outer = [];
        const n = 90;
        for (let i = 0; i <= n; i++) {
          const th = (i / n) * thMax;
          const tip = E.clamp((thMax - th) / 2.6), base = E.clamp(th / 1.5);
          const wv = arm.w * wk * (0.1 + 0.9 * tip) * base * (1 + 0.18 * E.noise1(th * 1.3 + arm.seed * 7, arm.seed));
          inner.push(spiral(th, arm.d + (1 - wk) * 0.5 * arm.w * (0.1 + 0.9 * tip) * base, f0));
          outer.push(spiral(th, arm.d + (1 - wk) * 0.5 * arm.w * (0.1 + 0.9 * tip) * base + wv, f0 * 1.02));
        }
        return { path: E.smoothPath(inner.concat(outer.reverse()), true), inner };
      };
      const wide = band(1, 1), core = band(0.55, 1);
      wash(pnt, wide.path, arm.col, { mode: 'over', alpha: arm.a * 0.62 * ga, soft: 26 });
      wash(pnt, core.path, arm.col, { mode: 'over', alpha: arm.a * 0.55 * ga });
      E.pencil(L.ink, core.inner.filter((_, i) => i % 3 === 0), { w: 1.2, a: 0.14 * ga, double: false });
    }
    // pale cold streaks between the arms (the night showing through, dragged into the spin): broken dry brush
    for (let k = 0; k < 4; k++) {
      const d = k * (E.TAU / 4) + 0.9;
      const th0 = 1.1 + (k % 2) * 0.7, th1 = Math.min(thMax - 0.5, th0 + 3.0 + (k % 2) * 1.2);
      if (th1 <= th0 + 0.3) continue;
      const pts = [];
      for (let th = th0; th <= th1; th += 0.08) pts.push(spiral(th, d, 1.0));
      pnt.save();
      pnt.globalCompositeOperation = 'source-over';
      pnt.globalAlpha *= 0.1 * E.clamp(rev * 2.5 - 0.3);
      pnt.strokeStyle = '#A8B4E4';
      pnt.lineCap = 'round';
      pnt.setLineDash([140 + k * 30, 70 + k * 20]);
      pnt.lineDashOffset = k * 90;
      pnt.lineWidth = 6 + (k % 2) * 4;
      pnt.stroke(E.smoothPath(pts));
      pnt.restore();
    }
    // dark dry-brush streaks dragged round by the vortex (texture of the wet sweep)
    const r = E.rng(2020);
    for (let k = 0; k < 9; k++) {
      const th0 = r() * E.TAU, rr = 200 + r() * 600, span = 0.8 + r() * 0.8;
      const pts = [];
      for (let j = 0; j <= 14; j++) {
        const th = th0 + rot * 1.1 + (j / 14) * span;
        const rad = rr * (1 + 0.22 * j / 14);
        pts.push([cx + Math.cos(th) * rad, cy + Math.sin(th) * rad * VSQ]);
      }
      taperBrush(pnt, pts, k % 2 ? '#2C1A2C' : '#1A1C38', { width: 18 + r() * 18, seed: 40 + k, alpha: 0.42 * E.clamp(rev * 2 - 0.3), bristles: 8 });
    }
  }

  /** dry-brush streak whose bristles taper and end at staggered points (E.dryBrush cuts every bristle off at the
      same point, which leaves a square-cut end in the middle of the sky) */
  function taperBrush(ctx, pts, color, { width = 18, seed = 5, alpha = 0.8, bristles = 7 } = {}) {
    const r = E.rng(seed);
    const base = ctx.globalAlpha, n = pts.length - 1;
    ctx.save();
    ctx.globalCompositeOperation = 'multiply';
    ctx.strokeStyle = color;
    ctx.lineCap = 'butt'; // (pieces butt-joined: no doubled-up round caps at every joint)
    for (let b = 0; b < bristles; b++) {
      const off = (b / (bristles - 1) - 0.5) * width;
      const u0 = 0.04 + 0.22 * r(), u1 = 0.96 - 0.22 * r();
      const aB = base * alpha * (0.35 + 0.65 * r());
      ctx.lineWidth = (width / bristles) * (0.8 + r() * 0.9);
      // drawn in short pieces so each bristle can fade in and out along its length
      for (let i = 0; i < n; i++) {
        const u = (i + 0.5) / n;
        if (u < u0 || u > u1) continue;
        if (E.noise1(i * 0.6 + b * 13.1, seed) > 0.55) continue;
        const env = Math.sin(Math.PI * E.clamp((u - u0) / (u1 - u0)));
        const sq = Math.sqrt(Math.sin(Math.PI * u)); // the bundle narrows toward both ends
        const seg = [i, i + 1].map((j) => {
          const p = pts[j], q = pts[Math.min(n, j + 1)], o = pts[Math.max(0, j - 1)];
          let nx = -(q[1] - o[1]), ny = q[0] - o[0];
          const l = Math.hypot(nx, ny) || 1;
          return [p[0] + (nx / l) * off * sq, p[1] + (ny / l) * off * sq];
        });
        ctx.globalAlpha = aB * Math.min(1, env * 1.6);
        ctx.beginPath(); ctx.moveTo(seg[0][0], seg[0][1]); ctx.lineTo(seg[1][0], seg[1][1]); ctx.stroke();
      }
    }
    ctx.restore();
  }

  /** a thunderous dark bloom: an ink cloud bursting in the wet night wash (dragged round by the vortex) */
  function inkBurst(L, lt, t0, ang, dist, R, col, seed, cx, cy, rev) {
    const u = lt - t0;
    if (u <= 0) return;
    const g = E.ease.outExpo(E.clamp(u / 0.8));
    const a = ang + vRot(lt, rev) * 0.15;
    const x = cx + Math.cos(a) * dist, y = cy + Math.sin(a) * dist * VSQ;
    const pnt = L.paint;
    const rr = R * (0.25 + 0.75 * g);
    wash(pnt, E.blob(x, y, rr * 1.25, { seed: seed + 1, irr: 0.35, n: 40 }), col, { alpha: 0.45, soft: 16 });
    wash(pnt, E.blob(x, y, rr * 1.04, { seed, irr: 0.32, n: 48 }), '#4A2038', { mode: 'over', alpha: 0.4, soft: 6 });
    wash(pnt, E.blob(x, y, rr, { seed, irr: 0.32, n: 48 }), col, { mode: 'over', alpha: 0.8 });
    wash(pnt, E.blob(x + rr * 0.1, y + rr * 0.08, rr * 0.55, { seed: seed + 2, irr: 0.3 }), '#100E1A', { alpha: 0.45, soft: 8 });
    const pu = Math.exp(-u * 5);
    if (pu > 0.05) wash(pnt, E.blob(x, y, rr * 0.8, { seed: seed + 3, irr: 0.3 }), '#0E0C18', { alpha: 0.35 * pu, soft: 10 });
  }

  // ---------------------------------------------------------------- thorny vines climbing out of the water
  //  Three strands braid into one thorny stalk rising from the dark water; at the heart's tip they part and wrap
  //  the heart TIGHTLY, like a bramble caught round it: each front pass runs across the heart's face from rim to
  //  rim (lying on it, with a contact shadow), curls round the rim and goes behind it (hidden), comes round again
  //  elsewhere; a fourth tendril grips the left lobe. They grow from "hadsiz" and cinch at "bela"/"azaptır".
  //  Geometry in heart units (edge positions s on the outline: 0 cleft, 0.5 tip), rigid with the heart.
  const VINES = [
    { w: 10, seed: 1, d: 0.0, ph: 0, enter: 0.465, front: [[0.465, 0.795, 16], [0.258, 0.618, -12]] },
    { w: 9, seed: 2, d: 0.06, ph: E.TAU / 3, enter: 0.535, front: [[0.535, 0.182, -18], [0.705, 0.338, 9]] },
    { w: 8, seed: 3, d: 0.14, ph: (2 * E.TAU) / 3, enter: 0.5, front: [[0.222, 0.05, -11]] },
    { w: 7, seed: 4, d: 0.3, ph: 0, enter: null, start: [-40, -10], front: [[0.752, 0.948, 12]] },
  ];
  const cubPts = (P0, P1, P2, P3, n) => {
    const o = [];
    for (let i = 0; i <= n; i++) { const t = i / n, a = (1 - t) ** 3, b = 3 * (1 - t) ** 2 * t, c = 3 * (1 - t) * t * t, d = t ** 3; o.push([a * P0[0] + b * P1[0] + c * P2[0] + d * P3[0], a * P0[1] + b * P1[1] + c * P2[1] + d * P3[1]]); }
    return o;
  };
  /** resample a polyline (with per-point z) to an even spacing (px) so widths, thorns and growth run by length */
  function resample(pts, z, step) {
    const out = [pts[0]], oz = [z[0]];
    let carry = 0;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      let d = step - carry;
      while (d <= L) { const f = d / L; out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); oz.push(f < 0.5 ? z[i - 1] : z[i]); d += step; }
      carry = L - (d - step);
    }
    out.push(pts[pts.length - 1]); oz.push(z[z.length - 1]);
    return { pts: out, z: oz };
  }
  /** a vine's centreline in px: (stem) braid out of the water → heart tip, then its passes round the heart */
  function vinePts(v, H, tight, lt) {
    const pts = [], z = [];
    const add = (arr, zz) => { for (const q of arr) { pts.push(q); z.push(zz); } };
    const hw = (v.w * 0.5) / H.k;                          // half the vine's width, in heart units
    const off = (hw * 0.85 + 0.6) * (1 - 0.4 * tight);     // where it rests on the rim
    const hook = (hw * 0.45 + 0.6) * (1 - 0.3 * tight);    // how far it bulges out as it bends round the rim
    const sway = (i) => 2.2 * Math.sin(lt * 0.9 + v.seed * 1.7 + i * 2.1);
    const mv = (P, s, q) => [P[0] + s * q[0], P[1] + s * q[1]];
    const passes = v.front.map(([sa, sb, bow], i) => {
      const A = edgeAt(sa), B = edgeAt(sb);
      const P0 = mv(A.p, off, A.n), P3 = mv(B.p, off, B.n);
      const dx = P3[0] - P0[0], dy = P3[1] - P0[1], L = Math.hypot(dx, dy) || 1;
      const mx = -dy / L, my = dx / L, bw = (bow + sway(i)) * (1 - 0.4 * tight);
      const P1 = [P0[0] - A.n[0] * L * 0.2 + dx * 0.2 + mx * bw, P0[1] - A.n[1] * L * 0.2 + dy * 0.2 + my * bw];
      const P2 = [P3[0] - B.n[0] * L * 0.2 - dx * 0.2 + mx * bw, P3[1] - B.n[1] * L * 0.2 - dy * 0.2 + my * bw];
      // travel direction along the rim at each end (to curl round it the way it is going)
      const sgA = Math.sign(dx * A.t[0] + dy * A.t[1]) || 1, sgB = Math.sign(dx * B.t[0] + dy * B.t[1]) || 1;
      const HA = mv(mv(A.p, off + hook, A.n), -sgA * (hw + 2), A.t);   // coming round the rim into view
      const HB2 = mv(mv(B.p, off + hook, B.n), sgB * (hw + 2), B.t);   // bending round the rim out of view
      return { A, B, P0, P1, P2, P3, HA, HB: HB2, L };
    });
    const toPx = (arr) => arr.map(H.P);
    let prev = null; // last hidden point (heart units) and its rim normal
    if (v.enter !== null) {
      // three strands braided into one thorny stalk rooted in the dark water, parting under the heart's tip
      const tip = H.P([0, 95]);
      const topY = tip[1] + 22, nB = 34;
      const axis = (t) => H.hx - 6 + 14 * Math.sin(t * 2.6 + 0.4 + lt * 0.5);
      for (let i = 0; i < nB; i++) {
        const t = i / nB, a = t * E.TAU * 1.7 + v.ph;
        const rB = 11 * (1 - 0.35 * t);
        pts.push([axis(t) + rB * Math.cos(a), E.lerp(SURF + 30, topY, t)]);
        z.push(Math.sin(a) > 0 ? -0.5 : -1.5); // strands cross each other (all behind the heart)
      }
      const B0 = pts[pts.length - 1];
      const ps = passes[0];
      if (Math.abs(v.enter - v.front[0][0]) < 1e-6) {
        // straight up onto the face: from the stalk to the first pass's start on the rim
        const Q = H.P(ps.P0), Q1 = H.P(ps.P1);
        const tx = Q1[0] - Q[0], ty = Q1[1] - Q[1], tl = Math.hypot(tx, ty) || 1;
        add(cubPts(B0, [B0[0], B0[1] - 26], [Q[0] - (tx / tl) * 30, Q[1] - (ty / tl) * 30], Q, 14).slice(1, -1), -1);
      } else {
        // round the tip and behind the heart
        const e = edgeAt(v.enter), Qh = mv(e.p, off + hook, e.n);
        const Q = H.P(Qh);
        add(cubPts(B0, [B0[0], B0[1] - 22], [Q[0], Q[1] + 16], Q, 12).slice(1), -1);
        prev = { p: Qh, n: e.n };
      }
    } else {
      prev = { p: v.start, n: [0, 0] };
    }
    passes.forEach((ps, i) => {
      if (prev) {
        // behind the heart from the last point to where this pass comes round the rim (hidden by the heart)
        const Lb = Math.hypot(ps.HA[0] - prev.p[0], ps.HA[1] - prev.p[1]);
        add(toPx(cubPts(prev.p, mv(prev.p, -Lb * 0.35, prev.n), mv(ps.HA, -Lb * 0.35, ps.A.n), ps.HA, 18)).slice(1), -0.5);
        add(toPx(cubPts(ps.HA, mv(ps.HA, hook * 0.6, ps.A.n), mv(ps.P0, hook * 0.8, ps.A.n), ps.P0, 6)).slice(1, -1), -0.5);
      }
      // across the face, lying on it (with a gentle organic wander, none at the rim)
      const fp = cubPts(ps.P0, ps.P1, ps.P2, ps.P3, Math.max(10, Math.round(ps.L / 5)));
      const nx = -(ps.P3[1] - ps.P0[1]) / ps.L, ny = (ps.P3[0] - ps.P0[0]) / ps.L;
      fp.forEach((q, j) => {
        const u = j / (fp.length - 1), wv = 3.2 * Math.sin(u * Math.PI * 2.2 + v.seed * 2.3 + i) * Math.sin(u * Math.PI);
        q[0] += nx * wv; q[1] += ny * wv;
      });
      add(toPx(fp), 1);
      // curling round the rim out of view
      add(toPx(cubPts(ps.P3, mv(ps.P3, hook * 0.8, ps.B.n), mv(ps.HB, hook * 0.6, ps.B.n), ps.HB, 6)).slice(1), -0.5);
      prev = { p: ps.HB, n: ps.B.n };
    });
    // the end runs on a little way behind the heart (the tip is hidden)
    const endP = mv(prev.p, -34, prev.n);
    add(toPx(cubPts(prev.p, mv(prev.p, -12, prev.n), mv(endP, 8, prev.n), endP, 8)).slice(1), -0.5);
    return resample(pts, z, 4);
  }
  const layerOf = (zz) => (zz > 0 ? 2 : zz < -1 ? 0 : 1); // 0: back strand of the braid, 1: behind the heart, 2: in front
  function drawVine(L, v, V, p, layer, a, hp, tight = 0) {
    const front = layer === 2;
    const { pts, z } = V;
    const n = pts.length - 1, last = Math.min(n, Math.floor(p * n));
    if (last < 2 || a <= 0.01) return;
    const P = L.paint;
    const col = '#24121C', rim = '#9AA6D6';
    P.save();
    P.globalAlpha *= a;
    let i = 0;
    while (i < last) {
      if (layerOf(z[i]) !== layer) { i++; continue; }
      let j = i;
      while (j + 1 <= last && layerOf(z[j + 1]) === layer) j++;
      const i0 = Math.max(0, i - 1), i1 = Math.min(last, j + 1);
      const A = [], B = [], rimL = [];
      for (let k = i0; k <= i1; k++) {
        const q = pts[Math.min(n, k + 1)], o = pts[Math.max(0, k - 1)];
        let nx = -(q[1] - o[1]), ny = q[0] - o[0];
        const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
        const s = k / n, tipK = E.clamp((last - k) / 14);
        const w = v.w * (1.15 - 0.75 * s) * (0.25 + 0.75 * tipK) * 0.5;
        A.push([pts[k][0] + nx * w, pts[k][1] + ny * w]); B.push([pts[k][0] - nx * w, pts[k][1] - ny * w]);
        rimL.push([pts[k][0] + nx * w * 0.6, pts[k][1] + ny * w * 0.6]);
      }
      const path = new Path2D();
      A.concat(B.reverse()).forEach((q, m) => (m ? path.lineTo(q[0], q[1]) : path.moveTo(q[0], q[1])));
      path.closePath();
      if (front && hp) {
        // it lies ON the heart: a soft contact shadow pressed into the heart's surface (deeper as it cinches)
        P.save();
        P.clip(hp);
        P.globalCompositeOperation = 'multiply';
        P.globalAlpha *= 0.3 + 0.25 * tight;
        P.strokeStyle = '#1C0A16';
        P.lineCap = 'round'; P.lineJoin = 'round';
        P.lineWidth = v.w * 1.5;
        P.translate(2, 3.5);
        P.stroke(E.smoothPath(pts.slice(i0, i1 + 1)));
        P.restore();
      }
      P.globalCompositeOperation = 'source-over';
      P.fillStyle = front ? col : E.shade(col, -0.2);
      P.fill(path);
      for (const c of [L.ink, L.light]) { c.save(); c.globalCompositeOperation = 'destination-out'; c.fill(path); c.restore(); }
      if (front) { P.strokeStyle = E.rgba(rim, 0.26); P.lineWidth = 1.4; P.stroke(E.smoothPath(rimL)); }
      E.pencil(L.ink, A, { w: 1.1, a: 0.22 * a, double: false });
      i = j + 1;
    }
    // thorns: short hooked triangles alternating sides, pointing along the growth
    P.globalCompositeOperation = 'source-over';
    P.fillStyle = col;
    const r = E.rng(300 + v.seed);
    for (let k = 6; k < last - 3; k += 7) {
      if (layerOf(z[k]) !== layer) { r(); continue; }
      const q = pts[k + 1], o = pts[k - 1];
      const tx = q[0] - o[0], ty = q[1] - o[1], l = Math.hypot(tx, ty) || 1;
      const ux = tx / l, uy = ty / l, side = (k / 7) % 2 < 1 ? 1 : -1;
      const s = k / n, len = (7 + r() * 6) * (1.1 - 0.5 * s) * E.clamp((last - k) / 10);
      const w = v.w * (1.15 - 0.75 * s) * 0.5;
      const bx = pts[k][0] - uy * side * w * 0.8, by = pts[k][1] + ux * side * w * 0.8;
      const th = new Path2D();
      th.moveTo(bx - ux * 4, by - uy * 4);
      th.lineTo(bx + ux * 4, by + uy * 4);
      th.lineTo(bx - uy * side * len + ux * len * 0.55, by + ux * side * len + uy * len * 0.55);
      th.closePath();
      P.fill(th);
    }
    P.restore();
  }

  // ---------------------------------------------------------------- draw
  function draw(L, lt) {
    const T = lt + TS;
    const rise = riseAt(lt);
    const dark = E.ep(lt, K.dark0, K.dark1, 'inOutSine');
    const rev = E.ep(lt, K.vort0, K.vort1, 'inOutSine');
    // the vines cinch: a first pull at "bela", the full grip at "azaptır"
    const tight = 0.35 * E.ep(lt, K.bela - 0.05, K.bela + 0.45, 'inOutCubic') + 0.65 * E.ep(lt, K.azap - 0.1, K.azap + 0.6, 'inOutCubic');
    // …and the heart flinches with each pull (a small squeeze that eases back; no camera shake, no flash)
    const flinch = (t0) => { const u = (lt - t0) / 0.14; return u > 0 ? u * Math.exp(1 - u) : 0; };
    const sqz = 0.022 * flinch(K.bela) + 0.03 * flinch(K.azap);
    const cover = E.ep(lt, K.cov0, K.cov1, 'linear');
    // camera: from s19's framing, a slow push toward the heart (the night closes round it)
    const push = E.ep(lt, K.rise0, 3.9, 'inOutSine');
    const zoom = 1 + 0.12 * push;
    const camY = 960 - 150 * push;
    const cam = { x: 540 + 4 * E.drift(lt, 5, 0.4), y: camY + 4 * E.drift(lt, 9, 0.35), zoom };
    const sc = { x: 540, y: 988.16 + (camY - 960) * 0.22, zoom: 1.044 + (zoom - 1) * 0.22 };
    const pnt = L.paint;

    // ---- night sky (= s19's last frame); the far world goes under the spreading swirl ("hadsiz") ----
    const sky = drawSky(L, T, sc, { gate: 1 - rev, aura: 1 - 0.6 * rev, cover, stars: 1 - 0.75 * rev, cloud: 1 - 0.5 * rev });

    E.camera(L, cam);
    // ---- dark blooms bursting in the spiral, beside and below the heart (never above it, never from the sky) ----
    const wx = cam.x + (sky.sx - 540) / cam.zoom;
    // (each is placed where it should be while it blooms: the spiral drags it round a little)
    const drag = (t0) => vRot(t0 + 0.5, E.ep(t0 + 0.5, K.vort0, K.vort1, 'inOutSine')) * 0.15;
    for (const [t0, ang, dist, R, col, seed] of [[K.bela, 0.22, 600, 300, '#151424', 5], [K.bela + 0.1, 2.92, 620, 320, '#22101E', 8], [K.azap, 2.45, 620, 340, '#131528', 11], [K.azap + 0.09, 0.7, 640, 330, '#1F0F1C', 14], [K.azap + 0.2, 1.95, 600, 300, '#171222', 17]]) {
      inkBurst(L, lt, t0, ang - drag(t0), dist, R, col, seed, HX, HY + 20, rev);
    }

    // ---- the endless spiral of dark washes ----
    drawVortex(L, lt, rev, HX, HY + 20);
    // the eye of the spiral: a cold pale haze round the heart, so it stays the light centre of the picture
    const hz = E.ep(lt, K.rise0 + 0.3, K.vort0 + 0.4);
    if (hz > 0) {
      lift(pnt, E.blob(HX, HY + 10, 210, { seed: 21, irr: 0.18, rx: 230, ry: 215 }), 0.16 * hz + 0.1 * rev, 60);
      E.glow(L.light, HX, HY, 340, '#7C7AB8', 0.16 * hz * (1 - 0.4 * tight));
    }

    // ---- the dark water ----
    const hy = heartY(lt);
    const wp = waterPath(lt);
    for (const c of [L.ink, L.light]) { c.save(); c.globalCompositeOperation = 'destination-out'; c.globalAlpha = 0.5; c.fill(wp); c.restore(); }
    wash(pnt, wp, '#2B2C4C', { grad: { from: [0, SURF - 20], to: [0, SURF + 900], stops: [[0, '#7380AE'], [0.05, '#4A5280'], [0.3, '#383D64'], [1, '#2A2A44']] }, alpha: 0.92 - 0.1 * rev });
    wash(pnt, wp, '#4A2E44', { alpha: 0.22, grad: { from: [0, SURF + 100], to: [0, SURF + 800], c2: '#22182A' } });
    pnt.save();
    pnt.globalCompositeOperation = 'source-over';
    const dv = pnt.createLinearGradient(0, SURF, 0, SURF + 520);
    dv.addColorStop(0, 'rgba(36,38,66,0.18)'); dv.addColorStop(0.35, 'rgba(36,38,66,0.5)'); dv.addColorStop(1, 'rgba(36,38,66,0.8)');
    pnt.fillStyle = dv; pnt.fill(wp);
    pnt.restore();
    pnt.save(); pnt.clip(wp);
    bloom(pnt, 860, SURF + 380, 320, '#1C1830', { seed: 41, alpha: 0.32, soft: 60 });
    bloom(pnt, 160, SURF + 560, 300, '#2E2038', { seed: 42, alpha: 0.26, soft: 60 });
    lift(pnt, E.blob(540, SURF + 40, 300, { rx: 700, ry: 50, seed: 3, irr: 0.2 }), 0.1, 30);
    // the heart under the water before it rises: a dim crimson glow welling up
    const under = E.ep(lt, K.glow0, K.brk - 0.08) * (1 - E.ep(lt, K.brk - 0.02, K.brk + 0.4));
    if (under > 0) {
      wash(pnt, E.blob(HX, SURF + 170, 90, { rx: 120, ry: 90, seed: 6, irr: 0.2 }), '#74304A', { mode: 'over', alpha: 0.42 * under, soft: 44 });
      E.glow(L.light, HX, SURF + 160, 230, '#94425E', 0.26 * under);
    }
    // the far world mirrored in the water (= s19's), going as the world goes under
    const rx = wx;
    const wA = 1 - E.ep(cover, 0.1, 0.9);
    wash(pnt, E.blob(rx, SURF + 60, 50, { seed: 61, irr: 0.3, rx: 58, ry: 90 }), '#8FA39A', { mode: 'over', alpha: 0.16 * wA, soft: 30 });
    const rr = E.rng(61);
    for (let i = 0; i < 6; i++) {
      const yy = 9 + i * 15 + i * i * 3.2, ww = (70 - i * 10) * (0.6 + 0.4 * rr());
      const xx = rx + Math.sin(T * 1.3 + i * 2.3) * (5 + i * 2) + (rr() - 0.5) * 30;
      lift(pnt, E.blob(xx, surfY(xx, lt) + yy, ww, { rx: ww, ry: 2.6 + i * 0.2, seed: i + 2, irr: 0.45, n: 18 }), 0.3 * (1 - i / 7) * wA, 2.5);
    }
    // the heart's reflection: broken, wavering strokes of dark crimson (the heart upside down, rippled)
    if (rise > 0.3) {
      const ra = E.ep(rise, 0.3, 0.75);
      const top = 2 * SURF - (hy + HR * 0.95), k = HR / 100;
      const rq = E.rng(77);
      for (let i = 0; i < 13; i++) {
        const yy = top + i * 15 * k * 1.1 + (rq() - 0.5) * 6;
        const hyLocal = 95 - (i * 15 * 1.1); // heart-local y of the mirrored row (from the tip upward)
        let hwid = 0;
        for (const [px, py] of HB) if (Math.abs(py - hyLocal) < 9 && px > hwid) hwid = px;
        if (hwid <= 0) continue;
        const ww = hwid * k * (0.8 + 0.35 * E.noise1(i * 1.7 + T * 1.5, 7));
        const xx = HX + Math.sin(T * 2.4 + i * 1.1) * (6 + i * 1.6) + (rq() - 0.5) * 16;
        const gap = rq() < 0.45 ? ww * (0.15 + 0.25 * rq()) : 0; // some strokes break in two
        const aa = 0.42 * ra * (1 - i / 16) * (0.65 + 0.35 * rq());
        const th = 3.5 + rq() * 3;
        if (gap > 0) {
          const off = (rq() - 0.5) * ww * 0.6;
          wash(pnt, E.blob(xx - (ww + gap) / 2 + off, yy, (ww - gap) / 2, { rx: (ww - gap) / 2 + ww * 0.25, ry: th, seed: 30 + i, irr: 0.3, n: 16 }), '#5A2440', { mode: 'over', alpha: aa });
          wash(pnt, E.blob(xx + (ww + gap) / 2 + off, yy + 2, (ww - gap) / 2, { rx: (ww - gap) / 2 + ww * 0.15, ry: th * 0.9, seed: 50 + i, irr: 0.3, n: 16 }), '#5A2440', { mode: 'over', alpha: aa * 0.85 });
        } else {
          wash(pnt, E.blob(xx, yy, ww, { rx: ww, ry: th, seed: 30 + i, irr: 0.3, n: 18 }), '#5A2440', { mode: 'over', alpha: aa });
        }
      }
      E.glow(L.light, HX, 2 * SURF - hy, HR * 1.6, '#6E5A90', 0.1 * ra);
    }
    pnt.restore();
    const topL = [];
    for (let x = -160; x <= 1240; x += 18) topL.push([x, surfY(x, lt) + 3]);
    pnt.save(); pnt.globalCompositeOperation = 'source-over'; pnt.globalAlpha *= 0.28; pnt.strokeStyle = '#B5BEDA'; pnt.lineWidth = 3; pnt.stroke(E.smoothPath(topL)); pnt.restore();
    const topI = [];
    for (let x = -160; x <= 1240; x += 24) topI.push([x, surfY(x, lt)]);
    E.pencil(L.ink, topI, { w: 1.5, a: 0.3, seed: 6 });

    // emergence: rings spreading from where it breaks the surface; dark water dripping from its tip
    for (const [t0, s] of [[K.brk + 0.04, 1], [K.brk + 0.36, 0.8], [K.brk + 0.72, 0.6]]) {
      const u = (lt - t0) / 1.8;
      if (u <= 0 || u >= 1) continue;
      const rr2 = 60 + u * 520 * s;
      ring(pnt, HX, SURF + 5, rr2, rr2 * 0.1, '#B5BEDA', 2.6 * (1 - u) + 0.6, (1 - u) * 0.6);
    }
    // each drop gathers on the heart's lower outline near the tip (riding with the heart), lets go and falls
    const dropFrame = (l) => heartFrame(HX, heartY(l), HR, 0.03 * Math.sin(l * 1.1), l + T0, 0.82 + 0.18 * E.ep(l, K.dark0, K.dark1, 'inOutSine'), 1.3);
    const dr = E.rng(207);
    for (let i = 0; i < 9; i++) {
      const t0 = K.tipOut + 0.04 + (i / 9) * 0.95 + dr() * 0.08, hxl = (dr() - 0.5) * 70, sz = 2.6 + dr() * 2.4;
      const tau = lt - t0;
      if (tau < -0.16) continue;
      const ly = lowerY(hxl);
      if (tau < 0) {
        // gathering: a bead swelling on the outline, carried by the heart
        const g = 1 + tau / 0.16, bs = sz * (0.35 + 0.65 * g);
        const [bx, by] = dropFrame(lt).P([hxl, ly]);
        wash(pnt, E.blob(bx, by + bs * 0.85, bs, { rx: bs * 0.85, ry: bs * 1.15, seed: i, n: 10 }), '#2E3458', { mode: 'over', alpha: 0.9 });
        continue;
      }
      const [x0, yr] = dropFrame(t0).P([hxl, ly]);
      const y0 = yr + sz * 0.85, y = y0 + 0.5 * 1900 * tau * tau;
      const sy = surfY(x0, lt);
      if (y > sy) {
        const v = tau - Math.sqrt(2 * Math.max(0, sy - y0) / 1900);
        if (v > 0 && v < 0.5) ring(pnt, x0, SURF + 3, 6 + v * 50, 2 + v * 6, '#B5BEDA', 1.4, (1 - v / 0.5) * 0.5);
        continue;
      }
      const st = Math.min(1.6, 1 + tau * 2.5); // stretches a little as it falls
      wash(pnt, E.blob(x0, y, sz, { rx: sz * 0.8, ry: sz * 1.25 * st, seed: i, n: 10 }), '#2E3458', { mode: 'over', alpha: 0.9 });
      lift(pnt, E.blob(x0 - sz * 0.25, y - sz * 0.35, sz * 0.32, { seed: i + 20, n: 8 }), 0.55);
    }

    // ---- the heart: risen, darkened, caught in the thorny vines ----
    //      (drawn from the start of its rise, clipped at the surface, so it breaks through gradually; its glow and
    //      aura come up with it as it emerges, never ahead of it)
    if (lt >= K.rise0) {
      const emg = E.clamp((SURF + 30 - (hy - 1.06 * HR)) / 150);
      const rot = 0.03 * Math.sin(lt * 1.1);
      const r = HR * (1 - 0.04 * tight - sqz);
      const hdark = 0.82 + 0.18 * dark, hpulse = 1.3 - 0.6 * tight;
      const H = heartFrame(HX, hy, r, rot, lt + T0, hdark, hpulse);
      const tp = E.ep(lt, K.thorn0, K.thorn1, 'inOutSine');
      const vines = tp > 0 ? VINES.map((v) => ({ v, p: E.clamp((tp - v.d) / (1 - v.d)), V: vinePts(v, H, tight, lt) })).filter((o) => o.p > 0) : [];
      const clip = new Path2D(); clip.rect(-600, -600, 2280, surfY(HX, lt) + 600 + 2);
      E.save(L);
      E.each(L, (c) => c.clip(clip));
      for (const o of vines) drawVine(L, o.v, o.V, o.p, 0, 1);
      for (const o of vines) drawVine(L, o.v, o.V, o.p, 1, 1);
      PR.heartLight(L, HX, hy, r, { t: lt + T0, color: '#8A3048', dark: hdark, glow: (0.42 - 0.18 * dark - 0.1 * tight) * emg, pulse: hpulse, rot });
      // sick crimson glaze (deeper than the prop's own dark) + a cold wet rim catching the night light
      const hp = heartPath(HX, hy, r * 0.985, rot);
      wash(pnt, hp, '#6A2440', { alpha: 0.22 + 0.3 * dark + 0.12 * tight });
      pnt.save(); pnt.clip(hp);
      bloom(pnt, HX + r * 0.35, hy + r * 0.3, r * 0.6, '#2A1426', { seed: 7, alpha: 0.35 * dark + 0.2 * tight, soft: 18 });
      pnt.restore();
      pnt.save(); pnt.clip(hp);
      pnt.globalCompositeOperation = 'source-over';
      pnt.strokeStyle = E.rgba('#C9D4F4', 0.22);
      pnt.lineWidth = 5;
      pnt.translate(-3, -3);
      pnt.stroke(heartPath(HX, hy, r * 0.985, rot));
      pnt.restore();
      // bela / azaptır: dark fissures open in the heart itself, from where the thorns bite
      drawFissures(L, H, heartPath(HX, hy, H.k * 100, rot), lt);
      for (const o of vines) drawVine(L, o.v, o.V, o.p, 2, 1, hp, tight);
      E.restore(L);
      E.glow(L.light, HX - r * 0.35, hy - r * 0.45, r * 0.5, '#C9D6FF', 0.08 * emg);
      // each weak heartbeat (in sync with the prop's beat and the sfx) sends out a dim, cold ring of light
      const gt = lt + T0, ph = (gt * 0.8) % 1;
      const bu = (ph - 0.12 + 1) % 1 / 0.8; // seconds since the last beat
      if (bu < 0.9 && emg > 0.01) {
        const k = bu / 0.9, rad = HR * (1.05 + 1.3 * E.ease.outCubic(k));
        const ba = (1 - k) * (1 - k) * (0.55 - 0.3 * tight) * emg;
        L.light.save(); L.light.globalCompositeOperation = 'lighter';
        L.light.strokeStyle = E.rgba('#9A88C8', 0.22 * ba); L.light.lineWidth = 10 * (1 - k) + 2;
        L.light.beginPath(); L.light.ellipse(HX, hy + 8, rad, rad * 0.95, 0, 0, E.TAU); L.light.stroke();
        L.light.restore();
        E.glow(L.light, HX, hy, HR * 1.6, '#8A6AA8', 0.12 * ba);
      }
    }
    // vignette: the night presses in
    const vg = 0.28 + 0.3 * rev;
    pnt.save();
    pnt.setTransform(1, 0, 0, 1, 0, 0);
    const g = pnt.createRadialGradient(540, 700, 260, 540, 860, 1250);
    g.addColorStop(0, 'rgba(30,36,66,0)');
    g.addColorStop(1, `rgba(22,24,44,${vg})`);
    pnt.globalCompositeOperation = 'multiply';
    pnt.fillStyle = g;
    pnt.fillRect(0, 0, E.W, E.H);
    pnt.restore();
  }

  // Into the ending: the darkness washes out to bare paper before the photograph of the Külliyat and the
  // Kur'an fades in (the fade starts at shot.dur), so none of the torment imagery is ever superimposed on them:
  // the wash is complete exactly when the fade begins. It never starts before the narration has ended
  // ("azaptır" ends 93.87): the torment image holds through the last word.
  function drawWithTail(L, lt, t, shot) {
    draw(L, lt, t, shot);
    const k = E.ep(lt, Math.min(shot.dur - 0.05, Math.max(shot.dur - 0.48, K.say)), shot.dur, 'inOutSine');
    if (k <= 0) return;
    for (const c of [L.paint, L.ink, L.light]) {
      c.save();
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.globalAlpha = k;
      if (c === L.paint) { c.globalCompositeOperation = 'source-over'; c.fillStyle = '#ffffff'; }
      else { c.globalCompositeOperation = 'destination-out'; c.fillStyle = '#000'; }
      c.fillRect(0, 0, E.W, E.H);
      c.restore();
    }
  }

  E.scene('s20', {
    draw: drawWithTail,
    wc: [1.05, 1.1, 3, 0.6],
    sfx() {
      // heartbeats synced to the heart prop's own beat (phase (t·0.8) mod 1 = 0.12)
      const beats = [];
      for (let n = 72; n < 76; n++) { const tb = (n + 0.12) / 0.8; if (tb > T0 + K.rise0 + 0.4 && tb < 94.2) beats.push({ t: tb, type: 'heart', gain: 0.32 }); }
      // quiet: the water as the heart breaks the surface, its weak heartbeats, one soft low rumble under the
      // dark blooms of "bela" (no drone, no scrape; the voice stays clearly on top through "azaptır")
      return [
        { t: T0 + K.brk, type: 'water', gain: 0.28 },
        ...beats,
        { t: T0 + K.bela, type: 'rumble', gain: 0.12, dur: 1.3 },
      ];
    },
  });
})();
