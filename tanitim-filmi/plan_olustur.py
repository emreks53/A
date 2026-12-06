#!/usr/bin/env python3
"""Kurgu planı: hangi motto kaç vuruş kalır, altında hangi klipler oynar.

Bu dosya filmin "kurgu defteri"dir; elle yazılır. Çalıştırınca plan.json üretir:
    python3 plan_olustur.py [muzik_ayari] > plan.json     (muzik_ayari: claude | stok)

Her çekim: (klip_id, giriş_saniyesi, vuruş, {seçenekler})
  seçenekler: hiz (kaynağı hızlandır), cx/cy (itmenin yöneldiği nokta, 0-1),
              ox/oy (itmenin başladığı bakış merkezi; z0 > 1 ile kadrajı kaydırır), z0 (başlangıç ölçeği), ayna, pozlama,
              telafi (klibin kendi kamerası geri çekiliyorsa > 1, ileri gidiyorsa < 1)
Tek tip itme: her çekimde ölçek vuruş başına aynı oranla (x1,40) büyür; z1 = z0 * 1,4 ** (süre / vuruş) * telafi.
  Telafi yalnızca kamera hareketini eşitler; açan çiçek, akan su, kıvılcım gibi nesne hareketine telafi verilmez.
  Sınırlar: z0 >= 1; z1 <= 2,0 (1080p kaynak), <= 1,45 (720p kaynak).
Aynı klip en fazla iki kez, farklı kesitlerle ve en az 19 vuruş arayla kullanılır.
Mottoların metni kullanıcının listesinden alınır; satır kırılımları seçilmiştir. Kullanıcının onayladığı
üç yazım düzeltmesi vardır: "zekâ" (düzeltme işaretiyle), "nispetinde", "bilgisiyledir".
"""
from __future__ import annotations

import json
import sys

# --- müzik ızgaraları -------------------------------------------------------------------------
MUZIKLER = {
    # Claude bestesi, seçilen yorum A5g = A4g + yeni bitiş (muzik/bestele_a4g.py -> muzik/a4g/muzik.wav; bas önde): 96 BPM, vuruş 0,625 sn
    # (24 kare/sn'de tam 15 kare), film 72,5 sn.  Öteki yorumlar için: render.py ... --muzik muzik/muzik.wav
    "claude": {
        "muzik": {"dosya": "muzik/a4g/muzik.wav", "bas": 0.0},
        "izgara": {"t0": 0.0, "T": 0.625},
    },
    # Shutterstock 1257342 "Emotional Stakes" (kurgulanmış 72,5 sn'lik sürüm): 97,5 BPM, tutti 54,15 sn'de biter
    "stok": {
        "muzik": {"dosya": "music/edit_1257342_B.wav", "bas": 0.0, "lufs": -16, "kapanis": 1.2},
        "izgara": {"t0": 0.0, "T": 0.615372},
    },
}

# --- kurgu defteri ----------------------------------------------------------------------------
# (id, satırlar, vuruş, çekimler[, blok seçenekleri])
#   blok seçenekleri: satir_vuruslari = her satırın belireceği vuruş (motto başına göre)
# Toplam 92 vuruş = 23 ölçü; kart 57,5 sn'de (müzikte varış akoru).
BLOKLAR = [
    # açılış: karanlıktan tam tutulma; elmas yüzük parlarken ilk satır, bulutsu tutuşurken ikinci satır gelir
    ("m01", ["insanlık uyan", "tüketimden üretime geç"], 5, [
        ("2852164", 2.5, 2, {"hiz": 1.6, "cx": 0.58}),  # tam tutulma -> elmas yüzük
        ("1525571", 7.8, 1, {"hiz": 2.4, "z0": 1.15, "oy": 0.44, "cy": 0.44, "pozlama": 1.25}),  # güneş dünyanın kenarından doğuyor
        ("1220350", 2.6, 1, {"hiz": 4.0, "z0": 1.25, "oy": 0.61, "cy": 0.71, "telafi": 0.85, "pozlama": 0.85}),  # yıldız alanında tutuşan altın bulutsu (yazının üstünde)
        ("1567717", 16.3, 1, {"hiz": 1.0}),          # yakından Dünya: Karadeniz, Anadolu, Doğu Akdeniz
    ], {"satir_vuruslari": [1, 3]}),
    ("m15", ["bilgi bilen", "bilgi üretir"], 2, [
        ("1768568", 5.5, 1, {"telafi": 0.93, "pozlama": 0.65}),      # Orion bulutsusu
        ("1468453", 5.08, 1, {"hiz": 2.2, "cy": 0.62}),  # filizler açılıyor (son kare: tomurcuk yazıya girmeden)
    ]),
    ("m07", ["sıralama bilgiye göreymiş"], 2, [
        ("2845678", 0.3, 1, {"hiz": 1.5, "z0": 1.2, "oy": 0.35, "pozlama": 0.9}),  # yıldız izleri: her yıldız aynı çizgiyi çiziyor
        ("5243303", 10.0, 1, {}),                         # kar sırtları, kobalt gölgeler
    ]),
    ("m02", ["güç bilginin elindedir", "yani elinde bilgi olanın"], 4, [
        ("2526059", 4.0, 1, {"pozlama": 1.25}),           # teleskoptan güneş diski, leke grubu
        ("860458", 1.0, 1, {"pozlama": 0.8}),             # fırtına bulutları
        ("1737892", 4.3, 1, {"hiz": 2.0, "z0": 1.4, "ox": 0.63, "oy": 0.28}),  # kibrit mumu yakıyor (alev yazının solunda)
        ("860446", 4.0, 1, {"pozlama": 0.82}),            # yükselen bulut kulesi
    ], {"satir_vuruslari": [0, 2]}),
    ("m14", ["bilgi en temel cevherdir"], 2, [
        ("2928568", 9.5, 1, {"z0": 1.42, "ox": 0.29, "oy": 0.33, "pozlama": 0.65}),  # kesilmiş zebercet taşları
        ("3801980", 0.6, 1, {"cx": 0.46, "pozlama": 0.6}),  # altın külçeleri
    ]),
    ("m22", ["bilgi evrenin özüdür", "insan da"], 3, [
        ("3082813", 16.0, 1, {"hiz": 1.5, "telafi": 0.93}),               # sarmal galaksi
        ("3798209", 14.0, 1, {"pozlama": 0.85}),          # ışıyan hücre, liflerle: "insan da"
        ("4383734", 0.3, 1, {"hiz": 1.6}),                # Samanyolu kuşağı
    ], {"satir_vuruslari": [0, 1]}),
    ("m08", ["bilgi en büyük sermaye,", "ama insanda olursa"], 4, [
        ("2504198", 3.0, 1, {"z0": 1.42, "ox": 0.72, "oy": 0.52}),  # potadan dökülen erimiş maden
        ("2304002", 15.0, 1, {}),                         # yukarıdan ekili tarlalar
        ("3259102", 7.0, 1, {"hiz": 2.0, "z0": 1.3, "ox": 0.6, "oy": 0.63}),  # gece yüzünde şehir ışıkları
        ("1764341", 0.5, 1, {"hiz": 1.6, "telafi": 0.9}),                # sarmal galaksi (M81): mor kollar, sıcak çekirdek
    ], {"satir_vuruslari": [0, 2]}),
    ("m18", ["yapay zekâ", "beyinleri boşaltırsa olmaz"], 3, [
        ("2153111", 3.2, 1, {"z0": 1.2, "ox": 0.4245, "oy": 0.583, "cx": 0.41, "cy": 0.6}),  # fiber optik (beyaz uçlar yazının sağında kalır)
        ("1958278", 10.3, 1, {"hiz": 1.0, "pozlama": 0.65}),  # MR kesitleri (11,1. sn'den sonra göz yuvaları görünür: hız ve giriş artırılmaz)
        ("3101659", 4.0, 1, {"hiz": 2.0}),                # çatlayan kırmızı disk
    ], {"satir_vuruslari": [0, 1]}),
    ("m03", ["bilmeyen doğruyu soramaz"], 2, [
        ("2442110", 9.5, 1, {"z0": 1.25, "oy": 0.62}),  # ayın önünde çıplak dallar (ay yazının üstünde)
        ("4399058", 6.4, 1, {"hiz": 2.0, "z0": 1.2, "ox": 0.4, "oy": 0.38, "pozlama": 0.75}),  # ufka bakan yolcu
    ]),
    ("m10", ["bilgisiz insan", "yapay zekâyı kullanamaz"], 3, [
        ("1148578", 9.0, 1, {"hiz": 4.0, "z0": 1.5, "ox": 0.45, "oy": 0.7, "telafi": 0.88}),  # kum tepesinin sırtı, uzun gölge
        ("2831083", 6.0, 1, {}),               # plazma: iki nöron gibi
        ("4800494", 9.0, 1, {"pozlama": 0.65}),           # çiy damlalı ağ
    ]),
    ("m11", ["yapay zekâyı", "bilgimiz kadar kullanırız"], 3, [
        ("2017183", 2.0, 1, {"pozlama": 0.75}),           # yukarıdan köpük damarları: canlı ağ
        ("4516481", 12.0, 1, {"z0": 1.35, "oy": 0.3}),  # kıvılcım patlaması (yazının altında)
        ("4183049", 2.0, 1, {"tekrarsiz": True}),         # kumda ışık ağı (dosya 5 karede 3 yeni resim taşıyor)
    ]),
    ("m12", ["insan, bilgileri kadar", "geniş düşünür"], 3, [
        ("2302880", 5.0, 1, {}),                          # atmosfer çizgisi altında bulutlar
        ("2337578", 6.3, 1, {"z0": 1.2, "ox": 0.42, "cx": 0.32, "pozlama": 0.8}),  # sisli kıyının üstünde, uçurumda tek insan
        ("1078114", 12.5, 1, {"z0": 1.15, "ox": 0.42}),  # sıradağların üstünde gün doğumu
    ]),
    ("m13", ["beyni genişleten de", "güçlendiren de bilgidir"], 4, [
        ("1584127", 4.0, 1, {"z0": 1.3, "ox": 0.45, "oy": 0.4}),  # tek nöron, siyah üstünde
        ("2370587", 9.5, 1, {"hiz": 1.2, "pozlama": 0.82, "aralik": "tv"}),  # suda açılan mürekkep (dosyanın aralık etiketi yanlış)
        ("920791", 9.0, 1, {"hiz": 2.0, "z0": 1.15, "oy": 0.48, "pozlama": 0.72}),  # çıplak ağaç tacı: dallanma
        ("4028392", 5.5, 1, {"hiz": 3.0}),                # yapraklanan ağaç
    ]),
    ("m09", ["yapay zekâdansa", "asıl insanın bilmesi lazım"], 4, [
        ("5162645", 1.0, 1, {}),                          # yapay ışık noktaları
        ("2284787", 3.2, 1, {}),                          # teleskop başındaki insan
        ("1567738", 7.4, 1, {"hiz": 2.0, "z0": 1.1, "ox": 0.42}),  # Ay'ın ardından çıkan Dünya (yazı Ay yüzeyinde)
        ("3116035", 3.4, 1, {"z0": 1.17, "ox": 0.575, "oy": 0.425, "cx": 0.5, "cy": 0.5, "pozlama": 0.65}),  # büyüteç altında çiçekler (sol alt köşedeki parmak ucu kadraj dışında)
    ], {"satir_vuruslari": [0, 1]}),
    ("m04", ["niye öğreneyim ki", "kendin için"], 3, [
        ("3454493", 1.0, 1, {}),                          # Helix bulutsusu: turuncu halka, mavi çekirdek
        ("3260296", 6.2, 1, {"hiz": 2.0, "z0": 1.2, "ox": 0.417, "oy": 0.44, "cx": 0.39, "cy": 0.44, "telafi": 1.06, "pozlama": 0.957}),  # kara delik: yığılma diski ve jetler (yazı jetin solundaki karanlıkta)
        ("1761461", 4.0, 1, {"hiz": 2.4, "pozlama": 0.65}),  # yörüngeden kasırga sarmalı
    ], {"satir_vuruslari": [0, 1]}),
    ("m16", ["insanın zevkten çok", "bilgiye ihtiyacı var"], 4, [
        ("2186164", 5.0, 1, {"pozlama": 0.8}),            # denizde güneş yansıması
        ("1765106", 0.6, 1, {}),                          # kırılan dalga
        ("2525702", 3.8, 1, {"hiz": 2.0}),                # fidan diken eller
        ("2813743", 15.0, 1, {"pozlama": 0.75}),          # güneşe yükselen kabarcıklar
    ]),
    ("m17", ["insanın temel geliştiricisi", "bilgidir"], 3, [
        ("2576324", 0.3, 1, {"hiz": 10.0, "z0": 1.05, "ox": 0.53}),  # siyah üstünde açan sarı zambak
        ("1921342", 1.5, 1, {"hiz": 1.6, "z0": 1.25, "oy": 0.43, "pozlama": 1.1}),  # yandan galaksi: parlayan çekirdek (yazı koyu toz şeridinde)
        ("5170898", 4.0, 1, {"z0": 1.3, "ox": 0.33, "pozlama": 0.8, "tekrarsiz": True}),  # yosun ormanında ışık
    ], {"satir_vuruslari": [0, 2]}),
    ("m23", ["insan bilgisi nispetinde", "bir değer kazanır"], 4, [
        ("1887265", 3.6, 1, {}),                          # altın dolunay
        ("1806209", 15.0, 1, {"hiz": 4.0}),               # büyüyen buz
        ("2153771", 7.0, 1, {"hiz": 2.0}),                # pirinç pusula, yakın çekim
        ("1416661", 0.5, 1, {}),                          # turkuaz kaynak, toprak rengi halka
    ]),
    ("m20", ["bilginin değeri", "insandaysa büyük"], 3, [
        ("3458702", 0.8, 1, {}),                          # turkuaz sığlıkta mercanlar
        ("1567714", 18.0, 1, {"hiz": 2.0, "pozlama": 0.75}),  # siyahın içinde bütün Dünya: Afrika, Arabistan, Akdeniz
        ("5140121", 0.0, 1, {"hiz": 2.5, "z0": 1.035, "ox": 0.575, "oy": 0.4, "cx": 0.55}),  # dev güneş diski (yazının solunda)
    ], {"satir_vuruslari": [0, 1]}),
    ("m26", ["hep değer bilgidedir,", "insanda olan"], 3, [
        ("3953411", 20.3, 1, {"cy": 0.42, "tekrarsiz": True}),  # yıldız alanında açık leylak bulutsu
        ("3656318", 22.0, 1, {"hiz": 2.0, "cx": 0.4, "cy": 0.6}),  # turkuaz denizde ada kıyısı
        ("1737892", 8.5, 1, {"z0": 1.42, "ox": 0.63, "oy": 0.42}),  # tek başına yanan mum (alev yazının solunda)
    ], {"satir_vuruslari": [0, 1]}),
    ("m19", ["bilginin “insanda olması”ndan", "değerli ne var"], 4, [
        ("267025", 0.9, 1, {"cy": 0.45}),                 # kızıl denizanası
        ("3454493", 13.0, 1, {"hiz": 1.0, "telafi": 0.91}),               # Helix bulutsusu (ikinci kesit): mavi düzlem, turuncu kenar
        ("4015153", 1.5, 1, {"hiz": 1.0, "telafi": 1.07}),  # Dünya'nın gece yüzü, şehir ışıkları (yazı karanlık yüzde; kamera uzaklaştığı için telafi)
        ("3713327", 5.6, 1, {"z0": 1.2, "ox": 0.59, "pozlama": 0.8}),  # su altından güneş
    ]),
    ("m21", ["insan bilginin cennetidir"], 2, [
        ("2430962", 0.6, 2, {"hiz": 1.0, "pozlama": 0.62}),  # açan şakayık (nefes: iki vuruş)
    ]),
    ("m27", ["insanın öğrenmesinden", "önemli ne var"], 3, [
        ("962779", 14.6, 1, {"pozlama": 1.3}),            # mum ışığında açık kitap, dönen sayfa
        ("2031403", 5.5, 1, {}),                          # sekoyaların arasında ışık huzmeleri
        ("3071047", 1.0, 1, {"z0": 1.42, "ox": 0.27, "oy": 0.64, "pozlama": 0.85}),  # ışığa tutulmuş yaprak damarları
    ]),
    ("m28", ["insanın özelleştirici özelliği", "öğrenmesidir"], 4, [
        ("1328053", 0.4, 1, {"hiz": 2.0, "z0": 1.03, "ox": 0.31, "oy": 0.68, "pozlama": 0.85}),  # fırtına göğünde gökkuşağı: tayf
        ("2773571", 2.0, 1, {"hiz": 2.0, "z0": 1.25, "oy": 0.56, "pozlama": 1.1}),  # açık denizde tek başına adacıklar (yazı iki adanın arasındaki suda)
        ("1921342", 9.0, 1, {"hiz": 1.6, "telafi": 0.98}),                # aynı galaksinin toz şeridi (ikinci kesit)
        ("2359817", 4.0, 1, {}),                          # karla kaplı krater
    ]),
    ("m30", ["öğretmek en yüksek sanattır", "öğrenmek de"], 3, [
        ("1768568", 12.0, 1, {"hiz": 1.0, "z0": 1.25, "ox": 0.4, "oy": 0.6, "telafi": 0.94, "pozlama": 0.85}),  # Orion bulutsusunun kalbi (ikinci kesit)
        ("3923945", 19.6, 1, {"z0": 1.35, "ox": 0.36, "pozlama": 0.88}),  # ebru: battal desen (fırçayı tutan el kadraj dışında)
        ("1061434", 9.75, 1, {"cx": 0.35, "cy": 0.4}),    # kanat açıp yükselen martı (son karede kuş bütün)
    ]),
    ("m06", ["öğrenmeyi öğrenmek için;", "öğrenmek"], 3, [
        ("1465102", 0.5, 1, {}),                           # rüzgârın kumda yinelediği desen
        ("1486330", 8.0, 1, {}),                           # yıldız alanında ilerleyiş
        ("2808415", 0.5, 1, {}),                           # sırtın üstünde Samanyolu
    ], {"satir_vuruslari": [0, 2]}),
    ("m05", ["öğrenmeye bağımlı olmak"], 2, [
        ("1341715", 1.2, 1, {"hiz": 2.0}),                # ışık hızı: turkuaz tünel
        ("1749527", 5.2, 1, {"pozlama": 0.6}),            # ışık hızı: sarı çizgiler
    ]),
    ("m24", ["insanlık bilgiye akacak", "her türlü"], 3, [
        ("2158016", 8.2, 1, {"hiz": 1.5, "telafi": 0.83}),           # kıvrılan nehir
        ("2596478", 4.0, 1, {}),                           # kayaların arasından akan beyaz su
        ("3561797", 4.4, 1, {"cy": 0.52, "pozlama": 0.8}),       # kuma yayılan gelgit (köpük çekim bitmeden yazıya varmaz)
    ], {"satir_vuruslari": [0, 1]}),
    # doruk: kızıl bulutsunun içinden ileri, çift hızda dört görüntü, ufka bakan insan, sonra dünyanın kenarında sabah karta erir
    ("m25", ["insanlığın istikbali", "insanların bilgisiyledir"], 4, [
        ("3454490", 0.6, 1, {"hiz": 2.0, "telafi": 0.83}),           # kızıl bulutsunun içinden
        ("4126453", 5.0, 0.5, {"z0": 1.2, "ox": 0.56, "pozlama": 1.25}),  # güneşin tamamı
        ("3734795", 3.8, 0.5, {"hiz": 2.0}),         # su altından köpük ve güneş
        ("1338388", 0.5, 0.5, {}),                         # yeşim suda buz parçaları
        ("4399058", 8.5, 0.5, {"z0": 1.2, "oy": 0.38, "cx": 0.45}),  # ufka bakan insan
        ("132244", 8.3, 1, {"hiz": 1.3, "z0": 1.2, "ox": 0.6, "oy": 0.47, "cx": 0.68, "cy": 0.534, "pozlama": 0.85}),  # atmosfer çizgisi, bulutların üstünde sabah
    ]),
]

KART = {
    "satirlar": ["bilgi hazinesine sahip insan,", "en büyük hazinedir"],
    "punto_1080": 78,
    # ilk satır kartla birlikte gelir; ikinci satırın kelimeleri notalarla tek tek belirir
    "kelime_vuruslari": [0, 0, 0, 0, 4, 6, 8],
    "yazi_cikis_vurus": 10.4,
}
LOGO = {"klasor": "varliklar/logo", "vurus": 10.4, "isaret_sure": 0.95, "harf_vuruslari": [12, 13, 14, 15], "yukseklik": 0.66}
SON_VURUS = 24

# Kenz Serif = Sedan Regular; yalnızca "a" ve "e" daha büyük iç boşlukla yeniden çizildi
# (varliklar/font/kaynak: ciz.py --varyant b; Sedan'ın eğik karnını ve yükselen çizgisini koruyan çizim)
YAZI = {"font": "varliklar/font/KenzSerif-Regular.ttf", "punto_1080": 53}


# stok müzikte montaj 88 vuruş (22 ölçü): dört mottodan birer çekim çıkar
STOK_CIKAR = {"m02": 3, "m16": 1, "m23": 1, "m28": 1}


def uyarla(bloklar: list, muzik: str) -> tuple[list, int]:
    """Müziğin yapısına göre küçük kurgu farkları. Dönen: (bloklar, kart sonrası toplam vuruş)."""
    if muzik != "stok":
        return bloklar, SON_VURUS
    yeni = []
    for blok in bloklar:
        kimlik, satirlar, vurus, cekimler = blok[:4]
        sec = dict(blok[4]) if len(blok) > 4 else {}
        cekimler = list(cekimler)
        if kimlik in STOK_CIKAR:
            cikan = cekimler.pop(STOK_CIKAR[kimlik])
            vurus -= cikan[2]
            if "satir_vuruslari" in sec:
                sec["satir_vuruslari"] = [min(v, vurus - 1) for v in sec["satir_vuruslari"]]
        yeni.append((kimlik, satirlar, vurus, cekimler, sec))
    return yeni, 26


def plan(muzik: str = "claude") -> dict:
    bloklar = []
    kaynak, son_vurus = uyarla(BLOKLAR, muzik)
    for blok in kaynak:
        kimlik, satirlar, vurus, cekimler = blok[:4]
        b = {"id": kimlik, "vurus": vurus, "cekimler": [dict(klip=k, giris=g, vurus=v, **s) for k, g, v, s in cekimler]}
        if satirlar:
            b["satirlar"] = satirlar
        if len(blok) > 4:
            b.update(blok[4])
        bloklar.append(b)
    return {
        "fps": 24, "boyut": [1280, 720], "tohum": 7,
        **MUZIKLER[muzik],
        "montaj": {"ilk_vurus": 0},
        "itme": {"oran": 1.4},          # tek tip itme: vuruş başına x1,40 (bkz. baştaki açıklama)
        "yazi": YAZI,
        "acilis": {"t0": 0.0, "t1": 0.5},
        "bloklar": bloklar,
        "kart": KART, "logo": LOGO, "son_vurus": son_vurus, "kapanis_sure": 0.9,
    }


if __name__ == "__main__":
    json.dump(plan(sys.argv[1] if len(sys.argv) > 1 else "claude"), sys.stdout, ensure_ascii=False, indent=1)
