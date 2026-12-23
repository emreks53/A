import json
K=json.load(open('kelimeler.json'))
OFF=0.5
# (ilk idx, son idx, mana, yukarı kelimeler: 'ALL' ya da kelime listesi)
M=[(2,2,"kulluk",None),(3,5,"sonra verilecek ödülün başlangıcı",None),(8,10,"önceki nimetin sonucudur",None),
(19,19,"kullukla",None),(20,20,"görevliyiz",None),(24,25,"bütünüyle iyilik",None),(27,27,"varlığı",None),
(30,31,"sonsuz büyüklük sahibi Yaratıcı","ALL"),(37,37,"rızık veren","ALL"),(40,40,"yiyecekleri",None),
(42,43,"nimet sofrası",None),(70,71,"yeryüzü",None),(75,76,"nimet sofrasını",None),
(91,94,"görünen ve görünmeyen âlem",None),(98,99,"nimet sofrası",None),(101,102,"insanlık midesinin",None),
(119,120,"beslenen",None),(122,123,"en büyük insanlık",None),(130,131,"yaratılmışlar dairesi",None),
(134,135,"Allah'ın güzel isimleri",["Allah'ın"]),(137,138,"kutsal sıfatlarının",None),(140,140,"kapsayan",None),
(142,147,"nimet, mutluluk ve lezzet sofrası",None),(149,149,"açmıştır",None),(158,159,"sonsuz",None),
(161,166,"nimet, mutluluk ve lezzet sofrası",None)]
out=[]
for a,b,m,up in M:
    s=K[a]['s']+OFF; e=K[b]['e']+OFF
    out.append(dict(giris=round(s,3),bitis_ifade=round(e,3),mana=m,yukari=up,kelime=' '.join(K[i]['w'] for i in range(a,b+1))))
# zamanlama
for i,o in enumerate(out):
    fin=0.20; fout=0.35            # belirme girişten 0,1 sn önce başlar, 0,2 sn'de biter (kelime duyulduğunda ~%75 görünür, +0,1 sn'de tam)
    nxt=out[i+1]['giris'] if i+1<len(out) else 1e9
    prv=out[i-1] if i>0 else None
    close_next = nxt-o['giris']<1.0
    close_prev = prv and o['giris']-prv['giris']<1.0
    if close_next or close_prev: fin=0.1
    o['a0']=round(o['giris']-0.1,3); o['a1']=round(o['a0']+fin,3)  # tam görünür an
    end=max(o['bitis_ifade']+1.2,o['giris']+1.6)
    # sonraki mana belirmeden önce çekil
    nx0=nxt-0.1
    if end+fout>nx0:
        fo=0.1 if close_next else 0.15
        o['b1']=round(nx0-0.005,3); o['b0']=round(o['b1']-fo,3)
    else:
        o['b0']=round(end,3); o['b1']=round(end+fout,3)
    # iki tekil istisna (son denetim): 1,6 sn alt sınırı korunur
    if o['mana']=='görevliyiz': o['b0'],o['b1']=round(o['giris']+1.6,3),round(o['giris']+1.85,3)      # C'nin bedenlenmesi belirginleşirken çekilmiş olsun
    if o['mana'].startswith('sonsuz büyüklük'): o['b0'],o['b1']=round(o['giris']+1.63,3),19.95         # 20.0'da ekmek gelmeden çekilsin
    o['gorunur']=round(o['b0']-o['a1'],2)
json.dump(out,open('manalar.json','w'),ensure_ascii=False,indent=1)
for o in out: print(f"{o['giris']:6.2f} {o['a0']:6.2f}-{o['a1']:6.2f} .. {o['b0']:6.2f}-{o['b1']:6.2f} tam={o['gorunur']:4.2f} {o['mana']}")
