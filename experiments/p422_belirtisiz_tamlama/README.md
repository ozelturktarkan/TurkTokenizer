# P422 · Belirtisiz tamlama için ek bağlam

[İki örneğin karşılaştırması](INCELEME.md) · [Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık makbuzu](preparation.json)

P149 uyarınca kullanıcı **BASLAT.cmd** dosyasını çalıştırır. Yerel Python ile CPU’da çalışır. Eğitim ve yeni aday üretimi yok. Hazırlık betiğini çalıştırmak gerekmez. Aynı hazırlıkla bitmiş bir koşu varsa başlatıcı makbuzlu çıktıları doğrular.

## Deney

P420 ve P421’in saklanmış bağları üzerinden yalnız TK gerekçesi tek başına `bare_compound` olan bağlar üzerinde karşılaştırma yapılır. Yüzey adı, kayıt kimliği ve önceki değerlendirme notları karar işlevine girmez. Kayıtlar yazıldıktan sonra P420 inceleme notları ve P421 beklentileri sayımda kullanılır.

| Kip | Yalın ad alternatifi bulunduğunda işlemi |
|---|---|
| TK | P420’nin kayıtlı kararını korur. |
| U | Yalın ad yolunu uyarı sayar. İlgi bağını varsayım listesine döndürür. |
| Z | Başın hemen sağında dış hâlle biten bir ad zinciri varsa bağı askıda tutar. |
| ZE | Ayrıca bir bağlaçla başlayan ikinci kolda yalın bir ad ve aynı kök dizisini arar. |
| ZED | Ayrıca ilk ara adın solda yalın, sağda üçüncü kişi iyelikli okunabilmesini arar. |

Z, ZE ve ZED’de incelenemeyen bağlam önceki askıyı korur. Ek kanıtın görülmediği incelenebilir bağlamda bağ varsayım olarak kalır. Hiçbir kip aday seçmez. P419 kapsam engeli, diğer askı gerekçeleri, P416 kişi davranışı ve fiilimsi bağlantıları değişmez.

## Tanıkların kapsamı

[Bağlam kodu](baglam.py) hemen sağdaki bir ila üç adı izler. Ara adlarda yalın veya üçüncü kişi iyeliği ve isteğe bağlı çoğul, son adda ise üçüncü kişi iyeliği ile aynı aday üzerindeki dış hâl aranır. İkinci kolun ilk yalın adından sonra aynı sayıda adın kökleri sırasıyla örtüşmelidir. Son adda sayı, iyelik ve hâl olayları tam eşleşir. ZED için geçiş ilk ara adın aynı köküne aittir. Kısa dizide ara ad yoksa bu işaret üretilemez. Çekimli fiil gözlemi bilgi amaçlıdır.

Bağlaçtan önce en fazla bir dengeli, iç içe geçmeyen, bir ila on iki birimlik parantez açıklaması okunabilir. Parantezin içinden bağ kurulmaz. Bağlaç için P21’de yalın CONJ adayı aranır. Arama aynı cümlede kalır. Eksik hizalama, tarama veya özel kontrol konumu kullanılamaz. P417’nin üç yazım ve 52 aday eksikliği ayrı kalır. İnceleme yalnız önceden kaydedilen P21 yollarını kullanır.

## Çıktılar

- [Koşu yöneticisi](run.py) kaynak ve paket özetleri ile P21 kilidini doğrular. [Yapısal sınamalar](kontrol.py) koşunun başında çalışır.
- `runs/<kimlik>/run.log` ve `status.json` ilerlemeyi gösterir. `LATEST_COMPLETE.txt` biten koşuyu işaretler.
- `baglar.jsonl` önceki 201 bağı ve beş ayrı tanık denemesini içerir. İzlerdeki sağ bağlam dizinleri saklanan sözcük listesinin sıfır tabanlı indisleridir. TRAIN kesitlerinde kaynak konum için `start` eklenir.
- `hedefler.json` 32 eski açık veya askıdaki bağ, beş P421 bağı ve ayrı işaret örneklerini taşır. `result.json` kipleri ve değişen çiftleri, `SONUC.md` özeti, `receipt.json` çıktı özetlerini tutar.

Sonuçlar ajan taslağı ve geliştirme denetimidir. Bağımsız değerlendirme, kapalı TEST, üretim değişikliği veya model eğitimi yoktur.
