# P438 · Denetim yöntemi

[Sonuç](SONUC.md) · [Dal kararları](DALLAR.md) · Girdi notları (yerel kayıt) · [Yapılandırılmış kararlar](dallar.json) · [Sayaçlar ve dosya dizini](summary.json)

## Denetim birimi

P416’nın 1.315 desen kartı içinde yer alan dayanaklar ile 19 dil ailesinin 62 kural dalı karşılaştırıldı. Beş kontrol başlığı dil ailesi sayısına eklenmedi. Kart, kural dalı, sözcük konumu ve bağlantı ayrı birimlerdir. Bir ailenin kartları birden çok dalı örnekleyebilir. Bir dalın bütün konumlarda ölçüldüğü varsayılmadı.

P416’daki sıra, aile, yorum, aday koşulu ve gerekli işaretler [P417’nin dal listesiyle](../p417_baglam_isaretleri_archive/DALLAR.md) karşılaştırıldı. 98 ayrı işaretin 131 kullanımı iki yönde sayıldı. Üç yüzey (B), altı hedef adayı (A) ve üç komşu çifti (C) işaretinin çıkarılabildiği varsayılsa bile her dalda en az bir ek koşul kalıyor. 44 sözdizimi (Y) ve 42 anlam (S) işareti farklı dallarda tekrar kullanılabiliyor. Biçim koşullarının burada kayıtlı olması, bunların her örnekte üretildiğini göstermez.

- Yalnız sözdizimi gerektiren 26 dalın dokuzunda bir, on yedisinde iki bağ gerekli. İki grupta da ikişer dalda kısmi sınama var.
- Anlam veya gönderge gerektiren 36 dalın 11’inde ek sözdizimi şartı yok. 25’inde hem Y hem S gerekli. Bu grupta anlamı çıkaracak yöntemin türü henüz belirlenmedi. Bir öğrenme modeli eğitmenin zorunlu olduğu sonucuna varılamaz.
- K01.3, K10.1, K18.1, K18.2 ve K18.3 yalnız ilişki bildiriyor. Bu beş durumda aday eleme yerine ilişkinin doğruluğu ve kapsamı incelenmeli. Bunlar 62 dalın içindedir.

## Kanıt nasıl ayrıldı?

1. P416, P417 ve P437 arşiv makbuzları ile çıktı özetleri kontrol edildi. P418–P436 arasında 19 tamamlanmış koşunun durum, hazırlık, paket, koşu, çıktı ve inceleme kayıtları karşılaştırıldı. P21 sözleşme kimliği, seçili kilidin özeti ve 345.127 kimlikli söz varlığı boyutu kontrol edildi.
2. Koşu makbuzlarındaki 83 veri çıktısı, sıkıştırılmış kayıtlar dahil, dal kimliği bakımından tarandı. Dosya başına görülen kimlikler `summary.json` içindeki `branch_mentions_by_file` alanında. Kimliğin anılması etkinleşme sayılmadı. Kimlik kaydı bulunmayan ilgili çalışmalar satırların bulgu ve kaynaklarında ayrıca ele alındı.
3. P418 ve P419 için aynı 101 konumda uygulanan dallar, hedef kaydı ve sayaçlardan karşılıklı doğrulandı. P419 RF’de 22 koşullu karşılaştırmada önceki anahtarlar korundu. Bu eşleşmeler otomatik destek veya bağımsız insan doğruluğu sağlamaz. P421 için tasarlanmış cümlelerin koşullu dal çıktıları ile ret gerekçeleri ayrı incelendi.
4. Doğal veri çıktısında görünmeyen kontroller için P418’in kaydedilmiş başarılı sınama adları ile [sınama kodundaki](../p418_tamlayan_tamlanan/kontrol.py) beklenen dallar birlikte okundu. K05.4 buradan geliyor. P421’de tasarlanmış cümle de bulunan K04.2 doğal metin kanıtı almadı.
5. Her dalın açık koşulu, ilgili incelemeler, sonraki karşılaştırma ve tam kanıtın bulunup bulunmadığı `notlar.tsv` dosyasına ajan değerlendirmesi olarak yazıldı. Eksik iz bir başarısızlık ölçümü değildir. Sonradan eklenen kanıt bu sabit arşive otomatik aktarılmaz.

## Karar ölçütü

**Doğrulanmış** saymak için dalın koşullarının ham metin ve mevcut adaylardan varsayım verilmeden çıkarıldığı, doğal örneklerde ilgili ilişkinin veya yolun korunduğu ve karşı örneklerde hatalı kabul ile doğru yolu eleme riskinin denetlendiği bir kayıt arandı. Bu arşivde bu bütünlüğü gösteren dal bulunmadı. Bu, yeni bir eğitim ön şartı veya sayısal performans eşiği koymaz.

**Kısmen çözülmüş** dalda doğrudan koşullu uygulama veya başarıyla geçmiş yapay dal sınaması bulunuyor. **Çözülmemiş** grubu, böyle bir uygulama izi bulunmayan ve biçimden sonra yalnız sözdizimi isteyen dalları kapsıyor. **Anlam veya gönderge gerekiyor** grubunda S koşulu var ve uçtan uca doğrulama yok. Bu son grupta da doğrudan sınama izi bulunmadı. Dört başlık tekil sayım içindir. Kanıt düzeyi ve eksik bilgi türü her dalda ayrıca gösterilir.

## Sınırlar ve yeniden kontrol

Üç yazım önerisi ve 52 eski aday eksikliğinin konumları P416 ile P417 arasında eşleştirildi. Bu iki kümenin kesişimi boş. Ayrı kontrol grupları oldukları için dallara eklenmediler. Eksik yerel aday, seçici yanlışı olarak etiketlenmedi. Yeni etiket yazılmadı. Tekrar kullanılmış geliştirme kayıtları bağımsız sınama verisi değildir.

Proje kökünden `python -B -X utf8 experiments/p438_dal_denetimi_archive/arsiv.py --check` komutu Python 3.11 ve üstünde arşiv dosyalarını salt okunur biçimde yeniden karşılaştırır. Betik yalnız standart kütüphane kullanır. Kaydedilmiş sonuçları okur. Deney, aday üretimi, eğitim ve kalibrasyon çalıştırmaz. P21’i değiştirmez ve kapalı TEST’i açmaz.
