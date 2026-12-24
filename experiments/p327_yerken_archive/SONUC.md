# P327 · Yedi “yerken” örneği

17 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Beş belgedeki yedi farklı metnin tamamında `ye + r + ken` çözümünü öneriyorum.** Kaynak her seferinde `yer` adını seçmiş. Fiil seçeneği P8 ve P15’te, karşılık gelen aday P21’de yedi konumda da var.

Dört örnekte yenen şey belirtme eki almış. İki örnekte belirtme eki yok. Bir örnekte yenen şeyi önceki cümlelerden anlıyoruz. Bu dağılım, yalnız belirtme ekine bakan bir kuralın üç kullanımı gözden kaçıracağını gösteriyor.

| TRAIN adresi | Öbek | Bağlamın gösterdiği ilişki |
|---|---|---|
| [Desen kayıtları](DESENLER.md) | Anne kahvaltısını yerken | Anne kahvaltısını yiyor ve Papazı seyrediyor. İki nesne ayrı eylemlere bağlı. |
| [Desen kayıtları](DESENLER.md) | yerken ağzımıza gelirdi | Önceki iki cümle ekmek dilimini anlatıyor. Ağza gelen iğne, yenen ekmek. |
| [Desen kayıtları](DESENLER.md) | dilimlerimizi yerken | Anlatıcı ve Joe ekmek dilimlerini yerken lokmalarını karşılaştırıyor. |
| [Desen kayıtları](DESENLER.md) | yavaşça yemeğini yerken | Joe’nun yemek sırasındaki ruh hâli “rahatsız ve düşünceliydi” sözleriyle anlatılıyor. |
| [Desen kayıtları](DESENLER.md) | dağ tavuğunun nefis etini yerken | Hayal edilen sofrada et yeme eylemine, hoş sözler düşünme eylemine bağlı. |
| [Desen kayıtları](DESENLER.md) | Karnıyarık, yaprak sarması ve irmik tatlısı yerken | Listenin tamamı yeme eyleminin nesnesi. “Tatlısı” üzerindeki ek tamlamaya ait. |
| [Desen kayıtları](DESENLER.md) | bir şey yerken içerken | “Bir şey” eksiz nesne. “İçerken” ve “yaparken” aynı davranışın görüldüğü başka durumları anlatıyor. |

## Aynı cümlede üç zarf-fiil

3.298.135 kaydında kişi alışveriş yaparken, bir şey yerken ve içerken kalorilere bakmadan duramıyor. Kaynak, üç paralel yapıdan ikisinde fiili seçmiş.

| Sözcük | Kayıtlı P21 kaynak anahtarı | İnceleme |
|---|---|---|
| yaparken | `yap/VERB + TAM_AOR + CONV_KEN` | Fiil etiketi korunuyor |
| yerken | `yer/NOUN + CONV_KEN` | `ye/VERB + TAM_AOR + CONV_KEN` öneriliyor |
| içerken | `iç/VERB + TAM_AOR + CONV_KEN` | Fiil etiketi korunuyor |

“Yerken içerken” birlikteliği, nesne ve kalori bağlamıyla birlikte güçlü bir ipucu. Tek başına yan yana gelen iki `-ken` biçimini otomatik düzeltme kuralına dönüştürmedim.

## Önceki cümleden gelen nesne

1.9.208’de tereyağlı ekmek hazırlanıyor. 1.9.209’da dilim önlüğe bastırılıyor. 1.9.210’da “Bazen orada iğne olurdu ve yerken ağzımıza gelirdi” deniyor. İğne “gelirdi”nin öznesi. Yeme eyleminin nesnesi önceki anlatımdan tamamlanıyor.

İki komşu etiketi (yerel kayıt) ayrıca incelemeye ayırdım.

- **1.9.209/5 “dilimi”** için kaynak `dil + im + i` seçmiş. Ekmeğin bir parçası kastedildiği için `dilim + i` adayı daha uygun görünüyor.
- **1.9.222/13 “dilimleri”** için kaynak çoğul ve üçüncü tekil iyelik seçmiş. “Dilimleri birbirimize göstererek” öbeğinde çoğul ve belirtme seçeneği incelenebilir. Bu sözcük aynı cümledeki “dilimlerimizi”den ayrı.

İkisi de yedi önerinin dışında. Önceki [Desen kayıtları](DESENLER.md), [Desen kayıtları](DESENLER.md) ve P278 “bakmadan” (yerel kayıt) incelemeleri yeniden sayılmadı.

## Adaylar ve sayım

| Karar | P15 etiketi | Yüzey | Kimlikler |
|---|---|---|---|
| Kaynak | `yer+Noun+A3sg+Pnon+Nom^DB+Verb+Zero^DB+Adverb+While` | yer + ken | 71195 + 223366 |
| Öneri | `ye+Verb+Pos+Aor^DB+Adverb+While` | ye + r + ken | 71071 + 224247 + 223366 |

Her konumda [Desen kayıtları](DESENLER.md) var. Ad yolunda araya giren `Verb+Zero` nedeniyle son olay iki çözümde de `CONV_KEN`. Ayrımı kök ve `TAM_AOR` yapıyor. Yedi örneğin hepsi iç eğitimde. İç değerlendirme, CALIB, DEV, BOUN TRAIN ve IMST TRAIN dökümlerinde tam “yerken” eşleşmesi yok.

P322’de ayrılan 120 ad köklü konumun (yerel kayıt) 91’i incelendi. **90 fiil önerisi** iki tekrar nedeniyle 88 farklı metni kapsıyor. 2.1.6106/8 “sorunları giderken” açık. İnceleme bekleyen 29 konum var.

Arşiv 31.625 adres ve 439 karta ulaştı. P327’deki 764 adresin 678’i yeni. Bu çalışma geliştirme amaçlı ajan taslağıdır. Kaynak etiketleri, P21 ve geçmiş puanlar korundu. Yeni seçici hatası sayılmadı. Eğitim veya deney yapılmadı. Kapalı TEST açılmadı.

## P328 önerisi

[Desen kayıtları](DESENLER.md) düşünür adı ve düşün- fiili birlikte değerlendirilebilir. “Pazarı düşünürken”, “anladığını düşünürken” ve iki “diye düşünürken” örneği, düşüncenin nesnesini farklı biçimlerde gösteriyor.
