# TürkTokenizer · P434

P428–P433 gözlemlerini eğitim vermeden tek tabloda toplar. Ana birim iki adresli bağdır. 3.532 açık bağ ile 29 ayrı kontrol birbirine eklenmez. [Yöntem](YONTEM.md) ve adres kümeleri (yerel kayıt) önceden sabitlenir.

[BASLAT.cmd](BASLAT.cmd) yerel Python ortamını kullanır. Aynı hazırlığa ait tamamlanmış bir kaydı bulursa makbuzu doğrular. İkinci eşzamanlı çalışmaya izin vermez. Çıktılar [durum](status.json), son koşu (yerel kayıt) ve [rapor](SONUC.md) üzerinden okunur. Koşu klasöründe run.log ile receipt.json bulunur. [Kayıt denetimi](kosu_denetimi.py) deney çalıştırmadan geçmiş dosyalarla karşılaştırır.

Bu çalışma TRAIN geliştirme incelemesidir. A1, A2, A3 ve BPE sabittir. Etiket, düzeltme, eşik veya model üretmez. Kapalı TEST kullanılmaz.
