# SERSERİ - Boğaz haritası (Ortaköy -> Sarıyer)

SERSERİ oyununa V0.3'ten devam. Önce NEXT_SESSION.md, TODO.md, BUGS.md oku.
Projenin node_modules hariç yedeğini al. Sonra oyun tamamlanana kadar onay beklemeden devam et.

## Hazır veri (yeniden indirmen gerekmez)
- `bogaz.json`: metre cinsinden, x=doğu, z=güney, (0,0)=Ortaköy
  - `rotaGidis`, `rotaDonus`: sahil yolu, her yön yaklaşık 19,3 km, kesintisiz
  - `binalar` (9175): `p` taban çizgisi, `tip`, `kat`, `h`
  - `yollar` (3851): `tip`, `ad`, `serit`, `gen`, `tekYon` (1/0/-1), `kopru`, `tunel`, `katman`
  - `alanlar` (park, orman, su...), `kiyi` (kara solda, deniz sağda), `agaclar`
- `yukseklik.bin`: Int16LE desimetre, satır=z; boyutlar bogaz.json > yukseklik
- `onizleme.png`: kırmızı gidiş, turuncu dönüş
- `indir.py`, `donustur.py`: veriyi yeniden üretir (Python + numpy + pillow)

## Verinin bilinen eksikleri
- Yalnızca 86 binada kat, 23 binada yükseklik var. Gerisini tip, taban alanı ve semte göre üret.
- Bina verisi Ortaköy, Arnavutköy, Bebek-Rumelihisarı ve İstinye'de sık, kuzeyde seyrek. Rotaya 200 m
  içindeki bina sayısı 2138. Yol kenarındaki boşlukları kodla doldur; bunlar gerçek bina değildir.
- Yükseklik verisi kaba: rotanın 893 noktasının 122'si 0,5 m veya altında, en düşüğü -2,8 m.
  Yolu denizin üstünde tut (en az ~1,5 m), yol boyunca yumuşat, araziyi yola oturt.
- Harita kenarındaki yollar kesik biter; oyuncuya doğal bir sınır koy.
- Karşı yakanın yalnızca bir kısmı var; uzak siluet olarak tamamla.
- "Hayda rAliyev Caddesi" kaynakta yazım hatası, "Haydar Aliyev Caddesi" göster.

## Sıra
1. İlk bölüm: Ortaköy -> Arnavutköy (rotanın ilk 3 km'si). Yol, kıyı, deniz, arazi, araba sürülebilir olsun.
2. Binaları kodla üret: sahilde ahşap yalı ve köşk, arkada yamaca dizilmiş apartmanlar; pencere, balkon,
   cam balkon, klima, kiremit çatı.
3. Shader ile asfalt, sıva, ahşap, cam; Boğaz suyu, köprü, sahil korkuluğu, tekneler, çınar ve erguvan.
4. Işık: gün batımı, yumuşak gölge, ortam gölgesi, sis, hafif hareket bulanıklığı, gece köprü ışıkları.
5. Trafik, yaya ve polisi yeni yollara bağla. Eski haritayı yenisi oturana kadar silme.
6. Bölüm bölüm Sarıyer'e uzat. 19 km'yi parça parça yükle/boşalt, uzakta basit model kullan.
7. Kaput/bagaj tuşları, diğer özgün arabalar, arabadan inen polis, ragdoll, ses.

## Çalışma şekli
Her değişiklikte oyunu aç, sokak seviyesinden ekran görüntüsü al, gerçek Boğaz hattıyla karşılaştır,
en sahte duran 3 şeyi düzelt, tekrarla. GTX 1060'ta 60 FPS'i ölç ve koru.

## Kurallar
Ücretli araç, gerçek marka/logo, lisansı belirsiz model, müzik ve kanlı şiddet yok.
Testleri gerçekten çalıştır, sonuçları olduğu gibi yaz.
Oyunda görünsün: "Harita verisi © OpenStreetMap katkıcıları (ODbL). Yükseklik verisi: AWS Terrain Tiles
(Mapzen; EU-DEM, SRTM ve diğerleri)". bogaz.json ODbL kapsamındadır; paylaşılırsa aynı lisansla paylaşılmalı.
