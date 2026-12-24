# P515 · İkinci tekil iyelikte uzak bağ

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tüm gruplar yerel CPU’da aynı koşuda incelenir. Eğitim ve ağ sorgusu yok.

[P514’te](../p514_iyelik_train_aktarimi/KOSU-INCELEMESI.md) dokuz uyumun tamamında “senin” hemen soldaydı. “Senin ne demek istediğini ben anladım” örneğinde ise karar ertelendi. P515, zamirle hedef arasındaki sözcükleri ve aday çözümlemelerini birlikte değerlendirecek.

| Ana grup | Konum | Neye bakacağız? |
|---|---:|---|
| Kaynakla uyuşmayanlar | 8 | İlgi hâli, iç iyelik, özel ad ve öbek kanıtını kaynak çözümüyle karşılaştıracağız. |
| Ertelenenler | 126 | Uzak zamirden kaç yeni bağ kuruluyor ve hangi engeller sürüyor? |
| Önceki uyumlar | 9 | P14’te düzeltilen dokuz “senin” bağlantısı korundu mu? |

16.726 üçüncü tekil konumu ters yön kontrolüdür. Ana ölçüm dışında önceden öneri almış 140 adres ve içlerindeki dokuz eski doğru seçim ayrıca izlenir. P514’te dışarıda tutulan 807 konum bu koşuda da dışarıda kalır.

## Sonuçları okuma

- `status.json` aşamayı, `runs/<koşu>/run.log` günlüğü gösterir. Tamamlandığında `SONUC.md` üzerinden tablolara ulaşabilirsin.
- `ana_143.tsv` ana grubun tamamını içerir. `uyusmazlik_8.tsv`, `erteleme_126.tsv` ve `koruma_9.tsv` aynı adreslerin ayrımlarıdır.
- `ucuncu_16726.tsv` ve `ana_disi_140.tsv` karşılaştırma tablolarıdır. `yeni_oneriler.tsv` yalnız yeni önerileri içerir. “Dış erteleme” satırları ana başarı hesabının dışında tutulur.
- `previous` P514’ü, `loose` basit karşılaştırmayı, `signal` yeni kuralın ham işaretini ve `person` birleşik sonucu gösterir. `gap` araya giren sözcük sayısıdır. Bitişikse sıfır, pencere içinde “senin” yoksa boştur.

Tam tarama kaydedilmişse aynı başlatıcı `tarama.json` dosyasını doğrulayıp rapora geçer. Tamamlanmış koşu yeniden başlatıldığında yalnız kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · Önceki 143 adres (yerel kayıt) · [P21](../early/P021/README-STABLE.md) · Eğitim kararı (yerel kayıt)
