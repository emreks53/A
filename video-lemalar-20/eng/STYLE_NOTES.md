# STYLE_NOTES — S-135 "Atmosferik Katmanlar" sahne rehberi (sahne ajanları için)

Referans: `scenes/S01.js` (ölçüm: kamera hareketli %100 · yerel alan medyanı %4,8 · durgun %0 · lint temiz).
Örnek kareler ve figür/kit test sayfaları: `/home/user/W/kontrol/temel/` (`k_*.png`, `figur_*.png`, `kit_demo.png`).
Önce oradaki kareleri aç, çıtayı gözle gör. Her kararı render edip Read ile bakarak doğrula.

---

## 1. Günün saatine göre palet (`K.TOD[ad]`, kodda hazır)

Katmanlar uzaktan yakına `[ışık, gölge]`. "Bant" = mana bandı (y 1075–1345) için orta-koyu ton.

| ad | gök (üst → ufuk) | pus `haze` | güneş çekirdek / hale | uzak → yakın katmanlar (ışık) | bant | yaprak / ışıklı |
|---|---|---|---|---|---|---|
| `noon` öğle (beyaz-sıcak) | #79B2DC → #A6CBE6 → #E4E8EA → #F7F1E6 | #F7F0E4 | #FFFDF5 / #FFF3D9 | #DCD9DD #EAD8C2 #F2D8B2 #F2CC9C #E9B784 | #9A6446 | #4E9A57 / #7DBF6B |
| `golden` altın saat | #86B9DD → #A9CDE6 → #DCE3EA → #F7EBD9 → #F8E0C0 | #F6E3CA | #FFF7E6 / #FCE3B8 | #CFCCE0 #E2CBC6 #EECBA0 #EDB985 #D9935E | #8E5741 (S01'de mor-kahve #6E4749→#80544F) | #3E9A5F / #74BC6E |
| `sunset` gün batımı | #5F78AE → #9C93B8 → #E7A994 → #F6C48A → #F9D9A6 | #F3C9A2 | #FFF0CC / #FFC88A | #B9A2BC #D3A3A2 #E5A882 #D98C62 #B8694A | #6E3B33 | #3F7E57 / #7FA765 |
| `dusk` alacakaranlık | #3F4F80 → #6F6E9E → #B39CBC → #E2B6AE | #C9AFC4 (lila #B9A6C9) | #FBE3C8 / #E9B6A6 | #9C8DB0 #A88FAE #B08FA1 #9A7488 #6E5470 | #4A3C58 | #3C6A5A / #5E8A6E |
| `night` gece | #141D33 → #1E2A45 → #2B3A5C → #3D4D70 | #3A4868 | ay #F3EEDD / #AFC0DA | #34426A #36446A #3A4670 #3B4570 #303A5E | #2A3150 | #2C4A4C / #41656A |
| `dawn` şafak | #8FA6D2 → #B7BEDC → #EBCFCB → #FBE3CF | #F4DDD2 | #FFF6E8 / #FAD8C2 | #C7C3DD #D9C4CF #E8C6B2 #E3B497 #C08A74 | #7A5052 | #4A8A66 / #7DB07A |
| `fog` sisli gri | #A9B6C2 → #C5CDD3 → #D9DDDE | #D2D8DB | #F4F3EE / #E3E6E6 | #BFC4CA #B3B4B8 #A8A39F #9A918A #7C726C | #5E5755 | #5B7468 / #7A9284 |

Kurallar: uzaklaştıkça renk pusa karışır (`haze:[TOD.haze, 0.3–0.7]`) ve doygunluk düşer; en doygun renkler önde.
Gölgeler altın ışıkta sıcak kahve değil **serin mor-kahve** (S01: odak yüzü #87585A→#996A63, yakın yüz #6E4749→#80544F) — tümleyen renk uyumu verir, uzak lila sırtla bağlanır.
Gece: tek ışık kaynağı ay/ateş; yıldızlar `C.stars` (az, yavaş pırıltı); tema uzay değil.

## 2. Katman reçetesi (5–7 derinlik; S01 şeması)

| p | içerik | not |
|---|---|---|
| 0 | gök degradesi `C.sky` | kamera ne yaparsa yapsın sabit |
| 0.03 | güneş/ay `C.sunDisc` (iki kat: büyük soluk hale r=150 + disk r≈44) | edep anlarında (17.29–21.49, 105.33–110.0) ışık olayı YOK |
| 0.06 | şerit bulutlar `K.skyLayer(ctx, tod, {sky:false, clouds:[...]})` | `sky:false` unutma — yoksa gökyüzünü ezer |
| 0.10 | en uzak sırt (`C.fillProfileGrad` veya `K.ridge`, dibe doğru pusa açılır) + `K.fog` | soluk lila/gri |
| 0.17 | uzak tepe sırası `K.dunes` + `K.fog` | |
| 0.28 | tepe sırası + uzak siluetler (hurma `flat:true`, kervansaray) + `K.fog` | |
| 0.5 | orta tepeler `K.dunes` (ripples, crest tülü) + `K.fog` | paralaksın çoğu buradan |
| 1.0 | ODAK katmanı (figür, olay) | odak y 300–1050, x 50–890 |
| 1.1–1.25 | yakın gölgeli yüz / duvar → **mana bandını taşır** | sakin, orta-koyu |
| 1.4–1.6 | ön zemin (ışıklı, dokulu: `K.rippleField`, taş, ot, akan kum) | y>1345 |
| 2.0 | seyrek iri ot kümeleri / çerçeve öğeleri (köşeler, alt kenar) | salınım; band dışında |

- Her katmandan sonra `K.fog({y: katmanın dibi−20, h: 90–140, col: TOD.haze, a: 0.8, t, speed: 4–16, dir: -1})` → bir sonraki katman bandın altını örter, siluetler sisten yükselir. Uzak sis yavaş (4–6 px/sn), yakın hızlı (12–16).
- `K.dunes` için `base`, önündeki katmanın örttüğü yerde olsun (gölge yüzü tabandan `bottom`'a dek iner). Tek tepe için `w` ≥ 1,8·h; dar-uzun öğe sivri dağ olur.
- Kum tepesi gölgesi ışığın ters yanında, sırt çizgisi tepeden ışık tarafına kıvrılarak iner (hilal). `rs` 0.35–0.6.
- Odak katmanında "barkan": tepe çizgisi yolcunun önünde, ışıklı rüzgâr yamacı sırtın üstünde genişleyen kama → bakışı figüre götüren çapraz çizgi (S01 `crest/silh`).

## 3. Mana bandını sakin tutma (y 1075–1345)

- Bandı **tek bir gölgeli yüz / koyu duvar / gece kumu** doldursun; ton farkı küçük (ΔL ≲ %8), açık/koyu sınırı bandın dışında kalsın. Bant içi hareket yalnız düşük kontrastlı (`rippleField` a≈0.3, koyu renk).
- Bandın içine bitki, kuş, parlak çizgi, sis şeridi, ufuk çizgisi koyma; ön zemin otlarının uçları y>1380'de kalsın.
- **Kamera bandı kaydırır**: yakınlaşma, merkezin (y=960) altındaki her şeyi aşağı iter; aşağı inen kamera (crane) yakın katmanları yukarı iter (p ile orantılı). Sınırları her 0,25 sn'de sayısal denetle:

```js
// node bandcheck.js — sahneden camAt ve sınır fonksiyonlarını dışa ver (S01: module.exports._geo)
const S = require('./scenes/SXX.js'); const { n1, fg, P } = S._geo;   // n1: bandın üstündeki koyu yüzün tepe çizgisi, fg: ön zemin tepesi
const scr = (cam, y, p) => 960 + (y - (960 + (cam.y - 960) * p)) * (1 + (cam.z - 1) * p);
const wx = (cam, sx, p) => (540 + (cam.x - 540) * p) + (sx - 540) / (1 + (cam.z - 1) * p);
for (let t = 0; t <= DUR; t += 0.25) { const c = S.camAt(t); let a = -1e9, b = 1e9;
  for (let sx = 0; sx <= 1080; sx += 20) { a = Math.max(a, scr(c, n1(wx(c, sx, P.n1)), P.n1)); b = Math.min(b, scr(c, fg(wx(c, sx, P.fg)), P.fg)); }
  console.log(t, a <= 1075 && b >= 1345 ? 'ok' : 'BANT İHLALİ', a | 0, b | 0); }
```
- Kamera itişinin sonunda koyu yüz büyür; figürü sonda ekranda biraz yukarıda (y≈660) tutmak için kamerayı **aşağı** indir (göğe asla değil) — koyu alan bant boyunda kalır.

## 4. Yerel canlılık (%4–10) — ölçünün gördüğü ve tutturma yolu

Ölçü 360×640 griye indirip 5×5 bulanıklaştırır, kamera (tek benzerlik dönüşümü, RANSAC) düzeltmesinden sonra **14 gri düzeyinden fazla** değişen pikselleri sayar. Yani yalnız **kontrastlı ve ≥3 px (1080'de ≥9 px) yer değiştiren kenarlar** sayılır; ince çizgi, sis, yavaş kayan doku neredeyse hiç sayılmaz. Uyum kilidi en çok köşe özniteliği olan katmana oturur; öbür katmanların kenarları sayılır.

S01'de %0,3'ten %4,8'e çıkaran sıra (her biri ölçüldü):
1. **Sürekli yanal kayma** (kamera 66–80 px/sn ≈ %6–7 gen/sn, yolcu yönünde) + hafif itme (z +%4,5/sn) → çapraz kum tepesi kenarlarında paralaks: %0,3 → %2,1.
2. **Hafif aşağı inen kamera** (10 px/sn; yukarı ASLA) → uzun yatay sırt çizgileri dikey paralaks kazanır: +%0,8 (bandı yeniden denetle!).
3. Ön zeminde **kontrastlı organik dalgacık alanı** (`K.rippleField` col #A9663F a 0.72, colLit #FBD3A2 aLit 0.7, thick 7) — uzak katmana kilitlenen karelerde alt bölge %2–3 verir.
4. **İçsel (kameradan bağımsız) hareket**: ön zeminde akan kum iplikleri (`K.sandVeil` n 40, a 0.6, thK 1.6), orta tepelerden savrulan tül (`crest:{a:.5,len:120,n:5}`), p=2 seyrek iri ot kümeleri (`K.grass` s 2.2–3.5, n 10–18, sway 1.5; tabanı y≈1960–1990 — yakınlaşmada aşağı kaçar).
- Kamera durmasın: ilk kareden son kareye bir hareket hep sürsün (yolculuk bitince yavaş itme/kayma devam).
- Teşhis: `tools/preview.sh SXX` sonra kareleri bölgelere ayırıp (üst / bant / alt) hangi bölgenin katkı verdiğine bak; bant katkısı ~0 olmalı.
- Yaklaşık katkı: alt bölgede sallanan iri ot + akan kum + kontrastlı dalgacık %1,5–3; orta tepelerdeki çapraz kenarlar yanal kaymayla %2–3.

## 5. Figür (`figure.js`) — ölçek ve kullanım

- Ölçek (`s`): uzak geniş plan 0.35–0.5 · S01 orta plan 0.62 (≈120 px boy) · yakın plan 1.0–1.4 (itişte 1,5 kata çıkabilir; vektör, keskin kalır). Aynı sahnede iki figür aynı `s`.
- Yürüyüş (kaymasız): `walk: F.walkPhase(alınanYol, s)`; hız ≈ 45–55 px/sn (s=0.62) sakin yürüyüş. `staff:true` asa yere uzak ayakla basar.
- Işık: `light:+1` ışık dünyada sağdan, `-1` soldan; `dir` ±1 bakış. Pus: `haze:[TOD.haze, 0.05–0.4]` (uzak figür daha çok).
- Pozlar (hepsi her iki yön ve ışıkta test edildi, `kontrol/temel/figur_*.png`):
  - Ayakta / yürüme / asalı: `F.standing(ctx,{x,y,s,dir,light,walk,staff})`
  - Eğilme / baş eğme: `bow: 0.08–0.25`, `headTilt: 0.2–0.3`
  - Bağdaş: `F.seated(ctx,{...})` (eller dizde); avuç açıp kaldırma `Object.assign(o, F.POSE.palmsUp(k))` k 0→1
  - Çay bardağı: `Object.assign(o, F.POSE.holdCup(k), {hold: F.cup({steam: t})})`
  - Çiçek: `armF: F.ik(5,-142,30,-100,F.UA,F.FA+F.HO,1), handF:'fist', hold: F.flower({open, wilt})`
  - Avuçta kum: `F.POSE.sandHand(oturan)`, `hold: F.sandHandful({t, pour})`
  - Tohum serpme: `const p = F.sowPose(u); F.standing(ctx, {...o, ...p, pouch:true, out})` → `p.release>0` iken tohumları `out.handF`'ten saç.
  - Musafaha: `const A={x,y,s,dir:1}, B={x:x+~100*s,y,s,dir:-1,pal:F.PAL2}; F.handshake(A,B,k); A.headTilt=B.headTilt=0.2; F.standing(ctx,A); F.standing(ctx,B);` (k=1'de eller aynı noktada)
  - Göğüste sıcak ışık: `heart: 0..1` (nabız için `0.75+0.25*sin`), yalnız insanın hali; yukarıdan ışık, hale yok.
  - Herhangi bir ele hedef: `reachF:{x,y}` (dünya noktası, IK). Konumlar: `out:{}` → `out.handF/handB/head/heart/footF/footB`.
  - Nefes: `breathe: t` (oturan/duran figürde döngü).

## 6. kit.js kısa örnekler

```js
const K = require('../kit'), C = require('../core'), F = require('../figure');
cam.layer(ctx, 0.28, () => {
  K.dunes(ctx, { base: 806, items: [{x: 520, w: 260, h: 108, a: 1.7, rs: .45}], lit: '#EFCDA5', shade: '#DDAF90', light: 1, bottom: 1500, t: lt, crest: {a: .4, len: 90}, wind: -1 });
  K.palm(ctx, { x: 940, y: 742, s: .22, h: 250, t: lt, flat: true, col: '#D9BDA4', seed: 2 });   // uzak siluet
  K.fog(ctx, { y: 752, h: 104, col: K.TOD.golden.haze, a: .86, t: lt, speed: 8, dir: -1 });
});
K.palm(ctx, { x, y, s: 1.2, h: 280, t: lt, light: 1, dates: true });            // yakın hurma (salınır)
K.tulip(ctx, { x, y, s: 2, t: lt, open: C.ss(C.prog(t, 45.0, .8)), wilt: C.ss(C.prog(t, 53.8, 1)), light: 1 });
K.tree(ctx, { x, y, s: 1, grow: C.easeOut(C.prog(t, 99.4, .9)), fruits: [C.prog(t,100.6,.17), C.prog(t,101.0,.17), C.prog(t,101.4,.17)], t: lt, light: 1 });
K.fire(ctx, { x, y, s: 1.2, t: lt, k: 1 });            // k=.25 sönük kor
K.pool(ctx, { x, y, w: 180, h: 50, t: lt, rings: [{ t0: 59.15 - T0, x, y }], reflect: (c) => { /* ters çizim */ } });
K.archWindow(ctx, { x: 540, y: 1060, w: 420, h: 760, light: 1 });   // ekranı kaplayan duvar + sivri kemer pencere
K.wall(ctx, { x, y, w: 380, h: 130, light: 1, crack: c, broken: b });
K.caravanserai(ctx, { x, y, s: 1.4, light: 1 });       // sade kubbe; alem/hilal yok
K.butterfly(ctx, { x, y, s: 1.6, t: lt, rest: 0 }); K.firefly(ctx, { x, y, t: lt, k }); K.flock(ctx, { x, y, n: 2, s: 12, t: lt });
```
Hepsi `light` (±1) ve `haze:[renk,k]` alır; ışıklı yarı/gölgeli yarı keskin ayrım öğenin içinde hazır.

## 7. Kaçınılacak hatalar (S01'de yapıldı, düzeltildi)

- `K.skyLayer` bulut için çağrılırken `sky:false` vermemek → gökyüzü ve güneş ezilir.
- `K.dunes` tabanının görünmesi → yatay kesik çizgi. Tabanı önündeki katmanın arkasına koy.
- Dar ve yüksek kum tepesi öğeleri → sivri dağ/diken. Ön zemin için geniş, alçak tümsek.
- Gölge yüzünde koyu dikey "akma izi"/dil → damlayan boya ya da kazık gibi görünür. Gölge yüzüne yalnız düşük kontrastlı `rippleField` + çok hafif ikinci biçim.
- Kalın yarı saydam dikdörtgen kum şeritleri → kod hatası gibi durur. `K.sandVeil` (ince, uçları incelen, dalgalı iplikler) kullan.
- Bandı iki farklı yüz arasındaki sınırın, sis şeridinin ya da ön zemin otlarının kesmesi.
- Ön planda tek düz turuncu kütle; düz tek renk büyük alan. Her büyük alanda biçim (ikinci ton, dalgacık, yansıma degradesi) olsun.
- Kuşun güneş diskinin önünden geçmesi (göze güneşi işaret eder) — kuş yolunu güneşin üstünden/uzağından geçir.
- Figür: uzak kolu eteğin önüne çizmek (çift el), bacağın etekten taşması, asanın yüzün önünden geçmesi — `figure.js`'de çözüldü; kendi poz açılarını verirken uç karelere tek tek bak (dirsek ters bükülmesin: `F.ik` kullan).
- Kamera: göğe doğru kalkma/dönme yok; hız 1,5–10 %gen/sn; olay ve kesme mana pencerelerine düşmesin (`node tools/lint.js`).
- Edep: Allah'ı ima eden ışık, hale, yukarıdan inen huzme, göğe dönen kamera, simge yok; kubbede hilal/alem ışıltısı yok; mistik öğe yok.

## 8. ZEMİN (2. tur, geçerli kural)
Alt yarının kompozisyonu artık `TUR2.md`'dedir; §3'teki "tam genişlikte tek tonlu bant" kuralı KALKTI: sakinlik yalnız yazının kendi kutusunda aranır (`node tools/bant.js SXX`),
koyu alan yatay bir şerit değil, kavisli sırtlı bir kumul yüzüdür ve altını çapraz ön yamaçlar (`Z.hump` + `Z.near`) örter. Örnek: `scenes/S01.js`.
