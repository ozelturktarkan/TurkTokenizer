# TürkTokenizer · P439 · İyelik kişisi

Proje klasöründe [BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Hazırlanmış paket yerel Python ortamını kullanır. Eğitim, kalibrasyon, internet veya kapalı TEST gerekmez. Herhangi bir kural üretime uygulanmaz.

- [Yöntem ve sınırlar](YONTEM.md) · [Hazırlık makbuzu](preparation.json) · [Durum](status.json)
- Koşu başladığında günlük yolu ekrana yazılır. Aynı klasördeki `LATEST_RUN.txt` ilgili `runs` alt dizinini gösterir.
- Tamamlanınca `SONUC.md`, `LATEST_COMPLETE.txt` ve koşu makbuzu oluşur. Yeniden başlatılırsa aynı hazırlığın tamamlanmış çıktıları denetlenir.
- Hata olursa `status.json` ve son koşudaki `run.log` tanı için yeterli. Önceki deneylerin dosyaları değiştirilmez.

Başlangıç örneği P421-C, “Benim suç duyurum” cümlesi. İlk olarak beklenen çiftin eski ve yeni kuralda kalıp kalmadığına bak. Sonra hatalı bağ riski, üçüncü kişide kayıp ve TRAIN’de kaynaktan farklı ek çift sayılarını birlikte incele.
