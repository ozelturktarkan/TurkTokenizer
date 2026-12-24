# P210 · Kişi adı bağlamında tam ek yolu

Pilot hedefi karşılandı. Bağlam kolu dört kişi konumunda 4/4 tek doğru fiziksel yol verdi. P209 sonucu 1/4, en kısa zincir sonucu 3/4.

P209’daki dört referansın 4/4 kadarı adaylar arasında kaldı. Diğer konumların 309/309 kadarında karar ve yollar korundu. Kaybedilen referans yolu 0, yeni yanlış tek yol 0.

| Birleşik kol · 313 konum | Doğru özel ad / 105 | Sahte özel ad / 208 | Tek doğru kanonik yol (tüm türler) | Tek yanlış | Çoklu |
|---|---:|---:|---:|---:|---:|
| P209 | 5 | 0 | 2 | 0 | 4 |
| Kısa zincir | 5 | 0 | 4 | 0 | 2 |
| Bağlam | 5 | 0 | 5 | 0 | 1 |

## Dört kişi adı konumu

| Özgün hedef · cümle | P209 yolları | Kısa zincir | Bağlam | Gerekçe ve tanık | Tek doğru fiziksel yol |
|---|---|---|---|---|---|
| Belge'nin · 3.40.41 | belge + CASE_GEN / belge + POSS_2_SING + CASE_GEN | belge + CASE_GEN | belge + CASE_GEN | tanıklı soyad ve sağda iyelikli baş · meşhur kültür turlarına | evet |
| Terim'i · 3.101.16 | terim + CASE_ACC / terim + POSS_3_SING | terim + CASE_ACC / terim + POSS_3_SING | terim + CASE_ACC | görev bildiren yönelme ve bitişik etken yüklem · başına … getirmiş | evet |
| Kale'nin · 3.108.27 | kale + CASE_GEN / kale + POSS_2_SING + CASE_GEN | kale + CASE_GEN | kale + CASE_GEN | tanıklı soyad ve sağda iyelikli baş · söylediklerini | evet |
| Kale'ye · 3.108.41 | kale + CASE_DAT | kale + CASE_DAT | kale + CASE_DAT | P209 kararı korundu | evet |

## Adlandırılmış kontroller

- **haber grupları** · 2.1.2285. Tür kararı `abstain`. Önce —. Sonra —. Referans grup + NUMBER_PL + POSS_3_SING.
  Özgün NOUN yolu arşiv envanterinde var.
- **Fatih Terim** · 3.101.16. Tür kararı `PROPN`. Önce terim + CASE_ACC / terim + POSS_3_SING. Sonra terim + CASE_ACC. Referans terim + CASE_ACC.
- **Çin ve çini · ülke** · 3.283.9. Tür kararı `PROPN`. Önce çin + CASE_ACC / çin + POSS_3_SING. Sonra çin + CASE_ACC / çin + POSS_3_SING. Referans çin + CASE_ACC.
- **Çin ve çini · malzeme** · 3.355.32. Tür kararı `NOUN`. Önce çini. Sonra çini. Referans çini.

## 105 özel ad üzerinde kısa zincir denetimi

Doğru kök önceden verilince referans 60 konumda tek başına en kısa, 35 konumda eşit uzunluktaki en kısa yollar arasında. 10 konumda daha kısa rakip referansı eliyor.

Kararlar hedefin özgün harf biçimi, kesmesi ve referansı gizlenerek verildi. Tanı için P209 kişi desteği önkoşuldur. Sağdaki iyelikli baş bir ilgi bağını destekler. İkinci kişi iyeliği içeren rakibi elemek, görünür sahip ve kişi adı bağlamına dayalı pilot varsayımıdır. Bu sayımlar önceden incelenmiş TRAIN konumlarına aittir. Fiziksel ID dizileri ve bütün konumların karşılaştırmaları koşudaki `decisions.jsonl` dosyasındadır.
