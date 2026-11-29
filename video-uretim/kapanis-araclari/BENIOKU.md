# Kapanış istemleri araçları

- `plan12.py yeni30.json plan50.json`: 50 senaryoya öndeki ders kitabını (kullanıcının dağılımı), dizilişi, yeri, kamera
  açısını ve sıradaki kitapları atar (ilk 20 mekân `senaryolar10.py`'den, 30'u `yeni30.json`'dan).
- `sahneler50.json`: plana göre yazılıp denetlenmiş "Scene:" paragrafları.
- `senaryolar12.py plan50.json sahneler50.json ../kapanis-senaryolari.md kapanis-istemleri.html`: depodaki istem
  dosyasını ve yayımlanan sayfayı (https://claude.ai/artifact/3PWa3z22ySW8pxFF1U9frk) üretir; sabit kurallar bu dosyadadır.
- Sayfadaki "Kullandım" işaretleri sayfanın veritabanında `kullanilan` koleksiyonunda tutulur (belge kimliği `p01`…`p50`).
