# P287 · Çekiliş

15 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Örnekler ve ID’ler](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**Ön sözlük için önerim, etkinlik adı olarak “çekiliş”i korumak ve aynı yazılışa ulaşabilen fiil yollarını açık tutmak.** P21 zaten bu adayları sunuyor. Eski deneylerde, adayların sırası ve seçilen yolun yayımlanması farklı konumlarda sorun çıkarmış.

| Aynı yazılış | Bağlamın desteklediği çözüm | Aşamadaki çıktı |
|---|---|---|
| Mimey çekilişten para kazanmıştır. | çekiliş/NOUN + CASE_ABL | P228 adı seçti. A2, [468, 934, 523] BPE yayımladı. |
| Bu inzivaya çekilişten sonra… | çek/VERB + VOICE_PASS + VN_IS + CASE_ABL | P234 ve sonraki kontroller [141065, 222991, 223157, 223524] yolunu korudu. |

Her iki örnekte de son tür ad, son ek ayrılma eki. İkinci örnekte “inzivaya” hareketin yönünü tamamlıyor. İlkinde kazanılan paranın hangi etkinlikten geldiği anlaşılıyor. “Sonra” tek başına yeterli bir ipucu sağlamıyor. Grup kuraları çekilişinden sonra da, geri çekilişten sonra da kullanılabiliyor.

## Üç eğitim düzeltmesinin başka belgeye aktarımı

[Desen kayıtları](DESENLER.md) bir kampanya belgesindeki “çekiliş”, “çekilişe” ve “çekilişte” hedeflerini ayrı bir eğitim kopyasında çek/VERB yolundan çekiliş/NOUN yoluna çevirdi. P21’in bu yazılışlarla başlayan üç rakip adaylı eğitim satırının tamamında ad adayı mevcut. Sabit sıklık tablosunda üç yazılış da birer kez fiil yoluyla kayıtlı. P226 kendi kopyasında üç yeni hedefi de seçti ve kabul etti.

“13.11.2014 tarihinde yapılan çekilişe 1.557.727 katılım gerçekleşmiştir.” cümlesinde beklenen ID dizisi eğitimdeki “çekilişe” ile aynı, [140315, 223482]. P185’te üçüncü olan ad, P226’da ikinci sıraya çıktı. Birinciyle puan farkı 4,877715’ten 0,983389’a indi. **A3 hâlâ fiil yolunu seçti.** P185’in yayımladığı [141065, 222991, 223157, 223482] dizisinin yerini P226’da [468, 934, 109] BPE aldı. Beklenen ad kabulü gerçekleşmedi.

P225’teki örnek P226 tasarımında görülmüştü. “Bir eve çekilişi” ve “tırmanışına katılan” karşılaştırmalarında beklenen fiil yolu iki modelde de seçildi. İlki BPE’de kaldı, ikincisi morfolojik olarak kabul edildi.

## Başka bağlamlarda aday ve kabul

[Desen kayıtları](DESENLER.md) 14 belgeye ait. Nebraska filminde parasal ödül ile çekiliş bileti ayrı cümlelerde. P227’nin beş hedefi ile P228’den başlayan kural dizisinin on hedefini ilk incelendikleri aşamada birer kez saydık. P226’nın yeniden eğitilen A3 modeli bu dizinin başlangıcı değildi. Sonraki kuralların sonucu P226’daki üç etiket değişikliğine yüklenemez.

| Denetim | Kayıtlı sonuç |
|---|---|
| P185 adayları | Beklenen ad 12 konumda ikinci, üçünde üçüncü |
| P185 seçimi ve çıkışı | 15 fiil kökü seçimi, 14 morfolojik kabul, bir BPE |
| Bağlam kuralı sonrası A3 | 15/15 beklenen ad yolu ve öneri ID’si |
| A2 çıkışı | 0/15 ad kabulü, 15 BPE |

Kurallar adı önceki birincinin hemen üzerinde temsil edilebilen ilk puana taşıdı. Bu sıralama müdahalesi 15 konumda da kayıtlardan doğrulandı. Puanlar birbirine çok yakın. Puan farkını modelin kendi başına öğrendiği güven olarak kullanamayız.

A2 eşiği 0,876024. Beş yalın adın puanları 0,024969–0,030221, on ekli biçimin puanları 0,671472–0,783571. Her iki grup eşik altında. Yalın ve ekli biçimler farklı bağlamlarda geçtiğinden, farkın ne kadarının ekten geldiğini bu kayıtlarla ayıramıyoruz. CALIB’in 24 uyum ve 17 eşik belgesinde ilgili müdahaleleri doğrudan ölçen etiketli örnek yoktu.

## Bilet bağlamı ve dış tanık

[Desen kayıtları](DESENLER.md) iki belgedeki aynı yalın ad yolunu karşılıklı tanık olarak kullandı. A3 sıralaması değişmedi. Her yönde yüzey ve genel yol sayımları 0’dan 1’e çıktı.

| Hedef | Tanıksız A2 | Bir dış tanıkla | Yayımlanan |
|---|---:|---:|---|
| Nebraska · çekiliş biletini | 0,024969 | 0,157680 | BPE [468, 934] |
| By the Way · çekiliş biletleri de sattılar | 0,025162 | 0,158734 | BPE [468, 934] |

İki hedef de tasarımda görülmüştü. Nebraska otomatik kaynak etiketine, By the Way bağlam incelemesine dayanıyor. “Çekiliş için ayrılan konser biletini” kontrolünde “bilet” sözcüğü “konser”e bağlı. Tanık devreye girmedi. 11 özgün kontrol ile 16 düzenlenmiş bağlamda önceki kararlar korundu. Bu kontroller kuralın sınırını gösteriyor. Her eski kararı dilbilimsel olarak doğru saymadık.

## Ön sözlük ve sonraki ölçüm

- Etkinlik adını değerlendirirken katılımı, kazananı, verilen ödülü, kura sonucunu veya biletin hangi etkinliğe ait olduğunu incele. Aynı cümlede para veya bilet geçmesi tek başına yeterli olmasın.
- Adın çekimlerini kök tercihinden ayrı izle. “Çekilişinden” örneğinde üçüncü tekil iyelik ile ayrılma yolu, “çekilişten”de yalın gövde ile ayrılma yolu var. “Çekilişten” ve “çekilişten” kanonik anahtarı paylaşırken fiziksel kök ID’leri farklı.
- Belge dışı değerlendirmede seçilen tam yol ile yayımlanan yolu ayrı say. Bu örnekler sözlükte mevcut bir kökün farklı görevlerde kullanılmasını gösteriyor. Görülmemiş bir kökü bulma başarısı ölçülmedi.

P287, P286’dan üç adresi devralıp 60 adres ekledi. D05’te 63 adres, birleşik arşivde 21.027 kayıt ve 53 kart var. Örnekler, karşılaştırmalar ve düzenlenmiş kontroller aynı başarı paydasında toplanmadı.

Çalışma arşiv incelemesidir. Yorumlar ajan taslağıdır. P21 kilidi, sözlük, eğitim etiketleri ve eski sürümler korundu. Yeni deney, eğitim, yeniden puanlama veya kapalı TEST erişimi yapılmadı.
