# P409 · Kaynaklar ve doğrulama

[Sonuç](SONUC.md) · [Cümleler](SENTEZ.md) · Sayımlar (yerel kayıt) · [Makbuz](receipt.json)

## Konumlar ve bağlam

P408’in devam listesi (yerel kayıt) ile P309’un kararları (yerel kayıt) aynı on adresi veriyor. [P408’deki üç emir](../p408_acin_desen_kontrolu_archive/SONUC.md) ile nesnelerinin sınırları öbek kayıtlarında (yerel kayıt) ve karşılaştırmada (yerel kayıt) eşleştirildi. İnceleme (yerel kayıt) ve sentez (yerel kayıt) önceki kararları koruyor.

P8 trmor2018.train ve P15 repaired-train.jsonl.gz içindeki 2.1 belgesinden on cümlenin tamamı kaynak dosyasına (yerel kayıt) alındı. P408’den gelen 67 adres bu 127 sözcük ve noktalama konumunun içinde. Beş ayrı karşılaştırma cümlesindeki 67 konum ek bağlamda (yerel kayıt). Kaynak izleri (yerel kayıt) satırları, yazımları ve konumları eşliyor. 194 adresin 152’si önceki arşivde vardı. 42 yeni bağlam adresiyle [Desen kayıtları](DESENLER.md) 81.440 arama kaydı ve 1.259 kart içeriyor. Arşive eklenen adres sayısı ile belgedeki 42 Düzenleyicisi konumu (yerel kayıt) farklı sayımlardır.

P309 kontrol listesindeki (yerel kayıt) ikinci kesmesiz örneğin adresi 2.1.6287/4. Bu sözcük “için”. P8’in 207457. satırı ve P15’in 13481. kaydı “düzenleyicisini” için 2.1.6287/2 adresini doğruluyor. Karşılaştırma notu (yerel kayıt) eski ve doğrulanan adresi birlikte saklıyor. Önceki dosyalar korundu.

## P21 kayıtları

Önbellek (yerel kayıt), aday kayıtları (yerel kayıt), yol kanıtları (yerel kayıt) ve sözlük parçaları (yerel kayıt) P309’un P11 ve P21 kaynaklarıyla eşleştirildi. P309’da incelenen 29 yazım için P21 fark dosyasında yol değişikliği yok. [Kesme kuralı](../early/P021/surface_candidates_p21.py) 117 ve 125. satırlarda özel ad kökünü ve eklerin kesme sınırını denetliyor. 25. satır kesme öncesindeki ekleri NUMBER_ ve POSS_ aileleriyle sınırlıyor. Fiilden türeyen V_AGENT bu listenin dışında. 345.127 kimlikli sözlükte doğrudan “Düzenleyici” veya “Düzenleyicisi” kökü bulunmadı.

| Konum | Kanıt |
|---|---|
| 2.1.2102/3 | düzenle/VERB + V_AGENT + POSS_3_SING için 203180, 224312, 224066. On aday arasında eğitimde işaretlenen dizin 293166. |
| 2.1.651/2 ve 2.1.6287/2 | Kesmesiz “düzenleyicisini” için 203182, 224312, 224066, 223472. Son ek CASE_ACC. |
| 2.1.628/2 | “Sihirbazı’nı” için özel ad kökü, iyelik, kesme ve belirtme yolu var. |
| 2.1.5323/1 | “Okuyucusu’nun” için aday okuyucu kökünden başlıyor. Kaynakta görülen oku- kökü eksik (ROOT_GAP). |

Karşılaştırma izlerinde (yerel kayıt) 32 ek konum ve beş kontrol bulunuyor. 42 konum 34 ayrı metne, on hedef çıkarıldıktan sonra kalan 32 konum 25 ayrı metne ait. Eğitim kayıtlarında (yerel kayıt) on adres de iç eğitim tarafında. Geçmiş (yerel kayıt) ve boş seçim dosyası (yerel kayıt) kayıtlı değerlendirme seçimi bulunmadığını gösteriyor. Eğitim işareti model tahmini olarak sayılmadı.

## Devam

P310’un üç adresi (yerel kayıt) P410 listesinde (yerel kayıt) bulunuyor. İki adres mevcut on hedefle ortak. 2.1.10/3 için seçili etiket boş ve dört kaynak adayı korunuyor. Açık işler (yerel kayıt) değişmedi. Bu arşiv, geliştirme amacıyla mevcut TRAIN kayıtlarını inceleyen ajan taslağıdır. Deney başlatılmadı. CALIB, DEV ve kapalı TEST kullanılmadı.
