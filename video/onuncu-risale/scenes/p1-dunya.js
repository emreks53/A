// Perde 1 — Dünya (0 – 11.1 sn): "İ'lem eyyühe'l-aziz! Dünya, âlem-i âhirete bir fihriste hükmündedir.
// Bu fihristede âlem-i âhiretin mühim meselelerine olan işaretlerden biri,"
'use strict';
(() => {
  const T0 = 0, T1 = 11.25;
  const ENTRIES = [
    { spot: 'nar', icon: 'ikon-nar' },
    { spot: 'bugday', icon: 'ikon-bugday' },
    { spot: 'uzum', icon: 'ikon-uzum' },
    { spot: 'nehir', icon: 'ikon-su' },
    { spot: 'cicek', icon: 'ikon-cicek' },
    { spot: 'kovan', icon: 'ikon-bal' },
  ];
  const LIST_X = 214, LIST_Y0 = 318, LIST_DY = 150, ICON_PX = 132; // ekran
  const LINE_X1 = 936;
  const tF = () => WT(6);      // fihriste
  const tBu = () => WT(9);     // fihristede
  const tBiri = () => 9.37;    // işaretlerden biri
  // nar madalyonuna dalış: 10.38'de başlar, 10.95'te madalyondaki nar sofradaki narın yerine/boyuna oturur (eşleşen kesme;
  // P2 madalyonun yüzünün içinde belirir), sonra madalyon büyümeyi sürdürüp yüzüyle bütün kadrajı kaplar (11.24)
  const tZoom = 10.38, tMatch = 10.95, tOpen = 11.24, S_BIG = 20;

  function cam(t) {
    let c;
    if (t < 2.42) c = camAt([[0.0, { x: 444, y: 1492, z: 1.62 }], [2.42, { x: 448, y: 1478, z: 1.79 }, E.ioSine]], t);
    else c = camSmooth([
      [2.42, { x: 448, y: 1478, z: 1.79 }, { stop: true }],
      [4.08, { x: 610, y: 972, z: 1.0 }, { v: { x: 18, y: -3, z: 0.012 } }], // geri çekilme durmadan süzülmeye bağlanır
      [6.1, { x: 657, y: 968, z: 1.065 }],
      // "fihristede … mühim meselelerine": göstergelerin ufukta birleştiği yere doğru belirgin yaklaşma
      // (madalyonlar alt yazı satırının üstünde/sağında kalır; nar ve kovan satırın iki yanında)
      [8.6, { x: 724, y: 1006, z: 1.235 }],
      [9.9, { x: 738, y: 1100, z: 1.28 }],  // "işaretlerden biri": nar madalyonuna doğru aşağı süzülme
      [11.2, { x: 790, y: 1170, z: 1.45 }], // dalış: dünya da yaklaşmayı sürdürür (donmuş arka plan yok)
    ], t);
    const b = breathe(t, 0.8); c.x += b.x; c.y += b.y; c.r = b.r;
    return c;
  }

  function drawWorld(ctx, t, c, dusk = 0, hooks = null) {
    const M = window.MANZARA; if (!M) return;
    for (const L of M.layers) {
      const cc = camPar(c, L.parallax);
      withCam(ctx, cc, () => {
        const dk = dusk > 0 && L.dusk && hasSpr(L.dusk) ? L.dusk : null; // akşam eşi (gökyüzü, bulutlar)
        const dx = L.name.startsWith('bulut') ? t * (6 + L.parallax * 10) : 0;
        if (L.name === 'gunes' && dusk > 0) { drawSpr(ctx, spr(L.name), L.x, L.y + dusk * 520, 1, 0, 1 - dusk); return; }
        if (dk) { if (dusk < 1) drawSpr(ctx, spr(L.name), L.x + dx, L.y); drawSpr(ctx, spr(dk), L.x + dx, L.y, 1, 0, dusk); return; }
        if (dx) { drawSpr(ctx, spr(L.name), L.x + dx, L.y); return; }
        drawSpr(ctx, spr(L.name), L.x, L.y);
        if (L.name === 'vadi' && M.riverPath) {
          const rp = M.riverPath();
          waterShimmer(ctx, rp, t, { n: 110, bbox: M.riverBBox || [180, 1000, 720, 1620], speed: 30, flow: M.riverFlow || ((x, y) => [-0.42, 0.91]), len: 22, wid: 3, alpha: 0.75 * (1 - dusk * 0.6) });
        }
        if (L.name === (M.manLayer || 'tumsek')) { // hooks.manAlpha: adam tek parça (grup alfa) söner — parça parça kalmaz
          const ma = hooks && hooks.manAlpha != null ? hooks.manAlpha : 1;
          if (ma >= 0.999) drawMan(ctx, t, M, dusk);
          else if (ma > 0.001) { const m = ctx.getTransform(); withAlpha(ctx, ma, (x) => { x.setTransform(m); drawMan(x, t, M, dusk); }, 'p1-adam'); }
        }
      });
      if (hooks && typeof hooks[L.name] === 'function') hooks[L.name](ctx);
    }
  }

  function drawMan(ctx, t, M, dusk = 0) {
    if (!window.ADAM || !hasSpr('adam-oturan-govde')) {
      ctx.fillStyle = '#2B5D78'; ctx.beginPath(); ctx.ellipse(M.man[0], M.man[1] - 250, 110, 260, 0, 0, Math.PI * 2); ctx.fill(); return;
    }
    const A = ADAM.oturan; const sc = M.manScale ?? 1;
    const ox = M.man[0] - A.seat[0] * sc, oy = M.man[1] - A.seat[1] * sc;
    // baş: önce hafif öne eğik, "eyyühe'l-aziz" ile kalkar
    const lift = E.outBackSoft(inv(0.5, 1.45, t));
    const look = -0.12 * E.io2(inv(6.2, 7.15, t)) * (1 - dusk); // "Bu fihristede": başını sağ üstteki madalyonlara kaldırır
    const rot = lerp(0.2, -0.06, lift) + look + dusk * 0.2 + Math.sin(t * 1.1) * 0.006; // + öne eğik, − kalkık; akşamda düşünceli eğik
    drawPart(ctx, spr('adam-oturan-govde'), ox, oy, sc);
    drawPart(ctx, spr('adam-oturan-bas'), ox, oy, sc, rot);
  }

  // "fihriste": dünyadaki nimetler birer numune/başlık olarak işaretlenir; her birinden ufkun ötesine
  // (görünmeyen asıllarına) uzanan noktalı gösterge çizgileri. Sayfa/liste çizilmez (mecaz maddileştirilmez).
  const FLOAT = 104;          // madalyonun noktanın üstünde süzüldüğü yükseklik
  const MED_PX = 118;         // madalyon ekran çapı
  // madalyonların noktalarına göre süzülme yerleri (birbirini örtmesin diye ayrı ayrı)
  const OFF = { nar: [-40, -150], kovan: [-30, -120], uzum: [-30, -140], bugday: [-62, -140], nehir: [-40, -125], cicek: [-30, -150] };
  function horizonPt(c) { const [x, y] = w2s(camPar(c, 0.35), 905, 902); return [x, y]; } // ağaç tacının sağındaki açık ufuk
  function spotScreen(c, en) {
    const M = window.MANZARA; const sp = M && M.spots[en.spot]; if (!sp) return null;
    const pv = (M.spotPar && M.spotPar[en.spot]) ?? 0.8; return w2s(camPar(c, pv), sp[0], sp[1]);
  }
  function markerPos(c, en, t, i) {
    const s = spotScreen(c, en); if (!s) return [200 + i * 130, 1200];
    const o = OFF[en.spot] || [0, -FLOAT];
    return [s[0] + o[0] * c.z, s[1] + o[1] * c.z + Math.sin(t * 1.7 + i * 1.1) * 5];
  }
  // ufkun ötesi: göstergelerin kaybolduğu ince sis şeridi (uzak tepelerin önünde, vadinin ve ağacın arkasında)
  function drawHaze(ctx, t, c) {
    if (!window.UI) return; const tf = tF(); const hiP = E.io3(inv(tBiri(), tBiri() + 0.55, t));
    const hz = E.out2(inv(tf + 0.6, tf + 1.6, t)) * (1 - hiP * 0.4) * (1 - E.in2(inv(tZoom, 10.8, t)));
    if (hz <= 0) return; const H0 = horizonPt(c);
    if (UI.haze) UI.haze(ctx, H0[0] + 30, H0[1] + 6, 560, 70, '#FFF2DC', 0.32 * hz); else UI.glow(ctx, H0[0], H0[1], 160, '#FFF2DC', 0.2 * hz);
  }
  // nar madalyonunun içindeki narın gövde merkezi (ikon pikseli, merkezden) ve genişliği: dalışın çapası
  const POM_OFF = [-5, 12], POM_W = 140, MED_R = 143, FACE_R = 130; // FACE_R: krem yüz (altın halkanın iç kenarı)
  const herm = (t0, t1, p0, p1, v0, v1, t) => { const h = t1 - t0, u = clamp((t - t0) / h), u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * h * v0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * h * v1; };
  function narMedGeom(c, t, hiP) {
    const [mx, my] = markerPos(c, ENTRIES[0], t, 0); const sc = (MED_PX / 300) * (1 + 0.2 * hiP);
    return { mx, my, sc, px: mx + POM_OFF[0] * sc, py: my + POM_OFF[1] * sc };
  }
  // dalış hedefi: P2'nin ilk kamera anahtarında sofradaki narın ekran merkezi ve eşleşen genişlik
  const diveTarget = () => (window.P2 && P2.match ? P2.match() : { x: 540, y: 1060, w: 370 });
  // dalış durumu: ölçek (log uzayında Hermite; eşleşme anında yavaş, sonra hızlanarak açılır) ve madalyon yüzü penceresi
  function diveState(c, t, hiP) {
    if (t <= tZoom) return null;
    const g = narMedGeom(c, t, hiP), tg = diveTarget();
    const Lm = Math.log(tg.w / (POM_W * g.sc)), Lb = Math.log(S_BIG);
    let L, k;
    if (t < tMatch) { L = herm(tZoom, tMatch, 0, Lm, 0, 0.8, t); k = clamp(L / Lm); } else { L = herm(tMatch, tOpen, Lm, Lb, 0.8, 8.0, t); k = 1; }
    const s = Math.exp(L), ax = lerp(g.px, tg.x, k), ay = lerp(g.py, tg.y, k);
    return { g, s, ax, ay, win: { x: ax + (g.mx - g.px) * s, y: ay + (g.my - g.py) * s, r: FACE_R * g.sc * s } };
  }
  const hiAt = (t) => E.io3(inv(tBiri(), tBiri() + 0.55, t));
  function diveWindow(t) { const d = diveState(cam(t), t, hiAt(t)); return d ? d.win : null; }
  function drawIndex(ctx, t, c) {
    const tf = tF(); if (t < tf - 0.05) return;
    const hasUI = !!window.UI;
    const hiP = hiAt(t);
    // göstergeler, boncuklar, saplar ve vurgu halkası ölçek büyümeden önce söner (gökyüzüne tırmanan iri noktalar olmaz)
    const lineA = 1 - E.out2(inv(tZoom - 0.12, tZoom + 0.1, t));
    const H0 = horizonPt(c);
    ctx.save();
    const dv = diveState(c, t, hiP);
    if (dv) { ctx.translate(dv.ax, dv.ay); ctx.scale(dv.s, dv.s); ctx.translate(-dv.g.px, -dv.g.py); } // nar madalyonuna dalış
    // önce çizgiler (madalyonların arkasında)
    if (lineA > 0.004) ENTRIES.forEach((en, i) => {
      const st = tf + i * 0.09; const lp = E.out3(inv(st + 0.35, st + 1.2, t)); if (lp <= 0) return;
      const [mx, my] = markerPos(c, en, t, i); const isNar = i === 0;
      const dim = (isNar ? 1 : lerp(1, 0.22, hiP) * (1 - E.in2(inv(tZoom - 0.45, tZoom - 0.05, t)))) * lineA;
      if (dim <= 0.004) return;
      const col = isNar ? mix('#FFF0CF', '#FFD27A', hiP) : '#FFF0CF';
      const x0 = mx, y0 = my - MED_PX * 0.55; const x1 = lerp(x0, H0[0] + (i - 2.5) * 12, lp), y1 = lerp(y0, H0[1] + Math.abs(i - 2.5) * 3, lp);
      const flow = Math.max(0, t - tBu() + 0.3) * 38; // "fihristede": göstergeler ötelere akar
      // "âlem-i âhiretin": her çizgide sırayla (0.15 sn arayla) ufka doğru ilerleyen iri boyalı boncuk + kuyruğu;
      // geçtiği yerde çizginin kendi noktaları şişer (ışık/hale değil, daha yoğun ve iri noktalar)
      const wst = 7.2 + i * 0.15, wu = inv(wst, wst + 1.3, t);
      const wave = wu > 0 && wu < 1 && lp >= 1 ? { at: E.io2(wu), head: lerp(21, 13, E.io2(wu)), tail: 5, swell: 8.5, alpha: Math.min(1, Math.sin(wu * Math.PI) * 2.2), col: '#FFF7E4' } : null;
      ctx.save(); ctx.globalAlpha = dim * 0.92;
      if (hasUI) UI.dots(ctx, x0, y0, x1, y1, 1, col, { gap: 19, size: isNar ? 5.4 + hiP * 1.6 : 4.8, bend: (mx - W / 2) * 0.22, offset: -flow, wave });
      else { ctx.strokeStyle = col; ctx.setLineDash([2, 16]); ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); }
      ctx.restore();
    });
    // madalyonlar: noktalarından kalkıp üstlerinde süzülür, ince sapla bağlı
    ENTRIES.forEach((en, i) => {
      const st = tf + i * 0.09; const p = inv(st, st + 0.6, t); if (p <= 0) return;
      const sp = spotScreen(c, en);
      const [mx0, my] = markerPos(c, en, t, i); const isNar = i === 0;
      const rise = E.out3(p); const yy = sp ? lerp(sp[1], my, rise) : my; const mx = sp ? lerp(sp[0], mx0, rise) : mx0;
      const dim = isNar ? 1 : lerp(1, 0.3, hiP) * (1 - E.in2(inv(tZoom - 0.45, tZoom - 0.05, t)));
      const pop = E.outBack(clamp(p * 1.5), 1.8);
      if (sp && dim * lineA > 0.004) { // sap: madalyondan nimetin kendisine ince çizgi ve küçük halka
        ctx.save(); ctx.globalAlpha = dim * 0.9 * rise * lineA; ctx.strokeStyle = '#FFF0CF'; ctx.lineWidth = 2.6; ctx.lineCap = 'round';
        const dx = sp[0] - mx, dy = sp[1] - yy, L = Math.hypot(dx, dy) || 1;
        ctx.beginPath(); ctx.moveTo(mx + dx / L * MED_PX * 0.48, yy + dy / L * MED_PX * 0.48); ctx.lineTo(sp[0] - dx / L * 12, sp[1] - dy / L * 12); ctx.stroke();
        ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(sp[0], sp[1], 11, 0, 7); ctx.stroke(); ctx.restore();
      }
      const sc = (MED_PX / 300) * pop * (isNar ? 1 + 0.2 * hiP : 1);
      // vurgu halkası madalyonla aynı merkez ve ölçekte (kenara oturur); dalış başlarken söner
      if (isNar && hiP > 0 && hasUI && lineA > 0.004) {
        ctx.save(); ctx.globalAlpha = lineA; UI.glow(ctx, mx, yy, (MED_R + 70) * sc, '#FFC56B', 0.2 * hiP);
        UI.ring(ctx, mx, yy, (MED_R + 9) * sc, hiP, '#FFD36E', 7, 4); ctx.restore();
      }
      const goneA = isNar ? 1 : 1 - E.in2(inv(tZoom - 0.45, tZoom - 0.05, t)); // dalıştan önce diğerleri tamamen söner
      if (window.ARAYUZ && ARAYUZ.drawMed && hasSpr(en.icon)) { if (goneA > 0.01) ARAYUZ.drawMed(ctx, en.icon, mx, yy, sc, isNar ? 0 : hiP, goneA); }
      else if (hasSpr(en.icon)) drawSpr(ctx, spr(en.icon), mx, yy, sc, 0, dim);
      else { ctx.fillStyle = '#F6E7CF'; ctx.globalAlpha = dim; ctx.beginPath(); ctx.arc(mx, yy, 56 * pop, 0, 7); ctx.fill(); ctx.globalAlpha = 1; }
    });
    ctx.restore();
  }

  Engine.add({
    name: 'p1', t0: T0, t1: T1, z: 1,
    draw(ctx, t) {
      const c = cam(t);
      // açılış: ilk karede sahnenin ~%40'ı (adamın başı dahil) boyalı; kalan darbeler ~0.45 sn'de görünür biçimde sürülür
      const reveal = inv(-0.62, 1.11, t);
      if (reveal < 1) { ctx.save(); ctx.clip(BrushWipe.mask(reveal * 1.0, 21)); }
      drawWorld(ctx, t, c, 0, { 'tepe-orta': (x) => drawHaze(x, t, c) });
      // çiçek yaprakları süzülür
      driftParticles(ctx, ['cicek-tane-1', 'cicek-tane-2', 'cicek-tane-3'], t, { n: 7, speed: 70, y0: -60, scale: 0.55, wind: 26, stagger: 4, seed: 5, alpha: 0.95 * (1 - inv(4.0, 4.6, t)) });
      if (reveal < 1) ctx.restore();
      // liste için arka planı karart (dokuyu koruyan çarpma); dalışta dünya biraz daha geri çekilir (koyulaşır)
      const dimP = E.io2(inv(tF(), tF() + 0.7, t)); const diveD = E.io2(inv(tZoom, tZoom + 0.55, t));
      if (dimP > 0) { ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = (0.42 + 0.32 * diveD) * dimP; ctx.fillStyle = '#4A4F86'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
      drawIndex(ctx, t, c);
    },
  });
  window.P1 = { drawWorld, cam, diveWindow, tMatch, tOpen };
  // ses işaretleri
})();
