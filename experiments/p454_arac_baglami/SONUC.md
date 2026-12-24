# P454 · Araç adlarında sınır ve bağlam

13 ertelemenin 12 tanesi ana karşılaştırmada eşleşti. Önceki tek sınır farkında tam eşleşme sayısı 1/1.
Önceki 23 eşleşmenin 23 tanesi, 16 tek önerinin 16 tanesi korundu. 23/23 konumda ad sınırı ve önerilen anahtarlar bire bir aynı.
Ana sonuçta 36/37 tam uyum, 27 tek uyumlu öneri, 9 çoklu eşleşme var. 1 ek başvuru eşleşmesi bu sayılara dahil edilmedi.
49/49 ayrı kontrol ve 2/2 ek kontrol korundu.

## Birikimli karşılaştırma

| Koşul | Uyum | Tek | Çoklu | Sınır farkı | Yol farkı | Erteleme | Tekrarsız uyum |
|---|---:|---:|---:|---:|---:|---:|---:|
| P453 | 23 | 16 | 7 | 1 | 0 | 13 | 22/36 |
| Ad sınırı | 24 | 17 | 7 | 0 | 0 | 13 | 23/36 |
| Fiil tabanı ve çatı | 28 | 20 | 8 | 0 | 0 | 9 | 27/36 |
| Virgül sonrası | 31 | 23 | 8 | 0 | 0 | 6 | 30/36 |
| Aynı adın tekrarı | 36 | 27 | 9 | 0 | 0 | 1 | 35/36 |
| Ayrı başvuru önerisi | 37 | 28 | 9 | 0 | 0 | 0 | 36/36 |

Ana sonuç aynı adın tekrarına kadarki koşulları içerir. Son satır yalnız kısaltılmış adla başvuru bağını sınar. Tam uyum için hem adın başlangıç ve bitişi hem de öneriler arasındaki kaynak anahtarı aranır.

## Hangi koşul neyi değiştirdi?

| Koşul | Yeni eşleşmeler | Kaybedilen eşleşmeler | Kaybedilen tek öneriler |
|---|---|---|---|
| Ad sınırı | 2.1.384/2 | — | — |
| Fiil tabanı ve çatı | 2.1.2102/3, 2.1.2464/1, 2.1.5511/2, 2.1.5534/2 | — | — |
| Virgül sonrası | 2.1.5617/1, 2.1.5644/1, 2.1.5655/1 | — | — |
| Aynı adın tekrarı | 2.1.1397/7, 2.1.1833/1, 2.1.2441/8, 2.1.5522/2, 2.1.5684/1 | — | — |
| Ayrı başvuru önerisi | 2.1.5546/1 | — | — |

## Önceden açık kalan 14 konum

| Adres | Eski öbek | Önerilen öbek | İlk uyum | Dayanak | Ana sonuç |
|---|---|---|---|---|---|
| 2.1.2102/3 | Grup İlkesi Nesne Düzenleyicisi | Grup İlkesi Nesne Düzenleyicisi | Fiil tabanı ve çatı | açılır · ic_iyelik_edilgen · 2.1.2102/4 | uyum |
| 2.1.1833/1 | Olay Görüntüleyicisi | Olay Görüntüleyicisi | Aynı adın tekrarı | 6 ayrı metin | uyum |
| 2.1.2441/8 | Kapanma Olayı İzleyicisi | Kapanma Olayı İzleyicisi | Aynı adın tekrarı | 2 ayrı metin | uyum |
| 2.1.5511/2 | Kapanma Olayı İzleyicisi | Kapanma Olayı İzleyicisi | Fiil tabanı ve çatı | etkinleştirilmişse · edilgen_durum · 2.1.5511/3 | uyum |
| 2.1.5522/2 | Kapanma Olayı İzleyicisi | Kapanma Olayı İzleyicisi | Aynı adın tekrarı | 2 ayrı metin | uyum |
| 2.1.5534/2 | Kapanma Olayı İzleyicisi | Kapanma Olayı İzleyicisi | Fiil tabanı ve çatı | etkinleştirildiğinde · edilgen_durum · 2.1.5534/3 | uyum |
| 2.1.5546/1 | Olay İzleyicisi | Olay İzleyicisi | Ayrı başvuru önerisi | 2 ayrı metin | ertele |
| 2.1.384/2 | Geçerli Performans İzleyicisi | Performans İzleyicisi | Ad sınırı | 2.1.384/0 8 ayrı metin | uyum |
| 2.1.2464/1 | Performans İzleyicisi | Performans İzleyicisi | Fiil tabanı ve çatı | başlatın · ettirgen_emir · 2.1.2464/2 | uyum |
| 2.1.5644/1 | Performans İzleyicisi | Performans İzleyicisi | Virgül sonrası | verilerini · 2.1.5644/4 8 ayrı metin | uyum |
| 2.1.1397/7 | Güvenilirlik İzleyicisi | Güvenilirlik İzleyicisi | Aynı adın tekrarı | 5 ayrı metin | uyum |
| 2.1.5617/1 | Güvenilirlik İzleyicisi | Güvenilirlik İzleyicisi | Virgül sonrası | sistem · 2.1.5617/3 5 ayrı metin | uyum |
| 2.1.5655/1 | Güvenilirlik İzleyicisi | Güvenilirlik İzleyicisi | Virgül sonrası | sistemin · 2.1.5655/5 5 ayrı metin | uyum |
| 2.1.5684/1 | Güvenilirlik İzleyicisi | Güvenilirlik İzleyicisi | Aynı adın tekrarı | 5 ayrı metin | uyum |

## Koruma denetimleri

- Ana sonuçta açık kalan adresler — 2.1.5546/1.
- Ayrı başvuru desteğiyle eşleşenler — 2.1.5546/1.
- 47 boş liste ve iki kök eksikliğinde değişiklik — —.
- Hedefler dışındaki değişiklikler — —.
- 2.1.1819/4 · Görev Zamanlayıcısı · korundu.
- 2.1.2928/1 · sürücüler · korundu.

40 yapay sözleşme sınaması geçti. 37/37 kaynak yolu adaylar arasında korundu. Aynı belgeden seçilen TRAIN örnekleri ve tekrar eden adlar bağımsız doğruluk ölçümü sağlamaz. Hiçbir seçim uygulanmadı. P21 sabit. Eğitim, kalibrasyon ve kapalı TEST yok.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Koşullar (yerel kayıt) · Kontroller (yerel kayıt) · [Sonuç](runs/20261218T214534258307Z/result.json) · [Makbuz](runs/20261218T214534258307Z/receipt.json)
