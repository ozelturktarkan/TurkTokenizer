# P546 · Ortak bağlam denetimi

[Başlatıcı](BASLAT.cmd) · [Hazırlık](preparation.json) · [Plan](plan.json) · [Durum](status.json) · [P545 incelemesi](../p545_p185_kabul_denetimi/KOSU-INCELEMESI.md)

Bu dizindeki **BASLAT.cmd** dosyasını çift tıkla. Yerel CPU ve mevcut Python ortamı yeterli. Ağ erişimi, eğitim veya A2 kalibrasyonu yok. Önceki koşular ve kararlı P21 değişmez. Durum bu dizindeki status.json dosyasına, günlük runs altındaki koşu klasörüne yazılır. Başarılı tamamlandığında SONUC.md oluşur. Başlatıcı aynı hazırlıkla yeniden açılırsa kapanmış önerileri makbuzdan doğrular. Aynı anda ikinci kopyayı çalıştırmaz.

## Hangi soruyu ölçüyoruz?

P21’in BPE’ye döndüğü ve P185’in kabul ettiği 422 cümledeki 515 konumda, mevcut adaylar arasında başka bir öneri için bağlam yeterli mi? P545’teki P185 seçimi sabit karşılaştırmadır. Bu bir çevrimdışı aday incelemesidir. P185’in kabul kapısı yeni bir A3’e aktarılmaz. Çıktı üretimi, yeni kabul oranı veya BPE başarımı ölçülmez.

| Panel | Erişilebilir uyuşmazlık | Kaynak yolu yok | Koruma | İçindeki benzer kontrol | Toplam |
|---|---:|---:|---:|---:|---:|
| DEV | 12 | 12 | 388 | 22 | 412 |
| P225 web | 4 | 3 | 96 | 3 | 103 |
| Toplam | 16 | 15 | 484 | 25 | 515 |

## Uygulama

1. P21 kilidi, P185 kimlikleri, P545 hazırlığı, çıktıları ve inceleme makbuzu doğrulanır. Yapay sınamalar başlatıcıda çalışır.
2. 515 konumun tümünde aynı karar işlevi kullanılır. Girdileri yüzey, P185 önerisinin kanonik anahtarı, arşivdeki aday anahtarları ve komşu sözcüklerdir. P21’in ham sınırları içinde en çok solda 10, sağda 15 birim okunur. Komşu adayları kilitli A1’den alınır ve yazım başına önbelleğe konur. P185 tekrar puanlanmaz.
3. Adaylar tek tek tam yolları üzerinden karşılaştırılır. Sağ ad başı, öbek sınırı, kişi tamlayanı, koşut yan cümle, çatı ve yüklem ipuçları ortak çıkarılır. İşlev sözcükleri ve küçük bir kişi adı sınıfı gibi dilsel listeler kural dosyasında açıktır. Bunlar P21 sözlüğünü değiştirmez. Komşuda bir yolun mümkün olması, o yolun seçildiği anlamına gelmez.
4. Bir tek desteklenen rakip ve tek fiziksel kodlama varsa alternatif kaydedilir. Kanıt yetersizse, rakipler çatışırsa veya kodlama tekil değilse temel öneri korunur. Adres, grup, referans sırası veya etiket karar işlevine verilmez. Konumlara özgü istisna yoktur. P546 önceki önerisini komşu konumlara taşımaz.
5. Öneriler makbuzla kapandıktan sonra P545 karşılaştırması açılır. Dört inceleme grubu sağ ad başı (3), kişi ve çoğul (4), kök ve türetme (6), cümle görevi (3). Gruplar raporlama içindir. 15 eksik referans ayrıca raporlanır. Kaynak görünmediği için bu konumlar karar aşamasında dışlanmaz. A1’de olmayan aday üretilemez.
6. Başlangıç eşleşmeleri ve kayıplar aynı ölçütle sayılır. DEV’de kanonik yol, P225’te hem kanonik yol hem fiziksel dizi aranır. DEV’de aday dizisi karşılaştırması yalnız erişilebilir referanslarda yapılır. Birden fazla kodlama varsa eşleşme olası dizilerden herhangi biriyle uyumu gösterir. Kayıp görülürse sonuçta gösterilir ve koşu bu yüzden yarıda kesilmez.

## Çıktılar

- oneriler.json ve oneri_makbuzu.json tüm konumların ipuçlarını, rakiplerini ve gerekçelerini saklar.
- karsilastirma_515.tsv, inceleme_16.tsv, aday_eksikleri_15.tsv, koruma_484.tsv ve benzer_25.tsv aynı karşılaştırmanın farklı görünümleridir.
- degisimler.tsv hem anahtar değişimini hem fiziksel farkı gösterir. Değişiklik yoksa yalnız sütun başlıkları bulunur.
- sonuclar.json, SONUC.md, kontroller.json ve receipt.json sonuçları ve denetim kayıtlarını içerir.

Bu paneller kural geliştirme sırasında incelendi. Sonuçlar bağımsız bir genelleme ölçümü sağlamaz. Kural kararları yeni bir seçiciye dönüştürülürse onun için ayrıca A2 gerekir. Kaynak etiketleri ve üretim yolu korunur.
