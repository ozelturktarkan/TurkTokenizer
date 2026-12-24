# P41 — Kaynak açıklarının tamamlanması

**Kalan 6 sohbet, 3 yabancı sözcük ve 1 kod/URL kaynak yeri tamamlandı. P36 sınırları altındaki kapasite 74/84'ten 84/84'e ulaştı.** Kaynak incelemesi için 84 metinlik somut öneri ve boş inceleme kaydı hazır. Bu bir model başarım sonucu, nihai bağımsızlık onayı veya dondurulmuş değerlendirme kümesi değildir.

Havuz 628 metin; 582 aday ajan ön elemesinden geçti, 46 aday engelli. P40'taki 592 aday aynen korundu. 36 yeni adaydan 35'i ön elemeden geçti. P21, A1/A3 puanları ve seçimi, sözlük/ID/BPE, ham metin sözleşmesi ve A2 eşikleri değişmedi. Çıkarım, eğitim ve kapalı TEST erişimi yapılmadı.

## Kapanan açıklar

Sohbet için Ubuntu TR wiki tartışmaları ve P40'ta kaydedilmiş Real-TurnTurk dökümleri kullanıldı. [Ubuntu wiki kullanım bildirimi](https://wiki.ubuntu-tr.net/api.php?action=query&format=json&meta=siteinfo&siprop=rightsinfo) GNU FDL 1.3 veya sonrasını bildiriyor; forum koşullarıyla karıştırılmadı. Wiki tartışmalarında başlık, bütün iletiler ve imzalar birlikte korundu; tek bir ileti paragraf veya girinti nedeniyle kesilmedi. Önceki havuzdaki ana makaleyle aynı ebeveyne sahip tartışmalar aynı kaynak ailesine bağlandı.

Real-TurnTurk'te yalnız zaman damgalı CSV satırını bir konuşma sırası saymak yeterli değildi. Yeni kaynak blokları şu durumlarda alıntı sınırını kapatıyor: art arda aynı konuşmacı, aynı konuşmacının zaman damgası birleşen parçaları, zaman olarak üst üste binen konuşma ve araya kısa bir yanıt girse bile konuşmacının yarım kalan cümlesi. Kaynak sonunda tamamlanmamış kalan bileşenler alıntıdan dışlanıyor. 2.502 satırın sözcükleri, sırası, konuşmacısı ve zamanları korunuyor; yalnız blok ayırıcıları tanımlanıyor. Ses çözümlemesi, düzeltici ASR veya eksik sözcük tamamlama yapılmadı. [Kaynak kartı ve Apache-2.0 bildirimi](https://huggingface.co/datasets/tugrulbayrak/Real-TurnTurk) P40'ta sabit sürümle yakalanmıştı.

**Bu işlem yayımlanmış metindeki sınır sorununu çözer; sesin doğru yazıya aktarıldığını kanıtlamaz.** Seçeneklerde görülen bozuk aktarımlar ve tekrarlar değiştirilmedi. İnsan gold incelemesinde bunlar çözümsüz etiket veya kaynak reddi gerektirebilir. Aynı konuşmacılar birden fazla kayıtta bulunduğu için kişi bağımsızlığı iddiası yok.

Yabancı sözcük alanına iki Pardus yazısı ve ayrı bir Mozilla makalesi eklendi: Türkçe açıklama içinde `container`; Blender'ın `mesh`, `rigging`, `Sculpting`, `Motion Tracking`, `Compositing` terimleri; Promise'in `pending`, `fulfilled`, `rejected` durum adları. Kod içindeki tanıtıcılar, şirket adları veya yerelleşmiş `model` sözcüğü kota doldurmak için yabancı odak sayılmadı. Bunlar örnekleme ipuçlarıdır; morfolojik gold veya BPE etiketi değildir.

Kod alanı yeni Vikipedi kaynaklarıyla tamamlandı. SHA sırasındaki 84'lük öneriye [Kabuk programlama](https://tr.wikipedia.org/wiki/Kabuk_programlama) alıntısı girdi; kod satırı ve yol yazımı korundu. Ek C/Ruby/SQL adayları havuzda yedek olarak duruyor. Kodlar kaynak metnidir; çalıştırılmadı.

## Güncel durum

| Alan | Havuz | Ajan ön elemesi | Kurallar altındaki kapasite |
|---|---:|---:|---:|
| Sıradan Türkçe | 215 | 215 | 12/12 |
| Sohbet | 97 | 82 | 12/12 |
| Teknik metin | 85 | 85 | 12/12 |
| Özel ad / marka | 103 | 101 | 12/12 |
| Yabancı sözcük | 48 | 19 | 12/12 |
| Kod / URL | 37 | 37 | 12/12 |
| Bileşik sözcük | 43 | 43 | 12/12 |

Alan başına 12, yayıncı başına alanda en çok 3 ve bütün öneride kaynak ailesi başına tek alıntı koşulları doğrulandı. Öneride 84 ayrı kaynak ailesi var. Sohbet dağılımı 9 yazılı metin ve 3 konuşma aktarımıdır. Yeni Ubuntu önerilerinden ikisi 24 ve 26 sözcüklük tam kısa iletilerdir; P36'nın gerekçeli kısa sohbet istisnası kullanıldı. Uzunluk hedefi için iletiler uzatılmadı.

Yeni bir Ubuntu kaynak notu özel yardımdan ve İngilizceden çeviriden söz ediyor. Metin herkese açık bir wiki sayfasından geldi; özel mesaj alınmadı. Köken belirsizliği çözülmediği için bu aday engelli tutuldu. Böylece engelli sayısı 45'ten 46'ya çıktı. Kalan 18 yeni/kullanımı yeniden incelenen kaynak, amaçlanan alan için uygun alıntı sağlamadı; sırf sayıyı artırmak için başka alana geçirilmedi.

## Doğrulama

50 yazılım testi geçti. Testler özellikle araya konuşmacı girmesi, devam eden cümle, uzun eşzamanlı konuşma, bitmemiş kaynak sonu, karakter ofsetleri, tam wiki iletisi ve kod içindeki yabancı ipuçlarının dışlanmasını kapsıyor.

628 adayın kaynak dilimleri/hash/ofsetleri; 54 yeni veya yeniden izdüşümü alınan kaynağın ham yakalamadan tekrar üretimi; 2.502 döküm satırı ve 46 yeni başarılı yakalamanın hash'i doğrulandı. Havuzda 211 çift, adaylarda 96, tam kaynaklarda 906 tarihsel eşleşme uyarısı incelendi. Yeni havuz eşleşmeleri ortak “Örnekler” başlığı ve kısa “Evet.” yanıtlarıyla açıklanıyor. Önceki kararlar yalnız ham kanıt birebir aynıysa taşındı. Açıklanmamış örtüşme yok; indeks dışı kökenlerde veya kapalı TEST'te tam bağımsızlık iddiası yok.

Promise kaynağında önceki HTML çıkarıcının atladığı doğrudan `div`, `dt`, `dd` metni onarıldı. Giriş ve parametre açıklaması korundu; seçilen pencere bu doğru kaynak sırası üzerinden yeniden çıkarıldı. Ara kayıtlar silinmedi. Desteklenmeyen makrolar kaynakta görünür bırakıldı; son adayın içinde yok.

## İnceleme paketi ve sonraki adım

84 metinlik kaynak inceleme önerisi (yerel kayıt) her alıntının ham metnini, kimliğini, yayıncısını, kullanım dayanağını ve belirsizlik notunu içeriyor. Makine biçimi `proposed-84.jsonl.gz`; doldurulmamış inceleme alanları `source-review-sheet.jsonl.gz`, durum `review-manifest.json` içinde.

**Kaynak toplama açığı kapandı.** Bir öneri incelemede reddedilmedikçe yeni toplama turu gerekmiyor. Sıradaki iş bu 84 önerinin kaynak/alan incelemesini bitirip ham kümeyi dondurmak; ardından iki bağımsız insan incelemesiyle kök–ek/ID referanslarını hazırlamak. İnsan incelemeciler henüz atanmadı, insan gold'u üretilmedi. Model ölçümü ancak referanslar ve inceleme kararları dondurulduktan sonra tek sabit P21 çalıştırmasıyla yapılmalı.

Kanonik P41 dosyaları: `final-candidate-pool.jsonl.gz`, `final-source-documents.jsonl.gz`, `reviewed-registry.jsonl.gz`, `final-*-hits.jsonl.gz`, `final-pool-pairs.jsonl.gz`, `completion.json`. Diğer `prepared/reviewed/candidate` kaynak/havuz dosyaları ara aşama kanıtlarıdır.
