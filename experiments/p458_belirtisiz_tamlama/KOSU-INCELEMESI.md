# P458 · Belirtisiz ad tamlaması koşusunun incelemesi

**15 ana konumda üç öneri, 12 erteleme var.** Üç “performans verilerini” önerisinde iki sözcüğün kaynak anahtarları birlikte bulundu. Üçünde de sağ tarafta üçer sayı yolu kaldı. Tek bir çözümleme çiftine inen konum yok.

[Koşu sonucu](SONUC.md) · 17 konum (yerel kayıt) · İzler (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Ana karşılaştırma

Dokuz cümledeki 15 ana konumda sağdaki sözcüğün kaynak çözümlemesi, soldaki yalın adın kaynakla uyumu ve iki tarafta kalan aday sayısı ayrı denetlendi. Çift uyumu iki anahtarı aynı öneride arar. Tek çiftte iki tarafta da birer yol kalır.

| Koşul | Öneri | Sağ baş uyumu | Çift uyumu | Tek çift | Sol tür farkı | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| Biçim | 15 | 15 | 3 | 0 | 12 | 0 |
| Öbek sınırı | 15 | 15 | 3 | 0 | 12 | 0 |
| Ortak kural | 3 | 3 | 3 | 0 | 0 | 12 |
| Ayrı tekrar varsayımı | 12 | 12 | 3 | 0 | 9 | 3 |

**“Performans verilerini” için P457’deki tek dayanağa bağımlılık kalktı.** 2.1.5620/16, 2.1.5623/5 ve 2.1.5644/4 konumlarının her biri diğer ikisinden destek aldı. Üçü de belirtme hâlinde. Ayrılmış “performans verilerinin” kaydı tanık olarak kullanılmadı. Aynı sözcük çiftinin üç cümlede tekrarlanması tamlama önerisini destekledi. Bu kayıtlar sahibin sayısını bağımsız biçimde belirlemiyor.

### 12 erteleme

| Öbek | Erteleme | Ayrı varsayımın eklediği öneri | Ek çift uyumu |
|---|---:|---:|---:|
| günlük + dosya | 10 | 9 | 0 |
| günlük + veri | 1 | 0 | 0 |
| geçmiş + veri | 1 | 0 | 0 |

On iki konumun hepsinde soldaki sözcük hem ad hem sıfat adayı taşıyor. Kaynak anahtarı sıfat seçenekleri içinde. Sağ başın başka bir cümlede farklı hâlde ve bütün yollarında iyelikli görünmesi dokuz ek ad önerisi üretti. **Dokuzunda da soldaki ad seçimi kaynakla ayrıştı.** Sağ başın iyeliğini sol sözcüğün ad olduğuna tek başına kanıt saymamak gerekiyor. Bu varsayım ayrı tutuldu.

“Günlük dosyasında” (2.1.5663/3) için aynı cümledeki “günlük dosyasının” bağımsız bir tekrar sayılmadı. Kalan iki konum “geçmiş verilerini” ve “günlük verilerini”. Bunlarda da uygun dış tanık bulunmadı.

## Öbek sınırı ve koruma

- **“Günlük verileri kaynağına”** (2.1.379/5) için “kaynağına” (2.1.379/6) üst baş olarak bulundu. “Verileri” üzerinde ortak K03.3 önerisi yapılmadı. İç sözcüğün hâl belirsizliği sürüyor.
- **“Performans verilerinin görsel bir temsilini”** (2.1.5662/6) için iç baş “verilerinin”, dış baş “temsilini” (2.1.5662/9) olarak ayrıldı. “Görsel bir” iki baş arasında kaldı. İçte üç yol korundu.

İki kapsam da önceden yazılan ajan taslağına uydu. İki dış başın kaynak anahtarı da bulundu. Kontrollerin hiçbiri diğer kararlarda tanık olarak kullanılmadı. “Tarihin verilerini” açık ilgi kontrolünde K03.3 önerisi yok.

[P457’deki](../p457_ad_sahip_sayisi/KOSU-INCELEMESI.md) altı konumun tamamında üç sayı yolu öbek sınırı aşamasında korundu. Üçü ortak koşulda önerildi, üçü sol tür belirsizliğinde ertelendi. 1.220 sözcüğün fiziksel adayları korundu. Önceki 51 ayrı adreste beklenmeyen öneri yok.

## Ana sayım dışındaki 22 öneri

Koşuda puanlanmayan öneriler sonradan P435 kaynak kayıtlarıyla karşılaştırıldı. Sol ad yolu 22/22, iki kaynak anahtarı birlikte 19/22, tek çift 18/22 konumda bulundu. Aynı içerik ve başlangıçla yinelenen iki “Grup İlkesi” kaydı bir sayıldığında 21 konumda 18 çift, 17 tek çift kalıyor.

| Öbek | Öneri | Çift uyumu | Tek çift |
|---|---:|---:|---:|
| Grup İlkesi | 10 | 10 | 10 |
| veri + kaynak | 4 | 4 | 4 |
| olay + günlük | 4 | 3 | 2 |
| sistem + günlük | 2 | 0 | 0 |
| elektrik kesintisi | 2 | 2 | 2 |

“Olay günlüğündeki” (2.1.2925/7) ve iki “sistem günlüğünü” (2.1.2928/15, 2.1.5523/4) kaydında fark sağdaki “günlük” tabanında. [P316](../p316_gunluk_archive/SONUC.md) sıfattan adlaşan kaynak yolunu korumuştu. [P349](../p349_yonetici_gunluk_archive/SONUC.md) teknik ad tabanını önerdi. P458’in üç öneri kümesi de P349 yolunu içeriyor. “Günlüğündeki” için -ki sonrasında sıfat ve zamir hâlâ yarışıyor. Kaynak etiketleri değiştirilmedi.

## Dal durumu ve P459 önerisi

[P438 ölçütleriyle](../p438_dal_denetimi_archive/YONTEM.md) K03.3 kısmi kanıt aldı. **62 dalın 23’ü kısmen çözülmüş, 39’u doğrudan sınama bekliyor.** Kalanların 12’sinde yalnız sözdizimi, 19’unda sözdizimiyle birlikte anlam veya gönderge, sekizinde yalnız anlam veya gönderge gerekiyor. Tam doğrulanmış dal sayısı sıfır.

P458 izlerinde sol tür rekabeti yüzünden ertelenen 25 konumun 19’unda ad ile sıfat birlikte mümkün. Diğer altısında sıfat adayı yok. **P459’da K01.1 ile K03.3’ü bu 19 konumda karşılaştıralım.** P458’in 12 ana ertelemesine üç “güvenlik + günlük”, “eski sürümlerinde”, “son sürümünde”, “bir yıllık geçmişini” ve “tek başına” ekleniyor. Sol kaynak anahtarı 15’inde sıfat, dördünde ad. “Tek başına” kalıp kullanımını ve “bir yıllık” ölçü öbeğini ayrıca izle. İki “güvenlik günlüğünü” örneğinde sağdaki kök farkını sol tür kararından ayır. Üç “performans verilerini” bağlantısını ve iki dış baş kontrolünü koru.

[Koşu makbuzu](runs/20261220T111240358710Z/receipt.json), 1.192 kaynak, 15 paket dosyası, altı çıktı ve 46 birim sınaması doğrulandı. Bu inceleme aynı TRAIN belgesindeki geliştirme kayıtlarına dayanıyor. Bağımsız insan değerlendirmesi yapılmadı. P458 tekrarlanmadı, P459 başlatılmadı. P21 ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST yok.
