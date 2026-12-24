# P425 · Bağlaç engelli 1.845 bağ

[Başlatıcı](BASLAT.cmd) · [Yöntem](YONTEM.md) · Adresler (yerel kayıt) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık](preparation.json)

Kullanıcı P149 gereği **BASLAT.cmd** dosyasını çalıştırır. Yerel Python 3.11 ve CPU kullanılır. Hazırlık betiğini yeniden çalıştırmak gerekmez.

[P424 kayıtlarında](../p424_train_kapsam/KOSU-INCELEMESI.md) P419’dan sonra yalnız eşgüdüm engeli taşıyan 1.845 bağ var. Bunlar 1.736 cümle kaydına ve 249 belgeye yayılıyor. Tekrarlar ayrıldığında 1.821 bağ ve 1.712 farklı cümle içeriği kalıyor. Bu sayılar deneyin giriş kapsamını gösterir.

Koşu şu soruları inceler.

- Bağlacın iki yanında bağımsız birer tamlama bulunuyor mu?
- İki tamlayan aynı başı veya iki baş aynı tamlayanı paylaşıyor olabilir mi?
- Bağlaç, tamlamanın dışındaki iki öğeyi mi bağlıyor?
- Bağlaç engeli tek başına kaldırıldığında P420–P423 kaç bağı açık bırakıyor? İki tarafı birlikte kontrol ettiğimizde bunların kaçı incelemeye değer görünüyor?

## Çıktılar

Her 200 cümlede ve son cümlede ilerleme güncellenir. Günlük `runs/<kimlik>/run.log` içinde, son durum `status.json` dosyasında tutulur. `LATEST_COMPLETE.txt` tamamlanan koşunun adını verir. Aynı hazırlığın tamamlanan koşusu yeniden çalıştırılmadan doğrulanır.

| Dosya | İçerik |
|---|---|
| SONUC.md | Sınıflar, örnekler, kapsam ve koşullu karşılaştırma |
| inceleme.tsv | 1.845 satırda uç adresleri, sözcükler, bağlaç, yorum, eleme nedenleri ve tam cümle |
| baglar.jsonl | Hedefler, aday anahtarları, sınırlar, karşı kol, önceki ve koşullu durumlar |
| kontroller.json | 23 açık ve bir askıda ilişki için ayrı karşılaştırma |
| result.json | Sayımlar, işaretler, gerekçeler ve sınamalar |
| receipt.json | Koşunun hazırlık kimliği ve beş çıktının SHA-256 özetleri |

İnceleme adaylığı doğruluk ölçümü değildir. Kararlar uygulanmaz. P21, kaynak etiketleri, modeller ve kapalı TEST korunur.
