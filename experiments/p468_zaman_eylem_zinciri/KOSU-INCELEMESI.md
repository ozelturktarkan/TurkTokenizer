# P468 · Koşu incelemesi

[Koşu](SONUC.md) · 152 konum (yerel kayıt) · P467 (yerel kayıt) · 62 dal (yerel kayıt) · [Kararlar ve sonraki grup](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

**110/152 görev, 73/152 görev ve bağ.** Aynı metin ve aynı sözcük sırası bir kez sayıldığında bağ uyumu 70/149. 35 yapay sınama geçti. Kayıtları yeniden çalıştırmadan 1.555 kaynak, 17 paket dosyası, 10 sonuç ve 2.768 birimi kontrol ettim.

| Dal | Görev | Bağ da uyumlu | Uyuşmayan bağ | Erteleme | Bağla birlikte tek yol |
|---|---:|---:|---:|---:|---:|
| K12.1 geniş zaman + ken | 96/138 | 59 | 37 | 42 | 59 |
| K12.2 durum | 5/5 | 5 | 0 | 0 | 0 |
| K14.1 eylem zinciri | 6/6 | 6 | 0 | 0 | 6 |
| K14.2 ad başı | 3/3 | 3 | 0 | 0 | 3 |

## Bağın erken kesilmesi

“Yola çıkarken” için “dolar” seçildi, beklenen “olur” idi. “Kabul ederken” için “bilgiler” seçildi, beklenen “çıkmamıştı” idi. 37 uyuşmazlığın 11’inde bağlanan sözcüğün yüklem adaylarının hepsi TAM_OPT içeriyor. Aralarında iki “ile”, “bile”, “sola” ve “almaya” var. Tek bir olası çekimi yeterli görmek bu örneklerde yanıltıyor. Beklenen başların arasında “çıkan”, “görünce”, “oturup” gibi çekimsiz biçimler de var.

42 ertelemenin 24’ünde aynı kayıtta yüklem bulunmadı. 18’inde solda fiili destekleyen bir öbek saptanmadı. Başka kayıt gerektiren üç örneğin ikisi ertelendi, birinde “bana”ya bağ kuruldu. Bu üçü yukarıdaki sayılara dahil. “Sorunları giderken” yazım kontrolünde kaldı.

## Yol ve kapsam

Önceden fiziksel tercih verilen 147 konumda 68 bağ o yolu da içeriyor. Durum grubunda beş kaynak CONV_KEN taşırken aynı tabanda COP_WHILE desteği 5/5. Her birinde birden çok yol var. Kaynak anahtarı bulunmayan üç “açarken” ayrıca kayıtlı. Kaynakla uyuşma ve taslak tercihle uyuşma ayrı tutuldu.

“Kayıp gidiyordu” ile birlikte altı eylem zinciri ve üç ad öbeği uydu. Ortak özne varsayımı ayrıca doğrulanmadı. “Kayıptır”a öneri çıkmadı. Hedefler dışındaki 25 ad başı ve bir zaman bağı puanlanmadı.

## P467 ve ilerleme

İki eksiz nesneyle “ekeyim” ve sayı ile süre sıfatından sonra “bayanım” tek yolla eşleşti. Eski 28 eşleşme ve altı kontrol aynı. 298 birimde başka değişim yok. Ana grupta toplam 30/30.

P438 ölçütleriyle 62 dalda 38 kısmi, 24 doğrudan sınama bekliyor. Bunların dördü sözdizimi, sekizi anlam ve gönderge, 12’si her ikisini gerektiriyor. Altı dörtlü paket kaldı. Kısmi dalların açıkları da izleniyor. Bağımsız doğrulama ve üretime aktarım yok.

P469 için P341, P352, P356, P413 ve P435 kayıtlarını tekilleştirdim. 10 zaman, iki ayrılma tümleci, sekiz atlanan iş ve iki olumsuz ön koşul ana grupta. İki kaçınılmazlık kalıbı kontrolde. P468 için zayıf yüklem adaylarını ayrıca inceleyip 73 bağı, 37 uyuşmazlığı ve 42 ertelemeyi aynı ölçütle izleyeceğiz. Beklentiler TRAIN üzerinde ajan taslağıdır. Etiketler ve P21 korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
