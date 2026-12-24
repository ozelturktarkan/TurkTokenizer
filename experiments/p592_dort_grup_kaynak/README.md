# P592 · Dört grupta bağlam ve kaynak denetimi

[BASLAT.cmd](BASLAT.cmd) tek yerel CPU koşusunda P591 geniş kolu, dar kol ve geniş kolu karşılaştırır. Başlangıç kaydı 20261224T081308755101Z. Hazırlıkta deney çalıştırılmadı. P21 kilidi, modeller ve P591 makbuzları başlangıçta doğrulanır.

## Hedefler

P591'de 171 yanlış kabul kaldı. Bunların 98'inde referans anahtarı A1 havuzunda yok. Dokuzunda referans için tek bir fiziksel dizi belirlenemiyor. Bu iki grup ayrı kontrol altında. Geri kalan 64 konumda P591 hem kaynak anahtarından hem referans dizisinden ayrıldı. 43 DEV ve 21 P225 konumu 61 cümleye yayılıyor.

| Grup | Konum | Aday | Ayrım |
|---|---:|---:|---|
| Kök | 22 | 85 | Sözlüksel kök, türetme ve çatı |
| Tür | 14 | 75 | Aynı kökte başlangıç veya son tür |
| Ek zinciri | 24 | 222 | Aynı kök ve türlerde kişi, sayı, iyelik ve hâl |
| İkileme | 4 | 11 | “Şimdi şimdi” ile “Sık sık” öbeklerinin iki öğesi |
| Toplam | 64 | 393 | |

Gruplama ölçüm içindir. Önce ikilemeler ayrılır. Sonraki ayrımlar sırasıyla kök, tür ve ek zinciridir. Önceki 11 fiil ve 49 diğer uyuşmazlık ilk üç gruba dağılır.

## Deney tasarımı

1. P591 geniş kararları kapalı izlerden kurulur. Her iki kol aynı komşular ve P578 adaylarıyla çalışır. Bir öneri komşusunun seçimini etkilemez. Geçmiş değişiklikler korunur. İkileme kontrolü yalnız iki öğe birbirini doğrularsa ortak öneriye açılır.
2. Dar kol güçlü doğrudan kanıt arar. Sıralı özel adların tamlayan olduğu eylem adlarında sahip sayısını ve sıfat-fiile bağlanan ikilemeleri sınar. Geniş kol ayrıca sözlüksel kök ve çatı, adlaşma, birleşik yüklem ve işteş gönderim yorumlarını karşılaştırır. BPE komşusundaki kayıtlı aday yalnız geniş kolda ipucu verebilir. BPE yönlendirmesi değişmez.
3. Bir değişiklik için yalnız bir destekli rakip, o rakibe özgü tek bir fiziksel dizi ve özgün metne kayıpsız dönüş gerekir. Alternatif yol paylaşılıyorsa karar ertelenir. Yedi hedefte referans dizisini iki aday paylaşır. Bu nedenle 64 konumun tamamında seçim değişikliği beklenmez.
4. Kararlar 2.497 cümlede kapatılıp seçim ve dizi özetleri doğrulanır. Ondan sonra kaynak anahtarları, grup üyelikleri ve inceleme taslağı (yerel kayıt) karşılaştırmaya eklenir. Kural kodu kayıt adreslerini, doğru yanıtları ve inceleme notlarını kullanmaz.

## Kaynak incelemesi

Her satırda P591 anahtarı, kaynak anahtarı ve Codex'in bağlama dayalı kısa gerekçesi vardır. Bu taslak, bağımsız insan değerlendirmesi veya etiket düzeltmesi sayılmaz. Önceki kaynaklar değişmez ve tüm kayıtlar ana ölçümde kalır.

| Kod | Taslak | Konum |
|---|---|---:|
| S | Olası kaynak hatası | 41 |
| G | Gösterim farkı | 8 |
| B | Belirsiz bağlam | 10 |
| I | Her iki okuma da tartışmalı | 3 |
| Y | Kaynak yönünde kanıt | 2 |

“Bir marka” bağlamındaki yönelme ve “Bir şey içer misin” sorusundaki emir örnekleri S grubuna alındı. P569'da aynı öbeğin sözcüklerine DEV'de sıfat, P225'te zarf etiketleri verildi. Bu nedenle “Sık sık” için etiket uyumunu ve öbeğin görevini ayrı yorumlayın.

## Ölçüm ve çıktılar

28.450 konumun tümünde eski ve yeni durumlar karşılaştırılır. Başlangıçta morfolojik uyum 22.238/22.409, dizi uyumu 21.663/21.781. DEV dizi referansı P578 tekil yolundan, P225 dizi referansı kayıtlı tam kimliklerden gelir. Ölçümü mümkün olmayan kayıtlar ilgili paydanın dışında tutulur.

Önceki doğrular ve 12 kazanım adres, durum, seçim ve token kimlikleriyle denetlenir. 21.663 doğru dizinin her birinde kimlik sırası karşılaştırılır. Kazanımlar eski kayıpları örtmez. Yedi tartışmalı P591 kazanımı, iki P590 kazanımı, 19 ve 41 eski kazanım, P588 düzeltmesi, 27 engelleme ve 489 tarihsel eşleşme ayrıca izlenir. Kontrol grupları örtüşür. Hedef dışı veya hizasız değişiklik varsa raporda işaretlenir.

[Durum](status.json) ve [sonuç](SONUC.md) deney klasöründe. runs altındaki koşu klasöründe run.log, ham izler, kararlar, sonuclar.json ve receipt.json saklanır. Başlatıcı kesinti sonrası kapalı izleri doğrulayarak devam eder. Tamamlanmış bir makbuz varsa sonuçları tekrar kullanır.

- inceleme_64.tsv ve adaylar_393.tsv tüm hedefleri ve adayları içerir.
- kaynak_ayrimi.tsv tüm gerekçeleri, kaynak_suphesi.tsv yalnız S grubunu gösterir.
- degisimler.tsv, kayiplar.tsv ve dizi_kayiplari.tsv değişimleri ve kayıpları ayırır.
- olcumler.tsv grup ve panel sonuçlarını içerir.

DEV ve P225 daha önce incelenmiş geliştirme kayıtlarıdır. Eğitim, kalibrasyon, kapalı TEST, üretim değişikliği ve yayın işlemi yoktur.
