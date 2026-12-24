# P122 — Üç uzmanla doğruluk odaklı dil modeli deneyi

## Karar

Morfolojik öğretim, bu küçük modelde BPE referansının metin tahmin kaybını %0,4396 azalttı. Basit yüzey öğretimi de %0,3790 azalma sağladı. Morfolojinin yüzey kontrolüne ek kazancı %0,0608; güven aralığı sıfırı içeriyor. Morfolojiye özgü, maliyeti haklı çıkaran büyük üstünlük gösterilmedi. Önceden belirlenen başarı eşiği geçmedi.

Bu, P119'un POS ve ek işlevlerini eğitimde yardımcı hedef yapmak fikrinin pilotudur. Kök kimliği bu 90 özellikte bulunmaz. Doğrudan hibrit token dizisini, insan bölümleme doğruluğunu, soru-cevap başarısını veya 12B/27B model eşdeğerliğini ölçmez.

## Ne yapıldı?

Morfoloji uzmanı öğretmen etiketlerini ve kaynak ayrımını; temsil uzmanı nedensel Transformer, değerlendirme ve gradyan eşitliği testlerini; Muhalif kontrol kolları, veri sızıntısı, istatistik ve sonuç denetimini üstlendi.

- 7.000.128 çekirdek parametre + 17.370 yardımcı başlık parametresi.
- Türkçe metinlerle eğitilmiş aynı 26.930 BPE ID'si; yalnız deney tüketicisinde 3 özel ID.
- 12.090 TRAIN metni, 1.220.026 UTF-8 baytı; P119'dan 122.459 kabul edilmiş sözcük için 90 özellik.
- Dört kol × üç başlangıç = 12 eğitim. Her eğitim 8 dönem, 3.064 optimizer adımı ve 1.910.040 hedef token.
- Aynı başlangıç, örnek sırası, model çekirdeği ve eğitim bütçesi; toplam FLOP eşitliği iddia edilmiyor.
- Öğretmen bilgisi yalnız eğitim kaybında. Değerlendirme sırasında P119 veya yardımcı başlık çalışmadı.
- TQuAD dış geliştirme bölümünün yalnız bağlam metinleri: 72 başlık, 271 farklı paragraf, 40.750 BPE tokenı. QA etiketleri kullanılmadı.
- Bütün eğitimler tamamlanana kadar dış kalite değerlendirmesi çalıştırılmadı.

## Ölçülen sonuç

Bit/bayt, doğal metnin tahmin kaybıdır; düşük değer daha iyidir. EOS kaybı ana ölçütten ayrıldı.

| Kol | Ortalama bit/bayt | En olası sonraki token doğruluğu |
|---|---:|---:|
| BPE referansı | 2,915448 | %5,4102 |
| BPE + morfolojik öğretmen | 2,902633 | %5,4110 |
| BPE + yüzey öğretmeni | 2,904400 | %5,3930 |
| BPE + karıştırılmış öğretmen | 2,914153 | %5,4037 |

Üç sabit eğitim başlangıcına koşullu, başlık bazlı 10.000 bootstrap; üç karşılaştırma için %98,333 aralıklar:

| Morfolojinin karşılaştırıldığı kol | Göreli kayıp azalması | Güven aralığı | Olumlu başlangıç |
|---|---:|---:|---:|
| BPE | %0,4396 | [%0,3692; %0,5188] | 3/3 |
| Yüzey öğretmeni | %0,0608 | [−%0,0011; %0,1242] | 2/3 |
| Karıştırılmış öğretmen | %0,3953 | [%0,3196; %0,4502] | 3/3 |

BPE'ye karşı küçük düşüş var; benzer yararın yüzey öğretiminde de görülmesi, katkıyı özel morfolojik bilgiye bağlamamızı engelliyor. Yaklaşık %5,4 top-1, genel Türkçe anlama doğruluğu değildir. Bu küçük ve az veriyle eğitilmiş modelden büyük SLM sonucu çıkarılamaz.

## Maliyet ve kontroller

P119 öğretmen etiketlerini bir kez 204,97 saniyede üretti. Eğitim başına ortalama süre yaklaşık 117 saniye; süreç başlatma ve hazırlama ayrıca günlüklerde kayıtlı. İlk BPE eğitiminde GPU tepe ayrılmış bellek 650,15 MiB oldu. Bu eğitim belleğidir; TürkTokenizer'in native çalışma belleğiyle karıştırılmamalı.

CPU/GPU nedensellik, padding, etiketlerin girdiye sızmaması, ağırlık bağlama, mikro-batch/tam-batch gradyan eşitliği ve bütün metinlerin kayıpsız BPE dönüşü geçti. Muhalif ajan, 111 deney dosyası ve 12 dış dosyanın hashini, bütün ham sonuçları ve bootstrap aralıklarını bağımsız kodla doğruladı. Bu bağımsız ajan kontrolüdür; insan morfoloji doğrulaması değildir.

## Hatalar ve kapsam

P120, GPU'da küçük geri yayılım sırasında bellek ayıramadı; eğitim başlamadı. Kullanıcı arka uygulamaları kapatınca aynı GPU kontrolü geçti. P122, aynı mantıksal eğitim adımını küçük parçalarda hesaplayarak bellek tepesini sınırladı.

P121 hazırlığında benim kodum, adı trmor2018.train olan birleşik dosyayı proje TRAIN bölümü sandı; kapalı ayrılmış belgeleri de içeren dosyayı örtüşme taramasında okudu. Bunu saklamadık: işçi durduruldu, hazırlık INVALIDATED.json ile geçersiz sayıldı, eğitim veya kalite sonucu üretilmedi. P121'deki closed_internal_test_opened=false alanı güvenilir değildir. Bu turda kapalı kaynağın hiç açılmadığını iddia edemeyiz.

P122 yalnız önceden ayrılmış inner TRAIN kaydını kullandı. Bu kayıt TrMor TRAIN'in filtrelenmiş altkümesidir; öğretmenin bütün eğitim belgelerinin örtüşme denetimine girdiği garanti değildir. P21 seçili sürümü, P119 ve eski makbuzlar değiştirilmedi.

## Sonraki anlamlı karar

Mevcut sonuç, büyük model eşdeğerliği iddiasını desteklemiyor. Sonraki araştırma için 600 milyon parametreli ön eğitimli model üzerinde aynı BPE + standart eğitim / morfoloji / güçlü yüzey kontrolü karşılaştırması hazırlanabilir. Daha fazla farklı Türkçe eğitim metni ve birden fazla değerlendirme alanı gerekir. Bu pilot artık geliştirme kanıtıdır; bundan sonraki tasarımı yönlendirirse yeniden bağımsız sınama diye sunulamaz.

Resmi aday: https://huggingface.co/Qwen/Qwen3-0.6B-Base
Kaynak: https://github.com/TQuad/turkish-nlp-qa-dataset

## Kayıtlar

Deney: V:/TurkTokenizer/Deneyler/P122-20260923
Makbuz SHA-256: ee5a7b0cee17dbd12e09a3c1d007e4ee94dce452069cb17366c31905b36d0ff0
Ön kayıt ve düzeltme: controls/protocol.json, controls/correction-record.json
Ham sonuçlar: results/eval-*.json
İstatistik: results/quality-summary.json
P121 sapması: V:/TurkTokenizer/Deneyler/P121-20260923/INVALIDATED.json

Bütün süreçler tamamlandı. Yeni model indirilmedi; sonraki deney başlatılmadı. Otomatik döngü kapalı.

