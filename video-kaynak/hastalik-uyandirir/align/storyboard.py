# STORYBOARD.md'yi tazeler: sahne sınırları scenes/index.js'ten, kelime zamanları ve anlamlar timing.json'dan okunur;
# her sahnenin "Görsel" açıklaması mevcut STORYBOARD.md'de elle tutulur ve korunur.
# Kullanım (proje kökünde): python3 align/storyboard.py
import json, re, subprocess
tm = json.load(open('timing.json'))
gl = tm['glosses']
scenes = json.loads(subprocess.check_output(['node', '-e', "console.log(JSON.stringify(require('./scenes/index').LIST.map(s=>({id:s.id,start:s.start,end:s.end,title:s.title}))))"]))
old = open('STORYBOARD.md').read()
desc = {m.group(1): m.group(2).strip() for m in re.finditer(r"\n## (s\d\d) — .*?\*\*Görsel:\*\* (.*?)(?=\n## |\Z)", old, re.S)}
out = ['# Senaryo ve zamanlama\n', 'Zamanlar küresel saniyedir (ses kaydındaki kelimenin ilk harfi, ±0.03 sn). Anlam (gloss) satırları motor tarafından çizilir. Bağlayıcı kurallar: VIDEO-KURALLARI.md.\n']
for sc in scenes:
    sid, a, b, txt = sc['id'], sc['start'], sc['end'], sc['title']
    words = [w for w in tm['words'] if a - 0.05 <= w['s'] < b] if sid != 's27' else []
    g = [x for x in gl if a <= x['t'] < b]
    out.append(f"\n## {sid} — {a:.2f}–{b:.2f} sn\n**Metin:** {txt}\n")
    if words: out.append('**Kelimeler:** ' + ', '.join(f"{w['orig'].strip(',.:!\"')} {w['s']:.2f}" for w in words) + '\n')
    if g: out.append('\n**Ekranda çıkacak anlamlar (motor çizer):** ' + ', '.join(f"\"{x['text']}\" {x['t']:.2f}" for x in g) + '\n')
    out.append('\n**Görsel:** ' + desc.get(sid, '(açıklama yok)') + '\n')
open('STORYBOARD.md', 'w').write('\n'.join(out))
print('STORYBOARD.md güncellendi:', len(scenes), 'sahne')
