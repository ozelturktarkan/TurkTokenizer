# P358 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Özet](summary.json) · [Dosya özetleri](receipt.json)

## İki adresin izi

[Desen kayıtları](DESENLER.md) ve devir kaydı (yerel kayıt) bu iki konumu ve 31 bağlam adresini tanımlıyor. P357’nin tek hareket önerisi bu aşamada yeniden sayılmadı.

| Adres | P8 satırı | P15 satırı | Metinde başlangıç | P21 üstveri satırı | P21 iç satırı | P259 satırı |
|---|---|---|---|---|---|---|
| 3.337.9/1 | 508409 | 26632 | 9 | 202641 | 29722 | 29056 |
| 3.337.12/14 | 508464 | 26635 | 80 | 202673 | 29767 | 29097 |

Dosya satırları birden, sözcük, karakter ve eğitim dizinleri sıfırdan başlıyor. P15 metni sözcüklerin tek boşlukla birleştirilmiş biçimi. Başlık yorumu kaynak sınırlarını etkilemiyor.

- P8 sözcük izleri (yerel kayıt) ve P15 konumları (yerel kayıt) özgün etiketleri, adayları ve satır bağlarını tutuyor. Bağlam (yerel kayıt) seçilen cümleleri içeriyor.
- Tarama (yerel kayıt) P15 TRAIN içindeki 27.512 cümle ve 364.498 sözcükten seçilen grupların ölçütlerini veriyor. Örtüşmeler bir kez sayıldı. Dağılım (yerel kayıt) 138 cümle kimliğinde 137 farklı metin, 54 belge ve 2.448 konum gösteriyor. 3.337 belgesindeki 45 cümle ve 534 konum buna dahil.
- Adaylar (yerel kayıt) 2 hedef ve 248 karşılaştırma konumunu içeriyor. 117 üstveri, 105 tek aday sıklığı, 22 açık ve 6 üstverisiz konum var. Önbellek (yerel kayıt), önceki aday kayıtları (yerel kayıt) ve sözlük parçaları (yerel kayıt) 128 yazımın 464 fiziksel yolunu denetlemeye yarıyor. Seçilen dört yazımda son yol bulunmuyor. Hedeflerin ikisinde de kaynak ve öneri yolu mevcut.
- Aday kanıtı (yerel kayıt), öbekler (yerel kayıt), inceleme (yerel kayıt) ve taslak (yerel kayıt) fiziksel yolu, anahtarı ve bağlam tercihini ayırıyor. `preferred_p15` iki hedefte de boş. `proposed_train_changes` alanı P21’deki olası hedef değişimlerini gösteriyor. Uygulanan değişim sayısı sıfır.
- Eğitim izleri (yerel kayıt) P21 üstverisi ve kayıtlı `training-labels.npz` ile eşleştirildi. İlk aday aralığı [912380, 912384), işaretli 912380 ve ad 912382. İkincisi [912525, 912528), işaretli 912526 ve ad 912527. Bu dizinler sözlük ID’si veya model tahmini değildir.
- Geçmiş (yerel kayıt) ve kayıtlı kararlar (yerel kayıt) P21 iç kayıtları ile P259’un aynı konumlardaki dökümünü içeriyor. İki hedef de iç grup 1. P259 her iki biçimi de küçük harfe indirgediğinde görülmüş sayıyor. P23’te seçili bağlamlara denk gelen üç kayıt hedeflerle kesişmiyor.
- [Karşılaştırmalar](karsilastirma.json) tam yazım, ekli biçim ve belge içi tekrarları içeriyor. Aile ölçütü en az bir P15 adayının ilk sözlük biçiminin Türkçe küçük harfle kayıp olması. 25 kayb- biçiminde 20 kayıtlı ROOT_POS_GAP, 2 tek aday sıklığı kaydı, 3 üstverisiz kayıt var. Bunlar karşılaştırma verisi.
- UD TRAIN (yerel kayıt) BOUN ve IMST içindeki tam sayı kimlikli sözcüklerde yüzey veya lemma eşleşmesine dayanıyor. 12 BOUN ve 9 IMST konumu özgün tür ve bağlarıyla saklandı. Aynı metinde iki “kaybı” ayrı başlangıçlarla izlendi. Otomatik etiket aktarımı yok.

## Arşiv ve sınırlar

[Desen kayıtları](DESENLER.md) önceki 52.943 adresin üzerine 2.095 adres ekliyor. Bu aşamanın 2.469 adresi içinde 374 eski adres var. D740–D749 arasında on yeni kart yer alıyor. Anahtar eşleştirmeleri, metin başlangıçları, eski kart bağlantıları, yeni filtre sayıları ve yerel bağlantılar denetlendi.

Tüm girdiler yerel TRAIN, önceki arşiv ve kayıtlı sonuçlardan geliyor. Deney, eğitim ve yeniden puanlama yapılmadı. Ajan tercihleri bağımsız insan incelemesi sayılmıyor. Açık konular (yerel kayıt) ve P359 devri (yerel kayıt) ayrı tutuldu.
