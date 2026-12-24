# P288 · Geniş zaman ikilemeleri

15 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Örnekler ve ID’ler](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**Ön sözlükte hem ad hem fiil adaylarını koruyalım.** “Kırbacı yer yemez”deki *yer* ile “arkasını döner dönmez”deki *döner* fiil olarak okunuyor. Sağdaki olumsuz fiil bu okumayı destekliyor. Aynı biçim ilişkisi başka cümlelerde tarz da bildirebiliyor. Bu yüzden kök seçimini, iki sözcüğün nasıl yayımlandığını ve öbeğin görevini ayrı kaydettim.

## İlk sözcüğün fiil yolu

[Desen kayıtları](DESENLER.md) 40 TRAIN ve 4 CALIB konumu var. 36’sı zaman, 6’sı tarz, 2’si sıfat kullanımı. Zaman grubunda ilk sözcüğün beklenen yolu 36 konumun tamamında zaten erişilebilirdi.

| Aynı 36 zaman konumu | A3 beklenen fiili seçti | A2 bu yolu yayımladı |
|---|---:|---:|
| P185 | 31 | 29 |
| P240 | 36 | 33 |
| P241 | 36 | 35 |

Bu sayılar yalnız sol sözcüğü ölçüyor. Örneğin iki “alır almaz” ile zaman bildiren iki “olur olmaz”da sağ sözcük sıfat-fiil olarak yayımlandı. Panel daha önce incelendi. 36 okumanın yedisi kaynak etiketiyle ayrışan bağlam yorumuna dayanıyor. Bağımsız doğruluk ve yeni kök keşfi ölçülmedi.

## Beş eğitim düzeltmesi

[Desen kayıtları](DESENLER.md) dört belgedeki beş sol etiketi ayrı bir eğitim kopyasında değiştirdi. İki “çıkar” ile “yer” için fiil adayı P185’te ikinci, “döner” ve “Gelir” için üçüncüydü. P239 beşinde de fiili öne aldı. İki “çıkar” ile “Gelir” kabul edildi. “Ortaya çıkar çıkmaz”daki eski fiil kabulü ayrıca korundu.

| Sol sözcük | P239 | P240 | P241 | P241 çıktısı |
|---|---:|---:|---:|---|
| kırbacı **yer** yemez | 0,627008 | 0,663317 | 0,869883 | BPE [425] |
| arkasını **döner** dönmez | 0,800083 | 0,934835 | 0,979871 | MORPH [194779, 224233, 223729] |

[Desen kayıtları](DESENLER.md) üç ayrı belgede ikileme dışındaki “yer” etiketini fiile taşıdı. BOUN ve IMST’den iki “döner dönmez” çiftinin ilk sözcüklerini eğitime ekledi. Fiil yolu sayımı “yer” için 1/229’dan 4/229’a, “döner” için 1/9’dan 3/11’e çıktı. İki müdahale, A3 ve A2 değişiklikleriyle birlikte değerlendirildi. Tek tek etkilerini bu karşılaştırma ayırmıyor.

[Desen kayıtları](DESENLER.md) sağdaki “yemez”i [71071, 223891, 224271, 223729] yoluyla kabul etti. Solda önerilen [71071, 224247, 223729] yolu eşiğin 0,006699 altında kaldı. Aynı katkı “oraya gelir gelmez” ve “kendime gelir gelmez”de BPE’yi fiil kabulüne çevirdi. Dış taramadaki “Oradan gelir gelmez”de ise puan 0,467344’ten 0,748570’e yükseldi ve BPE kaldı. Katsayı yalnız iki CALIB örneğinden öğrenildi. Eşiğe ayrılmış 17 belgede sinyalin hiç görülmemesi, eşik düşürme önerisini desteklemiyor.

## Desenin sınırı

1. **Biçim.** İki sözcük bitişik sırada, aralarında yalnız yatay boşluk bulunmalı. P241 aynı fiil kökü ve türetim zincirinden sonra solda `TAM_AOR + AGR_3_SING`, sağda `POLARITY_NEG + TAM_AOR + AGR_3_SING` arıyor. “Bitirir bitirmez”de ettirgen, “seçilir seçilmez”de edilgen yol iki tarafta da ortak.
2. **Öneri ve kabul.** Sağ fiil kendi ID’leriyle kabul edilmiş olmalı. P241 sadece seçilmiş sol yolu destekliyor. Sol tarafta ad öndeyse sıralama ayrıca ele alınmalı. Dış taramada “Döner dönmez Van depremini…” cümlesinde “dönmez” fiil olmasına rağmen “Döner” ad olarak [194622] ile yayımlandı.
3. **İşlev.** [Desen kayıtları](DESENLER.md) sağ fiil kanıtı var. Bunların 32’si zaman, 5’i tarz bildiren “ister istemez”. Öte yandan “Belediye Başkanı olur olmaz” ile “olur olmaz laflar” aynı iki yolu taşıyor. İlki zaman, ikincisi sıfat kullanımı. Fiil yollarının eşleşmesi zaman anlamını tek başına belirlemiyor.

## “Gelir gelmez” için sol komşu

[Desen kayıtları](DESENLER.md) sağda kabul edilmiş “gelmez”, solda kabul edilmiş “göreve” veya “iktidara” bulunduğunda ortadaki fiili öne taşıdı. Dört örnekte de fiil puanı önceki birincinin hemen üstüne yerleştirildi. A3 dördünü seçti, A2 hiçbirini kabul etmedi. ParlaMint’in otomatik kaynak etiketi dört konumda da gelir/NOUN.

[Desen kayıtları](DESENLER.md) A3 sırasını ve eşiği korudu. Yakir Geron, Billy Elliot ve Alberto Fujimori belgelerinden birer olumlu eğitim tanığıyla öğrendiği katsayıyı kullandı. Dört konumda [216957, 224237, 223729] yayımlandı. Altı gerçek gelir adı, altı “ister istemez” ve iki açık yönelmesiz örnekte önceki çıktılar korundu. “Hazineye gelir getirmek” örneği, yönelmenin tek başına niçin yeterli olmadığını gösteriyor. Bu dar kuralın başka yönelme adlarına aktarımı ölçülmedi.

## Sonraki sürümlerde ne kaldı?

[Desen kayıtları](DESENLER.md) iki panelde 62/62 eski kararı korudu. P251’de 61/62 korundu. “İttihat Terakki gelir gelmez” özel kola yönlendirilmedi. Ad önerisi aynı kaldı, BPE [1758] yerine ad [216933] yayımlandı. Bu bir regresyon farkı. Eski BPE kararının doğru morfolojik çözüm olduğu anlamına gelmiyor.

Ayrı P244 örneğinde “Kumaratunga,göreve gelir gelmez” yazılışı sol komşunun kabulünü etkilemiş. Virgül sınırı ele alındığında “gelir” fiil olarak yayımlandı. P251 hedefteki ID’leri korudu, cümlenin tüm ID dizisi değişti. **P289 için önerim**, P244’teki 16 kayıt üzerinden sözcük sınırının hem hedefe hem komşulara etkisini incelemek.

## Arşiv

D06 ve D07 genişletildi, D54–D60 eklendi. 131 konumun 10’u P287’de zaten kayıtlıydı. Birleşik arşivde 21.148 kayıt ve 60 kart var. Bu çalışma mevcut yerel sonuçların ajan incelemesidir. P21, eğitim etiketleri, önceki sürümler ve sözlük değişmedi. Yeni deney, eğitim, modelle yeniden puanlama veya kapalı TEST erişimi yapılmadı.
