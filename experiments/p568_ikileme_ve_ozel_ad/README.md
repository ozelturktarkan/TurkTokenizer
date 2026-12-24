# P568 · İkilemeler, özel adlar ve kaynak etiketleri

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Hazırlık kaydı](preparation.json) · [P567 incelemesi](../p567_dort_grup_kabul/KOSU-INCELEMESI.md)

**BASLAT.cmd dosyasına çift tıklayın.** Tek yerel CPU koşusu P185, P566, P567 ve P568 kararlarını aynı sözcük konumlarında karşılaştırır. Eğitim, kalibrasyon, ağ erişimi veya yeni aday üretimi yoktur.

## Deneyin kapsamı

| P567’deki grup | Konum | P568’de izlenen sonuç |
|---|---:|---|
| Doğruyken BPE’ye gidenler | 9 | Aynı P566 kimlikleriyle geri gelen doğru kabul |
| Yanlışken BPE’ye gidenler | 10 | Aynı P567 kimlikleriyle korunan BPE kararı |
| Diğer ikileme kontrolleri | 8 | Değişmeyen karar ve fiziksel kimlikler |

27 konum (yerel kayıt) toplam 18 cümlede yer alıyor. Sekiz kontrolün altısı doğru, ikisi yanlış kabul edilmişti. Kontrolün korunması aynı kararın sürmesi anlamına gelir. İki eski yanlış başarıya eklenmez.

## Karar ve sınırları

[Kural](kural.py) hedef adresini, veri kümesini veya kaynak etiketini almaz. P567’nin ek retlerini yeniden inceler. Bir ret kaldırıldığında yalnız P566’nın aynı seçilmiş yolunu ve kimliklerini geri kullanabilir. P566’nın zaten reddettiği sözcükleri açamaz. P567’de ölçülen alternatifler çıktıya eklenmez.

- İkilemenin iki parçasında aynı ek ret varsa ikisi de öbeğin hemen sağındaki sözcüğe bakar. Tek bir kanonik yol ile kabul edilmiş çekimli fiil, ikilemenin BPE’de tutulması için ek kanıt sayılır. Başın birden çok çözümlemesi varsa veya baş reddedildiyse P566 kabulüne dönülmesi sınanır. Üçlü tekrarı veya yalnızca bir parçası reddedilmiş bir öbeği bu yolla açmaz.
- Birleşik eylem ve sıfat-fiil denetiminde sağda tek çözümlemeli, kabul edilmiş, hâl ekli bir özel ad bulunursa önceki ek reddi kaldırmayı dener. Bu koşul soldaki sözcüğün ad olduğunu kanıtlamaz. Sonuç bu nedenle ayrıca etiket incelemesine girer.
- Diğer P567 kararları sabittir. Bu koşullar P567 örnekleri görüldükten sonra seçilmiştir. Aynı örneklerde sağlanan uyum, farklı cümlelerde başarı garantisi vermez.

## Etiketlerin incelenmesi

Önce 2.497 cümlenin 28.065 birimine ait karar izleri ve tam metnin geri çözümü doğrulanır. Ardından kaynaklar açılır. İkilemenin sözcük türü ile tüm öbeğin zarf işlevi, “yer alan” ve “ele alan” bağlamlarındaki ad ve sıfat-fiil okumaları ayrıca karşılaştırılır. Aynı kısa öbekte farklı kaynak anahtarları bulunan örnekler ortak_etiket_farklari.tsv dosyasına girer. Bu durum etiket hatası olasılığını incelemek içindir. Metinler, etiketler ve ölçüm paydaları değişmez. Aday eksikliği ayrı alanda gösterilir.

## Sonuçlar ve korumalar

- 23.478 DEV ve 4.972 P225 web konumunun tamamı yeniden ölçülür. 27 konumun dışında 28.423 konumun kimlikleri denetlenir. P566’nın 22.021 doğrusu, P567’nin 22.012 doğrusu, 17 eski engelleme, 46 kazanım ve geri alınmış 42 doğru ayrı izlenir.
- 515 panel konumunda 489 tarihsel öneri kayıtlı anahtarları ve fiziksel kimlikleriyle denetlenir. Bunların 484’ü doğru kabul, beşi BPE olarak izlenir.
- İlerleme status.json ve koşu klasöründeki run.log içinde görünür. SONUC.md üzerinden inceleme_27.tsv, kayip_9.tsv, engel_10.tsv, kontrol_8.tsv, etiket_inceleme.tsv, ortak_etiket_farklari.tsv, degisenler.tsv, panel ve koruma tablolarına ulaşılır.
- Aynı başlatıcı kesintiden sonra doğrulanmış karar izleri varsa ölçümden devam eder. Tamamlanmış koşuda mevcut çıktıları denetler. P21 kararlı sürüm ve P185 karşılaştırma tabanıdır. Kapalı TEST açılmaz. Üretim seçimi değişmez.
