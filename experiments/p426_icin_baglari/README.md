# P426 · “İçin” bağlantıları

[Başlatıcı](BASLAT.cmd) · [Yöntem](YONTEM.md) · Adresler (yerel kayıt) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık makbuzu](preparation.json)

P149 gereği kullanıcı **BASLAT.cmd** dosyasını çalıştırır. Yerel CPU ve projenin kayıtlı Python ortamı kullanılır. Hazırlığı yeniden çalıştırmaya gerek yok.

[P425 incelemesinde](../p425_baglac_kapsami/KOSU-INCELEMESI.md) “dışa yansıtmadıkları için başlarına bir iş gelmemişti” cümlesindeki **için → başlarına** bağı yanıltıcı bulundu. Sol uçtaki “için” için hem ilgeç hem de “iç” kökünden ilgi eki adayları mevcut. Bu bağın neden bildirilen bir bağlamda askıya alınıp alınamayacağını araştırıyoruz.

P425’te sol ucu “için” olan 143 bağlantıyı topluca inceliyoruz. Bunlar 141 farklı cümle içeriğine ve 36 belgeye ait. P424’te tamamında eşgüdüm engeli var. P425’in bu engeli kaldırdığı koşullu hesapta 128 varsayım açık, 15’i askıda. Deney yalnız bu koşullu sonuçları karşılaştırır. Tüm TRAIN’deki “için” kullanımlarının sayısı bu 143 bağlantıyla sınırlı değildir.

## Koşu ve dosyalar

İlerleme her 40 kayıtta ve son kayıtta bildirilir. 143 hedef ve iki koruma kontrolü 145 kayıt oluşturur. Beş kurma örnek ayrıca değerlendirilir. Aynı hazırlıkla tamamlanmış koşu varsa kayıtlar makbuzdan doğrulanır.

| Dosya | İçerik |
|---|---|
| status.json ve runs/<kimlik>/run.log | Durum, ilerleme ve hata kaydı |
| SONUC.md | Yöntemler, önceki kararlar ve yeni askılar |
| inceleme.tsv | 143 bağlantının her biri için önceki sözcük, öbek, biçim, beş karar ve cümle |
| baglar.jsonl | Hedefler ve iki doğal kontrolün aday izleri |
| kontroller.json | Kurma örneklerde olası okumalar |
| karsilastirma.json | Kararlar, aday anahtarları, kontrol değerlendirmeleri |
| result.json ve receipt.json | Sayımlar, hazırlık kimliği ve çıktı özetleri |

Tamamlanan koşu LATEST_COMPLETE.txt ile gösterilir. P21, eğitim etiketleri, A2/A3 ve önceki kararlar korunur. Yeni aday üretimi, eğitim ve kapalı TEST yok.
