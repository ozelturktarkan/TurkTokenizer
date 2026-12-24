# P241 · Kabul edilen sağ fiilin A2’ye katkısı

Üç hedefte doğru tam yola açılan yeni kabul **2/3**. Kalan 41 çiftte aynı rota ve aynı fiziksel ID **41/41**.
Sabit A2 eşiği 0,876582. Öğrenilen logit katsayısı 1,221813.

| Hedef | Sağ yol kabulü kanıtı | P240 → P241 sol puanı | Sol rota | Yayımlanan ID’ler |
|---|---|---|---|---|
| yer yemez | var | 0,663317 → 0,869883 | BPE → BPE | [425] |
| oraya gelir gelmez | var | 0,838136 → 0,946152 | BPE → MORPH | [216957, 224237, 223729] |
| kendime gelir gelmez | var | 0,831736 → 0,943736 | BPE → MORPH | [216957, 224237, 223729] |

“Yer” için değerlendirme, cümledeki fiil okumasını kullanır. Özgün TRAIN etiketi isimdir. İki “gelir” hedefinde kaynak tam yolu ile bağlam okuması uyuşur.

## Kontroller

| Aile | İki sözcükte de aynı rota ve ID | Sağ fiil kanıtı | Sol puanı değişen |
|---|---:|---:|---:|
| olur olmaz | 4/4 | 0 | 0 |
| ister istemez | 6/6 | 5 | 5 |

“ortaya çıkar çıkmaz” için P240 çıktısı korundu.

“arkasını döner dönmez” için P240 çıktısı korundu.

## Kalibrasyon desteği

| CALIB | Taranan belge | Kanıtlı konum / belge | Referansı çözülen | Doğru yol | Yeni doğru / yanlış / belirsiz kabul | Kapanan |
|---|---:|---|---:|---:|---|---:|
| Katsayı öğrenimi | 24 | 2 / 2 | 2 | 2 | 0 / 0 / 0 | 0 |
| Ayrı eşik belgeleri | 17 | 0 / 0 | 0 | 0 | 0 / 0 / 0 | 0 |

Ayrı eşik belgelerinde sağ fiil kanıtını tetikleyen konum çıkmadı. Bu belgeler özelliğin bağımsız isabetini ölçmeye yetmiyor.

44 konum daha önce incelenmiş geliştirme ve regresyon örnekleridir. “İster istemez”de korunma, iki sözcüğün mevcut ID’lerinin korunması anlamına gelir. Yapının zamansal işlevini doğrulamaz.

Tam yolları, kanıtı ve iki sözcüğün puanlarını koşudaki `decisions.json` dosyası gösterir. `calibration.json` katsayıyı besleyen etiketleri ve ayrı belgelerin sonuçlarını içerir.
