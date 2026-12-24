# P448 · Geniş zaman ikilemesinin iki üyesi

## Soru

“Kırbacı yer yemez” ve “arkasını döner dönmez” içindeki iki sözcük, aynı eylemin zaman sınırını birlikte kuruyor. “İster istemez” tarz, “olur olmaz laflar” ise ad nitelemesi bildirebiliyor. K11.1 ile K11.2’yi aynı bağlantı üzerinden sınayıp biçim eşleşmesinin tek başına ne kadar yanıltıcı olabileceğini ölçüyoruz.

## Panel ve kaynaklar

[P288](../p288_aorist_archive/SONUC.md) ve 44 kayıt (yerel kayıt) daha önce incelendi. 40 TRAIN çiftinin 35’i ana kaynaktan, ikisi IMST’den, üçü ParlaMint’ten geliyor. Dört CALIB çifti yalnız ayrı geliştirme kontrolüdür. Eşik veya katsayı öğrenilmez.

| Küme | Zaman | Tarz | Sıfat | Çift |
|---|---:|---:|---:|---:|
| TRAIN | 33 | 5 | 2 | 40 |
| CALIB | 3 | 1 | 0 | 4 |

44 adres 43 farklı cümle metnine aittir. “Ölümü düşünür ister istemez” iki TRAIN adresinde geçer. Puanlamada bir ikileme bir çifttir. 88 üye ayrı doğruluk sayılmaz. Bu çalışma bağımsız bir değerlendirme değildir.

P288 yönelme arşivinden (yerel kayıt) altı “gelir” adı ayrıca izlenir. “Hazineye gelir getirmek” gibi bir yapıda komşu eylem bulunsa bile olumsuz geniş zaman eşi yoksa K11 etkinleşmemeli. Altı kontrol ana paydalara katılmaz. P417’nin üç yazım ve 52 eski aday eksikliği adresi panelin dışındadır. Önceki altı “se” rakibi P447’de açık kontrol olarak kalır.

## Etiketlerden ayrı arama

[İlk geçiş](izler.py) yalnız kod ve ham cümle içeren girdilerle çalışır. P21’in ham metin sınırlarını, korunan aralıklarını ve aday anahtarlarını kullanır. Kayıtlı TRAIN adayları ile P21 fark önbelleği okunur. Önbellekte bulunmayan yazımlar için yalnız kullanıcı koşusunda kilitli P21 çözümleyicisi çağrılır. Eksik arama zaman bağına dönüştürülmez.

[Ortak arama](bag.py) aynı grupta art arda gelen iki WORD birimi arasında yalnız boşluk veya sekmeye izin verir. İlk üye olumlu, ikinci üye olumsuz olmalıdır. P241’in [biçim koşulu](../p241_right_aorist/model.py) tüm aday çiftlerine uygulanır. İki anahtarda fiil kökü, başlangıç ve bitiş türleri, türetim sırası ve ara türler aynı olmalıdır. Solda `TAM_AOR + AGR_3_SING`, sağda aynı zincirden sonra `POLARITY_NEG + TAM_AOR + AGR_3_SING` aranır. “Bitirir bitirmez” ve “seçilir seçilmez”de birbirinden farklı türetimler çaprazlanmaz.

[Ortak P416 kuralları](../p416_ortak_morfolojik_kurallar_archive/ortak.py) her iki sözcüğün bütün adaylarını alır. Zaman varsayımı varsa K11.1 sol, K11.2 sağ sözcüğe uygulanır. Yalnız aynı eşleşmenin iki üyesi de uyumluysa çift tutulur. Tarz, sıfat veya erteleme durumunda iki taraftaki yollar korunur. Birden çok çift kaldığında hangi sol yolun hangi sağ yolla birlikte kullanılabileceği saklanır.

## Dört koşul

1. **Tüm adaylar.** [P417’nin dar biçim koşulu](../p417_baglam_isaretleri_archive/gozlem.py) iki taraftaki bütün adaylarda aynı fiil tabanını ve yalın geniş zaman zincirini ister. Bu koşul sağlanırsa deney için zaman varsayılır.
2. **Eşleşen yollar.** En az bir uygun çift varsa zaman varsayılır. İlk iki koşul biçimden doğrudan zaman çıkarma varsayımını sınar.
3. **Sağdaki yargı.** Olumsuz üyeden sonra aynı grup ve cümle sınırları içinde çekimli bir yüklem adayı aranır. Emir ve istek adayı ancak bölüm sonunda veya virgül önünde kanıt sayılır. Yargı adayı yoksa karar ertelenir.
4. **Yargı ve öbek görevi.** İlk üyede yalın bağlaç okuması varsa tarz olasılığı sınanır. Her iki üyede yalın sıfat olasılığı varsa hemen sağdaki veya en çok iki niteleyici sonrasındaki ad incelenir. Zamir rakibi ad aramasını durdurur. İki işaret çelişirse karar ertelenir. Diğer durumlarda üçüncü koşul geçerlidir.

Son koşulda sözcük listesi ve örnek kimliğine göre karar yoktur. Bağlaç olasılığı tarzı, sıfat adayları da öbek görevini tek başına kesinleştirmez. Paneldeki tarz kullanımlarının hepsi “ister istemez”, iki sıfat kullanımı da “olur olmaz” biçimindedir. Bu dar kapsam genelleme iddiasını sınırlar. Yargı adayı, cümlenin gerçek ana yüklemi olarak doğrulanmış sayılmaz.

## Ölçüm

[Karşılaştırma](olcum.py) ancak ilk geçişin izleri kapandıktan sonra arşiv görevini, başlangıç adreslerini ve beklentileri açar. Zaman için sol beklenti P288’deki önceki öneridir. Sağ beklenti soldaki önerinin aynı kök ve türetime sahip olumsuz geniş zaman karşılığı olarak oluşturulur. Bu bir **ajan varsayımıdır**. P21’e eklenmez. İki üyenin beklenen anahtarının aynı uyumlu çiftte bulunması esas alınır. Aday erişimi, birden çok olası çift, aday kaybı ve yanlış zaman bağı ayrı sayılır. Ek eşleşmeler ana paydadan ayrı kaydedilir.

Ana TRAIN’de kaynak anahtarları P435 kayıtlarından, CALIB’de arşivden alınır. İki IMST ve üç ParlaMint sağ etiketinin özgün UD bilgisi saklanır. Bu beş sağ etikete P21 anahtarı atanmaz. ParlaMint’in üç sol kaydında da doğrudan kaynak anahtarı yoktur. Kaynakla öneri ayrıştığında iki sonuç ayrı raporlanır. Hiçbir yolun korunması otomatik kabul, BPE değişikliği veya eğitim düzeltmesi anlamına gelmez.
