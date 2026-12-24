// Kare üretici.
//   node render.js keys OUT_DIR t1 t2 ...        -> tam boy PNG kareler (manalar dahil)
//   node render.js scene SID OUT_DIR [adım=0.5]  -> o sahnenin kareleri + kontak sayfası (küçük)
//   node render.js raw START_FRAME END_FRAME     -> stdout'a ham RGBA (ffmpeg için)
//   seçenek: --nomana  (manaları çizme)  --scale=0.5 (küçük önizleme)
'use strict';
const fs = require('fs'), path = require('path');
const C = require('./core');
const { SCENES, END, XFADE } = require('./timeline');
const MANALAR = JSON.parse(fs.readFileSync(path.join(__dirname, '../manalar.json'), 'utf8'));

const args = process.argv.slice(2).filter(a => !a.startsWith('--'));
const flags = Object.fromEntries(process.argv.slice(2).filter(a => a.startsWith('--')).map(a => { const [k, v] = a.slice(2).split('='); return [k, v == null ? true : v]; }));
const SCALE = flags.scale ? parseFloat(flags.scale) : 1;

const mods = {};
function sceneMod(s) {
  if (!mods[s.id]) {
    const f = path.join(__dirname, s.file);
    if (!fs.existsSync(f)) { mods[s.id] = { draw: (ctx, t, lt) => { ctx.fillStyle = '#333'; ctx.fillRect(0, 0, C.W, C.H); ctx.fillStyle = '#aaa'; ctx.font = '60px sans-serif'; ctx.fillText(s.id + ' yok', 380, 900); } }; }
    else { mods[s.id] = require(f); if (mods[s.id].init) mods[s.id].init(); }
  }
  return mods[s.id];
}
const full = C.createCanvas(C.W, C.H), fctx = full.getContext('2d');
const tmp = C.createCanvas(C.W, C.H), tctx = tmp.getContext('2d');

function drawScene(ctx, s, t) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.clearRect(0, 0, C.W, C.H);
  sceneMod(s).draw(ctx, t, t - s.t0, { MANALAR });
  ctx.restore();
}
function renderFrame(t, frameNo) {
  const act = SCENES.filter(s => t >= s.t0 && t < s.t1);
  const s16 = SCENES.find(s => s.id === 'S16'), s17 = SCENES.find(s => s.id === 'S17');
  if (t >= XFADE[0] && t < XFADE[1]) {
    drawScene(fctx, s16, t);
    drawScene(tctx, s17, t);
    fctx.save(); fctx.globalAlpha = C.ss((t - XFADE[0]) / (XFADE[1] - XFADE[0])); fctx.drawImage(tmp, 0, 0); fctx.restore();
  } else {
    const s = act.length ? act[act.length - 1] : SCENES[SCENES.length - 1];
    drawScene(fctx, s, t);
  }
  if (!flags.nomana) for (const m of MANALAR) { const a = C.manaAlpha(m, t); if (a > 0) C.drawMana(fctx, m.mana, a); }
  if (t < XFADE[1]) C.grain(fctx, frameNo);   // kapanış fotoğrafına gren dahil hiçbir işlem uygulanmaz (kullanıcı: görsel aynen kullanılsın)
  return full;
}
function savePng(t, file) {
  const f = Math.round(t * C.FPS);
  const cv = renderFrame(f / C.FPS, f);
  if (SCALE !== 1) { const c2 = C.createCanvas(Math.round(C.W * SCALE), Math.round(C.H * SCALE)); c2.getContext('2d').drawImage(cv, 0, 0, c2.width, c2.height); fs.writeFileSync(file, c2.toBuffer('image/png')); }
  else fs.writeFileSync(file, cv.toBuffer('image/png'));
}

const cmd = args[0];
if (cmd === 'keys') {
  const out = args[1]; fs.mkdirSync(out, { recursive: true });
  for (const ts of args.slice(2)) { const t = parseFloat(ts); savePng(t, path.join(out, `k_${t.toFixed(2).padStart(6, '0')}.png`)); }
} else if (cmd === 'scene') {
  const s = SCENES.find(x => x.id === args[1]); const out = args[2]; const step = parseFloat(args[3] || '0.5');
  fs.mkdirSync(out, { recursive: true });
  const times = []; for (let t = s.t0; t < s.t1 - 1e-6; t += step) times.push(+t.toFixed(3));
  times.push(+(s.t1 - 1 / C.FPS).toFixed(3));
  const tw = 216, th = 384, cols = 6, rows = Math.ceil(times.length / cols);
  const sheet = C.createCanvas(cols * tw, rows * (th + 26)), sx = sheet.getContext('2d');
  sx.fillStyle = '#111'; sx.fillRect(0, 0, sheet.width, sheet.height);
  times.forEach((t, i) => {
    const f = Math.round(t * C.FPS); const cv = renderFrame(f / C.FPS, f);
    sx.drawImage(cv, (i % cols) * tw, Math.floor(i / cols) * (th + 26), tw, th);
    sx.fillStyle = '#ddd'; sx.font = '18px sans-serif'; sx.fillText(t.toFixed(2), (i % cols) * tw + 6, Math.floor(i / cols) * (th + 26) + th + 19);
  });
  fs.writeFileSync(path.join(out, `${s.id}_sheet.png`), sheet.toBuffer('image/png'));
} else if (cmd === 'raw') {
  const a = parseInt(args[1]), b = parseInt(args[2]);
  const outFd = 1;
  for (let f = a; f < b; f++) {
    const cv = renderFrame(f / C.FPS, f);
    // canvas.data(): getImageData ile birebir aynı RGBA, ama getImageData her karede ~8 MB sızdırıyor (@napi-rs/canvas 0.1.65; ~1550. karede OOM)
    let off = 0; const buf = cv.data();
    while (off < buf.length) { try { off += fs.writeSync(outFd, buf, off, buf.length - off); } catch (e) { if (e.code !== 'EAGAIN') throw e; } }
  }
} else {
  console.error('kullanım: keys|scene|raw');
}
module.exports = { renderFrame };
