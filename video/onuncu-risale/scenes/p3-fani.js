// Perde 3 — Fânilik (15.5 – 17.85): "rezil, zelil dünyada"
// Akşam renklerinde sönük vadi; yapraklar düşer. Adam alt yazı satırının (y≈1385) tamamen üstünde oturur:
// ufuk onun göz hizasında, "alçak" anlamı adamın önündeki çimenin üstüne düşer (adamı etiketlemez).
'use strict';
(() => {
  const T0 = 15.5, T1 = 17.85; // p4 fırça silmesinin (17.12–17.74) altında maske tamamlanana dek çizilir
  function cam(t) {
    // yakın başlangıçtan (P2'nin solan nimetlerinden çözülürken) yumuşak bir kalkışla geri çekilir; adamın oturduğu
    // zemin çizgisi her an alt yazı satırının üstünde kalır (kamera y'si zoomla birlikte ayarlı)
    const c = camSmooth([
      [T0, { x: 640, y: 1395, z: 1.3 }, { v: { x: 20, y: -40, z: -0.12 } }],
      [16.45, { x: 698, y: 1290, z: 1.0 }, { v: { x: 4, y: -4, z: -0.004 } }],
      [T1, { x: 702, y: 1285, z: 0.995 }],
    ], t);
    const b = breathe(t, 0.5); c.x += b.x; c.y += b.y; c.r = b.r; return c;
  }
  // P4'ün fırça darbeleri adama ulaşmadan önce adam tek parça söner (darbe şeritleri arasında beden parçası kalmaz)
  const tManOut = 17.18; // darbeler adamın kutusuna ~17.30'da değer (p4: 17.12–17.74, tohum 33)
  function drawScene(ctx, t) {
    if (!window.P1) return;
    const c = cam(t);
    P1.drawWorld(ctx, t, c, 1, { manAlpha: 1 - E.io2(inv(tManOut, tManOut + 0.13, t)) });
    // sönük, soluk akşam: çarpma ile renk düşür
    ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = 0.5;
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#6E5A8E'); g.addColorStop(0.55, '#B0807A'); g.addColorStop(1, '#5E4A6A');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    ctx.save(); ctx.globalCompositeOperation = 'saturation'; ctx.globalAlpha = 0.35; ctx.fillStyle = '#808080'; ctx.fillRect(0, 0, W, H); ctx.restore();
    // birkaç yaprak ağacın tacının sağ yarısından (gökten değil) adamın önüne süzülür; başının çevresinden geçmez
    // (başın üstünde/yanında yapraklar çelenk ya da hale gibi okunmasın)
    driftParticles(ctx, ['yaprak-3', 'yaprak-4', 'yaprak-2', 'yaprak-3'], t, { n: 8, start: T0 - 0.5, speed: 150, x0: 560, x1: 860, y0: 560, scale: 0.7, wind: 34, stagger: 1.6, seed: 44 });
  }
  Engine.add({
    name: 'p3', t0: T0, t1: T1, z: 3,
    // P2 (yakın plandaki adam önceden söndü) yalnız sofra/duvar olarak vadiye çözülür
    draw(ctx, t) { withAlpha(ctx, E.io2(inv(T0 + 0.02, T0 + 0.3, t)), (c) => drawScene(c, t), 'p3'); },
  });
})();
