# P567 · 10 yanlış kabul engellendi, 9 doğru kabul kaybedildi

[Koşu raporu](SONUC.md) · 19 değişiklik (yerel kayıt) · 9 kayıp (yerel kayıt) · 51 doğru alternatif (yerel kayıt) · 27 inceleme konumu (yerel kayıt) · [Sayımlar](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**P566’yı karşılaştırma noktası olarak koruyalım.** P567, 398 yanlış kabulün 10’unu BPE’ye çevirdi. 388 yanlış kabul kaldı. Dokuz doğru kabul de BPE’ye döndü. Yeni yanlış kabul yok. 28.450 konumun 28.431’inde kararlar ve fiziksel kimlikler aynı kaldı.

## 398 eski yanlış kabul

| Grup | Konum | BPE’ye dönen yanlış | Doğru alternatif | İkisi birden | Kalan yanlış |
|---|---:|---:|---:|---:|---:|
| Doğru aday eksik | 99 | 1 | 0 | 0 | 98 |
| Kök | 76 | 4 | 6 | 4 | 72 |
| Kök türü | 120 | 4 | 22 | 4 | 116 |
| Ek zinciri veya son tür | 103 | 1 | 23 | 1 | 102 |
| Toplam | 398 | 10 | 51 | 9 | 388 |

Kaynak yolun bulunduğu 299 konumdan 51’inde doğru alternatif doğrulandı (%17,06). Dokuzunda eski kabul BPE’ye döndü, 42’sinde eski yanlış çıktı sürdü. “Ödemesiyle” için doğru aday yokken yanlış kabul engellendi. Böylece iki bulgu birlikte 52 ayrı konumu kapsıyor. Çıktıda yeni doğru kabul yok.

398 konumda önerilen 54 alternatifin 51’i doğrulandı. “Notları” ve “yok” uyuşmadı. Bir “o” önerisi kaynak anahtarıyla eşleşti ancak tekil bir fiziksel kimlik dizisi doğrulanamadığından başarıya yazılmadı. Tüm 28.450 konumda toplam 444 alternatif var. Bunların topluca kabulü 374 mevcut doğruyu yanlışla değiştirirdi. Önceden yanlış olduğu bilinen 398 konumdan hesaplanan öneri isabeti, genel bir kabul ölçütü olarak kullanılamaz.

## 19 kararın etkisi

| Gerekçe | Yanlış engellendi | Doğru kaybedildi |
|---|---:|---:|
| İlgi eki, yön ve bağımsız ad | 1 | 0 |
| Eş birimli iki sayı arasında “ile” | 2 | 0 |
| Koşuldan sonra “verme” | 1 | 0 |
| “Yer alan” ve “ele alan” | 4 | 1 |
| Çekimli fiil önündeki ikilemeler | 2 | 8 |

Kayıpların tamamı DEV’de. “Açık açık”, “kolay kolay”, “sık sık” ve “tek tek” ifadelerinin iki parçası da BPE’ye gitti. Diğer kayıp “listenin ilk sırasında yer alan İsveç’e” içindeki “alan”. DEV kaynağı bu konumda “alan” adını bekliyor. Dört web örneğinde “al-” fiilinin sıfat-fiil yolu kaynakla uyuşuyor. “Sık sık” için de DEV’de sıfat, webde zarf okumaları görülüyor. Bağlamdaki görevle kaynak etiketleme tercihleri ayrı incelenmeli. Kaynaklar değiştirilmedi.

DEV’de 2 yanlışın yanında 9 doğru da BPE’ye döndü. Webde 8 yanlış kabul engellendi ve tam yol düzeyinde doğru kaybı olmadı. “Cevap verme” örneğinde önceki tam yol yanlışken kök doğruydu. Web kök düzeyinde bir doğru kaybedildi. Bu ölçümler örtüşür.

## Korumalar

- 22.021 doğru kabulün 22.012’si aynı kimliklerle korundu. Yanlış kabul sayısı 398’den 388’e inerken BPE sayısı 4.624’ten 4.643’e çıktı.
- 17 eski engellemenin, 46 kazanımın ve geri alınan 42 doğrunun tamamı korundu. P185’e göre net 37 ek doğru ve 27 az yanlış kabul var.
- 515 panel konumunun tamamı P566 ile aynı kaldı. P545 ve P563 kayıtlarında 489/489 tarihsel öneri doğrulandı. Bunların 484’ü aynı kimliklerle doğru kabul, beşi BPE. Diğer 26 yanlışın ikisinde “o” ve “ister” için doğru alternatif bulundu ancak çıktıya aktarılmadı.

## Sonraki inceleme

P568 için 19 değişikliği ve aynı ikileme deseninden değişmeden kalan sekiz karşılaştırma konumunu tek tabloda topladım. 27 konum 18 cümleye yayılıyor. İlk hedef dokuz doğruyu geri alırken on yeni engellemeyi korumak. Etiketleme farkları sürerse sırf sonuçları düzeltmek için veri kümesi adı veya adres bilgisiyle karar verilmemeli.

Bu ajan incelemesi 20261223T224504190559Z koşusunun kayıtlarına dayanıyor. 925 kaynak, 13 paket dosyası, 22 çıktı ve 55 kayıtlı ön sınama doğrulandı. DEV ile P225 geliştirme verileridir. Deney yeniden çalıştırılmadı. Eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST erişimi yok.
