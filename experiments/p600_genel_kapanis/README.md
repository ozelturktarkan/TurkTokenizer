# P600 · Genel kapanış denetimi

[BASLAT.cmd](BASLAT.cmd) dosyasını çift tıklayın. Yerel Python 3.11 ve CPU kullanılır. [Durum](status.json) ve [sonuç](SONUC.md) bu klasöre yazılır. Günlük, karar tabloları ve doğrulama makbuzu `runs/<koşu>/` içinde bulunur. Yeniden açıldığında tamamlanmış makbuz doğrulanır. Kesinti kapalı izler oluştuktan sonra yaşandıysa kaynak karşılaştırmasından devam edilir.

## Karşılaştırma

P571 ortak motorunun kaydedilmiş çıkışları ile P597 genişin kaydedilmiş seçimleri aynı DEV ve P225 konumlarında incelenir. P598 kişi değişikliği uygulanmaz. P599 yalnızca doğrulama kaydı olarak kullanılır. Kayıtlı sonuçların yeniden kurulması canlı bir P597 motorunun yayıma hazır olduğunu göstermez.

1. P21 kilidi, A1 sözleşmesi, model kimlikleri, paket ve önceki koşuların dosya özetleri denetlenir.
2. Kaynak etiketi puanlamasından önce P571’in 51 partisindeki çıktıların üzerine P597 genişin kayıtlı kabul seçimleri yerleştirilir. Her iki seçimin de P578 havuzundaki yolları, aralıkları, P597 ve P599 cümle kimlikleri ve özgün metnin tam geri çözümü kontrol edilir. Kararlar kayıt altına alınır.
3. DEV ve P225 kaynaklarıyla kabul ve dizi puanları hesaplanır. P571 ve P597 karar tabloları karşılaştırılır. 28.450 kaynak konumu, 28.065 sözcük birimi ve 23.708 kabul ayrı sayılır. Kaynakla doğrudan hizalanmayan iki kabulün değişimleri ayrıca raporlanır.
4. Elde edilen adres kümeleri önceki incelemeyle karşılaştırılır. Aşağıdaki sayılar denetim hedefleridir.

| P571’in 388 yanlış kabulü | Beklenen |
|---|---:|
| P597 genişte doğru kabul | 238 |
| Kaynak adayı A1’de yok | 98 |
| Olası kaynak uyuşmazlığı | 41 |
| Açık çözümleme | 6 |
| Çoklu referans yolu | 5 |

Kalan 150 içinde 52 konumda kaynak adayı mevcuttur. Önceki kaynak şüpheleri P597’deki inceleme notlarından taşınır. Bu yorumlar etiket değiştirmez. Konum adresleri yalnız karşılaştırma için kullanılır.

## Ölçümlerin yorumu

- P571’in 22.021 doğru kabulü, P597 genişin 22.259 doğru kabulü ve 21.680 doğru dizisi, dört P597 kazanımı, 27 engelleme ve 489 tarihsel karar adresleriyle karşılaştırılır. Koruma kümeleri örtüşebilir.
- DEV’de kabul için morfolojik anahtar, P225’te anahtarla birlikte referans ID dizisi aranır. Kabul doğruluğu etiketi belirli kabullerden hesaplanır. Doğru kabulün tüm konumlardaki payı ile etiketi belirli konumlardaki payı ayrıca gösterilir.
- DEV’de yalnız tek kodlanabilir kaynak yolu bulunan kabulde dizi puanı hesaplanır. P225 için arşivdeki tam dizi kullanılır. Birden çok olası yolla uyum ayrı tutulur. ID dizisi değişmeden gerçekleşen morfolojik kazanımlar da sayılır.
- BPE’ye dönüş oranı tüm konumlara göre verilir. Reddedilen önerinin kaynağa uyduğu durumlar ayrıca sayılır. Etiketsizler, bölünmüş konumlar ve A1 eksikleri raporda kalır.
- Kayıt bütünlüğü bozuksa koşu hata verir. Hesaplanabilen bir sonuç hedeflerden saparsa farklar raporlanır. Tamamlanmış bir koşuda denetim hükmü için `sonuclar.json` içindeki `passed` alanı ve raporun ilk satırı esas alınır.

## Çıktılar

- `p571_yanlis_388.tsv`, `kazanim_238.tsv`, `kalan_150.tsv` ve grup tablolarının adlarındaki sayılar beklenen büyüklüklerdir. Ölçülen sayılar raporda yer alır.
- `kararlar.tsv.gz`, `olcumler.tsv`, `korumalar.tsv` ve `adres_farklari.tsv` toplu denetimi belgeler.
- `kayiplar.tsv`, `dizi_kayiplari.tsv`, `eski_yanlis_disinda.tsv` ve `dogru_oneri_bpe.tsv` olası gerilemeleri ve reddedilen doğru önerileri gösterir.
- `iz_makbuzu.json` kaynak karşılaştırması öncesi izi, `receipt.json` tamamlanan koşunun çıktılarını doğrular.

DEV ve P225 geliştirme ve regresyon verileridir. Eğitim, eşik araması, A2 kalibrasyonu, kapalı TEST, etiket değişikliği veya yayın işlemi yapılmaz. P21, sözlük, morfotaktik kurallar, BPE ve seçili sürüm sabit kalır.
