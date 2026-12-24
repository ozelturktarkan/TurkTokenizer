# P525 · Dört dalda 1.580 uyuşmazlık ve 6.044 koruma

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Dört dal ve dört koşul aynı yerel CPU koşusunda karşılaştırılır. İnternet, yeni sözlük sorgusu veya eğitim gerekmez.

| Dal | İncelenecek uyuşmazlık | Korunacak doğru öneri |
|---|---:|---:|
| K02.2 · Belirleyici ve ad çekimi | 529 | 3.940 |
| K16.2 · Gelecek zaman ve sıfat-fiil | 558 | 482 |
| K04.2 · Tamlayan ve iyelik | 303 | 1.030 |
| K15.3 · -CA nitelemesi | 190 | 592 |
| Toplam | 1.580 | 6.044 |

P524 önerileri 295.907 uygun TRAIN konumunda yeniden üretilir. 5.016 doğru öneri yeni kuralların etki alanındadır. Önceki dar kuralın değiştirdiği alandaki 1.028 doğru öneri P524 yolunda sabit kalır. Kaynakla uyuşmayan sekiz inceleme taslağı ayrıca izlenir. Kayıplar, yanlış kalanlar ve ertelemeler ayrı raporlanır. Bu sayılar koşunun hedefleridir.

## Koşu

- [Durum](status.json) hazır olduğunda READY, çalışırken RUNNING, doğrulama sonunda COMPLETE gösterir. FAILED olursa günlükteki son hata belirleyicidir.
- Günlük ve ara dosyalar `runs/<koşu>/` içinde tutulur. `LATEST_RUN.txt` son denemeyi gösterir. Tarama tamamlandıktan sonra kesinti olursa aynı paketle yeniden başlatmak `tarama.json` ve veri özetlerini denetleyerek ölçümden devam eder.
- Başarıyla tamamlandığında klasördeki `SONUC.md` dosyasına bak. `LATEST_COMPLETE.txt` doğrulanmış koşuyu gösterir. Aynı paketi tekrar açmak tamamlanmış koşuyu doğrular.
- [Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json) · [P524 incelemesi](../p524_baglam_ve_kaynak/KOSU-INCELEMESI.md)

P21, kaynak etiketleri, üretim kararları ve A1–A2–A3 korunur. Sonuç mevcut TRAIN üzerinde bir geliştirme ve gerileme denetimidir.
