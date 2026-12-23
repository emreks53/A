// S17 (112.60–118.00) Kapanış: fotoğraf gerçekliğinde okuma köşesi (Shutterstock) + künye.
// Yalnız çok yavaş yakınlaşma (%4) — ince gren render tarafından eklenir. Sahte ışık/parıltı yok.
'use strict';
const fs = require('fs'), path = require('path');
const C = require('../core');
const { loadImage } = require('@napi-rs/canvas');
const { W, H } = C;
const IMG = '/home/user/W/kapanis.png';
const KUNYE = [
  { text: 'Risale-i Nur', px: 92, t: 113.70 },
  { text: "Lem'alar", px: 70, t: 114.15 },
  { text: "Üçüncü Lem'a", px: 70, t: 114.60 },
  { text: '20. Sayfa', px: 70, t: 115.05 },
];
// Görsele göre ayarlanır: künyenin dikey konumu ve kırpma
const CFG = { kunyeY: 640, crop: null };
let img = null, ready = false, lines = null;

function init() {
  if (fs.existsSync(IMG)) {
    const buf = fs.readFileSync(IMG);
    // eşzamanlı yükleme: napi-rs Image
    const { Image } = require('@napi-rs/canvas');
    img = new Image(); img.src = buf; ready = true;
    const cfgf = '/home/user/W/kapanis_cfg.json';
    if (fs.existsSync(cfgf)) Object.assign(CFG, JSON.parse(fs.readFileSync(cfgf, 'utf8')));
  }
  // künye satırlarını önceden çiz (mana yazısıyla aynı aile ve gölge)
  lines = KUNYE.map(k => {
    const c = C.createCanvas(W, 220), x = c.getContext('2d');
    x.font = `${k.px}px CGI500`; x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    for (const [blur, col, oy] of [[22, 'rgba(14,10,8,0.72)', 3], [3, 'rgba(14,10,8,0.85)', 1], [0, null, 0]]) {
      x.shadowColor = col || 'transparent'; x.shadowBlur = blur; x.shadowOffsetY = oy; x.fillStyle = '#FFF8EB'; x.fillText(k.text, W / 2, 140);
    }
    return { c, k };
  });
}
function draw(ctx, t, lt) {
  if (!ready) { const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#3A2A22'); g.addColorStop(1, '#1C1512'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#7a6a5a'; ctx.font = '40px sans-serif'; ctx.fillText('KAPANIŞ GÖRSELİ BEKLENİYOR', 230, 300); }
  else {
    const u = C.clamp((t - 112.6) / 5.4); const z = 1.0 + 0.045 * C.easeInOut(u);
    const cr = CFG.crop || { x: 0, y: 0, w: img.width, h: img.height };
    // 9:16 kırpımı ekrana sığdır, merkezden yakınlaş
    const sw = cr.w / z, sh = cr.h / z, sx = cr.x + (cr.w - sw) * (CFG.fx != null ? CFG.fx : 0.5), sy = cr.y + (cr.h - sh) * (CFG.fy != null ? CFG.fy : 0.5);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, sx, sy, sw, sh, 0, 0, W, H);
    // künye bölgesini hafifçe sakinleştiren çok yumuşak gölge (görünmez bant değil; sadece okunurluk)
    if (CFG.vignette) { const g = ctx.createRadialGradient(W / 2, CFG.kunyeY + 120, 50, W / 2, CFG.kunyeY + 120, 520); g.addColorStop(0, `rgba(10,7,5,${CFG.vignette})`); g.addColorStop(1, 'rgba(10,7,5,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
  }
  let y = CFG.kunyeY;
  for (const { c, k } of lines) {
    const a = C.ss((t - k.t) / 0.7);
    if (a > 0) { ctx.save(); ctx.globalAlpha = a; ctx.drawImage(c, 0, y - 140 + (1 - a) * 14); ctx.restore(); }
    y += k.px * 1.25 + (k === lines[0].k ? 14 : 0);
  }
}
module.exports = { init, draw, events: [] };
