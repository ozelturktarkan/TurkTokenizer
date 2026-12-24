P139 · Aynı nesnede “kim sildi?” ve “silen kimdi?”

Çalıştırmak için bu klasörde BASLAT.cmd dosyasına çift tıklayın. Yönetici olarak başlatmanız gerekmez. P131’in mevcut N modeli resim ve tahta için P10, P06 ve R2 sıralarında SF ve P0G0 girdilerini birer kez puanlar. Toplam 12 çağrı yapılır. Eski biçimin 12 puanı arşivden okunur. Pencere başarıda ve hatada bir tuşa basmanızı bekler.

Her çiftte yalnız soru satırı değişir. Olay, özne alanı ve açık sahip yokluğu P136 arşivinden aynen alınır. Mevcut eşleyici “silen kimdi?” biçimini tanımadığı için bu deney doğru olay ve alan verilmişken modelin şık seçimini ölçer.

data/inputs.jsonl yeni metin, tokenlar ve konumları içerir. data/archive.json aynı kimlikle eşlenen P136 sorularını, puanlarını, sıralarını ve konumlarını içerir.
KONTROL.cmd veri ve kod kontrollerini model yüklemeden tekrarlar. DURUM.cmd aşamayı gösterir. DURDUR.cmd aktif işi sonraki çağrıdan önce durdurur. Hata durumunda logs/console.log ve STATUS.json dosyalarına bakılabilir. Önceden başlayan bir iş veya kısmi sonuç varsa paket bunların üzerine yazmaz.

Koşu tamamlandığında results/SONUC.txt dosyasında 12 karşılaştırma, dört şıkkın ham puanları, marjlar, cevap ve eşitlik değişimleri bulunur. results/summary.json makinece okunabilir karşılaştırmayı, results/predictions.jsonl yalnız yeni puanları içerir.
