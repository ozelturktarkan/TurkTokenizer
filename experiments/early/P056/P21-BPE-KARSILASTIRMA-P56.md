# P56 — TürkTokenizer P21 / byte-BPE kullanım karşılaştırması

Bu küçük duygu sınıflandırma deneyinde P21 ile standart byte-BPE arasında güvenilir görev üstünlüğü gösterilemedi.

P21 modeli, A1/A2/A3, kabul eşikleri, 345.127 ID ve fallback değiştirilmedi. Eğitilenler ayrı BPE karşılaştırıcısı ile onu/P21’i tüketen küçük duygu sınıflandırıcılarıdır. Bu bir büyük dil modeli eğitimi veya morfolojik doğruluk ölçümü değildir.

## Gerçek görev: kısa film yorumlarında duygu

Film bazında ayrı 1209 eğitim filmi / 300 değerlendirme filmi. 1.600 eğitim yorumu (800/800), 400 değerlendirme yorumu (200/200). Puanı en çok 2 olanlar olumsuz, en az 4 olanlar olumlu; orta puanlar dışarıda. 8–80 sözcüklük yorumlar özgün biçimiyle kullanıldı. Puanlar ayrı insan duygu doğrulaması değildir.

| Yöntem | Ortalama macro-F1 | Ortalama accuracy | Ortalama log-loss |
|---|---:|---:|---:|
| P21 hibrit | %80.75 | %80.75 | 0.5196 |
| Standart byte-BPE | %79.08 | %79.08 | 0.5619 |
| P21 içindeki saf BPE | %80.33 | %80.33 | 0.5134 |

Birincil fark **P21 − standart BPE: +1.66 yüzde puan macro-F1**. Film kümeleriyle eşli bootstrap %95 aralığı **[-2.56, +5.89]**. 2.000 yeniden örnekleme, üç hash tohumunun tamamının ortalaması; en iyi koşu seçilmedi.

Her kolda 262.145 parametreli aynı lojistik sınıflandırıcı, token unigram/bigramları, aynı normalizasyon ve aynı 200 tam veri güncellemesi kullanıldı. Hash tohumları 5601/5602/5603, öğrenme hızı 0,05, L2=0,001; değerlendirmeye göre ayar yok. Parametre ve güncelleme sayısı eşit. Sparse işlem sayısı ve duvar süresi aynı değildir; bu yüzden tam FLOP eşitliği iddiası yok.

| Yöntem | Üç koşu macro-F1 | Ortalama eğitim süresi |
|---|---|---:|
| P21 hibrit | %81.25 / %80.25 / %80.75 | 2.702 s |
| Standart byte-BPE | %78.75 / %79.50 / %79.00 | 2.688 s |
| P21 içindeki saf BPE | %80.00 / %80.00 / %81.00 | 2.699 s |

Tüketici modelinin veri kapsamını anlamak için şu betimleyici sayılar da saklandı. Eğitimde görünmeyen ID, tokenizer’ın tanımsız ID ürettiği anlamına gelmez; yalnız 1.600 yorumluk sınıflandırıcı eğitiminde o ID’nin yer almadığını gösterir.

| Yöntem | 400 yorumdaki token sayısı | Eğitimde görülmeyen tokenların oluşum payı |
|---|---:|---:|
| P21 hibrit | 37,191 | %1.21 |
| Standart byte-BPE | 16,957 | %5.64 |
| P21 içindeki saf BPE | 37,710 | %0.06 |

## Aynı 84 metinde dizi uzunluğu

75,126 UTF-8 baytı ve 69,239 karakterin tamamı sayıldı. Boşluk, noktalama, kod ve URL dahil; sözcük doğruluk yüzdesiyle karıştırılmaz. P21 tokenları P55 kayıtlarından okundu. BPE kollarının her ikisinde 84/84 geri dönüş doğrulandı.

| Alan | P21 token | Standart BPE token | İç BPE token | P21 / standart farkı |
|---|---:|---:|---:|---:|
| Sıradan Türkçe | 4,119 | 2,172 | 4,344 | +89.64% |
| Sohbet | 4,166 | 2,268 | 4,146 | +83.69% |
| Teknik metin | 4,623 | 2,659 | 4,710 | +73.86% |
| Özel ad / marka | 5,315 | 2,900 | 5,464 | +83.28% |
| Yabancı sözcük | 4,809 | 2,471 | 4,904 | +94.62% |
| Kod / URL | 5,940 | 3,643 | 5,999 | +63.05% |
| Bileşik sözcük | 4,201 | 2,197 | 4,403 | +91.22% |
| TOPLAM | 33,173 | 18,310 | 33,970 | +81.17% |

Standart BPE’nin hedefi 32.000, oluşan sözlüğü **26,930** token. Önceden belirlenmiş min_frequency=2 nedeniyle daha az token oluştu; sonucu görünce sözlük büyütülmedi. 12,090 TRAIN metni ve 1,220,026 baytta eğitildi. 84 metin ve yeni görev EVAL metinleri eğitimde yok. P21 içindeki 2.304 parçalı BPE ek tanı koludur; güncel genel amaçlı BPE yerine geçirilmez.

## Süre ve bellek

Her alanın ilk iki belgesi: 14 metin, bir tam ısınma, iki zamanlı geçiş. Aşağıdaki encode/decode toplamları aynı 28 çağrıya aittir. P21 kurulmuş beta API’si ve alt süreç iletişimi dahil; diğer kollar yerel Python API üzerinden çalışır. Bu dağıtılan uygulamaların maliyetidir, saf algoritmaların eşit dilde hız karşılaştırması değildir.

| Yöntem | Yükleme | Encode toplamı | Decode toplamı | İşlem sonrası çalışma kümesi |
|---|---:|---:|---:|---:|
| P21 hibrit | 8.448 s | 3.2289 s | 0.0167 s | 597.7 MiB |
| Standart byte-BPE | 0.103 s | 0.0124 s | 0.0024 s | 26.4 MiB |
| P21 içindeki saf BPE | 0.008 s | 0.0392 s | 0.0032 s | 19.9 MiB |

Bu ölçümde P21 encode süresi standart byte-BPE’nin yaklaşık **260 katı**. Bu oran ısınmış, tekrarlanan metinlerin oranıdır; P21’in aday/özellik önbelleklerinden yararlanır. P21 zamanlı çağrılarındaki bütün ID’ler eski P55 çıktılarıyla aynı. Yükleme ölçümü yorumlayıcı açılışını içermez. Bellek, bütün alt süreçleri kapsayan çalışma kümesi snapshot’ıdır; paylaşılan sayfalar birden fazla sayılabilir ve bu bir tepe bellek testi değildir.

| Yöntem | Taze örnekte 14 metnin ilk encode toplamı | Decode toplamı |
|---|---:|---:|
| P21 hibrit | 54.2278 s | 0.0079 s |
| Standart byte-BPE | 0.0103 s | 0.0013 s |
| P21 içindeki saf BPE | 0.0194 s | 0.0017 s |

İlk kaynak ölçümünde Windows venv başlatıcısı sayılmış, onun açtığı asıl Python süreci atlanmıştı. `benchmark-*.json` içindeki özgün bellek alanları korunmuş ama eksik kabul edilmiştir. Tablodaki bellek sayıları `resource-audit-v2-*.json` dosyalarından, süreç ağacının tüm altları sayılarak alındı. Bu mekanik düzeltme ile ilk-karşılaşma geçişinin planı ölçümden önce `resource-audit-plan.json` dosyasına yazıldı; görev modeli/ölçütü değişmedi.

## Bu pilotun pratik sonucu

P21 çalışıyor ve bu görevde benzer sınıflandırma başarımı sağlayabiliyor. Standart BPE üzerindeki küçük nokta tahmini farkının güven aralığı sıfırı içeriyor; iç BPE’ye göre fark da kesin üstünlük göstermiyor. Daha uzun diziler, daha yavaş ön işleme ve daha büyük süreç/sözlük maliyeti birlikte düşünüldüğünde bu deney, P21’i genel amaçlı ana tokenizer olarak seçmenin ek maliyetini doğrulamadı. Bu sonuç morfolojinin başka görevlerde işe yaramayacağını söylemez; P21’in dilsel bilgisini ek özellik olarak kullanmak henüz sınanmamış bir sonraki hipotezdir. Bu raporla seçili paket otomatik değiştirilmez.

512 boyut / FP16 tek giriş embedding tablosunun teorik boyutu: P21 hibrit 337.04 MiB, Standart byte-BPE 26.30 MiB, P21 içindeki saf BPE 2.25 MiB. Bu tablolar deneyde ayrılmadı; optimizer, çıktı katmanı ve aktivasyonlar dahil değildir. Deneydeki hash sınıflandırıcısı her üç kolda eşit parametre kullanır.

## Bulguyu kullanırken

- Sonuç kısa, belirgin olumlu/olumsuz film yorumlarına ve bu küçük sınıflandırıcıya aittir. Sohbet, teknik görev, NER, çeviri ve üretken dil modeli başarımını kanıtlamaz.
- P21 sözlük, dilbilgisi ve önceden eğitilmiş bağlamsal seçici kullanır; BPE yalnız ham TRAIN metniyle öğrenir. Kaynak geçmişi eşit değildir. Bu karşılaştırma kullanılabilir bileşenlerin etkisini ölçer; saf morfoloji nedensel etkisini ayırmaz.
- Aynı film iki bölüme girmiyor. Normalize tam eşleşme ve beş sözcüklük shingle Jaccard ≥0,8 denetimi yapıldı. Seçim sırasında 9 örtüşen/yakın kopya aday elendi. Bu yöntem tüm anlamsal benzerlikleri veya bilinmeyen geçmiş verileri dışladığını iddia etmez; eski kapalı TEST açılmadı.
- P55 kök–ek taslakları yeni görevin etiketi olarak kullanılmadı. %90 morfolojik kapsam hedefi bu deneyin ölçütü değildir.
- Tam cümle bağlamını kullanan P21 için naif sonraki-token başarımı raporlanmadı. Böyle bir deneyde gelecekteki metnin token seçimine etkisi ayrıca ele alınmalı.

## Kaynaklar ve yeniden üretim

[BeyazPerde veri kümesi](https://github.com/turkish-nlp-suite/BeyazPerde-Movie-Reviews), [Duygu Altinok, ACL 2023](https://aclanthology.org/2023.acl-long.768/). Kaynak sürümü 45460101c35d77ce1dc8723ac42bdb0fc3f860a7; kaynak README ve lisans yerelde korundu.

[BPE eğitim belgesi](https://huggingface.co/docs/tokenizers/main/api/trainers) ve [Tokenization Is More Than Compression](https://aclanthology.org/2024.emnlp-main.40/) yöntem seçiminde kullanıldı; yukarıdaki sayılar yerel ölçümdür.

Deney planı `training_controls/architecture_p56/PROTOCOL.md`; veri ve kod mühürleri `results_architecture_p56/data-freeze.json` / `execution-freeze.json`. Görev sonuçları `task-results.json`, belge sayımları `lengths.json`, zaman/bellek ham ölçümleri `benchmark-*.json` ve `resource-audit-v2-*.json`. Model/eşik değiştirerek bu değerlendirme sonucunu iyileştirme denemesi yapılmadı.
