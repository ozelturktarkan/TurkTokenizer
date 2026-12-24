# P580 · Zayıf kanıtlı on konumda ek bağlam

Bu klasördeki **BASLAT.cmd** dosyasına çift tıklayın. İki kol da aynı P579 bağlam seçimlerinden başlar ve tek koşuda yerel CPU üzerinde karşılaştırılır. Eğitim, kalibrasyon, kapalı TEST ve yayına aktarım yoktur.

## Kapsam

P579 bağlam kolunda 22.070 doğru kabul, 339 yanlış kabul ve 4.634 BPE dönüşü var. Kalan 1.297 kaydın etiketi belirsiz, 110 kayıtta sınırlar ayrık. Toplam 28.450 DEV ve P225 geliştirme konumu karşılaştırılır. Yanlış kabullerin 234'ü P578 grubunda, yedisi önceki alternatiflerde, 98'i aday eksikliği grubundadır.

- **Sekiz farklı dizi** için iki “az”, “denk”, “Teknik”, “eğri”, “oluşturur”, “Merkezi” ve “üçgen” incelenir. Her birinde kaynak çözümlemesi farklı token kimlikleri üretir.
- **İki ortak dizi** için “yaptıracağınız” ve “yapacağınız” sözcüklerinde ad ve sıfat-fiil okumalarının bağlam desteği ayrı gösterilir. Her sözcüğün iki okuması kendi içinde aynı token dizisini verir. Seçim sabit kalır, destek kazanım sayılmaz. Bu iki kaynak uyuşmazlığı toplamda kalır.
- **224 karşılaştırma konumunda** 178 eşitlik ve 46 geride kalan kaynak adayı izlenir. On hedefin tamamı P225'tedir. Hedefler kural tasarımında görüldüğü için sonuçlar geliştirme ölçümüdür.

## Uygulama

P21 kilidi, P579 ve P578 makbuzları doğrulanır. 2.497 cümledeki 23.708 morfolojik kabul biriminin 73.014 kayıtlı adayı kullanılır. Sabit tabanın sıfır, tek başına öne çıkan rakibin bir puan aldığı öneriler incelenir. Önceki ek seçimler ve bitişik tekrarlar korunur. P579 komşularıyla sıralama tekrar denetlenir. Birden fazla fiziksel yol, ortak kimlik veya değişen sıralamada seçim ertelenir.

**Dar** kol birden çok bağlam ipucunun birleşmesini arar. **Geniş** kol bazı ikincil koşulları gevşeterek kayıp riskini gösterir. Niteleme, yan cümle, tırnak sınırı, yönelme, yüklem ve sıralama ipuçları kullanılır. Kollar birbirini beslemez. Adres, kaynak etiketi ve hedef listesi seçimde kullanılmaz. Her kolun kimlik dizisinden özgün metin geri elde edilmelidir.

Karar izi kapandıktan sonra kaynakla hizalanan 1.051 öneri denetlenir. P579 tabanında bunların 966'sı doğru, 20'si yanlış, 65'i belirsizdir. Hedef dışı değişimler ve hizalanmayan birimlerdeki kararlar ayrıca sayılır. 22.070 doğru, 27 engel, 489 tarihsel eşleşme (484 doğru kabul, beş BPE), önceki 49 kazanım ve önlenen dokuz kayıp örtüşen gruplardır. Koruma denetimi, grupların bire bir korunmasının yanı sıra hedef dışı veya hizalanmayan değişim olmamasını da arar. İki kolun kazanımları toplanmaz.

## Çıktılar

- `status.json` durumu, `SONUC.md` özeti, `runs/<koşu>/run.log` ilerlemeyi gösterir. `COMPLETE` işlemin bittiğini belirtir. Koruma sonucu raporda ayrıca gösterilir.
- Koşu klasöründe `inceleme_10.tsv`, `farkli_8.tsv`, `ayni_kimlik_2.tsv`, `karsilastirma_224.tsv` ve `zayif_liderler.tsv.gz` ayrıntıları içerir.
- `kararlar.tsv.gz`, `degisimler.tsv` ve `kayiplar.tsv` dosyalarında `dar_effect` ve `genis_effect` P580'e aittir. `p578_genis_effect` önceki geniş kolu gösterir.
- İki koldan en az birinde kaybedilen her doğru kaydedilir. Özet sayılar `sonuclar.json` dosyasındadır. `receipt.json` 21 çıktının özet değerlerini içerir.
- Kesintide aynı başlatıcı kapatılmış izleri doğrulayıp ölçümden devam eder. Makbuzlu sonuçlar tekrar hesaplanmaz.
