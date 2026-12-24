# P80 — P78 ile BPE karşılaştırması

Ölçülen toplam süreç belleği, bugünkü P21'in 597,15 MiB değerinden 190,00 MiB'ye indi: %68,18 azalma. Çıktılar ve sınıflandırma puanları aynı kaldı. İlk kodlama süresi %4,63 uzadı; sıcak tekrarların süresi 2,39 katına çıktı. Bu ölçümde kazanım bellekte; kodlama hızında iyileşme yok.

P78 referansına dönüldü. P78'in Rust ikilisi ve f32 ağırlıkları değiştirilmedi. P79 korunuyor; bu çalışmada kullanılmadı.

## Ekran görüntüsündeki deneyin tekrarı

P56 sütunu tarihsel tek ölçümdür. Yeni hız ve bellek değerleri, kol başına üç ayrı süreçte alınan ölçümlerin medyanıdır. F1 her zaman üç sınıflandırıcı tohumunun ortalamasıdır.

| Ölçüm | Eski P21 / P56 | TürkTokenizer P78 | Standart BPE | Küçük BPE |
|---|---:|---:|---:|---:|
| Duygu sınıflandırma macro-F1 | %80,75 | %80,75 | %79,08 | %80,33 |
| Aynı 84 metindeki token sayısı | 33.173 | 33.173 | 18.310 | 33.970 |
| 14 metni ilk kodlama | 54,23 sn | 66,246 sn | 0,011 sn | 0,020 sn |
| İlk kodlama sonrası toplam süreç belleği | 597,67 MiB | 190,00 MiB | 25,89 MiB | 19,06 MiB |

## Aynı oturumda eski P21 ile karşılaştırma

Makinenin güncel yükünü ve tarihsel ölçüm farkını görebilmek için eski kurulu P21 paketi de yeniden ölçüldü. Bütün kollar P56'nın mevcut Python 3.11.9 ortamında çalıştı. İşler sırayla çalıştırıldı; çalışma sırası ölçümden önce sabitlendi.

| Ölçüm | P21 bugün | P78 bugün |
|---|---:|---:|
| 14 metni ilk kodlama (sn) | 63,317 | 66,246 |
| Önbellek ısındıktan sonra 28 kodlama (sn) | 4,251 | 10,152 |
| 14 metni geri çözme (sn) | 0,0117 | 0,0580 |
| Yükleme (sn) | 8,976 | 6,968 |
| İlk kodlama sonrası toplam RSS (MiB) | 597,15 | 190,00 |
| Sıcak tekrarlar sonrası toplam RSS (MiB) | 597,38 | 190,76 |
| İlk kodlama sonrası özel süreç belleği (MiB) | 569,77 | 158,32 |

## Ne değişti?

- Sıcak 28 tekrar P21'de 4,251 sn, P78'de 10,152 sn sürdü. P78'in süresi 2,39 katına çıktı.
- İlk kodlama süresinin P21/P78 oranı bugün 0,956×; tarihsel P56/P78 oranı 0,819×. Oranın 1'den büyük olması P78'in daha kısa sürede bitirmesidir.
- Toplam süreç RSS'si, bugünkü P21'e göre %68,18, tarihsel P56'ya göre %68,21 azaldı.
- Token sayısı ve macro-F1 değişmedi. P78, standart BPE'den hâlâ %81,17 daha uzun token dizileri üretiyor.
- P78'in ilk kodlama süresi bu 14 metinde standart BPE'nin 6.187 katı. Bu oran uygulama karşılaştırmasıdır; Rust dilinin veya morfolojik yaklaşımın genel hız sınırı değildir.
- Aynı değerlendirmede P78–standart BPE farkı +1,66 yüzde puan; %95 film kümeli bootstrap aralığı −2,56 ile +5,89 puan. Bu pilot hâlâ güvenilir bir sınıflandırma üstünlüğü göstermiyor.

## 10 MiB sayısının kapsamı

Önceki P78 kaydındaki 10,0546875 MiB, yalnızca native alt sürecin bütün eski testler arasındaki en yüksek RSS değeridir. 56 KiB aşımı kabul edildi; bu sınır için kod veya ağırlık düzeni değiştirilmedi.
Bu karşılaştırmada native alt sürecin ilk 14 metin sonundaki RSS medyanı 8,91 MiB, üç hız koşusunda gözlenen native tepe değerlerinin en büyüğü 9,16 MiB'dir. Üstteki tabloda ise Python ana süreci de dahil toplam uygulama belleği vardır. Tam uygulama <10 MiB sonucu çıkarılamaz.
P78 ölçümünde P68 Python yükleyicisi, kalan DFS/projeksiyon/replay/sonuç üretimi ve süreçler arası iletişim bulunur. Geri yükleme için tutulan orijinal model nesneleri de RAM'e dahildir. Eski motorla ikinci kez analiz/puan hesaplayan doğrulama çağrıları ölçüm köprüsünden çıkarılmıştır. Bu, en küçük üretim paketi belleği iddiası değildir.

## Doğruluk ve yeniden üretim

- Aynı 84 panel metni P78 ile bu deneyde yeniden kodlandı: bütün token ID'leri, tam analiz sonuçlarının SHA-256 özetleri ve UTF-8 geri dönüşleri eski P59 kayıtlarıyla birebir eşit. Her iki BPE de 84 metni kayıpsız geri çözdü.
- 2.000 yorumun P56 token ID önbelleği yeniden kullanıldı. Bu yorumların değişmeyen P78 ikilisiyle eşitliği, mühürlü P78'in 2.084 belgeli regresyonunda önceden doğrulanmıştı; bu deneyde 2.000 yorum yeniden tokenize edilmiş gibi sunulmuyor.
- 1.600 eğitim/400 değerlendirme, filmler ayrık; aynı 5601/5602/5603 tohumları. Üç kolun dokuz sınıflandırıcısı V diskinde yeniden eğitildi. Bütün ağırlıklar, bias, tahmin olasılıkları, sınıf kararları ve F1 sonuçları P56 ile birebir aynı çıktı.
- Model: 262.144 özellik + bias, token unigram/bigram hash özellikleri, 200 Adam adımı, öğrenme oranı 0,05, L2=0,001. Parametre ve adım bütçesi eşit; toplam hesaplama maliyeti eşit değil.
- BPE modelleri, tokenizer, A2/A3 veya eşikler yeniden eğitilmedi. Kapalı TEST açılmadı. Bu önceden görülmüş değerlendirme, bağımsız yeni doğruluk testi değildir. Macro-F1 morfolojik doğruluk ölçüsü değildir.

## Ölçüm ayrıntıları

İlk kodlama: sabit 14 metin birer kez; disk/işletim sistemi önbelleğinin soğuk olduğu iddia edilmez. Sıcak ölçüm: aynı metinlerde iki ek tur, toplam 28 kodlama. Zamanlayıcı yalnız encode/decode çağrısını kapsar; sonuç doğrulaması ve bellek sorguları dışarıdadır. Python başlatma süresi yükleme süresine dahil değildir.
Bellek: çalışan ölçüm süreci ve tüm alt süreçlerin o anki working set toplamı. Paylaşılan sayfalar birden çok kez sayılabilir; eşzamanlı tepe bellek ölçümü değildir. Sınıflandırıcı eğitiminin belleği/tokenizasyon önbellek dosyaları tokenizer bellek tablosuna katılmadı. Aynı kapsam eski P56'nın düzeltilmiş resource-audit-v2 kayıtlarında da kullanılmıştır.

| Kol | İlk kodlama: üç ayrı koşu (sn) | Toplam RSS: üç ayrı koşu (MiB) | Süreç sayıları |
|---|---|---|---|
| P21 (bugün yeniden) | 63,849 / 63,317 / 62,865 | 597,43 / 597,01 / 597,15 | 4 / 4 / 4 |
| TürkTokenizer P78 | 66,246 / 66,313 / 66,157 | 190,40 / 187,09 / 190,00 | 3 / 3 / 3 |
| Standart BPE | 0,021 / 0,011 / 0,010 | 25,73 / 25,89 / 25,93 | 1 / 1 / 1 |
| Paketin küçük BPE’si | 0,020 / 0,020 / 0,021 | 19,06 / 19,12 / 18,98 | 1 / 1 / 1 |

## Kayıtlar

- protocol-v1.json ve protocol-v2.json: önceden sabitlenmiş yöntem, veri/kod özetleri ve Python ortamı düzeltmesi. İlk başlatıcı eski P21'i temel Python ile açarken NumPy eksikliği yüzünden durdu; ölçüm üretmedi. Hata günlüğü korundu; bütün resmi koşular mevcut P56 venv'iyle çalıştı.
- summary.json: makine tarafından okunabilir özet ve bütün oranlar.
- results/benchmark-*.json: 12 ayrı süreçte ham süreler ve süreç ağacı bellek örnekleri.
- results/lengths-v1.json: 84 güncel tam sonuç/ID kontrolü ve token toplamları.
- results/task-results-v1.json, results/task-predictions-v1.json ve classifiers/: yeni eğitimlerin sonuçları.
- data/setup.json: değişmeyen P78 ikilisi, önceki regresyon ve yalnız doğrulama tekrarlarını kaldıran köprü dönüşümleri.
- results/final-protection.json ve release-receipt.json: eski kaynak/sonuç korumaları ve P80 dosya kimlikleri.

P56, P69–P79, donmuş P21 ve koruma altındaki C kaynakları değiştirilmedi. Public turktokenizer.load_selected halen aynı kararlı giriştir. P80, seçilen P78 deney motorunun karşılaştırma kaydıdır.
