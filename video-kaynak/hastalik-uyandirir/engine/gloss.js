// Kelime anlamları: eski kelimenin ilk harfi okunduğu anda, günümüz Türkçesindeki karşılığı zarif bir alt yazı olarak çıkar.
// Kutu yok, kelimenin kendisi yazılmaz; yalnız anlam. Ard arda gelen anlamlar üst üste dizilmez: yenisi çıkarken önceki kaybolur.
'use strict';
const { GlobalFonts } = require('@napi-rs/canvas');
const path = require('path');
const C = require('./core');
const { E, clamp, seg, lerp } = C;

const FONT_DIR = path.join(__dirname, '..', 'assets', 'fonts');
let _fonts = false;
function loadFonts() {
  if (_fonts) return;
  const reg = (f, fam) => GlobalFonts.registerFromPath(path.join(FONT_DIR, f), fam);
  reg('EBGaramond-500Italic.ttf', 'Garamond Italic');
  reg('EBGaramond-600Italic.ttf', 'Garamond Italic SemiBold');
  reg('EBGaramond-500.ttf', 'Garamond');
  reg('EBGaramond-600.ttf', 'Garamond SemiBold');
  reg('EBGaramond-700.ttf', 'Garamond Bold');
  reg('CormorantGaramond-600Italic.ttf', 'Cormorant Italic');
  reg('CormorantGaramond-600.ttf', 'Cormorant SemiBold');
  reg('CormorantGaramond-700.ttf', 'Cormorant Bold');
  reg('Cinzel-500.ttf', 'Cinzel');
  reg('Cinzel-600.ttf', 'Cinzel SemiBold');
  _fonts = true;
}

const timing = require('../timing.json');
const BASE_Y = 1482;      // en yeni satırın taban çizgisi (karenin ~%77'si; %64–82 bandı içinde)
const LINE = 96;           // satır aralığı
const SIZE = 80;           // punto
const LEAD = 0.04;         // ilk harfle aynı karede belirgin görünsün diye ~1 kare önce başla
const FIN = 0.2, FOUT = 0.4;
// görsel vuruş değişince erken bitmesi gereken anlamlar (ör. 'ölümsüz' pusula belirmeden sönsün)
const MAX_OFF = { 'ölümsüz': 87.3 };

// sahne sınırları: anlam, sahne geçişi BAŞLAMADAN tamamen sönmüş olsun (başka sahnenin üstünde kalmasın)
let _bounds = null;
function transStart(t) {
  if (!_bounds) {
    try {
      const L = require('../scenes/index').LIST;
      _bounds = L.map((s, i) => { const n = L[i + 1]; const d = n && n.trans && n.trans.dur ? n.trans.dur / 2 : 0; return s.end - d; });
    } catch (e) { _bounds = []; }
  }
  for (const b of _bounds) if (b > t) return b;
  return Infinity;
}
// Kural: ard arda anlamlar üst üste dizilmez; yenisi çıkarken önceki kaybolur (önce eski tamamen söner, sonra yeni belirir).
function glossTimes() {
  const g = timing.glosses.map((x) => ({ ...x }));
  for (let i = 0; i < g.length; i++) {
    const x = g[i];
    x.on = x.t - LEAD;
    let off = Math.max(x.on + 1.6, x.wordEnd + 1.1);
    if (MAX_OFF[x.text]) off = Math.min(off, MAX_OFF[x.text]);
    // sahne geçişinden önce sönmüş olsun (en az ~1.0 sn tam görünür)
    const ts = transStart(x.t);
    off = Math.min(off, Math.max(ts - FOUT, x.on + 0.75));
    // geçiş yakınsa daha hızlı sön (anlam yeni sahnenin üstünde kalmasın)
    x.fout = clamp(ts - off - 0.02, 0.18, FOUT);
    x.cut = null;
    const nx = g[i + 1];
    if (nx && nx.t - LEAD < off + FOUT) { x.cut = nx.t - LEAD; off = Math.min(off, x.cut); }
    x.off = off;
  }
  return g;
}
// döngüsel yüklemeyi önlemek için ilk kullanımda hesaplanır (gloss → scenes/index → s27 → gloss)
let _GL = null;
function GLs() { return _GL || (_GL = glossTimes()); }

function draw(ctx, t) {
  loadFonts();
  const GL = GLs();
  const vis = GL.filter((g) => t >= g.on && t < g.off + (g.fout || FOUT));
  if (!vis.length) return;
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  ctx.font = `${SIZE}px "Garamond Italic"`;
  for (const g of vis) {
    const ain = E.outCubic(seg(t, g.on, g.on + FIN));
    let aout, exitK;
    if (g.cut != null) { exitK = E.inOutSine(seg(t, g.cut - 0.1, g.cut - 0.005)); aout = 1 - exitK; }
    else { exitK = seg(t, g.off, g.off + (g.fout || FOUT)); aout = 1 - E.inOutSine(exitK); }
    const a = ain * aout;
    if (a <= 0.003) continue;
    const y = BASE_Y + (1 - ain) * 26 - exitK * 14;
    const x = C.W / 2;
    const sc = lerp(0.965, 1, ain);
    // arka plan aydınlığı: yazının arkası çok açıksa (parlak çayır, gökyüzü) hale kendiliğinden koyulaşır
    const tw = ctx.measureText(g.text).width;
    const bx = Math.max(0, Math.round(x - tw / 2 - 20)), bw = Math.min(C.W - bx, Math.round(tw + 40));
    const by = Math.round(BASE_Y - SIZE * 0.85), bh = Math.round(SIZE * 1.15);
    let lum = 0.4;
    try {
      const px = ctx.getImageData(bx, by, bw, bh).data; let s = 0, n = 0;
      for (let i = 0; i < px.length; i += 16) { s += 0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2]; n++; }
      lum = n ? s / n / 255 : 0.4;
    } catch (e) { /* ölçülemezse varsayılan */ }
    const boost = clamp((lum - 0.42) / 0.25);   // 0: koyu/orta arka plan, 1: çok açık arka plan
    ctx.save();
    ctx.translate(x, y); ctx.scale(sc, sc);
    ctx.globalAlpha = a;
    if (boost > 0) { // ek, daha geniş ve yumuşak koyu hale (yine kutu değil)
      ctx.shadowColor = `rgba(14,9,24,${(0.5 * boost).toFixed(3)})`; ctx.shadowBlur = 56; ctx.shadowOffsetY = 2;
      ctx.fillStyle = 'rgba(255,248,236,1)'; ctx.fillText(g.text, 0, 0);
    }
    // geniş, yumuşak koyu hale (kutu değil): okunurluk için
    ctx.shadowColor = `rgba(16,10,28,${(0.62 + 0.24 * boost).toFixed(3)})`; ctx.shadowBlur = 34; ctx.shadowOffsetY = 3;
    ctx.fillStyle = 'rgba(255,248,236,1)';
    ctx.fillText(g.text, 0, 0);
    // ikinci geçiş: daha sıkı gölge + sıcak fildişi
    ctx.shadowColor = 'rgba(20,12,24,0.55)'; ctx.shadowBlur = 7; ctx.shadowOffsetY = 2;
    ctx.fillStyle = '#FFF7E8';
    ctx.fillText(g.text, 0, 0);
    ctx.shadowColor = 'transparent';
    // ince altın parıltı: giriş anında soldan sağa akan ışık
    const sweep = seg(t, g.on + 0.05, g.on + 0.75);
    if (sweep > 0 && sweep < 1) {
      const w = ctx.measureText(g.text).width;
      const gx = lerp(-w / 2 - 80, w / 2 + 80, E.inOutSine(sweep));
      const grad = ctx.createLinearGradient(gx - 70, 0, gx + 70, 0);
      grad.addColorStop(0, 'rgba(255,214,140,0)'); grad.addColorStop(0.5, 'rgba(255,222,160,0.9)'); grad.addColorStop(1, 'rgba(255,214,140,0)');
      ctx.globalCompositeOperation = 'source-atop';
      ctx.fillStyle = grad; ctx.fillText(g.text, 0, 0);
    }
    ctx.restore();
  }
  ctx.restore();
}

module.exports = { draw, loadFonts, get GL() { return GLs(); }, BASE_Y, LINE };
