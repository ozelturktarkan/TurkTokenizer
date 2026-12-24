# P499 · Tamlayan çoğulken adın ve sahibin sayısı

**Çoğul ilgi eki gördüğümüzde sağdaki adın iyeliğini de çoğula zorlarsak hangi kaynak çiftlerini kaybederiz?** P498’de K05.4 biçimi taşıyan 423 bağlantıyı K05.1–3 okumalarıyla birlikte inceliyoruz. K05.5 ikinci kişi ihtimalini aynı soldaki olası rakip olarak sayıyoruz.

[BASLAT.cmd](BASLAT.cmd) kullanıcı tarafından çalıştırılır. Yerel CPU ve mevcut Python ortamı kullanılır. İlerleme `status.json` dosyasına ve `runs/<koşu>/run.log` günlüğüne kaydedilir. İzler tamamlandıktan sonra oluşan bir kesintide aynı başlatıcı geçerli ara kayıttan devam edebilir. Başarılı bitişte `SONUC.md` yayımlanır ve durum COMPLETE olur.

| Çıktı | İçerik |
|---|---|
| `baglantilar.tsv` | 423 doğal bağlantıda dört karşılaştırma ve kayıtlı bağlam |
| `kayiplar.tsv` | Önceden bulunan bir kaynak çiftini kaybeden koşullar |
| `aileler.tsv` | Aynı taban ve dış hâlde mevcut yollar ile bağlantıda görülen yollar |
| `dallar.tsv` | K05.1, K05.2, K05.3 başlarının bağlantı ve çift sayıları |
| `denetimler.tsv` | P457’deki yedi sayı ve P467’deki altı ikinci kişi kontrolü |

[Yöntem](YONTEM.md) · [P498 incelemesi](../p498_eylem_adi_ve_bas/KOSU-INCELEMESI.md) · Yol haritası (yerel kayıt)

Yalnız kayıtlı adaylar ve bağlantılar incelenir. Üretimdeki seçim, P21, etiketler ve sözlük değişmez. Eğitim, kalibrasyon veya kapalı TEST kullanımı yok.
