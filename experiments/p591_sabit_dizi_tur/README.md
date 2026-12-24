# P591 · Token dizisini koruyarak morfolojik türü sınama

[BASLAT.cmd](BASLAT.cmd) iki kolu tek yerel CPU koşusunda karşılaştırır. Başlangıç noktası P590 geniş kolunun 20261224T074319131153Z kaydıdır. Başlatıcı P21 kilidini, önceki makbuzları ve bu paketin dosya kimliklerini doğrular. Eğitim, kalibrasyon, ağ erişimi ve yayın işlemi yoktur.

## İnceleme grubu

DEV ve P225'ten yedişer konumda P590'ın sıralı token kimlikleri referansla uyumlu. Bu 14 konumda tam morfolojik anahtar kaynakla uyuşmuyor.

| Grup | Konum | Ayrım |
|---|---:|---|
| PART_DIK | 8 | Ad ve sıfat-fiil, iki yön |
| PART_FUT | 2 | İkinci çoğul iyelikli ad ve sıfat-fiil |
| WITH | 2 | -lı / -li / -lu / -lü ile sıfat ve zarf |
| A1 kontrolü | 2 | “yararlı” ve “sonsuz” için kaynakta verilen ad okuması eksik |

12 hedefin 74 adayı ve iki ayrı kontrolün 11 adayı incelenir. 85 adaydan 38'i kendi konumunun token dizisini üretebilir. Kök, başlangıç türü, ek etiketleri ve ek sırası sabitken yalnız bir türetimin çıktı türü değişebilir. Adayın ve tabanın tekil yolları aynı olmalı. Doğrudan adlaşma ile sıfır ekli yolu birbirine dönüştürmeyiz. A1'e yeni anahtar eklenmez.

## İki kol

- **Dar** yalnız kabul edilmiş komşularda güçlü kanıt arar. Tamlayan, ad başı, iyelik, yüklem ve kişi uyumu ile eylem nitelemesini değerlendirir.
- **Geniş** ayrıca komşu BPE biriminde kayıtlı aday ipucunu ve birden fazla okumanın mümkün olduğu bağlamları sınar. Bu komşunun yönlendirmesi değişmez. “Yazdığı mesajı” gibi bağlamlarda sağdaki ad sıfat-fiil yorumunu da destekleyebilir. Bu yüzden tartışmalı örnekler ayrı işaretlenir.

İki kol aynı değişmez bağlamı kullanır. Bir öneri diğer önerinin girdisine girmez. Geçmiş müdahaleler kilitli kalır. Kuralın girdileri arasında konum adresi, hedef listesi, referans etiketi ve doğruluk bilgisi yoktur. Deneysel seçimler gerçek kullanım için kaydedilmiş model puanlarını veya kararları güncellemez.

## Ölçüm ve koruma

Önce 2.497 cümlede 23.708 kabul birimi için kararlar kaydedilir. Her cümlenin birim sınırları, yönlendirmeleri, token sırası ve kimlikleri tabanla karşılaştırılır. İki kolun çıktısı da özgün metne geri çözülmelidir. Morfolojik anahtarlar için ayrıca özet alınır. Kararlar kapandıktan sonra 28.450 konumun tamamı değerlendirilir. Referans konumlarına bire bir hizalanmayan iki kabul birimi de izlenir.

- 22.409 karşılaştırılabilir kabulde 22.226 doğru ve 183 yanlış var. İki P590 kazanımı “vardıklarını” ve “sandıkları” bu doğruların içinde.
- Dizi referansı bulunan 21.781 konumun 21.663'ü tabanda uyumlu. P225'te kayıtlı tam ID dizisi, DEV'de P578 havuzundaki referans anahtarının tekil yolu kullanılır. Tam morfolojik uyum ve dizi uyumu ayrı raporlanır.
- P589'un 19, P587'nin 41 kazanımı, P588 düzeltmesi, 27 engelleme ve 489 tarihsel eşleşme ayrı tablolarda izlenir. İki A1 kontrolü 98 eksikliğin içinde. Diğer 11 fiil, 9 çoklu yol, 4 ikileme ve 49 uyuşmazlık da korunma denetimine girer. Gruplar örtüşür.
- Koruma için hiçbir kontrol kaydı değişmemeli. Hedef dışında, hizasız birimlerde veya farklı yanlışa geçişte değişiklik varsa rapor bunu belirtir. Bu durum koşu sonuçlarının kaydedilmesini engellemez. Fiziksel dizide farklılık koşuyu durdurur.

Kural tasarlanırken bu örnekler incelendi. DEV ve P225 sonuçları geliştirme ve gerileme denetimidir. Etiket uyuşması tek başına dilbilgisel doğruluğu kanıtlamaz. Kaynak etiketleri, P21 ve kapalı TEST değişmez.

## Dosyalar

İlerleme [status.json](status.json) dosyasına, tamamlanan rapor [SONUC.md](SONUC.md) dosyasına yazılır. Koşu klasörü runs altında oluşur. Günlük run.log dosyasındadır. Aynı başlatıcı, kesinti sonrasında bütünlüğü doğrulanmış kayıtları kullanır. Sonuç makbuzu varsa deney tekrarlanmaz.

İlk olarak inceleme_14.tsv, hedef_12.tsv, ayri_kontrol_2.tsv, yorum_inceleme.tsv ve kayiplar.tsv dosyalarına bakın. Tüm adaylar adaylar_85.tsv, karşılaştırmalar olcumler.tsv ve kararlar.tsv.gz içindedir. Denetim için sonuclar.json, iz_makbuzu.json ve receipt.json üretilir.
