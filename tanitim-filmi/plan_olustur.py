#!/usr/bin/env python3
"""Kurgu planı: hangi motto kaç vuruş kalır, altında hangi klipler oynar.

Bu dosya filmin "kurgu defteri"dir; elle yazılır. Çalıştırınca plan.json üretir:
    python3 plan_olustur.py [muzik_ayari] > plan.json     (muzik_ayari: claude | stok)

Her çekim: (klip_id, giriş_saniyesi, vuruş, {seçenekler})
  seçenekler: hiz (kaynağı hızlandır), cx/cy (itmenin yöneldiği nokta, 0-1), itme (vuruş başına ölçek artışı),
              ox/oy (itmenin başladığı bakış merkezi; z0 > 1 ile kadrajı kaydırır), z0/z1 (ölçek), ayna, pozlama
Aynı klip en fazla iki kez, farklı kesitlerle ve en az 19 vuruş arayla kullanılır.
Mottoların metni kullanıcının listesinden alınır; satır kırılımları seçilmiştir. Kullanıcının onayladığı
üç yazım düzeltmesi vardır: "zekâ" (düzeltme işaretiyle), "nispetinde", "bilgisiyledir".
"""
from __future__ import annotations

import json
import sys

# --- müzik ızgaraları -------------------------------------------------------------------------
MUZIKLER = {
    # Claude bestesi (muzik/bestele.py -> muzik/muzik.wav): 96 BPM, vuruş 0,625 sn (24 kare/sn'de tam 15 kare), film 72,5 sn
    "claude": {
        "muzik": {"dosya": "muzik/muzik.wav", "bas": 0.0},
        "izgara": {"t0": 0.0, "T": 0.625},
    },
    # Shutterstock 1257342 "Emotional Stakes" (kurgulanmış 72,5 sn'lik sürüm): 97,5 BPM, tutti 54,15 sn'de biter
    "stok": {
        "muzik": {"dosya": "music/edit_1257342_B.wav", "bas": 0.0, "lufs": -16, "kapanis": 1.2},
        "izgara": {"t0": 0.0, "T": 0.615372},
    },
}

H = {"itme": 0.62}     # hızlı itme sınıfı (referansta %100 -> %175): açılışta ve finale doğru

# --- kurgu defteri ----------------------------------------------------------------------------
# (id, satırlar, vuruş, çekimler[, blok seçenekleri])
#   blok seçenekleri: satir_vuruslari = her satırın belireceği vuruş (motto başına göre)
# Toplam 92 vuruş = 23 ölçü; kart 57,5 sn'de (müzikte varış akoru).
BLOKLAR = [
    # açılış: karanlıktan tam tutulma; elmas yüzük parlarken ilk satır, göz açılırken ikinci satır gelir
    ("m01", ["insanlık uyan", "tüketimden üretime geç"], 5, [
        ("2852164", 2.5, 2, {"hiz": 1.6, "itme": 0.10}),  # tam tutulma -> elmas yüzük
        ("16942546", 0.5, 1, {"hiz": 1.6, **H}),          # ISS: güneş dünyanın kenarından doğuyor
        ("2899663", 0.4, 1, {"cx": 0.58, **H}),           # göz açılıyor
        ("3738452", 0.7, 1, {"pozlama": 0.8, **H}),       # çamura biçim veren eller
    ], {"satir_vuruslari": [1, 3]}),
    ("m15", ["bilgi bilen", "bilgi üretir"], 2, [
        ("1768568", 5.5, 1, {"pozlama": 0.65, **H}),      # Orion bulutsusu
        ("1468453", 5.2, 1, {"hiz": 2.2, "cy": 0.62, **H}),  # filizler açılıyor
    ]),
    ("m07", ["sıralama bilgiye göreymiş"], 2, [
        ("3986201963", 6.0, 1, {"hiz": 1.5, "pozlama": 1.7, **H}),  # kutup yıldızı çevresinde halkalar
        ("5243303", 10.0, 1, {}),                         # kar sırtları, kobalt gölgeler
    ]),
    ("m02", ["güç bilginin elindedir", "yani elinde bilgi olanın"], 4, [
        ("6223670", 12.6, 1, {}),                         # güneş yüzeyi
        ("860458", 1.0, 1, {"pozlama": 0.8}),             # fırtına bulutları
        ("1737892", 4.3, 1, {"hiz": 2.0, "z0": 1.5, "z1": 1.85, "ox": 0.63, "oy": 0.28}),  # kibrit mumu yakıyor (alev yazının solunda)
        ("860446", 4.0, 1, {"pozlama": 0.82}),            # yükselen bulut kulesi
    ], {"satir_vuruslari": [0, 2]}),
    ("m14", ["bilgi en temel cevherdir"], 2, [
        ("4189933509", 10.0, 1, {}),                      # ametist
        ("3801980", 0.6, 1, {"cx": 0.46, "pozlama": 0.6}),  # altın külçeleri
    ]),
    ("m22", ["bilgi evrenin özüdür", "insan da"], 3, [
        ("3082813", 16.0, 1, {"hiz": 1.5}),               # sarmal galaksi
        ("13444880", 7.0, 1, {"pozlama": 0.8}),           # gerçek nöronlar: "insan da"
        ("4383734", 0.3, 1, {"hiz": 1.6}),                # Samanyolu kuşağı
    ], {"satir_vuruslari": [0, 1]}),
    ("m08", ["bilgi en büyük sermaye,", "ama insanda olursa"], 4, [
        ("1088181039", 0.6, 1, {}),                       # dökülen altın
        ("2304002", 15.0, 1, {}),                         # yukarıdan ekili tarlalar
        ("2201437", 1.0, 1, {"pozlama": 0.92}),           # parmağı kavrayan bebek eli
        ("3705968", 14.4, 1, {"hiz": 2.0}),               # sayfa çeviren yaşlı el
    ], {"satir_vuruslari": [0, 2]}),
    ("m18", ["yapay zekâ", "beyinleri boşaltırsa olmaz"], 3, [
        ("2153111", 3.2, 1, {}),                          # fiber optik
        ("1958278", 10.3, 1, {"hiz": 1.5, "pozlama": 0.65}),  # MR kesitleri
        ("3101659", 4.0, 1, {"hiz": 2.0}),                # çatlayan kırmızı disk
    ], {"satir_vuruslari": [0, 1]}),
    ("m03", ["bilmeyen doğruyu soramaz"], 2, [
        ("2442110", 9.5, 1, {"z0": 1.25, "z1": 1.6, "oy": 0.62}),  # ayın önünde çıplak dallar (ay yazının üstünde)
        ("4399058", 6.4, 1, {"hiz": 2.0, "z0": 1.2, "z1": 1.6, "ox": 0.40, "oy": 0.38, "pozlama": 0.75}),  # ufka bakan yolcu
    ]),
    ("m10", ["bilgisiz insan", "yapay zekâyı kullanamaz"], 3, [
        ("4235760079", 12.5, 1, {}),                      # kum tepeleri
        ("2831083", 6.0, 1, {"itme": 0.2}),               # plazma: iki nöron gibi
        ("4800494", 9.0, 1, {"pozlama": 0.65}),           # çiy damlalı ağ
    ]),
    ("m11", ["yapay zekâyı", "bilgimiz kadar kullanırız"], 3, [
        ("4189604499", 25.0, 1, {}),                      # camgöbeği lif ağı
        ("4516481", 12.0, 1, {"z0": 1.35, "z1": 1.7, "oy": 0.30}),  # kıvılcım patlaması (yazının altında)
        ("4183049", 2.0, 1, {}),                          # kumda ışık ağı
    ]),
    ("m12", ["insan, bilgileri kadar", "geniş düşünür"], 3, [
        ("2302880", 5.0, 1, {}),                          # atmosfer çizgisi altında bulutlar
        ("3953850657", 1.0, 1, {"hiz": 2.0, "pozlama": 1.35, "cx": 0.58, "cy": 0.62}),  # Samanyolu altında tek insan
        ("1078114", 12.5, 1, {"z0": 1.15, "z1": 1.5, "ox": 0.42}),  # sıradağların üstünde gün doğumu
    ]),
    ("m13", ["beyni genişleten de", "güçlendiren de bilgidir"], 4, [
        ("13444880", 24.5, 1, {"pozlama": 0.8}),          # nöronlar (ikinci kesit)
        ("2370587", 9.5, 1, {"hiz": 1.2, "pozlama": 0.82}),  # suda açılan mürekkep
        ("4160558469", 20.0, 1, {"pozlama": 1.05}),       # gelgitin çizdiği ağaç
        ("4028392", 5.5, 1, {"hiz": 3.0}),                # yapraklanan ağaç
    ]),
    ("m09", ["yapay zekâdansa", "asıl insanın bilmesi lazım"], 4, [
        ("5162645", 1.0, 1, {}),                          # yapay ışık noktaları
        ("2284787", 3.2, 1, {}),                          # teleskop başındaki insan
        ("3733184", 8.0, 1, {"cx": 0.56, "cy": 0.58, "pozlama": 1.0}),  # yazan el
        ("3116035", 3.4, 1, {"pozlama": 0.65}),           # büyüteç altında çiçekler
    ], {"satir_vuruslari": [0, 1]}),
    ("m04", ["niye öğreneyim ki", "kendin için"], 3, [
        ("3454493", 1.0, 1, {}),                          # göz gibi Helix bulutsusu
        ("2899663", 3.6, 1, {"cx": 0.58}),                # açık göz
        ("4617623", 10.8, 1, {"cx": 0.6}),                # ellerden havalanan güvercin
    ], {"satir_vuruslari": [0, 1]}),
    ("m16", ["insanın zevkten çok", "bilgiye ihtiyacı var"], 4, [
        ("2186164", 5.0, 1, {"pozlama": 0.8}),            # denizde güneş yansıması
        ("1765106", 0.6, 1, {}),                          # kırılan dalga
        ("2525702", 3.8, 1, {"hiz": 2.0}),                # fidan diken eller
        ("2813743", 22.7, 1, {"pozlama": 0.65}),          # güneşe yükselen kabarcıklar
    ]),
    ("m17", ["insanın temel geliştiricisi", "bilgidir"], 3, [
        ("4220206509", 5.0, 1, {"hiz": 4.0, "pozlama": 0.6}),  # büyüyen kristaller
        ("4291583", 9.9, 1, {}),                          # dokuyan eller
        ("5170898", 4.0, 1, {"z0": 1.3, "z1": 1.7, "ox": 0.33, "pozlama": 0.8}),  # yosun ormanında ışık
    ], {"satir_vuruslari": [0, 2]}),
    ("m23", ["insan bilgisi nispetinde", "bir değer kazanır"], 4, [
        ("1887265", 3.6, 1, {}),                          # altın dolunay
        ("1806209", 15.0, 1, {"hiz": 4.0}),               # büyüyen buz
        ("4191187471", 3.8, 1, {"pozlama": 0.72}),        # pirinç usturlap
        ("1416661", 0.5, 1, {}),                          # turkuaz kaynak, toprak rengi halka
    ]),
    ("m20", ["bilginin değeri", "insandaysa büyük"], 3, [
        ("3458702", 0.8, 1, {}),                          # turkuaz sığlıkta mercanlar
        ("4902152", 0.3, 1, {"hiz": 2.0}),                # yazan kalem ucu
        ("5140121", 1.6, 1, {"hiz": 2.5, "z0": 1.15, "z1": 1.5, "ox": 0.60, "oy": 0.40, "cx": 0.54}),  # dev güneş diski (yazının solunda)
    ], {"satir_vuruslari": [0, 1]}),
    ("m26", ["hep değer bilgidedir,", "insanda olan"], 3, [
        ("3679231399", 8.0, 1, {"pozlama": 0.8, **H}),    # Ülker yıldız kümesi
        ("3995211337", 3.0, 1, H),                        # zümrüt göl, tuz kıyısı
        ("1737892", 8.5, 1, {"z0": 1.6, "z1": 1.9, "ox": 0.63, "oy": 0.42}),  # tek başına yanan mum (alev yazının solunda)
    ], {"satir_vuruslari": [0, 1]}),
    ("m19", ["bilginin “insanda olması”ndan", "değerli ne var"], 4, [
        ("267025", 0.9, 1, {"cy": 0.45}),                 # kızıl denizanası
        ("2201437", 6.0, 1, {"pozlama": 0.92}),           # bebek eli (ikinci kesit)
        ("3738452", 20.5, 1, {}),                         # çamuru saran eller (ikinci kesit)
        ("3713327", 5.6, 1, {"z0": 1.2, "z1": 1.6, "ox": 0.59, "pozlama": 0.8}),  # su altından güneş
    ]),
    ("m21", ["insan bilginin cennetidir"], 2, [
        ("2430962", 0.6, 2, {"hiz": 1.6, "pozlama": 0.62}),  # açan şakayık (nefes: iki vuruş)
    ]),
    ("m27", ["insanın öğrenmesinden", "önemli ne var"], 3, [
        ("3706934181", 14.0, 1, {}),                      # pencere ışığında okuyan siluet
        ("2031403", 5.5, 1, {}),                          # sekoyaların arasında ışık huzmeleri
        ("3071047", 1.0, 1, {"z0": 1.5, "z1": 1.9, "ox": 0.27, "oy": 0.64, "pozlama": 0.85}),  # ışığa tutulmuş yaprak damarları
    ]),
    ("m28", ["insanın özelleştirici özelliği", "öğrenmesidir"], 4, [
        ("1095125573", 0.3, 1, {}),                       # prizma: tayf
        ("4134307207", 5.5, 1, {"z0": 1.25, "z1": 1.7, "cy": 0.36}),  # buzulun ortasında mavi göl
        ("3733184", 19.0, 1, {"cx": 0.56, "cy": 0.58, "pozlama": 1.0}),  # yazan el (yakın)
        ("2359817", 4.0, 1, {}),                          # karla kaplı krater
    ]),
    ("m30", ["öğretmek en yüksek sanattır", "öğrenmek de"], 3, [
        ("3705968", 17.0, 1, {}),                         # kitabın üstünde yaşlı el
        ("3826262727", 0.5, 1, {}),                       # ebru
        ("4617623", 13.0, 1, {"hiz": 2.0, "cx": 0.6}),    # güvercin yükseliyor (ikinci kesit)
    ]),
    ("m06", ["öğrenmeyi öğrenmek için;", "öğrenmek"], 3, [
        ("1465102", 0.5, 1, H),                           # rüzgârın kumda yinelediği desen
        ("1486330", 8.0, 1, H),                           # yıldız alanında ilerleyiş
        ("2808415", 0.5, 1, H),                           # sırtın üstünde Samanyolu
    ], {"satir_vuruslari": [0, 2]}),
    ("m05", ["öğrenmeye bağımlı olmak"], 2, [
        ("1341715", 1.2, 1, {"hiz": 2.0}),                # ışık hızı: turkuaz tünel
        ("1749527", 5.2, 1, {"pozlama": 0.6}),            # ışık hızı: sarı çizgiler
    ]),
    ("m24", ["insanlık bilgiye akacak", "her türlü"], 3, [
        ("2158016", 8.2, 1, {"hiz": 1.5, **H}),           # kıvrılan nehir
        ("3403584271", 13.0, 1, {"hiz": 2.0, **H}),       # buzul nehrinin örgüleri
        ("3561797", 4.6, 1, {"pozlama": 0.8, **H}),       # kuma yayılan gelgit
    ], {"satir_vuruslari": [0, 1]}),
    # doruk: kızıl bulutsunun içinden ileri, çift hızda dört görüntü, ufka bakan insan, sonra dünyanın kenarında sabah karta erir
    ("m25", ["insanlığın istikbali", "insanların bilgisiyledir"], 4, [
        ("3454490", 0.6, 1, {"hiz": 2.0, **H}),           # kızıl bulutsunun içinden
        ("6223670", 25.2, 0.5, H),                        # güneşin tamamı
        ("4123079471", 4.4, 0.5, H),                      # dalganın içinden
        ("1338388", 0.5, 0.5, H),                         # yeşim suda buz parçaları
        ("4399058", 8.5, 0.5, {"z0": 1.2, "z1": 1.6, "oy": 0.38}),  # ufka bakan insan
        ("16942546", 6.0, 1, {"hiz": 1.3, "ox": 0.65, "oy": 0.35, "z0": 1.3, "z1": 1.8}),  # atmosfer çizgisi, sabah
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
        "yazi": YAZI,
        "acilis": {"t0": 0.0, "t1": 0.5},
        "bloklar": bloklar,
        "kart": KART, "logo": LOGO, "son_vurus": son_vurus, "kapanis_sure": 0.9,
    }


if __name__ == "__main__":
    json.dump(plan(sys.argv[1] if len(sys.argv) > 1 else "claude"), sys.stdout, ensure_ascii=False, indent=1)
