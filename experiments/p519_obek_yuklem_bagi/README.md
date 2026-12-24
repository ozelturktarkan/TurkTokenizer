# P519 · Öbek sınırı ve yüklem bağlantısı

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tek koşu yerel CPU’da çalışır. Eğitim ve ağ erişimi gerekmez.

[P518 yerel karşılaştırması](../p518_iyelik_zarf_ayrimi/KOSU-INCELEMESI.md) 41 zarf uyumu verdi. 12 çelişkiyi açık bıraktı ve “gönlünce” için kaynakla uyuşmayan bir zarf önerdi. P519, aynı konumlarda yerel kuralı, öbek sınırını ve sınırla birlikte yüklem bağlantısını karşılaştırır.

| Grup | Konum | Ne ölçülüyor? |
|---|---:|---|
| Odak (yerel kayıt) | 13 | 12 açık zarf çelişkisi ile “gönlünce”nin ad yolunun durumu |
| Yerel zarf uyumları | 41 | Korunan ve kaybolan tam zarf anahtarları |
| Paneldeki kişi uyumları | 112 | Kişi işareti kaybı |
| Karşılaştırma | 2.173 | Yeni doğru ve yanlış öneriler |
| Toplam | 2.339 | Üç yöntem, aynı adresler |

112 konum önceki 1.834 kişi uyumuna dahildir. Panel dışındaki 1.722 uyum sabit. Ana gruptaki 257 eski doğru tam seçime ters düşen öneriler ayrıca sayılır.

## Kayıtlar

- `status.json` ve `runs/<koşu>/run.log` ilerlemeyi gösterir. Tarama tamamlanmışsa aynı başlatıcı `tarama.json` özetini denetleyip raporlamadan devam eder. Biten koşu yeniden üretilmez.
- `SONUC.md` sayıların ve çıktıların bağlantılarını içerir. `odak_13.tsv` içinde `old_verb` önceki ilk yüklem adayını, `verb` yeni adayı, `skipped` geçilen adayları, `predicate_keys` yeni adayın özgün yollarını gösterir.
- `zarf_41.tsv`, `uyum_112.tsv`, `koruma_1834.tsv` ve `kalan_2173.tsv` koruma ve karşılaştırma tablolarıdır. `ana_2339.tsv` bütün paneli, `degisimler.tsv` yerel öneriden ayrılan konumları gösterir. Öneriler fiziksel seçime uygulanmaz.

[Yöntem](YONTEM.md) · [Kararlı sürüm](../early/P021/README-STABLE.md) · Eğitim kararı (yerel kayıt)
