// KIT: S-135 "Atmosferik Katmanlar" dilinde, kodla çizilen, parametreli sahne öğeleri.
// ---------------------------------------------------------------------------------------------------------------
// ORTAK SÖZLEŞME (her öğe için):
//   fn(ctx, o)  — o.x, o.y: dünya konumu (çoğunda TABAN noktası: öğe y'nin üstünde durur), o.s: ölçek (yerel birim × s)
//   o.t         — saniye (döngü fazı; aynı t → aynı kare, deterministik)
//   o.light     — ışık yönü: +1 sağdan, -1 soldan. Işığa bakan yarı açık ton, öbür yarı tek ton gölge (keskin ayrım, degrade yok)
//   o.haze      — [pusRengi, k]: bütün renkler k oranında pusa karışır (hava perspektifi: uzak katmanda 0.3–0.7)
//   o.seed      — biçim çeşitlemesi (C.rnd/C.hash ile; rastgelelik yok)
//   Renk alanları verilmezse TOD.golden'a uygun varsayılanlar kullanılır.
//
// GÖK / PALET
//   K.TOD[ad]            günün saatine göre palet: noon golden sunset dusk night dawn fog (bkz. STYLE_NOTES.md)
//   K.skyLayer(ctx, tod, o)  gök + güneş/ay + şerit bulutlar (o: {sunX,sunY,sunR,t,clouds:[[x,y,w,h,a]...], drift, sky:false → yalnız bulut})
//   K.layerCol(tod, i, n, hazeK) katman rengi seçici (uzaktan yakına)
// ARAZİ
//   K.dunes(ctx,o)       kum tepesi sırası. o: {base, items:[{x,w,h,a?,sharp?,rs?}], lit, shade, light, x0,x1,bottom,
//                        t, ripples:{n,col,a,speed,amp}, crest:{a,len,col,n,th,rate,rise} (tepeden savrulan kum), wind}. Döner: prof(x)
//                        NOT: base, bir sonraki (önündeki) katmanın örttüğü yerde olsun; gölge yüzü tabandan bottom'a dek iner.
//   K.duneProfile(o)     çizmeden profil fonksiyonu
//   K.ridge(ctx,o)       düz siluet sırt (uzak katman): {f (x→y) | base,amp,seed,freq,bumps, colTop,colBot,yTop,yBot,x0,x1,bottom}
//   K.fog(ctx,o)         yapılı, yatayda sürüklenen sis bandı: {y, h, col, a, t, speed, dir, n, seed, x0, x1}
//   K.sandVeil(ctx,o)    kum tülü (ince savrulan perde): {prof|y, x0,x1, t, k(0..1 yoğunluk), col, a, wind, n, h, seed}
//   K.grains(ctx,o)      yerde akan kum taneleri: {prof|y0,y1, x0,x1, t, n, col, a, speed, wind, hop, size, seed}
//   K.ripples(ctx,o)     basit tam genişlik dalga çizgileri: {y0,y1, x0,x1, t, n, col, a, speed, amp, lw}
//   K.rippleField(ctx,o) ORGANİK dalgacık alanı (tercih et): {x0,x1,y0,y1, rows, t, speed, col, a, thick, persp, len, amp, colLit, seed}
//   K.rock(ctx,o)        taş: {x,y,w,h,light,col,colSh,seed}
// BİTKİ
//   K.palm(ctx,o)        hurma: {x,y,s,h(gövde boyu, ~280),lean,t,light,sway,fronds,seed,flat(tek renk siluet),col?,dates}
//   K.grass(ctx,o)       ot kümesi: {x,y,s,n,h,spread,t,light,col,colLit,sway,seed,dry}
//   K.shrub(ctx,o)       çalı: {x,y,s,t,light,col,colLit,seed,dry(0..1 kuruma),bare(0..1 yaprak kaybı),sway}
//   K.tulip(ctx,o)       çöl lalesi: {x,y,s,t,open(0 tomurcuk→1 açık),wilt(0..1 solma, boyun bükümü),lost(0..1 düşen taç yaprağı),light,col,sway}
//   K.petal(ctx,o)       tek taç yaprağı (düşen yaprak için): {x,y,s,rot,col,colSh}
//   K.tree(ctx,o)        yapraklı ağaç: {x,y,s,grow(0 fidan→1 büyük),t,light,sway,seed,fruits(0..1 | [k1,k2,k3]),bare,dry,leaf,leafLit,trunk,trunkLit}
//   K.leaf(ctx,o)        tek uçuşan yaprak: {x,y,s,rot,col,colSh}
// YAPI
//   K.tent(ctx,o)        çadır: {x,y,s,t,light,col,colSh,inside}
//   K.fire(ctx,o)        küçük ateş: {x,y,s,t,k(0 kor→1 canlı),light,smoke,sparks,glow}
//   K.wall(ctx,o)        kerpiç duvar: {x,y(sol-alt),w,h,light,col,colSh,cap,crack(0..1),broken(0..1),seed}
//   K.archPath(cx,by,w,h) sivri kemer açıklığı Path2D (taban ortası cx,by; açıklık w×h)
//   K.arch(ctx,o)        duvarda sivri kemer açıklık/pencere: {x,y(taban),w,h,depth,light,col,colLit,inner,frame:false,frameCol}
//   K.archWindow(ctx,o)  ekranı kaplayan duvar + sivri kemerli pencere (içi boş, sahne arkada görünür): {x,y,w,h,depth,light,col,colSh,x0,y0,x1,y1}
//   K.dome(ctx,o)        sade kubbe: {x,y(kubbe tabanı),r,h,n,light,col,colSh,rib}
//   K.caravanserai(ctx,o) kubbeli küçük kervansaray/mescit: {x,y,s,light,wall,wallSh,dome,domeSh,door}
//   K.pool(ctx,o)        durgun su/havuz: {x,y,w,h,t,light,water,waterDeep,rim,rimSh,reflect(ctx,o),rings:[{t0,x,y,dur}],shimmer}
// CANLI
//   K.flock(ctx,o)       kuş sürüsü: {x,y,n,s,t,col,seed,spread}
//   K.butterfly(ctx,o)   kelebek: {x,y,s,t,col,colSh,flap(Hz),rot,rest(0..1 konmuş)}
//   K.firefly(ctx,o)     ateşböceği: {x,y,t,k,col,r}
// ---------------------------------------------------------------------------------------------------------------
'use strict';
const C = require('./core');
const { Path2D } = require('@napi-rs/canvas');
const { mix, rgba, clamp, lerp, hash, rnd } = C;
const TAU = Math.PI * 2;

const hzc = (c, o) => (o && o.haze && o.haze[1]) ? mix(c, o.haze[0], o.haze[1]) : c;
const ss = k => { k = clamp(k); return k * k * (3 - 2 * k); };
// organik salınım: iki sinüsün toplamı (periyot P sn, faz ph) → −1..1
const wob = (t, P, ph = 0) => 0.72 * Math.sin(t * TAU / P + ph) + 0.28 * Math.sin(t * TAU / (P * 0.57) + ph * 1.7 + 1.3);
const mod = (a, n) => ((a % n) + n) % n;

// ---------- GÜNÜN SAATLERİ ----------
// layers: uzaktan yakına sırt renkleri (her biri [ışık, gölge]); band: mana bandı için orta-koyu ton.
const TOD = {
  noon: {
    sky: [[0, '#79B2DC'], [0.3, '#A6CBE6'], [0.55, '#E4E8EA'], [0.72, '#F7F1E6']], haze: '#F7F0E4', fogCool: '#E6EBEF',
    sun: { core: '#FFFDF5', glow: '#FFF3D9' }, cloud: '#FBFAF7',
    layers: [['#DCD9DD', '#CFC9D3'], ['#EAD8C2', '#D9BFA8'], ['#F2D8B2', '#DDB08A'], ['#F2CC9C', '#D29A6E'], ['#E9B784', '#B87A55']],
    band: '#9A6446', ground: '#C98A5E', leaf: '#4E9A57', leafLit: '#7DBF6B', trunk: '#7E5B40', trunkLit: '#A57A55',
  },
  golden: {
    sky: [[0, '#86B9DD'], [0.2, '#A9CDE6'], [0.36, '#DCE3EA'], [0.47, '#F7EBD9'], [0.6, '#F8E0C0']], haze: '#F6E3CA', fogCool: '#E5E4EC',
    sun: { core: '#FFF7E6', glow: '#FCE3B8' }, cloud: '#F8F3EC',
    layers: [['#CFCCE0', '#C2BED6'], ['#E2CBC6', '#D3B6B4'], ['#EECBA0', '#D9A985'], ['#EDB985', '#C98760'], ['#D9935E', '#A8603F']],
    band: '#8E5741', ground: '#C27D5A', leaf: '#3E9A5F', leafLit: '#74BC6E', trunk: '#7A5638', trunkLit: '#A9784E',
  },
  sunset: {
    sky: [[0, '#5F78AE'], [0.25, '#9C93B8'], [0.42, '#E7A994'], [0.55, '#F6C48A'], [0.65, '#F9D9A6']], haze: '#F3C9A2', fogCool: '#D9B9C0',
    sun: { core: '#FFF0CC', glow: '#FFC88A' }, cloud: '#F7D3B9',
    layers: [['#B9A2BC', '#A68DAE'], ['#D3A3A2', '#BD8890'], ['#E5A882', '#C57E6A'], ['#D98C62', '#A9604C'], ['#B8694A', '#7E4237']],
    band: '#6E3B33', ground: '#9E5A45', leaf: '#3F7E57', leafLit: '#7FA765', trunk: '#5E3F32', trunkLit: '#8E5D44',
  },
  dusk: {
    sky: [[0, '#3F4F80'], [0.3, '#6F6E9E'], [0.48, '#B39CBC'], [0.62, '#E2B6AE']], haze: '#C9AFC4', fogCool: '#B9A6C9',
    sun: { core: '#FBE3C8', glow: '#E9B6A6' }, cloud: '#D8BFCB',
    layers: [['#9C8DB0', '#8C7DA3'], ['#A88FAE', '#917AA0'], ['#B08FA1', '#8C6F8C'], ['#9A7488', '#6E5571'], ['#6E5470', '#4C3C58']],
    band: '#4A3C58', ground: '#6A5272', leaf: '#3C6A5A', leafLit: '#5E8A6E', trunk: '#4A3A44', trunkLit: '#6C5560',
  },
  night: {
    sky: [[0, '#141D33'], [0.35, '#1E2A45'], [0.55, '#2B3A5C'], [0.68, '#3D4D70']], haze: '#3A4868', fogCool: '#4A5878',
    sun: { core: '#F3EEDD', glow: '#AFC0DA' }, cloud: '#34436A',
    layers: [['#34426A', '#2C3960'], ['#36446A', '#2B375C'], ['#3A4670', '#2A3456'], ['#3B4570', '#262E4E'], ['#303A5E', '#1F2642']],
    band: '#2A3150', ground: '#2E3658', leaf: '#2C4A4C', leafLit: '#41656A', trunk: '#2B2A36', trunkLit: '#423F4E',
  },
  dawn: {
    sky: [[0, '#8FA6D2'], [0.28, '#B7BEDC'], [0.45, '#EBCFCB'], [0.6, '#FBE3CF']], haze: '#F4DDD2', fogCool: '#DCD8E6',
    sun: { core: '#FFF6E8', glow: '#FAD8C2' }, cloud: '#F6E4E0',
    layers: [['#C7C3DD', '#B8B2D2'], ['#D9C4CF', '#C6AFC0'], ['#E8C6B2', '#CFA59A'], ['#E3B497', '#B98577'], ['#C08A74', '#8E5E58']],
    band: '#7A5052', ground: '#B3826E', leaf: '#4A8A66', leafLit: '#7DB07A', trunk: '#6A4C42', trunkLit: '#93705E',
  },
  fog: {
    sky: [[0, '#A9B6C2'], [0.4, '#C5CDD3'], [0.62, '#D9DDDE']], haze: '#D2D8DB', fogCool: '#CDD6DC',
    sun: { core: '#F4F3EE', glow: '#E3E6E6' }, cloud: '#DDE2E5',
    layers: [['#BFC4CA', '#B3B8C0'], ['#B3B4B8', '#A2A5AD'], ['#A8A39F', '#94918F'], ['#9A918A', '#7F7873'], ['#7C726C', '#5E5755']],
    band: '#5E5755', ground: '#8A807A', leaf: '#5B7468', leafLit: '#7A9284', trunk: '#5A504C', trunkLit: '#766B66',
  },
};
function layerCol(tod, i, n, hazeK = 0) { const T = TOD[tod] || tod; const L = T.layers; const j = Math.round(i / Math.max(1, n - 1) * (L.length - 1)); return [mix(L[j][0], T.haze, hazeK), mix(L[j][1], T.haze, hazeK)]; }

// Gök: degrade + güneş + şerit bulutlar (bulutlar yavaşça sürüklenir)
function skyLayer(ctx, tod, o = {}) {
  const T = TOD[tod] || tod;
  if (o.sky !== false) C.sky(ctx, T.sky, o.y0 == null ? -300 : o.y0, o.y1 == null ? 1300 : o.y1);
  if (o.sunR) C.sunDisc(ctx, o.sunX, o.sunY, o.sunR, o.sunCore || T.sun.core, o.sunGlow || T.sun.glow, o.glowR || 3.6, o.glowA == null ? 0.55 : o.glowA);
  const t = o.t || 0, dr = o.drift == null ? 5 : o.drift;
  for (const [i, cl] of (o.clouds || []).entries()) {
    const [x, y, w, h, a] = cl; const v = dr * (0.6 + 0.5 * hash(i * 3.7 + 1)) * (i % 2 ? 1 : -0.7);
    C.stripCloud(ctx, x + v * t, y, w, h, o.cloudCol || T.cloud, a == null ? 0.85 : a);
  }
}

// ---------- SIRTLAR ----------
function ridge(ctx, o) {
  const f = o.f || C.ridgeFn(o.base, o.amp || 60, o.seed || 1, { freq: o.freq || 0.004, waves: o.waves || 3, bumps: o.bumps || [] });
  const x0 = o.x0 == null ? -1500 : o.x0, x1 = o.x1 == null ? 2600 : o.x1, bottom = o.bottom == null ? 2600 : o.bottom;
  if (o.colBot) C.fillProfileGrad(ctx, f, x0, x1, bottom, hzc(o.colTop, o), hzc(o.colBot, o), o.yTop, o.yBot, o.step || 6);
  else C.fillProfile(ctx, f, x0, x1, bottom, hzc(o.colTop || o.col, o), o.step || 6);
  return f;
}

// ---------- KUM TEPELERİ ----------
// Tepe: tepe noktası (x, base-h), genişlik w, a: asimetri (>1 sağ yamaç uzun), sharp: tepe sivriliği (1.5 sivri – 2.2 yuvarlak)
// rs: sırt çizgisinin tabana indiği yer (w biriminde, gölge yönüne +). Gölge yüzü ışığın ters yanında.
function bump(d, x) { const u = (x - d.x) / d.w; const k = u < 0 ? 1 / (d.a || 1) : (d.a || 1); return d.h * Math.exp(-Math.pow(Math.abs(u / k), d.sharp || 2)); }
function duneProfile(o) { const base = o.base, items = o.items; return x => { let y = base; for (const d of items) y = Math.min(y, base - bump(d, x)); return y; }; }
function dunes(ctx, o) {
  const base = o.base, items = o.items, L = o.light || 1;
  const x0 = o.x0 == null ? -1500 : o.x0, x1 = o.x1 == null ? 2600 : o.x1, bottom = o.bottom == null ? base + 2400 : o.bottom;
  const lit = hzc(o.lit, o), shade = hzc(o.shade, o), t = o.t || 0;
  const prof = duneProfile(o);
  const step = o.step || 5;
  const sil = new Path2D(); sil.moveTo(x0, bottom); for (let x = x0; x <= x1 + step; x += step) sil.lineTo(x, prof(x)); sil.lineTo(x1 + step, bottom); sil.closePath();
  ctx.fillStyle = lit; ctx.fill(sil);
  ctx.save(); ctx.clip(sil);
  const side = -L;
  for (const [i, d] of items.entries()) {
    const own = new Path2D(); const ex = d.w * 3.2;
    // etek: yamaç en dik yerinden sonra düzleşip yatay bir taban çizgisine dönüşmez, aynı eğimle öndeki katmanın altına iner.
    // (Yoksa komşu kumulun ışıklı yüzü bu yatay çizgide kesilir ve havada kalmış, sivri köşeli bir yama gibi okunur.)
    { const wing = sg => { const P = []; let y = base - d.h, m = 0, on = false;
        for (let q = step; q <= ex; q += step) { const yb = base - bump(d, d.x + sg * q), k = yb - y; if (!on && k < m) on = true; if (!on) { m = k; y = yb; } else y += m; P.push([d.x + sg * q, Math.min(y, bottom)]); }
        return P; };
      const A = wing(-1), B = wing(1); own.moveTo(d.x, base - d.h); for (const [x, y] of B) own.lineTo(x, y); own.lineTo(d.x + ex, bottom); own.lineTo(d.x - ex, bottom); for (let j = A.length - 1; j >= 0; j--) own.lineTo(A[j][0], A[j][1]); own.closePath(); }
    // dalgacıklar (ışıklı yüzde, kontur boyunca; yavaş kayar)
    const R = o.ripples;
    if (R && R.n) {
      ctx.save(); ctx.clip(own);
      ctx.strokeStyle = rgba(hzc(R.col || mix(o.lit, o.shade, 0.45), o), R.a == null ? 0.35 : R.a); ctx.lineWidth = R.lw || 2; ctx.lineCap = 'round';
      for (let k = 1; k <= R.n; k++) {
        const f = k / (R.n + 1); const ph = (R.speed || 0.25) * t * TAU * 0.15 + k * 1.7 + i;
        ctx.beginPath(); let first = true;
        const xa = d.x - d.w * 2.4, xb = d.x + d.w * 2.4;
        for (let x = xa; x <= xb; x += 8) {
          const b = bump(d, x); if (b < d.h * 0.04) { first = true; continue; }
          const y = base - b * (1 - f) + Math.sin(x * 0.021 + ph) * (R.amp || 4) * (0.4 + f) + f * 6;
          if (first) { ctx.moveTo(x, y); first = false; } else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      ctx.restore();
    }
    // gölge yüzü: tepe noktasından tabana inen sırt çizgisinin gölge tarafı
    // sırt çizgisi tepeden ışık tarafına doğru kavis çizerek iner → gölge yüzü aşağı doğru genişleyen hilal
    const top = base - d.h, rs = d.rs == null ? 0.38 : d.rs;
    ctx.save(); ctx.clip(own);
    // gölge yüzü etekte ışıklı kumun tonuna açılır (pus): iki yamacın kesiştiği vadi ucu sivri bir köşe olarak kalmaz
    { const sg = ctx.createLinearGradient(0, base - d.h * 0.42, 0, base + d.h * 0.14 + 12); for (let q = 0; q <= 6; q++) sg.addColorStop(q / 6, mix(shade, lit, 0.94 * ss(q / 6))); ctx.fillStyle = sg; } ctx.beginPath();
    ctx.moveTo(d.x + side * 2, top - 2);
    ctx.bezierCurveTo(d.x - side * d.w * 0.03, top + d.h * 0.32, d.x - side * d.w * rs * 0.45, base - d.h * 0.3, d.x - side * d.w * rs, base + 30);
    ctx.lineTo(d.x - side * d.w * rs * 2.4, base + 30 + (d.h * 0.3 + 30) * 2.55);   // sınır, son eğimiyle öndeki katmanın altına kadar iner
    ctx.lineTo(d.x - side * d.w * rs * 2.4, bottom); ctx.lineTo(d.x + side * d.w * 6, bottom); ctx.lineTo(d.x + side * d.w * 6, top - 400); ctx.lineTo(d.x, top - 400); ctx.closePath(); ctx.fill();
    ctx.restore();
    // tepeden savrulan kum (sırt tülü): tepe noktasından rüzgâr yönünde açılarak uzayan, solarak kaybolan katmanlı tüller
    const cr = o.crest;
    if (cr && cr.a > 0) {
      const wind = o.wind || side; const len = (cr.len || 70) * (d.h / 200 + 0.4);
      const nP = cr.n || 4;
      for (let j = 0; j < nP; j++) {
        const ph = mod(t * (cr.rate || 0.45) * (0.8 + 0.4 * hash(i * 5 + j)) + j / nP + hash(i * 7 + j), 1);
        const a = cr.a * Math.pow(1 - ph, 1.3) * Math.min(1, ph * 6) * (0.6 + 0.4 * hash(i * 3 + j * 5));
        if (a < 0.01) continue;
        const L2 = len * (0.35 + 1.1 * ph), th = (cr.th || 3) * (1 + 3.2 * ph), y0 = top + 1 + j * 1.2, rise = (cr.rise || 0.08) * (0.5 + hash(j + i));
        const ex = d.x + wind * L2, ey = y0 - L2 * rise;
        ctx.fillStyle = rgba(hzc(cr.col || o.lit, o), a);
        ctx.beginPath(); ctx.moveTo(d.x, y0);
        ctx.quadraticCurveTo(d.x + wind * L2 * 0.45, (y0 + ey) / 2 - th, ex, ey);
        ctx.quadraticCurveTo(d.x + wind * L2 * 0.5, (y0 + ey) / 2 + th * 0.6, d.x, y0 + 2); ctx.closePath(); ctx.fill();
      }
    }
  }
  ctx.restore();
  return prof;
}

// ---------- SİS ----------
// Temel dikey sis degradesi + üstünde yatayda sürüklenen, uçları yuvarlak uzun sis şeritleri (yapılı, düz değil)
function fog(ctx, o) {
  const y = o.y, h = o.h || 120, col = o.col, a = o.a == null ? 0.8 : o.a, t = o.t || 0;
  const x0 = o.x0 == null ? -1500 : o.x0, x1 = o.x1 == null ? 2600 : o.x1;
  if (o.base !== false) { // en yoğun yerinden sonra bir süre sürer, sonra yumuşakça söner: önündeki katman örtmese de yatay kenar görünmez
    const hold = o.hold == null ? h * 0.9 : o.hold, out = o.out == null ? h * 1.3 : o.out, tot = h + hold + out;
    const g = ctx.createLinearGradient(0, y, 0, y + tot);
    g.addColorStop(0, rgba(col, 0)); g.addColorStop(0.55 * h / tot, rgba(col, a * 0.55)); g.addColorStop(h / tot, rgba(col, a)); g.addColorStop((h + hold) / tot, rgba(col, a)); g.addColorStop(1, rgba(col, 0));
    ctx.fillStyle = g; ctx.fillRect(x0, y, x1 - x0, tot);
  }
  const n = o.n == null ? 7 : o.n, span = x1 - x0, r = rnd((o.seed || 1) * 7919 + 13);
  const sp = (o.speed == null ? 10 : o.speed) * (o.dir || 1);
  for (let i = 0; i < n; i++) {
    // sürüklenen pus öbeği: her yönde yumuşak sönen yassı elips (düz yatay çizgi gibi okunan ince şerit çizilmez)
    const len = (o.len || 520) * (0.6 + r() * 0.9), th = h * (0.09 + r() * 0.14), yy = y + h * (0.05 + r() * 0.6);
    const v = sp * (0.6 + r() * 0.8), al = a * (o.wa == null ? 0.55 : o.wa) * (0.45 + r() * 0.55) * 0.62;
    const xs = x0 + mod(r() * span + v * t, span), rx = len * 0.62, ry = th * 1.9 + h * 0.08;
    for (const xx of [xs, xs - span]) {
      if (xx > x1 || xx + len < x0) continue;
      ctx.save(); ctx.translate(xx + len * 0.5, yy + th * 0.5); ctx.scale(rx, ry);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, rgba(col, al)); g.addColorStop(0.3, rgba(col, al * 0.84)); g.addColorStop(0.6, rgba(col, al * 0.4)); g.addColorStop(0.82, rgba(col, al * 0.11)); g.addColorStop(1, rgba(col, 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore();
    }
  }
}

// ---------- KUM TÜLÜ / TANELER / DALGACIK ----------
function sandVeil(ctx, o) {
  // her tül: birbirine yakın 2–3 ince, uçları incelen, hafif dalgalı iplik; rüzgârla akar, kenarlarda söner
  const k = o.k == null ? 1 : o.k; if (k <= 0.001) return;
  const x0 = o.x0 == null ? -200 : o.x0, x1 = o.x1 == null ? 1300 : o.x1, span = x1 - x0, t = o.t || 0;
  const wind = o.wind || -1, n = o.n || 26, h = o.h || 50, col = o.col || '#F7E3C6', a = o.a == null ? 0.5 : o.a;
  const gy = x => (o.prof ? o.prof(clamp(x, -4000, 6000)) : o.y);
  for (let i = 0; i < n; i++) {
    const r1 = hash(i * 1.37 + (o.seed || 1) * 9.1), r2 = hash(i * 2.71 + 3.3), r3 = hash(i * 4.13 + 7.7), r4 = hash(i * 5.9 + 1.1);
    const v = (o.speed || 260) * (0.6 + 0.8 * r1) * wind;
    const x = x0 + mod(r2 * span + v * t, span);
    const len = (70 + 200 * r3) * (o.lenK || 1), th = (1.2 + 1.8 * r4) * (o.thK || 1), lift = h * (0.05 + 0.95 * r1 * r3);
    const edge = Math.min(1, (x - x0) / 160, (x1 - x) / 160);
    const al = a * k * (0.3 + 0.7 * r2) * clamp(edge);
    if (al < 0.01) continue;
    const strands = 2 + (r4 > 0.5 ? 1 : 0);
    for (let sI = 0; sI < strands; sI++) {
      const dy = (sI - 1) * th * 2.6, L2 = len * (1 - 0.22 * sI), ph = r3 * 6.28 + sI * 1.3 + t * 2.2;
      const N = 10; const top = [], bot = [];
      for (let q = 0; q <= N; q++) {
        const u = q / N, xx = x - wind * L2 * u; const base = gy(xx) - lift * (1 - 0.3 * u) + dy;
        const wv = Math.sin(u * 5 + ph) * th * 0.9; const w = th * Math.pow(Math.sin(Math.PI * Math.min(1, u * 1.35 + 0.02)), 0.8) * (1 - 0.6 * u);
        top.push([xx, base + wv - w]); bot.push([xx, base + wv + w * 0.7]);
      }
      ctx.fillStyle = rgba(col, al * (1 - 0.25 * sI));
      ctx.beginPath(); ctx.moveTo(top[0][0], top[0][1]); for (const p of top) ctx.lineTo(p[0], p[1]); for (let q = N; q >= 0; q--) ctx.lineTo(bot[q][0], bot[q][1]); ctx.closePath(); ctx.fill();
    }
  }
}
function grains(ctx, o) {
  const x0 = o.x0 == null ? -100 : o.x0, x1 = o.x1 == null ? 1200 : o.x1, span = x1 - x0, t = o.t || 0;
  const n = o.n || 50, wind = o.wind || -1, col = o.col || '#E9B48A', a = o.a == null ? 0.6 : o.a, sz = o.size || 1;
  ctx.fillStyle = col;
  for (let i = 0; i < n; i++) {
    const r1 = hash(i * 3.17 + (o.seed || 2) * 5.3), r2 = hash(i * 7.31 + 2.2), r3 = hash(i * 1.93 + 9.9);
    const v = (o.speed || 90) * (0.5 + r1) * wind; const x = x0 + mod(r2 * span + v * t, span);
    const base = o.prof ? o.prof(x) : lerp(o.y0, o.y1, r3);
    const hop = (o.hop == null ? 6 : o.hop) * Math.abs(Math.sin(t * (2 + 3 * r3) + r2 * 9));
    const l = (3 + 6 * r1) * sz, al = a * (0.35 + 0.65 * r3) * clamp(Math.min(x - x0, x1 - x) / 60);
    ctx.globalAlpha = al; ctx.beginPath(); ctx.ellipse(x + l / 2, base - hop - sz * 0.2, l / 2, 0.85 * sz, 0, 0, TAU); ctx.fill();
  }
  ctx.globalAlpha = 1;
}
function ripples(ctx, o) {
  const x0 = o.x0 == null ? -200 : o.x0, x1 = o.x1 == null ? 1300 : o.x1, t = o.t || 0;
  ctx.strokeStyle = rgba(o.col, o.a == null ? 0.5 : o.a); ctx.lineWidth = o.lw || 3; ctx.lineCap = 'round';
  for (let i = 0; i < o.n; i++) {
    const y = lerp(o.y0, o.y1, i / Math.max(1, o.n - 1)); const ph = (o.speed || 0.3) * t + i * 1.9;
    const amp = (o.amp || 7) * (0.6 + 0.4 * hash(i * 3.3));
    ctx.beginPath();
    for (let x = x0; x <= x1; x += 12) { const yy = y + Math.sin(x * 0.012 + ph) * amp + Math.sin(x * 0.031 + i * 2.1 - ph * 0.6) * amp * 0.35; if (x === x0) ctx.moveTo(x, yy); else ctx.lineTo(x, yy); }
    ctx.stroke();
  }
}
// Organik dalgacık alanı: perspektif sıralarında, uçları incelen kısa dalgalı hilaller (tam genişlik çizgi değil).
// o: {x0,x1,y0,y1, rows, t, speed(px/sn), col, a, seed, thick, persp(1.4), len, amp, colLit?(ışıklı sırt kenarı)}
function rippleField(ctx, o) {
  const rows = o.rows || 10, t = o.t || 0, x0 = o.x0 == null ? -200 : o.x0, x1 = o.x1 == null ? 1300 : o.x1, span = x1 - x0;
  const persp = o.persp == null ? 1.4 : o.persp, seed = o.seed || 1;
  for (let i = 0; i < rows; i++) {
    const v = rows === 1 ? 0 : i / (rows - 1), y = lerp(o.y0, o.y1, Math.pow(v, persp));
    const sc = 0.45 + 0.75 * v;                      // yakın sıra daha iri
    const th = (o.thick || 4) * sc, amp = (o.amp || 6) * sc, len0 = (o.len || 320) * sc;
    const n = Math.ceil(span / (len0 * 0.85)) + 1;
    for (let j = 0; j < n; j++) {
      const r1 = hash(seed * 13.1 + i * 7.3 + j * 1.9), r2 = hash(seed * 3.7 + i * 2.1 + j * 5.3), r3 = hash(i * 9.7 + j * 3.1 + seed);
      const len = len0 * (0.6 + 0.8 * r1);
      const xs = x0 + mod(j * len0 * 0.85 + r2 * len0 * 0.6 + (o.speed == null ? -6 : o.speed) * sc * t, span + len0) - len0 * 0.5;
      const yb = y + (r3 - 0.5) * 10 * sc;
      const ph = r2 * 6.28 + t * 0.35;
      const pts = 14; const up = [], lo = [];
      for (let k = 0; k <= pts; k++) {
        const u = k / pts, x = xs + u * len; const tap = Math.sin(Math.PI * u);
        const yy = yb + Math.sin(u * Math.PI * (1.2 + r1) + ph) * amp - tap * amp * 0.5;
        up.push([x, yy - th * tap]); lo.push([x, yy + th * 0.35 * tap]);
      }
      ctx.fillStyle = rgba(o.col, (o.a == null ? 0.4 : o.a) * (0.65 + 0.35 * r3));
      ctx.beginPath(); ctx.moveTo(up[0][0], up[0][1]); for (const p of up) ctx.lineTo(p[0], p[1]); for (let k = lo.length - 1; k >= 0; k--) ctx.lineTo(lo[k][0], lo[k][1]); ctx.closePath(); ctx.fill();
      if (o.colLit) { ctx.fillStyle = rgba(o.colLit, (o.aLit || 0.35) * (0.6 + 0.4 * r1)); ctx.beginPath(); ctx.moveTo(up[0][0], up[0][1] - 0.5); for (let k = 0; k <= pts; k++) ctx.lineTo(up[k][0], up[k][1] - th * 0.55 * Math.sin(Math.PI * k / pts) - 0.5); for (let k = pts; k >= 0; k--) ctx.lineTo(up[k][0], up[k][1]); ctx.closePath(); ctx.fill(); }
    }
  }
}
function rock(ctx, o) {
  const L = o.light || 1, w = o.w || 40, h = o.h || 24, r = rnd((o.seed || 1) * 131 + 5);
  const col = hzc(o.col || '#B98E6E', o), sh = hzc(o.colSh || '#7F5A46', o);
  const p = new Path2D(); const k1 = 0.2 + r() * 0.2, k2 = 0.15 + r() * 0.2;
  p.moveTo(o.x - w / 2, o.y); p.bezierCurveTo(o.x - w / 2 - 2, o.y - h * 0.7, o.x - w * k1, o.y - h, o.x + w * 0.05, o.y - h);
  p.bezierCurveTo(o.x + w * (0.3 + k2), o.y - h, o.x + w / 2 + 2, o.y - h * 0.6, o.x + w / 2, o.y); p.closePath();
  ctx.fillStyle = sh; ctx.fill(p);
  ctx.save(); ctx.clip(p); ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(o.x + L * w * 0.16, o.y - h * 0.82, w * 0.5, h * 0.62, 0, 0, TAU); ctx.fill(); ctx.restore();
}

// ---------- HURMA ----------
function frondPath(x0, y0, ang, len, droop, wid, serr, seed, flat) {
  // yay biçimli yaprak şeridi: gövde ucundan açıyla çıkar, uca doğru sarkar. Döner {up, lo} Path2D (üst yarı / alt yarı)
  const dx = Math.cos(ang), dy = Math.sin(ang);
  const cx = x0 + dx * len * 0.55, cy = y0 + dy * len * 0.55 - len * 0.12;
  const ex = x0 + dx * len, ey = y0 + dy * len + droop;
  const N = 18, P = [], NU = [];
  for (let i = 0; i <= N; i++) {
    const v = i / N, a = (1 - v) * (1 - v), b = 2 * v * (1 - v), c = v * v;
    const px = a * x0 + b * cx + c * ex, py = a * y0 + b * cy + c * ey;
    const tx = 2 * (1 - v) * (cx - x0) + 2 * v * (ex - cx), ty = 2 * (1 - v) * (cy - y0) + 2 * v * (ey - cy); const tl = Math.hypot(tx, ty) || 1;
    let nx = ty / tl, ny = -tx / tl; if (ny > 0) { nx = -nx; ny = -ny; } // "yukarı" normal
    P.push([px, py]); NU.push([nx, ny]);
  }
  const W = v => wid * Math.pow(Math.sin(Math.PI * Math.min(1, v * 1.05)), 0.75) * (1 - 0.35 * v) + 0.6;
  const up = new Path2D(), lo = new Path2D();
  up.moveTo(P[0][0], P[0][1]);
  for (let i = 0; i <= N; i++) { const v = i / N; up.lineTo(P[i][0] + NU[i][0] * W(v) * 0.85, P[i][1] + NU[i][1] * W(v) * 0.85); }
  for (let i = N; i >= 0; i--) up.lineTo(P[i][0], P[i][1]);
  up.closePath();
  lo.moveTo(P[0][0], P[0][1]);
  for (let i = 0; i <= N; i++) {
    const v = i / N; const w = W(v) * 1.1;
    if (serr && !flat && i > 1 && i < N) { // yaprakçıklar: alt kenarda testere dişi
      const j = i - 0.5, v2 = j / N, pm = [(P[i - 1][0] + P[i][0]) / 2, (P[i - 1][1] + P[i][1]) / 2], nm = [(NU[i - 1][0] + NU[i][0]) / 2, (NU[i - 1][1] + NU[i][1]) / 2];
      const w2 = W(v2) * 1.1 * (1.45 + 0.25 * hash(seed + i));
      const tlx = (P[i][0] - P[i - 1][0]) * 0.9, tly = (P[i][1] - P[i - 1][1]) * 0.9;
      lo.lineTo(pm[0] - nm[0] * w2 + tlx, pm[1] - nm[1] * w2 + tly);
    }
    lo.lineTo(P[i][0] - NU[i][0] * w, P[i][1] - NU[i][1] * w);
  }
  for (let i = N; i >= 0; i--) lo.lineTo(P[i][0], P[i][1]);
  lo.closePath();
  return { up, lo, tip: [ex, ey] };
}
function palm(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, H = o.h || 280, seed = o.seed || 1, sw = o.sway == null ? 1 : o.sway;
  const flat = !!o.flat;
  const leaf = hzc(o.leaf || (flat ? o.col : '#3E9A5F'), o), leafSh = hzc(o.leafSh || (flat ? o.col : '#2A7048'), o), leafLit = hzc(o.leafLit || (flat ? o.col : '#62B472'), o);
  const trunk = hzc(o.trunk || (flat ? o.col : '#9A7354'), o), trunkSh = hzc(o.trunkSh || (flat ? o.col : '#6B4C38'), o);
  const lean = o.lean == null ? 0.12 : o.lean;
  const wv = wob(t, 3.4, seed * 1.3) * sw;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  const tx = lean * H * 0.55 + wv * 3.5, ty = -H;
  const cx = lean * H * 0.08, cy = -H * 0.5;
  const at = v => { const a = (1 - v) * (1 - v), b = 2 * v * (1 - v), c = v * v; return [b * cx + c * tx, b * cy + c * ty]; };
  const W = v => lerp(o.tw || 11, (o.tw || 11) * 0.62, v);
  // gövde
  const N = 22, Lp = [], Rp = [];
  for (let i = 0; i <= N; i++) {
    const v = i / N, [px, py] = at(v), [qx, qy] = at(Math.min(1, v + 0.01)); const dx = qx - px, dy = qy - py, dl = Math.hypot(dx, dy) || 1; const nx = -dy / dl, ny = dx / dl;
    Lp.push([px - nx * W(v), py - ny * W(v)]); Rp.push([px + nx * W(v), py + ny * W(v)]);
  }
  const trunkP = new Path2D(); trunkP.moveTo(Lp[0][0], Lp[0][1]); for (const p of Lp) trunkP.lineTo(p[0], p[1]); for (let i = N; i >= 0; i--) trunkP.lineTo(Rp[i][0], Rp[i][1]); trunkP.closePath();
  // fronds
  const nF = o.fronds || 11, r = rnd(seed * 977 + 3);
  const F = [];
  for (let i = 0; i < nF; i++) {
    const u = i / (nF - 1);
    const ang = lerp(-Math.PI - 0.35, 0.35, u) + (r() - 0.5) * 0.25;
    const back = i % 2 === 1;
    const len = (o.fl || 150) * (0.78 + r() * 0.35) * (back ? 0.85 : 1);
    const down = Math.abs(Math.cos(ang)); // yana bakan yapraklar daha çok sarkar
    const droop = len * (0.25 + 0.45 * down) + 10;
    const ph = r() * TAU;
    F.push({ ang, len, droop, back, ph, wid: (o.fw || 15) * (0.85 + r() * 0.3) });
  }
  const drawFrond = (f) => {
    const sa = (wob(t, 3.0 + f.ph * 0.2, f.ph) * 0.045 + wv * 0.02) * sw;
    const { up, lo } = frondPath(tx, ty, f.ang + sa, f.len, f.droop + wob(t, 2.6, f.ph + 1) * 4 * sw, f.wid, true, seed * 31 + f.ph * 10, flat);
    const toward = Math.cos(f.ang) * L; // ışığa doğru uzanan yaprak daha açık
    const cu = f.back ? mix(leafSh, leaf, 0.35) : (toward > 0.25 ? leafLit : leaf);
    const cl = f.back ? mix(leafSh, '#000000', 0.08) : leafSh;
    ctx.fillStyle = cl; ctx.fill(lo); ctx.fillStyle = cu; ctx.fill(up);
  };
  for (const f of F) if (f.back) drawFrond(f);
  ctx.fillStyle = trunkSh; ctx.fill(trunkP);
  if (!flat) {
    ctx.save(); ctx.clip(trunkP); ctx.fillStyle = trunk; ctx.beginPath();
    for (let i = 0; i <= N; i++) { const [px, py] = at(i / N); const p = L > 0 ? Rp[i] : Lp[i]; if (i === 0) ctx.moveTo(px + L * 1.5, py); else ctx.lineTo(px + L * 1.5, py); void p; }
    for (let i = N; i >= 0; i--) { const p = L > 0 ? Rp[i] : Lp[i]; ctx.lineTo(p[0] + L * 6, p[1]); }
    ctx.closePath(); ctx.fill();
    // halka izleri (kabuk)
    ctx.strokeStyle = rgba(trunkSh, 0.85); ctx.lineWidth = 2; ctx.lineCap = 'round';
    for (let v = 0.06; v < 0.97; v += 0.055) {
      const [px, py] = at(v), w = W(v);
      ctx.beginPath(); ctx.moveTo(px - w * 0.95, py + 2.5); ctx.quadraticCurveTo(px, py - 2.2, px + w * 0.95, py + 2.5); ctx.stroke();
    }
    ctx.restore();
  }
  // hurma salkımları
  if (o.dates && !flat) {
    const dc = hzc('#C9772F', o), ds = hzc('#8E4F22', o);
    for (const sgn of [-1, 1]) {
      const bx = tx + sgn * 10, by = ty + 12;
      for (let j = 0; j < 9; j++) { const ax = bx + sgn * (j % 3) * 5 - sgn * 3, ay = by + Math.floor(j / 3) * 6 + (j % 3) * 2; ctx.fillStyle = (L * sgn > 0) ? dc : ds; ctx.beginPath(); ctx.ellipse(ax, ay, 3.4, 4.2, 0, 0, TAU); ctx.fill(); }
    }
  }
  for (const f of F) if (!f.back) drawFrond(f);
  // tepe göbeği
  ctx.fillStyle = flat ? leafSh : mix(trunkSh, leafSh, 0.5); ctx.beginPath(); ctx.ellipse(tx, ty + 2, 9, 6, 0, 0, TAU); ctx.fill();
  ctx.restore();
  return { top: [o.x + tx * s, o.y + ty * s] };
}

// ---------- OT / ÇALI ----------
function grass(ctx, o) { require('./zemin').tuft(ctx, o); } // her yaprak iki tonlu, dipte toplanır (zemin.js)
function blob(ctx, x, y, rx, ry, rot, col, lit, L, k = 0.55) {
  const p = new Path2D(); p.ellipse(x, y, rx, ry, rot, 0, TAU);
  ctx.fillStyle = col; ctx.fill(p);
  ctx.save(); ctx.clip(p); ctx.fillStyle = lit; ctx.beginPath(); ctx.ellipse(x + L * rx * k, y - ry * 0.42, rx * 1.02, ry * 0.98, rot, 0, TAU); ctx.fill(); ctx.restore();
}
function shrub(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, seed = o.seed || 1, dry = o.dry || 0, bare = o.bare || 0, sw = o.sway == null ? 1 : o.sway;
  const col = hzc(mix(o.col || '#5B8A4E', '#9C7F55', dry), o), lit = hzc(mix(o.colLit || '#86B067', '#C9AE78', dry), o), twig = hzc(o.twig || '#6E5440', o);
  const r = rnd(seed * 337 + 9);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // dallar
  ctx.strokeStyle = twig; ctx.lineCap = 'round';
  const tips = [];
  const nb = o.branches || 7;
  for (let i = 0; i < nb; i++) {
    const a = lerp(-1.05, 1.05, i / (nb - 1)) + (r() - 0.5) * 0.3 + wob(t, 2.8, i) * 0.03 * sw;
    const len = (o.h || 46) * (0.6 + r() * 0.5) * (1 - 0.25 * dry);
    const ex = Math.sin(a) * len, ey = -Math.cos(a) * len * 0.85;
    ctx.lineWidth = 3.2 - i % 2; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(ex * 0.3, ey * 0.6, ex, ey); ctx.stroke();
    tips.push([ex, ey, a]);
  }
  // yaprak öbekleri
  for (const [i, [ex, ey]] of tips.entries()) {
    const keep = hash(seed * 11 + i * 3.1) >= bare; if (!keep) continue;
    const rr = (o.leafR || 14) * (0.75 + 0.4 * hash(i * 9.1 + seed)) * (1 - 0.35 * dry);
    blob(ctx, ex, ey, rr, rr * 0.78, 0, col, lit, L);
  }
  ctx.restore();
}

// ---------- ÇÖL LALESİ ----------
function petalPath(w, h) { const p = new Path2D(); p.moveTo(0, 0); p.bezierCurveTo(-w, -h * 0.15, -w * 0.9, -h * 0.8, 0, -h); p.bezierCurveTo(w * 0.9, -h * 0.8, w, -h * 0.15, 0, 0); p.closePath(); return p; }
function petal(ctx, o) {
  const s = o.s || 1; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
  const p = petalPath(8, 20); ctx.fillStyle = hzc(o.colSh || '#B8443C', o); ctx.fill(p);
  ctx.save(); ctx.clip(p); ctx.fillStyle = hzc(o.col || '#E2574C', o); ctx.fillRect(0, -24, 12, 26); ctx.restore();
  ctx.restore();
}
function tulip(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, open = clamp(o.open == null ? 1 : o.open), wilt = clamp(o.wilt || 0), sw = o.sway == null ? 1 : o.sway;
  const dull = wilt * 0.6;
  const col = hzc(mix(o.col || '#E2574C', '#9B6656', dull), o), colSh = hzc(mix(o.colSh || '#B23E3A', '#6E4640', dull), o);
  const gold = hzc(mix('#F2A81D', '#A88A5A', dull), o);
  const stem = hzc(mix(o.stem || '#4E8A45', '#8E8452', wilt * 0.8), o), leaf = hzc(mix(o.leaf || '#4E9A57', '#9A8E5A', wilt * 0.7), o), leafSh = hzc(mix(o.leafSh || '#33703F', '#6E6440', wilt * 0.7), o);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // yapraklar (tabanda iki uzun mızrak yaprak)
  for (const sg of [-1, 1]) {
    const a = sg * (0.42 + wilt * 0.35) + wob(t, 3.1, sg) * 0.03 * sw;
    const len = 48 * (1 - wilt * 0.15);
    const tx = Math.sin(a) * len, ty = -Math.cos(a) * len + wilt * 10;
    const p = new Path2D(); p.moveTo(-3 * sg, 0); p.quadraticCurveTo(sg * 13, -len * 0.45, tx, ty); p.quadraticCurveTo(sg * 2, -len * 0.4, 4 * sg, 0); p.closePath();
    ctx.fillStyle = (sg * L > 0) ? leaf : leafSh; ctx.fill(p);
    ctx.save(); ctx.clip(p); ctx.fillStyle = (sg * L > 0) ? leafSh : leaf; ctx.globalAlpha = 0.9; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(sg * 6, -len * 0.45, tx, ty); ctx.lineTo(tx - sg * 40, ty); ctx.lineTo(-sg * 40, 0); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  // sap: solunca boyun bükülür
  const H = o.h || 74;
  const sway = wob(t, 2.7, (o.seed || 1)) * 0.05 * sw;
  const bend = wilt * 1.9;
  const hx = Math.sin(sway + bend * 0.55) * H * 0.55, hy = -H + wilt * 26;
  const c1x = Math.sin(sway) * H * 0.25, c1y = -H * 0.6;
  ctx.strokeStyle = stem; ctx.lineWidth = 3.4; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(c1x, c1y, hx, hy); ctx.stroke();
  // çiçek başı
  const ang = sway * 1.4 + bend; // sapın ucundaki yön
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang);
  const pw = lerp(5.5, 8.5, open), ph = lerp(19, 23, open);
  const spread = lerp(0.12, 0.62, open) + wilt * 0.35;
  const P = petalPath(pw, ph);
  const drawP = (rot, c1, c2, sx = 1) => { ctx.save(); ctx.rotate(rot); ctx.scale(sx, 1); ctx.fillStyle = c1; ctx.fill(P); ctx.save(); ctx.clip(P); ctx.fillStyle = c2; ctx.fillRect(L > 0 ? 0 : -14, -26, 14, 28); ctx.restore(); ctx.restore(); };
  // arka taç yaprak
  drawP(0, colSh, mix(colSh, col, 0.45));
  if (open > 0.25) { ctx.fillStyle = rgba(gold, clamp((open - 0.25) * 2) * (1 - wilt * 0.6)); ctx.beginPath(); ctx.ellipse(0, -5, 5.5 * open, 4 * open, 0, 0, TAU); ctx.fill(); }
  // yan taç yapraklar
  drawP(-spread, colSh, col, 0.95);
  if (!(o.lost > 0.5)) drawP(spread, colSh, col, 0.95);
  // ön taç yaprak
  drawP(0, col, mix(col, '#FFFFFF', 0.12), 0.85 - 0.25 * (1 - open));
  ctx.restore();
  ctx.restore();
  return { head: [o.x + hx * s, o.y + hy * s] };
}

// ---------- YAPRAKLI AĞAÇ ----------
function leaf(ctx, o) {
  const s = o.s || 1; ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
  const p = new Path2D(); p.moveTo(-9, 0); p.quadraticCurveTo(0, -7, 9, 0); p.quadraticCurveTo(0, 7, -9, 0); p.closePath();
  ctx.fillStyle = hzc(o.colSh || '#3E7A45', o); ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = hzc(o.col || '#6DAF5E', o); ctx.fillRect(-10, -8, 20, 8); ctx.restore();
  ctx.restore();
}
function tree(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, g = clamp(o.grow == null ? 1 : o.grow), seed = o.seed || 1, sw = o.sway == null ? 1 : o.sway;
  const dry = o.dry || 0, bare = clamp(o.bare || 0);
  const leafC = hzc(mix(o.leaf || '#3E9A5F', '#B79A4A', dry), o), leafL = hzc(mix(o.leafLit || '#6DBA6A', '#E1C46A', dry), o);
  const trunk = hzc(o.trunk || '#6E4C36', o), trunkL = hzc(o.trunkLit || '#9A6E4E', o);
  const H = lerp(46, 300, ss(g)), TW = lerp(2.6, 17, ss(g)), R = lerp(10, 128, ss(g));
  const wv = wob(t, 3.6, seed) * sw;
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  const top = [wv * 2 * g, -H];
  // gövde (iki ton)
  const tp = new Path2D(); tp.moveTo(-TW, 0); tp.quadraticCurveTo(-TW * 0.55, -H * 0.5, top[0] - TW * 0.45, top[1]); tp.lineTo(top[0] + TW * 0.45, top[1]); tp.quadraticCurveTo(TW * 0.55, -H * 0.5, TW, 0);
  tp.quadraticCurveTo(0, 3, -TW, 0); tp.closePath();
  ctx.fillStyle = trunk; ctx.fill(tp);
  ctx.save(); ctx.clip(tp); ctx.fillStyle = trunkL; ctx.beginPath(); ctx.moveTo(L * TW * 0.1, 4); ctx.quadraticCurveTo(L * TW * 0.05, -H * 0.5, top[0] + L * TW * 0.05, top[1] - 4); ctx.lineTo(top[0] + L * 80, top[1] - 4); ctx.lineTo(L * 80, 4); ctx.closePath(); ctx.fill(); ctx.restore();
  // dallar
  if (g > 0.3) {
    ctx.strokeStyle = trunk; ctx.lineCap = 'round';
    const br = [[-0.75, 0.62, 0.42], [0.8, 0.55, 0.38], [-0.3, 0.8, 0.3], [0.35, 0.78, 0.32]];
    for (const [a, hv, lk] of br) {
      const bx = top[0] * hv, by = -H * hv, l = H * lk * clamp((g - 0.3) * 2);
      ctx.lineWidth = TW * 0.42; ctx.beginPath(); ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx + Math.sin(a) * l * 0.5, by - l * 0.6, bx + Math.sin(a) * l, by - Math.cos(a) * l * 0.9); ctx.stroke();
    }
  }
  // fidan yaprakları (küçükken)
  if (g < 0.42) {
    const k = 1 - clamp((g - 0.22) / 0.2);
    const pairs = 3;
    for (let i = 0; i < pairs; i++) {
      const v = 0.45 + i * 0.22, y = -H * v, x = top[0] * v;
      for (const sg of [-1, 1]) {
        const a = sg * (0.9 - i * 0.18) + wob(t, 2.4, i + sg) * 0.08 * sw;
        leaf(ctx, { x: x + sg * Math.cos(a) * 9, y: y - Math.abs(Math.sin(a)) * 5, s: 1.1 * k * (0.8 + i * 0.12), rot: -sg * 0.5 + (sg < 0 ? Math.PI : 0) + a * 0.3, col: leafL, colSh: leafC });
      }
    }
  }
  // taç öbekleri
  const ca = clamp((g - 0.22) / 0.2) * (1 - bare);
  if (ca > 0.001) {
    const r = rnd(seed * 4211 + 77);
    const cl = [];
    const nC = o.clumps || 9;
    for (let i = 0; i < nC; i++) {
      const a = (i / nC) * TAU + r() * 0.5, d = (i === 0 ? 0 : 0.45 + r() * 0.45);
      cl.push({ x: Math.cos(a) * R * d * 0.95, y: -H - R * 0.25 + Math.sin(a) * R * d * 0.55 - R * 0.1, r: R * (0.38 + r() * 0.2) * (i === 0 ? 1.25 : 1), ph: r() * TAU });
    }
    cl.sort((p, q) => (p.y - q.y));
    const sc = lerp(0.55, 1, ss(ca));
    for (const c of cl) {
      const ox = wob(t, 3.2, c.ph) * R * 0.025 * sw + wv * 3, oy = wob(t, 2.7, c.ph + 2) * R * 0.012 * sw;
      const cx = top[0] + c.x * sc + ox, cy = -H + (c.y + H) * sc + oy;
      ctx.globalAlpha = clamp(ca * 1.4);
      blob(ctx, cx, cy, c.r * sc, c.r * sc * 0.92, 0, leafC, leafL, L, 0.38);
    }
    ctx.globalAlpha = 1;
    // meyveler
    const fr = o.fruits;
    if (fr) {
      const ks = Array.isArray(fr) ? fr : [clamp(fr * 3), clamp(fr * 3 - 1), clamp(fr * 3 - 2)];
      const fc = hzc(o.fruitCol || '#E0662F', o), fs = hzc(o.fruitSh || '#A8442A', o);
      const rr = rnd(seed * 99 + 5);
      for (let i = 0; i < 12; i++) {
        const grp = i % 3; const k = ks[grp]; const a = rr() * TAU, d = Math.sqrt(rr()) * 0.85; const fx = top[0] + Math.cos(a) * R * d * 0.95 * sc, fy = -H - R * 0.2 + Math.sin(a) * R * d * 0.5 * sc;
        if (k <= 0) continue;
        const e = C.easeBack(k), fr2 = 6.5 * e * lerp(0.6, 1, g);
        ctx.fillStyle = fs; ctx.beginPath(); ctx.arc(fx, fy, fr2, 0, TAU); ctx.fill();
        ctx.fillStyle = fc; ctx.beginPath(); ctx.arc(fx + L * fr2 * 0.22, fy - fr2 * 0.2, fr2 * 0.78, 0, TAU); ctx.fill();
      }
    }
  }
  ctx.restore();
  return { top: [o.x + top[0] * s, o.y + top[1] * s], R: R * s };
}

// ---------- ÇADIR ----------
function tent(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1;
  const col = hzc(o.col || '#5A4639', o), sh = hzc(o.colSh || '#3E3029', o), lit = hzc(o.colLit || '#7A604C', o), inside = hzc(o.inside || '#231B17', o);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  const fl = wob(t, 3.3, 1) * 2.2;
  // ip ve kazıklar
  ctx.strokeStyle = rgba(sh, 0.9); ctx.lineWidth = 1.4;
  for (const [ax, ay, bx] of [[-92, -62, -150], [92, -62, 150], [-20, -96, -60], [20, -96, 60]]) { ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, 0); ctx.stroke(); }
  // gövde
  const roof = new Path2D();
  roof.moveTo(-118, 0); roof.lineTo(-108, -48); roof.quadraticCurveTo(-60, -60, -24, -94); roof.quadraticCurveTo(0, -84, 24, -94); roof.quadraticCurveTo(60, -60, 108, -48); roof.lineTo(118, 0); roof.closePath();
  ctx.fillStyle = col; ctx.fill(roof);
  ctx.save(); ctx.clip(roof);
  ctx.fillStyle = L > 0 ? lit : sh; ctx.beginPath(); ctx.moveTo(0, -100); ctx.lineTo(24, -94); ctx.quadraticCurveTo(60, -60, 108, -48); ctx.lineTo(130, 10); ctx.lineTo(8, 10); ctx.closePath(); ctx.fill();
  ctx.fillStyle = L > 0 ? sh : lit; ctx.beginPath(); ctx.moveTo(0, -100); ctx.lineTo(-24, -94); ctx.quadraticCurveTo(-60, -60, -108, -48); ctx.lineTo(-130, 10); ctx.lineTo(-8, 10); ctx.closePath(); ctx.globalAlpha = 0.55; ctx.fill(); ctx.globalAlpha = 1;
  // dokuma şeritleri
  ctx.fillStyle = rgba(hzc('#C9A27A', o), 0.55); ctx.fillRect(-130, -40, 260, 3.5); ctx.fillRect(-130, -30, 260, 2);
  ctx.restore();
  // giriş (koyu) + kalkık kanat
  ctx.fillStyle = inside; ctx.beginPath(); ctx.moveTo(-26, 0); ctx.lineTo(-20, -56); ctx.quadraticCurveTo(0, -64, 20, -56); ctx.lineTo(26, 0); ctx.closePath(); ctx.fill();
  ctx.fillStyle = L > 0 ? lit : col; ctx.beginPath(); ctx.moveTo(20, -56); ctx.quadraticCurveTo(34 + fl, -40, 40 + fl, -14); ctx.lineTo(28, -18); ctx.quadraticCurveTo(26, -38, 20, -56); ctx.closePath(); ctx.fill();
  // direk uçları
  ctx.fillStyle = sh; ctx.fillRect(-25.5, -100, 3, 8); ctx.fillRect(22.5, -100, 3, 8);
  ctx.restore();
}

// ---------- ATEŞ ----------
function flamePath(w, h, sway) { const p = new Path2D(); p.moveTo(-w, 0); p.bezierCurveTo(-w * 1.05, -h * 0.45, -w * 0.2 + sway * 0.4, -h * 0.62, sway, -h); p.bezierCurveTo(w * 0.35 + sway * 0.4, -h * 0.6, w * 1.05, -h * 0.42, w, 0); p.quadraticCurveTo(0, w * 0.5, -w, 0); p.closePath(); return p; }
function fire(ctx, o) {
  const s = o.s || 1, t = o.t || 0, L = o.light || 1, k = clamp(o.k == null ? 1 : o.k);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // zemin ışığı (sakin, yavaş nabız; yanıp sönme yok) — eliptik yumuşak degrade, sert kenar yok
  if (o.glow !== false) {
    const gk = (0.25 + 0.75 * k) * (1 + 0.06 * C.fbm(t * 1.3, 3)), R = 160 * gk;
    ctx.save(); ctx.translate(0, -6); ctx.scale(1, 0.45);
    const g = ctx.createRadialGradient(0, 0, 4, 0, 0, R);
    g.addColorStop(0, rgba('#FFB866', 0.42 * gk)); g.addColorStop(0.4, rgba('#FF9A4A', 0.14 * gk)); g.addColorStop(1, rgba('#FF8A3A', 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, R, 0, TAU); ctx.fill(); ctx.restore();
    // havada sıcak hale (alevin çevresi)
    const hg = ctx.createRadialGradient(0, -34 * k, 2, 0, -34 * k, 90 * gk);
    hg.addColorStop(0, rgba('#FFC27A', 0.22 * gk)); hg.addColorStop(1, rgba('#FFA050', 0));
    ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(0, -34 * k, 90 * gk, 0, TAU); ctx.fill();
  }
  // taş halka (arka)
  for (let i = 0; i < 7; i++) { const a = Math.PI + (i / 6) * Math.PI; const x = Math.cos(a) * 30, y = Math.sin(a) * 6 - 2; rock(ctx, { x, y: y + 2, w: 15, h: 10, light: L, col: o.stone || '#8F7A6A', colSh: o.stoneSh || '#5E4E45', seed: i + 3 }); }
  // odunlar
  const logC = '#4A3428', logL = '#6E4E3A';
  ctx.save(); ctx.rotate(-0.22); ctx.fillStyle = logC; ctx.beginPath(); ctx.roundRect(-28, -9, 56, 9, 4.5); ctx.fill(); ctx.fillStyle = logL; ctx.fillRect(-26, -9, 52, 3); ctx.restore();
  ctx.save(); ctx.rotate(0.25); ctx.fillStyle = logC; ctx.beginPath(); ctx.roundRect(-28, -9, 56, 9, 4.5); ctx.fill(); ctx.fillStyle = logL; ctx.fillRect(-26, -9, 52, 3); ctx.restore();
  // korlar
  ctx.fillStyle = rgba('#FF7A2E', 0.55 + 0.25 * C.vnoise(t * 2.2, 5)); ctx.beginPath(); ctx.ellipse(0, -6, 16, 4, 0, 0, TAU); ctx.fill();
  // alevler (3 katman, düzgün gürültüyle titrer)
  if (k > 0.02) {
    const n1 = C.fbm(t * 2.1, 11) - 0.5, n2 = C.fbm(t * 2.7 + 9, 12) - 0.5, n3 = C.fbm(t * 3.3 + 4, 13) - 0.5;
    const H = 62 * k;
    const lay = [[16, H * (1 + n1 * 0.25), n2 * 14, '#E8692C'], [11, H * 0.74 * (1 + n2 * 0.3), n3 * 11, '#F6A43A'], [6.5, H * 0.46 * (1 + n3 * 0.3), n1 * 7, '#FFE3A3']];
    for (const [w, h, swy, c] of lay) { ctx.fillStyle = c; ctx.fill(flamePath(w * (0.6 + 0.4 * k), h, swy)); }
    // yan küçük dil
    ctx.fillStyle = '#E8692C'; ctx.save(); ctx.translate(-10, -2); ctx.fill(flamePath(6 * k, H * 0.42 * (1 + n3 * 0.4), n1 * 8)); ctx.restore();
    ctx.save(); ctx.translate(11, -1); ctx.fill(flamePath(5 * k, H * 0.34 * (1 + n2 * 0.4), n3 * 6)); ctx.restore();
  }
  // kıvılcımlar
  if (o.sparks !== false && k > 0.1) {
    for (let i = 0; i < 7; i++) {
      const P = 1.4 + hash(i * 3.1) * 1.2, u = mod(t / P + hash(i * 7.7), 1);
      const x = Math.sin(u * 5 + i * 2) * 10 * u + (hash(i) - 0.5) * 16, y = -20 - u * 120 * (0.6 + 0.4 * hash(i * 5.5)) * k;
      ctx.fillStyle = rgba('#FFC46A', (1 - u) * 0.85 * k); ctx.beginPath(); ctx.arc(x, y, 1.8 * (1 - u * 0.5), 0, TAU); ctx.fill();
    }
  }
  // duman: yumuşak kenarlı, yükseldikçe genişleyip sönen ve rüzgârla yana kayan ince sütun
  if (o.smoke !== false) {
    const sc = o.smokeCol || '#B8B4BC', A = o.smokeA || 0.16;
    for (let i = 0; i < 7; i++) {
      const P = 4.2, u = mod(t / P + i / 7, 1);
      const x = Math.sin(u * 3.2 + i * 0.7) * 6 * (1 + u) + u * u * 70 * (o.wind == null ? 0.6 : o.wind), y = -46 * (0.4 + 0.6 * k) - u * 210;
      const r = 10 + u * 34, a = A * Math.sin(Math.PI * Math.min(1, u * 1.15)) * (1 - u * 0.4);
      const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, rgba(sc, a)); g.addColorStop(0.6, rgba(sc, a * 0.45)); g.addColorStop(1, rgba(sc, 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
    }
  }
  // taş halka (ön)
  for (let i = 0; i < 5; i++) { const a = (i / 4) * Math.PI; const x = Math.cos(a) * 34, y = Math.sin(a) * 7 + 2; rock(ctx, { x, y: y + 4, w: 17, h: 11, light: L, col: o.stone || '#8F7A6A', colSh: o.stoneSh || '#5E4E45', seed: i + 11 }); }
  ctx.restore();
}

// ---------- KERPİÇ DUVAR ----------
function wall(ctx, o) {
  const L = o.light || 1, x = o.x, y = o.y, w = o.w, h = o.h, seed = o.seed || 1, crack = clamp(o.crack || 0), broken = clamp(o.broken || 0);
  const col = hzc(o.col || '#D9A77A', o), sh = hzc(o.colSh || '#A9744F', o), cap = hzc(o.cap || mix(o.col || '#D9A77A', '#FFF4E0', 0.28), o);
  const r = rnd(seed * 71 + 3), th = o.depth || 14;
  // üst kenar: kerpiç yuvarlak, hafif dalgalı; kırıkta sağ bölüm V biçimli iner
  const topY = (xx) => { let yy = y - h + Math.sin(xx * 0.05 + seed) * 1.5 + Math.sin(xx * 0.013 + seed * 2) * 2.5; if (broken > 0) { const bx = x + w * 0.62, bw = w * 0.34; const d = Math.max(0, 1 - Math.abs(xx - bx) / bw); yy += broken * h * 0.62 * Math.pow(d, 0.7) * (0.85 + 0.15 * Math.sin(xx * 0.3)); } return yy; };
  const face = new Path2D(); face.moveTo(x, y); for (let xx = x; xx <= x + w; xx += 4) face.lineTo(xx, topY(xx)); face.lineTo(x + w, y); face.closePath();
  // yan yüz (kalınlık): ışığa bakan uçta
  const ex = L > 0 ? x + w : x;
  ctx.fillStyle = L > 0 ? cap : sh; ctx.beginPath(); ctx.moveTo(ex, y); ctx.lineTo(ex, topY(ex)); ctx.lineTo(ex + L * th * 0.7, topY(ex) - th * 0.35); ctx.lineTo(ex + L * th * 0.7, y - th * 0.35); ctx.closePath(); ctx.fill();
  ctx.fillStyle = col; ctx.fill(face);
  ctx.save(); ctx.clip(face);
  // tuğla izleri
  ctx.strokeStyle = rgba(sh, 0.32); ctx.lineWidth = 1.5;
  const bh = o.brickH || 18, bw = o.brickW || 42;
  for (let yy = y - bh, row = 0; yy > y - h - bh; yy -= bh, row++) {
    ctx.beginPath(); ctx.moveTo(x, yy); ctx.lineTo(x + w, yy); ctx.stroke();
    for (let xx = x + (row % 2) * bw / 2 + r() * 6; xx < x + w; xx += bw) { if (r() < 0.55) { ctx.beginPath(); ctx.moveTo(xx, yy); ctx.lineTo(xx, yy + bh); ctx.stroke(); } }
  }
  // üst sıvalı başlık şeridi + dipte koyu toprak bandı
  ctx.fillStyle = cap; ctx.beginPath(); for (let xx = x; xx <= x + w; xx += 4) ctx.lineTo(xx, topY(xx) - 1); for (let xx = x + w; xx >= x; xx -= 4) ctx.lineTo(xx, topY(xx) + 7); ctx.closePath(); ctx.fill();
  ctx.fillStyle = rgba(sh, 0.55); ctx.fillRect(x - 5, y - 16, w + 10, 16);
  // çatlak
  if (crack > 0) {
    const cx0 = x + w * 0.58; const pts = [[cx0, topY(cx0)]]; let cx = cx0, cy = topY(cx0);
    const rr = rnd(seed * 5 + 1); const segs = 9;
    for (let i = 0; i < segs; i++) { cx += (rr() - 0.45) * 26; cy += h / segs * (0.8 + rr() * 0.4); pts.push([cx, cy]); }
    const nUse = crack * segs; ctx.strokeStyle = hzc('#5A3828', o); ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i <= Math.ceil(nUse); i++) { const f = Math.min(1, nUse - (i - 1)); const [ax, ay] = pts[i - 1], [bx2, by2] = pts[i]; ctx.lineTo(ax + (bx2 - ax) * f, ay + (by2 - ay) * f); }
    ctx.stroke();
  }
  ctx.restore();
  // kırıkta dibe yığılan kerpiç parçaları
  if (broken > 0) {
    const rr = rnd(seed * 13 + 7);
    for (let i = 0; i < 9; i++) { const bx = x + w * (0.45 + rr() * 0.4), bs = 10 + rr() * 16; const k = clamp(broken * 1.4 - i * 0.05); if (k <= 0) continue; rock(ctx, { x: bx, y: y + 2, w: bs * 1.5 * k, h: bs * k, light: L, col, colSh: sh, seed: i + seed }); }
  }
}

// ---------- SİVRİ KEMER ----------
function archPath(cx, by, w, h, p) {
  p = p || new Path2D();
  const R = w * 0.82, d = R - w / 2, apex = Math.sqrt(R * R - d * d), sy = by - Math.max(0, h - apex);
  const th = Math.atan2(apex, d);
  p.moveTo(cx - w / 2, by); p.lineTo(cx - w / 2, sy);
  p.arc(cx + d, sy, R, Math.PI, Math.PI + th, false);
  p.arc(cx - d, sy, R, -th, 0, false);
  p.lineTo(cx + w / 2, by); p.closePath();
  return p;
}
function arch(ctx, o) {
  const L = o.light || 1, dep = o.depth == null ? 12 : o.depth;
  const col = hzc(o.col || '#D9A77A', o), lit = hzc(o.colLit || mix(o.col || '#D9A77A', '#FFF4E0', 0.3), o), inner = hzc(o.inner || '#2C2230', o);
  if (o.frame !== false) { ctx.fillStyle = hzc(o.frameCol || mix(o.col || '#D9A77A', '#FFF4E0', 0.22), o); ctx.fill(archPath(o.x, o.y + 4, o.w + 16, o.h + 12)); }
  const open = archPath(o.x, o.y, o.w, o.h);
  ctx.save(); ctx.clip(open);
  ctx.fillStyle = lit; ctx.fill(open);                         // ışığa bakan iç yan yüz (pervaz kalınlığı)
  ctx.fillStyle = inner; ctx.fill(archPath(o.x + L * dep, o.y, o.w, o.h + dep * 0.4));
  ctx.restore();
  void col;
}
// Ekranı kaplayan duvar + içi boş sivri kemerli pencere (S05 gibi: sahne pencerenin arkasında görünür).
function archWindow(ctx, o) {
  const L = o.light || 1, dep = o.depth == null ? 34 : o.depth;
  const col = hzc(o.col || '#C98F63', o), sh = hzc(o.colSh || '#8E5A3E', o), lit = hzc(o.colLit || '#E3AE80', o);
  const x0 = o.x0 == null ? -2000 : o.x0, y0 = o.y0 == null ? -2000 : o.y0, x1 = o.x1 == null ? 3000 : o.x1, y1 = o.y1 == null ? 4000 : o.y1;
  const open = archPath(o.x, o.y, o.w, o.h);
  // iç kalınlık: açıklığın ışığa karşı kenarında açık, öbüründe koyu şerit
  const inner = archPath(o.x - L * dep * 0.5, o.y + dep * 0.25, o.w - dep * 0.2, o.h - dep * 0.2);
  const wallP = new Path2D(); wallP.rect(x0, y0, x1 - x0, y1 - y0); archPath(o.x, o.y, o.w, o.h, wallP);
  ctx.save(); ctx.clip(open);
  ctx.fillStyle = L > 0 ? sh : lit; ctx.beginPath(); ctx.rect(x0, y0, x1 - x0, y1 - y0); archPath(o.x - L * dep * 0.5, o.y + 2, o.w - dep * 0.18, o.h - dep * 0.12, ctx); ctx.fill('evenodd');
  ctx.restore();
  void inner;
  ctx.fillStyle = col; ctx.fill(wallP, 'evenodd');
  // pervaz: açıklığı çevreleyen ince açık şerit + eşik
  ctx.save(); ctx.strokeStyle = lit; ctx.lineWidth = o.lip || 10; ctx.stroke(archPath(o.x, o.y, o.w + (o.lip || 10), o.h + (o.lip || 10) * 0.6)); ctx.restore();
  ctx.fillStyle = lit; ctx.fillRect(o.x - o.w / 2 - 22, o.y, o.w + 44, 14); ctx.fillStyle = sh; ctx.fillRect(o.x - o.w / 2 - 22, o.y + 14, o.w + 44, 10);
}

// ---------- KUBBE / KERVANSARAY ----------
function dome(ctx, o) {
  const L = o.light || 1, r = o.r, h = o.h || r * 1.05, n = o.n || 10, x = o.x, y = o.y;
  const col = hzc(o.col || '#E7D3B4', o), sh = hzc(o.colSh || '#B79A7E', o), rib = o.rib === false ? null : hzc(o.rib || mix(o.col || '#E7D3B4', '#FFFFFF', 0.35), o);
  const p = new Path2D(); p.moveTo(x - r, y); p.bezierCurveTo(x - r, y - h * 0.62, x - r * 0.55, y - h, x, y - h); p.bezierCurveTo(x + r * 0.55, y - h, x + r, y - h * 0.62, x + r, y); p.closePath();
  ctx.save(); ctx.clip(p);
  // dilimler: ışık yönüne göre beş kademe düz ton
  for (let i = 0; i < n; i++) {
    const a0 = -Math.PI / 2 + Math.PI * i / n, a1 = -Math.PI / 2 + Math.PI * (i + 1) / n; const am = (a0 + a1) / 2;
    const lv = clamp(0.5 + 0.5 * Math.sin(am) * L); const q = Math.round(lv * 4) / 4;
    ctx.fillStyle = mix(sh, col, q);
    ctx.beginPath(); ctx.moveTo(x + Math.sin(a0) * r * 1.02, y + 2);
    for (let v = 0; v <= 1.001; v += 0.1) { const yy = y - h * v; const rr = r * Math.sqrt(Math.max(0, 1 - v * v)) * 1.02; ctx.lineTo(x + Math.sin(a0) * rr, yy); }
    for (let v = 1; v >= -0.001; v -= 0.1) { const yy = y - h * v; const rr = r * Math.sqrt(Math.max(0, 1 - v * v)) * 1.02; ctx.lineTo(x + Math.sin(a1) * rr, yy); }
    ctx.closePath(); ctx.fill();
  }
  if (rib) {
    ctx.strokeStyle = rgba(rib, 0.55); ctx.lineWidth = Math.max(1, r * 0.018);
    for (let i = 1; i < n; i++) { const a = -Math.PI / 2 + Math.PI * i / n; ctx.beginPath(); for (let v = 0; v <= 1.001; v += 0.05) { const rr = r * Math.sqrt(Math.max(0, 1 - v * v)); const xx = x + Math.sin(a) * rr, yy = y - h * v; if (v === 0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy); } ctx.stroke(); }
  }
  ctx.restore();
  // sade tepe (alem yok, hilal yok): küçük sivri tepe
  ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(x - r * 0.07, y - h + 1); ctx.quadraticCurveTo(x, y - h - r * 0.22, x + r * 0.07, y - h + 1); ctx.closePath(); ctx.fill();
}
function caravanserai(ctx, o) {
  const s = o.s || 1, L = o.light || 1;
  const wallC = hzc(o.wall || '#E3C49C', o), wallS = hzc(o.wallSh || '#B88F6A', o), domeC = o.dome || '#E9D5B8', domeS = o.domeSh || '#B39477', door = hzc(o.door || '#3A2A2C', o);
  ctx.save(); ctx.translate(o.x, o.y); ctx.scale(s, s);
  // kasnak + kubbe (arkada)
  const dx = L > 0 ? -1 : 1; void dx;
  ctx.fillStyle = wallS; ctx.fillRect(-58, -152, 116, 30);
  ctx.fillStyle = wallC; ctx.fillRect(L > 0 ? -10 : -58, -152, 68, 30);
  for (let i = -3; i <= 3; i++) { ctx.fillStyle = door; ctx.fill(archPath(i * 15, -128, 5, 15)); }
  dome(ctx, { x: 0, y: -151, r: 64, h: 72, n: 10, light: L, col: domeC, colSh: domeS, haze: o.haze });
  // ana kütle
  ctx.fillStyle = wallC; ctx.fillRect(-130, -122, 260, 122);
  ctx.fillStyle = wallS; ctx.fillRect(L > 0 ? -130 : 70, -122, 60, 122);
  // korniş ve dip
  ctx.fillStyle = mix(wallC, '#FFFFFF', 0.25); ctx.fillRect(-134, -126, 268, 7);
  ctx.fillStyle = rgba(wallS, 0.6); ctx.fillRect(-130, -14, 260, 14);
  // taç kapı (eyvan)
  ctx.fillStyle = mix(wallC, '#FFFFFF', 0.12); ctx.fillRect(-42, -150, 84, 150);
  ctx.fillStyle = wallS; ctx.fillRect(L > 0 ? -42 : 30, -150, 12, 150);
  ctx.fillStyle = mix(wallC, '#FFFFFF', 0.3); ctx.fillRect(-46, -156, 92, 7);
  ctx.fillStyle = mix(door, wallS, 0.25); ctx.fill(archPath(0, 0, 56, 118));
  ctx.fillStyle = door; ctx.fill(archPath(L > 0 ? -4 : 4, 0, 44, 104));
  // küçük kemerli pencereler
  for (const px of [-95, -66, 66, 95]) { ctx.fillStyle = door; ctx.fill(archPath(px, -52, 13, 32)); }
  ctx.restore();
}

// ---------- DURGUN SU ----------
function pool(ctx, o) {
  const t = o.t || 0, L = o.light || 1, x = o.x, y = o.y, w = o.w, h = o.h;
  const water = hzc(o.water || '#7FA7C4', o), deep = hzc(o.waterDeep || '#5C82A6', o), rim = hzc(o.rim || '#D9B48C', o), rimSh = hzc(o.rimSh || '#A57F5E', o);
  // taş kenar
  if (o.rimW !== 0) {
    const rw = o.rimW || 14;
    ctx.fillStyle = rimSh; ctx.beginPath(); ctx.ellipse(x, y + rw * 0.35, w + rw, h + rw * 0.8, 0, 0, TAU); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.ellipse(x, y + rw * 0.35, w + rw, h + rw * 0.8, 0, 0, TAU); ctx.clip();
    ctx.fillStyle = rim; ctx.beginPath(); ctx.ellipse(x + L * rw * 0.6, y - rw * 0.2, w + rw, h + rw * 0.6, 0, 0, TAU); ctx.fill(); ctx.restore();
  }
  const wp = new Path2D(); wp.ellipse(x, y, w, h, 0, 0, TAU);
  const g = ctx.createLinearGradient(0, y - h, 0, y + h); g.addColorStop(0, deep); g.addColorStop(1, water);
  ctx.fillStyle = g; ctx.fill(wp);
  ctx.save(); ctx.clip(wp);
  if (o.reflect) { ctx.save(); o.reflect(ctx, o); ctx.restore(); }
  // ışıltı: yatay kısa çizgiler, yavaş yanıp sönmeden (sinüs alfa), hafif kayar
  const ns = o.shimmer == null ? 16 : o.shimmer;
  for (let i = 0; i < ns; i++) {
    const r1 = hash(i * 3.3 + 1), r2 = hash(i * 5.1 + 2), r3 = hash(i * 7.9 + 3);
    const sx = x + (r1 - 0.5) * w * 1.6 + Math.sin(t * 0.4 + i) * 6 + L * w * 0.15, sy = y + (r2 - 0.5) * h * 1.5;
    const a = 0.5 * Math.max(0, Math.sin(t * (0.9 + r3) + i * 2.3)) * (o.shimmerA == null ? 1 : o.shimmerA);
    if (a < 0.02) continue;
    ctx.fillStyle = rgba(o.shimmerCol || '#FFF7E4', a); ctx.beginPath(); ctx.ellipse(sx, sy, 6 + 16 * r3, 1.6, 0, 0, TAU); ctx.fill();
  }
  // halka dalgaları
  for (const R of (o.rings || [])) {
    const age = t - R.t0, dur = R.dur || 1.6; if (age < 0 || age > dur) continue;
    for (let j = 0; j < 3; j++) {
      const a2 = age - j * 0.22; if (a2 <= 0) continue; const u = a2 / dur;
      const rr = (R.r || 90) * C.easeOut(u) + 4;
      ctx.strokeStyle = rgba(o.ringCol || '#EAF2F6', 0.55 * (1 - u) * (1 - j * 0.25)); ctx.lineWidth = 2.2 * (1 - u * 0.5);
      ctx.beginPath(); ctx.ellipse(R.x, R.y, rr, rr * (h / w) * 0.9, 0, 0, TAU); ctx.stroke();
    }
  }
  ctx.restore();
  return wp;
}

// ---------- CANLILAR ----------
function flock(ctx, o) {
  const n = o.n || 5, s = o.s || 10, t = o.t || 0, sp = o.spread || 60, r = rnd((o.seed || 1) * 53 + 1);
  for (let i = 0; i < n; i++) {
    const dx = (i === 0 ? 0 : (r() - 0.3) * sp * 1.4), dy = (r() - 0.5) * sp * 0.5;
    const bx = o.x + dx + Math.sin(t * 0.7 + i * 1.3) * 4, by = o.y + dy + Math.sin(t * 1.1 + i * 2.1) * 3;
    C.bird(ctx, bx, by, s * (0.8 + r() * 0.35), t * (o.flap || 1) + i * 0.37, hzc(o.col || '#5E5866', o), i * 1.9);
  }
}
function butterfly(ctx, o) {
  const s = o.s || 1, t = o.t || 0, rest = clamp(o.rest || 0);
  const col = hzc(o.col || '#F2B33D', o), sh = hzc(o.colSh || '#C77E22', o), body = hzc(o.body || '#3A2C26', o);
  const f = rest > 0.5 ? 0.35 + 0.15 * Math.sin(t * 2.2) : Math.abs(Math.cos(t * TAU * (o.flap || 6) * 0.5));
  ctx.save(); ctx.translate(o.x, o.y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
  const wing = (sg) => {
    ctx.save(); ctx.scale(sg * (0.15 + 0.85 * f), 1);
    ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(6, -14, 18, -16, 17, -5); ctx.bezierCurveTo(16, 0, 7, 1, 0, 0); ctx.fill();
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(5, -11, 14, -13, 14, -5); ctx.bezierCurveTo(12, -1, 6, 0, 0, 0); ctx.fill();
    ctx.fillStyle = sh; ctx.beginPath(); ctx.moveTo(0, 1); ctx.bezierCurveTo(9, 1, 13, 8, 8, 11); ctx.bezierCurveTo(4, 12, 1, 6, 0, 1); ctx.fill();
    ctx.restore();
  };
  wing(-1); wing(1);
  ctx.fillStyle = body; ctx.beginPath(); ctx.ellipse(0, 1, 1.6, 6.5, 0, 0, TAU); ctx.fill();
  ctx.strokeStyle = body; ctx.lineWidth = 0.8; ctx.beginPath(); ctx.moveTo(-0.5, -5); ctx.quadraticCurveTo(-2, -9, -3.5, -10); ctx.moveTo(0.5, -5); ctx.quadraticCurveTo(2, -9, 3.5, -10); ctx.stroke();
  ctx.restore();
}
function firefly(ctx, o) {
  const k = clamp(o.k == null ? 1 : o.k); if (k <= 0.002) return;
  const r = o.r || 5, col = o.col || '#FFE9A6';
  const g = ctx.createRadialGradient(o.x, o.y, 0, o.x, o.y, r * 5);
  g.addColorStop(0, rgba(col, 0.75 * k)); g.addColorStop(0.25, rgba(col, 0.28 * k)); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(o.x, o.y, r * 5, 0, TAU); ctx.fill();
  ctx.fillStyle = rgba('#FFFBEA', 0.95 * k); ctx.beginPath(); ctx.arc(o.x, o.y, r * 0.45, 0, TAU); ctx.fill();
}

module.exports = { TOD, layerCol, skyLayer, ridge, dunes, duneProfile, fog, sandVeil, grains, ripples, rippleField, rock, palm, grass, shrub, blob, tulip, petal, tree, leaf, tent, fire, wall, archPath, arch, archWindow, dome, caravanserai, pool, flock, butterfly, firefly, wob, hzc };
