# P605 · P571 ortak kabul kararlarının Rust’a aktarımı

[BASLAT.cmd](BASLAT.cmd) kullanıcı koşusunu başlatır. P604 ile aynı yerel Python ortamı, rustc ve P603’teki V sürücüsü kaynakları gerekir. Ağ erişimi, eğitim, kalibrasyon, kapalı TEST veya yayın adımı yoktur. Kesinti olursa aynı başlatıcı değişmemiş paketin özetleri doğrulanan partilerini kullanır.

## Karar sırası

Rust yürütülebilir dosyası girdi olarak yalnız ham cümleyi alır. P604 kaynaklarının koşuya özel kopyasında P185, P561-A ve P561-B önerileri ve bağlı kapılar birlikte çalışır. Fiziksel yol havuzu her cümle için Rust içinde oluşturulur. Son katman P185’in seçtiği adayı kabul edebilir veya BPE kullanabilir.

| Aşama | Denetim |
|---|---|
| P564 | P546 bağlam işaretleri, rakip çözümleme, iki seçicinin desteği ve P21 doğal sıklıkları |
| P565 | Ad başı, iyelik kişisi, sıfat-fiil ve bağımsız yüklem |
| P566 | Türemiş tamlayan ve bağımsız ad olasılığı |
| P567 | Bağlam, rakip önerisi ve tekil fiziksel kimlik dizisi. Geçerli rakip gerektiren bir ret, rakibin tekil yolu yoksa uygulanmaz. |
| P568 | İkilemenin iki üyesi için aynı sağ baş, hâl ekli özel ad ve geri alma |
| P571 | P185 yolunun korunması, kabul gerekçesi, tam metin geri çözümü |

Python, kaynak ve model doğrulamasını, derlemeyi, ham metin aktarımını ve karşılaştırmayı yönetir. Önce Rust izleri 51 partide kapanır. Ardından P567 rakipleri ve fiziksel kimlikleri, P571 ara adımları ve son çıktı, P604’ün üç kolu ve P563 kaynak etiketleri okunur. Karar aşamalarına adres, kontrol grubu veya kaynak yanıtı verilmez.

## Karşılaştırma

- DEV ve P225 geliştirme verilerinde 2.497 cümle, 65.129 birim, 28.065 morfolojik sözcük birimi ve 28.450 kaynak konumu ölçülür. P571 referansı 99.685 sıralı token kimliği içerir.
- 22.021 doğru kabul, 27 engelleme, 46 kazanım, 42 geri alınan doğru ve 515 kontrol konumu aynı adreslerde izlenir. Sayılar kesişen gruplara aittir.
- 489 tarihsel eşleşmenin 484’ünde doğru kabul, beşinde BPE kararı korunmalıdır. Her iki grupta da tarihsel anahtar ve beklenen fiziksel kimlik dizisi Rust aday havuzunda aranır.
- P604 ile üç kolun çıktısı puanlar dahil karşılaştırılır. P571’in arşivindeki son A2 puan farkları ayrıca raporlanır. 1e−12 yalnız sayısal farkı sınıflandırır. Tam eşitlikte sıfır fark aranır.

[Durum](status.json) ve [sonuç](SONUC.md) deney klasöründe bulunur. Her koşunun `runs/<koşu>/` dizininde `run.log`, `build/rustc.log`, `rust.log`, `motor.json`, `iz_makbuzu.json`, `sonuclar.json`, `farklar.tsv.gz` ve `receipt.json` kayıtları tutulur. Fark tablosunda sözcük birimi sıfırdan başlayan sıra numarasıyla, metin aralıkları karakter konumuyla gösterilir.

P601’in sonraki bağlam adımları bu karşılaştırmada uygulanmaz. v0.2.0-rc.2 yayını beklemede.
