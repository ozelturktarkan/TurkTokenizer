# P130 — Donmuş P129 plain üzerinde aday morfolojisi + YÖNT

Durum: **COMPLETE / mühendislik PASS**.

**Geliştirme verisindeki mekanizma sinyali: DESTEKLENMEDİ.**

Aynı üç P129 plain checkpoint, LoRA dahil donmuş. Yeni adaptör ve bozulmuş yan bilgi kontrolü aynı ek eğitim bütçesini kullanır. Plain yeniden eğitilmedi.

| Koşul | IID | Yeni sözcük | Yeni sıra | Üç cümle | OOD | OOD yanlış/karar | OOD NLL |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain | 99.9444% | 99.3333% | 99.9444% | 99.5000% | 99.5926% | 44/10800 | 0.021583 |
| graph | 99.9722% | 99.3611% | 100.0000% | 99.4167% | 99.5926% | 44/10800 | 0.022247 |
| scrambled | 99.9444% | 99.3611% | 100.0000% | 99.3889% | 99.5833% | 45/10800 | 0.024065 |

## Eşleştirilmiş karşılaştırmalar

- graph − plain: +0.0000 yüzde puan; %97,5 aralık [-0.1019, +0.1019]. Üç tohum: +0.0000, +0.1389, -0.1389 puan.
  Düzeltilen/bozulan OOD kararları: {'12911': {'fixed': 3, 'broken': 3}, '12923': {'fixed': 9, 'broken': 4}, '12937': {'fixed': 1, 'broken': 6}}
- graph − scrambled: +0.0093 yüzde puan; %97,5 aralık [-0.0926, +0.1111]. Üç tohum: +0.0556, +0.0278, -0.0556 puan.
  Düzeltilen/bozulan OOD kararları: {'12911': {'fixed': 5, 'broken': 3}, '12923': {'fixed': 4, 'broken': 3}, '12937': {'fixed': 4, 'broken': 6}}

## Süre

- plain: ek eğitim 0.00 saat; değerlendirme 12.68 dakika.
- graph: ek eğitim 4.23 saat; değerlendirme 13.29 dakika.
- scrambled: ek eğitim 4.24 saat; değerlendirme 13.33 dakika.

## Yorum

Bu veri daha önce incelenmiş, ajan yazımı sentetik P129 verisidir. Sonuç genel Türkçe anlama, bağımsız BPE üstünlüğü veya daha büyük modele eşdeğerlik kanıtı değildir. Başarı tavanı yaklaşık %99,59 plain başlangıcıdır; küçük farklar hata sayısı ve eşleştirilmiş aralıkla birlikte okunmalıdır.

Yeni adaptör aday üyeliğini ve mevcut ham skorlarını kullanır. Kontrol kolu aday paketlerini ve ilişki uçlarını birlikte başka sözcüklere taşır; aynı bilgi sayısı ve parametre bütçesi korunur. Bu kontrol bütün olası alternatif açıklamaları elemez. Qwen tokenizer ve BPE dizisi her kolda aynıdır.

NLL dört seçenek üzerinde koşullu kayıptır; tam sözlük perplexity değildir. Üç tohum üzerinden verilen hata/karar sayısı bağımsız 10.800 soru anlamına gelmez; aynı 3.600 soru üç checkpoint ile ölçülür. Bootstrap bağlam kümelerini yeniden örnekler; bütün tohum popülasyon belirsizliğini kapsamaz.

Zamanlar yerel toplam sürelerdir; native önbelleği sıfırdan üretme maliyeti dahil değildir. Checkpoint ve kaynak makbuzları release-receipt.json içindedir. P21/P129 değiştirilmedi; kapalı TEST açılmadı. Deney tamamlanınca yeni deney başlatılmaz.
