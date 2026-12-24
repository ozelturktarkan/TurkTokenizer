# P558 · A1, A3 ve A2 için genel hazırlık

İlk koşu 27.512 cümleyi bitirdi ve dokuz dosya yazdı. Özetleme aşamasında eksik prev içe aktarımı yüzünden durdu. İçe aktarım düzeltildi. Bu hazırlık ilk dosyaların özetlerini doğrular, raporu yeni bir klasörde tamamlar ve dizinleri geri okuyarak denetler. İlk koşunun kayıtları ile eski hazırlık ilk_hazirlik altında veya özgün koşu klasöründe korunur. Yeniden TRAIN taraması yapılmaz.

[BASLAT.cmd](BASLAT.cmd) · [Plan](plan.json) · [Durum](status.json) · [P557 incelemesi](../p557_eylem_adi_ve_yuklem/KOSU-INCELEMESI.md)

Başlatıcıyı kullanıcı çalıştırır. Yerel CPU üzerinde kayıtları okur, eğitim dizinlerini hazırlar, geri okuyup denetler ve SONUC.md yayımlar. Günlük runs altında run.log dosyasındadır. Aynı hazırlığın tamamlanmış koşusu yeniden taranmaz. Bu pakette öğrenme, A2 uyarlaması, eşik arama, yeni tahmin, TEST veya üretime aktarma adımı yok.

## Amaç ve veri kapsamı

| Bileşen | Mevcut referans | Bu pakette yapılan |
|---|---|---|
| A1 | Donmuş P21 | Kilit ve 345.127 kimlik, TRAIN kapsamı, erişilemeyen kaynakların nedenleri |
| A3 | P543 A iç seçicisi | Kayıtlı matris ve hedef sırası, doğal ve yardımcı dizinler, A ve B’nin eski kararları |
| A2 | P185 kendi A3’üne bağlı | Yeni A3 için ayrı uyarlama, eşik ve iç değerlendirme ön havuzları |
| Uçtan uca | P185 | Bileşen kimlikleri ile önceki DEV ve web regresyonları |
| BPE | Kararlı geri dönüş | Kabul riskiyle birlikte ileride ölçülecek. P200 bit/bayt karşılaştırması ayrı tutulur |

A1’de 295.907 konum P542’nin ortak ölçüm alanıdır. P435 kayıtlarındaki daha geniş sayımla karıştırma. A3’ün tarihsel 210.096 matris örneğinin 189.155’i doğal öğrenme rolünde. Seçiciye verilen hedefler P21 ile sabit. A3 dizininde P21 matrisinin özgün sırası korunur. 68 cümlede ham sözcük sırasından farklıdır. Yansıtılmış 86 örnek ayrıca izlenir. Tek adaylı yerler A3 öğrenme dizininde bulunmayabilir.

## Önerilen veri ayrımı

P543’teki 83 kayıp ve 17 kazanıma ek olarak diğer 808 karşılaştırmayı, P547’nin 403 kayıp adresini ve P557’nin 42, 22 ve 146 konumluk gruplarını izliyoruz. 17 geri kazanım 22’nin içindedir. Aynı adresi bir kez sayıp tüm grup üyeliklerini koruyoruz. Bu sayıları toplamayın. DEV ve P225 kaynaklı 515 panel konumu TRAIN dizinlerine eklenmez. Bu paneller daha önce görüldü.

Hazırlanan taslak muhafazakâr bir seçenek. Doğrudan izlenen adresin cümlesi ve bu cümleyle aynı bağlam, kaynak veya Türkçe harf dönüşümlü içerik özetine sahip cümleler taslak öğrenme ve eşik seçiminden ayrılır. P17 yardımcı grubunda aynı normalleştirilmiş içerik denetlenir. Dört ana rol arasında belge ve üç içerik özeti kesişimi ayrıca denetlenir. Eski veri ve roller korunur. Dışarıda tutma işlemi daha önce kullanılmış iç veriyi bağımsız ölçüme dönüştürmez. Zor örnekleri dışarıda bırakmanın dağılıma etkisi ayrıca değerlendirilmelidir.

- a3_dizin.tsv.gz içinde example ve [row_start, row_stop) sıfır tabanlıdır. draft_fit yalnız filtrelenmiş doğal öğrenme için 1 olur. scope P542 uygunluğunu gösterir. yardimci_576.tsv ayrı yardımcı dizindir.
- a2_havuz.tsv.gz içindeki stage alanı olası kullanımı gösterir. fit, threshold ve assessment birbirinden ayrıdır. regression ayrılmış cümle, unknown puan dışı kaynak, unused diğer roldür. Erişilemeyen kaynaklar A3 hatası sayılmaz. A2’de yanlış kabul riskini değerlendirmek için saklanır. Gerçek puan ve kabul edilebilirlik yeni seçiciden hesaplanmalı.
- ic_referans.tsv P543’ün kayıtlı A ve B kararlarını eski öğrenme kapsamıyla verir. Yeni kök grubu yeni yüzeyin alt kümesidir. Yeni eğitimde bu üyelikler yeni öğrenme listesinden tekrar çıkarılmalı.
- egitim_taslagi.json bileşen kimliklerini, hazırlık ve dizin özetlerini saklar. Adres, rol, kontrol üyeliği, eski karar, kaynak etiketi ve durum bilgileri özellik olarak kullanılamaz.

## Sonuçtan sonra karar

1. Önce ayrılan örneklerin sayılarını ve dağılımını incele. A1 aday eksiklerini ayrı kaydet. A1 optimizasyonu kapalı.
2. Önerim aynı yeni dizinlerde P21 özellikli temel A3 ve adayın kendi türü, ek dizisi ve ham bağlamla hesaplanabilen işaretleri kullanan tek karşılaştırma kolu. P557’deki tam komşu adayları ve kaynak yüklem etiketleri A3’e doğrudan açık değil. 98 işareti topluca modele aktarma. P543 A’nın eski ağırlıkları yeni dizinin adil temel modeli olamaz. Eski L-BFGS-B ayarları kayıtlı. Yeni bir eğitim ve erken durdurma tarifi ayrıca kararlaştırılacak.
3. Onay sonrası her yeni A3 için kendi skorlarından ayrı A2 kur. A2 seçilen yolu ve kimlikleri değiştiremez. P185’in kapısı kendi A3’ünde kalır. Eşik seçiminde yanlış kabul, doğru kabul, BPE ve belirsiz referansı birlikte raporla. Kapsam kotası uygulama.
4. İç değerlendirme ile DEV ve web panellerinde kayıp ve kazanımları, 22/17/142/489 gruplarını, kimlikleri, sınırları ve geri dönüşü karşılaştır. Yeni bağımsız iddia için tasarımda kullanılmamış ve örtüşmesi denetlenmiş ayrı bir değerlendirme gerekir.
