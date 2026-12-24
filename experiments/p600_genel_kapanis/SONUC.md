# P600 · Genel kapanış denetimi

**Kapanış denetimi geçti.**
P571’in 388 yanlış kabulünden 238 konum P597 genişte kaynakla eşleşti. P597 genişte 150 yanlış kabul var. P571’in doğru kabullerinde 0 kayıp görüldü.

## Kayıtlı kararların karşılaştırması

| Veri | Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Doğru / değerlendirilen kabul |
|---|---|---:|---:|---:|---:|---:|---:|
| DEV | P571 | 19.563 | 143 | 3 | 3.659 | 110 | 19.563/19.706 (%99,27) |
| DEV | P597 geniş | 19.623 | 83 | 3 | 3.659 | 110 | 19.623/19.706 (%99,58) |
| P225 | P571 | 2.458 | 245 | 1.294 | 975 | 0 | 2.458/2.703 (%90,94) |
| P225 | P597 geniş | 2.636 | 67 | 1.294 | 975 | 0 | 2.636/2.703 (%97,52) |
| Toplam | P571 | 22.021 | 388 | 1.297 | 4.634 | 110 | 22.021/22.409 (%98,27) |
| Toplam | P597 geniş | 22.259 | 150 | 1.297 | 4.634 | 110 | 22.259/22.409 (%99,33) |

DEV’de +60, P225’te +178 net doğru kabul. Yanlış kabulde göreli azalma 238/388 (%61,34).

## Kapsam ve token dizisi

| Ölçüm | P571 | P597 geniş |
|---|---:|---:|
| Kabul / tüm konumlar | 23.706/28.450 (%83,33) | 23.706/28.450 (%83,33) |
| Doğru kabul / tüm konumlar | 22.021/28.450 (%77,40) | 22.259/28.450 (%78,24) |
| Doğru kabul / etiketi belirli konumlar | 22.021/26.446 (%83,27) | 22.259/26.446 (%84,17) |
| Morfolojik anahtar eşleşmesi / değerlendirilen kabul | 22.021/22.409 (%98,27) | 22.259/22.409 (%99,33) |
| Tekil token dizisi eşleşmesi / karşılaştırılabilen dizi | 21.458/21.781 (%98,52) | 21.680/21.781 (%99,54) |
| Çoklu referans yollarından birine uyum | 577/586 (%98,46) | 581/586 (%99,15) |
| BPE / tüm konumlar | 4.634/28.450 (%16,29) | 4.634/28.450 (%16,29) |

P597 genişteki 4.634 BPE dönüşünün 1.811 tanesinde reddedilen öneri kaynakla eşleşiyor. 611 dönüşte tam referans yok. BPE’ye dönüş kendi başına hata sayılmadı. Doğru kabulün tüm konumlara oranı etiketsiz ve bölünmüş konumları da paydada tutar.

DEV’de kabulün doğruluğu kaynak anahtarıyla ölçülür. P225’te hem anahtar hem arşivdeki tam ID dizisi eşleşmelidir. DEV için tekil dizi P578’deki tek kodlanabilir kaynak yolundan gelir. Çoklu yol uyumu ayrı sayılır. Kabul ölçümü tüm tokenizer veya BPE başarımı anlamına gelmez.

12 kazanımda ID dizisi aynı kaldı, 226 kazanımda değişti. Tüm panelde 222 yeni doğru dizi ve 0 doğru dizi kaybı var. 628 değerlendirilen kabulde tekil dizi puanı yok.

## 388 konumun dağılımı

| Grup | Konum | DEV | P225 | Doğru dizi / tekil referans |
|---|---:|---:|---:|---:|
| Kazanım | 238 | 60 | 178 | 234/234 (%100,00) |
| A1’de kaynak adayı yok | 98 | 42 | 56 | 2/56 (%3,57) |
| Olası kaynak uyuşmazlığı | 41 | 31 | 10 | 0/41 (%0,00) |
| Açık çözümleme | 6 | 5 | 1 | 0/6 (%0,00) |
| Çoklu referans yolu | 5 | 5 | 0 | — |

Kalan 150 uyuşmazlığın 52 tanesinde kaynak adayı var. A1 eksiği ayrı izlenir. Kaynak şüphesi önceki incelemenin yorumudur. Bu örnekler yanlış kabul sayısında tutuldu ve etiketler değiştirilmedi.

## Adres ve koruma denetimi

| Küme | Beklenen | Gözlenen | Aynı adres | Eksik | Fazla |
|---|---:|---:|---:|---:|---:|
| Çoklu yol | 5 | 5 | 5 | 0 | 0 |
| A1 eksikleri | 98 | 98 | 98 | 0 | 0 |
| Kaynak şüphesi | 41 | 41 | 41 | 0 | 0 |
| Açık | 6 | 6 | 6 | 0 | 0 |
| Kazanımlar | 238 | 238 | 238 | 0 | 0 |
| P597 kazanımları | 4 | 4 | 4 | 0 | 0 |
| P571 yanlışları | 388 | 388 | 388 | 0 | 0 |
| Kalan yanlışlar | 150 | 150 | 150 | 0 | 0 |
| Kaynak adayı olanlar | 52 | 52 | 52 | 0 | 0 |
| P571 doğruları | 22.021 | 22.021 | 22.021 | 0 | 0 |
| P597 doğruları | 22.259 | 22.259 | 22.259 | 0 | 0 |
| P597 doğru dizileri | 21.680 | 21.680 | 21.680 | 0 | 0 |
| Engellemeler | 27 | 27 | 27 | 0 | 0 |
| Tarihsel kararlar | 489 | 489 | 489 | 0 | 0 |

Tarihsel kontrollerde 484 doğru kabul ve 5 BPE var. Koruma kümeleri örtüşür. P571 yanlışları dışında 0 değişiklik, iki hizasız kabulde 0 değişiklik bulundu.

## Tekrar üretim ve sınırlar

2.497 cümle, 28.065 sözcük birimi, 23.708 kabul ve 73.014 aday denetlendi. 205 cümlede morfolojik seçim, 194 cümlede aralık bazında çıktı dizisi değişti. Her iki çıktının da özgün metne geri çözümü doğrulandı.

P571 arşivindeki çıktılarla P597 genişin kayıtlı seçimleri karşılaştırıldı. P599 açıklamaları kararlara eklenmedi. DEV ve P225 geliştirme verileridir. Bu ölçüm bağımsız genelleme, canlı P597 motoru veya yayına hazır olma kanıtı sağlamaz. Eğitim, kalibrasyon, kapalı TEST erişimi, model değişikliği ve yayın yapılmadı.

## Başlıca dosyalar

- p571_yanlis_388.tsv (yerel kayıt)
- kazanim_238.tsv (yerel kayıt)
- kalan_150.tsv (yerel kayıt)
- aday_var_52.tsv (yerel kayıt)
- a1_eksik_98.tsv (yerel kayıt)
- olcumler.tsv (yerel kayıt)
- korumalar.tsv (yerel kayıt)
- adres_farklari.tsv (yerel kayıt)
- kayiplar.tsv (yerel kayıt)
- dizi_kayiplari.tsv (yerel kayıt)
- eski_yanlis_disinda.tsv (yerel kayıt)
- dogru_oneri_bpe.tsv (yerel kayıt)
- [sonuclar.json](runs/20261224T155829976642Z/sonuclar.json)
- [receipt.json](runs/20261224T155829976642Z/receipt.json)
- run.log (yerel kayıt)
