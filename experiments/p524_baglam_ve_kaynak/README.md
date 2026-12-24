# P524 · Yedi uyuşmazlık ve yedi “tarihi” kullanımı

**[BASLAT.cmd](BASLAT.cmd)** dosyasını çalıştır. Yerel CPU’da tek koşu P523’ün dar kanıtını, ek bağlamını ve yeni ortak kuralı karşılaştırır. İlerleme [status.json](status.json) ve koşu dizinindeki `run.log` dosyasına yazılır. Doğrulama tamamlanınca bu klasörde `SONUC.md` oluşur.

[P523 incelemesi](../p523_kayip_ve_koruma/KOSU-INCELEMESI.md) · [Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json)

| Ölçüm grubu | Konum | İzlenen ayrım |
|---|---:|---|
| Önceki yedi uyuşmazlık | 7 | Çokça, aynı, Sıkça, aktarım, bağım, resmi ve ehli |
| “tarihi / Tarihi / TARİHİ” | 7 | Üç iyelik kontrolü ve dört olası sıfat |
| Koruma | 1.022 | Önceki iki koşulun aynı doğru yolu seçtiği diğer konumlar |
| Toplam | 1.036 | P521 dar yolunun P520 E’den ayrıldığı bütün konumlar |

P523 ek bağlamının kaybettiği “çokça” ve “aynı” ilk yedilidedir. Önceki 991 eşleşmenin diğer 989’u koruma grubundadır. Durumları ayrı raporlanır. Asıl başarı ölçüsü kaynakla tam yol uyumudur. 14 konumda önceki ajan taslağıyla uyuşma ayrı gösterilir. Sekiz olası etiket uyuşmazlığı kesinleşmiş etiket hatası sayılmaz.

## Sonuçları okurken

- `odak_14.tsv`, `acik_7.tsv`, `tarihi_7.tsv` ve `aday_etiket_8.tsv` bağlamı, özgün referansı, önceki taslağı, kararları ve dayanakları taşır.
- `koruma_1022.tsv`, `eski_991.tsv`, `kaynak_incelemesi_26.tsv`, `risk_17.tsv` ve `celiski_100.tsv` kontrol tablolarıdır. Bir konum farklı kontrol listelerinde bulunabilir.
- `degisimler.tsv` yeni kuralın P523 dar kanıtından ayrıldığı tüm konumları gösterir. Kayıplar raporda kalır. `kosullar.tsv` ve `dallar.tsv` toplu karşılaştırmayı verir.
- Karar izleri, girdi kaydı, kontrol kaydı, JSON sonucu ve Markdown raporuyla birlikte 17 çıktı koşu makbuzuna bağlanır. Tarama kapandıktan sonra raporlama kesilirse başlatıcı aynı hazırlık ve doğrulanmış izlerle devam eder.

295.907 uygun TRAIN konumu kontrol edilir. Bu bir geliştirme incelemesidir. Ağ sorgusu, eğitim, kalibrasyon, model seçimi, P21 değişikliği ve kapalı TEST kullanımı yoktur.
