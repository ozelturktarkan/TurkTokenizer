# P509 · TDK ad denetimi

**[BASLAT.cmd](BASLAT.cmd)** tek koşuda [P508’den kalan](../p508_train_lik_aktarimi/KOSU-INCELEMESI.md) 318 ad önerisini [TDK Güncel Türkçe Sözlük](https://sozluk.gov.tr/) üzerinden denetler. Aynı 807 TRAIN konumu kullanılır. 90 hedef ve 717 kontrol ayrıdır. Eski seçimin doğru olduğu 69 konum, 717 kontrolün alt kümesidir.

- Yalnız listedeki (yerel kayıt) `queries` alanında yer alan yalın ad önerileri HTTPS ile tek tek sorgulanır. Cümleler, ham çekimli yazımlar listesi, adresler, etiketler, adaylar ve model gönderilmez.
- İlk tam koşuda en çok 318 istek yapılır. İstekler arasındaki iki saniyelik beklemelerin toplamı 10 dakika 34 saniyedir. Ağ yanıtları ile dosya denetimleri buna eklenir.
- Her yanıt önbelleğe alınır. İlk ağ veya tanınmayan yanıt hatasında sorgular durur. `PARTIAL` eksik yanıt kaldığını belirtir. Erişim düzeldiğinde aynı [BASLAT.cmd](BASLAT.cmd) kaydedilen yanıtlarla devam eder. [YEREL.cmd](YEREL.cmd) yalnız kayıtlı yanıtları kullanır. Her iki dosyayı da başlatmak gerekmez.
- `status.json` son durumu, `runs/<koşu>/run.log` ilerlemeyi, `SONUC.md` sonuçları gösterir. `COMPLETE` tüm sorguların tanınan yanıt aldığını belirtir. Bitince “P509 bitti”, kesinti olursa “P509 kısmi” demen yeterli.

## Sonuç dosyaları

| Dosya | İçerik |
|---|---|
| `adlar_318.tsv` | Her adın TDK durumu, türler, ad kimlikleri, özel ad işaretleri, konumlar |
| `konumlar_807.tsv` | Özgün adaylar, eski öneri, hedef, ek görünümler ve rakipler |
| `hedef_90.tsv` | Kaynakla biçimsel olarak örtüşen hedefler |
| `kontrol_717.tsv` | Koruma grubunun tümü |
| `dogru_69.tsv` | Kayıtlı doğru öneriler ve yeni rakipler |
| `ek_izleri.tsv` | Fiziksel yolların hangi koşulda desteklendiği |
| `tdk.json` | Yanıt kanıtları, eksik sorgular ve olası durma nedeni |
| `result.json` | Konum, ad, belge ve yazım sayımları |

[Yöntem](YONTEM.md) · [Kararlı P21](../early/P021/README-STABLE.md) · P503 eğitim kararı (yerel kayıt)

Bu çalışma iç geliştirme amaçlı ajan taslağıdır. A1, A2, A3, sözlük, kimlikler ve etiketler değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
