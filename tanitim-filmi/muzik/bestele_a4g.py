#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bestele.py  --  "Kenz" marka filmi icin ozgun muzik, yorum A5g = A4g ("guclu": motivasyon basi one) + A5 ile AYNI yeni BITIS (56.25 - 71.5 s)
====================================================================================================================
DEPO NOTU
  Bu dosya depodaki kopyadir (tanitim-filmi/muzik/bestele_a4g.py).  Calisma dizinindeki ozgun betikten farki yalnizca dosya
  yollari, varsayilan cikti dizini ve bu aciklamadir; ses ureten kod aynidir ve bu kopyanin da ayni md5'i urettigi
  dogrulanmistir.  Asagida "bestele.py", "A4g/muzik.wav" ve "betigin yani" denen yerler burada sirasiyla bestele_a4g.py,
  a4g/muzik.wav ve a4g/ dizinidir; "rapor.md" burada rapor_a4g.md dosyasidir.  A4 (musteriye ilk gonderilen kayit) ayni
  dizindeki bestele.py -> muzik.wav dosyasidir.  A4g de musteriye KARSILASTIRMA icin gonderildi (3.12.2026); hangisinin
  kalacagina musteri dinleyerek karar verecek.
  Dis dosyalar: `bash kaynak_indir.sh` ve `apt install fluidsynth fluid-soundfont-gm`.  Asagida adi gecen _qa/ ve _is/
  calisma dizininde kalmistir; depodaki olcum betikleri olcum/ altindadir (bagimsiz son olcum).

DURUM (A5g: A4g + yeni bitis; henuz gonderilmedi.  A4g kaydi (md5 83317b6795c98df478829379ddff382b) DEGISMEDEN durur)
  Bu betik A5g/muzik.wav dosyasini bayt bayt uretir (cizim: python3 bestele_a4g.py --cikti A5g):
      md5 92c288efbaf08c985f3e328a363a536e     (bos onbellekten de dolu onbellekten de; kosullari "BAGIMLILIKLAR"da)
      72.5 s = 3 480 000 ornek, 48 kHz, stereo, 24 bit PCM; -16.00 LUFS; gercek tepe -1.98 dBFS (teslim siniri <= -1.5);
      71.5 s'den sonra sayisal sessizlik.
  Bu dosyada nota / seviye / suzgec / rastgele dizi degistiren her sey FARKLI bir kayit uretir.  Betik bunu kendisi soyler
  (cizimden sonra md5'i yazar) ve yerindeki A5g/muzik.wav dosyasinin ustune farkli bir cizim YAZMAZ (bkz. CALISTIRMA).
  KIMSE DINLEMEDI: besteci (Claude) duyamaz.  Parca kurularak yazildi ve yalnizca OLCULEREK dogrulandi (bagimsiz denetimin
  betikleri _qa/ altinda: m2_bass.py, m2b_bass_detail.py, m3_drive.py, m8_extra.py ...).  Sayilar, verilemeyen hedefler ve
  bilinen zayifliklar: rapor.md.

A4g'DE DEGISEN (A4'e gore)
  Musterinin sozu "asiri" idi ve film cogu kez once telefon hoparlorunde duyulur (200 Hz altini neredeyse hic vermez).
  Nota, armoni, tema, tempo, calgilar, salon, kart / logo bolumu ve butun isaret zamanlari A4 ile AYNI; calgi eklenmedi,
  vurmali eklenmedi.  Degisen yalnizca "nabiz" sesinin seviyesi, parlakligi, artikulasyonu ve buyume egrisi ile miksin
  dengede kalmasi icin gereken karsi hamleler:
  * cello katmani (220 Hz ustu: telefonun da duydugu kisim) olcu olcu +2.0 ... +7.4 dB (NABIZ_YAY_EK); sentez govdesi
    -1.0 ... +2.0 dB (NABIZ_GOVDE_EK).
  * "isirik" (NABIZ_ISIRIK_*): her notanin basinda notayi izleyen suzgec daha ACIK baslar (temel frekansin 7 kati, akorun
    beslisinde 4.5 kati; en cok 2.4 kHz) ve 60 ms sabitiyle A4'teki yuvarlak tinisina kapanir (ayni suzgec yapisi: faz
    uyumlu).  Isirigin mutlak seviyesi olcu icinde vurus ustu notalarda ve onaltilik kosularda aynidir; vurus DISI
    sekizliklerde 2.5 - 4.8 dB geridedir (NABIZ_ISIRIK_ZAYIF: vurus hiyerarsisi kalsin; olculen vurgu derinligi
    3.1 / 3.0 / 3.6 dB, A4'te 5.4 / 3.9 / 5.1); oktav ciftlerinde 3 dB geride (tepe degeri sinirlayiciyi zorlamasin).
  * uzun notalarda atak kisaldi: 30 / 26 / 22 / 16 ms -> 24 / 21 / 18 / 15 ms (NABIZ_ATAK); onaltilik 12 ms ayni.
  * karsi hamleler (KARSI; olcu 6 / 10 / 14'ten itibaren): tema +0.5 ... +1.8 dB (teslim dosyasinda A4'teki seviyesinin
    0.3 dB icinde kalir), pedler -0.5 / -1, bas halesi -1 / -1.5, tutulan kontrbas -0.5 / -1, sol el ve ust motor
    -0.5 / -1, arp + piyano + synth tus -0.5, tiz yaylilar -0.5, derin sinusler +0.5 / +0.7 (ana fader dususunu kismen
    geri alir).
  * ana fader (ANA) yeniden kalibre edildi: olcu olcu ses yuksekligi A4 ile ayni (+-0.03 LU) -> master kazanci, kartlar,
    logo ve varis A4'teki seviyede (0.05 dB icinde); 57.5 s hala filmin en yuksek ani.
  * tani: --govde ile sinirlayicinin olcu olcu kazanc azaltmasi _sinir.json dosyasina yazilir (sesi etkilemez).
  Asagidaki "A4'te eklenen / degisen" bolumu A4'un kendi aciklamasidir ve A4g icin de gecerlidir (oradaki olcum sayilari
  A4'e aittir; A4g'nin sayilari rapor.md'de).

A5g'DE DEGISEN (A4g'ye gore)  --  yalnizca BITIS (56.25 - 71.5 s).  Sayilar, once / sonra tablolari, zayif noktalar: rapor_a5.md
  Musterinin sozu: "gorseller bittiginde acik renk arka plana gecis anindaki ses efekti ve harflerin cikarken ki ses efektleri
  daha guzel olsun.  Motivasyon ve epik karisimi."  56.25 s'den onceki montaj DEGISMEDI (teslim dosyasinda A4g ile tek bir
  sabit kazanc farkiyla ayni; kazanc farki 0.01 dB'den kucuk: olculdu).  Tempo, izgara, isaret zamanlari, Mi major ayni.
  Bitisin kodu A5 (bestele.py) ve A5g'de (bestele_a4g.py) SATIR SATIR AYNI; iki betigin farki A4 / A4g farkinin aynisi.
  * GIRIS (56.25 - 57.5): montajin ALTINDA yukselen arp arpeji (Si major: Si3 Fa#4 Si4 Re#5 Fa#5 Si5 Re#6; Mi ve La yok) ve
    bas davulu tremolosu (kresendo).  Ikisi de vurustan 20 ms once kapanir: varis vurusunun keskinligi A4g'teki gibi.
  * VARIS (57.5): tutti ve bas katmanlari AYNI.  Ustune: vurustan 1.7 s sonra doruga varan, tuttinin FAZINDA giren korno (Mi4
    Sol#4 Si4) + saf ped / yayli (Mi5 Sol#5 Si5) "cicegi" (onarimdan once 0.9 s'de doruk); yukari dokulen arp + piyano arpeji (Mi4 Si4 Fa#5 Si5 Mi6 Sol#6 Si6, her nota bir oncekinden hafif);
    60 s'ye kadar suren yumusak yatak (korno Mi4 Si4 + ped Fa#5): sessizlik yerine nefes.  Varis hala filmin en yuksek ani.
  * SOZLER (60.0 / 61.25 / 62.5): uc ayri ton yerine bir CUMLE: La - Si - Do#m7, bas La2 - Si2 - Do#3 yukselir, ust ses
    Do#5 - Re#5 - Mi5.  Her soz = piyano akoru + arp (ust ses tam isarette, ic sesler 24 ms arayla acilir) + sicak tus
    govdesi + cekilen ve tutulan bas + vurusa CEVAP veren korno / yayli / ped kabarmasi; her soz bir oncekinden guclu.
  * ISARET (64.0): vurgusuz dominant kabarmasi (La/Si: bas Si2, korno Mi4 La4, saf ped Do#5 Mi5) + yukselen arp figuru;
    65.0'daki ilk harfe dogru buyur.
  * HARFLER (65.0 / 65.625 / 66.25 / 66.875): imza motifi (Mi4 Si4 Fa#5 Sol#5) AYNI ve ustte.  Eklenen: alt oktav cifti,
    cizgiyi tasiyan korno / saf ped, Mi pedali ustunde I - IV - V - I armonisi (yuvarlak ped), her harfte yumusak timpani
    dokunusu; her harf bir oncekinden guclu.
  * SON AKOR (67.5): acik besli yerine dolu, sicak Mi major (kok durumu: Mi2 | korno Mi3 Si3 Mi4 | ped Si4 Mi5 Sol#5 Si5 Mi6):
    piyano + yukari kirilan arp, kontrbas + Mi1 sinus, timpani + derin bas davulu; vurustan sonra 0.45 s kabarir, 3.5 s'de
    soner; 71.5 s'den sonra sayisal sessizlik.
  * FAZ: ayni perdede birlikte calan arp / piyano / tus govdesi artik AYNI FAZDA (tel_es, tus_es; montajdaki M1 onarimiyla
    ayni yontem).  A4g'te imza motifinde tus govdesi ornekleri 2.5 - 4.4 dB goturuyordu (olculdu); harfler artik ayni
    yukseklikte daha dolu ve daha yuvarlak (harflerde 2-6 kHz enerji payi % 3.6 -> % 0.9).
  * ONARIM (bagimsiz olcumun buldugu kusurlar; kusur / sebep / degisiklik / sonraki olcum: rapor_a5.md, "Onarim" bolumu).
    Ilke: ayni perdeyi calan katmanlar AYNI FAZDA ve AYNI FREKANSTA girer (ped_es, korno_es: referans kanalda o anda calanin
    fazi + frekansi olculur), cekilen ses ONCE yerlesir, ayni perdenin katmanlari AYNI YANDA durur.
    - Harf 3 / 4: cizgiyi yayli toplulugu yerine motifin fazinda saf ped tasir.  Motifin Fa#5'i (740 Hz) dusus cizgisinin 18 dB
      (mono 38 dB) altina, harf 4'te Si4 31 dB altina gidiyordu; simdi en cok 2.9 / 4.2 dB (A4: 0.5 / 1.4 dB).
    - Isaret: Do#5 / Mi5'i arp figurunun fazinda saf ped tasir (Do#5 30 dB gidiyordu; simdi < 1 dB).
    - Varis cicegi A4'un tutulan seslerinin fazinda girer; yatak 60.0'a kadar tasir (58.5 - 60 s ortalamasi A4'ten +1.95 LU,
      onceki +0.77; ilk sozden onceki 400 ms -25.7 LUFS, onceki -30.2).
    - Son akor ve ilk soz A4 kadar genis (pan perdeye gore; yan / orta -10.4 dB, A4 -10.6; onceki -15.3).  Son akorun pedleri
      cinlayan motifin frekansini uzun pencereyle izler; pes kornolar yalnizca temel + hafif 2. kismi ses.
    - Sozlerin tutulan sesleri yuvarlak egriyle 1 - 2 dB daha uzun tasir: bitisin butunlesik yuksekligi, dolayisiyla montajin
      master kazanci A4'unkiyle ayni kalir (fark 0.005 dB'den kucuk; montaj artigi sinyalin 83 dB'den fazla altinda).
  * Yeni notalar 's_' ile baslayan ayri ornek calgilarindan gelir; eski calgilarin fluidsynth'e giden nota listesi
    degismedigi icin montajin ornekleri bayt bayt ayni basilir.  Giris / varis katmanlarinin sol - sag dengesi DENGE_SON ile
    ayarli: master'in denge egrisi, dolayisiyla montaj degismez.
  Asagidaki bolumler A4g'un kendi aciklamasidir; bitis disinda A5g icin de gecerlidir (oradaki "kart tonlari" artik
  yukaridaki soz jestleridir; olcum sayilari A4g'e aittir).

PARCA
  96 BPM (vurus 0.625 s, olcu 2.5 s); Do# minor -> Mi major.  Montaj olcu 1-23 (0 - 57.5 s); 57.5 s'de VARIS (Mi major,
  kok durumu); kart tonlari 60.0 / 61.25 / 62.5 s; logo notalari 65.0 / 65.625 / 66.25 / 66.875 s; son akor 67.5 s.
  A3 (musterinin sectigi yorum: bestele_A3_ham.py -> muzik_A3_ham.wav; bu iki dosya DEGISTIRILMEZ): kornolar ve sicak
  yaylilar, yuvarlak analog synth pedleri, arp + yumusak piyano + synth tus "motor", bes katmanli bas temeli ve gercek,
  soylenebilir bir tema.  A4'te tema, armoni, calgilar, salon, form ve butun isaret zamanlari A3 ile AYNI.
  ORG YOK: kilise orgu, boru orgu, cekmeceli org, harmonyum, koro ya da org benzeri hicbir ses kullanilmadi.
  Davul seti yok: vurmali olarak yalnizca varista (57.5 s) TEK bir yumusak vurus var (orkestra bas davulu ornegi, 110 Hz
  ustu suzulur + sentez derin vurus); ikisi de A3'te vardi.

A4'te eklenen / degisen (sayilar: rapor.md)
  * YENI SES "nabiz" (motivasyon basi; musterinin istegi: "alt notada asiri motivasyon verici bir nota ... bastan sona
    dogru motive hissi artan"): NABIZ verisi (bolum 2).  Olcu 1'den itibaren var; alti kademede sikilasir (olcu basina
    1 -> 2 -> 4 -> 8 baslangic, son alti olcude 8 - 8 - 8 - 9 - 10 - 12: oktav ciftleri ve auftaktlar), yukselir ve
    parlaklasir; 57.5 s'de Mi'ye iner ve durur.  Iki katman:
      - cello ornekleri (GeneralUser GS "Cello", kisa marcato; 220 Hz ustu, her notada yalnizca 1.-4. armonikler:
        sert ust armonikler suzulur; 110 Hz altindaki notalari bir oktav ustten ciftler),
      - sentez govde (tam armonik, <= 520 Hz; her kismi ses, nota basinda miksin o frekanstaki fazina HIZALI baslar;
        sikistirici / ducking yok).  Amac surdurulen baslarla iptallesmemesi; olcum: 116 notanin 114'unde temel frekansta
        miks artiyor, 2'sinde azaliyor (olcu 13 ve 22'de birer La3), nota icinde de kisa sureli kismi zayiflamalar var
        (rapor.md, zayifliklar).
  * BITIRIS TURU (bagimsiz denetimden sonra; durum B2): cello katmani yeniden kuruldu (ses artik govdenin ustunde de
    izlenir: 150 Hz ustunde mikse kattigi olcu 14-17'de +1.0 LU, 18-21'de +1.5 LU, 22-23'te +1.7 LU); olcu 18'deki dusus
    kuculdu (denetimin bilesik gostergesi -0.58 -> -0.02); son uc olcu baslangic sayisi ve ses bolgesiyle tirmanmayi
    surdurur (9 - 10 - 12 baslangic; en tiz nota Do#4 - Mi4 - Fa#4); vuruslar arasi vurgu derinligi geri geldi (3.9 -
    5.4 dB); varis akorunda Mi6 one alindi (tek osilator) ve inis notasina sentez govdesi eklendi; ana seviye egrisi
    A3'un olcu olcu yukselisine kalibre edildi (ANA adimlari <= 0.95 dB); son akor ve logo A3 ile ayni, kartlar
    0.2 dB icinde.
  * M1: motorun synth tus govdesi artik rastgele fazli degil, ayni notanin arp + piyano ornegine faz-hizali.
  * M2: acilista (olcu 1-5) gercek tel ornekleri (arp + piyano) one alindi: olcu 2-5'te synth tusun ses yuksekligi
    payi %67 -> %28, ornek katmanlarinin %13 -> %25 (synth tus hala en buyuk tek katman).
  * M3: varis akoru kararmiyor (ust yaylilar, parlak ped, Mi6 one); S1: akorun birakmasi kademeli.

HIBRIT YONTEM
  * GERCEK KAYITLI calgi ornekleri: fluidsynth + SoundFont (banka:program)
        FluidR3_GM.sf2           : 0:48 Strings, 0:60 French Horns, 0:43 Contrabass, 0:0 Yamaha Grand Piano
        gu.sf2 (GeneralUser GS)  : 0:48 Fast Strings, 0:60 French Horns, 1:60 Solo French Horn, 0:46 Orchestral Harp,
                                   0:0 Grand Piano, 0:42 Cello
    ve VSCO-2-CE'den tek bir orkestra bas davulu vurusu (kaynak/BDrumNewhit_v3_rr1_Sum.wav).
  * Ornekler "nota bankasi" olarak tek tek KURU basilir (yanki / koro kapali), akordu olculup pitch-bend ile
    duzeltilir, seviyesi esitlenir; sonra numpy'de ORNEK HASSASIYETINDE izgaraya yerlestirilir ve her notaya
    seviye / parlaklik / zarf islenir. Ayni olaylar calgi basina bir MIDI dosyasi olarak da yazilir (midi/).
  * Bas katmanlari 2-4 (saf sinus), pedler, tus govdeleri ve nabiz govdesi numpy'de sentezlenir (tam armonik, ortusmesiz).
  * Miks, konser salonu yankisi (kendi durtu yanitim) ve master numpy / scipy.

BAGIMLILIKLAR  (uc dis dosya; biri eksikse betik dosyanin adini ve nereden alinacagini soyleyip DURUR)
  1) FluidR3_GM.sf2     148 398 306 bayt   md5 af289497caf8c76d97fdc67ec8409f05
        Lisans : MIT ("Licensed under the MIT License": dosyanin INFO alaninda; tam metin Debian paketinin
                 /usr/share/doc/fluid-soundfont-gm/copyright dosyasinda).  (c) Frank Wen 2000-2002, 2008; Toby Smithe 2008.
        Kaynak : Debian / Ubuntu paketi fluid-soundfont-gm 3.1-5.3  ->  apt install fluid-soundfont-gm
                 (/usr/share/sounds/sf2/FluidR3_GM.sf2)
  2) gu.sf2             32 319 396 bayt    md5 bfe69fe5b2702ef7c12c44bd0d34f8f1
        = GeneralUser GS 2.0.3 BETA, S. Christian Collins (dosyanin INFO alani; olusturma tarihi 15.10.2024).
        Lisans : "GeneralUser GS License v2.0": muzik yapiminda, ticari isler dahil, kisitsiz kullanim.  Metin dosyanin
                 INFO/ICMT alaninda gomulu; diskte AYRI bir lisans dosyasi yok.  Yazarin kendi notu: bazi orneklerin
                 kokeninden %100 emin degil (bugune dek sikayet almamis).
        Kaynak : https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2
                 (yazarin GitHub deposu; 3.12.2026'da indirilen dosya yukaridaki md5 ile bayt bayt ayni).  gu.sf2 adiyla
                 kaydedilir: kaynak_indir.sh bunu yapar ve md5'i denetler.  Yazarin sitesi: http://www.schristiancollins.com
  3) kaynak/BDrumNewhit_v3_rr1_Sum.wav    367 124 bayt   md5 eadf241dd061a61d335b08d7499df53e  (44.1 kHz, 16 bit, stereo)
        Lisans : CC0 1.0 Universal (kaynak/LICENSE: VSCO-2-CE deposunun LICENSE dosyasi, bayt bayt ayni).
        Kaynak : VS Chamber Orchestra: Community Edition, https://github.com/sgossner/VSCO-2-CE
                 (depoda Percussion/BDrumNewhit_v3_rr1_Sum.wav).
  Programlar: fluidsynth 2.3.4 (komut satiri), Python 3.13, numpy 2.5.3, scipy 1.18.1, soundfile 0.14.0 (libsndfile
  1.2.2), mido 1.3.3.  Bayt bayt ayni md5 BU surumlerle ve yukaridaki dosyalarla dogrulandi; baska surumlerde parca
  ayni kurulur ama son bitler degisebilir (betik md5'i yazar; ses bankasi dosyasi farkliysa ayrica uyarir).

CALISTIRMA
  python3 bestele.py                   -> muzik.wav (+ midi/*.mid, _akort.json) betigin yanina; deterministik (ayni md5).
                                          Yerindeki muzik.wav teslim edilen dosyaysa ve yeni cizim bayt bayt ayni
                                          DEGILSE ustune yazilmaz: yeni cizim muzik_FARKLI.wav olur, cikis kodu 3.
  python3 bestele.py --cikti DIZIN     -> butun ciktilar DIZIN'e (dogrulama icin: yerindeki dosyalara dokunmaz)
  python3 bestele.py --govde           -> ayrica kanal kanal seviye dokumu, _govde.npy (~1 GB, gecici; olcum betikleri icin)
                                          ve _sinir.json (sinirlayicinin olcu olcu kazanc azaltmasi)
  python3 bestele.py --uzerine-yaz     -> yalnizca bilerek yeni bir surum uretirken: teslim dosyasinin ustune yazar
  Ortam degiskenleri (hepsi istege bagli; bos birakilan tanimsiz sayilir):
      KENZ_SF_FLUIDR3       FluidR3_GM.sf2 dosyasinin yolu
      KENZ_SF_GU            GeneralUser GS dosyasinin (gu.sf2) yolu
      KENZ_MUZIK_KAYNAK     BDrumNewhit_v3_rr1_Sum.wav dosyasini iceren dizin
      KENZ_MUZIK_ONBELLEK   nota bankasi onbellegi (varsayilan: betigin yanindaki _onbellek/; ~1 GB; silinebilir)
  Dosya arama sirasi: (a) degisken tanimliysa YALNIZCA o yol; (b) betigin yaninda sf/FluidR3_GM.sf2, sf/gu.sf2 ve
  kaynak/; (c) yalnizca FluidR3 icin sistem yolu /usr/share/sounds/sf2/FluidR3_GM.sf2.
  Onbellek anahtari ses bankasinin dosya ADINI icerir (icerigini degil): bir ses bankasini ayni adla baska bir
  surumle degistirirseniz onbellegi silin.
  Sure (4 cekirdek): bos onbellekten 41-47 s (--govde ile 51-54 s), dolu onbellekten ~35 s.  Bellek: ~4.8 GB
  (--govde ile ~7.7 GB).

Bolumler:  1) IZGARA   2) NOTA (eser, okunabilir veri)   3) ORNEKLEYICI (fluidsynth)
           4) SENTEZ   5) ICRA   6) MIKS   7) MASTER
"""
import os
import sys
import json
import shutil
import hashlib
import subprocess
import tempfile
import numpy as np
import scipy.signal as ss
from scipy.ndimage import minimum_filter1d
import soundfile as sf

BURADA = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# 1) IZGARA  (A yorumuyla birebir ayni)
# ----------------------------------------------------------------------------
SR = 48000
BPM = 96
VURUS = 30000            # 0.625 s
ONALTI = 7500            # 0.15625 s
OLCU = 120000            # 2.5 s
N = int(72.5 * SR)       # 3 480 000 ornek
T_VARIS = 23 * OLCU      # 57.5 s
T_KART = [int(60.0 * SR), int(61.25 * SR), int(62.5 * SR)]
T_LOGO = [int(65.0 * SR) + i * VURUS for i in range(4)]
T_SON_AKOR = int(67.5 * SR)
T_SESSIZ = int(71.5 * SR)
HEDEF_LUFS = -16.0
TAVAN_DB = -2.0


def ob(no, vurus=0.0):
    """Olcu no (1'den) + vurus (0..4, kesirli olabilir) -> ornek indeksi."""
    return (no - 1) * OLCU + int(round(vurus * VURUS))


# ----------------------------------------------------------------------------
# 2) NOTA  (eser)
# ----------------------------------------------------------------------------
# Ton: Do# minor / Mi major. Yalnizca uc sesli akorlar ve acik (sus) sesler.
#   olcu 1        C#m (acilis)
#   olcu 2-9      | C#m | C#m | A | A | E | E | B | B |      (samimi)
#   olcu 10-17    | C#m | C#m | A | A | E | E | B | B |      (buyuyen; olcu 14 = "gun dogumu")
#   olcu 18-23    | C#m | A | E/G# | B | A | Bsus4 -> B |    (armonik ritim 1 olcu)
#   olcu 24       E (57.5 s VARIS: kok durumunda, genis dizilim)
_AD = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def nn(s):
    return 12 * (int(s[-1]) + 1) + _AD[s[:-1]]


def nl(s):
    return [nn(x) for x in s.split()] if s else []


def hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


AKOR = {1: 'C#m', 2: 'C#m', 3: 'C#m', 4: 'A', 5: 'A', 6: 'E', 7: 'E', 8: 'B', 9: 'B',
        10: 'C#m', 11: 'C#m', 12: 'A', 13: 'A', 14: 'E', 15: 'E', 16: 'B', 17: 'B',
        18: 'C#m', 19: 'A', 20: 'E/G#', 21: 'B', 22: 'A', 23: 'Bsus4>B'}

# --- TEMA -------------------------------------------------------------------
# (olcu, vurus, sure_vurus, nota).  Motif: uzun nota + yukari adim + uzun nota.
# Ayni uc ses (Mi-Fa#-Sol#) once Do# minorde (olcu 10), sonra bir oktav ustte Mi majorde
# (olcu 14, gun dogumu) duyulur; tek anlamli sicrama Si3 -> Mi4 (tam dortlu) tam o andadir.
TEMA = [
    (10, 0, 3, 'E3'), (10, 3, 1, 'F#3'), (11, 0, 4, 'G#3'),
    (12, 0, 3, 'A3'), (12, 3, 1, 'B3'), (13, 0, 2, 'C#4'), (13, 2, 2, 'B3'),
    (14, 0, 3, 'E4'), (14, 3, 1, 'F#4'), (15, 0, 4, 'G#4'),
    (16, 0, 3, 'F#4'), (16, 3, 1, 'E4'), (17, 0, 4, 'D#4'),
]
# Olcu 6-9: temanin ikinci yarisi, tek korno, cok hafif (on duyum)
TEMA_PARCA = [(6, 0, 3, 'E4'), (6, 3, 1, 'F#4'), (7, 0, 4, 'G#4'),
              (8, 0, 3, 'F#4'), (8, 3, 1, 'E4'), (9, 0, 4, 'D#4')]
# Olcu 18-23: tema bir oktav ustte (ana ses), oktav alti ile ciftlenir; dort olcude sikistirilmis
# tema + iki olculuk tirmanis; parcanin en tiz notasi Mi6 olcu 23'te (4-3 gecikmesi), varista Mi6.
TEMA_DORUK = [
    (18, 0, 2, 'E4'), (18, 2, 1, 'F#4'), (18, 3, 1, 'G#4'),
    (19, 0, 2, 'A4'), (19, 2, 1, 'B4'), (19, 3, 1, 'C#5'),
    (20, 0, 2, 'E5'), (20, 2, 1, 'F#5'), (20, 3, 1, 'G#5'),
    (21, 0, 3, 'F#5'), (21, 3, 1, 'G#5'),
    (22, 0, 2, 'A5'), (22, 2, 1, 'B5'), (22, 3, 1, 'C#6'),
    (23, 0, 2, 'E6'), (23, 2, 2, 'D#6'),
]

# --- MOTOR (kesintisiz onaltilik arpej) ---------------------------------------
# Yuvalar (pesten tize akor sesleri); desenlerdeki sayilar yuva indeksidir.
# x.5 = iki yuva arasindaki gecis notasi: akorun pentatonik komsusu (yedili / tritona olusturmaz).
MOTOR_YUVA = {   # acik dizilim: kok - besli - oktav - onlu; uclu yalnizca ~500 Hz ustunde (pes ucluler bulandirir)
    'I':   {'C#m': 'C#4 G#4 C#5 E5 G#5', 'A': 'A3 E4 A4 C#5 E5', 'E': 'B3 E4 B4 E5 G#5',
            'B': 'B3 F#4 B4 D#5 F#5', 'Bacik': 'B3 F#4 B4 F#5 B5'},
    'II':  {'C#m': 'C#4 G#4 C#5 E5 G#5 C#6', 'A': 'A3 E4 A4 C#5 E5 A5', 'E': 'E4 B4 E5 G#5 B5 E6',
            'B': 'B3 F#4 B4 D#5 F#5 B5', 'Bacik': 'B3 F#4 B4 F#5 B5 B5'},
    'III': {'C#m': 'C#4 G#4 C#5 E5 G#5 C#6', 'A': 'E4 A4 C#5 E5 A5 C#6', 'E/G#': 'B3 E4 B4 E5 G#5 B5',
            'B': 'B3 F#4 B4 D#5 F#5 B5', 'Bsus4': 'B3 F#4 B4 E5 F#5 B5'},
}
MOTOR_DESEN = {
    'ac':   [0, 2, 0, 2,  0, 2, 1, 2,  0, 1, 2, 1,  0, 1, 2, 3],     # acilis: besli -> +uclu -> +oktav
    'd1':   [0, 1, 2, 3,  2, 1, 2, 1,  0, 1, 2, 3,  2, 1, 2, 1],
    'd1b':  [0, 1, 2, 3,  2, 1, 2, 1,  0, 1, 2, 3,  2, 3, 2, 1],
    'd2':   [0, 1, 2, 3,  4, 3, 2, 1,  0, 1, 2, 3,  4, 3, 2, 1],
    'd2b':  [0, 1, 2, 3,  4, 3, 2, 1,  0, 2, 3, 4,  3, 2, 1, 2],
    'd3':   [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 3,  2, 1, 2, 1],
    'd3b':  [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 3.5,  3, 2.5, 2, 1.5],  # son vurusta inen dizi
    'g1':   [0, 1, 2, 3,  2, 3, 4, 5,  4, 3, 2, 3,  4, 3, 2, 1],
    'g1b':  [0, 1, 2, 3,  2, 3, 4, 5,  4, 3.5, 3, 2.5,  2, 1.5, 1, 0.5],  # iki vurusluk inen dizi
    'z1':   [0, 1, 2, 3,  2, 3, 4, 5,  3, 4, 5, 4,  3, 2, 3, 2],
    'z2':   [0, 1, 2, 3,  2, 3, 4, 5,  4, 3.5, 3, 2.5,  2, 3, 4, 5],
    'kosu': [0, 1, 2, 3,  1, 2, 3, 4,  2, 3, 4, 5,  3, 4, 4.5, 5],   # varisa kosu
}
# olcu -> (bolum, desen); olcu 8 ve 16'nin son vurusunda Re# yok (tema Mi'den gecer), olcu 23 iki akor
MOTOR_PLAN = {1: ('I', 'ac'), 2: ('I', 'd1'), 3: ('I', 'd1b'), 4: ('I', 'd1'), 5: ('I', 'd1b'),
              6: ('I', 'd2'), 7: ('I', 'd2b'), 8: ('I', 'd2'), 9: ('I', 'd2b'),
              10: ('II', 'd3'), 11: ('II', 'd3b'), 12: ('II', 'd3'), 13: ('II', 'd3b'),
              14: ('II', 'g1'), 15: ('II', 'g1b'), 16: ('II', 'g1'), 17: ('II', 'g1b'),
              18: ('III', 'z1'), 19: ('III', 'z2'), 20: ('III', 'z1'), 21: ('III', 'z2'),
              22: ('III', 'z1'), 23: ('III', 'kosu')}

# Motorun "sol eli": her vurusta yumusak bir pes nota (bas notasi, oktav oktav degisir: pes - tiz - pes - tiz).
# Kesmeler vurusa dustugu icin vurus boylece yumusak ama acik duyulur (davul / nabiz sesi yok).
SOL_EL = {'C#m': ('C#3', 'C#4'), 'A': ('A2', 'A3'), 'E': ('E3', 'E4'), 'B': ('B2', 'B3'),
          'E/G#': ('G#2', 'G#3'), 'Bsus4': ('B2', 'B3')}

# --- PED (tutulan akorlar): orta yaylilar + analog synth ped -------------------
PED = {1: 'C#4 G#4', 2: 'C#4 G#4', 3: 'C#4 G#4', 4: 'A3 E4', 5: 'A3 E4',     # olcu 1-9: yalnizca kok + besli (acik besli; ucluyu motor verir)
       6: 'E4 B4', 7: 'E4 B4', 8: 'B3 F#4', 9: 'B3 F#4',                  # olcu 10'dan sonra acik dizilimli uc ses (altili / besli)
       10: 'C#4 G#4 E5', 11: 'C#4 G#4 E5', 12: 'C#4 A4 E5', 13: 'C#4 A4 E5',
       14: 'B3 G#4 E5', 15: 'B3 G#4 E5', 16: 'B3 F#4 B4', 17: 'B3 F#4 D#5',
       18: 'C#4 G#4 E5', 19: 'C#4 A4 E5', 20: 'B3 G#4 E5', 21: 'B3 F#4 D#5',
       22: 'C#4 A4 E5', 23: ('B3 F#4 E5', 'B3 F#4 D#5')}       # 23: Bsus4 -> B (ust seste 4-3)
# Tiz yaylilar: gun dogumunda (olcu 14) girer; acik besli/oktav
TIZ = {14: 'B4 B5', 15: 'B4 B5', 16: 'B4 B5', 17: 'B4 B5',
       18: 'C#5 G#5', 19: 'C#5 A5', 20: 'B4 B5', 21: 'B4 B5', 22: 'C#5 A5', 23: 'B4 B5'}
# Kornolar olcu 22-23'te temayi yaylilara birakip armoniyi tutar
KORNO_ARMONI = {22: 'A3 E4', 23: 'B3 F#4'}

# --- BAS TEMELI (bes katman) ----------------------------------------------------
# Katman 1 (duyulan bas cizgisi; kontrbas + cello ornekleri): (olcu, vurus, sure_vurus, nota)
#   Cizgi en kucuk hareketle yurur ve temaya ters hareket eder:
#   Mi2 - Si2 | Do#3 - La2 - Mi2 - Si2 | Do#3 - La2 - Sol#2 - Si2 - La2 - Si2 || Mi2
#   Gecis notalari (yalnizca katman 1): olcu 11 Si2, 13 Fa#2, 15 Sol#2, 18 Si2.
BAS1 = [(6, 0, 4, 'E2'), (7, 0, 4, 'E2'), (8, 0, 4, 'B2'), (9, 0, 4, 'B2'),
        (10, 0, 4, 'C#3'), (11, 0, 3, 'C#3'), (11, 3, 1, 'B2'),
        (12, 0, 4, 'A2'), (13, 0, 4, 'A2'),                  # S4: olcu 13'un son vurusundaki Fa#2 kalkti (adim adim degildi; Si3 ile kume yapiyordu)
        (14, 0, 4, 'E2'), (15, 0, 3, 'E2'), (15, 3, 1, 'G#2'),
        (16, 0, 4, 'B2'), (17, 0, 4, 'B2')]
for _no, _n4 in ((18, 'C#3 C#3 C#3 B2'), (19, 'A2 A2 A2 A2'), (20, 'G#2 G#2 G#2 G#2'),
                 (21, 'B2 B2 B2 B2'), (22, 'A2 A2 A2 A2'), (23, 'B2 B2 B2 B2')):
    for _i, _s in enumerate(_n4.split()):            # olcu 18-23: yumusak atakli dortlukler
        BAS1.append((_no, _i, 1, _s))
# Derin katmanlar (sentez, saf sinus, faz-uyumlu): (ilk olcu, olcu sayisi, katman-1 perdesi f1)
#   K2 = f1/2 (oktav alti)      K3 = f1/4 (>= 27 Hz ise)      K4 = 3/4 f1 (K2'nin tam 3:2 saf beslisi)
#   Do#: 69.3 / 34.6 / 103.9 Hz   La: 55 / 27.5 / 82.5   Si: 61.7 / 30.9 / 92.6   Sol#: 51.9 (yalniz K2)
#   Mi : 41.2 / (Mi0 = 20.6 Hz yok: K2 + K4 = 41.2 + 61.8 Hz'in fark tonu 20.6 Hz "akustik bas") / 61.8
DERIN = [  # (olcu, kac_olcu, f1 notasi, K2, K3, K4)   True/False = katman acik mi
    (10, 2, 'C#3', True, False, False), (12, 2, 'A2', True, False, False),
    (14, 2, 'E2', True, False, True), (16, 2, 'B2', True, False, True),
    (18, 1, 'C#3', True, True, True), (19, 1, 'A2', True, True, True),
    (20, 1, 'G#2', True, False, False),          # E/G#: Sol#'in beslisi Re# akora yabanci -> K3/K4 susar
    (21, 1, 'B2', True, True, True), (22, 1, 'A2', True, True, True), (23, 1, 'B2', True, True, True),
]

# --- MOTIVASYON BASI ("nabiz") ---------------------------------------------------
# Musterinin istegi: "alt notada asiri motivasyon verici bir nota ... bastan sona dogru motive hissi artan".
# Okuma: bastan sona KADEME KADEME yogunlasan, surukleyici bir pes yayli cizgisi (cello / kontrbas marcato-spiccato
# ornekleri + yuvarlak, tam armonik bir sentez govdesi). Tek bir motif buyur:
#     kok  ->  kok-besli / kok-oktav  ->  kok-besli-oktav-besli (dortluk)  ->  ayni kemer sekizliklerle
#     ->  oktav ciftleri + her akor degisimine tirmanan uc sekizlik auftakt  ->  son olcude onaltiliklarla kosu  ->  Mi
# olcu -> (izgara adimi [vurus], 'adimlar').  Adim:  NOTA  |  NOTA+NOTA (cift ses: ilk nota ana ses)  |  - (onceki nota surer)  |  . (sus)
#   * Guclu vuruslarda yalnizca kok / besli / oktav. Gecis ve auftakt notalari yalnizca ust bas oktavinda (>= 100 Hz), en cok bir sekizlik.
#   * Tema ile paralel oktav / besli yok (olc_bas.py nota verisinden denetler): tema adim adim tirmandigi icin auftaktlar
#     ya akor seslerinden yukselen arpejdir ya da hedef kokun BESLISINE tirmanip koke dominant-tonik sicramasiyla iner.
#   * Olcu 10-13 ve 18-19'da cizgi temanin (Mi3-Do#4) ALTINDA kalir.
NABIZ = {
    1:  (4.0, 'C#2+C#3'),                                                   # tek, derin, yumusak vurus
    2:  (4.0, 'C#3+C#2'), 3: (4.0, 'C#3+C#2'), 4: (4.0, 'A2'), 5: (4.0, 'A2'),   # sakin kalp atisi: olcude 1
    6:  (2.0, 'E2 B2'), 7: (2.0, 'E2 E3'), 8: (2.0, 'B2 B2'), 9: (2.0, 'B2 F#3'),  # ikilikler: kok -> besli / oktav
    10: (1.0, 'C#2 G#2 C#3 G#2'), 11: (1.0, 'C#2 G#2 C#3 B2'),                # dortlukler: kok-besli-oktav kemeri (temanin altinda); 11/4: Si2 = secilen kaydin kendi gecis notasi (Do#3-Si2-La2 adim adim)
    12: (1.0, 'A2 E3 A2 E3'), 13: (1.0, 'A2 A3 E3 E3'),                      # 13 bir oncekinden yuksek (La3 temanin Do#4'unun altinda; tema Si3'e inince Mi3)
    14: (0.5, 'E2 B2 E3 B2 E2 B2 E3 B2'), 15: (0.5, 'E2 B2 E3 B2 E2 B2 E3 B3'),      # gun dogumu: ayni kemer sekizliklerle
    16: (0.5, 'B2 F#3 B3 F#3 B2 F#3 B3 F#3'), 17: (0.5, 'B2 F#3 B3 F#3 B2 F#3 B3 F#3'),
    # Olcu 18-23 (son kademeler): vuruslarda OKTAV CIFTI (ust ses ana ses, alt oktav agirlik), her olcu bir oncekinden yuksek ve sik:
    #   en tiz nota  Do#4 - La3 - Si3 - Do#4 - Mi4 - Fa#4 (olcu 18'in tepesi olcu 17'nin Si3'unun ustunde; 19'dan sonra her olcu daha yuksek) ;
    #   olcu basina baslangic  8 - 8 - 8 - 9 - 10 - 12
    18: (0.5, 'C#3+C#2 G#3 C#4 G#3 C#3+C#2 C#3 B2 E3'),      # Do# minor: kok-besli; 4. vurus Si2 (secilen kaydin gecis notasi), auftakt Mi3 -> La (dominant-tonik)
    19: (0.5, 'A3+A2 E3 A3 E3 E3+A2 A2 E3 F#3'),             # auftakt: La2-Mi3-Fa#3 -> Sol# (adim adim); 3. vurusta tema Si'de: ust ses Mi3
    20: (0.5, 'G#3+G#2 B3 E3 B3 G#3+G#2 B3 E3 G#3'),         # E/G#: Sol#2 secilen kaydin kendi bas notasi; cift artik saf oktav (Sol#2+Mi3 kucuk altilisi vuru yapiyordu)
    21: (0.25, 'B3+B2 - F#3 - B3 - F#3 - B3+B2 - B2 - F#3 - B3 C#4'),          # auftakt onaltilikla Do#4'e cikar -> La (tema yukari, bas asagi: ters hareket)
    22: (0.25, 'A3+A2 - E3 - A3 - E3 - A3+A2 - E3 - A3 B3 C#4 E4'),            # dort onaltilik adim adim tirmanir: La3-Si3-Do#4-Mi4 -> Si (Mi = Bsus4'un asili sesi)
    23: (0.25, 'B3+B2 - F#3 - B3 - E4 - B2 F#3 B3 D#4 F#3 B3 D#4 F#4'),        # Bsus4: Si-Fa#-Si-Mi; B: iki yukselen onaltilik dalga, Fa#4'te biter -> (varis) Mi: tema Re#6->Mi6 cikar, bas Fa#->Mi iner (ters hareket)
}
NABIZ_VARIS = 'E2 E3'            # 57.5 s: cizgi varis akoruyla birlikte Mi'ye iner ve butun hareketli seslerle birlikte durur
# Seviye (dB) ve parlaklik (0..1), olcu olcu (basamakli: her kademe bir oncekinden, son sekiz olcude her olcu bir oncekinden yuksek)
#             1      2      3      4      5      6      7      8      9     10    11    12    13    14    15    16    17    18    19    20    21    22    23
NABIZ_DB = [-28.8, -22.5, -22.5, -19.5, -17.9, -15.9, -15.2, -14.4, -13.8, -10.1, -9.8, -9.4, -9.0, -4.7, -4.4, -4.1, -3.9, -3.6, -3.3, -3.0, -2.6, -2.3, -2.0]
NABIZ_PARLAK = [0.00, 0.12, 0.12, 0.14, 0.14, 0.16, 0.18, 0.20, 0.22, 0.42, 0.44, 0.47, 0.50, 0.58, 0.60, 0.61, 0.62, 0.89, 0.90, 0.91, 0.92, 0.94, 0.97]
NABIZ_YAY_DB = 15.0              # cello katmani govdeye gore parlaklikla one gelir (0 -> +15 dB): yay basinci artar (eskiden +5: ses 250 Hz ustunde izlenemiyordu)
NABIZ_ARM = (4.5, 2.6)           # cello katmaninda nota basina alcak geciren (4. derece): temel frekansin 4.5 kati; akorun beslisinde 2.6 kati
NABIZ_BESLI_DB = 4.0             # 150 Hz altindaki akor beslisinin govdesi bu kadar dB geride (pes besli + tutulan kok = puruz)
# A4g: "isirik" = yayin teli kavradigi an. Cello katmaninda notayi izleyen suzgec (arm x f0) notanin basinda daha ACIK baslar
# (NABIZ_ISIRIK_ARM x f0, yay basinci suzgeci NABIZ_ISIRIK_FC) ve NABIZ_ISIRIK_TAU sabitiyle A4'teki yuvarlak tinisina kapanir (ayni suzgec yapisi,
# iki kesim arasinda gecis: faz uyumlu, hicbir armonik goturulmez). Boylece nota telefon hoparlorunde (300 Hz - 3.4 kHz) bir
# BASLANGIC olarak duyulur; tutulan kisim yuvarlak kalir. NABIZ_ISIRIK_DB: olcu basi, acik suzgecin agirligi (dB; 0 = nota tam
# acik baslar, >0 = abartili; None = yok). Isirigin mutlak seviyesi olcu icinde ayni tutulur (NABIZ_ISIRIK_VURGU = 1); vurus disi
# sekizliklerde NABIZ_ISIRIK_ZAYIF kadar, oktav ciftlerinde NABIZ_ISIRIK_CIFT kadar geride.
#                   1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23
NABIZ_ISIRIK_DB = [ None,   3.6,   3.6,   6.6,   6.6,   7.9,   7.9,   6.2,   6.4,   7.4,   7.0,   7.6,   6.9,   5.6,   5.7,   5.7,   5.7,  10.5,   9.7,   8.5,   8.3,   9.0,   9.1]
# A4g: cello katmani (220 Hz ustu: telefonun da duydugu kisim) ve sentez govdesi icin olcu basi ek seviye (dB, A4'e gore)
NABIZ_YAY_EK =    [  2.0,   5.0,   5.0,   6.0,   6.0,   6.5,   6.5,   6.9,   6.7,   7.0,   7.0,   7.4,   6.5,   5.7,   5.6,   4.7,   4.7,   3.1,  3.18,  3.33,   3.1,  2.25,   2.0]
NABIZ_GOVDE_EK =  [  0.0,   1.0,   1.0,   1.0,   1.0,   1.0,   1.0,   1.2,   1.0,   1.0,   1.0,   1.3,   0.6,   1.0,   1.0,   2.0,   1.6,  -1.0,  -0.5,   0.0,   0.0,   0.0,   0.0]
NABIZ_ISIRIK_TAU = 0.060         # isirigin sonum sabiti (genlik, s)
NABIZ_ISIRIK_ARM = (7.0, 4.5)    # acik suzgec: temel frekansin 7 kati (akorun beslisinde 4.5 kati)
NABIZ_ISIRIK_FC = 2400.0         # acik suzgecte yay basinci kesimi (Hz)
NABIZ_ISIRIK_VURGU = 1.0         # vurgu farkinin bu orani isirikta geri alinir (0 = isirik notanin seviyesini izler; 1 = olcu icinde her notada ayni)
NABIZ_ISIRIK_ZAYIF = [0.0] * 13 + [2.6] * 4 + [4.8, 3.8, 3.8, 3.4] + [2.5, 2.5]     # vurus DISI sekizliklerde isirik bu kadar dB geride (olcu olcu): vurus hiyerarsisi kalsin
NABIZ_ATAK = (0.024, 0.021, 0.018, 0.015, 0.012)     # atak suresi (s): birlik, ikilik, dortluk, sekizlik, onaltilik (A4: 30 / 26 / 22 / 16 / 12 ms)
NABIZ_ISIRIK_CIFT = -3.0         # cift seste (oktav cifti: olcunun en guclu notalari) isirik bu kadar dB geride: tepe degeri sinirlayiciyi zorlamasin
NABIZ_KOK = {'C#m': 1, 'A': 9, 'E': 4, 'B': 11, 'E/G#': 4, 'Bsus4>B': 11}      # akor koku (ses sinifi): saf besli akordu icin

# --- VARIS (57.5 s): Mi major, kok durumu, Mi1 ... Mi6 ----------------------------
# Acik dizilim: peste yalnizca kok / besli / oktav; ucluyu (Sol#) Sol#5 tasir (Sol#4 cok hafif) -> genis, aydinlik, temiz
VARIS = dict(
    yayli_orta='E3 B3 E4 B4', yayli_tiz='E5 G#5 B5 E6', korno='E3 B3 E4 G#4 B4',
    ped='E3 B3 E4 B4 E5', ped_tiz='G#5 B5 E6', telli='E2 B2 E3 B3 E4 B4 E5 G#5 B5 E6',
    piri='G#5 B5 E6',                # M3: parlak piyano (motorun ust oktav piriltisinin devami): temanin cozuldugu Mi6 en ustte
    bas1='E2', bas1_cello='E3',
)
# varis katmanlarinin birakmasi: kanal -> (birakma ani s, inis dB, tutus egimi dB/s).  S1: eskiden hepsi 59.0 s'de, 45 dB, duz tutus
VARIS_PED_TIZ_DB = (0.7, -4.8, 10.9)     # parlak ped: Sol#5, Si5, Mi6 (Mi6 tek osilator: ayni sayi ~4.8 dB daha az enerji)
VARIS_NABIZ_GOVDE_DB = 0.5               # varis notasinin (Mi2 + Mi3) sentez govdesi
VARIS_BIRAK = {'varis_yay': (58.85, 28.0, 0.8), 'varis_nabiz': (58.85, 28.0, 0.0), 'varis_korno': (59.00, 30.0, 1.2),
               'varis_hale': (58.4, 30.0, 0.8), 'varis_kb': (59.12, 32.0, 0.0), 'varis_k34': (59.12, 40.0, 0.0)}
# --- LOGO (65.000 / 65.625 / 66.250 / 66.875): imza motifi (A3 / A4'teki notalar; A5'te de ust ses budur) ------------------
LOGO_NOTALARI = ['E4', 'B4', 'F#5', 'G#5']

# --- A5 BITISI: varis -> kart -> logo TEK BIR YAY (57.5 s'den 71.5 s'ye) -------------------------------------------------
# Musterinin istegi (3. tur): "gorseller bittiginde acik renk arka plana gecis anindaki ses efekti ve harflerin cikarken ki ses
# efektleri daha guzel olsun. Motivasyon ve epik karisimi".  A4'te varis akoru 60 s'ye dogru sessizlige dusuyor, kartta ve logoda
# tek tek, ince notalar caliyordu ("ses efekti").  A5'te ayni izgarada ve ayni tonda (Mi major) tek bir muzik cumlesi var:
#   56.25-57.5  GIRIS      : arp glissandosu + timpani tremolosu (Si: dominant), montajin ALTINDA
#   57.5        VARIS      : A4'un tutti akoru AYNEN + timpani Mi2 + CICEK (vurustan SONRA ~0.9 s kabaran korno / yayli / ped)
#                            + yukari dokulen arp-piyano arpeji (Mi add9, her nota bir oncekinden hafif) + yasayan YATAK
#   60.0 / 61.25 / 62.5  SOZ: uc jest, IV(add9) - V - vi7, bas La2 - Si2 - Do#3, ust ses Do#5 - Re#5 - Mi5; her biri bir
#                            oncekinden yuksek, genis ve guclu (arp kirmasi + piyano + pes nota + vurusa CEVAP veren korno/yayli kabarmasi)
#   64.0        ISARET     : logo isareti cizilirken La/Si (dominant, asili) kabarmasi + yukselen arp figuru; vurgu yok
#   65.0 ...    HARFLER    : imza motifi Mi4 - Si4 - Fa#5 - Sol#5 (alt oktavla ciftli; piyano + arp + tus + yayli/korno cizgisi),
#                            Mi pedali ustunde I - IV - V - I, her harfte yumusak bir timpani dokunusu, her harf bir oncekinden guclu
#   67.5        SON AKOR   : dolu, sicak Mi major (kok durumu, genis dizilim, uclu ust bolgede, tepe Mi6), vurustan sonra kisa bir
#                            kabarma, uzun dogal sonum; 71.5 s'den sonra sayisal sessizlik
# Kurallar (onceki turlarin olcum dersleri): ayni perdede iki akortsuz tutulan kaynak yok; ayni oktavda ust uste cinlayan buyuk
# ikili yalnizca sonen (cekilen) seslerde ve geri planda; her tutulan katman kabarir ya da soner (org gibi duz durmaz); pes
# bolgede uclu yok (ucluler ~500 Hz ustunde); tizler yumusak (nota basi alcak geciren); 40 Hz alti yok.
GIRIS_GLIS = 'B3 F#4 B4 D#5 F#5 B5 D#6'    # yukselen arpej, Si major: Mi YOK (tema ve motor o anda Re#'te), La yok.  (Pentatonik glissando
#                                            denendi: 44 ms arayla cinlayan ikililer montajin ustunde puruz / 23 Hz titresim olarak olculdu)
GIRIS_GLIS_T = (56.875, 57.400)       # glissando: 23. olcunun son vurusu (ilk ve son nota, s); hafifce hizlanir; tepe Re#6 = temanin yeden sesi
GIRIS_KES = (57.42, 0.06)             # giris kanali vurustan HEMEN ONCE kapanir (s, sure): varis vurusunun kontrasti A4'teki gibi kalir
GIRIS_GLIS_DB = (-6.0, 0.0)           # kresendo (dB)
GIRIS_DAVUL = (56.256, 57.40, -12.0, 0.0)          # orkestra bas davulu tremolosu: ilk / son vurus (s), kresendo (dB).  (Timpani Si2 denendi:
#                                                    ornegin 1.5x kismi sesi montajin Si akoruyla puruz olarak olculdu; davul perdesizdir)
# CICEK: vurustan SONRA kabaran ust sesler (s, dB): 0.9 s'de doruk.  Uzun egri (korno Mi4 + Si4): yataga iner, ilk sozde birakir;
# kisa egri (Sol#4, yaylilar, Mi5 pedi): tutti birakirken onlar da birakir -> yatak ucsuz kalir (Mi - Si - Fa#: ust uste besliler)
# ONARIM (cicek + yatak).  Olculen: A4'un fazindan bagimsiz giren cicek Mi5 / Sol#5'i goturuyordu, 58.5-60 s'ye yalnizca +0.77 LU
# katiyordu ve tutti birakinca seviye 0.75 s'de 16 LU dusuyordu.  Simdi: (1) kornolar ve saf pedler (Mi5 Sol#5 Si5) tuttinin o
# perdelerdeki FAZINDA girer -> tuttiya eklenir; (2) ayni fazda eklendigi icin tutti tutulurken hafif kalir (vurus dosyanin en
# yuksek ani olarak kalir) ve tutti BIRAKIRKEN doruguna cikar (59.2 s), sonra yavasca sonerek yatagi kurar (ilk sozden once ~-25 LUFS).
# Uzun egri (korno Mi4 + Si4): yataga iner, ilk sozde birakir; kisa egri (Sol#4, yaylilar, pedler): ilk sozden ONCE birakir ->
# yatak ucsuz kalir (Mi - Si - Fa#: ust uste besliler)
CICEK_EGRI = [(0.0, -40.0), (0.50, -34.0), (0.75, -25.0), (1.00, -15.0), (1.25, -9.5), (1.50, -3.5), (1.70, 0.0), (2.00, -2.6), (2.25, -4.8), (2.50, -6.0)]
CICEK_KISA = [(0.0, -40.0), (0.50, -34.0), (0.75, -25.0), (1.00, -15.0), (1.25, -9.5), (1.50, -3.5), (1.70, 0.0), (1.95, -5.0), (2.15, -13.0)]
CICEK_BIRAK = 0.30                    # yatak ilk soz gelince 0.30 s'de birakir
CICEK_PENCERE = (0.90, 1.70)          # cicegin tuttiya hizalandigi olcum penceresi (vurustan sonra, s)
CICEK = dict(korno='E4 G#4 B4', yayli='E5 G#5 B5', ped='E5 G#5 B5')
CICEK_DB = dict(korno=(-1.0, -3.5, -3.0), yayli=(-9.0, -8.0, -10.0), ped=(-5.0, -6.0, -9.0))
YATAK_DOKUZ = 'F#5'                   # yatagin dokuzlusu (umut): saf ped; Mi5 / Sol#5 birakirken girer (ayni oktavda tutulan ikili olmaz)
YATAK_DOKUZ_DB = -8.0
YATAK_DOKUZ_T = 1.85                  # vurustan sonra (s)
YATAK_DOKUZ_EGRI = [(0.0, -8.0), (0.45, 0.0), (0.65, -1.0)]
# varistan sonra yukari dokulen arpej: Mi add9; her nota bir oncekinden hafif; adimlar once onaltilik, sonra acilir (dagilir)
KASKAT = 'E4 B4 F#5 B5 E6 G#6 B6'      # dokuzlu (Fa#5) yalnizca bir kez ve komsulari (Mi5 / Sol#5) OLMADAN: salonda ikililer ust uste cinlamaz
KASKAT_ADIM = (3.0, 4.0, 5.0, 6.25, 7.5, 9.0, 10.75)      # varistan sonra, onaltilik biriminde: tutti doruguna (57.83 s) binmez; son nota 59.18 s
KASKAT_ADIM_DB = -1.0                # her nota bir oncekinden bu kadar hafif
# SOZ jestleri: (akor adi, bas, piyano akoru, arpin ic sesleri, tutulan kornolar, ust ses).  Ust ses Do#5 - Re#5 - Mi5: piyano + arp +
# tus TAM isarette, tutulan yayli + saf ped ayni perdede.  Kurallar (olculdu): 4. oktavda yalnizca dortlu / besli (kornolar), uclu
# 5. oktavda (ust ses); ayni oktavda tutulan ikili yok (add9'un Si4'u Do#5 ile 60 Hz vuruyordu: cikarildi); pes notalar <= 3 kismi ses
SOZ = [
    dict(ad='A',    bas='A2',  piyano='A3 E4 C#5',  arp='A3 E4 A4',  korno='E4 A4',  ped='A3', ust='C#5', pan='A3:0.6 E4:1.0 A4:-1.0 C#5:-0.3'),
    dict(ad='B',    bas='B2',  piyano='B3 F#4 D#5', arp='B3 F#4 B4', korno='F#4 B4', ped='B3', ust='D#5', pan='B3:-0.6 F#4:1.0 B4:-1.0 D#5:0.3'),
    dict(ad='C#m7', bas='C#3', piyano='E4 B4 E5',   arp='E4 G#4 B4', korno='E4 B4',  ped='',   ust='E5',  pan='E4:1.0 G#4:0.4 B4:-1.0 E5:0.6'),
]
SOZ_DB = (-1.0, 1.6, 3.4)             # jestten jeste seviye (dB); olculen anlik yukseklik her jestte artar
SOZ_GENISLIK = (0.50, 0.78, 0.42)     # jestlerin stereo genisligi (pan ucu; SOZ[..]['pan'] carpanlariyla).  ONARIM: ilk iki soz A4'ten 3 / 8 dB dardi
SOZ_YAYLI_DB = -10.0                  # ust sesin yaylisi yalnizca renk: saf pedin 7 dB altinda (ONARIM: -5 idi; yayli ornegi kendi icinde dalgalanir)
SOZ_BIRAK = 0.30                      # tutulan sesler sonraki jestte birakir (s)
SOZ_BAS_BIRAK = 0.24                  # pes notalar daha cabuk birakir (ONARIM: 0.30 idi; ardisik baslar ~150 ms ust uste biniyordu)
SOZ_KIRMA = 0.024                     # arpin ic seslerinin araligi (s): ust ses + pes nota TAM isarette, ic sesler SONRA (isaret one kaymaz)
# vurusa CEVAP veren kabarma (s, dB): isarette sifirdan baslar, 0.38 s'de doruk, sonraki jestten once nefes alir (-13 dB) ve birakir
# ONARIM: tutulan sesler jestin ortasinda 1-2 dB daha uzun tasir, egri yuvarlak (kose yok).  Sebep olculdu: obur onarimlardan sonra bitisin
# butunlesik yuksekligi montajin master kazancini 0.017 dB kaydiriyordu (G2); jestlerin ortasindaki 400 ms'lik bloklar kapi esiginin ustune
# cikinca kazanc A4'unkune doner (_is/onarim/kazanc.py).
SOZ_EGRI = [(0.0, -3.0), (0.38, 0.0), (0.60, -1.0), (0.80, -2.8), (1.00, -6.5), (1.20, -13.0)]
SOZ_EGRI_SON = [(0.0, -3.0), (0.38, 0.0), (0.60, -1.0), (0.80, -2.8), (1.10, -5.6), (1.50, -9.5)]   # ucuncu jest: 64.0'e kadar soner (isaretin La/Si'sine yer acar)
SOZ_BAS_EGRI = [(0.0, -2.0), (0.40, 0.0), (0.60, -0.8), (0.80, -2.0), (1.00, -5.0), (1.14, -10.0)]
# ISARET (64.0 - 65.0): La/Si = Si9sus4 (Si bas + La Do# Mi): yumusak dominant; Mi ortak ses olarak logoya tasinir
# ONARIM: ust sesleri (Do#5, Mi5) yayli toplulugu yerine saf ped tasir, arp figurunun ayni notalarinin fazinda (yayli Do#5, arpin Do#5'ini goturuyordu)
ISARET = dict(bas='B2', korno='E4 A4', ped='C#5 E5', arp='B3 F#4 A4 C#5 E5 F#5')
ISARET_EGRI = [(0.0, -10.0), (0.85, 0.0), (0.92, -1.5)]      # dB'de dogrusal kabarma (sicrama olmaz), 64.85'te doruk; ilk harf gelirken birakir (0.20 s)
ISARET_DB = dict(korno=(3.0, 2.0), ped=(-4.5, -5.5), bas=1.0, arp=(-27.0, -14.0))
# HARFLER: Mi pedali ustunde I - IV - V - I.  Ust ses LOGO_NOTALARI (alt oktavla ciftli); cizgiyi tasiyan korno / yayli ve armoni pedi
# (ayni perdede iki tutulan kaynak yok; uclu yalnizca ust seste: Re#5 ve Sol#5)
LOGO_KORNO = ['E4', 'B4', 'F#4', 'E4']       # korno: Si4'e kadar cizgiyle, ustunde alttan destek
LOGO_CIZGI_PED = [None, None, 'F#5', 'G#5']  # tiz notalarda cizgiyi saf ped tasir, motifin fazinda (ONARIM: yayli toplulugu idi; motifin Fa#5'ini goturuyordu)
LOGO_CIZGI_PED_DB = -7.5              # LOGO_DB'ye gore (dB)
LOGO_ARMONI_DB = -1.0                 # armoni pedleri, LOGO_DB'ye gore (dB).  ONARIM: tek osilator (uc akortsuz osilator -5 dB idi: ayni guc)
LOGO_ARMONI = ['E3 B3', 'A3 E4', 'B3 D#5', 'B3 E5']
LOGO_DB = (-2.0, 0.6, 4.2, 4.2)       # destek katmanlari (korno / yayli / ped / alt oktav / timpani): harften harfe guclenir
LOGO_MOTIF_DB = (-7.9, -4.7, -3.2, -1.0)# imza motifinin kendi katmanlari (A4'teki seviyelere gore); olculen anlik yukseklik harften harfe artar
LOGO_ARP_DB = (-4.0, -2.5, -4.0, -3.0)      # motifte arp katmani (A4: hepsi -4): Si4 ve Sol#5'te cekis ani biraz onde (isaret gecikmesi A4'u asmasin: olculdu)
LOGO_TUS_DB = (-7.0, -9.0, -6.0, -6.0)      # motifte synth tus govdesi (A4: -7 / -7 / -6 / -6); artik orneklerle ayni fazda
LOGO_ONCE = (0.0, 0.003, 0.0, 0.0)          # s: Si4'te arp ve piyano ornekleri gec acilir (-6 dB noktasi 5.8 / 6.7 ms; olculdu): 3 ms once baslar, vurus isarete oturur
# ONARIM: kabarma YUVARLAK (dB'de parabol, doruk 0.32 s; koseli egri (0.22 s'de kirilma) tutulan seslerde 0.3-0.5 dB'lik dalga olarak olculuyordu)
LOGO_CIZGI_EGRI = [(0.0, -4.0), (0.08, -2.25), (0.16, -1.0), (0.24, -0.25), (0.32, 0.0), (0.42, -0.35), (0.52, -1.4), (0.625, -3.2)]
LOGO_KISA_EGRI = [(0.0, -4.0), (0.08, -2.1), (0.16, -0.8), (0.23, -0.15), (0.29, 0.0), (0.37, -0.5), (0.44, -1.6), (0.50, -3.0)]   # V akorunun Re#5'i: sonraki harften once birakir
# SON AKOR (67.5): Mi major, kok durumu, genis dizilim: peste kok / besli / oktav (kornolar), uclu ust bolgede (Sol#5), tepe Mi6.
# Tutulan sesler: korno Mi3 Si3 Mi4 | saf ped (tek osilator, duragan cekirdek) Si4 Mi5 Sol#5 Si5 Mi6 | yayli yalnizca renk olarak, pedin 4 dB
# altinda ve yalnizca Si5'te: yayli toplulugu orneginin kendi dalgalanmasi (olculdu: +-5 dB) akorun ustunde titresim olarak duyulmaz;
# tepe Mi6 = saf ped + arp
SON_AKOR = dict(bas='E2', korno='E3 B3 E4', yayli='B5', ped='B4 E5 G#5 B5 E6', tus='E4 B4 E5', telli='E3 B3 E4 B4 E5 G#5', tepe='E6')
SON_AKOR_DB = 5.4                     # son akorun butun katmanlari (dB)
SON_GENISLIK = 0.53                   # son akorun stereo genisligi (pan ucu).  ONARIM: en cok 0.3 idi (akor A4'unkinden 4.7 dB dardi)
# son akorda pan perdeye gore (SON_GENISLIK ile carpilir): bir perdenin butun katmanlari (korno / ped / piyano / arp / tus) ayni yanda
SON_PAN = {nn('E3'): 0.45, nn('B3'): -0.60, nn('E4'): 0.75, nn('B4'): -0.85, nn('E5'): -0.30, nn('G#5'): 0.70, nn('B5'): -0.80, nn('E6'): 0.25}
SON_YAYLI_DB = -14.0                  # son akorun yaylisi (Si5) yalnizca renk: saf pedin 7 dB altinda (ONARIM: -11 idi)
SON_AKOR_EGRI = [(0.0, -4.0), (0.45, 0.0), (1.00, -2.0), (1.50, -6.0), (2.00, -11.5), (2.50, -18.0), (3.00, -25.5), (3.50, -34.0)]    # vurustan sonra kisa kabarma, sonra sonum (s, dB)
# SOL / SAG DENGESI: master, 2.5 s'lik olculerin sol/sag oranini olcup yavas bir denge egrisiyle ortalar.  Yeni katmanlar 22. ve 23. olcunun
# (55-60 s) oranini degistirirse egri 51.25 s'den sonraki MONTAJI da kaydirir.  Bu yuzden giris ve varis katmanlari tam ortaya degil,
# o olculerin A4'teki oranina (sag kanal 0.3-0.5 dB hafif) ayarlanir: olcunun orani, dolayisiyla montajin dengesi degismez (olculdu).
DENGE_SON = {'son_giris': -0.61, 'giris_davul': -0.29, 'varis_cicek': 0.62, 'varis_kaskat': -0.21}       # dB, sag kanal / sol kanal
SON_KORNO_KES_PES = 1.5               # ONARIM: son akorun pes kornolari (Mi3, Si3) yalnizca temel + hafif 2. kismi ses: kismi sesleri ust kornonun / pedlerin
#                                       perdelerine (Mi4, Si4) denk gelir ve ornek fazi kaydigi icin o perdeleri goturuyordu (olculdu: Mi4 -7.8 dB, Si4 -7.0 dB)
KORNO_KES = 2.6                       # tutulan korno: 2.6 x temel ustu suzulur (4. derece): govde kalir, vizilti ve kismi ses surtunmesi gider
BAS_KES = 1.7                         # tutulan bas (kontrbas / cello): yalnizca temel + hafif 2. kismi ses; tanimi arp'in cekilen pes notasi verir
# --- A5 BITISI SABITLERI SONU ---

# --- DINAMIK (dB, olcu baslarinda; arasi dogrusal) -----------------------------------
#            1     2     3     4     5     6     7     8     9    10    11    12    13    14    15    16    17    18    19    20    21    22    23    24
DINAMIK = {
    'motor': [-9.0, -4.0, -4.0, -4.0, -4.0, -3.5, -3.5, -3.0, -3.0, -1.5, -1.5, -1.0, -1.0, -1.0, -1.0, -0.5, -0.5, 1.0, 1.0, 1.5, 1.5, 2.0, 2.5, 2.5],
    # motorun ornek katmanlari (arp, piyano) basta geride, synth tus onde: acilis temiz ve yuvarlak; sonra gercek teller one gelir
    # M2: ornek katmanlari (arp, piyano) olcu 1'den itibaren duyulur (eskiden -13 / -8 dB geride), synth tus altta govde (eskiden -6 / -1)
    'motor_o': [-16.0, -4.5, -4.5, -4.5, -4.0, -3.5, -3.5, -3.0, -3.0, -3.0, -3.0, -2.0, -2.0, -1.0, -1.0, -0.5, -0.5, 1.0, 1.0, 1.5, 1.5, 2.0, 2.5, 2.5],
    # M1: tus govdesi artik orneklerle AYNI FAZDA toplandigi icin (eskiden rastgele faz: ortalamada guc toplami) ayni toplam motor
    #     seviyesi icin daha az govde yeter; degerler, motorun toplam seviyesi kademe kademe secilen yorumdakine esit olacak sekilde olculdu
    'motor_s': [-7.5, -4.2, -4.2, -5.0, -5.0, -6.0, -6.0, -5.5, -5.5, -6.0, -6.0, -5.5, -5.5, -8.0, -8.0, -7.5, -7.5, -8.5, -8.5, -8.5, -8.5, -8.0, -7.5, -7.5],
    'ped':   [-10.0, -6.0, -6.0, -5.5, -5.5, -5.0, -5.0, -4.5, -4.5, -3.5, -3.5, -3.0, -3.0, -1.0, -1.0, -0.5, -0.5, 0.0, 0.0, 0.5, 0.5, 1.0, 1.5, 1.5],
    # S5: tiz yaylilar / synth olcu 18-19'da +2.5 dB (tema bir oktav inerken parlaklik cukuru olmasin); oteki olculer 'ped' ile ayni
    'tiz':   [0.0] * 13 + [-1.0, -1.0, -0.5, -0.5, 2.5, 2.5, 1.5, 1.0, 1.0, 1.5, 1.5],
    'tema':  [0.0] * 9 + [2.5, 2.5, 3.0, 3.0, 2.5, 2.5, 2.5, 2.5, 3.3, 3.8, 4.3, 4.8, 5.3, 5.8, 5.8],     # olcu 18-23 +0.8 dB: tema, yeni bas sesine karsi yerini korur
    # ('bas' artik yalnizca derin sinusleri tasir; olcu 18-23 +0.8 dB: yeni ses toplam enerjiyi artirdi, 20-60 Hz payi %6-10'da kalsin)
    'bas':   [0.0] * 5 + [-6.0, -6.0, -5.0, -5.0, -3.5, -3.5, -3.0, -3.0, -1.5, -1.5, -1.0, -1.0, 0.8, 0.8, 1.3, 1.3, 1.8, 2.3, 2.3],
    'hale':  [0.0] * 5 + [-9.0, -9.0, -8.0, -8.0, -7.0, -7.0, -6.0, -6.0, -4.0, -4.0, -3.5, -3.5, -2.0, -1.5, -1.0, 0.0, 1.0, 2.0, 2.0],
    # katman 1 (tutulan kontrbas): secilen kayittaki egrinin 0.7 dB alti (onarim turunda 1.5-2 dB altindaydi; 60-120 Hz secilen kayda gore 1.8 dB
    # dusmustu). Motivasyon basina yer seviye duzeniyle acilir.
    # Kompresor / ducking yok: yer, seviye duzeniyle acilir. Derin sinusler (katman 2-4) 'bas' egrisinde, degismedi.
    'bas1':  [0.0] * 5 + [-6.7, -6.7, -5.7, -5.7, -4.2, -4.2, -3.7, -3.7, -2.2, -2.2, -1.7, -1.7, -0.7, -0.7, -0.2, -0.2, 0.3, 0.8, 0.8],
    'nabiz': [0.0] * 24,       # motivasyon basinin seviyesi nota nota NABIZ_DB'den gelir (basamakli), burada duz
}
# A4g: KARSI HAMLELER (olcu basi dB, DINAMIK'e eklenir). Nabiz one geldigi ve ana fader indigi icin tema 6. olcuden itibaren
# 0.5-1.8 dB yukarida tutulur (ezgi teslim dosyasinda A4'teki seviyesinde kalsin), nabzi maskeleyen eslik (pedler, bas halesi,
# sol el + ust motor, tutulan kontrbas) 0.5-1.5 dB, arp + piyano + synth tus 0.5 dB geri cekilir; derin sinusler +0.5 / +0.7.
def _karsi(o10, o14):
    return [0.0] * 9 + [o10] * 4 + [o14] * 11
KARSI_TEMA = [0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 0.5, 0.5, 0.5, 0.9, 0.9, 0.9, 0.9, 1.2, 1.2, 1.2, 1.2, 1.7, 1.7, 1.8, 1.8, 1.8, 1.8, 1.8]
KARSI = {'tema': KARSI_TEMA, 'ped': _karsi(-0.5, -1.0), 'tiz': _karsi(0.0, -0.5), 'hale': _karsi(-1.0, -1.5), 'bas1': _karsi(-0.5, -1.0),
         'bas': _karsi(0.5, 0.7), 'motor': _karsi(-0.5, -1.0), 'motor_o': _karsi(0.0, -0.5), 'motor_s': _karsi(0.0, -0.5)}
for _g, _v in KARSI.items():
    DINAMIK[_g] = [round(_a + _b, 3) for _a, _b in zip(DINAMIK[_g], _v)]
# Ana fader (olcu basi, dB): olculen olcu-olcu ses yuksekligini hedef egriye oturtur
#       1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16   17   18   19   20   21   22   23   24
ANA = [-0.40, -1.48, -1.14, -2.33, -2.58, -1.74, -2.66, -2.99, -1.97, -4.22, -4.31, -4.89, -3.84, -3.64, -3.78, -3.47, -3.37, -4.72, -5.77, -4.66, -5.63, -4.60, -3.90, -3.90]
# Parlaklik (0..1, olcu basi): motorun ve pedin filtresi; olcu 14'te belirgin basamak
PARLAK = [0.00, 0.05, 0.05, 0.08, 0.08, 0.14, 0.14, 0.18, 0.18, 0.26, 0.26, 0.30, 0.30,
          0.58, 0.60, 0.64, 0.66, 0.76, 0.80, 0.88, 0.92, 0.96, 1.00, 1.00]

# --- MIKS: kanal -> (kazanc dB, yanki gonderimi, salon) --------------------------------
MIKS = {
    'motor_arp':  (1.7, 0.15, 'salon'),      # (+1.2 dB: vurgular yumusayinca motorun toplam seviyesi secilen yorumdaki yerinde kalsin)
    'motor_pno':  (1.7, 0.14, 'salon'),
    'motor_syn':  (-2.3, 0.12, 'salon'),     # M1: faz hizali govde; seviye DINAMIK['motor_s'] ile birlikte olculerek ayarlandi
    'motor_ust':  (-6.0, 0.25, 'salon'),
    'motor_sol':  (0.0, 0.10, 'salon'),
    'ped_syn':    (-13.0, 0.22, 'salon'),
    'ped_yay':    (-15.0, 0.26, 'salon'),
    'ped_korno':  (-10.0, 0.25, 'salon'),
    'tiz_syn':    (-14.0, 0.28, 'salon'),
    'tiz_yay':    (-13.0, 0.30, 'salon'),
    'tema_korno': (-1.5, 0.26, 'salon'),
    'tema_yay':   (-6.0, 0.28, 'salon'),
    'tema_ust':   (-4.0, 0.28, 'salon'),
    'tema_syn':   (-3.0, 0.26, 'salon'),
    'bas1':       (9.0, 0.06, 'salon'),
    'bas_derin':  (0.5, 0.00, 'salon'),
    'bas_hale':   (1.0, 0.08, 'salon'),
    'nabiz_y':    (13.0, 0.12, 'salon'),     # motivasyon basi: cello ornekleri (220 Hz ustu)
    'nabiz_g':    (9.0, 0.02, 'salon'),     # motivasyon basi: sentez govdesi (70-250 Hz), neredeyse kuru
    'varis':      (-5.3, 0.19, 'uzun'),      # S1: uzun salona gonderim 0.15 -> 0.19 (akor ucurumdan degil salona duser)
    'varis_korno': (-5.3, 0.19, 'uzun'),
    'varis_k34':  (3.4, 0.00, 'uzun'),
    'varis_kb':   (4.5, 0.03, 'uzun'),      # 2.4 -> 4.5 dB: varista 60-250 Hz 23. olcunun 3-5 dB altina dusuyordu
    'varis_yay':  (-9.2, 0.18, 'uzun'),      # M3: -11 -> -8.6 dB (varis kararmasin; yayli ornekleri puruzlu oldugu icin olculu)
    'varis_tel':  (-3.0, 0.20, 'uzun'),
    'varis_bas':  (0.9, 0.03, 'uzun'),       # M3: Mi1 sinusu +4 -> +1.5 dB (tepe payi ust seslere kalir; hala en derin an)
    'varis_hale': (-4.6, 0.05, 'uzun'),
    'varis_vur':  (0.4, 0.03, 'uzun'),
    'varis_nabiz': (2.5, 0.15, 'uzun'),     # motivasyon basinin varis notasi (cello marcato Mi2 + Mi3)
    'kart':       (-5.0, 0.26, 'kart'),        # A5: soz jestlerinin cekilen sesleri (piyano + arp + tus)
    'logo':       (7.8, 0.12, 'logo'),        # imza motifi (piyano + arp + tus) + A5: alt oktav cifti, isaretin arp figuru
    'logo_akor':  (0.0, 0.14, 'logo'),        # A5: son akorun cekilen / sentez sesleri
}
# A5 BITISININ yeni kanallari.  miks() bunlari eski kanallardan ve nabiz govdesinin faz olcumunden SONRA isler: 56.25 s'den onceki
# on-master miks A4 ile ornek ornek ayni kalir (yeni katmanlar yalnizca EKLENIR).  'logo_yay' ve 'logo_bas' logo gibi son fader'dan
# gecmez ve dokumde 'logo_akor' govdesine katilir (miks formulu ve olcum betiklerinin on-master kurulusu degismez).
MIKS_SON = {
    'son_giris':    (6.5, 0.15, 'salon'),    # giris: arp glissandosu (vurustan hemen once kapanir)
    'giris_davul':  (3.0, 0.00, 'salon'),    # giris: bas davulu tremolosu
    'varis_cicek':  (3.0, 0.20, 'uzun'),     # varis cicegi + yatak: korno / yayli / ped kabarmasi
    'varis_kaskat': (4.0, 0.14, 'uzun'),     # yukari dokulen arp - piyano arpeji
    'soz_yay':      (-10.0, 0.24, 'kart'),     # soz jestlerinin tutulan sesleri (korno / yayli / ped)
    'son_bas':      (-4.0, 0.04, 'kart'),     # varis timpanisi + soz jestlerinin pes notalari
    'logo_yay':     (-8.0, 0.16, 'logo'),     # isaret kabarmasi, harflerin armonisi ve cizgisi, son akorun tutulan sesleri
    'logo_bas':     (-2.0, 0.04, 'logo'),     # Mi pedali, timpani dokunuslari, derin vurus
}
GRUP = {'motor_arp': 'motor_o', 'motor_pno': 'motor_o', 'motor_syn': 'motor_s', 'motor_ust': 'motor', 'motor_sol': 'motor',
        'ped_syn': 'ped', 'ped_yay': 'ped', 'ped_korno': 'ped', 'tiz_syn': 'tiz', 'tiz_yay': 'tiz',
        'tema_korno': 'tema', 'tema_yay': 'tema', 'tema_ust': 'tema', 'tema_syn': 'tema',
        'bas1': 'bas1', 'bas_derin': 'bas', 'bas_hale': 'hale', 'nabiz_y': 'nabiz'}
# akor sesleri (ses sinifi) olcu olcu: motorda gecis notalarini ayirmak icin
_PC = {'C#m': {1, 4, 8}, 'A': {9, 1, 4}, 'E': {4, 8, 11}, 'B': {11, 3, 6}, 'E/G#': {4, 8, 11}, 'Bsus4>B': {11, 3, 4, 6}}
AKOR_SESLERI = {no: _PC[a] for no, a in AKOR.items()}

# ----------------------------------------------------------------------------
# 3) ORNEKLEYICI  (fluidsynth nota bankasi)
# ----------------------------------------------------------------------------
# DIS DOSYALAR (uc tane; boyut / md5 / lisans / kaynak: dosyanin basindaki BAGIMLILIKLAR).  Arama sirasi:
#   (a) ortam degiskeni tanimliysa YALNIZCA o yol   (b) betigin yanindaki sf/ ve kaynak/   (c) yalnizca FluidR3 icin sistem yolu
_BDAVUL_AD = 'BDrumNewhit_v3_rr1_Sum.wav'
TESLIM_MD5 = '92c288efbaf08c985f3e328a363a536e'       # A5g/muzik.wav (A4g + yeni bitis; A4g: 83317b6795c98df478829379ddff382b)


def _dis_yol(ortam, yanindaki, mutlak, dizin_icinde=None):
    """-> (yol, bakilan yerler).  Ortam degiskeni tanimliysa yalnizca o (dizin_icinde verilmisse degisken bir DIZINDIR);
    degilse once betigin yanindaki, sonra mutlak yol.  Hicbiri yoksa ilk aday doner; kaynak_denetle() acik bir iletiyle durdurur."""
    v = os.environ.get(ortam, '').strip()
    if v:
        v = os.path.abspath(os.path.expanduser(v))
        adaylar = [os.path.join(v, dizin_icinde) if dizin_icinde else v]
    else:
        adaylar = [yanindaki] + ([mutlak] if os.path.abspath(mutlak) != os.path.abspath(yanindaki) else [])
    for a in adaylar:
        if os.path.isfile(a):
            return a, adaylar
    return adaylar[0], adaylar


FR3, _FR3_BAKILAN = _dis_yol('KENZ_SF_FLUIDR3', os.path.join(BURADA, 'sf', 'FluidR3_GM.sf2'),
                             '/usr/share/sounds/sf2/FluidR3_GM.sf2')                               # FluidR3_GM, MIT lisansi (Frank Wen)
GU, _GU_BAKILAN = _dis_yol('KENZ_SF_GU', os.path.join(BURADA, 'sf', 'gu.sf2'),
                           os.path.join(BURADA, 'sf', 'gu.sf2'))                                     # GeneralUser GS 2.0.3 BETA
BDAVUL, _BDAVUL_BAKILAN = _dis_yol('KENZ_MUZIK_KAYNAK', os.path.join(BURADA, 'kaynak', _BDAVUL_AD),
                                   os.path.join(BURADA, 'kaynak', _BDAVUL_AD),
                                   dizin_icinde=_BDAVUL_AD)                                        # VSCO-2-CE, CC0
ONBELLEK = os.path.abspath(os.path.expanduser(os.environ.get('KENZ_MUZIK_ONBELLEK', '').strip()
                                              or os.path.join(BURADA, '_onbellek')))
CIKTI = os.path.join(BURADA, 'a4g')   # ciktilarin yazildigi dizin (depoda: a4g/; A4'un muzik.wav dosyasiyla karismasin); main() '--cikti DIZIN' ile degistirir
# ad -> (yol, bakilan yerler, ortam degiskeni, boyut, md5, nereden alinir, betigin yaninda nereye konur)
DIS_DOSYA = {
    'FluidR3_GM.sf2 (FluidR3 GM ses bankasi, MIT)': (
        FR3, _FR3_BAKILAN, 'KENZ_SF_FLUIDR3', 148398306, 'af289497caf8c76d97fdc67ec8409f05',
        'Debian / Ubuntu paketi fluid-soundfont-gm:  apt install fluid-soundfont-gm  (-> /usr/share/sounds/sf2/FluidR3_GM.sf2)',
        os.path.join('sf', 'FluidR3_GM.sf2')),
    'gu.sf2 (GeneralUser GS 2.0.3 BETA ses bankasi, S. Christian Collins, GeneralUser GS License v2.0)': (
        GU, _GU_BAKILAN, 'KENZ_SF_GU', 32319396, 'bfe69fe5b2702ef7c12c44bd0d34f8f1',
        'bash kaynak_indir.sh  (ya da elle: https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2  -> gu.sf2 adiyla kaydedin)',
        os.path.join('sf', 'gu.sf2')),
    _BDAVUL_AD + ' (VSCO-2-CE orkestra bas davulu vurusu, CC0 1.0)': (
        BDAVUL, _BDAVUL_BAKILAN, 'KENZ_MUZIK_KAYNAK', 367124, 'eadf241dd061a61d335b08d7499df53e',
        'bash kaynak_indir.sh  (ya da elle: https://github.com/sgossner/VSCO-2-CE , depoda Percussion/' + _BDAVUL_AD + ')',
        os.path.join('kaynak', _BDAVUL_AD)),
}
_DENETLENDI = False


def _md5(yol):
    h = hashlib.md5()
    with open(yol, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def kaynak_denetle():
    """Uc dis dosya, fluidsynth ve mido yerinde mi?  Eksik varsa TEK bir acik iletiyle durur: hangi dosya, nerelere
    bakildi, nereden alinir, nereye konur."""
    global _DENETLENDI
    if _DENETLENDI:
        return
    eksik = []
    for ad, (yol, bakilan, ortam, _boyut, _ozet, nereden, koy) in DIS_DOSYA.items():
        if not os.path.isfile(yol):
            tanimli = bool(os.environ.get(ortam, '').strip())
            eksik.append('  EKSIK DOSYA   : %s\n'
                         '    bakilan yer : %s%s\n'
                         '    nereden     : %s\n'
                         '    nereye      : %s  (ya da %s ortam degiskeniyle %s verin)'
                         % (ad, '  |  '.join(bakilan), '   [%s tanimli: yalnizca oraya bakildi]' % ortam if tanimli else '',
                            nereden, os.path.join(BURADA, koy), ortam,
                            'dosyanin bulundugu dizini' if ortam == 'KENZ_MUZIK_KAYNAK' else 'dosyanin yolunu'))
    if shutil.which('fluidsynth') is None:
        eksik.append('  EKSIK PROGRAM : fluidsynth (2.3.4 ile dogrulandi)\n    nereden     : apt install fluidsynth')
    try:
        import mido  # noqa: F401
    except ImportError:
        eksik.append('  EKSIK MODUL   : mido (1.3.3 ile dogrulandi)\n    nereden     : pip install mido')
    if eksik:
        raise SystemExit('bestele.py DURDU: muzigi kurmak icin gereken %d sey bulunamadi; hicbir dosya yazilmadi.\n' % len(eksik)
                         + '\n'.join(eksik))
    _DENETLENDI = True


def kaynak_surum_uyarisi():
    """Teslim edilen kayit BAGIMLILIKLAR'daki dosyalarla cizildi.  Bulunan dosya baska bir surumse UYARIR (durmaz):
    parca ayni kurulur ama cikti bayt bayt ayni olmayabilir."""
    for ad, (yol, _bakilan, _ortam, boyut, ozet, _nereden, _koy) in DIS_DOSYA.items():
        if os.path.getsize(yol) != boyut or _md5(yol) != ozet:
            print('UYARI: %s\n       %s teslim edilen kaydin cizildigi dosya DEGIL (beklenen %d bayt, md5 %s):\n'
                  '       cikti teslim edilen muzik.wav ile bayt bayt ayni olmayabilir.' % (ad, yol, boyut, ozet), file=sys.stderr)


FS_GECIKME = 64          # fluidsynth: nota olayi bir sonraki 64 ornekli blokta baslar (olculdu)

# ad -> (soundfont, banka, program, tur, kuyruk_s, mono mu, stereo genislik)
#   tur 'sus' = tutulan (seviye 0.4-2.0 s RMS'ine gore esitlenir), 'tel' = cekilen/vurulan (ilk 0.4 s)
CALGILAR = {
    'yayli':  (FR3, 0, 48, 'sus', 1.0, False, 0.80),   # FluidR3_GM "Strings" (topluluk)
    'yayli2': (GU, 0, 48, 'sus', 1.0, False, 1.00),    # GeneralUser GS "Fast Strings"
    'korno':  (FR3, 0, 60, 'sus', 0.6, False, 0.90),   # FluidR3_GM "French Horns" (grup)
    'korno1': (GU, 1, 60, 'sus', 0.6, True, 0.0),      # GeneralUser GS "Solo French Horn"
    'korno2': (GU, 0, 60, 'sus', 0.6, False, 1.00),    # GeneralUser GS "French Horns" (grup; en temiz spektrum)
    'kbas':   (FR3, 0, 43, 'sus', 0.6, True, 0.0),     # FluidR3_GM "Contrabass"
    'arp':    (GU, 0, 46, 'tel', 3.2, True, 0.0),      # GeneralUser GS "Orchestral Harp"
    'piyano': (GU, 0, 0, 'tel', 3.5, True, 0.0),       # GeneralUser GS "Grand Piano" (dusuk hiz = yumusak)
    'piyano2': (FR3, 0, 0, 'tel', 3.0, True, 0.0),     # FluidR3_GM "Yamaha Grand Piano" (ust oktav piriltisi: biraz hava)
    'cello':  (GU, 0, 42, 'sus', 0.4, True, 0.0),      # GeneralUser GS "Cello" (motivasyon basi: kisa marcato / spiccato notalar)
    # A5 BITISI icin AYRI adlar (ayni ses bankasi programlari): yeni notalar eski calgilarin nota bankasina girmez, boylece montajin
    # ornekleri (basim sirasi, seviye esitlemesi) A4 ile bayt bayt ayni kalir
    's_arp':    (GU, 0, 46, 'tel', 3.2, True, 0.0),    # GeneralUser GS "Orchestral Harp"
    's_piyano': (GU, 0, 0, 'tel', 3.5, True, 0.0),     # GeneralUser GS "Grand Piano"
    's_korno':  (GU, 1, 60, 'sus', 0.8, True, 0.0),    # GeneralUser GS "Solo French Horn" (olculen en duragan, en temiz tutulan ses)
    's_yayli':  (GU, 0, 48, 'sus', 1.0, False, 1.00),  # GeneralUser GS "Fast Strings"
    's_kbas':   (FR3, 0, 43, 'sus', 0.8, True, 0.0),   # FluidR3_GM "Contrabass" (Mi2 / La2 / Si2 temiz)
    's_cello':  (GU, 0, 42, 'sus', 0.8, True, 0.0),    # GeneralUser GS "Cello" (Do#3: kontrbas orneginin 5. / 6. armonigi sert)
    's_timp':   (FR3, 0, 47, 'tel', 2.0, True, 0.0),   # FluidR3_GM "Timpani" (Mi2: temiz, derin, neredeyse saf ton)
}


def _fs_bas(sf2, banka, prog, notalar, kuyruk, egim=None):
    """notalar: [(midi, hiz, sure_s)]. Her nota ayri bir yuvaya basilir; (2, n) dizileri doner.
    1 tik = 1 ms; yuvalar 4 ms'nin (= 192 ornek = 3 fluidsynth blogu) kati -> ornek hassasiyeti."""
    kaynak_denetle()
    import mido
    anahtar = hashlib.md5(repr((os.path.basename(sf2), banka, prog, notalar, kuyruk, egim)).encode()).hexdigest()[:20]
    os.makedirs(ONBELLEK, exist_ok=True)
    dosya = os.path.join(ONBELLEK, anahtar + '.npz')
    if os.path.exists(dosya):
        z = np.load(dosya)
        return [z['n%d' % i].astype(np.float64) for i in range(len(notalar))]
    mid = mido.MidiFile(ticks_per_beat=500)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=500000, time=0))
    tr.append(mido.Message('control_change', control=0, value=banka, time=0))
    tr.append(mido.Message('program_change', program=prog, time=0))
    t, son, bas, olay = 1000, 0, [], []
    for i, (p, v, d) in enumerate(notalar):
        dm = int(round(d * 1000))
        b = 0 if egim is None else int(round(-egim[i] / 200.0 * 8192))       # sent -> pitch bend (+-200 sent)
        olay.append((t - 8, 'bend', max(-8191, min(8191, b)), 0))
        olay.append((t, 'on', p, v))
        olay.append((t + dm, 'off', p, 0))
        bas.append(t)
        t = (t + dm + int(kuyruk * 1000) + 15) // 4 * 4
    for (tt, k, p, v) in olay:
        if k == 'bend':
            tr.append(mido.Message('pitchwheel', pitch=p, time=tt - son))
        else:
            tr.append(mido.Message('note_on' if k == 'on' else 'note_off', note=p, velocity=v, time=tt - son))
        son = tt
    tr.append(mido.Message('control_change', control=120, value=0, time=t + 500 - son))
    with tempfile.TemporaryDirectory() as td:
        mf, wf = os.path.join(td, 'b.mid'), os.path.join(td, 'b.wav')
        mid.save(mf)
        r = subprocess.run(['fluidsynth', '-ni', '-g', '1.0', '-r', str(SR), '-R', '0', '-C', '0',
                            '-o', 'synth.polyphony=256', '-O', 'float', '-T', 'wav', '-F', wf, sf2, mf],
                           capture_output=True, text=True)
        if not os.path.exists(wf):
            raise RuntimeError('fluidsynth basarisiz: ' + r.stderr[-500:])
        x, sr = sf.read(wf, always_2d=True, dtype='float64')
        assert sr == SR
    out = []
    for s, (p, v, d) in zip(bas, notalar):
        a = s * 48 + FS_GECIKME
        b = a + int((d + kuyruk) * SR)
        seg = x[a:b].T.copy()
        if seg.shape[1] < b - a:
            seg = np.pad(seg, ((0, 0), (0, b - a - seg.shape[1])))
        out.append(seg)
    np.savez(dosya, **{'n%d' % i: o.astype(np.float32) for i, o in enumerate(out)})
    return out


def _sent_olc(mono, midi, harmonikler=(1, 2)):
    """Akort sapmasi (sent): temel ve 2. armonik cevresindeki +-45 sentlik bantlarin guc agirlik merkezi."""
    nfft = len(mono)
    S = np.abs(np.fft.rfft(mono * np.hanning(nfft))) ** 2
    f = np.fft.rfftfreq(nfft, 1.0 / SR)
    f0 = hz(midi)
    pay, payda = 0.0, 0.0
    for k in harmonikler:
        b = (f > k * f0 * 2 ** (-45 / 1200.0)) & (f < k * f0 * 2 ** (45 / 1200.0))
        if b.sum() < 3 or S[b].sum() <= 0:
            continue
        fm = (f[b] * S[b]).sum() / S[b].sum()
        w = np.sqrt(S[b].sum())
        pay += w * 1200 * np.log2(fm / (k * f0))
        payda += w
    return pay / payda if payda > 0 else 0.0


class Calgi:
    """Bir soundfont sesi: istenen (perde, hiz) notalarini basar, akordunu ve seviyesini esitler."""

    def __init__(self, ad):
        self.ad = ad
        (self.sf2, self.banka, self.prog, self.tur, self.kuyruk, self.mono, self.genislik) = CALGILAR[ad]
        self.istek = {}          # (midi, hiz) -> en uzun sure (s)
        self.nota = {}
        self.sent = {}

    def iste(self, midi, hiz, sure_s):
        k = (int(midi), int(hiz))
        self.istek[k] = max(self.istek.get(k, 0.0), float(sure_s))

    def hazirla(self):
        if not self.istek:
            return
        anahtarlar = sorted(self.istek)
        # 1. gecis: kalibrasyon (akort olcumu) -- 2.6 s'lik notalar
        kal = _fs_bas(self.sf2, self.banka, self.prog, [(p, v, 2.6) for (p, v) in anahtarlar], self.kuyruk)
        sent = []
        for (p, v), x in zip(anahtarlar, kal):
            m = x.mean(axis=0)
            if self.tur == 'sus':
                c = _sent_olc(m[int(0.5 * SR):int(2.5 * SR)], p)
            else:
                c = _sent_olc(m[int(0.03 * SR):int(1.2 * SR)], p, harmonikler=(1,))
            sent.append(float(np.clip(c, -25, 25)))
        # 2. gecis: gercek notalar, akort duzeltmesi pitch-bend ile
        notalar = [(p, v, round(self.istek[(p, v)] + 0.05, 2)) for (p, v) in anahtarlar]
        ham = _fs_bas(self.sf2, self.banka, self.prog, notalar, self.kuyruk, egim=sent)
        for (p, v), x, c in zip(anahtarlar, ham, sent):
            if self.mono:
                m = x.mean(axis=0)
                x = np.vstack([m, m])
            else:
                mid, yan = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
                # sol/sag dengesi esitlenir (bazi ornekler tusa gore kayik), genislik daraltilir
                gl, gr = np.sqrt(np.mean(x[0] ** 2) + 1e-20), np.sqrt(np.mean(x[1] ** 2) + 1e-20)
                yan = (x[0] / gl - x[1] / gr) * 0.5 * np.sqrt(gl * gr)
                x = np.vstack([mid + self.genislik * yan, mid - self.genislik * yan])
            if self.tur == 'sus':
                seg = x[:, int(0.4 * SR):int(min(2.0, self.istek[(p, v)]) * SR)]
                if seg.shape[1] < 2000:
                    seg = x[:, :int(self.istek[(p, v)] * SR)]
            else:
                seg = x[:, :int(0.4 * SR)]
            rms = np.sqrt(np.mean(seg ** 2) + 1e-20)
            self.nota[(p, v)] = x * (0.1 / rms)
            self.sent[(p, v)] = c

    def al(self, midi, hiz):
        return self.nota[(int(midi), int(hiz))]


# ----------------------------------------------------------------------------
# 4) SENTEZ  (numpy)
# ----------------------------------------------------------------------------
def zarf(n, atak, birak):
    """Yukseltilmis-kosinus atak ve birakma (tik olmasin)."""
    e = np.ones(n)
    na = max(2, min(int(atak * SR), n // 2))
    nb = max(2, min(int(birak * SR), n - na))
    e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return e


def ag2(x):
    return 1.0 / np.sqrt(1 + x ** 4)


def synth_ped(m, sure, fc, atak=0.6, birak=1.0, tohum=0, det=6.0, sonum=None, tek=False):
    """Yuvarlak analog synth pedi: 3 hafif akortsuz osilator (testere, 1/k^1.25), 2 kutuplu AG filtre.
    Toplamsal kurulur -> ortusme yok, kismi sesler tam armonik. Stereo (2, n)."""
    r = np.random.RandomState(7000 + tohum)
    f0 = hz(m)
    n = sure + int(birak * SR)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    # tek=True: tek osilator, ortada (uc akortsuz osilatorun rastgele fazli toplami tutulan tek bir notada seviyeyi dalgalandirir)
    for dk, pan in (((0.0, 0.0),) if tek else ((-1.0, -0.9), (0.13, 0.0), (0.92, 0.9))):
        f = f0 * 2 ** ((dk * det + r.uniform(-1, 1) * det / 8.0) / 1200)
        vib = 0.0012 * np.sin(2 * np.pi * (4.3 + 0.7 * r.rand()) * t + r.uniform(0, 6.28))
        faz = 2 * np.pi * f * (t + np.cumsum(vib) / SR) + r.uniform(0, 6.28)
        K = max(1, int(min(7000.0, 5.0 * fc) // f))
        y = np.zeros(n)
        for k in range(1, K + 1):
            y += (1.0 / k ** 1.25) * (1 if k % 2 else -1) * ag2(k * f / fc) * np.sin(k * faz)
        th = (pan + 1) * np.pi / 4
        out[0] += np.cos(th) * y
        out[1] += np.sin(th) * y
    e = zarf(n, atak, birak)
    if sonum:
        e = e * np.exp(-np.maximum(t - sure / SR * 0.0, 0) / sonum)
    return out * e * 0.5 * (f0 / 330.0) ** -0.25


def synth_tus(m, sure_s, tau, parlak=0.5, atak=0.010, rng=None, us=1.35, det=2.5, faz_ref=None):
    """Sicak analog 'tus' / cekme sesi: tam armonik kismi sesler (1/k^us), tizler daha cabuk soner,
    +-det sentlik iki katman (det = 0: tek, vurusuz). Yumusak atak. Mono.
    faz_ref verilirse (ayni notanin ornek katmanlari, mono): her kismi ses, ornekteki ayni frekansin FAZINDA baslar ->
    tus govdesi orneklere her notada eklenir (rastgele ya da sabit bir faz farkiyla goturmez)."""
    f0 = hz(m)
    n = int(sure_s * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    K = max(2, int(min(6000.0, (3.0 + 9.0 * parlak) * f0, 5500.0) // f0))
    if faz_ref is not None:
        for k in range(1, K + 1):
            a = (1.0 / k ** us) * (0.35 + 0.65 * parlak if k > 1 else 1.0)
            faz, _ = faz_olc(faz_ref, 0, k * f0, min(len(faz_ref), int(0.080 * SR)))
            y += 2.0 * a * np.exp(-t / (tau / k ** 0.65)) * np.cos(2 * np.pi * k * f0 * t + faz)
        return 0.5 * y * zarf(n, atak, min(0.25, sure_s / 3)) * (f0 / 440.0) ** -0.30
    for sgn in ((-1.0, 1.0) if det > 0 else (0.0, 0.0)):       # det = 0: tek osilator (kuyrukta vuru / dalgalanma olmaz)
        f = f0 * 2 ** (sgn * det / 1200)
        ph = rng.uniform(0, 2 * np.pi) if (rng is not None and det > 0) else 0.0
        for k in range(1, K + 1):
            a = (1.0 / k ** us) * (0.35 + 0.65 * parlak if k > 1 else 1.0)
            y += a * np.exp(-t / (tau / k ** 0.65)) * np.sin(k * (2 * np.pi * f * t + ph))
    return 0.5 * y * zarf(n, atak, min(0.25, sure_s / 3)) * (f0 / 440.0) ** -0.30


def nabiz_zarfi(n, atak, tau, birak=0.025):
    """Marcato / spiccato zarfi: yukseltilmis-kosinus atak (12-30 ms: yumusak ama belirgin), ustel sonum, kisa birakma."""
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    na = max(2, min(int(atak * SR), n // 2))
    nb = max(2, min(int(birak * SR), n - na))
    e[:na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return e


NABIZ_GOVDE_K = 6          # govdenin kismi ses sayisi (ust siniri ayrica ~520 Hz)


def nabiz_govde_gen(f0, parlak):
    """Govdenin kismi ses genlikleri: 1/k^us (us: 2.2 -> 1.2, parlaklikla acilir); 5. armonik bastirilir (minor akorda
    kokun 5. armonigi Mi# olur ve Mi ile surtusur); yuva agirligi 1/(1+(f/180)^4): govde ~70-250 Hz'de yasar,
    ustunu cello ornegi tasir. -> [(k, genlik)]"""
    us = 2.2 - 1.0 * parlak
    kose = 145.0 if f0 < 108.0 else 180.0      # La2'nin altindaki notalarda (Do#2, Mi2, Sol#2) 2.-4. kismi sesler ~3-6 dB koyu: 80-100 Hz arayla
    out = []                                   # dizilen kismi sesler puruz yapiyordu; bu notalarin tanimini bir oktav ustteki cello tasir
    for k in range(1, NABIZ_GOVDE_K + 1):
        fk = k * f0
        if fk > 520.0:
            break
        out.append((k, k ** -us * (0.25 if k == 5 else 1.0) / (1.0 + (fk / kose) ** 4)))
    r = np.sqrt(sum(a * a for (_, a) in out))            # perdeye gore yari esitleme: pes notalar (Do#2) tiz notalardan (Si3)
    return [(k, a / np.sqrt(r)) for (k, a) in out]        # ~6 dB guclu kalir (agirlik), 13 dB degil (olcu olcu seviye oynamasin)


def faz_olc(ref, t0, f, n):
    """ref[t0:t0+n] icinde f frekansli bilesenin fazi (cos referansli) ve genligi: Hann pencereli tek frekans izdusumu."""
    seg = ref[t0:t0 + n]
    k = np.arange(len(seg))
    w = np.hanning(len(seg))
    c = np.sum(seg * w * np.exp(-2j * np.pi * f * k / SR))
    return float(np.angle(c)), float(2 * abs(c) / (w.sum() + 1e-12))


def sinus_katman(f, bas, n, atak, birak_n, faz_t0=0.0):
    """Saf sinus; faz, nota basindan olculen zamana gore (butun katmanlar ayni anda sifir fazda baslar)."""
    t = (np.arange(n) + faz_t0) / SR
    y = np.sin(2 * np.pi * f * t)
    e = np.ones(n)
    na = int(atak * SR)
    e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    e[n - birak_n:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(birak_n) + 1) / birak_n)
    return y * e


def vurus_sesi(f_son=41.2034, sure_s=2.2):
    """Varis vurusu: kece tokmakli bas davul benzeri derin, yumusak ton. Perde 2.1x'ten f_son'a (Mi1) kayar;
    kayma bittikten sonra K2 sinusuyle ayni fazdadir (birbirini goturmez)."""
    n = int(sure_s * SR)
    t = np.arange(n) / SR
    f = f_son * (1.0 + 1.1 * np.exp(-t / 0.035))
    faz = 2 * np.pi * np.cumsum(f) / SR
    faz -= (faz[-1] - 2 * np.pi * f_son * t[-1])            # asimptotik olarak sin(2 pi f_son t)
    y = np.sin(faz) * np.exp(-t / 0.55)
    return y * zarf(n, 0.010, 0.4)


# ----------------------------------------------------------------------------
# 5) ICRA
# ----------------------------------------------------------------------------
class Kanal:
    def __init__(self):
        self.x = np.zeros((2, N))

    def ekle(self, bas, sig, pan=0.0, kazanc=1.0):
        if bas < 0:
            sig = sig[..., -bas:]
            bas = 0
        if sig.ndim == 1:
            n = min(len(sig), N - bas)
            if n <= 0:
                return
            th = (pan + 1) * np.pi / 4
            self.x[0, bas:bas + n] += kazanc * np.cos(th) * sig[:n] * np.sqrt(2) * 0.7071
            self.x[1, bas:bas + n] += kazanc * np.sin(th) * sig[:n] * np.sqrt(2) * 0.7071
        else:
            n = min(sig.shape[1], N - bas)
            if n <= 0:
                return
            gl = np.cos((pan + 1) * np.pi / 4) * np.sqrt(2)
            gr = np.sin((pan + 1) * np.pi / 4) * np.sqrt(2)
            self.x[0, bas:bas + n] += kazanc * gl * sig[0, :n]
            self.x[1, bas:bas + n] += kazanc * gr * sig[1, :n]


def db(v):
    return 10 ** (v / 20.0)


def nabiz_notalari():
    """NABIZ verisini cozer -> [dict(t0, n (ornek), no, vurus, izgara, sure_vurus, sesler=[(midi, f0, dB)], vurgu_db)]
    Akort: kokler esit tamperaman (bas katmanlariyla ayni), akorun beslisi kokun tam 3/2 kati (K4 sinusleriyle ayni perde)."""
    out = []
    for no in sorted(NABIZ):
        izgara, metin = NABIZ[no]
        adimlar = metin.split()
        assert abs(len(adimlar) * izgara - 4.0) < 1e-9, 'olcu %d: adim sayisi yanlis' % no
        kok = NABIZ_KOK[AKOR[no]]
        i = 0
        while i < len(adimlar):
            a = adimlar[i]
            j = i + 1
            while j < len(adimlar) and adimlar[j] == '-':
                j += 1
            if a not in ('.', '-'):
                vurus = i * izgara
                sure = (j - i) * izgara
                sesler = []
                for q, ad in enumerate(a.split('+')):
                    m = nn(ad)
                    f0 = hz(m - 7) * 1.5 if (m - kok) % 12 == 7 else hz(m)
                    sesler.append((m, f0, 0.0 if q == 0 else (-5.5 if no >= 18 else -3.5)))   # son kademelerde ust oktav ana ses, alt oktav agirlik (-5.5 dB)
                # vurgu: olcu basi en guclu, 3. vurus, sonra 2. ve 4. vurus; vurus disi sekizlik / onaltilik hafif
                if izgara >= 2.0:
                    v = 0.0
                elif vurus == 0:
                    v = 0.0
                elif vurus == 2.0:
                    v = -1.0
                elif vurus == int(vurus):
                    v = -2.0
                elif vurus * 2 == int(vurus * 2):
                    v = -5.5                                             # vurus disi sekizlik (eskiden -5: olculen vurgu derinligi 1-3 dB'de kaliyordu)
                else:
                    v = -7.0
                if 18 <= no <= 22 and vurus >= 2.5:                       # auftakt: sonraki olcuye tirmanan kresendo (vurus disi notalar yine vurusun altinda kalir)
                    v = {2.5: -5.5, 3.0: -2.0, 3.25: -4.5, 3.5: -3.5, 3.75: -2.5}[vurus]
                if no == 23:                                             # son olcu: kosu boyunca kresendo; kosunun zayif notalari daha az geri cekilir
                    v = {-5.5: -4.5, -7.0: -5.0}.get(v, v)               # (telefon bandinda da her nota ayri bir baslangic olarak olculsun)
                    v += -2.0 + 3.0 * vurus / 4.0
                out.append(dict(t0=ob(no, vurus), n=int(round(sure * VURUS)), no=no, vurus=vurus, izgara=izgara,
                                sure=sure, sesler=sesler, vurgu=v))
            i = j
    return out


def nabiz_par(sure):
    """Nota degerine gore zarf: (atak s, sonum sabiti s, en uzun ses suresi s). Kademe yukseldikce atak belirginlesir."""
    if sure >= 4.0:
        return NABIZ_ATAK[0], 0.55, 1.90
    if sure >= 2.0:
        return NABIZ_ATAK[1], 0.45, 1.22
    if sure >= 1.0:
        return NABIZ_ATAK[2], 0.28, 0.615
    if sure >= 0.5:
        return NABIZ_ATAK[3], 0.19, 0.304
    return NABIZ_ATAK[4], 0.11, 0.150


def motor_notalari():
    """Motorun 23 olculuk nota dizisi: [(ornek, midi, olcu, adim)]."""
    def gecis(alt, ust, akor_adi):
        """alt < ust iki akor sesi arasindaki gecis notasi: akorun pentatonik komsulari (major akorda 2. ve 6.,
        minor akorda 4. ve 7. derece) icinden ust sese en yakin olan. Boylece gecis notalari hic buyuk yedili,
        tritona ya da dominant yedili olusturmaz; uygun ses yoksa alt ses yinelenir."""
        kok = {'C#m': 1, 'A': 9, 'E': 4, 'B': 11, 'E/G#': 4, 'Bsus4': 11, 'Bacik': 11}[akor_adi]
        izinli = {5, 10} if akor_adi == 'C#m' else {2, 9}
        for m in range(ust - 1, alt, -1):
            if (m - kok) % 12 in izinli:
                return m
        return alt
    out = []
    for no in range(1, 24):
        bolum, desen = MOTOR_PLAN[no]
        akor = AKOR[no]
        for i, s in enumerate(MOTOR_DESEN[desen]):
            a = akor
            if akor == 'Bsus4>B':
                a = 'Bsus4' if i < 8 else 'B'
            if no in (8, 16) and i >= 12:
                a = 'Bacik'                      # tema Mi'den gecerken Re# calinmaz
            yuva = nl(MOTOR_YUVA[bolum][a])
            if s == int(s):
                m = yuva[int(s)]
            else:
                lo, hi = yuva[int(np.floor(s))], yuva[int(np.ceil(s))]
                m = gecis(lo, hi, a)
            out.append((ob(no) + i * ONALTI, m, no, i))
    return out


def baglilar(tablo, ilk, son):
    """Olcu->nota tablosundan, ardisik olculerde suren perdeleri tek uzun nota yapar.
    Deger demet ise olcu iki yariya bolunur. -> [(midi, baslangic_ornek, bitis_ornek)]"""
    dilimler = []
    for no in range(ilk, son + 1):
        v = tablo.get(no)
        if v is None:
            continue
        if isinstance(v, tuple):
            dilimler.append((ob(no), ob(no, 2), set(nl(v[0]))))
            dilimler.append((ob(no, 2), ob(no + 1), set(nl(v[1]))))
        else:
            dilimler.append((ob(no), ob(no + 1), set(nl(v))))
    acik, sonuc = {}, []
    onceki_bitis = None
    for (a, b, kume) in dilimler:
        if onceki_bitis is not None and a != onceki_bitis:
            for m in list(acik):
                sonuc.append((m, acik.pop(m), onceki_bitis))
        for m in list(acik):
            if m not in kume:
                sonuc.append((m, acik.pop(m), a))
        for m in kume:
            if m not in acik:
                acik[m] = a
        onceki_bitis = b
    for m in list(acik):
        sonuc.append((m, acik.pop(m), onceki_bitis))
    return sorted(sonuc, key=lambda x: (x[1], x[0]))


def olcu_degeri(tablo, ornek):
    """Olcu basi tablosundan (24 deger) verilen ornekteki dogrusal ara deger."""
    return float(np.interp(ornek, [ob(i + 1) for i in range(len(tablo))], tablo))


def icra(midi_yaz=True):
    kaynak_denetle()
    rng = np.random.RandomState(20261203)
    C = {ad: Calgi(ad) for ad in CALGILAR}
    K = {ad: Kanal() for ad in list(MIKS) + list(MIKS_SON)}
    isler = []            # ertelenmis yerlestirmeler: ornekler basildiktan sonra calisir
    midi_olay = {}        # calgi adi -> [(ornek, midi, hiz, sure_ornek)]  (belgeleme icin MIDI)

    def sus(kanal, calgi, t0, t1, midi, kaz_db=0.0, pan=0.0, atak=0.08, birak=0.25, on_cek=0.0,
            sekil=None, hiz=90, kes_hz=None):
        """Tutulan ornek nota: [t0, t1) + birakma. on_cek: yavas atakli ornekler vurustan once baslar."""
        sure = (t1 - t0) / SR + on_cek
        C[calgi].iste(midi, hiz, sure + birak + 0.05)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, t1 - t0))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((sure + birak) * SR))
            e = zarf(n, atak, birak)
            if sekil is not None:
                tn = np.arange(n) / max(1, n - 1)
                e = e * db(np.interp(tn, sekil[0], sekil[1]))
            xs = x[:, :n]
            if kes_hz:
                xs = ss.sosfilt(ss.butter(4, kes_hz, 'low', fs=SR, output='sos'), xs, axis=-1)
            K[kanal].ekle(t0 - int(on_cek * SR), xs * e, pan, db(kaz_db))
        isler.append(yap)

    def tel(kanal, calgi, t0, midi, hiz, kaz_db=0.0, pan=0.0, tau=None, uzun=1.4, kes_hz=None):
        """Cekilen / vurulan ornek nota; tau ile ek ustel sonum, kes_hz ile nota basi parlaklik."""
        C[calgi].iste(midi, hiz, uzun)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, int(0.25 * SR)))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((uzun + 0.3) * SR))
            y = x[0, :n].copy()
            t = np.arange(n) / SR
            e = zarf(n, 0.002, 0.3)
            if tau:
                e = e * np.exp(-t / tau)
            if kes_hz:
                y = ss.lfilter(*ss.butter(1, min(kes_hz, 20000.0), 'low', fs=SR), y)
            K[kanal].ekle(t0, y * e, pan, db(kaz_db))
        isler.append(yap)

    # ============ MOTOR: olcu 1-23, kesintisiz onaltilik =====================================
    notalar = motor_notalari()
    ort = {}
    for (t0, m, no, i) in notalar:
        ort.setdefault(no, []).append(m)
    ort = {no: float(np.mean(v)) for no, v in ort.items()}
    for (t0, m, no, i) in notalar:
        p = olcu_degeri(PARLAK, t0)
        akor_sesi = (m % 12) in AKOR_SESLERI[no]
        # M1: seviyeler artik deterministik oldugu icin vurgular yumusatildi (+5 / +4 -> +3.5 / +2 dB): vurus "hafifce ama acikca" duyulur
        vurgu = 3.5 if i == 0 else (2.0 if i % 4 == 0 else (0.0 if i % 2 == 0 else -1.0))
        if i == 0 and 2 <= no <= 5:
            vurgu += 1.0                                  # acilista olcu basi 1 dB daha belirgin (yukselisi ana fader degil calgi tasisin)
        if no == 1:
            vurgu += -8.0 + 8.0 * i / 15.0               # acilis: sessizlikten kresendo
        oyn = float(np.clip(rng.normal(0, 0.8), -1.5, 1.5))    # dogal seviye oynamasi (+-1.5 dB)
        v_db = vurgu + oyn
        parl = rng.uniform(0.8, 1.25)                     # nota basi parlaklik oynamasi
        gen = 0.30 + 0.35 * max(0.0, 1.0 - p / 0.30)        # S10: acilista motor daha genis yayilir (ilk 22.5 s neredeyse monoydu)
        pan = float(np.clip(gen * (m - ort[no]) / 12.0 + rng.uniform(-0.03, 0.03), -0.55, 0.55))
        tau = (0.24 - 0.06 * p) * (1.0 if akor_sesi else 0.6)   # gecis notalari kisa: adim adim sesler ust uste binmesin
        hiz_arp = int(np.clip(round((64 + 4 * vurgu + 2 * oyn) / 6.0) * 6, 40, 100))
        hiz_pno = int(np.clip(round((58 + 10 * p + 3 * vurgu) / 6.0) * 6, 30, 84))     # M2: piyano bastan itibaren daha dolu calinir (46 -> 58)
        if m <= nn('B5'):
            tel('motor_arp', 'arp', t0, m, hiz_arp, v_db, pan, tau=tau, uzun=1.0,
                kes_hz=(3600 + 9000 * p) * parl)                                  # M2: ornek katmanlari acilir (2200 -> 3600 Hz)
        tel('motor_pno', 'piyano', t0, m, hiz_pno, v_db, -pan * 0.6, tau=tau, uzun=1.0,
            kes_hz=(3000 + 8000 * p) * parl)                                      # M2: (1700 -> 3000 Hz)
        # M1 (seviye piyangosu): eskiden +-2.5 sentlik iki osilator RASTGELE fazla basliyordu; vuru suresi notadan uzun
        # oldugu icin her nota rastgele bir seviyede donuyordu (std 3.4-5.1 dB). Artik tek fazli (det = 0): her nota yazilan seviyede.
        rng.uniform(0, 2 * np.pi); rng.uniform(0, 2 * np.pi)      # eski iki faz cekilip atilir: oteki oynamalar secilen yorumla ayni kalir
        # M2 (sinuse yakin acilis): tus govdesine gercek armonikler (2. armonik ~ -11 dB, 3. ~ -16 dB; eskiden -20 dB ve 3 kismi ses)
        # M1: govde, ayni notanin arp + piyano ornekleri yerlestikten SONRA, onlarin fazinda sentezlenir (ertelenmis is)
        def tus_yap(t0=t0, m=m, tau=tau, p=p, pan=pan, kaz=0.42 * db(v_db + (1.0 if i % 4 == 0 else 0.0))):
            ref = (K['motor_arp'].x[:, t0:t0 + int(0.080 * SR)] + K['motor_pno'].x[:, t0:t0 + int(0.080 * SR)]
                   + K['motor_syn'].x[:, t0:t0 + int(0.080 * SR)]).sum(axis=0)
            sig = synth_tus(m, 0.8, tau=tau * 0.9, parlak=0.40 + 0.25 * p, atak=0.008, rng=None, us=1.5, det=0.0, faz_ref=ref)
            K['motor_syn'].ekle(t0, sig, pan * (0.5 + 0.4 * max(0.0, 1.0 - p / 0.30)), kaz)
        isler.append(tus_yap)
        if m + 12 <= nn('B5') and ((no >= 14 and i % 2 == 0) or (no >= 10 and i % 4 == 0)):   # ust oktav piriltisi: olcu 10'dan vuruslarda, 14'ten sekizliklerde
            tel('motor_ust', 'piyano2', t0, m + 12, 66, v_db + ((1.5 if i == 0 else 2.0) if i % 4 == 0 else -5.0) - (3.0 if no < 14 else 0.0),   # +1.5 / +2: yumusatilan vurgu piriltiyi geri cekmesin (secilen kayittaki seviye)
                 -pan * 1.6, tau=0.20, uzun=0.9, kes_hz=12000 * parl)
        # sol el: her vurusta kok / besli (olcu 2'den itibaren)
        if i % 4 == 0 and no >= 2:
            a = AKOR[no]
            if a == 'Bsus4>B':
                a = 'Bsus4'
            ms = nn(SOL_EL[a][(i // 4) % 2])
            if no in (10, 11, 18):
                ms = nn('C#4')                               # S3: Do# minorun kalin olculerinde sol el yalnizca Do#4 (Do#3'u artik motivasyon basi veriyor)
            g = (1.5 if i == 0 else 0.0) + oyn * 0.5 + (3.5 if 10 <= no <= 13 else (2.0 if no >= 14 else 0.0))
            tel('motor_sol', 'piyano', t0, ms, 60, g, 0.05, tau=0.30, uzun=1.2, kes_hz=2000 + 3000 * p)
            tel('motor_sol', 'arp', t0, ms, 76, g - 1.0, -0.05, tau=0.30, uzun=1.2, kes_hz=3000 + 3000 * p)

    # ============ PED: analog synth + kornolar + yaylilar; akor degisiminde yeniden calinir ============
    araliklar, bas_no = [], 1
    for no in range(2, 25):                                # ayni akorun suren olculeri tek aralik
        if no == 24 or AKOR[no] != AKOR[bas_no]:
            araliklar.append((bas_no, no - 1))
            bas_no = no
    kokler = {'C#m': 1, 'A': 9, 'E': 4, 'B': 11, 'E/G#': 4, 'Bsus4>B': 11}
    j = 0
    for (n0, n1) in araliklar:
        kok = kokler[AKOR[n0]]
        for (m, a, b) in baglilar(PED, n0, n1):
            j += 1
            no = a // OLCU + 1
            p = olcu_degeri(PARLAK, a)
            son = (b >= T_VARIS)
            ilk = (a == 0)
            agr = 0.0 if m % 12 == kok else -5.0             # kok one cikar (telefon hoparlorunde de kok okunur)
            sig = synth_ped(m, b - a - (0 if son else int(0.06 * SR)), 800 + 1700 * p,          # M2: ped de acilir (480 -> 800 Hz)
                            atak=1.4 if ilk else (0.5 if no < 14 else 0.30), birak=0.06 if son else 0.32, tohum=j)
            K['ped_syn'].ekle(a, sig, 0.0, 0.5 * db(agr))
            if no >= 10:                                      # yaylilar tam tema ile girer
                sus('ped_yay', 'yayli2', a, b, m, kaz_db=agr, pan=0.0, atak=0.45, birak=0.07 if son else 0.30)
                sus('ped_yay', 'yayli', a, b, m, kaz_db=agr - 5.0, pan=0.0, atak=0.45, birak=0.07 if son else 0.30)
            if no >= 6 and m <= nn('A4'):                     # korno pedi (olcu 6'dan): alttaki sesler
                sus('ped_korno', 'korno2', a, b, m, kaz_db=agr, pan=0.08, atak=0.30, birak=0.07 if son else 0.30)
        for (m, a, b) in baglilar(TIZ, n0, n1):
            j += 1
            son = (b >= T_VARIS)
            p = olcu_degeri(PARLAK, a)
            sig = synth_ped(m, b - a - (0 if son else int(0.06 * SR)), 900 + 1500 * p, atak=1.0 if a == ob(14) else 0.35,
                            birak=0.06 if son else 0.32, tohum=500 + j, det=5.0)
            K['tiz_syn'].ekle(a, sig, 0.0, 0.5)
            sus('tiz_yay', 'yayli2', a, b, m, kaz_db=0.0 if m < nn('A5') else -2.0, pan=-0.20,
                atak=1.0 if a == ob(14) else 0.35, birak=0.07 if son else 0.30)
            sus('tiz_yay', 'yayli', a, b, m, kaz_db=-4.0, pan=0.20, atak=1.0 if a == ob(14) else 0.35,
                birak=0.07 if son else 0.30)
        for (m, a, b) in baglilar(KORNO_ARMONI, n0, n1):
            sus('tema_korno', 'korno2', a, b, m, kaz_db=-4.0 if m % 12 == kok else -7.0, pan=0.0, atak=0.10,
                birak=0.07 if b >= T_VARIS else 0.25)

    # ============ TEMA ===============================================================================
    def tema_cal(liste, oktav, kanallar, kaz=0.0, ust_sinir=None):
        """kanallar: [(kanal, calgi, kaz_db, pan, atak, on_cek)]"""
        for q, (no, v0, sv, ad) in enumerate(liste):
            m = nn(ad) + 12 * oktav
            if ust_sinir is not None and m > ust_sinir:
                continue
            a, b = ob(no, v0), ob(no, v0 + sv)
            son = (b >= T_VARIS)
            uzun = sv >= 3
            sekil = ([0, 0.45, 1.0], [-1.0, 0.6, -0.8]) if uzun else None      # uzun notalar nefes alir
            for (kanal, calgi, kdb, pan, atak, on_cek) in kanallar:
                sus(kanal, calgi, a, b + (0 if son else int(0.03 * SR)), m, kaz_db=kaz + kdb, pan=pan, atak=atak,
                    birak=0.07 if son else 0.18, on_cek=on_cek, sekil=sekil)

    def tema_synth(liste, oktav, kaz_db, fc0, fc1, kanal='tema_syn'):
        for q, (no, v0, sv, ad) in enumerate(liste):
            a, b = ob(no, v0), ob(no, v0 + sv)
            m = nn(ad) + 12 * oktav
            fc = max(fc0 + (fc1 - fc0) * (no - 10) / 13.0, 2.2 * hz(m))
            sig = synth_ped(m, b - a, fc, atak=0.07, birak=0.06 if b >= T_VARIS else 0.20, tohum=900 + 31 * oktav + q, det=4.0)
            K[kanal].ekle(a, sig, 0.0, 0.5 * db(kaz_db))

    KORNOLAR = [('tema_korno', 'korno2', 0.0, -0.08, 0.06, 0.0), ('tema_korno', 'korno', -3.0, 0.10, 0.07, 0.0),
                ('tema_korno', 'korno1', -4.0, 0.0, 0.06, 0.0)]
    # on duyum (olcu 6-9): tek korno, uzakta
    tema_cal(TEMA_PARCA, 0, [('tema_korno', 'korno1', -8.0, -0.05, 0.10, 0.0), ('tema_korno', 'korno2', -12.0, 0.05, 0.12, 0.0)])
    # tam tema (olcu 10-17): kornolar + cello bolgesinde yaylilar, Mi3 oktavi
    tema_cal(TEMA, 0, KORNOLAR + [('tema_yay', 'yayli2', 0.0, 0.14, 0.14, 0.04), ('tema_yay', 'yayli', -3.0, -0.14, 0.14, 0.04)])
    tema_synth(TEMA, 0, -6.0, 700.0, 900.0)
    # gun dogumu (olcu 14-17): ust oktav katilir (yaylilar + sicak synth)
    gd = [x for x in TEMA if x[0] >= 14]
    tema_cal(gd, 1, [('tema_ust', 'yayli2', -3.0, -0.18, 0.16, 0.04), ('tema_ust', 'yayli', -6.0, 0.18, 0.16, 0.04)])
    tema_synth(gd, 1, -3.0, 2200.0, 2200.0)
    # doruk (olcu 18-23): ana ses Mi4'ten Mi6'ya (sicak synth + yaylilar, Do#5'e kadar kornolar da)
    tema_cal(TEMA_DORUK, 0, [('tema_ust', 'yayli2', 0.0, -0.18, 0.10, 0.03), ('tema_ust', 'yayli', -3.0, 0.18, 0.10, 0.03)])
    tema_cal(TEMA_DORUK, 0, [('tema_korno', 'korno2', -1.0, 0.0, 0.06, 0.0)], ust_sinir=nn('C#5'))
    tema_synth(TEMA_DORUK, 0, 0.0, 2200.0, 3400.0)
    #   oktav alti: kornolar (Sol#4'e kadar) + yaylilar + synth
    tema_cal([x for x in TEMA_DORUK if x[0] == 18], -1, KORNOLAR, kaz=-3.0)       # S3: olcu 18'de alt oktav kornolari 4 dB geride (en puruzlu olcuydu)
    tema_cal([x for x in TEMA_DORUK if 19 <= x[0] <= 21], -1, KORNOLAR, kaz=-1.0)  # S5: olcu 19-21'de 2 dB geride (parlaklik cukuru)
    tema_cal(TEMA_DORUK, -1, [('tema_yay', 'yayli2', 0.0, 0.14, 0.10, 0.03), ('tema_yay', 'yayli', -3.0, -0.14, 0.10, 0.03)])
    tema_synth(TEMA_DORUK, -1, -5.0, 1000.0, 1300.0)

    # ============ BAS: katman 1 (kontrbas + cello ornekleri) =========================================
    for (no, v0, sv, ad) in BAS1:
        m = nn(ad)
        a, b = ob(no, v0), ob(no, v0 + sv)
        son = (b >= T_VARIS)
        dortluk = (no >= 18)
        # S3: Do#3 kontrbas orneginin 5. / 6. armonigi temelinden guclu (Mi#5 = 691 Hz, akorun Mi5'ine surter) -> 380 Hz'de suzulur
        sus('bas1', 'kbas', a, b, m, kaz_db=0.0, pan=0.0, atak=0.06 if dortluk else 0.08,
            birak=0.07 if son else (0.16 if dortluk else 0.30), on_cek=0.03,
            sekil=([0, 0.25, 1.0], [0.0, 0.5, -1.5]) if dortluk else None, kes_hz=380.0 if ad == 'C#3' else None)
        sus('bas1', 'yayli', a, b, m, kaz_db=-7.0, pan=0.10, atak=0.09, birak=0.07 if son else 0.30, on_cek=0.03)
        # hale: (1) cellolar bas cizgisini bir oktav ustten ciftler (150-500 Hz'de kok),
        #       (2) kontrbas katman-2 perdesinde (temeli miksajda suzulur; 2.-5. armonikleri kalir)
        bh = ob(13, 2) if no == 13 else b                    # S4: olcu 13'te hale yalnizca 1.-2. vurusta (temanin Si3'u La3 / Do#4 arasinda sikismasin)
        sus('bas_hale', 'yayli2', a, bh, m + 12, kaz_db=1.5 if ad == 'C#3' else 0.0, pan=0.12, atak=0.08, birak=0.07 if son else 0.22, on_cek=0.03)   # S3: Do# takviyesi +3 -> +1.5
        sus('bas_hale', 'korno2', a, bh, m + 12, kaz_db=0.5 if ad == 'C#3' else -1.0, pan=0.0, atak=0.07, birak=0.07 if son else 0.22)              # S3: +2 -> +0.5
        if no >= 14:
            sus('bas_hale', 'kbas', a, b, m - 12, kaz_db=-3.0, pan=0.0, atak=0.08,
                birak=0.07 if son else 0.25, on_cek=0.03)

    # ============ BAS: katman 2-4 (saf sinus, faz-uyumlu, saf oranlar 2:1 / 4:1 / 3:2) ================
    for q, (no, kac, ad, k2, k3, k4) in enumerate(DERIN):
        f1 = hz(nn(ad))
        a, b = ob(no), ob(no + kac)
        son = (b >= T_VARIS)
        bn = int(0.07 * SR) if son else int(0.35 * SR)
        n = (b - a) + (0 if son else bn)                         # birakmalar sonraki notanin atagina biner
        y = np.zeros(n)
        if k2:
            y += 1.00 * sinus_katman(f1 / 2.0, a, n, 0.07, bn)
        if k3 and f1 / 4.0 >= 27.0:
            y += 0.90 * sinus_katman(f1 / 4.0, a, n, 0.09, bn) * (db(-3.0) if no == 18 else 1.0)
        if k4:
            y += 0.20 * sinus_katman(f1 * 0.75, a, n, 0.08, bn)
        K['bas_derin'].ekle(a, y, 0.0, 0.25)

    # ============ MOTIVASYON BASI: cello marcato / spiccato (220 Hz ustu); govdesi miks asamasinda sentezlenir ============
    rn = np.random.RandomState(4242)                       # ayri rastgele dizi: secilen yorumun nota oynamalari degismez
    HP_NABIZ = ss.butter(4, 220.0, 'high', fs=SR, output='sos')   # (eskiden 2. derece 150 Hz: govde ile cello 120-250 Hz'de ust uste biniyor, ayni nota farkli seviyede cikiyordu)

    def nabiz_yay(t0, midi, n, atak, tau, fc, kaz_db, hiz=112, arm=4.5, isirik_db=None, arm_i=7.0):
        """Tutulan cello orneginden kisa nota: ornek, yayin oturdugu yerden (zarfin %30'una vardigi an - 10 ms) okunur,
        kendi atagimiz (12-30 ms) ve ustel sonum islenir. 220 Hz alti suzulur (govdeyi faz-uyumlu sentez tasir),
        220 Hz ustu enerjisi nota nota esitlenir (ornek bolgesine gore seviye oynamaz). arm = notayi izleyen alcak
        geciren (temel frekansin kati): nota yalnizca ilk dort armonigini tasir (akorun beslisinde ilk ikisini); 5. ve
        ustu armonikler (tema ve pedlerle vuru yapan, dalga bicimini sivrilten kisim) suzulur. fc = yay basinci (parlaklik)."""
        C['cello'].iste(midi, hiz, n / SR + 0.45)
        midi_olay.setdefault('cello', []).append((t0, midi, hiz, n))

        def yap():
            x = C['cello'].al(midi, hiz)[0]
            e3 = np.sqrt(np.convolve(x ** 2, np.ones(144) / 144.0, 'same'))
            ofs = max(0, int(np.argmax(e3 > 0.30 * e3[:int(0.6 * SR)].max())) - int(0.010 * SR))
            xh = ss.sosfilt(HP_NABIZ, x)
            xh = xh * (0.1 / (np.sqrt(np.mean(xh[ofs:ofs + int(0.25 * SR)] ** 2)) + 1e-12))
            sos = ss.butter(2, fc, 'low', fs=SR, output='sos')
            # notayi izleyen suzgec: cello katmani notanin 1.-4. armonigini tasir (oktav, onikili, cift oktav: akorla uyumlu); 5. ve
            # ustu armonikler (minor akorda kokun 5. armonigi Mi#, 7. armonik...) miksle surtusup puruz yapiyordu ve dalga tepesini sivriltiyordu
            xg = xh                                       # suzulmemis (220 Hz ustu, esitlenmis) ornek: isirik bundan alinir
            xh = ss.sosfilt(ss.butter(4, arm * hz(midi), 'low', fs=SR, output='sos'), xh)
            y = ss.sosfilt(sos, xh)[ofs:ofs + n]
            if isirik_db is not None:
                w = ss.sosfilt(ss.butter(4, arm_i * hz(midi), 'low', fs=SR, output='sos'), xg)
                w = ss.sosfilt(ss.butter(2, NABIZ_ISIRIK_FC, 'low', fs=SR, output='sos'), w)[ofs:ofs + n]
                y = y + db(isirik_db) * (w - y) * np.exp(-np.arange(len(y)) / (NABIZ_ISIRIK_TAU * SR))
            K['nabiz_y'].ekle(t0, y * nabiz_zarfi(len(y), atak, tau), 0.0, db(kaz_db))
        isler.append(yap)

    nabiz = nabiz_notalari()
    for nt in nabiz:
        atak, tau, uzun = nabiz_par(nt['sure'])
        n = min(nt['n'] - int(0.006 * SR), int(uzun * SR))
        p = NABIZ_PARLAK[nt['no'] - 1]
        oyn = float(np.clip(rn.normal(0, 0.4), -0.8, 0.8))     # dogal seviye oynamasi (+-0.8 dB)
        parl = rn.uniform(0.93, 1.08)                          # nota basi yay basinci oynamasi
        nt.update(ns=n, atak=atak, tau=tau, parlak=p, parl=parl, db=NABIZ_DB[nt['no'] - 1] + nt['vurgu'] + oyn)
        # cello katmani: 100 Hz altindaki notalarda (Do#2, Mi2) cellolar basi bir OKTAV USTTEN ciftler (orkestradaki cello + kontrbas
        # gibi): pes cello orneginin 2.-6. armonikleri 70-80 Hz arayla dizilir ve puruz yapar; temeli zaten sentez govdesi tasir.
        cl = {}
        kok = NABIZ_KOK[AKOR[nt['no']]]
        for (m, f0, d) in nt['sesler']:
            mc = m + 12 if m < nn('A2') else m
            cl[mc] = max(cl.get(mc, -99.0), d)
        for mc, d in cl.items():
            # akorun BESLISI olan notalarda 3. armonik (akorun dokuzlusu: Mi majorde Si'nin Fa#'i) de kisilir: vurus disi beslilerde
            # olculen puruz artisi (x1.3-1.5) buradan geliyordu
            bes = (mc - kok) % 12 == 7
            isk = NABIZ_ISIRIK_DB[nt['no'] - 1]
            nabiz_yay(nt['t0'], mc, n, atak, tau, (550.0 + 1700.0 * p) * parl, nt['db'] + d + NABIZ_YAY_DB * p + NABIZ_YAY_EK[nt['no'] - 1],
                      arm=NABIZ_ARM[1] if bes else NABIZ_ARM[0], arm_i=NABIZ_ISIRIK_ARM[1] if bes else NABIZ_ISIRIK_ARM[0],
                      isirik_db=None if (isk is None or d < 0.0) else isk - NABIZ_ISIRIK_VURGU * nt['vurgu'] + (NABIZ_ISIRIK_CIFT if len(nt['sesler']) > 1 else 0.0)
                      - (NABIZ_ISIRIK_ZAYIF[nt['no'] - 1] if (nt['sure'] == 0.5 and nt['vurus'] != int(nt['vurus'])) else 0.0))    # cift seste yalnizca ana ses isirir   # yay basinci: 550 -> 2250 Hz (eskiden 450 -> 1450)

    # ============ VARIS (57.5 s) =======================================================================
    t0 = T_VARIS
    tut = int(6.9 * SR)       # ornekler uzun basilir; ~1.5 s tutus ve sonraki sonum miksteki zarflarla verilir
    for q, m in enumerate(nl(VARIS['korno'])):                   # govde: kornolar (temiz, sicak); kok onde
        g = {4: 0.0, 11: -4.0, 8: -5.0}[m % 12] - (3.0 if m == nn('B4') else 0.0) + (3.5 if m == nn('E4') else 0.0)   # M3: kok besliden guclu, Sol#4 duyulur
        sus('varis_korno', 'korno2', t0, t0 + tut, m, kaz_db=g, pan=-0.2 + 0.1 * q, atak=0.070, birak=0.3)
        sus('varis_korno', 'korno', t0, t0 + tut, m, kaz_db=g - 4.0, pan=0.2 - 0.1 * q, atak=0.070, birak=0.3)
    for q, m in enumerate(nl(VARIS['yayli_orta'])):               # yaylilar: 1.5 s sonra yay kalkar (ayri zarf)
        g = {4: -1.0, 11: -4.0}[m % 12]
        sus('varis_yay', 'yayli2', t0, t0 + tut, m, kaz_db=g, pan=(-0.3, 0.3, -0.15, 0.15)[q], atak=0.070, birak=0.3)
    for q, m in enumerate(nl(VARIS['yayli_tiz'])):
        sus('varis_yay', 'yayli2', t0, t0 + tut, m, kaz_db=(1.0, 3.0, 1.0, 2.0)[q], pan=-0.25 + 0.16 * q, atak=0.070, birak=0.3)   # M3: ust yaylilar one (eskiden -5 / -3 / -6 / -5)
    for q, m in enumerate(nl(VARIS['ped'])):
        gp = {4: -1.0, 11: -4.0}[m % 12] - (5.0 if m == nn('B4') else 0.0)               # M3: Si4 geri (kok besliden guclu)
        sig = synth_ped(m, tut, 3400.0, atak=0.070, birak=0.3, tohum=300 + q, det=2.0)   # M3: parlak ped 2400 -> 3400 Hz; det 4 -> 2 sent (dalgalanma azalir)
        K['varis_korno'].ekle(t0, sig, 0.0, 0.5 * db(gp))                                # parlak ped: tutustan sonra kornolarla susar
        sig = synth_ped(m, tut, 650.0, atak=0.070, birak=0.3, tohum=350 + q, det=1.2)    # koyu, yuvarlak ped: kuyrugu tasir (det 3 -> 1.2 sent: celeste gibi dalgalanmaz)
        K['varis'].ekle(t0, sig, 0.0, 0.5 * db(gp))
    for q, m in enumerate(nl(VARIS['ped_tiz'])):                 # tiz sesler: sicak synth (uclu burada)
        # Mi6 (temanin cozuldugu nota): TEK osilator -> seviyesi tutus boyunca sabit (uc osilatorle 16-17 dB dalgalaniyordu), olculu one
        sig = synth_ped(m, tut, 4500.0, atak=0.070, birak=0.3, tohum=390 + q, det=0.0 if q == 2 else 2.0, tek=(q == 2))   # M3: 3600 -> 4500 Hz
        K['varis_korno'].ekle(t0, sig, 0.0, 0.5 * db(VARIS_PED_TIZ_DB[q]))               # M3: Sol#5 ve Mi6 one (eskiden -1 / -6 / -2)
        sig = synth_ped(m, tut, 1.3 * hz(m), atak=0.070, birak=0.3, tohum=395 + q, det=0.0 if q == 2 else 1.2, tek=(q == 2))   # kuyrukta yalnizca temeller
        K['varis'].ekle(t0, sig, 0.0, 0.5 * db((-3.0, -9.0, -5.0)[q]))
    for q, m in enumerate(nl(VARIS['piri'])):                    # M3: parlak piyano vurusu ust seslerde (hava; motorun piriltisi surer)
        tel('varis_tel', 'piyano2', t0, m, 72, (-2.0, -3.0, 3.0)[q], pan=(-0.25, 0.25, 0.0)[q], tau=1.6, uzun=3.0, kes_hz=12000)
    for q, m in enumerate(nl(VARIS['telli'])):                   # vurulan akor: pesler arp (yuvarlak), ustler piyano
        g = 3.0 - 0.3 * q
        if m >= nn('E4'):
            tel('varis_tel', 'piyano', t0, m, 84, g, pan=-0.3 + 0.085 * q, tau=1.8, uzun=3.4, kes_hz=9000)
        if m <= nn('E4'):
            tel('varis_tel', 'arp', t0, m, 94, g + 1.0, pan=0.3 - 0.085 * q, tau=1.8, uzun=3.0, kes_hz=9000)
    for q, m in enumerate(nl('E4 B4 E5 G#5')):                   # baslangici keskinlestiren sicak tus katmani (5 ms atak, temel agirlikli)
        sig = synth_tus(m, 2.5, tau=0.9, parlak=0.1, atak=0.005, rng=rng, us=2.5, det=0.0)
        K['varis_tel'].ekle(t0, sig, 0.0, 0.42 * db(4.0))
    # bas: bes katman en dolu halinde
    sus('varis_kb', 'kbas', t0, t0 + tut, nn('E2'), kaz_db=0.0, atak=0.07, birak=0.3)
    sus('varis_hale', 'kbas', t0, t0 + tut, nn('E1'), kaz_db=0.0, atak=0.04, birak=0.3)       # hale (temeli suzulur)
    for m in nl(VARIS['bas1_cello']):
        sus('varis_hale', 'yayli2', t0, t0 + tut, m, kaz_db=-3.0, pan=0.1, atak=0.04, birak=0.3)
        sus('varis_hale', 'korno2', t0, t0 + tut, m, kaz_db=-2.0, pan=0.0, atak=0.04, birak=0.3)

    for m in nl(NABIZ_VARIS):                                    # motivasyon basi varis akoruyla birlikte Mi'ye iner (marcato) ve durur
        sus('varis_nabiz', 'cello', t0, t0 + tut, m, kaz_db=0.0 if m == nn('E2') else -3.0, pan=0.0, atak=0.020, birak=0.3,
            hiz=112, sekil=([0, 0.03, 0.25, 1.0], [0.0, 0.0, -5.0, -9.0]))

    def varis_bas_sentez():
        f1 = hz(nn('E2'))
        n = tut
        bn = int(0.3 * SR)
        y = 1.00 * sinus_katman(f1 / 2.0, t0, n, 0.080, bn)               # K2: Mi1 41.2 Hz (kuyrugu da tasir)
        K['varis_bas'].ekle(t0, y, 0.0, 0.25 * db(3.0))
        y = 0.22 * sinus_katman(f1 * 0.75, t0, n, 0.080, bn)              # K4: Si1 61.8 Hz (3:2) -> fark tonu Mi0 (20.6 Hz)
        y += 0.22 * sinus_katman(f1 / 4.0, t0, n, 0.08, bn)               # K3: gercek Mi0 20.6 Hz, cok hafif (bas payi el verdigince)
        K['varis_k34'].ekle(t0, y, 0.0, 0.25 * db(3.0))                   # K3/K4 tutustan sonra cabuk cekilir: kuyruk saf Mi kalir
        K['varis_vur'].ekle(t0, vurus_sesi(f1 / 2.0), 0.0, 0.25 * db(3.0))   # yumusak derin vurus (sentez)
    isler.append(varis_bas_sentez)

    def bas_davulu():
        """VSCO-2-CE orkestra bas davulu (CC0), yumusak vurus; 110 Hz ustu suzulur, 0.6 s'de soner.
        (Dosya yoksa eskiden sessizce atlaniyordu = farkli bir kayit; artik kaynak_denetle() acik bir iletiyle durdurur.)"""
        x, sr0 = sf.read(BDAVUL, always_2d=True, dtype='float64')
        m = x.mean(axis=1)
        m = ss.resample_poly(m, 160, 147)                                   # 44.1 -> 48 kHz
        m = ss.sosfilt(ss.butter(4, 110.0, 'low', fs=SR, output='sos'), m)
        ilk = int(np.argmax(np.abs(m) > 0.02 * np.abs(m).max()))
        m = m[max(0, ilk - 96):][:int(0.6 * SR)]
        m = m * zarf(len(m), 0.002, 0.35)
        m = m / (np.sqrt(np.mean(m[:int(0.1 * SR)] ** 2)) + 1e-12) * 0.1
        K['varis_vur'].ekle(t0 - 96, m, 0.0, db(-1.0))
    isler.append(bas_davulu)

    # ======================================================================================================================
    # A5 BITISI (56.25 - 71.5 s).  Yeni notalar 's_' ile baslayan AYRI ornek calgilarindan gelir; A4'un kart tonlari ve acik besli
    # son akoru artik calinmaz ama ornekleri yine ISTENIR (asagida): eski calgilarin fluidsynth'e giden nota listesi A4 ile ayni
    # kalir, montajin ornekleri bayt bayt ayni basilir.
    # ======================================================================================================================
    for (calgi_, ad_, hiz_, sure_) in (('piyano', 'B3', 84, 2.6), ('piyano', 'E4', 84, 2.6), ('piyano', 'G#4', 84, 2.6),
                                       ('arp', 'B3', 78, 2.6), ('arp', 'E4', 78, 2.6), ('arp', 'G#4', 78, 2.6),
                                       ('korno1', 'E3', 90, 3.05), ('korno1', 'E4', 90, 3.05), ('korno1', 'B4', 90, 3.05),
                                       ('arp', 'E3', 78, 3.2), ('arp', 'B3', 78, 3.2), ('piyano', 'E4', 78, 3.2), ('arp', 'B4', 78, 3.2),
                                       ('kbas', 'E2', 90, 2.85)):
        C[calgi_].iste(nn(ad_), hiz_, sure_)
    rs = np.random.RandomState(20261205)                  # bitisin kendi rastgele dizisi (montajin dizilerine dokunmaz)

    def sn(t):
        return int(round(t * SR))

    def egri(n, noktalar):
        """[(s, dB), ...] -> n ornek boyunca seviye egrisi (dB'de dogrusal; genlik doner)."""
        return db(np.interp(np.arange(n) / SR, [p[0] for p in noktalar], [p[1] for p in noktalar]))

    def yay(kanal, calgi, t0, midi, noktalar, kaz_db=0.0, pan=0.0, atak=0.10, birak=0.5, hiz=90, kes_hz=None, kes_derece=2):
        """Tutulan ornek nota, seviye egrisiyle (kabarir / soner: org gibi duz durmaz); noktalar[-1] aninda birakir."""
        sure = noktalar[-1][0]
        C[calgi].iste(midi, hiz, sure + birak + 0.05)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, int(sure * SR)))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((sure + birak) * SR))
            xs = x[:, :n]
            if kes_hz:
                xs = ss.sosfilt(ss.butter(kes_derece, kes_hz, 'low', fs=SR, output='sos'), xs, axis=-1)
            K[kanal].ekle(t0, xs * (zarf(n, atak, birak) * egri(n, noktalar)), pan, db(kaz_db))
        isler.append(yap)

    def sinus_e(kanal, t0, f, noktalar, kaz_db=0.0, atak=0.25, birak=0.5):
        """Saf sinus (oktav alti derinlik), seviye egrisiyle."""
        n = int((noktalar[-1][0] + birak) * SR)
        y = sinus_katman(f, t0, n, atak, int(birak * SR)) * egri(n, noktalar)
        K[kanal].ekle(t0, y, 0.0, 0.25 * db(kaz_db))

    MONTAJ_K = tuple(k for k in MIKS if not (k.startswith('varis') or k in ('kart', 'logo', 'logo_akor')))   # montajin kanallari
    VARIS_K = tuple(k for k in MIKS if k.startswith('varis')) + ('varis_cicek',)                              # varis tuttisi + cicek

    def ref_al(ref, a, b):
        """ref kanallarinda [a, b) ornek araliginda o ana kadar yerlesmis ses (mono), kanallarin miks kazanciyla agirlikli."""
        r = np.zeros(b - a)
        for k in ref:
            r += db((MIKS[k] if k in MIKS else MIKS_SON[k])[0]) * K[k].x[:, a:b].sum(axis=0)
        return r

    def tel_es(kanal, calgi, t0, midi, hiz, ref, kaz_db=0.0, pan=0.0, tau=None, uzun=1.4, kes_hz=None, pencere=(0.0, 0.080)):
        """tel() ile ayni cekilen / vurulan nota, ama POLARITESI olculerek secilir: ref kanallarinda o ana kadar yerlesmis sesin
        (ayni perdedeki oteki ornek, tutulan nota, onceki vurusun kuyrugu) temeli ile bu notanin temeli, nota basindan sonraki
        `pencere` araliginda ayni yondeyse nota oldugu gibi, ters yondeyse isareti cevrilerek eklenir (iki mikrofonun faz denetimi).
        Perde, zarf, seviye degismez; yalnizca ayni perdedeki katmanlarin birbirini GOTURMESI onlenir (olculdu: A4'te ve A5'in ilk
        halinde arp + piyano + tus birlikteliklerinde temel 3-7 dB eksikti)."""
        C[calgi].iste(midi, hiz, uzun)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, int(0.25 * SR)))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((uzun + 0.3) * SR))
            y = x[0, :n].copy()
            t = np.arange(n) / SR
            e = zarf(n, 0.002, 0.3)
            if tau:
                e = e * np.exp(-t / tau)
            if kes_hz:
                y = ss.lfilter(*ss.butter(1, min(kes_hz, 20000.0), 'low', fs=SR), y)
            y = y * e
            a, b = int(pencere[0] * SR), int(pencere[1] * SR)
            r = ref_al(ref, t0 + a, t0 + b)
            fr, gr_ = faz_olc(r, 0, hz(midi), b - a)
            fy, gy = faz_olc(y[a:b] * db(kaz_db + (MIKS[kanal] if kanal in MIKS else MIKS_SON[kanal])[0]), 0, hz(midi), b - a)
            if gr_ > 0.03 * gy and np.cos(fr - fy) < 0.0:
                y = -y
            K[kanal].ekle(t0, y, pan, db(kaz_db))
        isler.append(yap)

    def tus_es(kanal, t0, midi, sure, kaz, ref, pan=0.0, **kw):
        """Sicak synth tus govdesi; ref kanallarinda yerlesmis orneklerin FAZINDA sentezlenir (montajdaki M1 onarimiyla ayni yontem:
        her kismi ses ornekteki ayni frekansin fazinda baslar, govde ornekleri goturmez, her notada ekler)."""
        def yap():
            r = ref_al(ref, t0, t0 + int(0.080 * SR))
            K[kanal].ekle(t0, synth_tus(midi, sure, rng=None, det=0.0, faz_ref=r, **kw), pan, kaz)
        isler.append(yap)

    # ---- ONARIM (olcucunun "fail" kararindan sonra): TUTULAN sesler de olculen faza gore yerlesir.  Olculen kusur: ayni perdede bir
    #      cekilen / vurulan ses ile ondan bagimsiz fazda giren tutulan ses (yayli toplulugu ornegi, rastgele fazli ped, kornonun
    #      2. kismi sesi), seviyeleri esitlendigi anda birbirini goturuyordu (harf 3 Fa#5: -18 / -15 / -38 dB; harf 4 Si4; isaret Do#5;
    #      varis cicegi Mi5).  Kural: (a) saf ped her kismi sesiyle o perdede ZATEN calan sesin fazinda ve frekansinda sentezlenir
    #      (ped_es); (b) tutulan ornek (korno) bir periyottan kisa bir gecikme + polarite ile o sese hizalanir (yay_es);
    #      (c) kendi kendine dalgalanan yayli toplulugu ornegi, cekilen bir sesle ayni perdede cizgi tasimaz (yerine saf ped).
    _hk = {}

    def kanal_h(ad, f):
        """Kanal EQ'sunun (kanal_isle: dogrusal, zamanla degismez) f frekansindaki karmasik yaniti: birim vurus yanitinin izdusumu."""
        if ad not in _hk:
            d = np.zeros((2, 1 << 15))
            d[:, 0] = 1.0
            _hk[ad] = kanal_isle(ad, d)[0]
        h = _hk[ad]
        return complex(np.sum(h * np.exp(-2j * np.pi * f * np.arange(len(h)) / SR)))

    def kanal_kaz(ad):
        return db((MIKS[ad] if ad in MIKS else MIKS_SON[ad])[0])

    def fazor(sig, a, f):
        """sig (ilk ornegi mutlak a orneginde) icinde f bileseninin karmasik genligi c: sig ~ Re(c exp(2 pi i f t)), t = mutlak zaman."""
        w = np.hanning(len(sig))
        return 2.0 * complex(np.sum(sig * w * np.exp(-2j * np.pi * f * (a + np.arange(len(sig))) / SR))) / (w.sum() + 1e-12)

    def ref_fazor(ref, a, b, f):
        """ref kanallarinda [a, b) araliginda o ana kadar yerlesmis sesin f bileseni, MIKSTE duyulacagi haliyle (kanal EQ'su + kazanci)."""
        c = 0j
        for kn in ref:
            c += kanal_kaz(kn) * kanal_h(kn, f) * fazor(K[kn].x[:, a:b].mean(axis=0), a, f)
        return c

    def ref_olc(ref, a, b, f, df_sinir=None, uzun=None):
        """-> (c, df): pencere ortasindaki karmasik genlik ve referansin f'den sapmasi (Hz; iki yari pencere arasindaki faz ilerlemesi).
        Ornek calgilari tam perdede degildir (olculdu: arp Do#5 +0.9 Hz, piyano Fa#5 -0.5 Hz); ped referansin frekansina akort edilir.
        Sinir: 1.5 Hz ya da frekansin binde 1.5'i (2.6 cent; esit duzenli beslinin kaymasi 2 cent: Si3 pedinin 6. kismi sesi 1481.6 Hz,
        motifin Fa#5'inin 2. kismi sesi 1480.0 Hz -> 1.6 Hz vuruyor, harf degisiminde 1480 Hz'i goturuyordu: olculdu).
        uzun = (a2, b2): frekans, bulunan frekansta daha UZUN bir pencerenin iki yarisi arasinda inceltilir (en cok +-0.5 Hz).  Uzun tutulan
        ped icin gerekir: kisa pencerenin 0.26 Hz'lik hatasi 1.8 s sonra 170 derece eder (son akorun Sol#5 pedi, 4. harfin cinlayan
        Sol#5'ini kuyrukta goturuyordu: olculdu)."""
        c = ref_fazor(ref, a, b, f)
        h = (b - a) // 2
        c1, c2 = ref_fazor(ref, a, a + h, f), ref_fazor(ref, b - h, b, f)
        df = 0.0
        if min(abs(c1), abs(c2)) > 0.25 * max(abs(c1), abs(c2)) > 0.0:
            df = float(np.angle(c2 * np.conj(c1))) / (2 * np.pi * (b - h - a) / SR)
            if abs(df) > (max(1.5, 0.0015 * f) if df_sinir is None else df_sinir):
                df = 0.0
        if uzun is not None:
            a2, b2 = uzun
            h2 = (b2 - a2) // 2
            d1, d2 = ref_fazor(ref, a2, a2 + h2, f + df), ref_fazor(ref, b2 - h2, b2, f + df)
            if min(abs(d1), abs(d2)) > 0.25 * max(abs(d1), abs(d2)) > 0.0 and min(abs(d1), abs(d2)) > db(-80.0):
                dfi = float(np.angle(d2 * np.conj(d1))) / (2 * np.pi * (b2 - h2 - a2) / SR)
                if abs(dfi) <= 0.5:
                    df += dfi
        return c, df

    def ped_es(kanal, t0, midi, noktalar, fc, ref, kaz_db=0.0, atak=0.3, birak=0.6, pan=0.0, pencere=(0.10, 0.40), esik_db=-80.0, pencere_f=None):
        """Saf ped (tek osilator, vibratosuz; synth_ped(tek=True) ile ayni tayf ve seviye), seviye egrisiyle.  Her kismi sesi, ref
        kanallarinda t0 + pencere araliginda o frekansta calan sesin FAZINDA ve FREKANSINDA kurulur (kanal EQ'larinin faz kaymasi
        hesaba katilir): ped o sese butun nota boyunca EKLENIR, goturmez.  Referans o frekansta susuyorsa kismi ses tam perdede kalir.
        pencere_f: frekansin inceltildigi uzun pencere (uzun tutulan pedler; bkz. ref_olc)."""
        def yap():
            f0 = hz(midi)
            n = int(noktalar[-1][0] * SR) + int(birak * SR)
            tm = (t0 + np.arange(n)) / SR
            a, b = t0 + int(pencere[0] * SR), t0 + int(pencere[1] * SR)
            tc = 0.5 * (a + b - 1) / SR
            uz = None if pencere_f is None else (t0 + int(pencere_f[0] * SR), t0 + int(pencere_f[1] * SR))
            y = np.zeros(n)
            for k in range(1, max(1, int(min(7000.0, 5.0 * fc) // f0)) + 1):
                g = (1.0 / k ** 1.25) * ag2(k * f0 / fc)
                c, df = ref_olc(ref, a, b, k * f0, uzun=uz)
                if abs(c) > db(esik_db):
                    y += g * np.cos(2 * np.pi * k * f0 * tm + 2 * np.pi * df * (tm - tc) + np.angle(c) - np.angle(kanal_h(kanal, k * f0)))
                else:
                    y += g * (1 if k % 2 else -1) * np.sin(2 * np.pi * k * f0 * (tm - t0 / SR))
            y *= zarf(n, atak, birak) * egri(n, noktalar) * 0.5 * (f0 / 330.0) ** -0.25
            K[kanal].ekle(t0, y, pan, 0.5 * db(kaz_db))
        isler.append(yap)

    def yay_es(kanal, calgi, t0, midi, noktalar, ref, pencere=(0.10, 0.45), kaz_db=0.0, pan=0.0, atak=0.10, birak=0.5, hiz=90, kes_hz=None,
               kes_derece=2, kis=(1, 2)):
        """yay() ile ayni tutulan ornek nota; ama bir periyottan KISA bir gecikme (<= 6 ms) ve polarite olculerek secilir: notanin `kis`
        kismi sesleri, ref kanallarinda t0 + pencere araliginda o frekanslarda calan sesle en cok AYNI YONDE toplanir."""
        sure = noktalar[-1][0]
        C[calgi].iste(midi, hiz, sure + birak + 0.05)
        midi_olay.setdefault(calgi, []).append((t0, midi, hiz, int(sure * SR)))

        def yap():
            x = C[calgi].al(midi, hiz)
            n = min(x.shape[1], int((sure + birak) * SR))
            xs = x[:, :n]
            if kes_hz:
                xs = ss.sosfilt(ss.butter(kes_derece, kes_hz, 'low', fs=SR, output='sos'), xs, axis=-1)
            y = xs * (zarf(n, atak, birak) * egri(n, noktalar))
            f0 = hz(midi)
            a, b = int(pencere[0] * SR), min(int(pencere[1] * SR), n)
            th = (pan + 1) * np.pi / 4
            mono = (np.cos(th) * y[0, a:b] + np.sin(th) * y[1, a:b]) * np.sqrt(2) / 2.0
            P = [db(kaz_db) * kanal_kaz(kanal) * kanal_h(kanal, k * f0) * fazor(mono, t0 + a, k * f0) for k in kis]
            R = [ref_fazor(ref, t0 + a, t0 + b, k * f0) for k in kis]
            en = (1e-12, 0, 1.0)
            for d in range(int(np.ceil(SR / f0))):
                v = sum((p * np.exp(-2j * np.pi * k * f0 * d / SR) * np.conj(r)).real for k, p, r in zip(kis, P, R))
                for s in (1.0, -1.0):
                    if s * v > en[0]:
                        en = (s * v, d, s)
            K[kanal].ekle(t0 + en[1], en[2] * y, pan, db(kaz_db))
        isler.append(yap)

    def korno_es(kanal, t0, midi, noktalar, ref, kes=KORNO_KES, **kw):
        """Tutulan korno (kes x temel ustu suzulur), ref kanallarindaki sese hizali."""
        yay_es(kanal, 's_korno', t0, midi, noktalar, ref, kes_hz=kes * hz(midi), kes_derece=4, **kw)

    _dv = {}

    def davul(kanal, t, kaz_db):
        """Orkestra bas davulu vurusu (VSCO-2-CE, CC0; varistaki ornek, ayni islemle): 110 Hz ustu suzulur, 0.6 s'de soner."""
        def yap():
            if 'd' not in _dv:
                x, sr0 = sf.read(BDAVUL, always_2d=True, dtype='float64')
                d = ss.resample_poly(x.mean(axis=1), 160, 147)                         # 44.1 -> 48 kHz
                d = ss.sosfilt(ss.butter(4, 110.0, 'low', fs=SR, output='sos'), d)
                ilk = int(np.argmax(np.abs(d) > 0.02 * np.abs(d).max()))
                d = d[max(0, ilk - 96):][:int(0.6 * SR)]
                d = d * zarf(len(d), 0.002, 0.35)
                _dv['d'] = d / (np.sqrt(np.mean(d[:int(0.1 * SR)] ** 2)) + 1e-12) * 0.1
            K[kanal].ekle(t - 96, _dv['d'], 0.0, db(kaz_db))
        isler.append(yap)

    # ============ A5 / 1  GIRIS (56.25 - 57.5): Si major ustunde arp glissandosu + timpani tremolosu; montajin altinda ==========
    gl = nl(GIRIS_GLIS)
    for i, m in enumerate(gl):
        u = i / (len(gl) - 1.0)
        tg = GIRIS_GLIS_T[0] + (GIRIS_GLIS_T[1] - GIRIS_GLIS_T[0]) * u ** 0.88           # hafifce hizlanir
        tel_es('son_giris', 's_arp', sn(tg), m, 82, MONTAJ_K, GIRIS_GLIS_DB[0] + (GIRIS_GLIS_DB[1] - GIRIS_GLIS_DB[0]) * u,
               pan=-0.30 + 0.60 * u, tau=0.22, uzun=0.8, kes_hz=3500)                    # her nota, montajin o perdede calmakta oldugu sesle ayni fazda girer
    ta, tb = GIRIS_DAVUL[0], GIRIS_DAVUL[1]                                            # bas davulu tremolosu: iki tokmak, siklasarak, kresendo
    t, el = ta, 0
    while t <= tb + 1e-9:
        u = (t - ta) / (tb - ta)
        davul('giris_davul', sn(t), GIRIS_DAVUL[2] + (GIRIS_DAVUL[3] - GIRIS_DAVUL[2]) * u - (0.8 if el % 2 else 0.0) + rs.uniform(-0.3, 0.3))
        t += (1.0 / (9.0 + 4.0 * u)) * (1.0 + rs.uniform(-0.04, 0.04))
        el += 1

    # ============ A5 / 2  VARIS CICEGI + YATAK + yukari dokulen arpej (57.5 - 60) ============================================
    t0 = T_VARIS
    VARIS_T = tuple(k for k in MIKS if k.startswith('varis'))                          # A4'un varis tuttisi (cicek ona hizalanir)
    for q, m in enumerate(nl(CICEK['korno'])):                                         # ONARIM: kornolar tuttinin fazina hizali
        kisa = (m % 12 == 8)                                                           # Sol#4 yataga kalmaz
        korno_es('varis_cicek', t0, m, CICEK_KISA if kisa else CICEK_EGRI, VARIS_T, pencere=CICEK_PENCERE, kaz_db=CICEK_DB['korno'][q],
                 pan=(-0.25, 0.0, 0.25)[q], atak=0.10, birak=CICEK_BIRAK)
    for q, m in enumerate(nl(CICEK['yayli'])):
        yay('varis_cicek', 's_yayli', t0, m, CICEK_KISA, kaz_db=CICEK_DB['yayli'][q], pan=(0.20, -0.20, 0.10)[q], atak=0.10, birak=CICEK_BIRAK, kes_hz=3000)
    for q, m in enumerate(nl(CICEK['ped'])):                                           # ONARIM: saf pedler tuttinin o perdedeki fazinda (eskiden rastgele faz)
        ped_es('varis_cicek', t0, m, CICEK_KISA, 1500.0, VARIS_T, kaz_db=CICEK_DB['ped'][q], atak=0.10, birak=CICEK_BIRAK, pan=(-0.15, 0.15, 0.0)[q],
               pencere=CICEK_PENCERE)
    ks = nl(KASKAT)
    for i, m in enumerate(ks):
        u = i / (len(ks) - 1.0)
        tk = t0 + int(round(KASKAT_ADIM[i] * ONALTI))
        pk = 0.32 * (1 if i % 2 else -1) * (0.4 + 0.6 * u)
        tel_es('varis_kaskat', 's_arp', tk, m, 88, VARIS_K, KASKAT_ADIM_DB * i, pan=pk, tau=0.55, uzun=1.6, kes_hz=4500 - 1500 * u)   # tuttinin fazinda
        if m <= nn('B5'):                                                              # piyano yalnizca Si5'e kadar (ustu cam gibi)
            tel_es('varis_kaskat', 's_piyano', tk, m, 72, ('varis_kaskat',), KASKAT_ADIM_DB * i - 3.0, pan=-pk, tau=0.5, uzun=1.6, kes_hz=3500)
    m9 = nn(YATAK_DOKUZ)                                                               # yatagin dokuzlusu: saf ped, yalnizca temel;
    ped_es('varis_cicek', t0 + sn(YATAK_DOKUZ_T), m9, YATAK_DOKUZ_EGRI, 1.5 * hz(m9), VARIS_K, kaz_db=YATAK_DOKUZ_DB, atak=0.35, birak=CICEK_BIRAK,
           pan=0.10, pencere=(-0.60, 0.0))                                              # ONARIM: arpejin cinlayan Fa#5'inin fazinda

    # ============ A5 / 3  SOZ jestleri (60.0 / 61.25 / 62.5): IV - V - vi7, bas La2 - Si2 - Do#3, ust ses Do#5 - Re#5 - Mi5 =========
    for q, (tk, S) in enumerate(zip(T_KART, SOZ)):
        g, w = SOZ_DB[q], SOZ_GENISLIK[q]
        ust, mb = nn(S['ust']), nn(S['bas'])
        pn, an = nl(S['piyano']), nl(S['arp'])
        # ONARIM (genislik): pan PERDEYE gore (SOZ[..]['pan'], SOZ_GENISLIK ile carpilir).  Ayni perdeyi calan katmanlar (piyano + arp +
        # korno + ped) ayni fazda olduklari icin karsi yanlara konunca yan kanalda birbirini goturur, jest dar kalirdi (olculdu: pan ucu
        # 0.83 iken bile kuru yan/orta -13 dB).  Simdi her perde butun katmanlariyla AYNI yanda; iki korno karsi yanlarda; her perde,
        # salonun o perdede agir bastigi yanin KARSISINDA (salon donusu saf bir perdede 5-10 dB tek yana yatar: olculdu); bas ortada.
        pd = {nn(a_.split(':')[0]): float(a_.split(':')[1]) for a_ in S['pan'].split()}

        def sp(m_):
            return w * pd[m_]
        for j, m in enumerate(pn):                                                     # piyano: akor TAM isarette, ust ses onde
            tel('kart', 's_piyano', tk, m, 78, g + (0.0 if m == ust else -4.0), pan=sp(m), tau=0.7 if m == ust else 0.9, uzun=2.4, kes_hz=6500)
        tel_es('kart', 's_arp', tk, ust, 84, ('kart',), g + 0.5, pan=sp(ust), tau=0.9, uzun=2.4, kes_hz=6000)      # arp: ust ses TAM isarette, piyanoyla ayni fazda
        for j, m in enumerate(an):                                                     # ... ic sesler isaretten SONRA acilir (geride)
            tel_es('kart', 's_arp', tk + sn((j + 1) * SOZ_KIRMA), m, 84, ('kart',), g - 7.0, pan=sp(m), tau=0.8, uzun=2.4, kes_hz=5000)
        tus_es('kart', tk, ust, 2.0, 0.42 * db(g - 1.0), ('kart',), pan=sp(ust), tau=0.5, parlak=0.8, atak=0.003, us=1.3)   # sicak tus govdesi (ust ses, tam isarette)
        cello = (S['bas'] == 'C#3')                                                    # tutulan bas (Do#3'te cello: kontrbas ornegi sert) ...
        yay('son_bas', 's_cello' if cello else 's_kbas', tk, mb, SOZ_BAS_EGRI, kaz_db=g + (-3.0 if cello else 0.0),
            atak=0.12, birak=SOZ_BAS_BIRAK, kes_hz=BAS_KES * hz(mb), kes_derece=4)        # temel + hafif 2. kismi ses (pes bolgede puruz olmasin)
        tel_es('kart', 's_arp', tk, mb, 84, ('son_bas',), g - 1.0, pan=0.0, tau=1.0, uzun=2.4, kes_hz=2500, pencere=(0.15, 0.35))   # ... + arp (cekilen), ayni fazda
        sinus_e('son_bas', tk, hz(mb) / 2.0, SOZ_BAS_EGRI, kaz_db=g - 2.0, atak=0.30, birak=SOZ_BAS_BIRAK)     # ... + oktav alti sinus
        # vurusa CEVAP veren kabarma: isarette sifirdan baslar (isareti one cekmez), sonraki jestten once nefes alir
        eg = SOZ_EGRI if q < 2 else SOZ_EGRI_SON
        br = SOZ_BIRAK if q < 2 else 0.50
        for j, m in enumerate(nl(S['korno'])):                                         # kornolar: acik dortlu / besli (4. oktav); ONARIM: cekilen akorun fazinda
            korno_es('soz_yay', tk, m, eg, ('kart',), pencere=(0.12, 0.50), kaz_db=g + (0.0, -1.5)[j], pan=sp(m), atak=0.26, birak=br)
        yay('soz_yay', 's_yayli', tk, ust, eg, kaz_db=g + SOZ_YAYLI_DB, pan=sp(ust), atak=0.30, birak=br, kes_hz=4500)   # ust ses: yayli yalnizca renk (pedin 7 dB altinda)
        ped_es('soz_yay', tk, ust, eg, 1.6 * hz(ust), ('kart',), kaz_db=g - 3.0, atak=0.30, birak=br, pan=sp(ust), pencere=(0.05, 0.40))   # ... saf ped: cekilen ust sesin fazinda
        for j, m in enumerate(nl(S['ped'])):                                           # kokun oktavi: saf ped (yalnizca temel), cekilen notanin fazinda
            ped_es('soz_yay', tk, m, eg, 1.6 * hz(m), ('kart',), kaz_db=g - 4.0, atak=0.30, birak=br, pan=sp(m), pencere=(0.05, 0.40))

    # ============ A5 / 4  ISARET (64.0 - 65.0): La/Si kabarmasi + yukselen arp figuru; vurgu yok; son fader'dan gecmez ==========
    ti = sn(64.0)
    an = nl(ISARET['arp'])
    for j, m in enumerate(an):
        u = j / (len(an) - 1.0)
        tel('logo', 's_arp', ti + j * ONALTI, m, 80, ISARET_DB['arp'][0] + (ISARET_DB['arp'][1] - ISARET_DB['arp'][0]) * u,
            pan=-0.25 + 0.5 * u, tau=0.5, uzun=1.4, kes_hz=5000)
    for j, m in enumerate(nl(ISARET['korno'])):                                        # ONARIM: kornolar arp figurunun fazina hizali
        korno_es('logo_yay', ti, m, ISARET_EGRI, ('logo',), pencere=(0.35, 0.95), kaz_db=ISARET_DB['korno'][j], pan=(-0.2, 0.2)[j], atak=0.15, birak=0.20)
    for j, m in enumerate(nl(ISARET['ped'])):                                          # ONARIM: ust sesleri (Do#5, Mi5) yayli yerine saf ped tasir;
        ja = an.index(m)                                                               # ped, figurde o notayi calan arpin fazinda ve frekansinda kabarir
        ped_es('logo_yay', ti, m, ISARET_EGRI, 1.6 * hz(m), ('logo',), kaz_db=ISARET_DB['ped'][j], atak=0.15, birak=0.20, pan=(0.25, -0.25)[j],
               pencere=(ja * ONALTI / SR + 0.03, min(ja * ONALTI / SR + 0.36, 1.08)))
    mb = nn(ISARET['bas'])
    yay('logo_bas', 's_kbas', ti, mb, ISARET_EGRI, kaz_db=ISARET_DB['bas'], atak=0.15, birak=0.20, kes_hz=BAS_KES * hz(mb), kes_derece=4)

    # ============ A5 / 5  HARFLER (65.000 / 65.625 / 66.250 / 66.875): imza motifi, Mi pedali ustunde I - IV - V - I ============
    # Mi pedali: oktav alti sinus (Mi1) + hafif kontrbas Mi2, harfler boyunca kabarir (82 Hz'i timpani dokunuslari tasir)
    yay('logo_bas', 's_kbas', T_LOGO[0], nn('E2'), [(0.0, -6.0), (2.50, 0.0)], kaz_db=-8.0, atak=0.25, birak=0.40, kes_hz=BAS_KES * hz(nn('E2')), kes_derece=4)
    sinus_e('logo_bas', T_LOGO[0], hz(nn('E1')), [(0.0, -7.0), (2.50, 0.0)], kaz_db=-3.0, atak=0.30, birak=0.40)
    for q, (tl, ad) in enumerate(zip(T_LOGO, LOGO_NOTALARI)):
        m = nn(ad)
        pan = (-0.08, -0.03, 0.03, 0.08)[q]
        tau = (1.4, 1.3, 0.45, 1.6)[q]                  # Fa#5 kisa: Sol#5 ile ust uste binip buyuk ikili olusturmasin
        tiz = m >= nn('F#5')                             # tiz notalarda piyano ornegi gec acilir: govdeyi synth tus tasir
        ng = (1.5, 0.0, -0.5, -2.5)[q] + LOGO_MOTIF_DB[q]   # A4'te dort nota esit yukseklikteydi (olculdu); A5'te her harf bir oncekinden guclu
        cz = LOGO_CIZGI_EGRI + ([(0.80, -4.0)] if q == 3 else [])
        # imza motifi: piyano + arp + tus govdesi AYNI FAZDA (A4'te tus govdesi ornekleri 2.5-4.4 dB goturuyordu: olculdu).
        # ONARIM: motif ONCE yerlesir; cizgiyi ve armoniyi tasiyan tutulan sesler (asagida) ONUN fazina uyar.
        to = tl - sn(LOGO_ONCE[q])                       # ornegin kendi gecikmesi kadar once baslar: vurus isarete oturur
        tel_es('logo', 'piyano', to, m, 84, ('logo',), ng + (-4.0 if tiz else -1.0), pan=pan, tau=tau, uzun=3.4, kes_hz=8000)
        tel_es('logo', 'arp', to, m, 88, ('logo',), ng + LOGO_ARP_DB[q], pan=-pan, tau=tau, uzun=3.0, kes_hz=7000)
        # A5: alt oktav cifti (arp + piyano), geride
        nd = (1.5, 0.0, -0.5, -2.5)[q] + LOGO_DB[q]
        tel('logo', 's_arp', tl, m - 12, 86, nd - 8.0, pan=3.0 * pan, tau=min(tau, 1.0), uzun=2.6, kes_hz=5000)
        tel_es('logo', 's_piyano', tl, m - 12, 76, ('logo',), nd - 9.0, pan=-3.0 * pan, tau=min(tau, 1.0), uzun=2.6, kes_hz=5000)
        tus_es('logo', tl, m, 2.8, 0.42 * db(ng + LOGO_TUS_DB[q]), ('logo',), tau=tau * 0.7, parlak=1.0, atak=0.002, us=1.2)   # sicak tus govdesi (tam armonik)
        # A5: cizgiyi tasiyan korno; nota sonraki harfte birakir.  ONARIM: motifin (ve alt oktav ciftinin) fazina hizali
        korno_es('logo_yay', tl, nn(LOGO_KORNO[q]), cz, ('logo',), pencere=(0.08, 0.45), kaz_db=LOGO_DB[q] - 1.0, pan=-0.15 * (1 if q % 2 else -1),
                 atak=0.07, birak=0.30)
        # ONARIM: tiz notalarda cizgiyi yayli toplulugu yerine SAF PED tasir, motifin o perdedeki fazinda (yayli ornegi kendi icinde
        # dalgalanir ve motifin Fa#5'ini goturuyordu: olculdu)
        if LOGO_CIZGI_PED[q]:
            mc = nn(LOGO_CIZGI_PED[q])
            ped_es('logo_yay', tl, mc, cz, 1.6 * hz(mc), ('logo',), kaz_db=LOGO_DB[q] + LOGO_CIZGI_PED_DB, atak=0.09, birak=0.30,
                   pan=0.2 * (1 if q % 2 else -1), pencere=(0.06, 0.40))
        # A5: armoni (Mi pedali ustunde I - IV - V - I): yuvarlak ped, her harfte kabarir.  ONARIM: tek osilator; her kismi sesi o anda
        # cinlayan sesin (motif, onceki harfin notasi, korno) fazinda ve frekansinda (Si3 pedinin 2. kismi sesi cinlayan Si4'u goturuyordu)
        for j, mh in enumerate(nl(LOGO_ARMONI[q])):
            kisa = (mh == nn('D#5'))                         # V akorunun Re#5'i sonraki harfin Mi5'i gelmeden birakir (kucuk ikili ust uste binmesin)
            ped_es('logo_yay', tl, mh, LOGO_KISA_EGRI if kisa else cz, 1000.0, ('logo', 'logo_yay'),
                   kaz_db=LOGO_DB[q] + LOGO_ARMONI_DB, atak=0.10, birak=0.20 if kisa else 0.35, pan=(-0.22, 0.22)[j], pencere=(0.06, 0.45))
        tel_es('logo_bas', 's_timp', tl, nn('E2'), 80, ('logo_bas',), LOGO_DB[q] - 6.0, pan=0.0, tau=0.8, uzun=1.6, pencere=(0.10, 0.30))   # her harfte yumusak timpani dokunusu (pedalla ayni fazda)

    # ============ A5 / 6  SON AKOR (67.5): dolu, sicak Mi major; vurustan sonra kisa kabarma, uzun sonum ========================
    t1 = T_SON_AKOR
    sa = SON_AKOR_DB
    # ONARIM: (1) once vurulan / cekilen akor yerlesir (harflerden cinlayan notalarin fazinda), tutulan sesler ONUN fazina uyar
    # (korno: yay_es, saf ped: ped_es; eskiden pedler rastgele fazdaydi: Mi4 / Si4 / Mi6'da 7-12 dB'lik cukurlar olculdu);
    # (2) genislik: pan PERDEYE gore (bir perdenin butun katmanlari ayni yanda: yan kanalda birbirini goturmez); akorun yan/orta
    # orani A4'un son akorununkine denk; bas, timpani, davul ortada
    def ap(m_):
        return SON_GENISLIK * SON_PAN[m_]
    tn = nl(SON_AKOR['telli'])
    for q, m in enumerate(tn):                                                         # vurulan akor: piyano tam isarette, arp yukari kirar
        g = (0.0 if m % 12 == 4 else -2.0) - 0.4 * q
        if m >= nn('E4'):
            tel_es('logo_akor', 's_piyano', t1, m, 84, ('logo',), sa + g - 10.0, pan=ap(m), tau=1.5, uzun=3.0, kes_hz=7000, pencere=(0.0, 0.10))
        tel_es('logo_akor', 's_arp', t1 + sn(0.018 * q), m, 90, ('logo', 'logo_akor'), sa + g - 8.0, pan=ap(m), tau=1.5, uzun=3.0, kes_hz=7000,
               pencere=(0.02, 0.12))
    tel_es('logo_akor', 's_arp', t1 + sn(0.018 * len(tn)), nn(SON_AKOR['tepe']), 84, ('logo', 'logo_akor'), sa - 9.0, pan=ap(nn(SON_AKOR['tepe'])), tau=1.2,
           uzun=2.6, kes_hz=6000, pencere=(0.02, 0.12))
    for q, m in enumerate(nl(SON_AKOR['tus'])):                                        # cabuk, yuvarlak baslangic (tam isarette), piyanonun fazinda
        tus_es('logo_akor', t1, m, 2.6, 0.42 * db(sa + (0.0, -3.0, 0.0)[q] - 12.0), ('logo_akor',), pan=ap(m), tau=1.0, parlak=0.3, atak=0.004, us=2.0)
    SON_REF = ('logo', 'logo_akor')
    for q, m in enumerate(nl(SON_AKOR['korno'])):
        korno_es('logo_yay', t1, m, SON_AKOR_EGRI, SON_REF, pencere=(0.10, 0.60), kaz_db=sa + (-1.0, -3.0, 0.0)[q], pan=ap(m), atak=0.05, birak=0.2,
                 kes=SON_KORNO_KES_PES if m < nn('E4') else KORNO_KES)
    for q, m in enumerate(nl(SON_AKOR['yayli'])):                                      # yayli yalnizca renk: pedin 7 dB altinda
        yay('logo_yay', 's_yayli', t1, m, SON_AKOR_EGRI, kaz_db=sa + SON_YAYLI_DB, pan=ap(m), atak=0.08, birak=0.2, kes_hz=5000)
    for q, m in enumerate(nl(SON_AKOR['ped'])):                                        # ust seslerin duragan cekirdegi: saf ped, cekilen akorun fazinda
        ped_es('logo_yay', t1, m, SON_AKOR_EGRI, 1.6 * hz(m), SON_REF, kaz_db=sa + (-4.0, -3.0, -4.0, -7.0, -4.0)[q], atak=0.05, birak=0.2, pan=ap(m),
               pencere=(0.05, 0.45), pencere_f=(0.30, 1.50))
    yay('logo_bas', 's_kbas', t1, nn(SON_AKOR['bas']), SON_AKOR_EGRI, kaz_db=sa - 2.0, atak=0.05, birak=0.2, kes_hz=BAS_KES * hz(nn('E2')), kes_derece=4)
    sinus_e('logo_bas', t1, hz(nn('E1')), SON_AKOR_EGRI, kaz_db=sa - 2.0, atak=0.06, birak=0.2)
    tel_es('logo_bas', 's_timp', t1, nn('E2'), 96, ('logo_bas',), sa - 2.0, pan=0.0, tau=1.0, uzun=2.0, pencere=(0.05, 0.25))

    davul('logo_bas', t1, sa - 10.0)                                                   # derin, yumusak vurus (varistaki bas davulu ornegi)

    # ---- ornekleri bas, yerlestir ---------------------------------------------------------------------
    for c in C.values():
        c.hazirla()
    for is_ in isler:
        is_()
    if midi_yaz:
        midi_disari(midi_olay)
    return K, C, nabiz


def midi_disari(midi_olay):
    """Belgeleme / dis dogrulama icin: calgi basina bir MIDI dosyasi (96 BPM, 480 tik; onaltilik = 120 tik
    = tam 7500 ornek). Miksteki kanallar bu olaylardan nota bankasi ile kurulur (bkz. rapor)."""
    import mido
    klasor = os.path.join(CIKTI, 'midi')
    os.makedirs(klasor, exist_ok=True)
    for ad, olaylar in midi_olay.items():
        sf2, banka, prog = CALGILAR[ad][:3]
        mid = mido.MidiFile(ticks_per_beat=480)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage('track_name', name=ad, time=0))
        tr.append(mido.MetaMessage('set_tempo', tempo=625000, time=0))
        tr.append(mido.Message('control_change', control=0, value=banka, time=0))
        tr.append(mido.Message('program_change', program=prog, time=0))
        ev = []
        for (t0, m, v, d) in olaylar:
            a = int(round(t0 / 62.5))
            b = int(round((t0 + d) / 62.5))
            ev.append((a, 1, m, v))
            ev.append((max(a + 1, b), 0, m, 0))
        ev.sort()
        son = 0
        for (tt, on, m, v) in ev:
            tr.append(mido.Message('note_on' if on else 'note_off', note=m, velocity=v, time=tt - son))
            son = tt
        mid.save(os.path.join(klasor, ad + '.mid'))


# ----------------------------------------------------------------------------
# 6) MIKS
# ----------------------------------------------------------------------------
def olcu_egri(tablo):
    return np.interp(np.arange(N), [ob(i + 1) for i in range(len(tablo))], tablo)


def salon_ir(rt_nokta, uzunluk, on_gecikme=0.022, tohum=11, erken=0.9):
    """Konser salonu durtu yaniti. Kuyruk: STFT duzleminde frekansa surekli bagli sonum (RT60(f)) verilmis
    Gauss gurultusu -> bant kenari yok, duzgun kuyruk. Orta/yan yapi: pesler ortada, tizler genis.
    Bas: seyrek erken yansimalar (salon duvarlari). rt_nokta: [(Hz, RT60 s), ...]"""
    r = np.random.RandomState(tohum)
    n = int(uzunluk * SR)
    fx = np.array([p[0] for p in rt_nokta], dtype=float)
    rx = np.array([p[1] for p in rt_nokta], dtype=float)
    out = []
    for kanal in ('m', 's'):
        w = r.standard_normal(n)
        f, t, Z = ss.stft(w, fs=SR, nperseg=1024, noverlap=768)
        rt = np.interp(np.log(np.maximum(f, 20.0)), np.log(fx), rx)
        Z = Z * 10 ** (-3.0 * t[None, :] / rt[:, None])
        if kanal == 's':
            gen = np.interp(np.log(np.maximum(f, 20.0)), np.log([100.0, 250.0, 1000.0, 4000.0]), [0.10, 0.55, 0.95, 1.1])
            Z = Z * gen[:, None]
        else:
            Z = Z * (1.0 / np.sqrt(1 + (f[:, None] / 9000.0) ** 4))
        _, y = ss.istft(Z, fs=SR, nperseg=1024, noverlap=768)
        out.append(y[:n])
    m, s = out
    tt = np.arange(n) / SR
    kur = 1.0 - np.exp(-tt / 0.030)                        # daginik alanin kurulusu
    ir = np.vstack([m + s, m - s]) * kur
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    er = np.zeros((2, n))
    for ch in range(2):
        for k in range(9):                                  # erken yansimalar 9-95 ms
            p = int((0.009 + 0.0105 * k + r.uniform(0, 0.007)) * SR)
            er[ch, p] += r.choice([-1.0, 1.0]) * 0.80 ** k
    er = ss.sosfilt(ss.butter(1, 5000.0, 'low', fs=SR, output='sos'), er, axis=-1)
    er /= np.sqrt(np.sum(er ** 2, axis=1, keepdims=True))
    ir = ir + erken * 0.35 * er
    ir *= (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - (uzunluk - 0.4)) / 0.4, 0, 1)))
    ir = np.concatenate([np.zeros((2, int(on_gecikme * SR))), ir], axis=1)
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    return ir


def yanki(gonderim, ir):
    g = np.vstack([0.8 * gonderim[0] + 0.2 * gonderim[1], 0.2 * gonderim[0] + 0.8 * gonderim[1]])
    out = np.zeros((2, N))
    for ch in range(2):
        out[ch] = ss.fftconvolve(g[ch], ir[ch])[:N]
    return out


def ag(x, fc, derece=2):
    return ss.sosfilt(ss.butter(derece, fc, 'low', fs=SR, output='sos'), x, axis=-1)


def yg(x, fc, derece=2):
    return ss.sosfilt(ss.butter(derece, fc, 'high', fs=SR, output='sos'), x, axis=-1)


def can_eq(x, f0, q, kazanc_db):
    A = 10 ** (kazanc_db / 40.0)
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]
    return ss.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def raf(x, f0, kazanc_db):
    """Yuksek raf (RBJ, S = 0.7)."""
    A = 10 ** (kazanc_db / 40.0)
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / 2 * np.sqrt((A + 1 / A) * (1 / 0.7 - 1) + 2)
    c = np.cos(w0)
    b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
    return ss.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def kanal_isle(ad, x):
    """Kanal EQ'su: sicak, yuvarlak; 250-500 Hz yigilmasi acilir, 2-6 kHz yumusak tutulur, 6 kHz ustune biraz hava."""
    if ad == 'ped_yay':
        x = can_eq(ag(yg(x, 180.0, 2), 4000.0, 2), 350.0, 0.8, -3.0)
    elif ad == 'ped_korno':
        x = can_eq(ag(yg(x, 150.0, 2), 3000.0, 1), 350.0, 0.8, -3.0)
    elif ad == 'tiz_yay':
        x = raf(can_eq(yg(x, 300.0, 2), 3000.0, 0.9, -3.0), 7000.0, 10.0)
    elif ad == 'tema_yay':
        x = can_eq(ag(yg(x, 110.0, 2), 4500.0, 2), 350.0, 0.8, -2.0)
    elif ad == 'tema_ust':
        x = raf(can_eq(yg(x, 200.0, 2), 3200.0, 0.9, -4.0), 7000.0, 10.0)
    elif ad == 'tema_korno':
        x = can_eq(can_eq(ag(yg(x, 110.0, 2), 5000.0, 1), 330.0, 0.8, -3.0), 1400.0, 0.8, 2.0)
    elif ad == 'tema_syn':
        x = yg(x, 150.0, 2)
    elif ad == 'bas1':
        x = ag(yg(x, 45.0, 2), 600.0, 2)
    elif ad in ('bas_hale', 'varis_hale'):
        x = ag(yg(x, 110.0, 4), 520.0, 2)                 # temel suzulur: yalnizca ust armonikler ("hale")
    elif ad in ('bas_derin',):
        x = ag(x, 160.0, 4)
    elif ad in ('motor_arp', 'motor_pno', 'motor_syn'):
        x = raf(yg(x, 140.0, 2), 5000.0, 4.0)
    elif ad == 'motor_ust':
        x = raf(yg(x, 300.0, 2), 6000.0, 6.0)
    elif ad == 'motor_sol':
        x = yg(x, 70.0, 2)
    elif ad in ('ped_syn', 'tiz_syn'):
        x = can_eq(yg(x, 160.0, 2), 350.0, 0.8, -3.0)
    elif ad == 'varis':
        x = can_eq(yg(x, 70.0, 2), 330.0, 0.8, -2.0)
    elif ad == 'varis_korno':
        x = can_eq(can_eq(yg(x, 70.0, 2), 330.0, 0.8, -2.0), 1500.0, 0.8, 3.0)     # M3: tutus katmaninda 1-2 kHz acik kalir
    elif ad == 'varis_k34':
        x = ag(x, 200.0, 2)
    elif ad == 'varis_yay':
        x = raf(can_eq(yg(x, 90.0, 2), 1500.0, 0.8, 2.0), 7000.0, 7.5)       # M3: 3 kHz kesmesi yerine 1.5 kHz'de +2 dB; hava rafi +6 -> +7.5 dB
    elif ad in ('varis_bas', 'varis_kb'):
        x = ag(x, 500.0, 2)
    elif ad == 'varis_vur':
        x = ag(x, 300.0, 2)
    elif ad == 'varis_tel':
        x = yg(x, 35.0, 2)
    elif ad in ('kart', 'logo', 'logo_akor'):
        x = ag(yg(x, 35.0, 2), 9000.0, 2)                 # A5: 9 kHz ustu yumusak (nota basi gurultusu 14 kHz ustunde patlama olarak olculmesin)
    elif ad == 'varis_nabiz':
        x = ag(yg(x, 60.0, 2), 3500.0, 1)
    # ---- A5 bitisinin kanallari: sicak, yuvarlak; alt-orta yigilmasi acik, tizler yumusak
    elif ad == 'son_giris':
        x = yg(x, 90.0, 2)
    elif ad == 'giris_davul':
        x = ag(yg(x, 30.0, 2), 200.0, 2)
    elif ad in ('varis_cicek', 'soz_yay'):
        x = ag(can_eq(yg(x, 150.0, 2), 350.0, 0.8, -2.5), 6000.0, 1)
    elif ad == 'varis_kaskat':
        x = yg(x, 180.0, 2)
    elif ad == 'logo_yay':
        x = ag(can_eq(yg(x, 110.0, 2), 350.0, 0.8, -2.0), 6000.0, 1)
    elif ad in ('son_bas', 'logo_bas'):
        x = ag(yg(x, 38.0, 2), 420.0, 2)
    return x


def varis_zarfi(tt, hizli=25.0, egim=4.0, t_birak=59.0, sabit=0.48, tutus_egim=0.0):
    """Varis akoru: t_birak'a kadar (~1.5 s) tutulur (tutus_egim dB/s ile hafifce soner: org gibi duz durmaz); sonra bir inis
    ('sabit' s zaman sabitli, 'hizli' dB) ve 'egim' dB/s'lik duzgun, tekduze bir sonumle salona birakilir.
    S1: zaman sabiti 0.25 -> 0.48 s, katmanlar ayni anda degil KADEMELI birakir (t_birak katman katman farkli)."""
    d = np.maximum(tt - t_birak, 0.0)
    h = np.clip(tt - 57.8, 0.0, max(0.0, t_birak - 57.8))
    return db(-hizli * (1.0 - np.exp(-d / sabit)) - egim * d - tutus_egim * h)


_SON_GOVDE = {}          # tani: A5 bitisinin kanallari tek tek (yalnizca olcum betikleri icin; cizime etkisi yok)


def miks(K, nabiz=None):
    kuru = np.zeros((2, N))
    gon_ = {'salon': np.zeros((2, N)), 'uzun': np.zeros((2, N)), 'kart': np.zeros((2, N)), 'logo': np.zeros((2, N))}
    govde = {}
    tt = np.arange(N) / SR
    ana = db(np.interp(np.arange(N), [(i + 0.5) * OLCU for i in range(24)], ANA))     # olcu ortalarinda
    # montaj kanallari 57.5 s'de 70 ms'de kapanir: butun hareketli sesler durur
    kes = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.07, 0, 1))
    vz = varis_zarfi(tt)
    for ad, (kaz, gon, salon) in MIKS.items():
        if ad == 'nabiz_g':
            continue                                         # govde asagida, oteki kanallar hazir olunca sentezlenir
        x = kanal_isle(ad, K[ad].x)
        if ad in GRUP:
            x = x * (db(olcu_egri(DINAMIK[GRUP[ad]])) * ana * kes)[None, :]
        if ad in ('varis', 'varis_bas'):
            x = x * vz[None, :]
        # yaylar, kornolar, kontrbas susar (kuyrugu koyu synth pedi ve Mi1 sinusu tasir); S1: once yaylar, sonra kornolar, en son baslar
        if ad in VARIS_BIRAK:
            tb, hz_, tg = VARIS_BIRAK[ad]
            x = x * varis_zarfi(tt, hizli=hz_, egim=8.0, t_birak=tb, tutus_egim=tg)[None, :]
        if ad == 'varis_tel':                                # vurulan akor da susturucuyla yumusakca kisilir
            x = x * varis_zarfi(tt, hizli=14.0, egim=3.0)[None, :]
        gl, gr = np.sqrt(np.mean(x[0] ** 2) + 1e-20), np.sqrt(np.mean(x[1] ** 2) + 1e-20)
        dn = float(np.clip((gr / gl) ** 0.5, 0.8, 1.25))          # kanal sol/sag dengesi ortalanir
        x = x * np.array([[dn], [1.0 / dn]])
        x = x * db(kaz)
        govde[ad] = x
        kuru += x
        gon_[salon] += gon * x
    # ---- motivasyon basinin GOVDESI: tam armonik, ~70-250 Hz. Her notanin kismi sesleri, o anda mikste AYNI frekansta
    #      ne varsa (tutulan kontrbas, sinus katmanlari, sol el, cello ornegi, onceki nabiz notasi) onunla AYNI FAZDA baslar:
    #      faz olculur (tek frekans izdusumu), sentez o fazla kurulur -> nabiz her notada mikse EKLENIR, hicbir sey goturmez;
    #      seviye "piyangosu" olmaz. Kompresor / ducking yok.
    kaz, gon, salon = MIKS['nabiz_g']
    g = np.zeros(N)
    if nabiz:
        ref = kuru.mean(axis=0).copy()
        kendi = govde['nabiz_y'].mean(axis=0)                # notanin kendi cello katmani (notalar ust uste binmez)
        for nt in sorted(nabiz, key=lambda d: d['t0']):
            n, t0 = nt['ns'], nt['t0']
            tn = np.arange(n) / SR
            y = np.zeros(n)
            kok = NABIZ_KOK[AKOR[nt['no']]]
            for (m, f0, d) in nt['sesler']:
                # 150 Hz altindaki BESLI (Mi akorunda Si2, Do# minorde Sol#2): govdesi 4 dB geride. Tutulan kok (Mi2 82 Hz / Mi3 165 Hz)
                # ile arasi 35-41 Hz'dir ve bu kayitta puruz olarak olculur (olcu 6, 10, 14, 15); notanin tanimini cello katmani tasir
                if (m - kok) % 12 == 7 and f0 < 150.0:
                    d = d - NABIZ_BESLI_DB
                for (k, a) in nabiz_govde_gen(f0, nt['parlak']):
                    # 150 Hz altinda miksin fazi (tutulan baslar goturulmesin); ustunde notanin kendi cello ornegi agir basar
                    # (govde + cello her notada ayni toplanir: ayni nota ayni seviyede cikar)
                    r2 = ref[t0:t0 + n] + (3.0 * kendi[t0:t0 + n] if k * f0 >= 150.0 else 0.0)
                    faz, _ = faz_olc(r2, 0, k * f0, min(n, int(0.25 * SR)))
                    y += db(d) * a * np.exp(-tn / (nt['tau'] / k ** 0.6)) * np.cos(2 * np.pi * k * f0 * tn + faz)
            y *= 0.25 * db(kaz + nt['db'] + NABIZ_GOVDE_EK[nt['no'] - 1]) * ana[t0] * nabiz_zarfi(n, nt['atak'], 1e9)
            g[t0:t0 + n] += y
            ref[t0:t0 + n] += y
    x = np.vstack([g, g])
    govde['nabiz_g'] = x
    kuru += x
    gon_[salon] += gon * x
    # ---- varis notasinin GOVDESI (Mi2 + Mi3): cizgi boyunca oldugu gibi tam armonik, <= 520 Hz, varis miksindeki ayni frekansla
    #      (kontrbas, hale, cello ornegi) AYNI FAZDA; cello ornegiyle ayni marcato sekli ve ayni birakma. Inis notasi duyulur,
    #      varista 60-250 Hz 23. olcunun altina dusmez.
    if nabiz:
        t0, n = T_VARIS, int(3.0 * SR)
        tn = np.arange(n) / SR
        ref = kuru.mean(axis=0)
        gec = int(0.10 * SR)                                  # faz, ataklar oturduktan sonra olculur (57.60-57.90 s)
        y = np.zeros(n)
        for (m, d) in ((nn('E2'), 0.0), (nn('E3'), -3.0)):
            f0 = hz(m)
            for (k, a) in nabiz_govde_gen(f0, 1.0):
                faz, _ = faz_olc(ref, t0 + gec, k * f0, int(0.30 * SR))
                y += db(d) * a * np.cos(2 * np.pi * k * f0 * (tn - gec / SR) + faz)
        sekil = db(np.interp(tn, [0.0, 0.03, 0.25, 1.0], [0.0, 0.0, -5.0, -9.0]))
        tb, hz_, tg = VARIS_BIRAK['varis_nabiz']
        y *= 0.25 * db(VARIS_NABIZ_GOVDE_DB) * sekil * nabiz_zarfi(n, 0.025, 1e9) * varis_zarfi(t0 / SR + tn, hizli=hz_, egim=8.0, t_birak=tb, tutus_egim=tg)
        x = np.zeros((2, N))
        x[:, t0:t0 + n] = y
        govde['varis_nabiz'] = govde['varis_nabiz'] + x
        kuru += x
        gon_['uzun'] += 0.03 * x
    # ---- A5 BITISININ kanallari.  Eski kanallar ile nabiz / varis govdeleri (faz olcumleri) kurulduktan SONRA eklenir: 56.25 s'den
    #      onceki on-master miks A4 ile ornek ornek aynidir.  'logo_yay' / 'logo_bas' son fader'dan gecmez: 'logo_akor' govdesine katilir.
    gon_giris = np.zeros((2, N))
    for ad, (kaz, gon, salon) in MIKS_SON.items():
        x = kanal_isle(ad, K[ad].x)
        if ad in ('son_giris', 'giris_davul'):               # giris (glissando + tremolo) vurustan hemen once kapanir
            x = x * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - GIRIS_KES[0]) / GIRIS_KES[1], 0, 1)))[None, :]
        gl, gr = np.sqrt(np.mean(x[0] ** 2) + 1e-20), np.sqrt(np.mean(x[1] ** 2) + 1e-20)
        dn = float(np.clip((gr / gl) ** 0.5, 0.8, 1.25))          # kanal sol/sag dengesi ortalanir
        dn = dn * db(-0.5 * DENGE_SON.get(ad, 0.0))               # ... ya da olcunun A4'teki oranina ayarlanir (bkz. DENGE_SON)
        x = x * np.array([[dn], [1.0 / dn]])
        x = x * db(kaz)
        kuru += x
        if ad == 'son_giris':
            gon_giris += gon * x                             # montaj salonuna AYRI gonderilir (montajin salon donusu ayni kalir)
        else:
            gon_[salon] += gon * x
        if ad in ('logo_yay', 'logo_bas'):
            govde['logo_akor'] = govde['logo_akor'] + x
        else:
            govde[ad] = x
        _SON_GOVDE[ad] = x
    # konser salonu (montaj): RT60 ~2.1 s orta, tizlerde kisa
    ir_salon = salon_ir([(60, 2.2), (250, 2.2), (500, 2.2), (1000, 2.1), (2000, 1.9), (4000, 1.5), (8000, 1.1), (16000, 0.7)],
                        3.2, tohum=11)
    islak = raf(yanki(gon_['salon'], ir_salon), 6000.0, 4.0)
    # varista montaj salonunun donusu 0.30 s'de kapatilir: Si majorun (Re#, Fa#) kuyrugu Mi akoruna karismasin
    islak = islak * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.30, 0, 1)))[None, :]
    # A5: girisin (Si) salon donusu de ayni pencereyle kapanir
    islak = islak + raf(yanki(gon_giris, ir_salon), 6000.0, 4.0) * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 57.5) / 0.30, 0, 1)))[None, :]
    # varis akoru: uzun salon
    ir_uzun = salon_ir([(60, 4.0), (250, 4.0), (500, 3.9), (1000, 3.7), (2000, 3.1), (4000, 2.3), (8000, 1.5), (16000, 0.9)],
                       5.8, on_gecikme=0.030, tohum=39, erken=0.6)
    islak_uzun = yanki(gon_['uzun'], ir_uzun)
    ir_logo = salon_ir([(60, 2.4), (250, 2.5), (500, 2.5), (1000, 2.4), (2000, 2.0), (4000, 1.5), (8000, 1.1), (16000, 0.7)],
                       3.4, tohum=65)
    islak_kart = yanki(gon_['kart'], ir_logo)
    islak_logo = yanki(gon_['logo'], ir_logo)
    # logo sessizlikten girsin: logo disindaki her sey 64.2-64.95 s arasinda sifira cekilir (fader)
    son_fader = 0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 64.2) / 0.75, 0, 1))
    x = (kuru - govde['logo'] - govde['logo_akor'] + islak + islak_uzun + islak_kart) * son_fader[None, :] + govde['logo'] + govde['logo_akor'] + islak_logo
    govde['islak_salon'] = islak
    govde['islak_uzun'] = islak_uzun
    govde['islak_kart'] = islak_kart
    govde['islak_logo'] = islak_logo
    return x, govde


# ----------------------------------------------------------------------------
# 7) MASTER
# ----------------------------------------------------------------------------
def k_agirlik(x):
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
    a1 = [1.0, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]
    a2 = [1.0, -1.99004745483398, 0.99007225036621]
    return ss.lfilter(b2, a2, ss.lfilter(b1, a1, x, axis=-1), axis=-1)


def lufs_butunlesik(x):
    y = k_agirlik(x)
    blok, adim = int(0.4 * SR), int(0.1 * SR)
    cs = np.concatenate([np.zeros((2, 1)), np.cumsum(y ** 2, axis=1)], axis=1)
    bas = np.arange(0, x.shape[1] - blok + 1, adim)
    z = ((cs[:, bas + blok] - cs[:, bas]) / blok).sum(axis=0)
    l = -0.691 + 10 * np.log10(z + 1e-20)
    z1 = z[l > -70.0]
    esik = -0.691 + 10 * np.log10(z1.mean()) - 10.0
    return -0.691 + 10 * np.log10(z[(l > -70.0) & (l > esik)].mean())


_SINIR_KAZANC = None


def sinirla(x, tavan_db):
    """Ileri bakisli seffaf tepe sinirlayici (yalnizca emniyet)."""
    tavan = 10 ** (tavan_db / 20.0)
    tepe = np.max(np.abs(x), axis=0)
    gerek = np.minimum(1.0, tavan / np.maximum(tepe, 1e-9))
    w = int(0.006 * SR)
    g = minimum_filter1d(gerek, size=2 * w + 1, mode='nearest')
    win = np.hanning(2 * w + 1)
    g = np.convolve(np.pad(g, w, mode='edge'), win / win.sum(), mode='valid')
    g = np.minimum(g, gerek)
    global _SINIR_KAZANC
    _SINIR_KAZANC = g                                      # yalnizca tani icin saklanir (--govde: _sinir.json); sesi etkilemez
    return x * g[None, :], float(20 * np.log10(g.min())), float(np.mean(g < 0.989))


def gercek_tepe_db(x):
    return float(20 * np.log10(np.max(np.abs(ss.resample_poly(x, 4, 1, axis=-1)))))


def master(x):
    # 23 Hz ustu geciren (2. derece): 27-35 Hz temelleri yasar; DC yok
    x = ss.sosfilt(ss.butter(2, 23.0, 'high', fs=SR, output='sos'), x, axis=-1)
    # 120 Hz alti mono ve ortada: yan kanal 120 Hz'den yuksek gecirilir (sifir fazli)
    orta, yan = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2
    yan = ss.sosfiltfilt(ss.butter(2, 120.0, 'high', fs=SR, output='sos'), yan)
    x = np.vstack([orta + yan, orta - yan])
    x = x - x.mean(axis=1, keepdims=True)
    # sol/sag dengesi: 2.5 s'lik bloklarda olculen kayma, yavas ve yumusak bir denge duzeltmesiyle ortalanir (+-1.5 dB sinir)
    nb = N // OLCU
    oran = np.array([np.log(np.sqrt((np.mean(x[1, i * OLCU:(i + 1) * OLCU] ** 2) + 1e-12) /
                                    (np.mean(x[0, i * OLCU:(i + 1) * OLCU] ** 2) + 1e-12))) for i in range(nb)])
    oran = np.clip(np.convolve(np.pad(oran, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid'), -0.17, 0.17)
    egri = np.interp(np.arange(N), (np.arange(nb) + 0.5) * OLCU, oran)
    x = np.vstack([x[0] * np.exp(egri / 2), x[1] * np.exp(-egri / 2)])
    f0, f1 = int(71.0 * SR), T_SESSIZ
    x[:, f0:f1] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(f1 - f0) / (f1 - f0))
    x[:, f1:] = 0.0
    x[:, 0] = 0.0
    gr, oran = 0.0, 0.0
    y = x
    for _i in range(4):
        l = lufs_butunlesik(y)
        x = x * 10 ** ((HEDEF_LUFS - l) / 20.0)
        y, gr, oran = sinirla(x, TAVAN_DB)
    return y, gr, oran


def main():
    global CIKTI
    import argparse
    ap = argparse.ArgumentParser(prog='bestele.py', description='"Kenz" film muzigi, yorum A5g (A4g + yeni bitis): muzik.wav dosyasini kurar. '
                                 'Ayrinti, bagimliliklar ve ortam degiskenleri: dosyanin basindaki aciklama.')
    ap.add_argument('--cikti', metavar='DIZIN', help='ciktilarin (muzik.wav, _akort.json, midi/, _govde.*) yazilacagi dizin; '
                    'varsayilan: betigin yani.  Dogrulama cizimleri icin kullanin: yerindeki dosyalara dokunmaz')
    ap.add_argument('--govde', action='store_true', help='ayrica kanal kanal seviye dokumu ve _govde.npy / _govde.txt (~1 GB, gecici; olc_bas.py icin)')
    ap.add_argument('--uzerine-yaz', dest='uzerine_yaz', action='store_true',
                    help='cizim farkli ciksa bile yerindeki TESLIM EDILMIS muzik.wav dosyasinin ustune yaz (yalnizca bilerek yeni surum uretirken)')
    sec = ap.parse_args()
    kaynak_denetle()
    kaynak_surum_uyarisi()
    if sec.cikti:
        CIKTI = os.path.abspath(os.path.expanduser(sec.cikti))
    os.makedirs(CIKTI, exist_ok=True)
    K, C, nabiz = icra()
    x, govde = miks(K, nabiz)
    y, gr, oran = master(x)
    assert y.shape == (2, N)
    # once gecici ada yazilir, md5'i alinir, sonra yerine konur: yarim kalmis bir muzik.wav olusmaz
    hedef = os.path.join(CIKTI, 'muzik.wav')
    gecici = hedef + '.yaziliyor'
    sf.write(gecici, y.T, SR, subtype='PCM_24', format='WAV')
    ozet = _md5(gecici)
    eski = _md5(hedef) if os.path.isfile(hedef) else None
    korundu = (eski == TESLIM_MD5 and ozet != TESLIM_MD5 and not sec.uzerine_yaz)
    if korundu:                                    # yerindeki dosya musteriye gonderilen dosya, yeni cizim ondan farkli: ustune yazilmaz
        hedef = os.path.join(CIKTI, 'muzik_FARKLI.wav')
    if eski == ozet:
        os.remove(gecici)                          # yerindeki dosya zaten bayt bayt bu cizim: dokunulmaz (tarihi de degismez)
    else:
        os.replace(gecici, hedef)
    print('%s yazildi: %.3f s, LUFS %.2f, ornek tepe %.2f dBFS, gercek tepe %.2f dBFS, '
          'sinirlayici en cok %.2f dB (orneklerin %% %.3f\'inde >0.1 dB)'
          % (os.path.basename(hedef), N / SR, lufs_butunlesik(y), 20 * np.log10(np.abs(y).max()), gercek_tepe_db(y), gr, 100 * oran))
    print('md5 %s  -> A5g/muzik.wav (TESLIM_MD5) ile %s%s' % (ozet, 'AYNI' if ozet == TESLIM_MD5 else 'AYNI DEGIL (beklenen: %s)' % TESLIM_MD5,
                                                           '; yerindeki dosya zaten buydu, dokunulmadi' if eski == ozet else ''))
    if korundu:
        print('UYARI: %s teslim edilen dosyadir ve yeni cizim ondan FARKLI: ustune yazilmadi, yeni cizim %s olarak kaydedildi.\n'
              '       (Bilerek yeni bir surum uretiyorsaniz: --uzerine-yaz ya da --cikti DIZIN.)'
              % (os.path.join(CIKTI, 'muzik.wav'), hedef), file=sys.stderr)
    with open(os.path.join(CIKTI, '_akort.json'), 'w') as f:
        json.dump({ad: {'%d/%d' % k: round(v, 2) for k, v in c.sent.items()} for ad, c in C.items()}, f, indent=1)
    if sec.govde:
        yk = {ad: k_agirlik(a) for ad, a in govde.items()}
        yk['TOPLAM'] = k_agirlik(x)
        bol = [('o1', 0, 2.5), ('o2-5', 2.5, 12.5), ('o6-9', 12.5, 22.5), ('o10-13', 22.5, 32.5), ('o14-17', 32.5, 42.5),
               ('o18-19', 42.5, 47.5), ('o20-23', 47.5, 57.5), ('varis', 57.5, 59.0), ('kart', 60, 64), ('logo', 65, 69)]
        print('K-agirlikli seviye (LUFS benzeri, master oncesi)')
        print('%-12s' % 'kanal' + ''.join('%8s' % b[0] for b in bol))
        for ad, a in yk.items():
            print('%-12s' % ad + ''.join('%8.1f' % (-0.691 + 10 * np.log10(np.mean(a[:, int(b[1] * SR):int(b[2] * SR)] ** 2) * 2 + 1e-12))
                                         for b in bol))
        np.save(os.path.join(CIKTI, '_govde.npy'), np.stack([govde[k].astype(np.float32) for k in govde]))
        gdb = 20 * np.log10(np.maximum(_SINIR_KAZANC, 1e-9))            # sinirlayicinin son gecisteki kazanc egrisi: nerede, ne kadar calisiyor
        with open(os.path.join(CIKTI, '_sinir.json'), 'w') as f:
            json.dump(dict(max_db=float(gdb.min()), frac=float(np.mean(_SINIR_KAZANC < 0.989)),
                           per_bar_db=[round(float(gdb[i * OLCU:(i + 1) * OLCU].min()), 3) for i in range(N // OLCU)]), f)
        with open(os.path.join(CIKTI, '_govde.txt'), 'w') as f:
            f.write('\n'.join(govde.keys()))
    if korundu:
        sys.exit(3)


if __name__ == '__main__':
    main()
