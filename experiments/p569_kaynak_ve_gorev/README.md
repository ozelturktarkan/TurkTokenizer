# P569 · Kaynak etiketi ve öbek görevi

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Hazırlık kaydı](preparation.json) · [P568 incelemesi](../p568_ikileme_ve_ozel_ad/KOSU-INCELEMESI.md)

## Çalıştırma

Kullanıcı bu klasördeki `BASLAT.cmd` dosyasına çift tıklar. Paket mevcut yerel Python ortamıyla CPU üzerinde çalışır. Eğitim, kalibrasyon, eşik araması ve üretime aktarma yoktur. Donmuş P21, P185, P568 çıktıları ve kaynak etiketleri korunur. Kapalı TEST açılmaz. DEV ve P225 geliştirme ve regresyon verisidir.

## İnceleme

P568 incelemesindeki 14 konuma “Kitabınızda yer alan … birkaç sayfa” kontrolü eklendi. Bu örnek raporda ayrıca işaretlenir. İki tür sayım yapılır.

| Öbek | Sözcük konumu | Öbek sayısı | İncelenen ayrım |
|---|---:|---:|---|
| yer alan | 5 | 5 | “alan” adı ve “al + an” sıfat-fiili |
| sık sık | 10 | 5 | Her “sık” için sıfat ve zarf adayları, ikilemenin ortak görevi |
| Toplam | 15 | 10 | 14 önceki konum ve 1 ek kontrol |

Ham metinde yer alan öbekleri bulmak için mevcut P185 komşu adayları kullanılır. “Yer alan” için soldaki bulunma hâli ve sağdaki ad başı aranır. Sıralı nitelemeler ortak başa bağlanabilir. “Sık sık” için sağdaki en yakın çekimli fiil veya sıfat-fiil araştırılır. Öbek sınırı ve kanıt yetersizliği ayrıca izlenir. Komşunun önerisi BPE’ye dönmüş olabilir. Her iki adayın P21 kimlikleri doğrulanmaya çalışılır. Bu inceleme P568’in verdiği çıkışı değiştirmez.

Bağlam izleri kaydedildikten sonra kaynak çözümlemesi, iki aday ve gerçek çıktı karşılaştırılır. Kaynakta fiziksel kimlik varsa anahtarla birlikte aranır. BPE’ye dönülen konumlar aday kabulü sayılmaz. Zarf görevi üstlenen bir ikilemede iki sıfat etiketinin bulunması tek başına etiket hatası kanıtı değildir. Ad ve sıfat-fiil ayrımında inceleme önerileri ayrıca listelenir. Bunlar bağımsız insan yargısı sayılmaz ve etiketlere yazılmaz.

## Korumalar

28.450 adresin tümünde P568 çıktısı, karar yolu, kimlikler ve kaynağa göre durum yeniden karşılaştırılır. P568 başlangıcı 22.021 doğru kabul, 388 yanlış kabul, 1.297 belirsiz kabul, 4.634 BPE ve 110 bölünmüş konumdur. P185’te yanlış kabul edilip P568’de BPE’ye dönen 27 konum 17 eski ve 10 yeni engellemeden oluşur. 46 kazanım ve 42 geri alınan doğru da denetlenir. Bu alt kümeler genel toplama eklenmez.

515 konumluk panelde 489 tarihsel aday eşleşmesi ayrıca doğrulanır. Bunların P568’deki fiilî karşılığı 484 doğru kabul ve 5 BPE kararıdır. Kayıtlar uyuşmazsa koşu başarıyla tamamlanamaz.

## Sonuçlar ve devam

`status.json` son durumu, `LATEST_RUN.txt` koşu klasörünün adını gösterir. Günlük `runs/<koşu>/run.log` içindedir. Aynı başlatıcı geçerli iz makbuzunu doğrulayarak karşılaştırmaya devam edebilir. Tamamlanan koşu yeniden açılırsa kayıt ve çıktı bütünlüğü denetlenir.

Başarıyla bitince `SONUC.md`, `LATEST_COMPLETE.txt` ve koşu klasöründe `receipt.json` oluşur. `inceleme_15.tsv` sözcükleri, `obekler_10.tsv` öbekleri ve bağlandıkları sözcükleri, `okuma_karsilastirma.tsv` iki adayın kaynak ve çıktıyla uyumunu gösterir. `koruma_22021.tsv.gz`, `engellenen_27.tsv` ve `panel_515.tsv` adres bazında denetim listeleridir.
