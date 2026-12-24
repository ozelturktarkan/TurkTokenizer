# P284 · “Çok” sözcüğünün kapsamı

15 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Örnekleri karşılaştır](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**Sağdaki sözcüğün türü, “çok”un neyi etkilediğini tek başına göstermiyor.** [P256’nın beş örneğinde](../p256_cok_review/SONUC.md) P185 ve P249, “çok” için zarfı ve sağdaki sözcük için aynı ad yolunu önerdi. Beşinde de sağ yol kaynakla uyuşuyor. Buna karşılık beş ifadenin yapısı farklı.

| Örnek | Bağlamda aranacak işaret | Kayıtlı karar |
|---|---|---|
| çok yüzyıllar önce | Süreyi oluşturan zaman birimlerinin miktarı | DEV · kaynak DET, öneri ADV |
| çok radikalleştirici bir güç | “Bir güç”ü niteleyen ifadenin derecesi | DEV · kaynak DET, öneri ADV |
| yönlerinden çok Kral ve heyeti | Karşılaştırılan iki konu | DEV · kaynak ADJ, öneri ADV |
| çekmekten çok dürbünle | Birbirine tercih edilen iki etkinlik | CALIB · ADV uyumlu |
| çok taciz ediyorlar | “Taciz etmek” birleşik yükleminin sıklığı veya derecesi | CALIB · ADV uyumlu |

İlk örnek miktar okumasını güçlü biçimde destekliyor. Sonraki iki DEV örneğinde kaynak etiketini yeniden incelemek yararlı. Üçü de eski ölçümde uyuşmazlık olarak kaldı. CALIB’deki iki uyumlu örneğin puanı 0,680189 ve 0,672105. Üç uyuşmazlığın en düşüğü 0,722097. Aynı grupta eşiği yükseltmek iki doğru örneği koruyarak üç uyuşmazlığı gideremiyor.

## Eski kararların izi

- [P250’deki](../p250_regression/SONUC.md) 65 “çok” adresinin tümü P185’te BPE idi. P249 bunların 55’ini kaynakla uyumlu, 10’unu uyuşmaz olarak kabul etti. P251’de 65’i de BPE’ye döndü. [P255](../p255_cok_right_pos/INCELEME.md) aynı adreslerde 41 uyumlu kabul, 3 uyuşmazlık ve 21 BPE bıraktı. Böylece P249’a göre yedi uyuşmazlık önlendi, 14 uyumlu kabul de kaybedildi. P254 ile P255 arasında kabul değişmedi.
- [Desen kayıtları](DESENLER.md) altısı P258’de de var. “Çok paraleldirler”, “çok popüler” ve “çok üzerinde” konumlarında P21’in DET eğitim hedefi P23 deneyinde ADV olmuştu. P21 iç seçicisinin kayıtlı önerisi üçünde de ADV. Bu üçü P258’deki dokuz kaynak incelemesinin içinde. Aynı konumu iki bağımsız kanıt saymadım. “Çok yakışıklı” karşı örneğinde kaynak ADV iken iç seçici DET önerdi.
- [Desen kayıtları](DESENLER.md) “ne anlattığından çok” ifadesi aynı belgede iki yerde geçiyor. İkisinde de A3 zarf önerdi. 0,881807 eşiğinde ilk puan 0,909358 ile kabule, ikinci puan 0,876331 ile BPE’ye gitti. Farkın hangi bağlam özelliğinden kaynaklandığı bu arşivle belirlenemiyor.

## Hangi kayıtları birleştirdik?

| Ayrım | Konum | Kapsam |
|---|---:|---|
| P21 iç TRAIN | 1.261 | 1.225 P257 konumu ve 36 eksik özellik kaydı |
| P21 iç değerlendirme | 166 | 160 P258 konumu ve altı ayrı P21 arşiv kaydı |
| CALIB | 154 | 72 ortak öneri ve 82 ek tanı konumu |
| DEV | 129 | 53 kaynakla uyumlu kabul, 3 uyuşmazlık ve 73 BPE |
| P55 gerçek metinler | 29 | 13 tam uyuşma, 11 öneri uyumlu BPE ve 5 öneri farklı BPE |
| **Toplam** | **1.739** | **101 eski adres ve 1.638 ek adres** |

[Desen kayıtları](DESENLER.md) 14.320 arama kaydı ve 28 kart içeriyor. Önceki [Desen kayıtları](DESENLER.md) aynen izlenebilir. [P283A](../p283a_early_archive/SONUC.md) ve [P283](../p283_morphology_archive/SONUC.md) dosyaları korundu. Aynı cümlenin farklı adreslerdeki tekrarları bağımsız kanıt sayılmamalı.

**İç değerlendirme.** P21’in tam eğitiminde 1.427 “çok” hedefi var. P253’te komşu özellikleri eksik olan 42 konum [P257’nin 1.385 konumuna](../p257_cok_plural/INCELEME.md) girmedi. Bu 42’nin altısı iç değerlendirme grubunda. “Nedenleri çok” bu altıdan biri. Kayıtlı iç seçici altı konumun üçünde kaynakla uyuşuyor. Bu satırları [P258’in](../p258_cok_inner_review/SONUC.md) 141/160 sonucuna katmadım.

**P258.** 19 uyuşmazlığın tamamında kaynak yolu A1’de var. Ajan yorumuna göre dört konum seçici hatası adayı, dokuzunda kaynak etiketi incelemeye açık, altısında tür, kalıp veya sınır kararı açık. “Çok şeyler” iki kez alıntılanmış. P258’in tekrarlanan bölümleri ayıran eski sayımı 137/155. Bu bölümde yalnız iç A3 önerileri incelendi. A2 kabulü çıkarılmadı.

**P255 ve P256.** TRAIN’de eşiği geçen 674 konum P257’nin içindedir. P257’nin 828 konumunda hedef için ortak zarf koşulu sağlandı. Sağdaki ortak ad yolunun son olayı çoğul olan 14 örneğin tamamında hedef DET ve hiçbirinde ortak zarf koşulu yok. CALIB’de 72 ortak önerinin 34’ü, ayrı 82 tanı konumunun 22’si önceki eşiği geçti. Ek tanı kararları kabul sayılmadı. P256 aşama filtresi beş temel örnek ile 60 TRAIN ve beş ek CALIB destek kaydını gösterir. P255 için raporu onarılan tamamlanmış kayıt kullanıldı.

## Görülmemiş sağ sözcük

[Desen kayıtları](DESENLER.md) iç eğitimde aynı ikilinin görüldüğü örneklerde “çok” önerisi 103/110, yalnız sağ biçim görüldüğünde 27/35, sağ biçim de görülmediğinde 11/15 kez kaynakla uyuşuyor. Son 15’te sağ sözcüğün kendi yolu da 11 kez uyuşuyor. İki sözcüğün birlikte uyuştuğu konum sayısı 10. “Kayıtdışı” için sağdaki kaynak yolu adaylar arasında yok. Bu durum “çok”un aday eksikliği olarak kaydedilmedi.

“Çok” iç eğitimde mevcut. Sağ biçimin görülmemesi kökün de görülmediğini göstermiyor. Tam P21 bu örnekleri gördü. Bu sonuç yeni sözcük başarısı ölçümü olarak kullanılamaz.

## Kayıtları okuma

- Konumlar (yerel kayıt) kaynak cümle kimliği ve sıfırdan başlayan sözcük sırasıyla eşlendi. Ham biçim, metin aralığı ve eldeki birim bilgileri denetlendi. P55’te belge sırası ve birim adresi ayrı tutuldu. Kısa bağlamdaki başlangıç ve bitiş konumları ile belgede kayıtlı aralık birbirinden ayrıldı.
- Yorumlar (yerel kayıt) beş P256, 160 P258 ve 29 P55 konumunu kapsıyor. P55’in yeni yorumları sonuçları gördükten sonra yazıldı. Hepsi ajan taslağı. P55’te eski ajan hedefi her konumda ADV idi. P21 “pek çok” geçen üç ifadede ve “çok sayıda” için DET, “çok şey” için ADJ önerdi. Bu beş farklı öneride A1’in ajan yolunu içerip içermediği ayrıca doğrulanmadı.
- [Kartlarda](desenler.json) D09 ana dizin, D25–D28 farklı sorulara ayrılan alt kümeler. Aynı konum birkaç kartta görünebilir. DEV’deki kayıtlar tekrar incelenmiş geliştirme verisi. Hiçbir yorum eğitim etiketine dönüştürülmedi.

Kararlı P21, aday, sözlük, eşik ve model dosyaları korundu. Eğitim ve yeni model puanlaması yapılmadı. Kapalı TEST açılmadı. Çalıştırılacak paket yok.

## P285 önerisi

D08’deki “geri vokal” kalıbını P246–P251’deki kayıtlı konumlara bağla. “Geri” ile “vokal”in seçim ve kabul kararlarını ayrı izle. Hedefteki kazanım ve hedef dışındaki gerilemeleri P250 adresleri üzerinden karşılaştır. P284’te olduğu gibi aynı kararı ikinci kez sayma.
