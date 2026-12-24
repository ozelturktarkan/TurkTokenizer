# P321 · “Gider” ve “Çözümle” komutları ile 26 “gider”

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**İki başlıkta da ikinci tekil kişi emri öneriyorum.** Küçük harfle yazılan 26 örneğin tamamında **git-** kökü bağlama uyuyor. Bunların 25’inde kaynağın çekimli geniş zaman çözümlemesini korudum. Bir örnekte çekimli fiil ile sıfat-fiil ayrımı açık kaldı.

| TRAIN adresi veya grubu | Kaynak | Bağlam kararı |
|---|---|---|
| [Desen kayıtları](DESENLER.md) · Hataları **Gider** | gider adı, yalın | gider- fiili, emir |
| [Desen kayıtları](DESENLER.md) · Çakışma ve Hataları **Çözümle** | çözüm + le, araç hâli | çözümle- fiili, emir |
| [Desen kayıtları](DESENLER.md) | git- fiili, geniş zaman | Kaynak korundu |
| [Desen kayıtları](DESENLER.md) · bakmaya **gider** gibi | git- fiili, geniş zaman | Kök korundu, iki yol açık |

## İletişim kutusunun adı bir komut içeriyor

> Aşağıdaki resimde Hataları **Gider** iletişim kutusu gösterilmektedir .

Gösterilen şey iletişim kutusu. Başlığın içinde giderilecek şey hatalar. “Gider” sözcüğünü masraf anlamındaki ad olarak okuyunca “Hataları” nesnesini alacak eylem kalmıyor. “Hatayı giderin” ve “kırmızı göz görünümünü giderin” bağlamları da bu eylemi destekliyor. İki “giderin” kaydı ayrıca incelenebilir.

> Çakışma ve Hataları **Çözümle** iletişim kutusunu görüntülemek üzere durum çubuğundan Çöz'ü tıklatın .

Çözümleme komutu başlıktaki iki öğeyi kapsıyor. “İletişim kutusunu” görüntülemek eyleminin, “Çöz’ü” ise tıklatın komutunun nesnesi. [P320’deki iki “Hataları” önerisi](../p320_hatalari_archive/SONUC.md) ayrı sözcüklere ait ve burada yeniden sayılmadı.

| Biçim | Kaynak yolu ve kimlikleri | Önerilen P15 etiketi | Önerilen P21 kimlikleri |
|---|---|---|---|
| Gider | gider/NOUN · 217681 | `gider+Verb+Pos+Imp+A2sg` | 217693 + 224146 + 223829 |
| Çözümle | çözüm/NOUN + CASE_INS · 156367 + 223978 | `çözümle+Verb+Pos+Imp+A2sg` | 156402 + 224146 + 223829 |

Her iki öneride de emir ve kişi ekleri yazıda ek harf taşımıyor. P21’de “Çözümle” için ayrıca “çözüm” adından fiil türeten iki emir yolu var. [Desen kayıtları](DESENLER.md) doğrudan çözümle- kökünü destekliyor. Diğer adayları da sakladım.

## Küçük harfli “gider” nasıl ayrılıyor?

- [Desen kayıtları](DESENLER.md) yön ve amaç bildiriyor. “Hükümetin onayınra gider” ile “ABD ise bir süre sona gider” kayıtlarında olası yazım sorunları var. Ham metinler korundu.
- [Desen kayıtları](DESENLER.md) cümlesinde yüklem harcanacak miktarı bildiriyor. “Temsil giderlerinden” ve “sağlık giderlerini” ise masraf adının çekimli örnekleri.
- [Desen kayıtları](DESENLER.md) cümlesinde kullanıcı iki işi de yapıyor. İkinci çoğul kişi eki “tıklatırsınız” üzerinde. “Gider” için korunan A3sg biçim etiketi, hitap edilen kişinin üçüncü tekil olduğu anlamına gelmiyor.
- [Desen kayıtları](DESENLER.md) ifadesinde “gelini” ilk eylemin nesnesi. Aynı belgedeki beş cümle 120 cümle numarası farkla yinelenmiş. Böylece 26 küçük harfli kullanım 21 farklı metin veriyor.

**Açık karar** 1.13.466/11 “bakmaya gider gibi” öbeğinde. “Bakmaya” amaç bildiriyor, “gibi” bir benzetme kuruyor. Çekimli geniş zaman ve sıfat-fiil yollarının ikisi de kökte 217817, *-er* parçasında sırasıyla 224233 ve 223246 kullanıyor. Çekimli yol ayrıca boş yüzeyli 223729 kişi parçasını içeriyor. [Desen kayıtları](DESENLER.md) farklı yapıları kapsıyor. Tek bir yol önermek için kanıt yetersiz.

## Kaynak ve model kaydı

28 konumun tamamında kaynak anahtarı ve değerlendirilen alternatifler P21’de mevcut. Tüm hedefler iç eğitim grubunda. Aday listesinden model tercihi çıkarılmadı. [Desen kayıtları](DESENLER.md) iki CALIB ve bir DEV kaydında ilk aday kaynakla eşleşiyor. BOUN ile IMST TRAIN içindeki 22 “gider” satırının sekizi tek başına yazılmış. On dördü daha uzun bir biçimin parçası. Bu satırlar ana TRAIN toplamının dışında.

[Desen kayıtları](DESENLER.md) 28.459 adrese ve 379 karta ulaştı. P321 kapsamındaki 702 adresin 537’si yeni. Öneriler uygulanmamış ajan taslağıdır. P21 ve kaynak etiketleri korundu. Eğitim, deney veya yeniden puanlama yapılmadı. Kapalı TEST açılmadı.

## P322 önerisi

[Desen kayıtları](DESENLER.md) kaydının tümünde kaynak **gider** adını seçmiş. Her birinde **git-** fiilinin geniş zamanı üzerine *-ken* getiren aday da var. Sonraki adımda 23 bağlamı ayrı ayrı inceleyip her iki kök yolunu karşılaştıralım.
