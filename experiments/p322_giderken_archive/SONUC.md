# P322 · “giderken” ve “Giderken” için kök seçimi

17 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Her cümle ve gerekçesi](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**23 konumun 22’sinde git- fiilinden kurulan zarf-fiili öneriyorum.** Kalan teknik cümlede “sorunları giderirken” kastedilmiş olabilir. Yazımı ve etiketi açık bıraktım.

| Yazım | TRAIN konumu | git- önerisi | Yazım açık |
|---|---:|---:|---:|
| giderken | 22 | 21 | 1 |
| Giderken | 1 | 1 | 0 |
| Toplam | 23 | 22 | 1 |

Kaynak 23 konumun tamamında **gider** adını seçmiş. P8, P12 ve P15 aynı etiketi taşıyor. 13 belgedeki 23 adres 22 farklı metne karşılık geliyor. 3.304.78/1 ile 3.304.198/1 “Ölüm giderken, arkasında sadece acı bir haber bırakır” cümlesinin iki kaydı. Bu yüzden 22 etiket önerisi 21 farklı metne dayanıyor.

## Hareketi bağlamda tanımak

| Bağlam | Konum | Ayırt edici ilişki |
|---|---:|---|
| [Desen kayıtları](DESENLER.md) | 10 | “Piyanoya giderken” yer, “ilkokula giderken” okula devam edilen dönem bildiriyor. |
| [Desen kayıtları](DESENLER.md) | 5 | “Onu nehre doğru giderken gördüm” cümlesinde “onu” görmenin nesnesi. |
| [Desen kayıtları](DESENLER.md) | 7 | “Veda edip giderken” ifadesini bir sonraki cümlede “Giderken” izliyor. Ayrılış aynı kişiye ait. |
| [Desen kayıtları](DESENLER.md) | 1 | “Sorunları” belirtme eki taşıyor. Sorun çözme eylemi bekleniyor. |

“Aleksandra Semyonovna eve giderken Nelli ağlamaklı oluyordu” örneğinde giden kişi Aleksandra, ağlamaklı olan Nelli. “Askerlerin bindiği araç giderken ben de kaldırıma oturup…” cümlesinde hareket eden araç. Bu yüzden zarf-fiille ana eylemin öznesinin aynı olmasını koşul saymadım.

## Teknik cümle neden açık?

> Hata Ayıklama olayları geliştiriciler tarafından programla ilgili sorunları **giderken** kullanılır .

[Desen kayıtları](DESENLER.md) içinde kullanılan araç “Hata Ayıklama olayları”. [P300](../p300_olaylari_archive/SONUC.md) aynı cümlenin /2 konumundaki “olayları” tamlamasını korumuştu. Sorunları ortadan kaldırmak için gereken fiil **gider-**. Aynı belgede üç karşılaştırma var.

- 2.1.1723/3 “Ağ erişimi sorunlarını **giderirken**”
- 2.1.1824/3 “Ancak bir sorunu **giderirken**”
- 2.1.5463/5 “sorunları **gidermek** için”

İlk iki kayıt, özgün sözcükte *-ir-* eksik olabileceğini düşündürüyor. “Giderken” için kayıtlı sekiz aday arasında **gider- fiiliyle** başlayan yol yok. “Giderirken” ayrı bir yazım ve [Desen kayıtları](DESENLER.md) taşıyor. Özgün sözcüğe başka yazımın yolunu atamadım. Bu adresi seçici hatası olarak saymadım.

## Aynı -ken, farklı kök ve kip

| Kullanım | Kanonik yol | Parçalar | Kimlikler |
|---|---|---|---|
| Küçük harfli kaynak | gider/NOUN + CONV_KEN | gider + ken | 217683 + 223366 |
| Küçük harfli öneri | git/VERB + TAM_AOR + CONV_KEN | gid + er + ken | 217817 + 224233 + 223366 |
| Büyük harfli öneri | git/VERB + TAM_AOR + CONV_KEN | Gid + er + ken | 217813 + 224233 + 223366 |
| Ayrı karşılaştırma | gider/VERB + TAM_AOR + CONV_KEN | gider + ir + ken | 217695 + 224237 + 223366 |

Kaynağın seçtiği (yerel kayıt) `gider+Noun+A3sg+Pnon+Nom^DB+Verb+Zero^DB+Adverb+While` etiketinde aradaki **Verb+Zero** önceki grubu fiile geçiriyor. Bu nedenle ad köküyle başlayan yol da CONV_KEN ile bitiyor. Kök kararı için son ekin kimliği tek başına yetersiz.

Önerdiğim `git+Verb+Pos+Aor^DB+Adverb+While` seçeneği her adreste mevcut. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) burada Aor için TAM_AOR, fiilin ardından While için CONV_KEN seçiyor. PART_AOR, AorPart etiketine karşılık geliyor. COP_WHILE ise önceki grup fiil veya zarf dışında kaldığında kullanılıyor. [Desen kayıtları](DESENLER.md) ayrı saklandı.

## Benzer kaynak etiketlerinin taraması

Geniş zamanlı -ken adayı bulunan 723 TRAIN konumunda (yerel kayıt) kaynak 584 kez bu tür bir yol seçmiş. 120 konumda ad, 19 konumda sıfat kökünü Verb+Zero ve While izliyor. **120 ad köklü kaydın tamamında** P21’de fiil + TAM_AOR + CONV_KEN adayı bulunuyor. Bunların 23’ü bu incelemenin hedefleri. Kalan 97 konumda hata kararı vermedim.

[Desen kayıtları](DESENLER.md) P21’in ilk adayı kaynakla eşleşiyor. Her ikisi de gider adını kullanıyor. Dört cümlenin bağlamı hareket yorumunu destekliyor. Bu kayıtlar ayrıca incelenebilir. BOUN TRAIN’deki on aralık P321 ile aynı adresler. IMST TRAIN’de beş örneğin tümünde kök git ve fiil biçimi zarf-fiil. Bu karşılaştırmalar 23 TRAIN hedefine eklenmedi.

Arşiv 28.916 adres ve 389 karta ulaştı. P322’de işlenen 586 adresin 457’si yeni. Sonuçlar geliştirme amaçlı ajan taslağıdır. Metinler, kaynak etiketleri ve P21 korundu. Deney başlatılmadı, puanlar değiştirilmedi ve kapalı TEST açılmadı.

## P323 önerisi

[Desen kayıtları](DESENLER.md) örneğinde kaynak **gelir** adını seçmiş. “Gözlerinden yaşlar gelirken” ve “eve gelirken” gibi kullanımlarda gel- fiilinin hangi anlamı taşıdığını ve aday yolunu birlikte inceleyelim.
