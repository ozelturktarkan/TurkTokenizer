# P513 · İyelik için ek bağlam

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Yerel CPU’da tek koşu çalışır. P512’deki 18 kaydı (yerel kayıt) ve 213 karşılaştırmayı aynı yöntemle inceler. P512’nin önbelleği kullanılır. Yeni TDK sorgusu veya eğitim yok.

| Ana grup | Konum | İncelenen soru |
|---|---:|---|
| Erteleme | 12 | Yakınlığın bulduğu kişi için başka hangi bağlam kanıtı var? |
| Bağlam kontrolü | 4 | İki zarf, bir ilgeç ve bir zamir bağlamında yanlış bağlantı riski oluşuyor mu? |
| Türetme | 2 | Kaynak yoluyla farklı tabandan türetilen adın son iki olayı ve son türü uyuşuyor mu? |

[Önceki inceleme](../p512_tamlayan_zarf_bagi/KOSU-INCELEMESI.md) · [Yöntem](YONTEM.md) · Ajan notları (yerel kayıt)

## İzleme ve sonuçlar

`status.json` son aşamayı, `runs/<koşu>/run.log` ilerlemeyi gösterir. `SONUC.md` içinden karşılaştırma tablolarına ulaşılır. Aynı hazırlıkla yeniden başlatılırsa kayıtlı tarama kullanılır. Tamamlanmış koşunun yalnız makbuz ve çıktı denetimi yapılır.

| Dosya | Kapsam |
|---|---|
| `ana_18.tsv`, `erteleme_12.tsv`, `bag_kontrol_4.tsv`, `turetme_2.tsv` | Ana grup, gerekçe, bağlam ve ek zinciri |
| `karsilastirma_213.tsv`, `kisi_231.tsv` | Karşılaştırma ve tüm kişi çiftleri |
| `koruma_69.tsv`, `degisimler.tsv` | Kayıtlı doğru seçimler ve P512’ye göre kişi değişimleri |
| `kontroller.json`, `result.json`, `receipt.json` | Denetimler, ölçümler ve koşu makbuzu |

69 doğru seçimin dördü ana grupta, 21’i karşılaştırmada ve 44’ü iki grubun dışında. Kaynaklar, adaylar, P21 ve üretim sabit kalır. Bitince “P513 bitti” demen yeterli.
