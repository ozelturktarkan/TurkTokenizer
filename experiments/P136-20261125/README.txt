P136 — SF / P0G0 GENİŞ REGRESYON VE 24 ŞIK SIRASI

Başlatma: BASLAT.cmd dosyasına çift tıkla.
Bu eylem mevcut N modelini yükler ve yalnızca çıkarım yapar. Eğitim komutu yoktur.
Yönetici olarak çalıştırmak gerekmez. Başarı veya hata sonunda pencere açık kalır.

1024 ana soru, her soruda SF ardından P0G0: 2048 çağrı.
Başlangıç ve sonda aynı 16 soru, iki görünüm: 64 kontrol çağrısı.
Toplam: 2112 model çağrısı; tek koşu. Kesilirse otomatik devam/tekrar yapılmaz.

512 eski regresyon +256 daha önce incelenmiş regresyon +96 tam şık sıralaması
+160 yerel koruma sorusu. P133'ün 288 sorusu geniş kümenin içinde; tekrar sayılmaz.
24 şık sırası, ressam/sahip-yok özne için resim/tahta × VSO/SVO dört bloktadır.
Tüm sorular önceden görülmüş veridir; bağımsız değerlendirme değildir.

SF: donmuş alan ve seçilmiş olay gösterimi.
P0G0: aynı SF girdisinden yalnızca kaynak aralığı parantezleri ve G0_kok
notunun donmuş P135 dönüşümüyle kaldırılması. Soru, şıklar, ham cümle,
açık sahip yokluğu ve VAR/YOK/BELİRSİZ ayrımı korunur. Dolgu [1,512] sabittir.
Dört belirsiz olay ve 20 belirsiz şık değerlendirme paydasında kalır.

DURUM.cmd: Durumu gösterir; model başlatmaz.
KONTROL.cmd: Veri/kod/CPU kontrolleri ve başlangıç kaynak denetimi; model başlatmaz.
DURDUR.cmd: STOP kaydı yazar; etkin koşu sonraki çağrıdan önce durur.
BASLAT.cmd --status: Yalnızca durum.
BASLAT.cmd --start-check: Model yüklemeden GPU/bellek/disk hazır oluş denetimi.
BASLAT.cmd --train desteklenmez.

Önceden başlamış, STOP bulunan veya kısmi sonuç içeren paketin üzerine yazılmaz.
Hata olursa pencereyi veya logs/console.log kaydını inceleme için paylaş.
Kontrol sırasında hazır olma mühürü ve donmuş test dosyaları değiştirilmez.
Başlangıç ölçümleri controls/runtime-preflight.json dosyasına ayrı yazılır.

Tamamlanınca: results/SONUC.txt ve results/summary.json.
Tüm cevaplar: results/all-1024-questions.jsonl.
Düzelen/bozulanlar: results/changes.jsonl; 96 aile: family-changes.jsonl.
Şık yerleri/matrisler: options.json; temiz diziliş/case: local-factor-edges.jsonl.
Her kayıp ayrı gösterilir; toplam net kazanç sahip ve rol kayıplarını gizlemez.

Model: P131 N.pt (96 adımda kaydedilmiş mevcut ağırlıklar).
P21, adaylar, sözlük/null değerleri, tokenizer ve geçmiş deneyler değiştirilmez.
Hazırlıkta mevcut morfoloji önbelleği ve CPU tokenizer kullanılır.
Hazırlık/doğrulama gerçek model veya native çözümleyici çalıştırmaz.
İki görünümde 736 kayıtlı fiziksel girdi eşliği hazırlıkta denetlenir;
752 sayısal arşiv karşılaştırması ve 32 başlangıç/bitiş çifti gerçek koşuda yapılır.
Arşiv sapması, kısmi koşu veya teknik hata olursa sonuçlar korunur; otomatik tekrar yok.
Yeni eğitim, kalibrasyon, checkpoint, kapalı TEST ve otomatik sonraki deney yok.
