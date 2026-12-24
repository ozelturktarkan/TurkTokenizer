# P567 · Dört grupta 398 yanlış kabul

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Hazırlık makbuzu](preparation.json) · [P566 incelemesi](../p566_turemis_tamlayan/KOSU-INCELEMESI.md)

**BASLAT.cmd dosyasına çift tıklayın.** Bu tek yerel CPU koşusu kayıtlı P185 ve P566 kararlarıyla karşılaştırma yapar. Eğitim, kalibrasyon, eşik araması veya internet erişimi yoktur. P21 sözlüğü, aday motoru, sınırlar, kimlikler ve BPE sabittir.

## Ölçüm grupları

| P566 tam yol uyuşmazlığı | Konum | Sorulan soru |
|---|---:|---|
| Kaynak adayı eksik | 99 | Bağlam yanlış kabulü engellemek için yeterli mi? |
| Kök farklı | 76 | Rakip kökü öbek, eylem veya kişi kanıtı destekliyor mu? |
| Aynı kök metni, farklı sözcük türü | 120 | Niteleme, bağlaç, zamir veya zarf okuması destekleniyor mu? |
| Aynı kök ve tür, farklı ek zinciri veya son tür | 103 | İyelik, hâl, fiilimsi veya emir okuması daha uygun mu? |

398 konumun 299’unda kaynak adaylar arasında. Kalan 99 konumda seçicinin ulaşabileceği bir kaynak yolu yok. Bu ayrım karar üretiminde kullanılmaz. İzler kapandıktan sonra önceki döküm (yerel kayıt) ve kaynak etiketleriyle eşlenir.

## Bir karar ve bir alternatif

1. P566’nın kapalı izleri, P563’ün üç sabit modelinin kayıtları ve P21 doğal sıklıkları doğrulanır. 2.497 cümlenin 28.065 sözcük birimi incelenir. Kural ham komşuları ve kayıtlı çözümlemeleri kullanır. Hedef adresi, panel üyeliği, veri kümesi adı ve kaynak etiketi kurala verilmez.
2. [Bağlam denetimi](kural.py) P566’nın BPE kararlarını korur. Mevcut kabulde özel ad ve araç hâli, bağımsız ad, sayı aralığı, paralel bağlaç, ikileme, açık kişi, birleşik eylem ve olumsuz emir kanıtlarını sınar. Dar koşullarda yanlış olabilecek kabulü BPE’ye döndürür. Parçacık ve sıfır ek fiil farkı tek başına ret gerekçesi olamaz.
3. Alternatif yol önerisi ayrıca ölçülür. Çekim, kök, tür ve bağlam kanıtları yetmezse diğer seçicinin tek rakibi veya doğal sıklıkta öne çıkan tek rakip incelenebilir. Bu zayıf işaretler tek başına BPE’ye göndermez. Arama sırası ve yolun fiziksel kimlikleri [P21 üzerinde kontrol edilir](izler.py). Alternatif birden çok kimlik dizisi üretiyorsa ya da kodlanamıyorsa başarıya yazılmaz. Her cümlenin asıl çıktısının geri çözümü doğrulanır.
4. A3 puanları sabit kalır. A2 başka bir adayı çıktıya yazamaz. Doğru alternatif ile engellenen yanlış aynı konumda görülebilir. Bu sayılar toplanmaz ve yeni doğru kabul olarak raporlanmaz. Alternatifin doğrudan kullanılması hâlinde hangi doğruların riske gireceği de ölçülür.

## Koruma ve sonuçlar

23.478 DEV ve 4.972 P225 web konumunun tamamı kaynak sınırlarıyla yeniden ölçülür. 398 hedefe ek olarak 28.052 konum denetlenir. Web kök ve tam yol sayıları örtüşür. 22.021 doğru kabul, 17 yanlış engelleme, doğru kabullerin içindeki 46 kazanım ile geri alınan 42 doğru fiziksel kimlikleriyle karşılaştırılır. 515 konumluk panelde 489 tarihsel öneri, 484 doğru kabul ve beş BPE çıktısı ayrıca izlenir.

- İlerleme status.json ve koşu klasöründeki run.log dosyasında görünür. Aynı başlatıcı kesintiden sonra doğrulanmış izler varsa ölçümden devam eder. Kapanmamış tarama yeniden oluşturulur. Tamamlanmış koşuda önceki makbuz denetlenir.
- SONUC.md, inceleme_398.tsv, dört ayrı grup tablosu, alternatifler.tsv, degisenler.tsv, kayiplar.tsv, panel_515.tsv ve koruma tablolarına bağlantı verir. kararlar.tsv.gz tüm konumları içerir.
- Kayıp çıkarsa gizlenmez. Koşunun tamamlanması korumaların sağlandığını göstermez. DEV ve P225 geliştirmede kullanılmıştır. Kapalı TEST açılmaz ve üretim sürümü değişmez.
