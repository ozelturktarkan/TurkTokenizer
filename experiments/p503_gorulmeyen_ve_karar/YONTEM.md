# P503 · Ölçüm ve karar sınırları

## Kayıt eşleme

P436 iç geliştirme dosyasındaki 32.385 kaynak sözcüğü izlenir. P501 uygunluğu ve P502’nin dört koşulu aynı cümle, belge, imza ve sözcük sırasına göre okunur. P502’deki seyrek satır yoksa o konumda öneri yoktur. Uygun olmayanlar ayrı işaretlenir. P435’in eski seçici tercihi ve kaynak çözümü P436’da kayıtlıdır. Kararlar kaynaktan yeniden üretilmez.

P436’nın dört rolü arasında belge, P21 içerik imzası, eski ham dizi ve Türkçe küçük harfli birim dizisi kesişimi kontrol edilir. Daha önce dışlanmış 11 cümlenin 21 sözcüğü geri alınmaz. Ek öğretim için arşivdeki örtüşme kaydı denetlenir. Aynı imza ve birim konumundaki tekrarların sayısı ayrıca verilir. Benzer anlamlı metinler ve önceki tasarım kullanımı nedeniyle bağımsız değerlendirme iddiası yoktur.

## Birbirinden ayrı sorular

- **Yeni yazım** için P436’daki doğal öğrenme, küçük harf, bağlam birimi ve ek öğretim denetimleri kullanılır. 6.024 yeni yazım konumunun 5.733’ünde yol karşılaştırılabilir. Kalan 291 konum başarısızlık sayılmaz.
- **Kök ailesi** burada P21’in normalleştirdiği madde başıdır. Aynı yazımlı farklı anlamlar birleşebilir. Ayrı madde başları taşıyan akraba sözcükler birleştirilmez. Bu ölçüm etimolojik akrabalık veya kök ailesine göre yeniden bölünmüş bir eğitim sınaması değildir.
- **Sözlük** P436’nın sabit P21 madde başı ve tür kaydına dayanır. İç kaynakta görünmeyen kökler doğru türle kayıtlı, başka türle kayıtlı ve kayıt dışı olarak ayrılır. Sıkı kesitlerde önceki aday havuzunda bulunan kökler de dışlanır.
- **Yeni çekim** bilinen kök ve türde, kaynakta görülmemiş tam yol, aynı başlangıç ve sonuç türü ve en az bir çekim olayı gerektirir. Sayı, iyelik, hâl, zaman ve kip, kişi, olumsuzluk ailesi ile tür geçişi olmayan olaylar alınır. Diğer yeni yollar ayrı gösterilir. Ekli bir yolda türetim de bulunabilir.
- **Zincir** P21 iç kaynak frekanslarındaki sıralı olay adlarıdır. Tam desen ayrıca türleri ve her geçişi korur. Kök yazımı desene girmez. Yalın, yeni zincir, bilinen zincirle yeni desen ve bilinen desen ayrı raporlanır. Arşivin olumlu sıralayıcı hedeflerinde desenin bulunması da ayrı sayılır.

## Tablolar

1. `gruplar.tsv` ilk dokuz satırında tüm konumları birer kez sayar. Sonraki yedi satır toplam ve örtüşebilen alt gruplardır. `dar`, P436’da incelenen, iç referans ve aday havuzunda kökü görülmeyen, doğru türle sözlükte olan, özel ad dışı, ekli ve olumlu örnekte deseni görülen 223 konumdur.
2. `kok_ve_zincir.tsv` yalnız 5.733 yeni ve karşılaştırılabilir konumu 16 hücreye böler. Kökün önce kaynakta, sonra olumlu hedefte, sonra yalnız rakipte görülmesi ve hiçbirinde görülmemesi sıralı ayrımdır. `roller.tsv` aynı konumları fit, threshold ve assessment bazında verir.
3. `etki.tsv` P502 yüzey, biçim, ortak ve yol koşullarını her grupta ayırır. Öneri kümesinde kaynak bulunması destektir. Kıyaslanabilir tek öneri için eski seçicinin kararı ve erişilir kaynak gerekir. Eski yanlışın doğruya dönmesi düzeltme, eskinin doğruyken yanlışa dönmesi bozulma sayılır. Net fark bu iki sayının farkıdır. Eksik adaylar, çelişkiler ve çoklu öneriler bu hesaba girmez. Gerçek A2 kabulü veya yeni A3 puanı ölçülmez.
4. `inceleme.tsv` son koşuldaki düzeltme, bozulma, çelişki, dar kesit ve yeni biçimlerdeki kaynak uyuşmazlıklarını bir kez listeler. 78 izleme adresinin kesişimi ayrıca işaretlenir. P416’nın 55 dışlaması iç geliştirme dışında kalır. Karar raporu `SONUC.md` içindedir.

Referans, görülme sınıfı ve sözlük ayrımı yalnız değerlendirmede kullanılır. Rapor eğitim başlatmaz. Yüksek toplam eşleşme tek başına zorunlu seçim veya üretime alma gerekçesi değildir.
