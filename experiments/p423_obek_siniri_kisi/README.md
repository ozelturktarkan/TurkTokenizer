# P423 · Öbek sınırı ve yüklem kişisi

[Başlatıcı](BASLAT.cmd) · [İnceleme](INCELEME.md) · Yeni kesitler (yerel kayıt) · [Durum](status.json) · [Sonuç](SONUC.md) · [Makbuz](preparation.json)

Kullanıcı P149 gereği **BASLAT.cmd** dosyasını başlatır. Yerel CPU kullanılır. Hazırlığı tekrar çalıştırmak gerekmez. “Denetliyor” için eksik önbellek kaydı koşuda sabit P21’den istenir. Önceki adaylar ve koşular yeniden üretilmez. Aynı hazırlığın tamamlanmış koşusu varsa başlatıcı kayıtlı çıktıları doğrular.

## Yöntem

[Öbek sınırı kodu](sinir.py) yalnız yerel adayları, kayıtlı öbek izlerini ve hemen sağdaki adayları kullanır. Kayıt adı ve beklenen okuma karar işlevine girmez. [Karşılaştırma](karsilastir.py) eski grup adlarını gözlemler diske yazıldıktan sonra okur.

| İşaret | Ölçtüğü durum |
|---|---|
| E | P422’deki paralel öbeklerin son adlarında aynı aday çözümünde üçüncü tekil iyelik ve belirtme bulunuyor mu? |
| K | İlk tekil ad öbeği ile hemen sonraki yüklemin kişi uyumu nasıl? |
| EK | E varsa kişi uyumu ayrı özne olasılığını açık bırakıyor mu, zayıflatıyor mu? |

K için önce kayıtlı öbeğin bitimi bulunur. İkinci kol varsa onun sonuna, tek zincir varsa zincirin sonuna, aksi durumda ilk başın arkasına bakılır. Bir yalın -mak / -mek geçilebilir. Birim atlanmaz. Noktalama, arama eksiği, özel kontrol, karışık tür, farklı kişi veya kesit sonu ortak kişi kararı verdirmez. Tüm yollar aynı kişiyle bitmelidir. Üçüncü çoğul bu dar kapsamda açık bırakılır. İyelik kişisi doğrudan yüklemin özne kişisi sayılamaz.

Birinci veya ikinci kişiyle uyuşmazlık ve E birlikteyse ayrı özne yorumu zayıflar. Üçüncü tekil ile E birlikteyse özne olasılığı korunur. Diğer durumlarda EK ayrım yapmaz. Mastar ile sonraki yüklem arasında özne paylaşımı kanıtlanmış sayılmaz. Hiçbir işaret otomatik morfolojik seçim yapmaz.

## Kapsam ve çıktı

P422 ZED’i karşılaştırma temeli olarak seçtik. Kayıtlı 201 bağ içinde yalnız eski tek gerekçesi `bare_compound` olan iki bağ gözlenir. EK özne yorumunu zayıflatırsa deneme sütununda ilgi bağı askıya alınır. Diğer 199 bağ aynen taşınır. Beş eski ve altı yeni ek kesit yalnızca bağlam incelemesidir. Üç yazım ve 52 aday eksikliği ayrı kalır. K04.2, uzak fiilimsi kapsamı, P21, A2/A3, etiketler ve kapalı TEST korunur.

- `runs/<kimlik>/run.log` ve `status.json` ilerlemeyi kaydeder. `LATEST_COMPLETE.txt` tamamlanan koşuyu gösterir.
- `baglar.jsonl` 201 bağ ile 11 kesiti türüne göre ayırır. Öbek aralıkları sıfırdan başlar, bitiş indisi dışarıda kalır. Kişi kararında incelenen adaylar saklanır.
- `hedefler.json` önceki 37 izlenen bağ ve 11 ek kesiti içerir. `result.json` 13 gözlem, karşılaştırmalar ve grup sayılarını içerir.
- `SONUC.md` insan tarafından okunabilir özeti ve `receipt.json` koşu makbuzunu verir.
