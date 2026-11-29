// Perde 5 — Âhiret (27.38 – 37.32): "âlem-i âhirette de تَجْرٖى مِنْ تَحْتِهَا الْاَنْهَارُ kasırların altında,
// ebediyete lâyık cismanî ziyafetler olacaktır."
// Güneş yok, ışık yumuşak ve kaynaksız; ırmaklar oyuksuz yüzeyde, köşklerin ve tahtların altından akar.
'use strict';
// bulut kuşağı sprite'ı 1480x900: üst 0-100 kabarık kenar, 100-700 tam örtücü gövde, 700-850 seyrek.
// A (düz) kabarık kenarıyla manzaraya bakar; B (ters) gövdesi A'nın gövdesine biner, kabarık kenarı önceki sahneye bakar.
const BAND = { sc: 1.2, topA: 1920 - 150 };
BAND.topB = BAND.topA + 480 * BAND.sc;
// yükseliş: ioSine 27.38 → 29.85 (tepe hız ≈73 px/kare; 40 px/kare üstünde hareket bulanıklığı). p4 riseY ile birlikte iner.
const RISE = { t0: 27.38, t1: 29.85, dist: BAND.topB + 900 * BAND.sc }; // B'nin alt kenarı = önceki sahnenin üst kenarı
const riseY = (t) => RISE.dist * E.ioSine(inv(RISE.t0, RISE.t1, t));
const riseSpeed = (t) => (t <= RISE.t0 || t >= RISE.t1 ? 0 : (RISE.dist * Math.PI * Math.sin(Math.PI * inv(RISE.t0, RISE.t1, t))) / (2 * (RISE.t1 - RISE.t0) * FPS)); // px/kare
(() => {
  const T0 = RISE.t0, T1 = 37.32; // kaynak fotoğrafının fırça silmesi bitene dek altta çizilir (turuncu astar parlamasın)
  const tVista = 29.65; // yükseliş durulurken (29.85) kamera yavaşça kalkar: dikey dönüş en yumuşak, sonra 'tecrî'de suya eğilir
  // köşkten ziyafete: revağın dış bölmesinden (sedirli bölme) içeri dalınır; bölmenin açıklığı büyüyerek ziyafetin altın
  // kemerinin biçimine döner ve tam onun üstüne oturur (biçim eşleşmesi), sonra kenarlardan taşıp ziyafeti açar.
  // Çift pozlama / alfa çözülmesi yok: pencerenin içi tam ziyafet, dışı tam manzara.
  const PORTAL = { t0: 32.70, tM: 32.98, tL: 33.20, t2: 33.31 }; // bölmede açılır 32.70, kemere döner 32.98–33.20, ekranı örter ≈33.25
  const tFeast = 33.05; // ziyafet kamerası 33.12'de kalkar
  const BAY = { x0: 372.6, x1: 460.3, y0: 980, y1: 1080, par: 0.9 }; // sol köşk revağının sağ dış bölmesi (dünya, paralaks 0.9)

  function vistaCam(t) {
    // yükselişin sonundaki süzülüş durmadan sürer; ırmak cümlesinde kadraj suyu izler, "kasırların altında"da
    // köşklere yönelir, sonra sol köşkün revağına giderek hızlanan bir dalışla girilir (ziyafet o revağın altında).
    // 32.45'te açık teğet: z tekdüze artar (31.35–32.45 arasında geri çekilip atılma yok) ve dalışın ivmesi
    // "kasırların altında" boyunca yumuşakça başlar (anahtarda ani hamle yok).
    const c = camSmooth([
      [tVista, { x: 540, y: 960, z: 1.0 }, { v: { x: 6, y: 20, z: 0.04 } }], // hafif itme: dönüş anında kadraj ölü kalmaz
      [31.35, { x: 566, y: 1075, z: 1.07 }],
      [32.45, { x: 452, y: 990, z: 1.42 }, { v: { x: -90, y: -10, z: 0.95 } }],
      [PORTAL.t2, { x: 403, y: 1038, z: 29 }, { v: { x: 0, y: 0, z: 6.5 } }],
    ], t);
    const b = breathe(t, 0.5); c.x += b.x; c.y += b.y; c.r = b.r;
    return c;
  }
  function feastCam(t) {
    // "ebediyete lâyık": salkımlarını indiren öndeki dala yaklaşılır (anahtarda durmadan, hafifçe sürerek);
    // dal 34.20'de iner, kamera "cismanî ziyafetler"de bütün sofraya açılır.
    const c = camSmooth([
      [tFeast + 0.07, { x: 540, y: 1000, z: 0.95 }, { v: { x: 40, y: -40, z: 0.18 } }],
      [33.95, { x: 750, y: 722, z: 1.3 }, { v: { x: 50, y: -18, z: 0.09 } }], // tepsideki meyve yığını 'sonsuzluğa' satırının hemen altında
      [34.95, { x: 540, y: 986, z: 1.0 }, { v: { x: 3, y: 2.5, z: 0.03 } }], // geniş planda geri salınım yok: yavaş, tekdüze itme
      [T1, { x: 548, y: 992, z: 1.07 }, { stop: true }],
    ], t);
    const b = breathe(t, 0.45); c.x += b.x; c.y += b.y; c.r = b.r; return c;
  }

  function drawVista(ctx, t) {
    const M = window.CENNET_M; if (!M) { ctx.fillStyle = '#F3E3D6'; ctx.fillRect(0, 0, W, H); return; }
    const c = vistaCam(t);
    for (const L of M.layers) {
      if (L.name === 'bulut-kusagi') continue; // kuşak ayrıca, yükseliş yolunda çizilir
      const cc = camPar(c, L.parallax);
      withCam(ctx, cc, () => {
        const sway = L.name.includes('agac') ? Math.sin(t * 0.9 + (L.x > 540 ? 1 : 0)) * 0.006 : 0;
        if (sway) { ctx.translate(L.x, L.y); ctx.rotate(sway); ctx.translate(-L.x, -L.y); }
        drawSpr(ctx, spr(L.name), L.x, L.y);
        if (L.name === 'cennet-irmak' && M.riverPath) {
          const fl = M.flowDir || (() => [0, 1]);
          waterShimmer(ctx, M.riverPath(), t, { n: 150, bbox: [-100, 1000, 1180, 2000], speed: 26, flow: fl, len: 28, wid: 3.5, alpha: 0.8, c1: '#FFFFFF', c2: '#C9F4F2', seed: 51 });
          for (const [i, [fx, fy, fn, fs]] of (M.flowerSpots || []).entries()) if (hasSpr(fn)) drawSpr(ctx, spr(fn), fx, fy, fs, Math.sin(t * 1.1 + i * 1.7) * 0.03);
        }
      });
    }
  }
  // yükseliş sırasında geçilen bulut kuşağı (dünyanın altında, yukarıdan iner)
  function drawCloudBand(ctx, t) {
    const M = window.CENNET_M; if (!hasSpr('bulut-kusagi')) return;
    const b = spr('bulut-kusagi'); const k = b.k || 1, sc = BAND.sc;
    const bw = (b.canvas.width / k) * sc; const L = W / 2 - bw / 2;
    // varışta kuşak alfa ile değil, kümeler kenarlara çekilerek çözülür
    const p = E.io2(inv(0.86, 1, riseY(t) / RISE.dist));
    if (M && M.drawBand) { M.drawBand(ctx, L, BAND.topA, sc, p, false); M.drawBand(ctx, L, BAND.topB, sc, p, true); return; }
    const at = (top, flip) => { ctx.save(); ctx.globalAlpha *= 1 - p; if (flip) { ctx.translate(0, top + b.canvas.height / k * sc); ctx.scale(1, -1); top = 0; } drawSpr(ctx, b, L, top, sc); ctx.restore(); };
    at(BAND.topA, false); at(BAND.topB, true);
  }
  // öndeki hızlı bulut kümeleri (paralaks 1.55): ekran y'si
  const wispY = (t) => 960 + 1.55 * (riseY(t) - 2380);
  const wispsOn = (t) => { const y = wispY(t); return riseY(t) / RISE.dist < 0.999 && y > -420 && y < H + 420; };

  // ---- "ziyafetler": tepsi, kadehler ve ibrikte sırayla ilerleyen dar, yumuşak kenarlı inci-beyaz ışık bandı.
  // Her nesnenin kendi biçimine (metal / gövde maskesi) kırpılır; patlama, ışın, parlama yok.
  const SHEEN = { t: 34.98, dur: 0.35, ang: -1.05, core: 38, alpha: 0.55, alphaS: 0.75 };
  // maskenin band normali üzerindeki izdüşüm aralığı (sprite birimi), bir kez hesaplanır
  function maskExtent(S, nx, ny) {
    if (S._shx) return S._shx;
    const k = S.k || 1; const m = S.mask; const d = m.getContext('2d').getImageData(0, 0, m.width, m.height).data;
    let lo = 1e9, hi = -1e9;
    for (let j = 0; j < m.height; j += 2) for (let i = 0; i < m.width; i += 2) if (d[(j * m.width + i) * 4 + 3] > 40) { const q = (i * nx + j * ny) / k; if (q < lo) lo = q; if (q > hi) hi = q; }
    return (S._shx = lo <= hi ? [lo, hi] : [0, (m.width * Math.abs(nx) + m.height * Math.abs(ny)) / k]);
  }
  function sheenSweep(ctx, cam, s, x, y, t0, t) {
    const dur = s === 'z-tepsi' ? SHEEN.dur * 1.25 : SHEEN.dur;
    if (t < t0 - 0.02 || t > t0 + dur + 0.02) return;
    const S = spr(s); if (!S.mask) return;
    const k = S.k || 1; const mw = S.mask.width / k, mh = S.mask.height / k;
    // nesnenin ekran kutusu
    const [sx0, sy0] = w2s(cam, x - S.px / k, y - S.py / k); const sw = mw * cam.z, sh = mh * cam.z;
    const [c, cx] = tmpCanvas('p5parilti');
    // band normali (ekranda çapraz: sol alttan sağ üste eğik çizgi, soldan sağa ilerler)
    const nx = Math.cos(SHEEN.ang + Math.PI / 2), ny = Math.sin(SHEEN.ang + Math.PI / 2);
    const proj = (px, py) => px * nx + py * ny;
    // bandın yolu maskenin GERÇEK (opak) kapsamı boyunca: kutunun boş köşesinde zaman kaybı yok, görünür süpürme
    // nesnenin başlangıç anında (tepsi: "ziyafetler" kelimesinin başında) başlar
    const ext = maskExtent(S, nx, ny); const p0 = proj(sx0, sy0);
    const dA = p0 + ext[0] * cam.z - SHEEN.core * 0.85, dB = p0 + ext[1] * cam.z + SHEEN.core * 0.85;
    // kare içi alt örnekler: hızlı süpürmede band kare kare sıçramaz
    const NS = 4, shut = 0.5 / FPS;
    cx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < NS; i++) {
      const ti = t + shut * ((i + 0.5) / NS - 0.5); const u = inv(t0, t0 + dur, ti); if (u <= 0 || u >= 1) continue;
      const d = lerp(dA, dB, E.ioSine(u));
      const g = cx.createLinearGradient(nx * (d - SHEEN.core), ny * (d - SHEEN.core), nx * (d + SHEEN.core), ny * (d + SHEEN.core));
      g.addColorStop(0, 'rgba(255,246,236,0)'); g.addColorStop(0.24, 'rgba(250,234,240,0.5)'); g.addColorStop(0.5, 'rgba(255,252,246,1)');
      g.addColorStop(0.76, 'rgba(234,250,242,0.5)'); g.addColorStop(1, 'rgba(255,246,236,0)');
      cx.globalAlpha = 1 / NS; cx.fillStyle = g; cx.fillRect(sx0 - 4, sy0 - 4, sw + 8, sh + 8);
    }
    cx.globalAlpha = 1; cx.globalCompositeOperation = 'destination-in';
    cx.setTransform(cam.z, 0, 0, cam.z, sx0, sy0); cx.drawImage(S.mask, 0, 0, mw, mh); cx.setTransform(1, 0, 0, 1, 0, 0);
    // gümüş kadeh / ibrik zaten açık: 'screen' payı az, bant biraz daha güçlü
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = s === 'z-tepsi' ? SHEEN.alpha : SHEEN.alphaS; ctx.drawImage(c, 0, 0); ctx.restore();
  }

  function drawFeast(ctx, t) {
    const Z = window.ZIYAFET; if (!Z) return;
    const c = feastCam(t);
    for (const L of Z.layers) {
      const cc = camPar(c, L.parallax);
      withCam(ctx, cc, () => {
        if (L.name === 'z-sarkan-dal' && Z.branch) {
          // salkımlar 33.30–34.20 arasında iner (kamera yaklaşırken biter; geri açılış başlamadan)
          const b = Z.branch; const p = E.ioSine(inv(tFeast + 0.25, tFeast + 1.15, t));
          const rot = lerp(b.restRot || 0, b.lowerRot ?? 0.18, p) + Math.sin(t * 1.4) * 0.008;
          drawSpr(ctx, spr(L.name), b.x ?? L.x, b.y ?? L.y, 1, rot); return;
        }
        if (L.name === 'z-kanopi') { ctx.translate(Math.sin(t * 0.7) * 4, 0); }
        if (L.name === 'z-akvab' && Z.cups) { for (const [x, y] of Z.cups) drawSpr(ctx, spr('z-akvab'), x, y); return; }
        drawSpr(ctx, spr(L.name), L.x, L.y);
        if (L.name === 'z-platform' && Z.streamPath) {
          const d = Z.streamDir || [1, 0];
          waterShimmer(ctx, Z.streamPath(), t, { n: 90, bbox: [-120, 1300, 1200, 2000], speed: 30, flow: () => d, len: 30, wid: 3.5, alpha: 0.8, c1: '#FFFFFF', c2: '#C9F4F2', seed: 61 });
        }
      });
    }
    if (t > SHEEN.t - 0.05 && t < SHEEN.t + 1.0) {
      const cc = camPar(c, 1.0); const tz = SHEEN.t;
      if (Z.tray) sheenSweep(ctx, cc, 'z-tepsi', Z.tray.x, Z.tray.y, tz, t);
      if (Z.cups) Z.cups.forEach(([x, y], i) => sheenSweep(ctx, cc, 'z-akvab', x, y, tz + 0.12 * (i + 1), t));
      if (Z.ewer) sheenSweep(ctx, cc, 'z-ibrik', Z.ewer[0], Z.ewer[1], tz + 0.42, t);
    }
  }

  // ---- revak bölmesinden ziyafet kemerine biçim eşleşmesi (maske yumuşak, boyalı kenarlı; alfa çözülmesi yok)
  const ARCH_W = { xl: 7, xr: 1073, spring: 470, apex: 180 }; // ziyafetin altın kemerinin (ve sütunlarının) dış kenarı (dünya)
  const bayBox = (t) => {
    const vc = camPar(vistaCam(t), BAY.par);
    const [x0, y0] = w2s(vc, BAY.x0, BAY.y0), [x1, y1] = w2s(vc, BAY.x1, BAY.y1);
    return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0 };
  };
  const archBox = (t) => {
    const fc = camPar(feastCam(t), 1.0);
    const [x0, y0] = w2s(fc, ARCH_W.xl, ARCH_W.apex), [x1] = w2s(fc, ARCH_W.xr, ARCH_W.apex);
    const ys = w2s(fc, 0, ARCH_W.spring)[1], y1 = H + 90;
    return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0, vs: (ys - y0) / (y1 - y0) };
  };
  // Pencere önce tam bölmenin açıklığıdır (sütunlar ve lento arası; manzara kamerasının dalışıyla büyür), ortasından açılır.
  // Pencerenin BOYU hep bölmeyi izler (dalışla kesintisiz büyür); w yalnız biçimi (dikdörtgen → kemer) ve merkezi taşır.
  // tL'de ("ebediyete" 33.19) bölme zaten kemer genişliğindedir (sütunlar sütunlara denk) ve pencere altın kemerin dış
  // kenarına oturur; sonra aynı log büyüme hızıyla ekranı aşar (≈33.25'te tam örter): kemerde duraksama / sıçrama yok.
  // Alt kenar eşik gibi aşağı süpürülür.
  let _pk = null;
  const portalK = () => {
    if (_pk) return _pk;
    const BL = bayBox(PORTAL.tL), AL = archBox(PORTAL.tL), b2 = bayBox(PORTAL.tL + 0.01);
    return (_pk = { kW: Math.log(AL.w / BL.w), kH: Math.log(AL.h / BL.h), rate: Math.log(b2.w / BL.w) / 0.01, AL, F: [(BL.x0 + BL.x1) / 2, (BL.y0 + BL.y1) / 2] });
  };
  function portalGeom(t) {
    const B = bayBox(t), A = archBox(t); const K = portalK();
    let w = 0, s = 1;
    if (t < PORTAL.tL) w = E.io2(inv(PORTAL.tM, PORTAL.tL, t));
    else { w = 1; s = Math.exp(K.rate * (t - PORTAL.tL)); } // bölmenin oturma anındaki log büyüme hızı (sürekli büyüme)
    const fw = t < PORTAL.tL ? B.w * Math.exp(K.kW * w) : A.w, fh = t < PORTAL.tL ? B.h * Math.exp(K.kH * w) : A.h;
    const op = E.io2(inv(PORTAL.t0, PORTAL.t0 + 0.22, t)); // bölmenin ortasından yumuşak açılış (tek karede sıçrama yok)
    const cw = fw * lerp(0.06, 1, op), ch = fh * lerp(0.2, 1, op);
    const ccx = lerp((B.x0 + B.x1) / 2, (A.x0 + A.x1) / 2, w), cy0 = lerp(B.y0, A.y0, w);
    const cyc = cy0 + fh / 2; // kutu merkezi (açılış merkezden)
    const box = { x0: ccx - cw / 2, y0: cyc - ch / 2, w: cw, h: ch };
    // içerik ölçeği: kapının ötesi bölmeyle birlikte (dalışla aynı hızda) büyür, bölme ölçeğinin ≈1.5 katında başlar
    // (bölmenin kendi sedirinin yerine dev bir tepsi gelmez); son 0.3 sn'de büyüme yavaşlayıp kemer oturunca 1'de durur.
    // Ölçek, dalışın kaçış noktası çevresinde (bölmenin oturma anındaki merkezi): içerik kaymaz, yalnız yaklaşır.
    const ratio = Math.min(1, (t < PORTAL.tL ? B.w * Math.exp(K.kW * w) : A.w) / K.AL.w);
    const lam = 0.75 * (1 - smooth(inv(PORTAL.tL - 0.3, PORTAL.tL, t)));
    const cS = Math.exp(lam * Math.log(ratio));
    return { w, s, box, vs: A.vs, cS, F: K.F };
  }
  function portalPath(G) {
    const { box, vs, w, s } = G; const p = new Path2D(); const pts = [];
    const top = (q) => w * vs * (1 - Math.sqrt(Math.max(0, 1 - (2 * q - 1) ** 2)));
    const P = (q, v) => [box.x0 + q * box.w, box.y0 + v * box.h];
    const NT = 48; for (let i = 0; i <= NT; i++) { const q = i / NT; pts.push(P(q, top(q))); }
    for (let i = 1; i <= 8; i++) pts.push(P(1, lerp(top(1), 1, i / 8)));
    // alt kenar (eşik aşağı süpürülürken): kuru fırça gibi düzensiz, dikine uzanan kıl uçları
    const NB = 36; for (let i = 1; i < NB; i++) { const q = 1 - i / NB; const rag = (NOISE(q * 9.3 + 1.7, 4.1) - 0.5) * 0.9 + (NOISE(q * 31 + 5.2, 8.8) - 0.5) * 0.7; pts.push([box.x0 + q * box.w, box.y0 + box.h + rag * Math.min(70, box.w * 0.06)]); }
    for (let i = 0; i <= 8; i++) pts.push(P(0, lerp(1, top(0), i / 8)));
    // genişleme: kemer ekranın alt-ortasına göre büyür; boyalı kenar: hafif düzensiz (kıl izi gibi)
    const ox = box.x0 + box.w / 2, oy = H * 0.62; const amp = 2 + 0.006 * box.w * s;
    pts.forEach(([x, y], i) => {
      const X = ox + (x - ox) * s + (NOISE(i * 0.37 + 3.1, 7.7) - 0.5) * amp, Y = oy + (y - oy) * s + (NOISE(i * 0.41 + 9.3, 2.2) - 0.5) * amp;
      i ? p.lineTo(X, Y) : p.moveTo(X, Y);
    });
    p.closePath(); return p;
  }
  function drawPortal(ctx, t) {
    const G = portalGeom(t);
    const [A, ax] = tmpCanvas('p5ziyafet');
    const [fx, fy] = G.F, cs = G.cS;
    ax.save(); ax.translate(fx, fy); ax.scale(cs, cs); ax.translate(-fx, -fy); drawFeast(ax, t); ax.restore();
    const [Mc, mx] = tmpCanvas('p5maske');
    mx.filter = `blur(${(1.6 + 0.004 * G.box.w * G.s).toFixed(1)}px)`; mx.fillStyle = '#fff'; mx.fill(portalPath(G)); mx.filter = 'none';
    ax.globalCompositeOperation = 'destination-in'; ax.drawImage(Mc, 0, 0); ax.globalCompositeOperation = 'source-over';
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(A, 0, 0); ctx.restore();
  }

  // ekran hızı (px/kare): manzara kamerasının köşe/merkez noktalarının bir karede yer değiştirmesi
  function vistaSpeed(t) {
    const a = camPar(vistaCam(t - 0.5 / FPS), 0.9), b = camPar(vistaCam(t + 0.5 / FPS), 0.9);
    let mx = 0;
    for (const [sx, sy] of [[0, 0], [W, 0], [0, H], [W, H], [W / 2, H / 2]]) {
      const wx = (sx - W / 2) / a.z + a.x, wy = (sy - H / 2) / a.z + a.y; const [qx, qy] = w2s(b, wx, wy);
      mx = Math.max(mx, Math.hypot(qx - sx, qy - sy));
    }
    return mx;
  }

  Engine.add({
    name: 'p5', t0: T0, t1: T1, z: 5,
    // hareket bulanıklığı (Engine sözleşmesi): yükseliş (≈27.8–29.45) ve köşke dalış (≈32.37–33.31); ekran hızı ≈30 px/kare
    // üstünde, deklanşör hızla 0 → yarım kareye açılır (ani başlama yok); n ≤ 6
    blur(t) {
      let v = riseSpeed(t) * 1.25; // kuşak 1.0, öndeki kümeler 1.55 hızında; sabit çarpan: deklanşör sıçramasız açılıp kapanır
      let fade = 1; // kemer oturunca (tL) pencere ekranı örter: deklanşör iç sahnenin (ziyafet) yavaş hızına kapanır
      if (t > 32.3 && t < PORTAL.t2) { const vs = vistaSpeed(t); if (vs > v) { v = vs; fade = 1 - smooth(inv(PORTAL.tL, PORTAL.tL + 0.1, t)); } }
      if (v < 30 || fade < 0.02) return null;
      return { n: clamp(Math.ceil((v * 0.5) / 6), 2, 6), shutter: (0.5 / FPS) * smooth(inv(30, 46, v)) * fade };
    },
    draw(ctx, t) {
      if (t < PORTAL.t2) {
        // yükseliş: bütün manzara (katmanları bozulmadan) yukarıdan iner; altında bulut kuşağı
        const off = -(RISE.dist - riseY(t));
        const rising = riseY(t) / RISE.dist < 0.999;
        ctx.save(); if (off) ctx.translate(0, off);
        drawVista(ctx, t);
        if (rising) drawCloudBand(ctx, t);
        ctx.restore();
        // önde, kuşaktan daha hızlı geçen bulut kümeleri: yükselişte derinlik (paralaks)
        const M = window.CENNET_M;
        if (M && M.drawWisps && wispsOn(t)) M.drawWisps(ctx, W / 2 + 40, wispY(t), 1.7, 1);
      }
      if (t >= PORTAL.t2) drawFeast(ctx, t);
      else if (t >= PORTAL.t0) drawPortal(ctx, t);
    },
  });
})();
