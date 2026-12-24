# P540 · K16.2 gelecek zaman, sıfat-fiil ve BPE’ye dönüş

[BASLAT.cmd](BASLAT.cmd) tek yerel CPU koşusunu başlatır. [P539 incelemesi](../p539_karar_ve_erteleme/KOSU-INCELEMESI.md) temel alınır. [Yöntem](YONTEM.md) karar ve erteleme ayrımını açıklar.

## Hedef

1.040 puanlanabilir K16.2 seçimi dört grupta karşılaştırılır. 241 çekimli gelecek, 110 adlaşmış okuma, 28 diğer uyuşmazlık ve 661 eşleşme vardır. Bu 661 eşleşme, korunan 6.981 konumun içindedir. 6.320 eşleşme sabit kontroldür. K16.2’deki üç puan dışı tek öneri ayrıca izlenir. 152 çoklu öneri değişmeden kalmalıdır.

## Çalıştırma ve kayıtlar

1. [BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Projenin P145 yerel Python ortamını kullanır. İnternet, eğitim veya kurulum gerekmez.
2. İlerlemeyi [status.json](status.json) ve çalıştırıcının yazdığı koşu dizinindeki `run.log` dosyasından izle. Önce P21, P539 ve paket özetleri doğrulanır. Yapay sınamaların ardından 27.512 TRAIN cümlesi ve 295.907 uygun konum taranır.
3. Tamamlanınca `status.json` içinde `COMPLETE` görülür. `SONUC.md` özet ve dosya bağlantılarını içerir. Koşu kimliği `LATEST_COMPLETE.txt` dosyasına yazılır. Sorun olursa günlükteki ilk hata ve koşu kimliği incelenebilir.
4. Aynı paket tekrar açılırsa doğrulanmış tarama mevcutsa ölçümden devam edilir. Tamamlanmış sonuç varsa makbuz ve tablolar doğrulanır. Dosya özetleri uymazsa işlem durur.

Tekrarlı TRAIN karşılaştırmasıdır. Kayıpsız koruma bir hedeftir. Koşu kayıpları raporlar. P21, kabul kapısı, kaynak etiketleri, A1, A2, A3 ve BPE değiştirilmez.
