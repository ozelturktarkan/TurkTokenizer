# P545 · P185’in P21’e göre açtığı kabul kararları

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · 515 adres (yerel kayıt) · [P185 deney tabanı](../p544_a3_katki_ayrimi/P185-KARAR.md)

Bu klasördeki BASLAT.cmd dosyasını kullanıcı çalıştırır. Yerel Python 3.11 ve proje bağımlılıklarını kullanır. P21 kararlı sürümdür. P185 deney tabanıdır. Öğrenme, etiket düzeltmesi, eşik seçimi, A2 kalibrasyonu, üretim değişikliği ve ağ erişimi yoktur.

## Kapsam

| Panel | Önce BPE, şimdi kaynakla uyuşmayan kabul | Önce BPE, şimdi kaynakla eşleşen kabul | Cümle |
|---|---:|---:|---:|
| DEV | 24 | 388 | 332 |
| P225 web | 7 | 96 | 90 |
| Toplam | 31 | 484 | 422 |

Bu iki panel daha önce incelendi. Gruplar P544’te kaydedilen P21 BPE → P185 morfolojik kabul geçişlerinden seçildi. P185’in tüm hatalarını veya genel doğruluğunu ölçmez. Webde referansı tekil olmayan 47 geçiş ve her iki panelde P185’in BPE’ye geri aldığı konumlar kapsam dışındadır.

1. P544 inceleme makbuzu ile P185, P21, P250 ve P225 girdilerinin dosya özetleri doğrulanır. DEV adresleri cümle ve sözcük dizininden, web adresleri cümle ile başlangıç ve bitiş ofsetlerinden eşleştirilir. Özgün cümleler kullanılır. Bir yazımın birden fazla kullanımına ayrı adres verilir.
2. Aynı 422 cümle donmuş P21 ve P185 üzerinden sırayla geçer. Her model tüm cümleyi görür. Yalnız 515 konumun kararları kaydedilir. Tahmin işlevi referans etiketlerini ve grupları almaz. Ham sınırlar ile kayıpsız geri çözüm denetlenir.
3. P185’in A1 adayları, her kanonik anahtara bağlı kodlanabilen tüm kimlik dizileri, A3 sırası ve puanları kaydedilir. Tekrarlanan fiziksel yollar ayrı A3 oyu oluşturmaz. En yüksek puanlı anahtar ile modelin seçimi karşılaştırılır. İki tarama tamamlandıktan sonra referans ve arşivle eşleştirme yapılır.
4. DEV’de referansın kanonik anahtarı, webde buna ek olarak tekil fiziksel kimlik dizisi aranır. Tüm 515 konumda özgün P185 seçimi ve yayımlanan kimlik dizisi ile P21’in BPE kararı doğrulanır. Web panelinde BPE tarafındaki eski A3 seçimi kayıtlı olmadığından P21 seçimi yeni taramadan alınır.
5. Bir kazanımın değişmesi ya da tarihsel kararla uyuşmazlık koşuyu durdurur ve ilgili adresi günlüğe kaydeder. Bu bir tekrar denetimidir. Kaynak yolu her zaman dilsel olarak tartışmasız kabul edilmez.

## Sonucu okuma

- **uyusmazlik_31.tsv** cümle kesitini, referansı, seçilen çözümü, A3 sırasını, puan farkını, iki kapının gerekçelerini ve rakipleri özetler. Kaynak sırası 1’den başlar.
- **aday_eksikleri.tsv** yalnız tamamlanmış aramada istenen kanonik yolun bulunmadığı konumları içerir. İlk ayrım en uzun ortak önekle bulunur. Bu kayıtlar A3 seçim hatası sayılmaz.
- **diger_engeller.tsv** kodlanamayan yolları, fiziksel dizi eksiklerini ve aynı işlevin farklı gerçekleşmelerini ayrı tutar. Eksik aramada yokluk kararı verilmez. P185’in bir eksik aramayı kabul etmesi sözleşme ihlali olarak durdurulur. Boş tablolar da sütun başlıklarını korur.
- **koruma_484.tsv** önceki 388 ve 96 kazanım için konum bazlı denetimdir. **gruplar.tsv** kabul kanallarını, rakip kökleri, aynı kimlik dizili rakipleri ve tanık seçimiyle uyumu karşılaştırır. Bu kırılımlar örtüşür.
- **p21.json** ve **p185.json** tarama izleridir. P185 çıktısında her adayın toplam, yerel ve bağlam puanı ile kimlikleri bulunur. Kapıların risk puanları farklı hesaplanabildiğinden aralarındaki sayısal fark bir başarı ölçüsü olarak kullanılmaz.

Günlük runs altındaki zaman damgalı klasörde run.log dosyasındadır. Durum status.json dosyasına yazılır. Her kol sonunda ayrı makbuz kapanır. Yeniden başlatmada aynı hazırlıkta kapanmış kol doğrulanarak kullanılır, yarım kalan kol baştan alınır. Başarılı koşunun özeti SONUC.md dosyasına, sayımları sonuclar.json dosyasına yazılır.