/* end · 94.367–99.367 · the closing photograph, exactly as the user sent it (Shutterstock AI: two hands holding
   "İman ve Küfür Muvazeneleri" and the Qur'an in a spring meadow) — no colour change, no camera move, no text on it.
   On screen for 5 s (the first 0.5 s fading in from the paper the last shot washes to).
   The delivered film appends this photo with ffmpeg (tools/assemble_final.sh) so not a single pixel of it passes
   through the watercolour post; this scene draws the same picture for previews. */
(function () {
  const E = window.E;
  const SRC = 'ending/photo/kir-manzarasi_kaynak.png';
  let img = null;
  const def = {
    raw: true,
    async prepare() {
      if (img === null) { try { img = await E.loadImage(SRC); } catch (e) { img = false; } }
    },
    draw(L) {
      const p = L.paint;
      if (img) {
        // cover-fit (the photo is 865x1536, practically 9:16): scaled only
        const r = Math.max(E.W / img.width, E.H / img.height), w = img.width * r, h = img.height * r;
        p.drawImage(img, (E.W - w) / 2, (E.H - h) / 2, w, h);
      } else {
        p.fillStyle = '#EFE6DA'; p.fillRect(0, 0, E.W, E.H);
      }
    },
    sfx(shot) {
      const t0 = shot.start;   // the voice has ended; one soft swell and a chime
      return [
        { t: t0 + 0.05, type: 'swell', gain: 0.26, dur: 1.6, pitch: 0.8 },
        { t: t0 + 1.0, type: 'chime', gain: 0.22, pitch: 0.75 },
      ];
    },
  };
  E.scene('end', def);
})();
