# P512 · Tamlayan, zarf ve fiilimsi

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tek koşu yerel CPU’da çalışır. Kayıtlı TRAIN metinleri ve tam P508 adayları kullanılır. Yeni TDK sorgusu yok.

“Mobil bilgisayarın kendiliğinden kapanmasını” örneğinde “bilgisayarın” sözcüğü “kapanmasını” ile bağ kurabilir. P512, en yakın adı seçmenin bu gibi örneklerdeki etkisini ölçer. Kişi önerisi bir adayın elenmesine yol açmaz.

| Grup | Konum | Korunacak doğru seçim |
|---|---:|---:|
| Ana inceleme | 46 | 6 |
| Diğer kişi çiftleri | 185 | 19 |
| Kişi çiftinin dışında | 576 | 44 |
| Toplam | 807 | 69 |

37 tamlayan ve 10 zarf konumu tek adreste kesişiyor. Ana grup bu yüzden 46 konum. [P511 incelemesi](../p511_bulunma_iyelik/KOSU-INCELEMESI.md) · 46 başlangıç kaydı (yerel kayıt) · [Yöntem](YONTEM.md) · Ajan notları (yerel kayıt)

## İzleme

`status.json` son aşamayı, `runs/<koşu>/run.log` günlüğü gösterir. `SONUC.md` içinden bütün tablolara ulaşılır. Aynı hazırlıkla tekrar başlatıldığında tamamlanmış tarama kaldığı yerden kullanılır. Bitmiş koşuda yalnız makbuz ve çıktı denetimi yapılır.

| Çıktı | İçerik |
|---|---|
| `ana_46.tsv` | Her adres bir kez, iki alt grup işareti ve bağlam |
| `tamlayan_37.tsv`, `zarf_10.tsv` | Örtüşen iki alt grup |
| `karsilastirma_185.tsv`, `kisi_231.tsv` | Diğer çiftler ve birleşim |
| `koruma_69.tsv`, `degisimler.tsv` | Geçmiş anahtarlar ve değişen kişi önerileri |
| `kontroller.json`, `result.json` | Koruma denetimi ve üç ölçümün sonuçları |

Bitince “P512 bitti” demen yeterli. A1, A2 ve A3 eğitimi başlatılmaz. P21, aday listeleri ve kaynak etiketleri korunur.
