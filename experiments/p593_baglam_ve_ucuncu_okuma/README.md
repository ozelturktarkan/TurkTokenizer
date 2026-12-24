# P593 · Bağlam ve üçüncü okuma denetimi

[BASLAT.cmd](BASLAT.cmd) iki kolu tek yerel CPU koşusunda karşılaştırır. Taban P592 geniş kolunun 20261224T082853058542Z kaydıdır. Başlatıcı kilitli P21 sözleşmesini, model kimliklerini, P592 sonuçlarını ve hazırlık dosyalarını doğrular.

## İnceleme kapsamı

P592'nin 162 uyuşmazlığı içinden 98 A1 eksikliği, dokuz çoklu yol ve 41 kaynak şüphesi ayrı kontrol olarak izlenir. Kalan 14 konumun tamamında kaynak adayı mevcut, fakat seçilmiş anahtar ve dizi kaynakla uyuşmuyor. Dokuz DEV ve beş P225 konumu 14 ayrı cümleden geliyor.

| P592'den gelen inceleme grubu | Konum | Aday | Sözcükler |
|---|---:|---:|---|
| Gösterim farkı | 3 | 15 | Tatlı, Ertesi, önceden |
| Belirsiz bağlam | 8 | 96 | ihlalleriyle, üstüne, ettiklerini, oranları, yerleri, programlarının, tuşlarına, etlerinin |
| İki okuma da tartışmalı | 3 | 18 | notları, alacak, göre |
| Toplam | 14 | 129 | |

129 ayrı çözümlemenin 132 yolu bulunuyor. Bir konumda aynı kimlikleri üreten yollar birleştirildiğinde konumlar üzerinden 91 ayrı dizi sayılıyor. Rapor aday sayısını, yol sayısını ve dizi sayısını ayrı gösterir.

## Karar sırası

1. P592 seçimleri kayıtlı izlerden kurulur. Aynı adaylar üzerinde iki kolun kararları verilir. Geçmiş müdahaleler kilitlidir. Komşularda yalnız başlangıçtaki kararlar görünür. Hiçbir kol diğerinin kararını kullanmaz.
2. Dar kol güçlü bağlam kanıtı arar. Geniş kol ayrıca başlık, zaman, sıralı tamlayan ve çoğul sahiplik okumalarını, gerektiğinde BPE komşularındaki kayıtlı ipuçlarını inceler. Komşunun yönlendirmesi değişmez. Bir öneri için tek destekli aday ve yalnız o adaya ait tek bir yeni dizi gerekir. Eşitlik, eksik kanıt ve ortak yol durumunda seçim korunur.
3. İki kol için de sözcük sınırları ve geri çözüm denetlenir. Karar izleri kapatıldıktan sonra kaynak ve P592 inceleme grupları okunur. Hedef adresleri ve kaynak yanıtları karar koduna verilmez. P592'deki kaynak notları Codex taslağı olarak kalır.
4. 2.497 cümledeki 28.450 konum, 23.708 kabul birimi, 73.014 aday ve hizasız iki birim denetlenir. 22.247 eski doğru kabul, dokuz P592 kazanımı ve 21.672 doğru token dizisi için adres bazında kayıp kontrolü yapılır. Yeni kazanımlar kayıplardan ayrı sayılır. Hedef dışı değişimler ve farklı yanlışlar rapora girer.

## Üçüncü okuma

“Notları” için iç nesne görevinde çoğul ve belirtme, “alacak” için çekimli gelecek zaman kanıtı araştırılır. Bu iki yol P21 havuzunda var. Bağlamın desteklediği alternatifler yalnız inceleme tablosuna yazılır. İki kolun seçimlerine veya kazanım hesabına aktarılmaz. “Göre” için yalnız iki anahtar var. Olası eksik ikileme varsayımıyla metne sözcük eklenmez.

“Ettiklerini” için kaynak dizisini doğrudan adlaşma ve sıfır ekli adlaşma üretebiliyor. Kural, tekil ve çoğul iyelik kanıtlarını ayırır. Sıralama ve paralel yan cümle denetiminde komşu virgülün ötesi en çok on birim incelenir. Yeni noktalama işareti, satır veya grup sınırı bu pencereyi kapatır. Sahip değişimi için çoğul bir adın varlığı tek başına yeterli sayılmaz.

## Çıktılar

[Durum](status.json) ve [sonuç](SONUC.md) bu klasörde güncellenir. Günlük runs altındaki koşu klasöründe run.log dosyasındadır. Başlatıcı kesinti olursa doğrulanmış kapalı izlerden devam eder. Tamamlanmış koşunun makbuzu varsa önceki sonuçlar kullanılır.

- inceleme_14.tsv ve adaylar_129.tsv konumları, adayları, gerekçeleri ve yolları gösterir.
- ucuncu_okuma_3.tsv üçüncü adayları, ortak_dizi.tsv aynı referans dizisini paylaşan adayları gösterir.
- degisimler.tsv, kayiplar.tsv ve dizi_kayiplari.tsv farklı kararları ve iki ayrı kayıp türünü gösterir.
- kararlar.tsv.gz tüm kararları, olcumler.tsv grup ve panel paydalarını, sonuclar.json özeti içerir.

Başlangıçta 22.409 etiketli kabulün 22.247'si kaynakla uyumlu. Dizi ölçülebilen 21.781 konumun 21.672'si referansla uyumlu. DEV için P578'in tekil referans yolu, P225 için kaydedilmiş tam dizi kullanılır. Kontrol listeleri örtüşür. Bunlar daha önce incelenmiş geliştirme kayıtlarıdır. P21, kaynak etiketleri ve yayın değişmez. Eğitim, kalibrasyon veya kapalı TEST kullanımı yoktur.
