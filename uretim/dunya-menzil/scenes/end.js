/* end · 94.35–100.0 · photoreal ending: the user's Shutterstock AI photograph (two hands holding "İman ve Küfür
   Muvazeneleri" and the Qur'an in a spring meadow), colours made exact by ending/finish_iman.py (Risale #D68661,
   Qur'an #144173 with white ornaments and calligraphy), given a slow camera move by ending/photo_motion.py, and the
   source as a caption. Frames: ending/frames/frame_0001.png … frame_0180.png (1080x1920, 30 fps). */
(function () {
  const E = window.E;
  const N = 180;
  const src = (i) => `ending/frames/frame_${String(i).padStart(4, '0')}.png`;
  const idx = (lt) => E.clamp(Math.round(lt * 30) + 1, 1, N);
  const imgs = {};

  const def = {
    raw: true,
    async prepare(lt) {
      const i = idx(Math.max(0, lt));
      if (!imgs[i]) {
        try { imgs[i] = await E.loadImage(src(i)); } catch (e) { imgs[i] = null; }
      }
    },
    draw(L, lt) {
      const im = imgs[idx(Math.max(0, lt))];
      const p = L.paint;
      if (im) p.drawImage(im, 0, 0, E.W, E.H);
      else {
        const g = p.createLinearGradient(0, 0, 0, E.H);
        g.addColorStop(0, '#EFE6DA'); g.addColorStop(1, '#C9B39C');
        p.fillStyle = g; p.fillRect(0, 0, E.W, E.H);
        p.fillStyle = '#7a5a4a'; p.font = '600 48px "EB Garamond"'; p.textAlign = 'center';
        p.fillText('[ photoreal ending frame ' + idx(lt) + ' ]', E.W / 2, E.H * 0.62);
      }
    },
    overlay(ctx, lt) {
      // source, as a caption over the calm sunlit meadow just above the two books (the tree tops above are too busy):
      // cream letters with a soft dark halo (no box), a fine gold rule between the lines
      const cream = '#FFF8EC', gold = '#E8C77E';
      const cx = E.W / 2;
      const a1 = E.ep(lt, 0.9, 1.7, 'outCubic');
      const a2 = E.ep(lt, 1.15, 2.0, 'outCubic');
      const a3 = E.ep(lt, 1.5, 2.3, 'outCubic');
      const r1 = E.ep(lt, 1.0, 2.1, 'inOutCubic');
      const Y1 = 905, YR = 940, Y2 = 1018, Y3 = 1090;
      const halo = (draw) => {
        ctx.save();
        ctx.filter = 'blur(12px)';
        ctx.globalAlpha *= 0.62;
        ctx.fillStyle = 'rgba(18,30,12,1)';
        ctx.strokeStyle = 'rgba(18,30,12,1)';
        ctx.lineWidth = 6;
        draw(true);
        ctx.restore();
        draw(false);
      };
      ctx.save();
      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      // line 1: RİSALE-İ NUR (letterspaced small caps)
      ctx.globalAlpha = a1;
      ctx.font = '600 34px "EB Garamond"';
      if ('letterSpacing' in ctx) ctx.letterSpacing = `${(1 - a1) * 6 + 7}px`;
      halo((h) => { if (h) { ctx.strokeText('RİSALE-İ NUR', cx, Y1 - (1 - a1) * 10); } else ctx.fillStyle = gold; ctx.fillText('RİSALE-İ NUR', cx, Y1 - (1 - a1) * 10); });
      if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
      // ornament rule
      ctx.globalAlpha = 1;
      const rw = 210 * r1;
      for (const pass of [0, 1]) {
        ctx.save();
        if (!pass) { ctx.filter = 'blur(6px)'; ctx.globalAlpha = 0.5; ctx.strokeStyle = 'rgba(18,30,12,1)'; ctx.lineWidth = 4; }
        else { ctx.strokeStyle = gold; ctx.lineWidth = 1.8; }
        ctx.lineCap = 'round';
        for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(cx + sg * 22, YR); ctx.lineTo(cx + sg * (22 + rw), YR); ctx.stroke(); }
        if (r1 > 0.1) {
          ctx.translate(cx, YR); ctx.rotate(Math.PI / 4);
          ctx.globalAlpha *= E.clamp(r1 * 2);
          ctx.fillStyle = pass ? gold : 'rgba(18,30,12,1)';
          ctx.fillRect(-5.5, -5.5, 11, 11);
        }
        ctx.restore();
      }
      // line 2: book title
      ctx.globalAlpha = a2;
      ctx.font = '500 70px "EB Garamond"';
      halo((h) => { if (h) ctx.strokeText('İman ve Küfür Muvazeneleri', cx, Y2 - (1 - a2) * 12); else ctx.fillStyle = cream; ctx.fillText('İman ve Küfür Muvazeneleri', cx, Y2 - (1 - a2) * 12); });
      // line 3: page
      ctx.globalAlpha = a3;
      ctx.font = '500 italic 54px "Cormorant Garamond"';
      halo((h) => { if (h) ctx.strokeText('sf. 155', cx, Y3 - (1 - a3) * 10); else ctx.fillStyle = cream; ctx.fillText('sf. 155', cx, Y3 - (1 - a3) * 10); });
      ctx.restore();
    },
    sfx(shot) {
      const t0 = shot.start;   // relative to the shot start (the voice has ended; keep it soft)
      return [
        { t: t0 + 0.05, type: 'swell', gain: 0.26, dur: 1.6, pitch: 0.8 },
        { t: t0 + 1.0, type: 'chime', gain: 0.22, pitch: 0.75 },
        { t: t0 + 1.25, type: 'page', gain: 0.2 },
      ];
    },
  };
  E.scene('end', def);
})();
