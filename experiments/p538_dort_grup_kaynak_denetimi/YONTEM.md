# P538 · Yöntem ve sayım

Temel koşul P537 ortak seçimi `ek37`. P537 dar seçimi `dar37` ikinci referans. 6.937 eşleşme dört ana dalın 7.632 puanlanabilir tek önerisine aittir. 295.907 konum, taramanın kapsamıdır. Tekrarlı TRAIN ölçümü bağımsız değerlendirme veya yeni sözcüğe aktarım kanıtı sağlamaz.

## Dört grup

| P536 öncesindeki öneri geçmişi | Konum | Kaynak incelemesi | Kuralın aradığı kanıt |
|---|---:|---:|---|
| Önceki seçim | 16 | 4 | Aynı dış çekimde kök ve türetim, ad çekimleri, mastar ve öbek sonu |
| İnceleme önerisi | 91 | 77 | Tamlayan ile nesne bağının kapsamı, fiilimsi ve çatı |
| K02.2 öneri dışı | 124 | 44 | Belirleyici, derece, sıfat, ad, zarf veya çekimli fiil |
| K04.2 öneri dışı | 79 | 27 | İyelikli baş, niteleme, kesmeli özel ad, iyelik ile belirtmenin aynı yolda görünmesi |
| Toplam | 310 | 152 | 198 ayrı yazım, K02.2’de 134 ve K04.2’de 176 konum |

P538 bir sözcük veya adres listesine göre seçim yapmaz. P536’nın öneri geçmişi her izinli rakip anahtar için yeniden kurulur. Öncelik P532 seçimi ve P533 önerilerinde, sonra P535’in sıfır düzeyli yol önerilerindedir. Geri kalanlar dalına göre ayrılır. Dört koşul da 5.828 etkin adreste kendi grubundaki rakipleri sınar. Tek bir adreste farklı gruplardan rakip bulunabilir. Ölçümde 310 adres kaynak anahtarının geçmişine göre ayrık gruplara girer. P536 sonunda 243 yol yalnız incelemede, 67 yol öneri dışında kalmıştı.

## Karar

- K02.2’de eksiz sıfat ile ikinci tekil veya birinci çoğul iyelik yarıştığında, ad kökünün çekim desteği varsa sıfat önerisi sıfır düzeyinde kalır. Çekim desteği yoksa derece veya eş görevli niteleme 3, sağdaki ad desteği 2 düzeyinde kanıt sağlar. Eşitlik hâli (`CASE_EQU`) için derece kuralı ayrı değerlendirilir.
- Eski kararlar ve adaylar P501 gözlemleri ile P508 önbelleğinden yeniden üretilir. Her cümlede önceki P537 izinin tüm alanları eşit olmalıdır. Bir konumda P21’in ürettiği ve varsa izin kümesinin kapsadığı yolların her biri karşılaştırılır. Adaylar birleştirilmez.
- İlave pencere en fazla iki sözcük sola ve dört sözcük sağa uzanır. Sağdaki fiilimsi aramasında gerekli çatı ve kişi tek bir yolda aranır. Edilgenlik, başka bir yüklem, tamlayan veya edat aramayı sınırlayabilir. Bağlaç bağlantısı yalnız komşu işareti olarak kullanılır. Açık tamlayan tek başına belirtme seçtirmez. “Aldığın görevi hatırla” için sıfat-fiil ve etken yüklem, “Kitabın özelliği” için öbek sınırı incelenir. Bu işaretler fiilin geçişliliğini kesinleştirmez.
- Düzey 0 kayıt, 1 geniş, 2 ortak, 3 dar kanıttır. P535 ortak, P536 dar veya P537 ortak kararında pozitif kanıt varsa rakip en fazla 1 alır. Dört tek dal ve `ek38` için alt sınır 2, `dar38` için 3 ve `genis38` için 1’dir. Eşiği geçen en güçlü yol tekse seçilir. Eşitlikte veya kanıt yokluğunda P537 ortak seçimi kalır. Geniş koşul önceki kararların kayıp riskini de ölçer.
- `offered_count` tüm izinli rakipleri, `enabled_count` düzeyi en az 1 olanları kapsar. `aday_denetimi_310.tsv` içinde `proposed` ilk düzey, `level` önceki kanıttan sonraki düzeydir. `stage` kaynak seçiminin hangi aşamada kaldığını gösterir. Başarı, kaynağın tüm kanonik yoluyla eşleşmedir.

## Kaynak şüphesini sayma

Kaynak notları (yerel kayıt) P537’nin kayıtlı kısa bağlamlarından koşu öncesi hazırlanmış ajan yorumlarıdır. Tamlayan ve iyelik için 74, nesne bağı için 17, hâl yönetimi için 22, kişi veya sayı için 15 ve kök veya tür için 24 konum işaretlendi. Örneğin “yolu kaldırın” için belirtme, “o ana kadar” için yönelme yeniden değerlendirilebilir. Her adresin tek bir öncelikli gerekçesi var. 152 kaydın hatalı olduğu doğrulanmadı. Diğer 158 adres için de doğruluk varsayılmaz.

Notlar yalnız hazırlıkta grup bütünlüğü ve izler kapandıktan sonra raporlama için okunur. Kaynak, adres etiketi, koruma üyeliği ve ajan notları P538 kararına girmez. 152 adres tam sayımda kalır. Önceki “kaptan”, “Venüs’ü”, iki “özelliği” ve iki “neden” ayrıca izlenir. Bu altı kaydın ikisi odakta, dördü korumadadır. İki kez toplama yapılmaz.

## Koruma

5.828 etkin konum, 5.500 eşleşme, 310 uyuşmazlık ve 18 aday eksiğinden oluşur. Diğer iki ana dalda 1.437 eşleşme ile 385 uyuşmazlık vardır. Önceki 373 kontrol bu 385’e dahildir. Etkin alan dışında yollar değişemez. 100 çelişkinin adresleri aynı kalmalıdır.

Her koşulda hem kazanım hem kayıp raporlanır. Son toplam 6.937 + kazanım − kayıptır. Bir yanlışın başka bir yanlışa geçişi ve puan dışı değişimler ayrı yazılır. 1.834 kişi, 41 zarf, 257 eski eşleşme ve 17 risk adresi ayrıca karşılaştırılır. Kontrol gruplarında önceden var olan kayıplar P537 sütunundan okunur. Başarıyla biten koşu üretim için otomatik kabul anlamına gelmez.
