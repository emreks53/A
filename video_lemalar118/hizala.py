# hizala.py — kullanım: python3 hizala.py SES_DOSYASI okunus.txt kelimeler.json
import sys, json, re, subprocess
import numpy as np, torch, torchaudio

ses, metin_yolu, cikti = sys.argv[1:4]
SR = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', ses, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()
x /= max(1e-6, float(np.abs(x).max()))

TR = str.maketrans({'ç': 'c', 'ş': 's', 'ğ': 'g', 'ı': 'i', 'ö': 'o', 'ü': 'u', 'â': 'a', 'î': 'i', 'û': 'u',
                    'ê': 'e', 'ô': 'o', 'İ': 'i', 'I': 'i', 'Ç': 'c', 'Ş': 's', 'Ğ': 'g', 'Ö': 'o', 'Ü': 'u',
                    'Â': 'a', 'Î': 'i', 'Û': 'u'})
kelimeler = []                                  # (metindeki kelime, hizalanan harfler)
for w in open(metin_yolu, encoding='utf-8').read().split():
    harf = re.sub(r'[^a-z]', '', w.translate(TR).lower())
    if harf:
        kelimeler.append((w, harf))

bundle = torchaudio.pipelines.MMS_FA
model = bundle.get_model(with_star=False, dl_kwargs={'progress': False}).eval()   # ilerleme çubuğu çıktıyı boğar
sozluk = bundle.get_dict(star=None)

PEN, KEN = 40 * SR, 2 * SR                      # uzun kayıtlar için 40 sn'lik pencereler, 2 sn bindirme
parcalar, bas = [], 0
with torch.inference_mode():
    while bas < len(x):
        a, b = max(0, bas - KEN), min(len(x), bas + PEN + KEN)
        em, _ = model(torch.from_numpy(x[a:b])[None])
        em = torch.log_softmax(em[0], -1)
        oran = em.shape[0] / (b - a)
        i0 = int(round((bas - a) * oran))
        i1 = em.shape[0] if b == len(x) else int(round((bas + PEN - a) * oran))
        parcalar.append(em[i0:i1])
        bas += PEN
em = torch.cat(parcalar)[None]
kare_sn = len(x) / SR / em.shape[1]

hedef = torch.tensor([[sozluk[c] for _, h in kelimeler for c in h]], dtype=torch.int32)
yol, skor = torchaudio.functional.forced_align(em, hedef, blank=0)
dilim = torchaudio.functional.merge_tokens(yol[0], skor[0].exp())

n = int(0.02 * SR)
rms = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same') + 1e-12)
esik = np.percentile(rms, 75) * 10 ** (-30 / 20)

out, k = [], 0
for i, (w, h) in enumerate(kelimeler):
    d = dilim[k:k + len(h)]; k += len(h)
    s, e = d[0].start * kare_sn, d[-1].end * kare_sn
    p = float(np.mean([t.score for t in d]))
    uyari = []
    if p < 0.35: uyari.append('düşük güven')
    if e - s > 1.8: uyari.append('çok uzun')
    if rms[int(s * SR):max(int(s * SR) + 1, int(e * SR))].mean() < esik: uyari.append('sessizliğe oturmuş')
    out.append(dict(i=i, w=w, s=round(s, 3), e=round(e, 3), p=round(p, 2), **({'uyari': uyari} if uyari else {})))
json.dump(out, open(cikti, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for o in out:
    print(f"{o['i']:3d} {o['s']:7.2f} {o['e']:7.2f} {o['p']:.2f} {o['w']}" + ('   <-- ' + ', '.join(o['uyari']) if 'uyari' in o else ''))
