# P540 ölçüm düzeni

## Başlangıç ve karar sınırı

Donmuş P21 ve P539 ortak önerisi `ek39` temel alınır. P501 ham gözlemleri, P508 adayları ve önceki kurallar aynı TRAIN sırasıyla yeniden işlenir. Uygun sözcük dizinleri ve P539 öneri kayıtları her cümlede doğrulanır. Yeni karar katmanına kaynak etiketleri, inceleme grubu, adres listesi veya seçici başarı bilgisi verilmez. Birimlerin sözcük, grup ve bitişiklik sınırları korunur. P435 karşılaştırması karar izleri kapandıktan sonra yapılır.

K16.2 dalındaki 1.043 tek önerinin tümü aynı işlemden geçer. Kaynak yolu eksik üç tanesi ancak ölçümde ayrılır. 1.040 puanlanabilir konumdaki dört grup P539 kayıtlarındaki başlangıç ve kaynak rollerine göre sabittir. 373 eski uyuşmazlık ile altı ek adresin birleşimi 379’dur. 152 çoklu öneri ve diğer dalların önerileri korunur.

## Bağlam kanıtı

En fazla solda dört ve sağda yedi bitişik sözcük incelenir. Sağ baş aranırken niteleyici veya belirleyici üzerinden en çok dört sözcüğe bakılır. Hâl, çokluk ve iyelik kanıtları aynı ad yolundan okunur. Sol tamlayanın olası kişileri, belirtme hâli, sağdaki yüklem, soru, söz aktarımı, ilgeç, bağlaç, zaman ve tarz öbekleri ayrı kaydedilir. Emir okuması tek başına sonraki yüklemi doğrulamaz.

Yalnız P21’deki tam anahtarlar seçilebilir. Aynı fiil kökü, gelecek ekine kadarki etiket dizisi ve uyumlu kişi aranır. Üçüncü tekil iyelik eksiz çekime indirgenmez. Çoğul ve belirtme yolu çoğul iyelikle birleştirilmez. Başka sözlük kökü yalnız risk işareti olabilir. İzinli yol kısıtı korunur. Birden fazla eşdeğer rakip veya güçlü kanıt çatışması varsa eski yol sürer.

| Koşul | Karar |
|---|---|
| P539 | Önceki ortak seçim |
| Dar | Yalnız 3 düzeyindeki tek rakip. Soru, aktarım, ilgeç, kişiyle destekli içerik veya güçlü ad öbeği |
| Ortak | Ayrıca 2 düzeyi. Birleşik bağlam dayanağı bulunan rakip |
| Geniş | Ayrıca 1 düzeyi. Zaman, tarz ve basit baş gibi daha zayıf varsayımların maliyetini gösterir |

## BPE’ye dönüşü ayrı ölçme

Her koşulda karar sonrası kalan kanıtlar üzerinden dört senaryo karşılaştırılır. Hiç ertelememe, tek güçlü karşı kanıt, buna ek olarak çatışan okumalar veya kişi uyuşmazlığı ve son olarak zayıf bağ ile sözlük belirsizliği. Senaryolar iç içedir. Adres başına yalnız bir sayım yapılır. Gerçek kodlayıcı ve kabul kapısı çağrılmaz.

- Uyum, kalan eşleşmelerin kalan puanlanabilir önerilere oranıdır.
- Kapsam, kalan puanlanabilir önerilerin başlangıçtaki puanlanabilir sayıya oranıdır.
- Sabit payda, dört dalda 7.632, çok adaylı seçimlerde 5.599, tek adaylılarda 2.033 ve odakta 1.040’tır.
- Ertelenen doğru ve uyuşmazlıklar, aday eksiği, kaybedilen eski eşleşme ve vazgeçilen yeni kazanım ayrı sayılır. Bir uyuşmazlığı ertelemek kazanım sayılmaz.
- Güçlü bir ad öbeğine rağmen P539 ile kaynak farklı rollere işaret ediyorsa kayıt inceleme listesine eklenir. Etiket hatası varsayılmaz. Kaynaklar paydada kalır.

`erteleme.tsv` içinde dokuz kapsam, dört karar ve dört erteleme seçeneği vardır. `aday_denetimi_1040.tsv` adres başına adayları, kanıtı ve kaynak yolunun hangi aşamada elendiğini gösterir. `kayiplar.tsv`, `kazanimlar.tsv` ve `odak_disi_degisimler.tsv` ortak koşul içindir. `tum_degisimler.tsv` tüm seçeneklerin birleşimidir.

## Koruma ve yorum

6.981 eşleşme adres bazında, 100 çelişki ve 284.294 dış konum ayrıca denetlenir. Eski 1.834 kişi, 41 zarf, 257 seçici eşleşmesi ve 17 risk kontrolünün sayaçları karşılaştırılır. Yeni kayıp veya sayaç farkı sonuçta görünür. Hatalı bir öneriyle gerçek bir yanlış kabul birbirinden ayrılır. Bu tekrarlı TRAIN verisi bağımsız genelleme ölçümü sağlamaz.
