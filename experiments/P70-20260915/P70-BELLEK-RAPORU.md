# P70 — doğruluğu koruyarak diskten okunan tablolar

**İşlevsel denetimler geçti. 10 MiB altı hedefi: henüz sağlanmadı.**

P69 P68 uzun akış sonu 228.73 MiB; P70 uzun akış sonu **91.05 MiB**. Bu tarihsel bir kıyastır. Aynı P70 koşullarında üçer taze süreçle ölçülen son RSS medyanı **206.02 → 81.19 MiB** (%60.59 azalma).

## Hedef ve kapsam

Hedef toplam çalışan süreç belleğini 10 MiB altına indirmek. Python/NumPy veya model verileri ölçümden çıkarılmadı; çalışma kümesi zorla boşaltılmadı, ölçüm sırasında zorunlu çöp toplama yapılmadı.

Taze tanı sürecinde tokenizer yüklenmeden Python + NumPy ve ölçüm için gereken standart kitaplıklar yaklaşık **30.13 MiB RSS** tuttu. Bu evrensel bir Python alt sınırı değildir; mevcut çalışma yolunun 10 MiB hedefine yetmediğini gösterir.

## Değişiklik

P21'in son sözlüğü, kök/tohum dizinleri, tekrar oynatma sözlüğü, ad okunuşları ve güven kapısı frekansları salt okunur SQLite dosyasından gerektiğinde okunur. **543.844 kayıt** özgün değer, tür ve sırayla karşılaştırıldı. Her okuma bağımsız bir değer üretir; özel tablo nesnelerinin dışarıdan değiştirilmesi desteklenmez.

A3 ağırlıkları ve toplama sırası, A2 hesapları/eşikler, aday/ID/sözlük değerleri, morfoloji, sınırlar ve BPE aynı. Yükleme örneğe özel kurucularda değişti; donmuş modül ve sınıflar değişmedi.

Önbellekler: sağlayıcı 128 kayıt, aday 256 KiB, ham 64 KiB; identity=128, descriptors=128, hash_feature=0. SQLite sayfa önbelleği hedefi 512 KiB, SQLite mmap kapalı. Bunlar toplam RAM tavanı değildir.

Türetilmiş tablo dosyası **149.66 MiB disk alanı** kullanır. Bütün yeni deney verileri V:/TurkTokenizer/Deneyler/P70-20260915 altındadır. C: kaynaklar korundu; yalnız küçük devam işaretçisi güncellendi.

## Eş koşullu karşılaştırma

142 eski geliştirme/regresyon metni × 3 tur; her motor için 3 taze süreç. Sıra protokolde sabitlendi. Ölçüm sırasında aday izi veya nesne grafiği taraması yok; iki motor aynı girdileri/referans özetlerini tuttu.

| Motor | Son RSS medyanı MiB | Son özel bellek MiB | İlk analiz s | İki tekrar s | Toplam analiz s |
|---|---:|---:|---:|---:|---:|
| P68 | 206.02 | 176.80 | 77.77 | 6.79 | 84.57 |
| P70 | 81.19 | 51.80 | 142.15 | 281.96 | 424.11 |

Toplam analiz süresi medyanı değişimi **%+401.52**. Kullanıcı hız kaybı kotası vermedi; hız maliyeti açıkça raporlandı. Küçük önbellek, tekrar metinlerinde daha fazla hesaplamaya yol açar. Ham kayıtlar results/benchmark-*.json dosyalarında.

## Uzun akış

Aynı 2.084 metin × 3 tur; **6.252 çağrıda** tam sonuç/ID/UTF-8 eşitliği.

| Tur | Son RSS MiB | Son özel bellek MiB | Analiz s |
|---|---:|---:|---:|
| 1 | 93.73 | 60.30 | 1948.73 |
| 2 | 94.20 | 60.41 | 2065.44 |
| 3 | 91.05 | 60.40 | 2037.17 |

Son RSS **91.05 MiB**, tepe RSS **102.54 MiB**. Son tur özel bellek farkı **-0.012 MiB**. 34 kontrol noktasında önbellek bütçeleri korundu.

P69 kıyası aynı girdileri ve referansları tutan doğrudan süreç kapsamındadır; farklı zamanda çalıştı, tohum 69 yerine 70'tir. İşletim sistemi dosya önbelleği ve çalıştırıcı üst süreç iki RSS ölçümünde de kapsam dışıdır. SQLite disk okumasını ve işletim sistemi dosya önbelleğini kullanır; süreç RSS azalması aynı oranda bütün makine RAM tasarrufu garantisi değildir. Üç tur genel RAM tavanı veya bütün girdilerde sızıntısızlık kanıtı değildir.

## Doğrulama

- 2.084 metin / **67.594 çağrı**: bütün adaylar, A3 skor bitleri, kararlar ve tam sonuçlar mühürlü referansla eşleşti.
- Uzun akışın 6.252 ve kısa karşılaştırmanın 2.556 çağrısında tam sonuç/ID/UTF-8 eşitliği geçti.
- 12 özel durum, tablo sırası/eksik anahtar/dilimler, eşzamanlı çağrı, çıktı ve örnek bağımsızlığı, tekrar kapanış geçti.
- SQLite bağlantısı ve codec/yüzey mmap'leri kapandı.
- **323 C: dosyası, 42 P69 dosyası** koruma özetleriyle doğrulandı.
- Kapalı TEST açılmadı. Veriler geliştirme/regresyon verisidir; yeni bağımsız doğruluk iddiası yok.

## Devam

P70 deney adayı V: üzerinde korunur. P21 seçimi/P67 paketi değişmedi; yeni dağıtım paketi üretilmedi. 10 MiB hedefi açık kalır. Sonraki adım Python/NumPy dışı yürütücünün aynı aday/puan/ID sözleşmesiyle bir dikey kesitini doğrulamaktır. Yalnız BPE veya arayüzün küçük olması, tam tokenizer hedefine ulaşıldığı anlamına gelmez.

Makbuz: release-receipt.json. Bu tamamlanmış koşuları yeni gerekçe olmadan tekrarlama.
