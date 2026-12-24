# P518 · İyelikli ad ve eksiz zarf

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tek koşu yerel CPU’da çalışır. Ağ ve eğitim gerekmez.

[P517 incelemesinde](../p517_tamlayan_tek_yol/KOSU-INCELEMESI.md) solda ilgi hâli bulunsa bile sağdaki kaynak çözümü bazen eksiz zarf çıktı. “İşleminin sonunda” ile “bacağının üzerinde” bu ayrımı gösteriyor. Tek başına zarf adayının bulunması da yetersiz. Böyle bir engel 112 kişi uyumunu da kaldırır.

| Kayıtlı grup (yerel kayıt) | Konum | P518’in ölçtüğü |
|---|---:|---|
| Zarfla çelişen kişi işareti | 22 | Kaçında özgün zarf önerildi? |
| Kişi uyumu | 112 | Kaçı korundu, kaçı zarf önerisi yüzünden kayboldu? |
| Önceki erteleme | 2.205 | Kaç yeni doğru ve yanlış zarf önerildi? |
| Toplam | 2.339 | Yerel, birleşik ve geniş koşulun etkisi |

112 uyum, izlenen 1.834 uyumun içinde. Kalan 1.722 konumda karar sabit. 257 önceki doğru seçime ters düşen işaretler ayrıca sayılır. Hiçbir öneri mevcut seçime uygulanmaz.

## Kayıtlar

- `status.json` ve `runs/<koşu>/run.log` ilerlemeyi gösterir. `tarama.json` tamamlanmışsa aynı başlatıcı izleri doğrulayıp raporlamaya devam eder. Biten koşu yeniden üretilmez.
- `SONUC.md` karşılaştırmaları ve çıktı bağlantılarını içerir. `celiski_22.tsv`, `uyum_112.tsv`, `koruma_1834.tsv` ve `ertelemeler_2205.tsv` adresleri gösterir.
- `ana_2339.tsv` ve `degisimler.tsv` içinde `opening` ve `detached` başka belgelerdeki örneklerin adresleridir. `proposal` yalnız birleşik kuralın önerdiği özgün zarf anahtarıdır. Boş bir tabloda başlık kalır.

[Yöntem](YONTEM.md) · [P21](../early/P021/README-STABLE.md) · Eğitim kararı (yerel kayıt)
