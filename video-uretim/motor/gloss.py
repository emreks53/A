"""Elegant word-gloss subtitles: modern-Turkish meaning appears exactly at the
onset of the archaic word, one at a time, no box, no underline, no source word."""
import skia
from common import *

FONT_FILE = 'CormorantGaramond-600-italic.ttf'
SIZE = 96
LINE_GAP = 104
BASE_Y = 1338          # baseline of the newest line
MAX_W = 880
MAX_VISIBLE = 1
LEAD = 0.067           # appear ~1 frame before the onset for perceptual sync


def _wrap(text, f):
    if f.measureText(text) <= MAX_W:
        return [text]
    words = text.split(' ')
    best = None
    for k in range(1, len(words)):
        a, b = ' '.join(words[:k]), ' '.join(words[k:])
        m = max(f.measureText(a), f.measureText(b))
        if best is None or m < best[0]:
            best = (m, [a, b])
    return best[1]


class GlossTrack:
    """One meaning on screen at a time: each gloss is fully gone before the next one
    appears. No underline or ornament, only the text."""
    def __init__(self, items, end_time=None):
        self.f = font(FONT_FILE, SIZE)
        its = []
        for it in items:
            lines = _wrap(it['gloss'], self.f)
            its.append(dict(text=it['gloss'], lines=lines, t_in=it['t'] - LEAD,
                            n=len(lines), phrase=it.get('phrase', 0), pend=it.get('pend')))
        n = len(its)
        for i, it in enumerate(its):
            L = len(it['text'])
            hold = clamp(1.55 + 0.05 * L, 1.9, 3.3)
            out = it['t_in'] + hold
            if it.get('pend') is not None:
                out = min(out, max(it['t_in'] + 1.7, it['pend'] + 0.9))
            if end_time is not None:
                out = min(out, end_time)
            fd = 0.32
            if i + 1 < n:
                limit = its[i + 1]['t_in'] - 0.03          # fully faded before the next meaning appears
                if out + fd > limit:
                    fd = clamp((limit - it['t_in']) * 0.3, 0.08, 0.32)
                    out = min(out, limit - fd)
                if out < it['t_in'] + 0.12:
                    out = it['t_in'] + 0.12
                    fd = max(0.04, limit - out)
            it['t_out'], it['fd'] = out, fd
            window = out + fd - it['t_in']
            nch = max(len(it['text']), 1)
            it['rv'] = clamp(window * 0.3, 0.08, 0.24)                    # per-letter reveal time
            it['step'] = min(0.016, 0.26 / nch, max(window * 0.12, 0.02) / nch)
        self.items = its
        self._metrics = self.f.getMetrics()

    def active(self, T):
        return [i for i, it in enumerate(self.items)
                if it['t_in'] <= T < it['t_out'] + it['fd']]

    def draw(self, canvas, T, global_alpha=1.0):
        for i in self.active(T):
            it = self.items[i]
            ex = lin(it['t_out'], it['t_out'] + it['fd'], T)
            alpha = (1 - ease_in_out_sine(ex)) * global_alpha
            if alpha <= 0.003:
                continue
            nl = it['n']
            for li, line in enumerate(it['lines']):
                yb = BASE_Y - (nl - 1 - li) * LINE_GAP - 16 * ease_in_cubic(ex)
                self._draw_line(canvas, line, yb, 1.0, alpha, T - it['t_in'] - li * 0.10, it['rv'], it['step'])

    def _draw_line(self, c, text, yb, scale, alpha, lt, rv=0.24, step=0.016):
        f = self.f
        widths = f.getWidths(f.textToGlyphs(text))
        total = sum(widths)
        c.save()
        c.translate(540, yb)
        c.scale(scale, scale)
        x0 = -total / 2
        n = len(text)
        settled = lt > step * n + rv
        fill = skia.Paint(AntiAlias=True)
        fill.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(0, -62), skia.Point(0, 8)],
            [col(IVORY, alpha), col((246, 229, 192), alpha)]))
        sh1 = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.03, 0.02, 0.01, 0.68 * alpha),
                         MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
        sh2 = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.02, 0.01, 0.0, 0.62 * alpha),
                         MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3.2))
        glow = skia.Paint(AntiAlias=True, Color4f=col(GOLD, 0.16 * alpha),
                          MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))
        if settled:
            blob = skia.TextBlob.MakeFromString(text, f)
            c.drawTextBlob(blob, x0, 6, sh1)
            c.drawTextBlob(blob, x0, 2, sh2)
            c.drawTextBlob(blob, x0, 0, glow)
            c.drawTextBlob(blob, x0, 0, fill)
        else:
            x = x0
            for k, ch in enumerate(text):
                a = ease_out_cubic(lin(k * step, k * step + rv, lt))
                if a > 0.004 and ch != ' ':
                    blob = skia.TextBlob.MakeFromString(ch, f)
                    dy = (1 - a) * 34
                    sig = (1 - a) * 7
                    ca = a
                    for paint, oy in ((sh1, 6), (sh2, 2), (glow, 0)):
                        pp = skia.Paint(paint)
                        pp.setAlphaf(paint.getAlphaf() * ca)
                        c.drawTextBlob(blob, x, dy + oy, pp)
                    fp = skia.Paint(fill)
                    fp.setAlphaf(ca)
                    if sig > 0.4:
                        fp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sig))
                    c.drawTextBlob(blob, x, dy, fp)
                x += widths[k] if k < len(widths) else 0
        c.restore()
