// S17 (112.60–118.00) Kapanış: fotoğraf gerçekliğinde okuma köşesi (Shutterstock) + künye.
// Yalnız çok yavaş yakınlaşma (%4) — ince gren render tarafından eklenir. Sahte ışık/parıltı yok.
'use strict';
const fs = require('fs'), path = require('path');
const C = require('../core');
const { W, H } = C;
const IMG = process.env.KAPANIS_TEST || '/home/user/W/kapanis.png';   // KAPANIS_TEST yalnız kod denemesi içindir; tools/final.sh hep gerçek görseli kullanır
const KUNYE = [
  { text: 'Risale-i Nur', px: 92, t: 113.95 },
  { text: "Lem'alar", px: 70, t: 114.38 },
  { text: "Üçüncü Lem'a", px: 70, t: 114.81 },
  { text: '20. Sayfa', px: 70, t: 115.24 },
];
// Görsele göre ayarlanır: künyenin dikey konumu ve kırpma
const CFG = { kunyeY: 640, kunyeX: 540, olcek: 1, aralik: 1.25, crop: null };
let ready = false, lines = null, photo = null;

function init() {
  if (fs.existsSync(IMG)) {
    // görsel ffmpeg ile EŞZAMANLI açılır (napi-rs Image.src eşzamansız çözer: init sırasında boyutu 0'dır ve kapanış boş kalırdı)
    const { execFileSync } = require('child_process');
    const [iw, ih] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', IMG]).toString().trim().split(',').map(Number);
    if (!(iw > 0 && ih > 0)) throw new Error('kapanış görseli açılamadı: ' + IMG);
    const cfgf = '/home/user/W/kapanis_cfg.json';
    if (fs.existsSync(cfgf)) Object.assign(CFG, JSON.parse(fs.readFileSync(cfgf, 'utf8')));
    // kırpma (görselin kendi pikselleriyle {x,y,w}): verilmemişse ortadan en büyük 9:16; oran hiçbir durumda esnetilmez
    const q = W / H; let cr = CFG.crop;
    if (!cr) { const w = Math.min(iw, ih * q), h = w / q; cr = { x: (iw - w) / 2, y: (ih - h) / 2, w, h }; } else cr = { x: cr.x, y: cr.y, w: cr.w, h: cr.w / q };
    if (cr.x < -0.5 || cr.y < -0.5 || cr.x + cr.w > iw + 0.5 || cr.y + cr.h > ih + 0.5) throw new Error('kırpma görselin dışına taşıyor');
    if (cr.w < W) console.error('UYARI: kırpılan genişlik ' + Math.round(cr.w) + ' px (< 1080), görsel büyütülecek');
    // bir kez ara boyuta (1350×2400, Lanczos) getirilir: yakınlaşma sırasında ince ayrıntı (yaldız, harf) titremez
    const pw = 1350, ph = 2400, f = v => Math.round(v);
    const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', IMG, '-frames:v', '1', '-vf', `crop=${f(cr.w)}:${f(cr.h)}:${f(cr.x)}:${f(cr.y)}:exact=1,scale=${pw}:${ph}:flags=lanczos+accurate_rnd+full_chroma_int,format=rgba`, '-f', 'rawvideo', '-'], { maxBuffer: 1 << 28 });
    if (raw.length !== pw * ph * 4) throw new Error('kapanış görseli eksik çözüldü');
    const c = C.createCanvas(pw, ph), x = c.getContext('2d'), id = x.createImageData(pw, ph); id.data.set(raw); x.putImageData(id, 0, 0); photo = c; ready = true;
  }
  // künye satırlarını önceden çiz (mana yazısıyla aynı aile ve gölge)
  lines = KUNYE.map(k => {
    const c = C.createCanvas(W, 220), x = c.getContext('2d');
    x.font = `${Math.round(k.px * CFG.olcek)}px ${CFG.yazi || 'CGI500'}`; x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    // gölge ayrı, yazı tek kez (kenar tırtığı olmaz); gölgenin tonu göğe uysun diye koyu lacivert
    const DIS = 5000, G = CFG.golge || ['rgba(6,18,44,0.80)', 'rgba(6,16,38,0.90)'];
    for (const [blur, col, oy] of [...(CFG.golgeKat ? [[CFG.golgeKat[0], G[0], 2]] : []), [24, G[0], 3], [4, G[1], 1], [0, null, 0]]) {
      x.shadowColor = col || 'transparent'; x.shadowBlur = blur; x.shadowOffsetY = oy; x.shadowOffsetX = col ? DIS : 0; x.fillStyle = col ? '#000000' : '#FFF8EB'; x.fillText(k.text, col ? W / 2 - DIS : W / 2, 140);
    }
    return { c, k };
  });
}
function draw(ctx, t, lt) {
  if (!ready) { const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#3A2A22'); g.addColorStop(1, '#1C1512'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#7a6a5a'; ctx.font = '40px sans-serif'; ctx.fillText('KAPANIŞ GÖRSELİ BEKLENİYOR', 230, 300); }
  else {
    const u = C.clamp((t - 112.6) / 5.4); const z = 1.0 + (CFG.yakin || 0.045) * C.easeInOut(u);
    const cr = { x: 0, y: 0, w: photo.width, h: photo.height };
    // 9:16 kırpımı ekrana sığdır, merkezden yakınlaş
    const sw = cr.w / z, sh = cr.h / z, sx = cr.x + (cr.w - sw) * (CFG.fx != null ? CFG.fx : 0.5), sy = cr.y + (cr.h - sh) * (CFG.fy != null ? CFG.fy : 0.5);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(photo, sx, sy, sw, sh, 0, 0, W, H);
    // künye bölgesini hafifçe sakinleştiren çok yumuşak gölge (görünmez bant değil; sadece okunurluk)
    if (CFG.vignette) { const g = ctx.createRadialGradient(W / 2, CFG.kunyeY + 120, 50, W / 2, CFG.kunyeY + 120, 520); g.addColorStop(0, `rgba(10,7,5,${CFG.vignette})`); g.addColorStop(1, 'rgba(10,7,5,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
  }
  let y = CFG.kunyeY;
  for (const { c, k } of lines) {
    const a = C.ss((t - k.t) / 0.7);
    if (a > 0) { ctx.save(); ctx.globalAlpha = a; ctx.drawImage(c, CFG.kunyeX - W / 2, y - 140 + (1 - a) * 8); ctx.restore(); }
    y += k.px * CFG.olcek * CFG.aralik + (k === lines[0].k ? (CFG.bosluk != null ? CFG.bosluk : 14) : 0);
  }
}
module.exports = { init, draw, events: [] };
