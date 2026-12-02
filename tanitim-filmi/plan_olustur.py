#!/usr/bin/env python3
"""Kurgu planı: hangi motto kaç vuruş kalır, altında hangi klipler oynar.

Bu dosya filmin "kurgu defteri"dir; elle yazılır. Çalıştırınca plan.json üretir:
    python3 plan_olustur.py [muzik_ayari] > plan.json     (muzik_ayari: claude | stok)

Her çekim: (klip_id, giriş_saniyesi, vuruş, {seçenekler})
  seçenekler: hiz (kaynağı hızlandır), cx/cy (itmenin yöneldiği nokta, 0-1), itme (vuruş başına ölçek artışı),
              z0/z1 (ölçek), ayna, pozlama
Mottoların metni kullanıcının listesinden harfi harfine alınır; yalnızca satır kırılımları seçilmiştir.
"""
from __future__ import annotations

import json
import sys

# --- müzik ızgaraları -------------------------------------------------------------------------
MUZIKLER = {
    # Claude bestesi: 96 BPM, vuruş 0,625 sn (24 kare/sn'de tam 15 kare), film 72,5 sn
    "claude": {
        "muzik": {"dosya": "muzik/kenz-muzik.wav", "bas": 0.0},
        "izgara": {"t0": 0.0, "T": 0.625},
    },
    # Shutterstock 1257342 "Emotional Stakes" (kurgulanmış 72,5 sn'lik sürüm): 97,5 BPM, tutti 54,15 sn'de biter
    "stok": {
        "muzik": {"dosya": "music/edit_1257342_B.wav", "bas": 0.0, "lufs": -16, "kapanis": 1.2},
        "izgara": {"t0": 0.0, "T": 0.615372},
    },
}

G = "giris"

# --- kurgu defteri ----------------------------------------------------------------------------
# (id, satırlar, vuruş, çekimler)
BLOKLAR = [
    # açılış: karanlıktan tam tutulma; ilk ışık dönerken ilk motto girer
    (G, None, 4, [("2852164", 1.7, 4, {"itme": 0.11})]),

    ("m01", ["insanlık uyan", "tüketimden üretime geç"], 4, [
        ("16942546", 0.5, 1, {"hiz": 1.6}),            # ISS: güneş dünyanın kenarından doğuyor
        ("2899663", 0.2, 1, {"cx": 0.58}),              # göz açılıyor
        ("2728352", 20.05, 1, {}),                      # filaman yanıyor
        ("1468453", 5.2, 1, {"hiz": 2.2, "cy": 0.62}),  # filizler açılıyor
    ]),
    ("m15", ["bilgi bilen", "bilgi üretir"], 2, [
        ("1768568", 5.5, 1, {}),                        # Orion bulutsusu
        ("4220206509", 5.0, 1, {"hiz": 4.0}),           # büyüyen kristaller
    ]),
    ("m07", ["sıralama bilgiye göreymiş"], 2, [
        ("2657153", 5.0, 1, {"cx": 0.42}),              # Jüpiter
        ("2853187", 5.0, 1, {"cx": 0.44}),              # yarım ay
    ]),
    ("m02", ["güç bilginin elindedir", "yani elinde bilgi olanın"], 4, [
        ("6223670", 12.6, 1, {}),                       # güneş yüzeyi
        ("1775261", 0.8, 1, {"cy": 0.45}),              # patlayan yanardağ
        ("3714776", 2.0, 1, {"hiz": 1.5}),              # lav
        ("4369745", 2.5, 1, {"cy": 0.45}),              # meşale
    ]),
    ("m14", ["bilgi en temel cevherdir"], 2, [
        ("4189933509", 10.0, 1, {}),                    # ametist
        ("3801980", 0.6, 1, {"cx": 0.46}),              # altın külçeleri
    ]),
    ("m22", ["bilgi evrenin özüdür", "insan da"], 3, [
        ("3082813", 16.0, 1, {"hiz": 1.5}),             # sarmal galaksi
        ("1764341", 2.0, 1, {"hiz": 1.5}),              # M81
        ("13444880", 7.0, 1, {}),                       # gerçek nöronlar
    ]),
    ("m08", ["bilgi en büyük sermaye,", "ama insanda olursa"], 4, [
        ("1088181039", 0.6, 1, {}),                     # dökülen altın
        ("1755854", 2.5, 1, {}),                        # altın pırıltı
        ("1745668", 17.2, 1, {}),                       # dünyanın gece ışıkları
        ("2302880", 5.0, 1, {}),                        # atmosfer çizgisi altında bulutlar
    ]),
    ("m18", ["yapay zeka beyinleri", "boşaltırsa olmaz"], 3, [
        ("2153111", 3.2, 1, {}),                        # fiber optik
        ("1958278", 10.3, 1, {"hiz": 1.5}),             # MR kesitleri
        ("3101659", 4.0, 1, {"hiz": 2.0}),              # çatlayan kırmızı disk
    ]),
    ("m03", ["bilmeyen doğruyu soramaz"], 2, [
        ("1308796", 5.0, 1, {}),                        # karanlık suda balık sürüsü
        ("2442110", 9.5, 1, {}),                        # ayın önünde çıplak dallar
    ]),
    ("m10", ["bilgisiz insan", "yapay zekayı kullanamaz"], 3, [
        ("5162645", 1.0, 1, {}),                        # renkli ışık noktaları
        ("3913442", 3.72, 1, {}),                       # ışıkla çizilen dalga
        ("4800494", 9.0, 1, {}),                        # çiy damlalı ağ
    ]),
    ("m11", ["yapay zekayı", "bilgimiz kadar kullanırız"], 3, [
        ("2831083", 6.0, 1, {}),                        # plazma: iki nöron gibi
        ("4516481", 12.0, 1, {}),                       # kıvılcım patlaması
        ("1486330", 8.0, 1, {}),                        # yoğun yıldız alanı
    ]),
    ("m12", ["insan, bilgileri kadar", "geniş düşünür"], 3, [
        ("4383734", 0.3, 1, {"hiz": 1.6}),              # Samanyolu
        ("3986201963", 6.0, 1, {"hiz": 1.5}),           # yıldız izleri
        ("2808415", 0.6, 1, {"hiz": 1.5}),              # galaksi merkezi
    ]),
    ("m13", ["beyni genişleten de", "güçlendiren de bilgidir"], 3, [
        ("13444880", 24.5, 1, {}),                      # nöronlar (ikinci kesit)
        ("2370587", 4.8, 1, {"hiz": 1.8}),              # suda açılan mürekkep
        ("5061731", 2.6, 1, {}),                        # ay denizanası
    ]),
    ("m09", ["yapay zekadansa", "asıl insanın bilmesi lazım"], 4, [
        ("2286464", 2.6, 1, {}),                        # kitap sayfaları
        ("3733184", 8.0, 1, {"cx": 0.56, "cy": 0.58}),  # yazan el
        ("2791498", 0.3, 1, {"hiz": 1.5}),              # gözlemevi
        ("2284787", 3.2, 1, {}),                        # teleskop başındaki insan
    ]),
    ("m04", ["niye öğreneyim ki", "kendin için"], 3, [
        ("3454493", 1.0, 1, {}),                        # göz gibi Helix bulutsusu
        ("825682", 3.4, 1, {}),                         # mercek parlaması
        ("2899663", 4.2, 1, {"cx": 0.58}),              # açık göz
    ]),
    ("m16", ["insanın zevkten çok", "bilgiye ihtiyacı var"], 3, [
        ("2186164", 5.0, 1, {}),                        # denizde güneş yansıması
        ("1765106", 0.6, 1, {}),                        # kırılan dalga
        ("2813743", 22.7, 1, {}),                       # güneşe yükselen kabarcıklar
    ]),
    ("m17", ["insanın temel geliştiricisi", "bilgidir"], 3, [
        ("5170898", 4.0, 1, {}),                        # yosun ormanında ışık
        ("3587540", 10.8, 1, {}),                       # manta
        ("4028392", 5.5, 1, {"hiz": 3.0}),              # yapraklanan ağaç
    ]),
    ("m23", ["insan bilgisi nisbetinde", "bir değer kazanır"], 3, [
        ("1887265", 0.9, 1, {"hiz": 1.6}),              # altın dolunay
        ("1806209", 15.0, 1, {"hiz": 4.0}),             # büyüyen buz
        ("4220206509", 14.0, 1, {"hiz": 4.0}),          # kristaller (ikinci kesit)
    ]),
    ("m20", ["bilginin değeri", "insandaysa büyük"], 3, [
        ("3114064", 2.0, 1, {}),                        # turuncu damar akışı
        ("1088181039", 3.2, 1, {}),                     # altın (ikinci kesit)
        ("5140121", 1.6, 1, {"hiz": 2.5, "cx": 0.42, "cy": 0.45}),  # dev güneş diski
    ]),
    ("m26", ["hep değer bilgidedir,", "insanda olan"], 3, [
        ("1739839", 5.0, 1, {"hiz": 1.5}),              # turkuaz bulutsu
        ("4189933509", 16.6, 1, {}),                    # ametist (ikinci kesit)
        ("3767390", 4.0, 1, {}),                        # ışıklı mağarada balık sürüsü
    ]),
    ("m19", ["bilginin “insanda olması”ndan", "değerli ne var"], 4, [
        ("267025", 0.9, 1, {"cy": 0.45}),               # kızıl denizanası
        ("2017183", 4.0, 1, {}),                        # sinir ağı gibi köpük damarları
        ("1958278", 7.0, 1, {"hiz": 1.5}),              # MR (ikinci kesit)
        ("3713327", 5.6, 1, {}),                        # su altından güneş
    ]),
    ("m21", ["insan bilginin cennetidir"], 3, [
        ("2430962", 0.6, 2, {"hiz": 1.6}),              # açan şakayık (nefes: iki vuruş)
        ("3104290", 3.9, 1, {"hiz": 1.8, "pozlama": 1.55}),  # kuzey ışıkları
    ]),
    ("m27", ["insanın öğrenmesinden", "önemli ne var"], 3, [
        ("3071047", 7.0, 1, {}),                        # yaprak damarları, güneş
        ("2031403", 2.0, 1, {}),                        # ormanda ışık huzmeleri
        ("1468453", 6.8, 1, {"hiz": 2.2, "cy": 0.58}),  # filizler (ikinci kesit)
    ]),
    ("m28", ["insanın özelleştirici özelliği", "öğrenmesidir"], 3, [
        ("1095125573", 0.3, 1, {}),                     # prizma: tayf
        ("1095125573", 3.9, 1, {}),                     # prizma girer
        ("4358993", 2.5, 1, {"hiz": 1.5}),              # bulutu delen güneş
    ]),
    ("m30", ["öğretmek en yüksek sanattır", "öğrenmek de"], 3, [
        ("3733184", 19.0, 1, {"cx": 0.56, "cy": 0.58}), # yazan el (ikinci kesit)
        ("2286464", 6.0, 1, {}),                        # kitap sayfaları (ikinci kesit)
        ("2728352", 15.2, 1, {}),                       # parlayan filaman
    ]),
    ("m06", ["öğrenmeyi öğrenmek için;", "öğrenmek"], 3, [
        ("3913442", 9.0, 1, {}),                        # ışıkla çizilen sonsuzluk
        ("3986201963", 10.6, 1, {"hiz": 1.5}),          # yıldız izleri (ikinci kesit)
        ("3082813", 24.0, 1, {"hiz": 1.5}),             # sarmal galaksi (ikinci kesit)
    ]),
    ("m05", ["öğrenmeye bağımlı olmak"], 2, [
        ("1749527", 5.2, 1, {}),                        # ışık hızı: sarı çizgiler
        ("1341715", 1.2, 1, {}),                        # ışık hızı: turkuaz tünel
    ]),
    ("m24", ["insanlık bilgiye akacak", "her türlü"], 3, [
        ("2158016", 8.2, 1, {"hiz": 1.5}),              # kıvrılan nehir
        ("3561797", 4.6, 1, {}),                        # kuma yayılan gelgit
        ("1765106", 4.6, 1, {}),                        # dalga (ikinci kesit)
    ]),
    # doruk: çift hızda iki parlama, sonra dünyanın kenarında gün doğumu karta erir
    ("m25", ["insanlığın istikbali", "insanların bilgisiyledir"], 4, [
        ("1341715", 6.8, 1, {}),                        # tünelin ucundaki ışık
        ("3454490", 0.6, 1, {}),                        # kızıl bulutsunun içinden
        ("1768568", 12.6, 0.5, {}),                     # Orion'un çekirdeği
        ("6223670", 25.2, 0.5, {}),                     # güneşin tamamı
        ("16942546", 11.2, 1, {"hiz": 1.3}),            # atmosfer çizgisi, sabah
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

YAZI = {"font": "varliklar/font/Sedan-Regular.ttf", "punto_1080": 47}


def uyarla(bloklar: list, muzik: str) -> tuple[list, int]:
    """Müziğin yapısına göre küçük kurgu farkları. Dönen: (bloklar, kart sonrası toplam vuruş)."""
    if muzik != "stok":
        return bloklar, SON_VURUS
    # stok parçada montaj 88 vuruş (22 ölçü): açılış 2 vuruşa iner, iki çekim çıkar
    yeni = []
    for kimlik, satirlar, vurus, cekimler in bloklar:
        cekimler = list(cekimler)
        if kimlik == G:
            k, g, v, sec = cekimler[0]
            vurus, cekimler = 2, [(k, g + 1.0, 2, {**sec, "itme": 0.16})]
        elif kimlik == "m21":
            k, g, v, sec = cekimler[0]
            vurus, cekimler = 2, [(k, g, 1, sec), cekimler[1]]
        elif kimlik == "m25":
            vurus, cekimler = 3, [cekimler[0]] + cekimler[2:]
        yeni.append((kimlik, satirlar, vurus, cekimler))
    return yeni, 26


def plan(muzik: str = "claude") -> dict:
    bloklar = []
    kaynak, son_vurus = uyarla(BLOKLAR, muzik)
    for kimlik, satirlar, vurus, cekimler in kaynak:
        b = {"id": kimlik, "vurus": vurus, "cekimler": [dict(klip=k, giris=g, vurus=v, **s) for k, g, v, s in cekimler]}
        if satirlar:
            b["satirlar"] = satirlar
        bloklar.append(b)
    return {
        "fps": 24, "boyut": [1280, 720], "tohum": 7,
        **MUZIKLER[muzik],
        "montaj": {"ilk_vurus": 0},
        "yazi": YAZI,
        "acilis": {"t0": 0.0, "t1": 1.3 if muzik == "claude" else 0.9},
        "bloklar": bloklar,
        "kart": KART, "logo": LOGO, "son_vurus": son_vurus, "kapanis_sure": 0.9,
    }


if __name__ == "__main__":
    json.dump(plan(sys.argv[1] if len(sys.argv) > 1 else "claude"), sys.stdout, ensure_ascii=False, indent=1)
