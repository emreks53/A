// Perde 2 — Lezzet (10.86 – 15.82): "cismanî olan rızıklardaki lezzetlerdir. Bu fâni,"
// Sofra, adamın yakın profili, tat halkaları; sonra akşam ışığında nimetlerin solması.
'use strict';
(() => {
  const T0 = 10.86, T1 = 15.82;
  const tLez = () => WT(20) ?? 12.75; // lezzetlerdir
  const tFani = () => WT(22);           // fâni

  defSprite('p2-duvar', () => {
    const S = Paint.sprite(W, H, { seed: 202 });
    // ışık sağ üstten genişçe gelir; başın arkasında parlak odak yok (hale gibi okunmasın)
    const f = (x, y) => clamp(0.26 + 0.52 * ((x / W) * 0.5 + (1 - y / H) * 0.5) + (NOISE(x * 0.0013 + 3, y * 0.0013) - 0.5) * 0.18);
    S.region(rectPath(0, 0, W, H), {
      ramp: ['#8E3E2C', '#B1543A', '#C96E3E', '#DA8A45', '#E8A653', '#F2C06A'], shade: f,
      dir: (x, y) => -0.55 + NOISE(x * 0.002, y * 0.002) * 0.5, len: [60, 130], wid: [16, 28], cover: 2.6, rim: false, jitter: 30, jitterFreq: 0.004, noise: 0.03,
    });
    return { canvas: S.finish({ emboss: 0.5 }), px: 0, py: 0 };
  });

  // sofra üstü yerleşim: yiyecek grubunun önerdiği ana takım (sofra pivotuna göre), temas gölgeleriyle
  const SOFRA = [600, 1712];
  const MAN = { x: 300, y: 935 }; // ADAM.yakin boynunun ekran yeri (kamera z=1): dirsek masanın uzak kenarında durur
  const FALLBACK = [
    { n: 'ekmek', x: 352, y: 1724, s: 0.62, w: null }, { n: 'bal', x: 1004, y: 1528, s: 0.5, w: null },
    { n: 'uzum', x: 942, y: 1640, s: 0.62, w: 'uzum-kuru' }, { n: 'nar-acik', x: 704, y: 1648, s: 0.78, w: 'nar-acik-kuru' },
    { n: 'hurma', x: 538, y: 1806, s: 0.46, w: null },
  ];
  let _items = null;
  function items() {
    if (_items) return _items;
    const Y = window.YIYECEK; const T = Y && Y.onTableSpots;
    if (!T || !Object.keys(T).length) return (_items = FALLBACK);
    _items = Object.entries(T).filter(([, o]) => o.main).sort((a, b) => a[1].z - b[1].z)
      .map(([n, o]) => ({ n, x: SOFRA[0] + o.x, y: SOFRA[1] + o.y, s: o.s, w: o.wither, sh: o.shadow }));
    return _items;
  }
  const narAt = () => { const it = items().find((q) => q.n === 'nar-acik'); return it ? [it.x, it.y] : [704, 1648]; };
  const narS = () => { const it = items().find((q) => q.n === 'nar-acik'); return it ? it.s : 0.7; };
  // eşleşen kesme: P1'deki madalyon narı tam buraya ve bu boya dalar (yarım narın görsel merkezi, ekran)
  const Z0 = 1.5, TGT = { x: 540, y: 1060 };
  const narC = () => { const [x, y] = narAt(); return [x, y - 5 * narS()]; };
  // madalyondaki bütün nar (yuvarlak) yarım narın (geniş, yassı) genişliğinin ~0.8'ine eşlenir: kütleler örtüşür
  function match() { return { x: TGT.x, y: TGT.y, w: 436 * narS() * Z0 * 0.8 }; }

  const V1 = { x: 6, y: 5, z: 0.008 };
  function cam(t) {
    let c;
    if (t < 12.45) {
      // açılış: dalışın bittiği yerde sofradaki nar ortada, üstte nar taneli el; kesmeden hemen sonra durmadan
      // (sıfır olmayan başlangıç hızıyla) yukarı ve geri çekilip adamın taneleri ağzına götürdüğü geniş plana oturur
      const [nx, ny] = narC(); const K0 = { x: nx - (TGT.x - 540) / Z0, y: ny - (TGT.y - 960) / Z0, z: Z0 };
      const K1 = { x: 540, y: 960, z: 1.0 }; const d = 12.45 - T0, f = 0.2 / d;
      // geniş plana oturuş tam durmaz: yerken (12.6) kadraj çok yavaş sağa/aşağı süzülmeyi sürdürür
      c = camSmooth([[T0, K0, { v: { x: (K1.x - K0.x) * f, y: (K1.y - K0.y) * f, z: Math.log(K1.z / K0.z) * f } }], [12.45, K1, { v: V1 }]], t);
    } else {
      // geniş planda (yerken, "lezzetlerdir") yavaş süzülme, durmadan "fâni … rezil"de solan nimetlere doğru aşağı
      // inişe bağlanır; adam kadrajın sol üstüne çekilir. Son 0.26 sn'deki hafif sağa/aşağı-geri kayma P3'ün açılış
      // hareketiyle aynı yönde (çözülmede ters hareket yok)
      const v = { x: 54, y: -46, z: -0.065 };
      c = camSmooth([[12.45, { x: 540, y: 960, z: 1.0 }, { v: V1 }], [14.4, { x: 558, y: 1000, z: 1.05 }, { v: { x: 30, y: 70, z: 0.035 } }],
        [15.56, { x: 700, y: 1330, z: 1.2 }, { v }], [T1, { x: 714, y: 1318, z: 1.18 }, { v }]], t);
    }
    const b = breathe(t, 0.6); c.x += b.x; c.y += b.y; c.r = b.r; return c;
  }

  function drawMan(ctx, t) {
    if (!window.ADAM || !hasSpr('adam-yakin-govde')) { ctx.fillStyle = '#2B5D78'; ctx.beginPath(); ctx.ellipse(300, 1100, 260, 380, 0, 0, 7); ctx.fill(); return; }
    const A = ADAM.yakin; const sc = 1;
    const ox = MAN.x - A.neck[0], oy = MAN.y - A.neck[1];
    // kol: nar tanelerini ağza götürür (tadar), sonra hafifçe iner; "fâni"de el sofranın arkasına, kucağa iner
    // (önkol kendi ekseni boyunca aşağı kayar, hafifçe dikleşir; sofranın uzak kenarının arkasında kaybolur)
    const up = E.io3(inv(11.15, 12.6, t)); const down = E.io2(inv(13.15, 14.2, t)); const rest = E.io2(inv(14.6, 15.3, t));
    const armRot = lerp(0.4, 0, up) + down * 0.3 - rest * 0.14;
    const ax = Math.sin(armRot + 0.105), ay = -Math.cos(armRot + 0.105); // dirsekten ele birim yön (önkol açısı ≈ dikey + 0.105)
    const drop = rest * 1060, ex = -ax * drop, ey = -ay * drop; // el sofra kenarını hareketin hızlı kısmında geçer (kenarda oyalanmaz)
    // baş: tadarken hafifçe öne ve geri (çiğneme), fânilikte düşünceli eğilir (+ öne/aşağı)
    const chew = 0.022 * Math.sin(Math.max(0, t - 12.7) * 9) * (1 - E.io2(inv(12.7, 13.5, t))) * (t > 12.7 ? 1 : 0);
    const headRot = 0.03 * E.ioSine(inv(12.5, 12.75, t)) - 0.03 * E.ioSine(inv(12.75, 13.3, t)) + chew
      + 0.16 * E.io3(inv(tFani() - 0.05, tFani() + 0.85, t)) + Math.sin(t * 1.3) * 0.004;
    drawPart(ctx, spr('adam-yakin-govde'), ox, oy, sc);
    drawPart(ctx, spr('adam-yakin-bas'), ox, oy, sc, headRot);
    // taneler ağza girince boş tutam (yendi)
    const eaten = hasSpr('adam-yakin-kol-bos') ? E.io2(inv(12.56, 12.7, t)) : 0;
    if (eaten < 1) drawPart(ctx, spr('adam-yakin-kol'), ox + ex, oy + ey, sc, armRot, 1);
    if (eaten > 0) drawPart(ctx, spr('adam-yakin-kol-bos'), ox + ex, oy + ey, sc, armRot, eaten);
    return { mouth: [ox + A.mouth[0], oy + A.mouth[1]] };
  }

  function drawScene(ctx, t) {
    const c = cam(t);
    ctx.save(); camApply(ctx, camPar(c, 0.35)); drawSpr(ctx, spr('p2-duvar'), -60, -40, 1.12); ctx.restore();
    const wither = E.io2(inv(tFani() + 0.05, tFani() + 1.0, t));
    // P3'e geçişten önce yakın plandaki adam tek parça (grup alfa) söner: vadideki küçük adamla üst üste binmez
    const manA = 1 - E.io2(inv(15.36, 15.54, t));
    withCam(ctx, c, () => {
      let man = null;
      if (manA >= 0.999) man = drawMan(ctx, t);
      else if (manA > 0.001) { const m = ctx.getTransform(); withAlpha(ctx, manA, (x) => { x.setTransform(m); man = drawMan(x, t); }, 'p2-adam'); }
      if (hasSpr('sofra')) drawSpr(ctx, spr('sofra'), SOFRA[0], SOFRA[1], 1.0);
      for (const it of items()) {
        if (!hasSpr(it.n)) continue;
        const sh = it.sh && hasSpr(it.sh) ? it.sh : null;
        if (sh) drawSpr(ctx, spr(sh), it.x, it.y, it.s);
        if (it.w && wither > 0 && hasSpr(it.w)) {
          drawSpr(ctx, spr(it.n), it.x, it.y, it.s * lerp(1, 0.985, wither), 0, 1 - wither);
          drawSpr(ctx, spr(it.w), it.x, it.y, it.s, 0, wither);
        } else drawSpr(ctx, spr(it.n), it.x, it.y, it.s);
      }
      // tat: yanakta sıcak, yumuşak bir ışıltı ve dudakta birkaç küçük parıltı; sofradaki narda hafif parlama
      const tl = tLez();
      if (window.UI && man) {
        const env = E.out2(inv(tl - 0.05, tl + 0.3, t)) * (1 - E.io2(inv(tl + 0.9, tl + 1.6, t)));
        if (env > 0.01) UI.glow(ctx, man.mouth[0] - 30, man.mouth[1] - 30, 120, '#FFD9A0', 0.16 * env);
        [[34, -26, 0], [52, 8, 0.14], [22, 30, 0.28]].forEach(([dx, dy, d]) => { const st = tl + d; if (t > st && t < st + 0.7) UI.sparkle(ctx, man.mouth[0] + dx, man.mouth[1] + dy, 22, t - st, '#FFF4DC'); });
        const r = rng(77); const [nx, ny] = narAt();
        for (let i = 0; i < 5; i++) { const st = tl + 0.1 + i * 0.16; const px = nx - 70 + r() * 140, py = ny - 40 + r() * 60; if (t > st && t < st + 0.7) UI.sparkle(ctx, px, py, 24 + r() * 10, t - st, '#FFFFFF'); }
      }
    });
    // akşam: ışık turuncuya sonra mora döner
    const dusk = E.io2(inv(tFani() - 0.1, tFani() + 1.2, t));
    if (dusk > 0) {
      ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = dusk * 0.55;
      const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#9A6A9A'); g.addColorStop(0.6, '#C98A6A'); g.addColorStop(1, '#7A5A7A');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    }
  }

  Engine.add({
    name: 'p2', t0: T0, t1: T1, z: 2,
    draw(ctx, t) {
      // dalış: sofra sahnesi önce P1'deki nar madalyonunun krem yüzünün içinde belirir (madalyon narı → sofradaki nar),
      // madalyon büyüdükçe pencere genişler ve 11.24'te bütün kadrajı kaplar (iki ölçekteki adam üst üste binmez)
      const win = window.P1 && P1.diveWindow && t < P1.tOpen ? P1.diveWindow(t) : null;
      if (win) { ctx.save(); ctx.beginPath(); ctx.arc(win.x, win.y, win.r, 0, Math.PI * 2); ctx.clip(); }
      withAlpha(ctx, E.io2(inv(10.88, 11.0, t)), (c) => drawScene(c, t), 'p2');
      if (win) ctx.restore();
    },
  });
  window.P2 = { match, cam };
})();
