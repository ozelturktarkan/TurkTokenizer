# P250 · Birikmiş değişikliklerin regresyon ölçümü

Canlı P185 sayımları önceki makbuzla eşleşti.

P185’e göre doğru tam yol kabulünde **-242**, kaynakla uyuşmayan kabulde **+27** fark var. Yeni uyuşmazlık sayısı **53**. Önceki uyuşmazlıkların 26 tanesi artık uyuşmaz kabul olarak sayılmıyor.

## Tekrar incelenmiş DEV

| Model | Sözcük | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 23478 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P248 | 23478 | 19280 | 182 | 3 | 3903 | 110 | 3 |
| P249 | 23478 | 19280 | 182 | 3 | 3903 | 110 | 3 |

Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir. Aynı metin bir kez işlendi ve her kaynak konumu kendi belgesinde sayıldı.

Yeni doğru kabul 194, kaybedilen doğru kabul 436. İki modelde de uyuşmayan ve seçilen yolu veya ID’si değişen 0 konum var.

| P185 → P249 | Doğru | Uyuşmayan | Belirsiz | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| Doğru | 19086 | 0 | 0 | 436 | 0 |
| Uyuşmayan | 0 | 129 | 0 | 26 | 0 |
| Belirsiz | 0 | 0 | 3 | 0 | 0 |
| BPE | 194 | 53 | 0 | 3441 | 0 |
| Bölünmüş | 0 | 0 | 0 | 0 | 110 |

| Uyuşmayan kabul | A1’de mevcut | A1’de yok | Arama eksik | Hizalama veya etiket belirsiz |
|---|---:|---:|---:|---:|
| P249 toplamı | 130 | 52 | 0 | 0 |
| P185’e göre yeni | 33 | 20 | 0 | 0 |

A1’de bulunmayan referans yolu seçici hatası sayılmaz. Yeni uyuşmazlıklar ve kaybedilen doğru yollar review.json dosyasında ayrı listelenir.

## Önceki kararlar

| Arşiv | P249 ile eşleşen kayıt |
|---|---:|
| P185 · Üç tamlama ve çoğul iyelik vetosu | 1/4 |
| P241 · İki geniş zaman yolu | 44/44 |
| P243 · Yönelme ve gelir gelmez | 18/18 |
| P244 · Boşluksuz virgül ve tüm cümle ID’leri | 15/16 |
| P249 · Geri vokal yap… üçlüsü | 16/16 |
| P249 · Eski kontroller | 43/43 |

Arşiv eşleşmesi seçilen kanonik yolu, rotayı ve yayımlanan ID’leri denetler. Eski kabulün doğruluğu hakkında bağımsız kanıt sağlamaz. P241’de dört CALIB öğrenme örneği ve P249’da eski eşik belgesindeki “geri kalanın” yalnızca regresyon kontrolüdür.

P249 hedeflerinde 68886 yayımlanan konum sayısı 16/16. Kaynakla uyuşmayan isim kabulleri 2 adet. Stefan Olsdal (VERB), Creeping Death (ADJ)

## P246 arşivinde geri sözcüğü

| Belge grubu | Eski kararla aynı | Yeni 217299 | Kaybedilen 217299 | Yeni kabulde tür farkı | Eksik etiket |
|---|---:|---:|---:|---:|---:|
| P249 tanık belgesi | 42/42 | 0 | 0 | 0 | 0 |
| P249 panel belgesi | 24/40 | 16 | 0 | 0 | 0 |
| Arşivdeki diğer belgeler | 296/296 | 0 | 0 | 0 | 0 |

P247 ve P248’in bilinen 16 düzeltmesi hesaba katıldığında beklenenden farklı geri kararı sayısı **0**. Buradaki tür karşılaştırması yalnızca geri içindir. Aynı konum önceki bir panelde de bulunabilir. Tabloların paydaları toplanmaz.

## Son kuralın kapsamı

P248’den P249’a DEV’de 0 tetikleme ve 0 fiziksel değişiklik var. Tüm incelemede beklenen vokal konumları dışında **1** konumda tetikleme veya karar farkı var.

Kurmaca sekiz doğrudan kullanımda 68886 çıktısı 8/8. On iki yakın kontrolde tetikleme ve fiziksel değişiklik görülmeyen cümle 11/12. Bu cümleler ajan taslağıdır.

2479 farklı metin kayıpsız geri çözüldü. DEV tekrar incelenmiş geliştirme verisidir. Arşivler ve kurmaca kontroller bağımsız başarı ölçümü sağlamaz. Kapalı TEST kullanılmadı. P21 kararlı sürümü değişmedi.

Koşu dizininde decisions.json arşiv karşılaştırmalarını, paired.jsonl.gz tüm karar kayıtlarını, result.json belge farklarını ve model kimliklerini içerir.
