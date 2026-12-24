# P424 · Ortak tamlama algoritmasının Ana TRAIN kapsamı

[Başlatıcı](BASLAT.cmd) · [Yöntem](YONTEM.md) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık makbuzu](preparation.json)

**BASLAT.cmd** dosyasını kullanıcı çalıştırır. Yerel Python 3.11 ve CPU kullanılır. Hazırlık betiğini tekrar çalıştırmaya gerek yok. P21 kilidi, önceki koşu makbuzları ve kaynak dosyaları doğrulanır. P11 TRAIN adayları P21 fark kayıtlarıyla birleştirilir. Yeni aday üretilmez ve model eğitilmez.

P15 makbuzunda 27.512 TRAIN cümle kaydı ve 364.498 kaynak konumu bulunuyor. Bu sayılara noktalama, korunmuş aralıklar ve adayları kullanılamayan kayıtlar dahil. Kaç bağın kurulabildiği koşu sonunda belli olacak. DEV, CALIB ve kapalı TEST cümleleri taramaya girmez.

## Neye bakacağız?

- Kaç tamlayan–tamlanan çifti bulundu, önceki kuralların ardından kaçı açık kaldı?
- Yalın ad ve ilgi eki okumalarının yarıştığı konumlarda kaç farklı kök, belge ve cümle içeriği var?
- P423’ün ayrı özne yorumunu zayıflattığı yerlerin kaçı P418 veya P419’da zaten elenmişti?
- P422’ye göre kaç açık bağ askıya geçebilir? Bunların kaçı daha önce incelediğimiz cümlelerin dışında?

## Koşu kayıtları

Başlatıcı ilerlemeyi her 1.000 cümlede ve son cümlede bildirir. `status.json` ve `runs/<kimlik>/run.log` ilerlemeyi tutar. Aynı hazırlığın tamamlanan koşusunu tekrar başlatmak yerine kayıtlı makbuz doğrulanır. Kesilen ve makbuzu olmayan koşu baştan taranır.

| Dosya | İçerik |
|---|---|
| SONUC.md | Kapsam, kayıp nedenleri, önceki örnekler ve karar farkları |
| result.json | Aşama sayıları, kapsam dışı konumlar, önceki bağlarla karşılaştırma |
| tarama.jsonl | Her kaynak cümlesi için bir satır, olası bağlar ve yerel adaylar |
| adaylar.jsonl | Her bitişik aday çifti için iz, öbek sınırı, ilk durma nedeni, geçmiş adres bilgisi |
| kokler.json | Her aşamanın sol ilgi, sol yalın ve sağ baş kökü dağılımları |
| receipt.json | Hazırlık kimliği, A1 sözleşmesi, çıktı özetleri |

Tamamlanan koşuya `LATEST_COMPLETE.txt` işaret eder. Bu çalışma geliştirme verisinde uygulanabilirliği ölçer. Doğru seçim oranı ve görülmemiş sözcük başarımı bu deneyin kapsamı dışındadır.
