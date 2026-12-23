# SERSERİ Boğaz sahnesi (Ortaköy - Sarıyer, 19,3 km)

Önce `npm install` ve `node derle.mjs` çalıştır; oluşan `index.html` çift tıklayınca açılır.
W A S D veya oklar sür, Boşluk el freni, C kamera, T saat, R ıslak yol, O kendi gitsin, N sonraki semt, Q görüntü kalitesi, Geri tuşu yola al.

## Ana oyuna (V0.3) ekleme
- `src/dunya.js` harita, bina, yol, ağaç, köprü, tekne. `new Dunya(veri, sahne)`, sonra araziKur, yolKur, binaKur, kiyiKur, agacKur, lambaKur, kopruKur, tekneKur (bu sırayla).
- `dunya.y(x,z)` zemin yüksekliği; yol yüzeyi bunun yaklaşık 0,2 m üstünde. `dunya.katiHash` bina duvarları (8 m hücre, [ax,az,bx,bz]). `dunya.gidis` / `donus` trafik rotaları.
- Her karede `guncel(x,z)`; araba 14 m ilerleyince `agacGuncel(x,z)`.
- `src/araba.js` ve `main.js` içindeki fizik geçicidir. Ana oyundaki Kırlangıç modeli, fizik, polis, yaya ve konuşma sistemi kalmalı, buraya bağlanmalı.
- Eksen: x doğu, z güney, metre. Saat ve ıslaklık: `src/ortak.js` içindeki U.
- three 0.180.0'a sabit; daha yeni sürümde GTAOPass yok.

## Derleme ve sınama
`npm install`, `node derle.mjs`. `hazirla.py` haritayı yeniden üretir (bogaz-harita verisi, numpy, scipy, pillow). `sinama.mjs`, `cek.mjs` ve `mobil.mjs` Playwright ister.

## Bilinen eksikler
- 3312 bina haritada yoktur, boşluk doldurmak için üretildi. Kat sayılarının çoğu tahmindir.
- Yaya, polis ve V0.3 oynanışı bu sahnede yok. Üst geçitler zemine yatırıldı, tüneller kapalı.
- Kıyıda yolun denize çok yaklaştığı yerlerde beton dolgu çıkıntıları görünür.
- GTX 1060'ta FPS ölçülmedi.

Harita verisi (c) OpenStreetMap katkıcıları (ODbL). Yükseklik: AWS Terrain Tiles (Mapzen; EU-DEM, SRTM ve diğerleri). three.js MIT.
