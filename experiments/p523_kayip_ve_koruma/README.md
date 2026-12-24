# P523 · Kalan 45 uyuşmazlık ve 991 eşleşme

**[BASLAT.cmd](BASLAT.cmd)** dosyasını çalıştır. Tek yerel CPU koşusu P522’nin yapı kararlarını ve iki yeni koşulu aynı 295.907 uygun TRAIN konumunda karşılaştırır. İlerleme [status.json](status.json) ve koşunun `run.log` dosyasındadır. Koşu bittiğinde bu klasörde `SONUC.md` oluşur.

[P522 incelemesi](../p522_dar_baglam_denetimi/KOSU-INCELEMESI.md) · [Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json)

## Ne ölçüyoruz?

| Dal | Kalan | İçindeki eski doğru | Korunacak |
|---|---:|---:|---:|
| K15.3 · Niteleyen -CA | 18 | 13 | 552 |
| K02.2 · Tür adı | 14 | 1 | 375 |
| K04.2 · Yalın iyelikli baş | 13 | 8 | 60 |
| K16.2 · Gelecek sıfat-fiili | 0 | 0 | 4 |
| Toplam | 45 | 22 | 991 |

P520 E’de doğruyken P521 dar koşulunda kaybedilen 22 öneri, yedi eski çoklu öneri ve 16 eski yanlış tek öneri ayrı izlenir. P522’nin yapı koşulunda 947 eski ve 44 yeni eşleşme vardı. Ek bağlamın bozduğu 63 örnek ilk 947’nin içindedir.

- **Yapı** P522’nin başlangıç kararıdır. Her cümlenin sözcük dizisi ve önceki karar izi doğrulanır.
- **Dar kanıt** özgün adaylar arasında biçimbilim ve komşu kanıtını birlikte arar.
- **Ek bağlam** dar kanıtın değiştirmediği iyelik adaylarında ilgeç öbeği ve sıralı baş varsayımını ayrıca ölçer.

## Çıktılar

`odak_45.tsv` ve `koruma_991.tsv` ayrık iki listedir. `kayip_22.tsv`, `hassas_63.tsv`, `kazanim_44.tsv` bunların alt kümeleridir. `degisimler.tsv` iki koşuldan en az birinde değişen kararları içerir. `kaynak_incelemesi.tsv` olası kaynak farklılıklarını saklar. `risk_17.tsv` ve `celiski_100.tsv` önceki kontrolleri izler.

`kosullar.tsv`, `dallar.tsv`, `izler.jsonl.gz`, `girdiler.json`, `kontroller.json`, `result.json` ve `SONUC.md` ile birlikte 16 çıktı makbuza bağlanır. Tarama kapandıktan sonra yazma kesilirse başlatıcı aynı hazırlık ve doğrulanmış izlerle raporlama aşamasından devam eder. Başka bir koşunun çıktısını kullanmaz.

İç TRAIN geliştirme incelemesidir. P21, etiketler ve model seçimleri korunur. Eğitim, kalibrasyon, ağ sorgusu ve kapalı TEST kullanımı yoktur.
