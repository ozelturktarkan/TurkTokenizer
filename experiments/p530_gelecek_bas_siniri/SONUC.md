# P530 · Dört kuralda sağ ad öbeği ve fiilimsi sınırı

P529 ek kararları temel alındı. Önceki yedi kayıp ile 33 kazanım aynı değerlendirmeden geçti.

- **P530 dar** yedi kayıptan 5 tanesini geri aldı. 33 kazanımın 33 tanesi korundu. Yeni kayıp 0, net değişim +5. Toplam 6.751 eşleşme.
- **P530 ek** yedi kayıptan 7 tanesini geri aldı. 33 kazanımın 33 tanesi korundu. Yeni kayıp 0, net değişim +7. Toplam 6.753 eşleşme.

## Beş koşul

Dört kapalı ve İki kapalı satırları önceki kuralları devreden çıkarmanın etkisini gösterir. Dar ve ek koşullarda geçişe yerel kanıtla karar verilir. Kayıp sütunu P529 ek ile karşılaştırmadır.

| Koşul | Geri geldi / 7 | Korundu / 33 | Sabit / 6.713 | Korundu / 6.746 | Kayıp | Net | Toplam doğru | 40 konumda açık |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P529 ek | 0 | 33 | 6.713 | 6.746 | 0 | 0 | 6.746 | 7 |
| Dört kapalı | 7 | 0 | 6.713 | 6.713 | 33 | -26 | 6.720 | 33 |
| İki kapalı | 2 | 33 | 6.713 | 6.746 | 0 | 2 | 6.748 | 5 |
| P530 dar | 5 | 33 | 6.713 | 6.746 | 0 | 5 | 6.751 | 2 |
| P530 ek | 7 | 33 | 6.713 | 6.746 | 0 | 7 | 6.753 | 0 |

## Dört kural

Her satırda P529’un kaybettiği ve kazandığı konumlar ayrıldı. Son sütunlar geri alınan ve yeniden kaybedilen eşleşmelerdir.

| P529 gerekçesi | Konum | Önceki kayıp | Önceki kazanım | Dar geri aldı | Dar kayıp | Ek geri aldı | Ek kayıp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tamlayan ve ad başından sonra yüklem veya fiilimsi | 24 | 4 | 20 | 2 | 0 | 4 | 0 |
| Birinci kişi ve sağda ayrı öbek olasılığı | 14 | 1 | 13 | 1 | 0 | 1 | 0 |
| Tamlayan ile ilgeç ya da belirtmeli fiilimsi | 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| İkinci çoğul kişi ve çoğul baştan sonra fiilimsi | 1 | 1 | 0 | 1 | 0 | 1 | 0 |

## Yedi kaybın bağlamı

Kaynak yolu ile eşleşme gösterilir. Etiketlere müdahale edilmedi.

| Konum | Bağlam | Sağ bağ | Dar | Ek |
| --- | ---: | ---: | ---: | ---: |
| 2.1.3199/2 | Sütun için [kullanabileceğiniz] işlevlerin listesi hesaplama sonucu elde | ilgi–iyelik | doğru | doğru |
| 2.1.4210/5 | Denetimleri'nin oyunları denetlemek için [kullanacağı] derecelendirme sistemini seçebilirsiniz . | belirtisiz tamlama ve dış belirtme | doğru | doğru |
| 2.1.6243/10 | bağlantının trafik olmadan çevrimiçi [kalabileceği] dakika sayısını belirtir . | belirtisiz tamlama ve dış belirtme | doğru | doğru |
| 2.1.6530/12 | kuralı komut dosyasının tamamlanmasını [bekleyeceği] süreyi sınırlamak için bir zaman | belirtmeli ad ve mastar | doğru | doğru |
| 3.33.1/22 | duymaz , Halep'te , [hoşlanacağım] daha birçok şey olabileceğini anlamıştım | derece ve niteleyici | doğru | doğru |
| 3.97.30/16 | ama AKP'nin mutlak çoğunluğu [sağlayacağı] senaryo araştırılıyor . | yalın ad ve edilgen yüklem | yanlış | doğru |
| 3.274.75/6 | nın bazı aşk sahnelerinin [olacağı] medyaya yansıdı ... | yönelme ve yüklem | yanlış | doğru |

## Ayrı kontroller

Önceki iki bulunma örneği “depolanacağı sürücüde” ve “olacağı projede” aynı grupta izlendi. “Olacağı medyaya yansıdı” farklı bir konumdur ve yedi kayıp içindedir. Örtüşen kontroller toplamda tekrar sayılmaz.

| Koşul | Diğer kazanım / 36 | Bulunma / 2 | Çoğul baş / 14 | Kaynak örneği / 14 | Önceki açık / 386 | Kök eksiği / 2 | Gelecek grubunda yanlış | Dış değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P529 ek | 36 | 2 | 7 | 8 | 386 | 2 | 393 | 0 |
| Dört kapalı | 36 | 2 | 7 | 8 | 386 | 2 | 419 | 0 |
| İki kapalı | 36 | 2 | 7 | 8 | 386 | 2 | 391 | 0 |
| P530 dar | 36 | 2 | 7 | 8 | 386 | 2 | 388 | 0 |
| P530 ek | 36 | 2 | 7 | 8 | 386 | 2 | 386 | 0 |

## Tüm uygun konumlar

27.512 cümlede 364.498 metin konumu, 295.907 uygun konum. 11.613 ana, 284.294 dış konum.
Kaynak yolu bulunan 287.389, aday eksiği bulunan 8.050, diğer 468 konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P529 ek | 11.613 | 6.746 | 886 | 37 | %88,39 | 3.933 | 11 | 0 | 0 |
| ana · Dört kapalı | 11.613 | 6.720 | 912 | 37 | %88,05 | 3.933 | 11 | 0 | 40 |
| ana · İki kapalı | 11.613 | 6.748 | 884 | 37 | %88,42 | 3.933 | 11 | 0 | 2 |
| ana · P530 dar | 11.613 | 6.751 | 881 | 37 | %88,46 | 3.933 | 11 | 0 | 5 |
| ana · P530 ek | 11.613 | 6.753 | 879 | 37 | %88,48 | 3.933 | 11 | 0 | 7 |
| diğer · P529 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Dört kapalı | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · İki kapalı | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P530 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P530 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P529 ek | 295.907 | 7.585 | 1.232 | 70 | %86,03 | 4.210 | 100 | 282.710 | 0 |
| tümü · Dört kapalı | 295.907 | 7.559 | 1.258 | 70 | %85,73 | 4.210 | 100 | 282.710 | 40 |
| tümü · İki kapalı | 295.907 | 7.587 | 1.230 | 70 | %86,05 | 4.210 | 100 | 282.710 | 2 |
| tümü · P530 dar | 295.907 | 7.590 | 1.227 | 70 | %86,08 | 4.210 | 100 | 282.710 | 5 |
| tümü · P530 ek | 295.907 | 7.592 | 1.225 | 70 | %86,11 | 4.210 | 100 | 282.710 | 7 |

## Eski kontroller

Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Seçici sayısı | Olası düzeltme | Ters öneri |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P529 ek | 0 | 10 | 2 | 16 | 908 | 15 | 100 |
| Dört kapalı | 0 | 10 | 2 | 16 | 908 | 15 | 101 |
| İki kapalı | 0 | 10 | 2 | 16 | 908 | 15 | 100 |
| P530 dar | 0 | 10 | 2 | 16 | 908 | 15 | 100 |
| P530 ek | 0 | 10 | 2 | 16 | 908 | 15 | 99 |

67 yapay sınama geçti. Tarama 52.1 saniye, kaynak ölçümü 17.5 saniye sürdü. Mevcut TRAIN üzerindeki bu karşılaştırma bağımsız başarı ölçümü değildir. Eğitim ve üretim değişikliği yok.

## Dosyalar

- 40 karar (yerel kayıt) · 7 kayıp (yerel kayıt) · 33 kazanım (yerel kayıt) · 4 kural (yerel kayıt)
- Koruma (yerel kayıt) · Diğer kazanımlar (yerel kayıt) · Bulunma (yerel kayıt) · Önceki açıklar (yerel kayıt)
- Çoğul başlar (yerel kayıt) · Kaynak incelemesi (yerel kayıt) · Kök eksikleri (yerel kayıt)
- Eski riskler (yerel kayıt) · Kaynak (yerel kayıt) · Etiket farkları (yerel kayıt) · Çelişkiler (yerel kayıt)
- Ek değişimler (yerel kayıt) · Ek kayıplar (yerel kayıt) · Gerekçeler (yerel kayıt) · Ana alan (yerel kayıt)
- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Kontroller (yerel kayıt) · [Ölçüm](runs/20261222T183933958481Z/result.json)
- Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T183933958481Z/receipt.json)
