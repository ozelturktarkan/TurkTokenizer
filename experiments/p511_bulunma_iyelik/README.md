# P511 · Bulunma hâlinde iyelik kişisi

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tek koşu yerel CPU’da çalışır. [P510 incelemesindeki](../p510_kok_siniri_cekim/KOSU-INCELEMESI.md) sözcükleri, kayıtlı adayları ve ham TRAIN cümlelerini kullanır. Ağ bağlantısı gerekmez.

“Senin başkanlığında” ve “onun başkanlığında” aynı biçimle bitebilir. P511, çevredeki sözcüklerden hangi kişi için ipucu bulunduğunu kaydeder. Bütün eski seçimler ve adaylar yerinde kalır.

| Grup | Konum | Kayıtlı doğru seçim |
|---|---:|---:|
| Bulunma, iki -ki örneği dâhil | 19 | 2 |
| Diğer kişi çiftleri | 212 | 23 |
| Kişi çifti olmayanlar | 576 | 44 |
| Toplam | 807 | 69 |

19 konumun başlangıç tablosu (yerel kayıt) · [Yöntem](YONTEM.md) · Ajanın bağlam notları (yerel kayıt)

## Koşuyu izleme

- `status.json` aşamayı, `runs/<koşu>/run.log` günlüğü gösterir.
- Koşu sonunda `SONUC.md` içinden 19 örneğe, 212 karşılaştırmaya, 231 konumun birleşimine, 69 korumaya ve değişikliklere ulaşılır. Tablolarda konum adresi, cümle, gerekçe, kişi ve özgün anahtarlar bulunur.
- Aynı hazırlıkla tekrar açılırsa tamamlanmış taramanın kayıtları kullanılır. Sonuç makbuzu varsa denetim yapılır. Tamamlanınca “P511 bitti” demen yeterli.

P21 ve 345.127 kimlik sabit. Eğitim, kalibrasyon, üretime aktarma veya kapalı TEST kullanımı yok. İç geliştirme deneyi.
