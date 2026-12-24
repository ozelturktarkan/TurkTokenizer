# P562 · A3-A ve A3-B için ayrı A2 kalibrasyonu

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P560 kararları](../p560_iki_a3_ve_a2_plani/A2.md) · [P561 incelemesi](../p561_iki_a3_9_3/KOSU-INCELEMESI.md)

Kullanıcı **BASLAT.cmd** dosyasını çift tıklayarak çalıştırır. İki kol sırayla yerel CPU'da çalışır. P561 A'nın 154. ve B'nin 150. adımında kaydedilen ağırlıkları sabittir. A1, A3, etiketler, fiziksel kimlikler, BPE sözlüğü, P185 ve üretim seçimi değişmez. 9/3 P561'deki A3 eğitimlerine aittir. A2 alt modellerinin her biri en çok 200 L-BFGS-B yinelemesi kullanır.

## Karşılaştırma

İlk koşu (yerel kayıt) yapay “Aday eksikliği” kontrolünde, A2 uyarlamasından önce durdu. İlk paket ve onay (yerel kayıt) saklandı. Düzeltilen sayımda etiketi belirsiz kayıtlar kabul veya ret olarak ayrı izlenir. Yalnız doğrulanabilir hedefi bulunan bir konumda aday eksikliği ile A3 seçim hatası ayrılır. Koşu sonunda bu iki sayı adres kayıtlarından yeniden doğrulanır.

| TRAIN iç rolü | Belge | Etiketli ön havuz | Puan dışı | Toplam |
|---|---:|---:|---:|---:|
| Uyarlama | 17 | 6.165 | 9 | 6.174 |
| Eşik seçimi | 17 | 7.024 | 32 | 7.056 |
| İç değerlendirme | 17 | 4.989 | 6 | 4.995 |

- P558 adresleri ile P560 belge atamaları kullanılır. P21 adayları ve P435 kaynak yolları kayıtlı dosyalardan okunur. Sıklıklar yalnız P561'in 174.247 doğal öğrenme hedefinden yeniden hesaplanır. Yardımcı 576 örnek yalnız görülmüşlük denetimine katılır. 10.247 durdurma örneği A2 uyarlamasına girmez.
- Her kolda belge bazlı beş kat vardır. Ayrılmış belgelerin puanlarını diğer dört gruptan öğrenilmiş temel lojistik model ve bağlam düzeltmesi verir. Bu puanlarla pozitif eğimli bir olasılık dönüşümü öğrenilir. İki alt model o kolun geçerli etiketli uyarlama örnekleriyle tekrar kurulur. Toplam 24 lojistik uyarlama ve iki olasılık dönüşümü yapılır.
- Her kolun eşiği ayrı hesaplanır. Eşit puanlar bölünmez. En az 300 kabul ve beş belge ile tek taraflı %95 Wilson alt sınırının en az 0,99 olduğu en geniş küme seçilir. Etiketi çözülememiş kabuller yalnız paydaya katılır. Uygun kesim bulunamayan kolda otomatik kabul kapalı kalır.
- İki eşik sabitlendikten sonra iç değerlendirme başlar. Aynı adresler, aynı adaylar ve ayrı güven kararları kullanılır. Kodlama P21'in öneri ve çıktı yordamlarından geçer. Ham metnin geri elde edildiği ve aynı yolun aynı fiziksel kimlikleri verdiği kontrol edilir.
- Puanlanabilen doğru önerinin eşik nedeniyle reddi gereksiz ret sayılır. Sabit koruma nedeniyle engellenen doğru seçimler ayrıca gösterilir. BPE sayısı birim olarak kaynak konumlarını kullanır. BPE kimliği sayısı ve çok parçalı BPE çıktısı da izlenir. Ön havuz tam hizalı olduğu için kaynak sınırında bölünme sıfır olmalıdır.
- Hedef adaylar arasında yoksa kabul yanlış kabul sayılır. A3 seçim hataları doğru adayın bulunduğu konumlarla sınırlıdır. Puan dışı kabul ve retler ayrı tutulur. Farklar B eksi A yönündedir. 17 belge 2.000 kez eşlenmiş olarak örneklenir. Yanlış ve belirsiz kabul önceliklidir. Düşük Brier ve log kaybı daha iyi kalibrasyonu destekler.

## Kayıtlar ve devam

Etkin dizin LATEST_RUN.txt ile izlenir. Günlük koşunun run.log dosyasında, ilerleme status.json içinde, tamamlanan karşılaştırma SONUC.md içindedir. Başlatıcı kesinti sonrasında aynı hazırlığa döner. Tamamlanan uyarlama ve eşik kayıtları korunur. Tamamlanmamış alt işlem yeniden başlayabilir. Tamamlanmış koşuda yalnız dosyalar ve kayıtlı sonuçlar denetlenir.

Koşunun A ve B dizinlerinde oof.tsv.gz, uyarlama.json, esik.tsv.gz ve model.json yer alır. A2 model kimliğine A1, A3, sıklık özeti, katsayılar, ölçekler, olasılık dönüşümü ve eşik dahildir. kalibrasyon.load_pair ile deneyde kullanılacak seçici ve bağlı kapı birlikte yüklenir. Her kol yalnız kendi A3'üyle çalışır.

Adres bazında tüm kararlar degerlendirme.tsv.gz, değişen ilk seçimler veya çıktılar degisimler.tsv, on olasılık aralığı guven.tsv, belge ve kesitler belgeler.tsv ve karsilastirma.tsv içinde bulunur. P561 ortak uyuşmazlıkları yalnız bu havuzla kesişen adreslerde gösterilir. A2 kapısı önerilen yolu değiştirmez.

Bu karşılaştırma iç geliştirme verisine aittir. Kapalı TEST, DEV, web ve eski 515 konumluk panel kullanılmaz. BPE'ye dönüşlerin sayısı dil modeli bit/bayt sonucu vermez. Otomatik model seçimi yapılmaz.
