# Yeni boyama kiti (2026-12-23) — bütün planlar bununla kurulur. Eski boya.py/ogeler.py/dunya.py yalnız figür kütüphaneleri ve kuşlar için.
W = /tmp/claude-0/s/070624501087/scratchpad/w. Komutlar W içinde.

## firca.py — damga motoru
`Tv(x0,y0,x1,y1,olcek,seed)` dünya koordinatlı saydam tuval. `tv.dab(tip, x,y, l, w=None, th=0, renk=|c0=,c1=, kil=.1, al=1, piv=(.5,.5), maske=None, atop=False)`:
diziler alır, sırayla basar (önce gelen alta). l = boy (yerel x), w = en, th = açı (radyan). c0/c1 = damganın koyu/açık tarafı.
Damgalar: yassi (düz kıl fırça), kuru (kuru fırça), leke, yaprak (yaprak kümesi), ince (seyrek yapraklar), yapraktek, petal, cicek (5 yapraklı), cicekkume (sık çiçek), ot / otseyrek (tutam, piv=(.5,.97) ile kökünden), agacik/cam (uzak ağaç), tas.
`tv.poli(P)` maske; `tv.doldur(maske, renk)`; `tv.kirp(maske)`; `ramp(v 0..1, renkler)`; `gur(x,y,olcek,seed,oktav)` gürültü −1..1; `egri(P,n)` Catmull; `hx`, `kar` renk; `ss` smoothstep; ISIK sağ üst.
## doga.py — ressamlar (hepsi tv üstüne) — paletler IKLIM['gunes'|'yagmur'|'firtina'] (gok,bulut,dag1,dag2,orman,pus,cayir,cicek,yaprak,kabuk,su,suisik,guz,guzyaprak,tas)
gok, bulut(tv,K,taban,P) + bulut_kume(cx,taban,g,h,seed,n), dag, orman, cayir(tv,ust,alt,P,y_ufuk,k,seed,golge,yol,...,petal,cicek,R), nehir(tv,ust,alt,kaynak,P,sik=2.1), guz_kir (sonbahar kırı), guz_agaci, cali, kaya, on_ot, tac(tv,K,ramp,boy,tip) (hacimli taç; K=[(cx,cy,rx,ry,z)]), dal(tv,P,w0,w1,ramp) (kabuklu dal/gövde), dallan (çıplak ağaç iskeleti), yaprak_sac, genclik_dallari / genclik_taci(tv,X,Y,s,P,'arka'|'on') (gençlik ağacı; yerel kök (0,0), boy ~530·s, taç eni ~620·s; küme listeleri KUME_ARKA/ORTA/ON).
Kenar fonksiyonu: `kenar_fn([(x,y),...])`.
## kat.py — `kat(ad, fn(tv), kutu, olcek, seed, par, anim, warp, gorunur, ton)` katmanı bir kez boyar, cache2/<ad>.png'de saklar (kod değişince dosyayı SİL). olcek ≥ en büyük kamera zumu × 1.1.
Hareket alanları (warp): `agac_warp(kok, boy, gen, hisirti, faz, ani)`, `cayir_warp(y_ufuk,k,ani)`, `su_warp(ust_y,k)`, `govde_warp(kok,boy,gen,faz,hiz,ani)`; `esinti(t, ani)` ani=[(t0,güç,süre)]. `ton(t)->(r,g,b)` katman renk çarpanı. `duzle(L,kutu,olcek)` -> (resim, örnekleyici) nehir yansıması için.
## motor.py — Plan(ad,T0,T1,L,Kamera(fn)), fn(t)->(cx,cy,z); katman ekrandaki yeri: eff = ref + (c−ref)·par, ekran = (dünya−eff)·z + (540,960). anim(t)->dict(dx,dy,rot,px,py,sx,sy,alpha).
L içinde ('parcacik', fn(t)->[(örnek,t)]) ve ('cizim', fn(F,t,cam)) olabilir. son_islem=fn(F,t,cam)->F renk iklimi.
## parca.py — dokulen(tip,renkler,t,kaynak,zemin,oran,demet,...) süzülen yaprak; yagmur(siddet) -> ('cizim', yagmur(...)); halkalar, isilti, kelebek, Yer/Par (tek sprite).
## dunya_a.py — SET A: uzak(ik,ani), karsi(ik,ani), irmak(ik,katmanlar), beri(ik,ani), cerceve(ik,ani,yaprak,ot). Referans planlar: planlar/p01.py, p01b.py.
## Kare: `python3 kare.py p02 10 14.2 --serit 540` → cizimler/p02_serit.jpg (yan yana; önce buna bak); tam boy: --serit'siz. --yazi mana yazısı, --rehber güvenli alan (sarı) + mana bandı (mor).
