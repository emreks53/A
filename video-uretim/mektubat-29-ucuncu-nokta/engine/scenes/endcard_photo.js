// endcard_photo.js — the closing photograph the client made with Shutterstock AI, shown exactly as sent (no edits, no crop,
// no camera move); only the source titles are drawn over it by overlay.js.
// If the photo is missing, a plain warm paper background is shown (the overlay still draws the source titles).
import { W, H, clamp, lerp, invlerp, smooth, E, noise1 } from '../core.js';
export const T0 = 54.6;
const CREAM = '#F4EBD8';
const SRC = 'endphoto/photo.jpg';
let IMG = null, tried = false;
function load() {
  if (tried) return IMG;
  tried = true;
  IMG = new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = SRC; });
  return IMG;
}
export async function init() { await load(); }
export async function draw(ctx, t) {
  const im = await load();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (im) {
    // shown exactly as the client sent it: full frame, no crop, no zoom, no camera move
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(im, 0, 0, W, H);
  } else { ctx.fillStyle = CREAM; ctx.fillRect(0, 0, W, H); }
  // dissolve in from the previous scene's warm paper colour
  const k = 1 - E.inOutSine(invlerp(T0, T0 + 0.75, t));
  if (k > 0) { ctx.save(); ctx.globalAlpha = k; ctx.fillStyle = CREAM; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
/** how much of the gouache finishing to keep (the photo must stay photographic) */
export const gouacheAmount = (t) => 1 - smooth(invlerp(T0 + 0.05, T0 + 0.6, t));
