# P500 · Altı ek kaynak çifti ve iki ayrı yan cümle

**393 karşılaştırılabilir bağlantıda kaynak çifti desteği 357’den 363’e çıktı.** Başlangıçtaki 357 destek ve kaynakla aynı tek çifti olan 105 konum korundu. Altı yeni eşleşmenin tümünde birden fazla çift kaldı. Bu nedenle tek doğru seçimin arttığını söyleyemiyoruz.

[Sonuç](SONUC.md) · Değişen 14 bağlantı ve iki yan cümle (yerel kayıt) · Önceki 36 ayrışma (yerel kayıt) · Bütün çift dayanakları (yerel kayıt)

## Hangi okuma ne kazandırdı?

| Dayanak | Örnek | Önceki → yeni çift sayısı |
|---|---|---:|
| Sol eylem adı | satışların miktarını | 1 → 2 |
| Sol eylem adı | işletmelerin oranı | 1 → 2 |
| Sağ eylem adı | grupların açıklamalarını | 3 → 6 |
| Çoğul zamir | onların hepsi | 1 → 2 |
| Çoğul zamir | Onların meseleleri | 4 → 6 |
| İki okuma birlikte | onların davranışlarını | 4 → 12 |

“Onların davranışlarını” için yalnız zamiri veya yalnız eylem adını eklemek yetmedi. Tam kaynak çifti iki yola birlikte izin verildiğinde bulundu. Burada bir eşleşme için sekiz ek çift önerildi. Bunların nasıl sıralanacağı açık.

423 bağlantıda 1.252 başlangıç çiftine 33 çift eklendi. 14 bağlantının altısında yeni destek oluştu. Yedisinde kaynak zaten öneriler içindeydi. Birinde kaynak adayı eksik. Tekten çokluya geçen üç konumun üçü de önceden kaynakla farklıydı. Kaynakla farklı tek öneri sayısı 13’ten 10’a indi. P499’da çoğul ilgiye daraltmanın elediği beş çift bu kez korundu.

## İki ayrı 28’lik grup

- Karşılaştırılabilir 393 bağlantı içinde ad tamlaması kümesinde eşleşmeyen 30 kayıt var. “Piyasaların iyi bildiği” ve “tekliflerin alacağı” ayrı yan cümle varsayımıyla karşılandı. Kalan 28 kaydın 24’ünde sağ kaynak iyeliksiz, dördünde soldaki kaynak ikinci kişi iyelikli. Bu kayıtları zorla tamlama saymıyoruz.
- 423 bağlantının ayrıca 28’inde en az bir kaynak adayı P21’de yok. İki bağlantıda bir uç etiketsiz. Bu 30 kayıt, 393 karşılaştırılabilir bağlantının dışında.

## Karar

Çoğul tamlayan grubunda tek tek örnek açmayı burada durduruyoruz. Eylem adı ve zamir okumaları karşılaştırma verisi olarak saklanıyor. Bağımsız bağ doğruluğu, tek doğru çözüm ve gerçek metinde yarar henüz ölçülmedi. Sonraki adım 98 işaretin hangi girdilerle elde edilebildiğini aynı TRAIN geçişinde denetlemek.

Koşu `20261220T225256315757Z` için 2.991 kaynak, 15 paket dosyası, 11 çıktı ve 40 sınama kaydı doğrulandı. 3.109 karşılaştırma bağlantısı ve 13 kontrol değişmedi. Deney tekrarlanmadı. P21, etiketler ve üretim sabit. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
