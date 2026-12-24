# P107 değerlendirmesi — 23 Eylül 2026

P107 tamamlandı; makbuzdaki110 dosya ve14 dış kayıt yeniden doğrulandı.
Deney: V:\TurkTokenizer\Deneyler\P107-20260923

P106 karşılaştırması aynı gün aynı koşullarda yapıldı. 84 metin tekrar ortancası7.17855sn→6.77104sn: süre %5.6767 azaldı, hız oranı1.06018. Üç eşleştirilmiş süreçte hız oranları1.04366/1.09804/1.02372; hepsi olumlu, etki büyüklüğü değişken. 17Eylül9.44sn ölçümünü bugünkü6.77sn ile doğrudan sürüm kazancı diye karşılaştırma.

14 metin sıcak toplam44.06045→44.26235ms; belirgin kazanım yok. BPE7.59910ms; P107/BPE5.82468. Kodlama çağrıları34.08845ms/BPE2.08075ms; çağrı/aktarım maliyeti dahil. Kapalı TEST açılmadı, kalite/konum/ID/f32 değişmedi.

84 metin native RSS77.21875→77.5078125MiB, private18.0703125→18.3359375MiB. Bellek kazancı iddiası yok. Önbellek muhasebesi69ölçümde eşit.
1.759.807 gerçek çağrı eski son-ünlü ifadesiyle aynı. 1.112.064 Unicode skaler tekli ve bağlamlı,21.316 kabul edilen alfabe çifti,20.021 özel/rastgele dizi;2084metin/484audit/raw/bütçe/cache testleri geçti.

Karar: sınırlı ve davranışı koruyan uygulama, panelde tutarlı yönlü kazanım nedeniyle sonraki araştırma için korunmaya değer. Kararlı P21 ve seçili giriş değişmedi. Genel BPE üstünlüğü yok.
Kullanıcı tek tek ilerlemeyi istedi: otomatik devam enabled=false; P107 tek seferlik izni tüketildi; P108 başlatılmadı. Sonraki deney kullanıcı yönlendirmesini bekler.
