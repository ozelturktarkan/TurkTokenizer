# P39 — Kaynak onarımı ve bağlam denetimi

**22 MDN ve 3 Journo adayındaki çıkarım kalıntıları giderildi.** Yeni taramadaki 33 kaynak, 16 aday alıntı sağladı; bağlam incelemesinden 13 yeni aday geçti. Havuz 590 metne, ajan ön denetimini geçen sayı 545 metne ulaştı. Kaynak/yayıncı sınırları altındaki kapasite **72/84** oldu. Bu kaynak hazırlığıdır; model doğruluğu veya dondurulmuş son küme değildir.

## Onarılan sorunlar

MDN'nin resmi [KumaScript makroları](https://github.com/mdn/yari/tree/3d6a8ade29a3e2d324341f7ab56b75cb59a67def/kumascript/macros) okunarak bağlantıların görünen etiketleri çıkarıldı. `EventHandler` sonrasındaki Türkçe ek, açıkça verilen bağlantı başlığı ve `<canvas>` gibi öğe adı korunur. Gezinme, tablo ve dış etkileşimli örnek bileşenleri, mevcut metin çıkarma kapsamı dışında tutuldu. Bu işlem tam bir tarihsel MDN görüntüleme motoru değildir; kaynak kurallarına dayalı sınırlı bir metin izdüşümüdür. Desteklenmeyen makrolar ve kod içindeki makro benzeri yazımlar değiştirilmez. Eski `bug` makrosunun kaldırılmadan önceki resmi sürümü de yakalandı.

Journo açılır kutularının başlıkları [Meks'in resmi kaynak kodundaki](https://plugins.svn.wordpress.org/meks-flexible-shortcodes/trunk/inc/callbacks.php) kurala göre korundu; yalnız metin üretmeyen sarmalayıcı ve ayırıcı işaretleri çıkarıldı. 25 adayın seçilmiş kaynak blok aralığı ve alanı değişmedi. Önce/sonra hash'leri, özgün makrolar, yerine yazılan etiketler ve ofsetler kaydedildi. Bütün önceki sürümler korunuyor.

Yeni Vikipedi kaynaklarının 10'unda paragraf içindeki dipnot/arayüz düğümleri kaynak HTML sınıflarıyla ayrıldı. Köşeli parantezleri veya sayıları genel olarak silen bir kural kullanılmadı. Japonca sözcükler ve doğal yabancı ifadeler korunur.

İki eski marka adayının odak sayımı yalnız URL sunucu adlarına dayanıyordu; bunlar seçim engeline alındı. Yeni yabancı sözcük adaylarında `çalışma modeli`, `model verileri`, `modeller` gibi kullanımların tek başına yabancı sözcük kanıtı sayılamayacağı görüldü. Üç yeni aday bu nedenle yeterli odak koşulunu karşılamıyor. Bu sınırlı bağlam incelemesi morfolojik gold değildir ve bu sözcüklerin BPE'ye gitmesi gerektiğini söylemez.

## Kaynak çeşitliliği ve örtüşme

| Alan | Havuz | Ajan ön denetimini geçen | Kurallarla kapasite |
|---|---:|---:|---:|
| Sıradan Türkçe | 215 | 215 | 12/12 |
| Sohbet | 68 | 54 | 6/12 |
| Teknik metin | 83 | 83 | 10/12 |
| Özel ad / marka | 103 | 101 | 12/12 |
| Yabancı sözcük | 45 | 16 | 9/12 |
| Kod / URL | 33 | 33 | 11/12 |
| Bileşik sözcük | 43 | 43 | 12/12 |

198 örtüşen çift yeniden incelendi: {'SHARED_SOURCE_FAMILY_AT_MOST_ONE_SELECTED': 30, 'DISMISSED_NON_DIAGNOSTIC_COMMON_CONTENT': 168}. Açıklanmamış aday sayısı 0. Kaynak aileleri için en fazla bir belge kuralı korunuyor. Dipnotların çıkarılması veya makroların çözülmesi eski alarmları silmedi; önceki ham metinler ve inceleme kayıtları saklanıyor. Kapsam, P36'nın bildirilen sonlu tarihçe indeksidir; indekslenmemiş veri, çeviri kökeni ve sözlük kaynakları bakımından tam bağımsızlık iddiası yok.

45 adayın somut engeli var: {'SPECIALIST_FOREIGN_FOCUS_INSUFFICIENT_AFTER_BOUNDARY_REVIEW': 25, 'NAME_FOCUS_RESTING_ON_URL_HOSTNAMES': 2, 'REPEATED_CONTEXT_WITHIN_DOCUMENT_REQUIRES_REVIEW': 1, 'ADMINISTRATIVE_ANNOUNCEMENT_NOT_DIALOGUE': 1, 'SOURCE_USAGE_RIGHTS_PENDING': 13, 'FOREIGN_CONTEXT_REVIEW_INSUFFICIENT': 3}. Ajan ön denetimi, son kaynak kökeni/lisans istisnası onayı veya bağımsız insan incelemesi değildir. Nihai seçilmiş belge ve insan gold'u sayısı sıfırdır.

Sohbet kaynakları ayrıca araştırıldı. YazBel'de sertifika adı uyuşmazlığı, Mozilla Support'ta istemci doğrulama sayfası görüldü; bunlar aşılmadı veya doğal metin sayılmadı. [Pardus forum şartları](https://forum.pardus.org.tr/tos), [Mozilla genel şartları](https://www.mozilla.org/en-US/about/legal/terms/mozilla/) ve [Discourse Meta şartları](https://meta.discourse.org/tos), incelenen kullanıcı mesajlarının tamamını açık lisanslı saymaya yeterli bir dayanak sağlamadı. Blog, yazılım veya harita lisansı forum katkılarına genellenmedi. Açık topluluk konuşmaları gündelik sohbet çeşitliliğini de tek başına karşılamıyor.

## Doğrulama ve sonraki adım

32 yazılım testi, 590 adayın kaynak aralığı/hash/Unicode ofset denetimi, 233 kaynak blok dönüşümü ve 45 başarılı HTTP yakalamasının hash denetimi geçti. HTTP 200 dönen iki istemci doğrulama sayfası kaynak havuzuna girmedi. P37, P38, kapanış makbuzu ve sabit P21 kimlikleri doğrulandı. A1/A2/A3, ID sözlüğü ve BPE değişmedi; eğitim, model çıkarımı veya kapalı TEST erişimi yapılmadı.

Darboğaz, çok sayıda aynı yayıncı metni toplamaktan çok eksik yayıncı ve bağlam türleridir. Kalan ihtiyaçlar: Sohbet 6, Teknik metin 2, Yabancı sözcük 3, Kod / URL 1 kaynak yeri. Sonraki tur bu eksiklere yönelmeli; aynı yayıncıdan fazladan adaylar sınırı aşamaz. Uygun köken ve kullanım dayanağı olan gündelik konuşmalar özellikle gerekli. Kaynak kaydı ve alan incelemesi tamamlanınca 84 ham alıntı dondurulur; iki bağımsız insan incelemesi ve uyuşmazlık çözümü hazırlanır; sonra tek sabit P21 ölçümü yapılır. Henüz insan incelemeciler atanmadı. Bu havuz üzerinde P21 ayarı yapılmamalı.

Güncel giriş `results_architecture_p39/completion.json`; ham havuz `refined-candidate-pool.jsonl.gz`, kayıt `reviewed-registry.jsonl.gz`, kaynak düzeltmeleri `projection-evidence.jsonl.gz` ve `source-context-review.json`, erişim/kullanım koşulları `source-access-and-rights-review.json` dosyalarıdır. `initial-*`, `candidate-pool` ve `repaired-parent-pool` ara aşama kanıtlarıdır.
