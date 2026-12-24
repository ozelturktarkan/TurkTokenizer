# P420 · Yerel karşılaştırma

[Başlatıcı](BASLAT.cmd) · [Dört örneğin incelemesi](INCELEME.md) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık makbuzu](preparation.json)

**BASLAT.cmd** dosyasını çift tıkla. Kayıtlı yerel Python ortamını ve P418–P419 önbelleklerini kullanır. Önce dosyalar ve [yapay sınamalar](kontrol.py) denetlenir. Ardından [karar bileşeni](uyum.py) ve [karşılaştırma](pilot.py) çalışır. P418 ve P419 deneyleri yeniden başlatılmaz.

| Görünüm | İzlenen fark |
|---|---|
| P419 | Birleşik RF görünümünden kayıtlı başlangıç |
| T | Yalın ad ile ilgi hâli veya ilgeç ile ilgi hâli arasındaki bağlamsal çakışma |
| K | Aynı tamlayan anahtarıyla uyumlu yerel iyelik ve fiilimsi iyeliği |
| TK | T ve K ile birlikte, farklı ad ve zamir okumalarının iki başta gösterdiği kişi uyumu |

TK, T ve K sonuçlarının yanında yalnız iki bilgi birlikteyken ortaya çıkan zamir durumunu da denetler. Raporun son sütunlarında hangi koşulun etkili olduğu yazılır.

## İzlenecek gruplar

97 cümlede kayıtlı 196 çiftin 164’ü kapalı kalır. 32 koşullu varsayım yeniden değerlendirilir. Önceki anahtarlar, seçenekler ve uzak baş kanıtı çıktı dosyasına kaydedilir. Eski taslaklar ve izleme grupları yalnız [karşılaştırma](pilot.py) aşamasında değerlendirmeye girer.

- 101 hedefte 22 önceki eşleşmenin korunan ve askıya alınanları. Aynı metin ve konum tekilleştirilince 98 hedef kalıyor.
- Hedef dışındaki 10 ilişkide önceki incelemeye göre üç yanıltıcı, bir belirsiz ve altı bağlama uygun varsayım. Aynı disk örneği iki adreste yer alıyor.
- P418’deki ilk beş varsayım, 12 fazladan çift ve dört fiilimsi kontrolü. Üç yazım ve 52 eski aday eksikliği dışarıda tutuluyor.

**V** koşullu varsayımın sürdüğünü, **A** askıya alındığını gösterir. Doğru çözüm veya yeni aday sayısı olarak yorumlama. Kayıtlar aynı Ana TRAIN arşivinde geliştirilmiş ajan taslaklarıdır. Kaynak etiketleri, model, A2/A3 ve P21 değişmez. Eğitim yok. Kapalı TEST kullanılmaz.

## Dosyalar

[status.json](status.json) ilerlemeyi gösterir. Son koşu adı `LATEST_RUN.txt`, son başarıyla tamamlanan koşu `LATEST_COMPLETE.txt` içinde tutulur. Ayrıntılar `runs/<kimlik>/` altındaki `run.log`, `baglar.jsonl`, `hedefler.json`, `result.json`, `SONUC.md` ve `receipt.json` dosyalarına yazılır. Başarıyla tamamlanan aynı hazırlık yeniden başlatılırsa mevcut makbuzlu sonuç kullanılır.
