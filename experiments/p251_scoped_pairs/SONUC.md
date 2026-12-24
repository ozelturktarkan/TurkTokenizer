# P251 · P185 tabanı ve bağlama göre model seçimi

P249’da kaybolan 436 doğru kabulün **436** tanesi geri geldi. P249’un eklediği 194 doğru kabulün **0** tanesi korundu.
P249’un 53 yeni uyuşmazlığının **0** tanesi sürüyor. P249’un geri çektiği 26 eski uyuşmazlığın **26** tanesi yeniden kabul edildi.

P185’e göre doğru kabul farkı **+0**, uyuşmayan kabul farkı **+0**. P249’a göre aynı farklar **+242** ve **-27**.

## Tekrar incelenen DEV

| Model | Doğru | Doğru / 23.478 | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | %83,15 | 155 | 3 | 3688 | 110 | 2 |
| P249 | 19280 | %82,12 | 182 | 3 | 3903 | 110 | 3 |
| P251 | 19522 | %83,15 | 155 | 3 | 3688 | 110 | 3 |

Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.

| P250’deki değişim | P251 doğru | Uyuşmayan | Belirsiz | BPE |
|---|---:|---:|---:|---:|
| Kaybedilen 436 doğru | 436 | 0 | 0 | 0 |
| Eklenen 194 doğru | 0 | 0 | 0 | 194 |
| Yeni 53 uyuşmazlık | 0 | 0 | 0 | 53 |
| Geri çekilen 26 uyuşmazlık | 0 | 26 | 0 | 0 |

P185’in kabul ettiği doğru yollardan 0 tanesi kayboldu. P185’e göre 0 yeni uyuşmazlık var. Referans yolu 0 konumda A1’de mevcut, 0 konumda eksik. 0 konumda arama tamamlanmadı. A1’de eksik yol seçici hatası sayılmaz.

## Önceki paneller

| Panel | P250 eşleşmesi | P251 eşleşmesi | Kaybedilen | Geri alınan |
|---|---:|---:|---:|---:|
| Tamlama ve iyelik vetosu | 1/4 | 4/4 | 0 | 3 |
| Geniş zaman çiftleri | 44/44 | 44/44 | 0 | 0 |
| Yönelme ve gelir gelmez | 18/18 | 17/18 | 1 | 0 |
| Virgül ve bütün cümle ID’leri | 15/16 | 4/16 | 11 | 0 |
| Geri vokal yap… | 16/16 | 16/16 | 0 | 0 |
| Diğer kontroller | 43/43 | 37/43 | 6 | 0 |
| Kurmaca doğrudan kullanım | 8/8 | 8/8 | 0 | 0 |
| Kurmaca yakın kontroller | 11/12 | 12/12 | 0 | 1 |

“Şarkıya geri vokal yaptırdı.” kontrolünde vokal için P185 kullanıldı. Çıktı BPE [126, 119, 491]. Kontrolün ölçütü, P249’un vokal kuralının bu bağlamda devreye girmemesidir.

P244’te tekil hedefin rota ve ID eşleşmesi 16/16. P249’un 16 hedefinde 68886 çıktısı 16/16. Kaynak türüyle uyuşmayan isim kabulü 2. Stefan Olsdal, Creeping Death

## P246 arşivinde geri

| Belge grubu | Konum | Bilinen 16 düzeltme dışında fark veya kayıp | Kaybedilen 217299 | Yeni 217299 | Yeni tür farkı | Eksik etiket |
|---|---:|---:|---:|---:|---:|---:|
| Tanık belgesi | 42 | 0 | 0 | 0 | 0 | 0 |
| Panel belgesi | 40 | 0 | 0 | 16 | 0 | 0 |
| Diğer belgeler | 296 | 0 | 0 | 0 | 0 | 0 |

## Kapsam

P250’nin doğrulanmış P185 kayıtları 1965 metinde (23179 DEV sözcüğü) aynen kullanıldı. 514 metin canlı incelendi. Canlı DEV metinlerinde P185’e göre fiziksel değişiklik sayısı 1.

Her konumda A3 kararı kendi A2 kapısına gitti. P251 ek eğitim veya eşik değişikliği yapmadı. Paneller ortak örnekler içerebilir. Arşiv eşleşmesi bağımsız doğruluk ölçümü sağlamaz. Kapalı TEST kullanılmadı. P21 kararlı sürümü korundu.

review.json yeni uyuşmazlıklar ile kayıpları, decisions.json panel karşılaştırmalarını ve yönlendirilen konumları, paired.jsonl.gz tüm kaynak kararlarını içerir.
