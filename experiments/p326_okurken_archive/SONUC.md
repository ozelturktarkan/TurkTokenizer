# P326 · Dokuz “okurken” ve bir “Okurken”

17 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**On konumun tamamında `oku + r + ken` çözümünü öneriyorum.** Kaynak her seferinde `okur` adını seçmiş. P8 ve P15’te fiil seçeneği, P21’de karşılık gelen aday her konumda mevcut. Dokuz belgede on adres ve dokuz farklı metin bulunuyor.

| Anlam | Konum | Farklı metin | Ayırt eden ipucu |
|---|---:|---:|---|
| Metin okuma | 8 | 7 | Yedi konumda belirtme etiketli nesne, birinde eser adı |
| Öğrenim görme | 1 | 1 | Önceki cümlede “Hukuk ve ekonomi okuyorum” |
| Meydan okuma | 1 | 1 | “devlere” ile “meydan oku-” öbeği |

## On bağlam

| TRAIN adresi | Öbek | Kararı destekleyen ilişki |
|---|---|---|
| [Desen kayıtları](DESENLER.md) | gazetesini okurken | Gazeteyi yaşlı adam okuyor. Ayaklarının dibinde yatmaktan hoşlanan hayvan. |
| [Desen kayıtları](DESENLER.md) | mektuplarımı okurken | İyelik yazana ait. Bayıldığı varsayılan kişi mektupları okuyan muhatap. |
| [Desen kayıtları](DESENLER.md) | Siz mektubumu okurken | Okuyucu “siz”, gelecekte dünyada olmayacağını söyleyen kişi “ben”. |
| [Desen kayıtları](DESENLER.md) | Okurken kendi emlak şirketimi kurdum | Şirketin kuruluşu hukuk ve ekonomi öğreniminin sürdüğü döneme bağlanıyor. |
| [Desen kayıtları](DESENLER.md) | Fever Pitch"ini okurken | Okunan esere verilen tepki 3.61.26/6’da “demekten kendimi alamamıştım” ile tamamlanıyor. |
| [Desen kayıtları](DESENLER.md) | bu öyküyü okurken | Öyküyü okumak hüzünlenmeye, fotoğraflara bakmak kendini o coğrafyada hissetmeye bağlanıyor. |
| [Desen kayıtları](DESENLER.md) | devlere açıkca meydan okurken | Takım, galibiyetleriyle güçlü rakiplerine meydan okuyor. |
| [Desen kayıtları](DESENLER.md) | Bunu okurken | “Bunu” takım değişikliği anlatımına gönderme yapıyor. Okurken kızacak kişiler taraftarlar. |
| [Desen kayıtları](DESENLER.md) | Bunu okurken | Önceki iki cümle, hedef cümle ve sonraki cümle 3.217.35–38 ile aynı. |
| [Desen kayıtları](DESENLER.md) | araştırmayı okurken | Anlatıcı araştırmayı okuduğu sırada aklından geçenleri aktarıyor. |

## Hangi ipucu ne zaman işe yarıyor?

**Öykü ve fotoğraflar.** Aynı cümlede kaynak “öyküyü okurken” için `okur/NOUN`, “fotoğraflara bakarken” için `bak/VERB` seçmiş. İki eylemin de kendi tümleci ve bağlandığı bir yargı var. Bu paralellik, ilk öbekte `oku-` seçimini destekliyor.

**Öğrenim.** 3.5.13’te “Hukuk ve ekonomi okuyorum ama işler nedeniyle ara vermek zorunda kaldım” yazıyor. Sonraki cümle “Okurken” ile başlıyor. Örtük etkinliği önceki cümleden bulabiliyoruz.

**Deyim.** 3.208.13’te “devlere” yönelme durumunda. “Meydan” ile “okurken” birlikte bir eylem kuruyor. 3.278.19’daki “Fizik kurallarına meydan okuyorlar” aynı yapının çekimli örneği. Her üç kullanımda da kök ve ek çözümü aynı kalıyor.

## Adaylar ve parça kimlikleri

| Yazım | İlk çözümleme | P21 anahtarı | Kaynak parçaları | Önerilen parçalar |
|---|---:|---:|---|---|
| okurken | 6 | 8 | 38524 + 223366 | 38509 + 224247 + 223366 |
| Okurken | 7 | 9 | 38523 + 223366 | 38507 + 224247 + 223366 |

Kaynak etiketi `okur+Noun+A3sg+Pnon+Nom^DB+Verb+Zero^DB+Adverb+While`. Aradaki sıfır türetim yüzünden anahtar `okur/NOUN + CONV_KEN` oluyor. Önerilen `oku+Verb+Pos+Aor^DB+Adverb+While` ise `oku/VERB + TAM_AOR + CONV_KEN` yolunu veriyor. Son ek iki çözümde de aynı. [Desen kayıtları](DESENLER.md) büyük harfli biçime bir de `okur/PROPN` seçeneği ekleniyor.

## Ayrı tutulan kanıtlar

- [Desen kayıtları](DESENLER.md) içinde `Pitch"ini` etiketsiz. Bu tam yazımla eğitim önbelleğinde satır bulunamadı. “Okurken”in kendi adayları eksiksiz.
- [Desen kayıtları](DESENLER.md) “açıkca” ve “kenidinizi” için önbellek sıfır yol gösteriyor. 3.208.13/23 “açıkca” için ayrıca `NO_NATIVE_PATH` kaydı var. 3.193.68/11 “kenidinizi” etiketsiz. Yazımlara müdahale edilmedi.
- P259 satır 803 (yerel kayıt) içinde 1.18.66/2 için ad yolu seçilmiş ve kaynakla uyduğu için `multi_ok` kaydedilmiş. Aynı yol iç eğitimde dokuz kez görülmüş. Bu iç değerlendirme adresi on hedefin içinde.
- [Desen kayıtları](DESENLER.md) “Uzakname’yi okurken” için ilk yol da kaynakla uyumlu ad yolu. DEV’de tam eşleşme yok. UD TRAIN’de dört tam sözcük ve “okurkenki” içinde bir bileşen var. Bu karşılaştırmalar on öneriye eklenmedi.

## P322’den beri

120 ad köklü konumun (yerel kayıt) 84’ü incelendi. **83 fiil önerisi** iki tekrar nedeniyle 81 farklı metne karşılık geliyor. 2.1.6106/8 “sorunları giderken” henüz açık. İnceleme bekleyen 36 konum var.

Arşiv 30.947 adres ve 429 karta ulaştı. P326’daki 528 adresin 441’i yeni. Öneriler geliştirme amaçlı ajan taslağıdır. Kaynak etiketleri, P21 ve önceki puanlar korundu. Yeni seçici hatası sayılmadı. Eğitim veya deney yapılmadı. Kapalı TEST açılmadı.

## P327 önerisi

[Desen kayıtları](DESENLER.md) “yer” adıyla “ye-” fiilini karşılaştıralım. “Kahvaltısını yerken”, nesnenin önceki anlatımdan anlaşılabileceği bir örnek ve “bir şey yerken içerken” farklı türde kanıt sunuyor.
