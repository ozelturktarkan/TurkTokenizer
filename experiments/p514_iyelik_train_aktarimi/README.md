# P514 · İkinci tekil iyelik yanlışlıkla üçüncü tekile yöneliyor mu?

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Yerel CPU’da tek koşu çalışır. Mevcut TRAIN kayıtları ve aday önbelleği kullanılır. Yeni sözlük sorgusu veya eğitim yok.

[P513’te](../p513_iyelik_bag_kaniti/KOSU-INCELEMESI.md) ek bağlamın getirdiği dokuz önerinin kaynağı da üçüncü tekildi. P514, önceki 807 adresi çıkarıp kalan 363.691 konumu tarar. Bu sayı noktalama işaretlerini de içerir. Kişi karşılaştırmasının gerçek paydası koşuda belirlenir.

## Sonuç nasıl okunur?

1. `SONUC.md` içindeki ilk tabloda **2. tekil** satırının **3. tekil** sütununa bak. P512 ve P513 birleşik satırları arasındaki fark, ek bağlamın getirdiği yeni riskleri verir.
2. Tüm uygun örneklerdeki oranı, kişi önerilenlerdeki oranı ve erteleme sayısını birlikte değerlendir. “Örtüşmeler çıkarılınca” satırları aynı verinin daha sıkı süzülmüş alt kümesidir.
3. `ikinci_ucuncu.tsv` tablosunda `support` alanı “eş çift” olanlar ana ölçümdedir. `source` alanı önceki kararla yeni eklenen öneriyi ayırır. `drop` boşsa örnek sıkı süzgeçten geçmiştir.

| Kayıt | İçerik |
|---|---|
| `ikinci_tekil.tsv` | Kaynakta tek iyelik olayı ikinci tekil olan bütün adresler, eksikler dahil |
| `kisiler.tsv` | Aday çifti bulunan konumlar ve tüm ikinci tekil kaynaklar |
| `ek_ipuclari.tsv` | P512 erteledikten sonra P513’ün öneri verdiği konumlar |
| `kapsam.json` | Kaynakların durumu, tam eşleşmeler ve dışlamalar |
| `karsilastirma_231.tsv`, `koruma_69.tsv` | P513’ten aynen saklanan iki grup, ana ölçüme katılmaz |

`status.json` aşamayı, `runs/<koşu>/run.log` günlüğü gösterir. İzlerin tamamı yazıldıktan sonra `tarama.json` oluşturulur. Aynı hazırlıkla yeniden başlatıldığında bu kayıt doğrulanıp ölçüm aşamasına geçilir. Tamamlanan koşuda yalnız makbuz ve çıktılar doğrulanır.

[Yöntem](YONTEM.md) · Eğitim kararı (yerel kayıt) · [P21](../early/P021/README-STABLE.md)
