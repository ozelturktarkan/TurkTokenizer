# P501 · Hangi işaretlere eğitimde ve A3 çağrısında erişilebilir?

**Tek paket 98 işareti ve 62 dalı envantere alır.** P417’nin 12 biçim gözlemini P15 TRAIN’in 27.512 cümlesinde karşılaştırır. Aynı geçişte P500’ün 423 bağlantısındaki çoğul kanıtını sayar. Model eğitimine başlamaz.

[BASLAT.cmd](BASLAT.cmd) kullanıcı tarafından çalıştırılır. Yerel Python ve mevcut P21 önbelleği kullanılır. İlerleme `status.json` ve `runs/<koşu>/run.log` içinde görülür. Kayıt tamamlandıktan sonra raporlama kesilirse aynı başlatıcı geçerli ara kaydı kullanabilir. Başarıyla tamamlanan koşu için `SONUC.md` ve COMPLETE durumu yayımlanır.

| Dosya | İçerik |
|---|---|
| `isaretler_98.tsv` | Her işaretin girdisi, gözlem sayısı, belgesi, sınırı ve önceki kodda adına yapılan atıflar |
| `dallar_62.tsv` | Her dalın 12 gözlemle karşılanan ve ek kanıt gerektiren koşulları |
| `uyusmazlik.tsv` | Aynı konumdaki dört görünüm arasında saptanan farklar |
| `p500_423.tsv` | P500 tamlayanlarında bütün adayların çoğul biçimini destekleyip desteklemediği |
| `girdiler.json` | Alan ve bit sırası, önbellek, kapsam dışı konumlar ve kontrol adresleri |

[Yöntem](YONTEM.md) · [P500 incelemesi](../p500_cogul_tamlayan_okumalari/KOSU-INCELEMESI.md) · Kapanış planı (yerel kayıt)

Bu paket bir girdi karşılaştırmasıdır. Sıralayıcının başarımını veya bağımsız doğruluğu ölçmez. Üretim, eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
