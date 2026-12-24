# P466 · Arayüz etiketleri ve yönergeler

**14 ana konumda 12 beklenen ad sınırı ve bağlantı, bir yanlış bağ, bir erteleme var.** Tekrarlanan “Aç’ı tıklatın” ve küçük harfli “Düzenleyicisi’ni açın” kayıtları birer kez sayıldığında 10/12. Beş tıklama dışı nesneye yanlış etiket bağı kurulmadı.

[Koşu sonucu](SONUC.md) · Ana konumlar (yerel kayıt) · Kontroller (yerel kayıt) · Dal sayımları (yerel kayıt)

| Dal | Beklenen bağ | Tekrarsız | Bağ ve uyumlu aday | Boş liste | Yapay sınama |
|---|---:|---:|---:|---:|---:|
| K07.1 · Seçilen etiket | 5/5 | 4/4 | 2/5 | 3 | 7 |
| K07.2 · İşlem ortamı | 2/3 | 2/3 | 0/3 | 3 | 7 |
| K07.3 · Araca bağlı tamlayan | 2/3 | 2/3 | 1/3 | 1 | 7 |
| K07.4 · Doğrudan yönerge | 3/3 | 2/2 | 3/3 | 0 | 8 |

## Adaylar ve bağlar

Yedi ana konumda hedefin aday listesi boş. Bunların altısında ad sınırı ve bağlantı metin üzerinden bulundu. Kalan yedi konumda aday var. Altısında beklenen bağ ile uyumlu bir yol birlikte önerildi. Bu altı konum içinde “Okuyucusu’nun kullandığı” bağlantısında ilgi eki uyuyor ancak kaynak kökü eksik. Uyumlu yol sayısı ile kaynak anahtarı sayısı ayrı tutuldu.

- **K07.1** “Konuşma Tanıma’yı” ve iki “Tanımla’yı” kaydında biçim yolu yok. İki “Aç’ı” kaydında belirtme ile iyelik ayrıldı. Tekrarsız sayımda aynı “Aç’ı” bir kez yer aldı.
- **K07.2** “Düzenleyicisi’nde” için “olduğunda” ve “vardır” bulundu. “Konuşma Tanıma’da kullanılmak üzere” ertelendi. 2.1.3827/2’deki iki aday da VOICE_PASS + INF_MAK ile bitiyor. Kural yalnız VN_, PART_ ve TAM_ öneklerini arıyordu. Sonraki sınamada edilgen mastar ve ardından ilgeç okunması aynı öbekte aranacak. Hedef “Tanıma’da” için aday yokluğu ayrıca korunacak.
- **K07.3** “Tanıma’nın tanıdığı” ve “Okuyucusu’nun kullandığı” bağları bulundu. 2.1.5323/1’de “Ekran Okuyucusu’nun ekrandaki bilgileri okumasını” için “bilgileri” seçildi. Bu sözcüğün türetim seçeneklerinde VN_GI ve PART_AOR ile iyelik birlikte bulunabiliyor. Ayrıca “bilgi + çoğul + belirtme” mümkün. Bir sonraki “okumasını” tek bir VN_MA + üçüncü kişi iyeliği + belirtme yoluna sahip. Bu iki dayanak birlikteyken ikinci başı karşılaştırmak gerekiyor. İki “Okuyucusu’nun” için P21’de özel ad tabanlı ilgi yolu var. Kaynaktaki “oku + araç adı” yolu ikisinde de yok.
- **K07.4** “Açın” ve iki “açın” kaydında ad aralığı emrin önünde bitti. P408’in üç emir tercihi desteklendi. Büyük harfli “Açın”ın eski kaynak etiketi özel ad. O anahtar adaylarda yok. Etiket değiştirilmedi.

Ana grupta kaynak anahtarı bulunan dört konumun dördü ve tercih anahtarı bulunan beş konumun beşi beklenen bağlantıyla eşleşti. Tekrarsız karşılıkları 2/2 ve 3/3. Bu küçük paydalar tüm gruba genellenemez.

## Kontroller ve kapsam

“Tek Oturum Açma’nın … etkinleştirilmesini” ek bağında baş doğru, iki uyumlu ilgi yolu var ama kaynak anahtarı yok. Ana ve kontrol gruplarındaki 20 aday listesi arşivle aynı. Hedef dışında dört K07.4 önerisi, iki “Tanımla’yı” ve iki “Aç’ı” konumundan hemen sonraki “tıklatın” emirlerini buldu. Bunlar karşı yöndeki aynı bağlantılar. Her birinde “tıkla + ettirgenlik” ve “tıklat” yolları açık. Dört ek başarı olarak sayılmadı.

[Makbuz](runs/20261220T144738732506Z/receipt.json) üzerinden 1.475 kaynak, 16 paket dosyası, dokuz çıktı, 187 sözcük izi ve kullanıcının koşusundaki 29 yapay sınama doğrulandı. Koşu tekrarlanmadı. Bu çalışma daha önce görülmüş TRAIN kayıtlarındaki ajan beklentilerini inceler. Bağımsız doğruluk ölçümü değildir. P21 ve etiketler korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

## Dörtlü plan

[P438 ölçütlerine](../p438_dal_denetimi_archive/YONTEM.md) göre dört dal da kısmi kanıt aldı. K07.2’de aday düzeyinde olumlu kanıt yalnız yapay örnekte var. Tam doğrulanmış dal yok. **30 kısmi dal ve doğrudan sınama bekleyen 32 dal** var. Bekleyenlerde yedi sözdizimi, 17 sözdizimi ile anlam ve sekiz yalnız anlam veya gönderge dalı kaldı.

İkinci pakette K05.5, K09.1, K09.2 ve K09.5 için 30 ana konum, beş karşı örnek ve bir örtük iyelik örneği ayrıldı. İki K07 sorunu ayrı izlenecek. Eski 12 bağın korunması ile yeni öneriler ayrı ölçülecek.

62 dal (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json) · [Paket planı](../p465_eylem_adi_tamlama/DORTLU-PLAN.md)
