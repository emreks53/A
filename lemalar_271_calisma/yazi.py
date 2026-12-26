# Kelime manaları ve künye tipografisi + mana zaman çizelgesi + kompozit yardımcıları.
#
# Üretim (bir kez):  python3 yazi.py
#   → yazi/mana_NN.png (1080x1920 saydam), yazi/kunye_N.png + yazi/kunye.json,
#     manalar_zaman.json, cizimler/yazi_glif.png (glif kontrolü), cizimler/yazi_test.png
# Kullanım (render):  import yazi
#   f = yazi.yazi_bas(f, t_ses)                       # o anki manayı basar (yoksa f aynen döner)
#   f = yazi.kunye_bas(f, t_kapanis_bas, t, None)     # künye satırları; None → kunye.json önerisi
# Bütün zamanlar SES saniyesidir.
#
# Tipografi: Cormorant Garamond italik (latin + latin-ext alt kümeleri unicode-range ile tek aile),
# Chromium'da (Playwright) 2x çözünürlükte basılır, kapsama maskesi 1x'e kutu ortalamasıyla indirilir;
# iki katmanlı yumuşak gölge (bulanıklık = Gauss sigması, px) numpy'de kurulur.
import os, sys, json, math, base64, subprocess, tempfile, shutil
import numpy as np, cv2

W = os.path.dirname(os.path.abspath(__file__))
YZ = os.path.join(W, 'yazi')
FW, FH = 1080, 1920
SS = 2                                   # süper örnekleme (Chromium deviceScaleFactor)

# ---------------------------------------------------------------- tipografi sabitleri
FILDISI = np.array([0xFB, 0xF6, 0xEA], np.float32) / 255.0
BOY = 78                                 # mana punto (px, 1080 genişlikte) — bütün videoda aynı; 78'de en uzun mana
                                         # (kötüye kullanmayanlara, 686 px) tek satıra sığar, 80'de 704 px → yamuk bölünme
KALINLIK = 600                           # 500 / 600 karşılaştırıldı: 600 parlak zeminde de kıl çizgileri taşıyor
MERKEZ_Y = 1207                          # tek satırın optik ortası (kuyruklar güvenli alanda kalsın)
MAKS_GEN = 700                           # mürekkep genişliği sınırı
SATIR_ARA = 1.14                         # iki satırda taban çizgileri arası (em)
ALLAH_YUKARI = 0.165                     # Allah lafzı yükseltmesi (em)
# Yazı işçiliği (kullanıcı kararı, 2026-12-26: "yazılardaki harflerin etrafındaki siyah ince hat çok siyah olunca, çok iyi durmuyor"):
# siyah hat yok; harfi saran kontur sıcak kahve-füme, yarı saydam ve yumuşak kenarlı; okunaklılığı harfin dibindeki sıkı gölge taşır. Dolgu, yazı tipi, boy ve yer değişmez.
KOYU = np.array([0x2B, 0x21, 0x18], np.float32) / 255.0      # kontur ve gölgenin ortak tonu
KONTUR = (0.025, 0.55, 1.0)              # kalınlık (em: 78 px yazıda ~2 px), örtücülük, kenar yumuşaklığı (Gauss sigması px)
GOLGE = ((5.0, 0.85), (13.0, 0.40))      # (Gauss sigması px, örtücülük): sıkı + hafif geniş; konturlu harfin gölgesi
KUNYE = [("Risale-i Nur", 90), ("Lem'alar", 62), ("Yirmi Altıncı Lem'a", 62), ("271. Sayfa", 62)]
KUNYE_ARALIK = (114, 86, 86)             # önerilen satır merkezleri arası (px)
KUNYE_VARSAYILAN_ILK = 905               # önerilen ilk satır merkezi (güvenli alanın alt-ortası)

# animasyon
YUKSELME = 6.0                           # mana belirirken alttan oturma (px)
KUNYE_SURE, KUNYE_ARA, KUNYE_YUKSELME = 0.6, 0.35, 8.0

# zaman kuralları (skill "Kelime manaları")
ONCE = 0.10                              # belirme girişten bu kadar önce başlar
BELIRME = 0.22                           # 0,20–0,25
PAY = 1.20                               # okunuş sonu + okuma payı
EN_AZ = 1.60                             # en az tam görünme
CEKILME = 0.35                           # 0,30–0,40
CEKILME_SIRADAKI = 0.15                  # sıradaki gelecekse, belirmeden hemen önce 0,15 sn'de
YAKIN = 1.0                              # iki giriş arası bundan azsa ...
YAKIN_SURE = 0.10                        # ... o ikisinde belirme ve çekilme

KAPSAM = os.path.join(W, 'manalar_kapsam.json')
ZAMAN = os.path.join(W, 'manalar_zaman.json')
FONT = os.path.join(W, 'font')
ARALIK = {
    'latin': "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
             "U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
    'latin-ext': "U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,"
                 "U+2113,U+2C60-2C7F,U+A720-A7FF",
}


def tipografik(s):
    """Kesme işaretini dizgi kesmesine çevirir (aynı harf: ' → ’). Başka hiçbir şeye dokunmaz."""
    return s.replace("'", "’")


def allah_kelimesi(k):
    return k.replace("’", "'").split("'")[0] in ('Allah', 'Allahın', 'Allaha', 'Allahı')


def html_satir(metin):
    """Bir satırın HTML'i: Allah lafzı .ya sınıfıyla yukarıda."""
    from html import escape
    parcalar = []
    for k in metin.split(' '):
        parcalar.append(f'<span class="ya">{escape(k)}</span>' if allah_kelimesi(k) else escape(k))
    return ' '.join(parcalar)


# ---------------------------------------------------------------- Chromium ile basım
_JS = r"""
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  let browser;
  try { browser = await chromium.launch(); }
  catch (e) { browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome' }); }
  const page = await browser.newPage({ viewport: { width: cfg.W, height: cfg.H }, deviceScaleFactor: cfg.SS });
  await page.setContent(cfg.html);
  await page.evaluate(async (L) => { for (const f of L) await document.fonts.load(f, 'âîûİışğçöüŞĞÇÖÜ’\'Aa1'); await document.fonts.ready; }, cfg.loads);
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
  const out = [];
  for (const j of cfg.jobs) {
    const m = await page.evaluate((j) => {
      const t = document.getElementById('t');
      t.style.fontSize = j.size + 'px'; t.style.fontWeight = j.weight; t.style.top = j.top + 'px';
      t.style.letterSpacing = (j.track || 0) + 'em';
      t.innerHTML = j.html + '<span id="bl" style="display:inline-block;width:0;height:0"></span>';
      return { baseline: document.getElementById('bl').getBoundingClientRect().top };
    }, j);
    const doc = await cdp.send('DOM.getDocument', { depth: -1 });
    const q = await cdp.send('DOM.querySelectorAll', { nodeId: doc.root.nodeId, selector: '#t, #t span' });
    const fonts = {};
    for (const id of q.nodeIds) {
      const pf = await cdp.send('CSS.getPlatformFontsForNode', { nodeId: id });
      for (const f of pf.fonts) { const k = f.familyName + ' | ' + f.postScriptName + ' | ' + (f.isCustomFont ? 'web' : 'SISTEM'); fonts[k] = (fonts[k] || 0) + f.glyphCount; }
    }
    const file = path.join(cfg.out, j.id + '.png');
    await page.screenshot({ path: file, omitBackground: true });
    out.push({ id: j.id, baseline: m.baseline, fonts });
  }
  fs.writeFileSync(path.join(cfg.out, 'meta.json'), JSON.stringify(out));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def _font_css():
    css = []
    for w in (500, 600):
        for alt in ('latin', 'latin-ext'):
            b = base64.b64encode(open(os.path.join(FONT, f'cormorant-garamond-{alt}-{w}-italic.woff2'), 'rb').read()).decode()
            css.append(f"@font-face{{font-family:'CGI';font-style:italic;font-weight:{w};font-display:block;"
                       f"src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{ARALIK[alt]};}}")
    return '\n'.join(css)


def chromium_bas(isler, gorunum_h=420):
    """isler: [{id, html, size, weight, top}] → {id: (alfa_2x float32 (H2,W2), taban_2x, fontlar)}"""
    html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><style>
{_font_css()}
html,body{{margin:0;padding:0;background:transparent;}}
#t{{position:absolute;left:0;width:{FW}px;text-align:center;white-space:nowrap;line-height:1;
   font-family:'CGI',serif;font-style:italic;color:#fff;font-kerning:normal;
   font-variant-ligatures:common-ligatures;text-rendering:geometricPrecision;-webkit-font-smoothing:antialiased;}}
.ya{{position:relative;top:-{ALLAH_YUKARI}em;}}
</style></head><body><div id="t"></div></body></html>"""
    tmp = tempfile.mkdtemp(prefix='yazi_', dir=os.path.dirname(W))
    try:
        cfg = dict(W=FW, H=gorunum_h, SS=SS, html=html, out=tmp, jobs=isler,
                   loads=[f'italic {w} 80px CGI' for w in (500, 600)])
        open(os.path.join(tmp, 'cfg.json'), 'w').write(json.dumps(cfg))
        open(os.path.join(tmp, 'bas.js'), 'w').write(_JS)
        r = subprocess.run(['node', os.path.join(tmp, 'bas.js'), os.path.join(tmp, 'cfg.json')], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr[-3000:])
        meta = json.load(open(os.path.join(tmp, 'meta.json')))
        sonuc = {}
        for m in meta:
            im = cv2.imread(os.path.join(tmp, m['id'] + '.png'), cv2.IMREAD_UNCHANGED)
            sonuc[m['id']] = (im[..., 3].astype(np.float32) / 255.0, m['baseline'] * SS, m['fonts'])
        return sonuc
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def murekkep_x(a2, esik=0.02):
    c = np.where(a2.max(axis=0) > esik)[0]
    return (c[0], c[-1] + 1) if len(c) else (0, 0)


def murekkep_y(a2, esik=0.02):
    r = np.where(a2.max(axis=1) > esik)[0]
    return (r[0], r[-1] + 1) if len(r) else (0, 0)


# ---------------------------------------------------------------- yerleşim ve gölge
def yerlestir(tuval2, a2, taban2, hedef_taban_1x, merkez_x_1x=FW / 2):
    """Satır maskesini 2x tuvale yerleştirir: mürekkep yatayda ortalı, taban çizgisi hedefte (½ px hassas)."""
    x0, x1 = murekkep_x(a2)
    dx = int(round(merkez_x_1x * SS - (x0 + x1) / 2))
    dy = int(round(hedef_taban_1x * SS - taban2))
    H2, W2 = tuval2.shape
    h, w = a2.shape
    ys, xs = max(0, dy), max(0, dx)
    ye, xe = min(H2, dy + h), min(W2, dx + w)
    tuval2[ys:ye, xs:xe] = np.maximum(tuval2[ys:ye, xs:xe], a2[ys - dy:ye - dy, xs - dx:xe - dx])


def indir(tuval2):
    return cv2.resize(tuval2, (tuval2.shape[1] // SS, tuval2.shape[0] // SS), interpolation=cv2.INTER_AREA)


def isle(g2, boy):
    """g2: 2x kapsama (H2,W2), boy: punto px → (önçarpımlı rgb, alfa) 1x. Alttan üste: geniş gölge, sıkı gölge, kontur, fildişi dolgu.
    Kontur harfin DIŞINA çizilir; dolgu harfi inceltmez."""
    d = cv2.distanceTransform((g2 < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    k2 = np.clip(KONTUR[0] * boy * SS - d + 0.5, 0, 1).astype(np.float32)
    k2 = np.maximum(cv2.GaussianBlur(k2, (0, 0), KONTUR[2] * SS), g2)
    g, k = indir(g2), indir(k2)
    ac = 1 - k * KONTUR[1]                                    # koyu katmanların geçirgenliği
    for r, op in GOLGE:
        ac = ac * (1 - cv2.GaussianBlur(k, (0, 0), r) * op)
    D = (1 - ac) * (1 - g)
    return FILDISI[None, None, :] * g[..., None] + KOYU[None, None, :] * D[..., None], g + D


def png_yaz(yol, P, A):
    a = np.clip(A, 0, 1)
    rgb = np.where(a[..., None] > 1e-6, P / np.maximum(a[..., None], 1e-6), 0)
    im = np.dstack([np.clip(rgb, 0, 1) * 255 + 0.5, a * 255 + 0.5]).astype(np.uint8)
    cv2.imwrite(yol, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])


# ---------------------------------------------------------------- zaman çizelgesi
def zaman_kur(K):
    n = len(K)
    g = [k['giris'] for k in K]
    yakin_on = [i > 0 and g[i] - g[i - 1] < YAKIN for i in range(n)]
    yakin_ar = [i < n - 1 and g[i + 1] - g[i] < YAKIN for i in range(n)]
    yakin = [a or b for a, b in zip(yakin_on, yakin_ar)]
    Z = []
    for i, k in enumerate(K):
        bel = YAKIN_SURE if yakin[i] else BELIRME
        a0 = round(k['giris'] - ONCE, 3)
        a1 = round(a0 + bel, 3)
        b0 = max(k['okunus_sonu'] + PAY, a1 + EN_AZ)
        cek = YAKIN_SURE if yakin_ar[i] else CEKILME
        b1 = b0 + cek
        kisa = False
        if i < n - 1:
            L = round(K[i + 1]['giris'] - ONCE, 3)               # yenisi tam bu anda belirmeye başlar
            if b1 > L:
                kisa = True
                c = YAKIN_SURE if yakin_ar[i] else CEKILME_SIRADAKI
                b1 = L
                b0 = min(b0, L - c)
                b0 = max(b0, a1)
        b0, b1 = round(b0, 3), round(b1, 3)
        Z.append(dict(no=i + 1, mana=k['mana'], giris=k['giris'], a0=a0, a1=a1, b0=b0, b1=b1,
                      tam_sure=round(b0 - a1, 3), okunus_sonu=k['okunus_sonu'],
                      dosya=f'yazi/mana_{i + 1:02d}.png', yakin=yakin[i], siradakine_gore_kisaldi=kisa))
    # denetim: hiçbir an iki mana birlikte görünmez
    for z, y in zip(Z, Z[1:]):
        assert z['b1'] <= y['a0'] + 1e-9, (z, y)
    return Z


def yumusak(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def cikis(u, p=2.0):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** p


def mana_durum(z, t):
    """(örtücülük 0..1, dikey kayma px)"""
    if t <= z['a0'] or t >= z['b1']:
        return 0.0, 0.0
    if t < z['a1']:
        u = (t - z['a0']) / (z['a1'] - z['a0'])
        return cikis(u, 2.5), YUKSELME * (1 - cikis(u, 3.0))
    if t <= z['b0']:
        return 1.0, 0.0
    return 1.0 - yumusak((t - z['b0']) / (z['b1'] - z['b0'])), 0.0


# ---------------------------------------------------------------- çalışma anı (render)
_Z, _SPR, _KJ, _KSPR = None, {}, None, {}


def _zaman():
    global _Z
    if _Z is None:
        _Z = json.load(open(ZAMAN))
    return _Z


def _sprite_oku(yol):
    im = cv2.imread(yol, cv2.IMREAD_UNCHANGED)
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255.0
    A = im[..., 3]
    r = np.where(A.max(axis=1) > 0)[0]; c = np.where(A.max(axis=0) > 0)[0]
    y0, y1, x0, x1 = r[0], r[-1] + 1, c[0], c[-1] + 1
    A = A[y0:y1, x0:x1].copy()
    P = im[y0:y1, x0:x1, :3] * A[..., None]
    # dikey alt piksel kaydırma için üst/alta birer boş satır
    P = np.pad(P, ((1, 1), (0, 0), (0, 0))); A = np.pad(A, ((1, 1), (0, 0)))
    return P, A[..., None], int(x0), int(y0) - 1


def _bas(f, spr, k, dy):
    P, A, x0, y0 = spr
    if abs(dy) > 1e-4:
        iy = math.floor(dy); fr = dy - iy
        if fr > 1e-4:                                           # aşağı fr px: satır karışımı (önçarpımlı → doğru)
            P = P * (1 - fr) + np.concatenate([P[:1] * 0, P[:-1]]) * fr
            A = A * (1 - fr) + np.concatenate([A[:1] * 0, A[:-1]]) * fr
        y0 += iy
    h, w = A.shape[:2]
    ys, xs, ye, xe = max(0, y0), max(0, x0), min(f.shape[0], y0 + h), min(f.shape[1], x0 + w)
    if ye <= ys or xe <= xs:
        return f
    out = f.copy()
    bolge = out[ys:ye, xs:xe]
    p = P[ys - y0:ye - y0, xs - x0:xe - x0]; a = A[ys - y0:ye - y0, xs - x0:xe - x0]
    out[ys:ye, xs:xe] = p * k + bolge * (1 - a * k)
    return out


def yazi_bas(frame01, t_ses):
    """frame01: (1920,1080,3) float 0..1. O an ekrandaki manayı (en çok bir tane) alfa ile basar."""
    for z in _zaman():
        if z['a0'] < t_ses < z['b1']:
            k, dy = mana_durum(z, t_ses)
            if k <= 1e-4:
                return frame01
            if z['no'] not in _SPR:
                if len(_SPR) > 3:
                    _SPR.pop(next(iter(_SPR)))
                _SPR[z['no']] = _sprite_oku(os.path.join(W, z['dosya']))
            return _bas(frame01, _SPR[z['no']], k, dy)
    return frame01


def _kunye():
    global _KJ
    if _KJ is None:
        _KJ = json.load(open(os.path.join(YZ, 'kunye.json')))
    return _KJ


def kunye_bas(frame01, t_kapanis_bas, t, y_merkezleri=None):
    """Künye satırlarını sırayla yumuşakça belirtir: her satır 0,6 sn, başlangıçlar 0,35 sn arayla.
    y_merkezleri: 4 satırın ekrandaki optik merkez y'leri; None → kunye.json önerisi."""
    KJ = _kunye()
    ys = y_merkezleri if y_merkezleri is not None else KJ['oneri']['y_merkezleri']
    f = frame01
    for i, s in enumerate(KJ['satirlar']):
        u = (t - (t_kapanis_bas + i * KUNYE_ARA)) / KUNYE_SURE
        if u <= 0:
            continue
        k = yumusak(u); dy = KUNYE_YUKSELME * (1 - cikis(u, 3.0))
        if i not in _KSPR:
            P, A, x0, y0 = _sprite_oku(os.path.join(W, s['dosya']))
            _KSPR[i] = (P, A, x0, y0 - s['merkez_y'])             # y0: png'de merkeze göre
        P, A, x0, y0r = _KSPR[i]
        yf = ys[i] + y0r; yt = math.floor(yf)
        f = _bas(f, (P, A, x0, int(yt)), k, dy + (yf - yt))
    return f


# ---------------------------------------------------------------- üretim
def metrikler(R):
    """x-yüksekliği ve büyük harf yüksekliği (em) — mürekkepten."""
    ax, tx, _ = R['m_x']; aH, tH, _ = R['m_H']
    xh = (tx - murekkep_y(ax)[0]) / (80 * SS)
    ch = (tH - murekkep_y(aH)[0]) / (80 * SS)
    return xh, ch


def bolumler(metin):
    k = metin.split(' ')
    return [(' '.join(k[:i]), ' '.join(k[i:])) for i in range(1, len(k))]


def uret(kalinlik=KALINLIK, boy=BOY):
    os.makedirs(YZ, exist_ok=True); os.makedirs(os.path.join(W, 'cizimler'), exist_ok=True)
    K = json.load(open(KAPSAM))
    TOP = 150
    isler = [dict(id='m_x', html='x', size=80, weight=kalinlik, top=TOP), dict(id='m_H', html='H', size=80, weight=kalinlik, top=TOP)]
    for i, k in enumerate(K):
        m = tipografik(k['mana'])
        isler.append(dict(id=f'n{i}', html=html_satir(m), size=boy, weight=kalinlik, top=TOP))
        for j, (u, a) in enumerate(bolumler(m)):
            isler.append(dict(id=f'n{i}_{j}u', html=html_satir(u), size=boy, weight=kalinlik, top=TOP))
            isler.append(dict(id=f'n{i}_{j}a', html=html_satir(a), size=boy, weight=kalinlik, top=TOP))
    for i, (s, b) in enumerate(KUNYE):
        isler.append(dict(id=f'k{i}', html=html_satir(tipografik(s)), size=b, weight=kalinlik, top=TOP))
    glif = "â î û İ ı ş ğ ç ö ü ’ '"
    isler.append(dict(id='glif', html=glif, size=150, weight=kalinlik, top=60))
    isler.append(dict(id='glif2', html=html_satir(tipografik("Allah'ın nimetidir")), size=130, weight=kalinlik, top=80))
    isler.append(dict(id="glif3", html="dinî · sû-i · Şuâ · ığ · ÇÖÜĞ", size=104, weight=kalinlik, top=80))
    R = chromium_bas(isler)

    # glif denetimi: hiçbir satır sistem fontuna düşmesin
    sistem = {iid: f for iid, (_, _, f) in R.items() if any('SISTEM' in x for x in f)}
    if sistem:
        print('UYARI — sistem fontuna düşen glifler:', json.dumps(sistem, ensure_ascii=False, indent=1))
    fontlar = {}
    for _, (_, _, f) in R.items():
        for x, c in f.items():
            fontlar[x] = fontlar.get(x, 0) + c
    print('kullanılan fontlar:', json.dumps(fontlar, ensure_ascii=False))

    xh, ch = metrikler(R)
    c_em = (xh + ch) / 4.0                                # optik orta: tabandan (x + H)/4 em yukarıda
    print(f'x-yüksekliği {xh:.3f} em · büyük harf {ch:.3f} em · optik orta {c_em:.3f} em')
    taban = MERKEZ_Y + c_em * boy

    # ---- manalar
    rapor = []
    for i, k in enumerate(K):
        a2, t2, _ = R[f'n{i}']
        x0, x1 = murekkep_x(a2); gen = (x1 - x0) / SS
        tuval = np.zeros((FH * SS, FW * SS), np.float32)
        if gen <= MAKS_GEN or ' ' not in k['mana']:
            yerlestir(tuval, a2, t2, taban); satirlar = [tipografik(k['mana'])]; genler = [gen]
        else:
            en = None
            for j, (u, a) in enumerate(bolumler(tipografik(k['mana']))):
                gu = np.diff(murekkep_x(R[f'n{i}_{j}u'][0]))[0] / SS
                ga = np.diff(murekkep_x(R[f'n{i}_{j}a'][0]))[0] / SS
                skor = (max(gu, ga), abs(gu - ga))
                if en is None or skor < en[0]:
                    en = (skor, j, u, a, gu, ga)
            _, j, u, a, gu, ga = en
            yerlestir(tuval, *R[f'n{i}_{j}u'][:2], taban - SATIR_ARA * boy)
            yerlestir(tuval, *R[f'n{i}_{j}a'][:2], taban)
            satirlar = [u, a]; genler = [gu, ga]
        P, A = isle(tuval, boy)
        png_yaz(os.path.join(YZ, f'mana_{i + 1:02d}.png'), P, A)
        rapor.append((i + 1, satirlar, [round(x) for x in genler]))
    for r in rapor:
        print(f'mana_{r[0]:02d}: {" / ".join(r[1])}  genişlik {r[2]}')

    # ---- künye
    sat = []
    for i, (s, b) in enumerate(KUNYE):
        a2, t2, _ = R[f'k{i}']
        tuval = np.zeros((600 * SS, FW * SS), np.float32)
        yerlestir(tuval, a2, t2, 300)
        P, A = isle(tuval, b)
        r = np.where(A.max(axis=1) > 0.5 / 255)[0]
        y0, y1 = int(r[0]), int(r[-1]) + 1
        mrk = 300 - c_em * b - y0                             # optik merkez, png içinde
        png_yaz(os.path.join(YZ, f'kunye_{i + 1}.png'), P[y0:y1], A[y0:y1])
        sat.append(dict(dosya=f'yazi/kunye_{i + 1}.png', metin=s, boy_px=b, png_w=FW, png_h=y1 - y0,
                        merkez_y=round(mrk, 2), taban_y=round(300 - y0, 2)))
    ys = [KUNYE_VARSAYILAN_ILK]
    for d in KUNYE_ARALIK:
        ys.append(ys[-1] + d)
    ust = [430]
    for d in KUNYE_ARALIK:
        ust.append(ust[-1] + d)
    KJ = dict(
        satirlar=sat,
        aciklama="merkez_y: satırın optik merkezinin PNG içindeki y'si (taban çizgisinden (x+H)/4 em yukarıda). "
                 "Ekrana koyarken PNG'nin üstü = y_merkez - merkez_y. Yatayda PNG 1080 genişlikte, mürekkep ortalı.",
        oneri=dict(y_merkezleri=ys, merkez_aralari_px=list(KUNYE_ARALIK),
                   not_="Varsayılan: güvenli alanın alt-ortası (son satırın alt ucu < 1250). Kapanış görselinde orası "
                        "kalabalıksa üst seçenek: y_merkezleri_ust. Satır aralıkları korunarak blok kaydırılır.",
                   y_merkezleri_ust=ust),
        animasyon=dict(satir_suresi=KUNYE_SURE, satir_arasi=KUNYE_ARA, yukselme_px=KUNYE_YUKSELME))
    json.dump(KJ, open(os.path.join(YZ, 'kunye.json'), 'w'), ensure_ascii=False, indent=1)

    # ---- zaman
    Z = zaman_kur(K)
    if os.path.exists(ZAMAN): Z = json.load(open(ZAMAN))      # var olan çizelge korunur: 13. ve 16. mananın bitişi sahne sonuna göre elle kısaltıldı
    else: json.dump(Z, open(ZAMAN, 'w'), ensure_ascii=False, indent=1)

    # ---- glif görseli
    gl = []
    for iid in ('glif', 'glif2', 'glif3'):
        a2, _, _ = R[iid]
        y0, y1 = murekkep_y(a2)
        g = indir(a2[max(0, y0 - 40):y1 + 40])
        gl.append(g)
    G = np.vstack(gl)
    im = np.dstack([np.full_like(G, 0x2A / 255), np.full_like(G, 0x24 / 255), np.full_like(G, 0x1E / 255)])
    im = im * (1 - G[..., None]) + FILDISI * G[..., None]
    cv2.imwrite(os.path.join(W, 'cizimler', 'yazi_glif.png'), cv2.cvtColor((im * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    return Z


def test_gorseli(nolar, yol=os.path.join(W, 'cizimler', 'yazi_test.png'), zeminler=('#6E5236', '#A6D4EE'), y_ara=(930, 1400)):
    global _Z, _SPR
    _Z, _SPR = None, {}
    Z = {z['no']: z for z in _zaman()}
    sat = []
    for no in nolar:
        z = Z[no]; tm = (z['a1'] + z['b0']) / 2
        satir = []
        for hx in zeminler:
            c = np.array([int(hx[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
            f = np.ones((FH, FW, 3), np.float32) * c
            f = yazi_bas(f, tm)
            satir.append(f[y_ara[0]:y_ara[1]])
        sat.append(np.hstack(satir))
    im = np.vstack(sat)
    cv2.imwrite(yol, cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    return yol


if __name__ == '__main__':
    Z = uret()
    print(f"{'no':>2}  {'mana':26} {'a0':>8} {'a1':>8} {'b0':>8} {'b1':>8} {'tam':>6}")
    for z in Z:
        print(f"{z['no']:>2}  {z['mana']:26} {z['a0']:8.3f} {z['a1']:8.3f} {z['b0']:8.3f} {z['b1']:8.3f} {z['tam_sure']:6.3f}"
              + ('  <0,5 sn!' if z['tam_sure'] < 0.5 else ''))
    print(test_gorseli([16, 15, 14]))
