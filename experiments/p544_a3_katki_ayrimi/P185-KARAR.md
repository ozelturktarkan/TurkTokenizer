# P185 · Uçtan uca deney tabanı

**P185’i yeni uçtan uca deneylerin ana karşılaştırma sistemi olarak kullanıyoruz.** P21 kararlı dağıtım ve A1 sözleşmesi olarak kalıyor. P543 A ayrılmış iç A3 karşılaştırması için korunuyor. Kayıtlar mevcut modellerin ve kapıların kimliklerini sabitliyor. Bu inceleme dağıtım ayarlarını değiştirmedi.

Referans kimlikleri (yerel kayıt) · [P544 incelemesi](KOSU-INCELEMESI.md) · DEV geçişleri (yerel kayıt) · Web geçişleri (yerel kayıt) · Yeni 31 uyuşmazlık (yerel kayıt)

## Tabanın kapsamı

| Kullanım | Referans | Gerekçe |
|---|---|---|
| Üretim ve geriye uyumluluk | [P21](../early/P021/README-STABLE.md) | Kararlı seçim, adaylar, 345.127 kimlik ve BPE sabit |
| Ayrılmış A3 iç ölçümü | [P543 A](../p543_kontrollu_a3/KOSU-INCELEMESI.md) | P21’in yalnız iç öğrenme grubuyla oluşturulan modeli |
| Uçtan uca deneyler | [P185](../p185_plural_owner/SONUC.md) | Aynı A1 üzerinde kendi seçicisi ve ona bağlı kabul kapısı |
| Metin devamı ve düz BPE | [P200](../p200_fresh_docs/SONUC.md) yöntemi | Aynı başlangıçlar ve bütçeyle bit/bayt ölçümü |

Deneylerde kullanılacak mevcut giriş `experiments.p185_plural_owner.model.tokenizer()`. P185’in A1, A3 ve kapı kimlikleri P225 ile P250’nin kayıtlarında birebir eşleşti. P181D, P184 ve P185 kapı bağlantıları ile kararlı kilidin özetleri denetlendi. P185’in seçici kimliği P21’in 210.096 örnekle eğitilen tam modelinin dosya özetini içeriyor. Bu yüzden P543 ve P544’ün 20.927 iç örneğinde P185 için bağımsız karşılaştırma yapılamaz. Yeni bir A3 kullanılırsa A2 o seçiciye özel eğitilmeli ve kalibre edilmelidir.

## Karar farkı nerede?

P21’in kayıtlı DEV seçimlerini (yerel kayıt) P250’nin P185 kayıtlarıyla (yerel kayıt) cümle ve sözcük adresinden eşleştirdik. Yazım ve referans 23.478 konumda da aynı. 110 bölünmüş konum ayrı tutuldu. Kalan 23.368 konumun 22.444’ünde bir aday anahtarı bulunuyor, 924’ünde iki sistemde de anahtar yok. Seçilen kanonik anahtarların hiçbirinde fark görülmedi. Burada kazancı açıklayan fark, hangi önerilerin morfolojik çıktı için kabul edildiği.

| DEV durumu | P21 | P185 | P185 eksi P21 |
|---|---:|---:|---:|
| Kaynakla eşleşen kabul | 19.293 | 19.522 | +229 |
| Uyuşmayan kabul | 174 | 155 | −19 |
| BPE | 3.898 | 3.688 | −210 |
| Referansı belirsiz kabul | 3 | 3 | 0 |
| Bölünmüş | 110 | 110 | 0 |

P185, P21’in BPE’ye gönderdiği 388 doğru yolu kabul etti ve 159 doğruyu BPE’ye geri çekti. 43 eski yanlış kabulü geri çekerken 24 yeni uyuşmazlık açtı. Kaynakla eşleşen 19.134 ve uyuşmayan 131 kabul ortak kaldı. 614 geçişin tamamı adresleriyle kayıtlı (yerel kayıt). DEV daha önce geliştirmede defalarca kullanıldı.

### Yanlış kabuller ve BPE

- P185’in 155 uyuşmazlığının 112’sinde referans A1’de mevcut, 43’ünde yok. Yeni 24 uyuşmazlığın 12’sinde yol var, 12’sinde yok. Referansı bulunmayanlarda A3 doğru adayı seçemez. Yanlış morfolojik kabulden kaçınma A2 için ayrı bir hedeftir.
- 3.688 BPE konumunun 2.000’inde referans adaylar arasında. Bunların 1.549’unda A3 zaten referans yolunu seçmiş, 451’inde başka bir yol seçmiş. 1.160 konumda referans adaylar arasında yok. Diğer 528 konumda hizalama veya referans koşulu karşılanmıyor. P250’de kayıtlı aday varlığı ile eski erişilebilirlik alanı tutarlı.
- 1.549 reddin eşleştiğini ancak referanslara bakarak biliyoruz. Bu sayı doğrudan kabul edilebilecek güvenli bir küme veya vaat edilen ek başarı değildir. BPE’ye dönüş tek başına hata sayılmadı.

## Web paneli ve risk

[P225](../p225_blind_paths/SONUC.md) 512 belgede 4.972 sözcük içeriyor. Her iki sistemin de morfolojik çıktı verdiği 3.871 sözcükte kanonik anahtar ve fiziksel kimlik dizileri aynı. Diğer 924 sözcük iki sistemde de BPE’ye gitti. 177 konumda çıkış türü değişti. BPE’ye giden tarafta seçilmemiş veya kaydedilmemiş iç yollar hakkında çıkarım yapılmadı.

| Tam yol referansı | BPE’den morfolojiye | Morfolojiden BPE’ye |
|---|---:|---:|
| Eşleşen | 96 | 22 |
| Uyuşmayan | 7 | 5 |
| Tekil tam yol referansı olmayan | 33 | 14 |

Tam yolu puanlanabilen 3.148 konumda P185 74 ek eşleşme sağladı. Yanlış kabul sayısı 258’den 260’a çıktı. Net farkın %95 belge aralığı [−5, 9]. P225’in gözlenen yanlış kabulü artırmama koşulu sağlanmadı. Kalan 1.824 sözcüğün tekil tam yol referansı yok. Kararlı sürümü değiştirmemek için bu sonuç önemli.

P200’ün 512 haberinde P185 girdisi üç başlangıçta da düz BPE’nin kaybını düşürdü. Ortalama göreli düşüş %0,753. Ölçü devam tahmininin bit/bayt kaybıdır. Bu sonuç P21’e karşı doğrudan bir karşılaştırma sağlamıyor.

## Önerilen sonraki inceleme

Önce DEV’de 24 ve webde 7 yeni uyuşmazlığı birlikte inceleyelim. 31 satırlık listede (yerel kayıt) iki panel ayrı işaretlendi. Webde üç kök eşleşip tam yol ayrışıyor, dört kök de ayrışıyor. Web kayıtlarından A1 aday kapsamı çıkarılmadı. Bu örneklerin rollerini koruyalım, eğitim hedefi yapmayalım.

Sonraki karşılaştırmada DEV’de 388, webde 96 yeni doğru kabulü korumayı izleyelim. DEV’de 159, webde 22 kaybedilen eşleşmeyi de gözden kaçırmayalım. Örneğin “çok” yazımı tek başına bu kayıpların 58 ve 13’ünü açıklıyor. Aynı yazımda 10 ve 2 eski yanlış kabul de geri çekilmiş. [P255](../p255_cok_right_pos/SONUC.md) ve [P256](../p256_cok_review/SONUC.md) kayıtları bu ayrımın yeniden değerlendirilmesine yardımcı olabilir. Yeni bir bağımsız başarı iddiası için model tasarımında kullanılmamış ve örtüşmesi denetlenmiş bir panel gerekir.
