# P464 · Eylem adı, olumsuz emir ve yerel bağ

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Deney yerel Python 3.11 ortamını ve CPU’yu kullanır. Hazırlıkta yalnız dosyalar ve veri yapısı denetlendi.

- Sekiz konumda ad görevini ve dayanak adresini karşılaştırır. Tam kaynak yolunu altı konumda ölçer. Eksiz “kapatma” anahtarı bulunmayan iki örneği ayrı raporlar.
- “Yeniden başlatma ve kapatma desenlerini” örneğinde zarfın yerel başını ve iki emir okumasının durumunu gösterir.
- P463’ün beş yerel bağını, altı olumsuz fiilini ve yedi ortak başını koruma grubunda tutar. P451’in 33 doğal örneği ve 16 tasarımı ayrı karşılaştırılır.

[Durum](status.json) başlangıçta READY olur. LATEST_RUN.txt son koşunun dizinini gösterir. Bu dizindeki run.log ilerlemeyi kaydeder. İki tarama dosyası da tamamlandığında tarama.json oluşur. Raporlamada kesinti olursa aynı başlatıcı aynı pakette kayıtlı izlerden devam eder.

COMPLETE sonrasında SONUC.md burada ve koşu dizininde bulunur. LATEST_COMPLETE.txt tamamlanan koşuyu gösterir. İnceleme, iki eksik aday ve koruma tabloları sırasıyla inceleme.tsv, eksik_aday.tsv ve koruma.tsv dosyalarındadır. Karşılaştırmalar, aday izleri, sonuçlar ve makbuz aynı dizindedir. FAILED durumunda run.log dosyası hata ayrıntılarını içerir.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Beklentiler (yerel kayıt) · [Makbuz denetimi](kosu_denetimi.py) · [P463 incelemesi](../p463_yerel_bag/KOSU-INCELEMESI.md)
