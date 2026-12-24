# P521 · Dört dalda kök, tür, ek zinciri ve bağlam

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Üç koşul tek yerel CPU koşusunda karşılaştırılır. [Durum](status.json) ve koşu klasöründeki `run.log` ilerlemeyi gösterir. Başarıyla tamamlandığında `SONUC.md` oluşur. İzler doğrulanıp kapandıktan sonra kesinti olursa aynı başlatıcı kayıtlı izlerden devam eder.

[Deney yöntemi](YONTEM.md) · [Hazırlık makbuzu](preparation.json) · [P520 incelemesi](../p520_yinelemeli_denetim/KOSU-INCELEMESI.md)

## Hangi soruyu ölçüyoruz?

Bir dalın önerdiği kök ve ek zincirine karşı aynı sözcüğün diğer P21 adaylarını değerlendirdiğimizde kaç yanlış gerçekten düzeliyor ve kaç eski doğruyu kaybediyoruz?

| P520 E temel grubu | Konum | Doğru tek | Yanlış tek | Ölçülemeyen tek |
|---|---:|---:|---:|---:|
| K02.2 · Tür adı | 7.409 | 3.554 | 865 | 12 |
| K16.2 · Gelecek sıfat-fiili | 1.195 | 478 | 562 | 3 |
| K15.3 · Niteleyen -CA | 1.370 | 35 | 397 | 16 |
| K04.2 · Yalın iyelikli baş | 1.639 | 971 | 368 | 6 |
| **Toplam** | **11.613** | **5.038** | **2.192** | **37** |

Kalan 4.346 ana konumun 4.335’inde çoklu öneri, 11’inde çelişki var. 100 eski çelişki (yerel kayıt) ayrıca izleniyor. Bu 11 konum iki listede de bulunuyor. Tüm 295.907 uygun konumda P520 E yeniden hesaplanıyor. Ana grup dışındaki 284.294 kararın değişmemesi denetleniyor.

## Sonuçları nasıl okuyacağız?

- **E** önceki koşuyu adres ve tam aday anahtarı düzeyinde yeniden üretir.
- **Dar** yalnız güçlü ve tek bir rakip varsa yeni yol önerir. Eski doğrulardan kayıp yaşanıp yaşanmadığı açıkça ölçülür.
- **Geniş** daha zayıf kanıtları da sınar. Bazı tek önerileri erteleyebilir. Yanlış bir önerinin ertelenmesi doğru çözüm kazanımı sayılmaz.
- `koruma_5038.tsv` eski doğruların tümünü, `celiski_100.tsv` çelişkileri ve `degisimler.tsv` en az bir koşulda değişen adresleri içerir. Çelişkilere seçim dayatılmaz.
- `ana_11613.tsv` her ana konumda bağlamı, adayları ve gerekçeleri verir. `dallar.tsv` her dalın, `kosullar.tsv` tüm alanın, ana grubun ve kalan konumların karşılaştırmasını verir.

Gruplar P520 sonuçları görüldükten sonra belirlendi. Bu bir iç TRAIN denetimi ve ajan taslağıdır. Gerçek doğruluk ve genelleme için bağımsız veri gerekir. P21, önceki seçimler, etiketler ve modeller değiştirilmez. Ağ isteği, eğitim, kalibrasyon veya kapalı TEST kullanımı yok.
