# P191 · Ad-soyad bağlamında kök seçimi

İlham Gencer için A3 doğru kökü seçti mi? evet. A2 yayımladı mı? hayır.
Dokuz özel adda 1 doğru A3 seçimi, 0 doğru kabul, 8 uyuşmayan kabul ve 1 BPE var.
Dokuz cins isim ile Karanfil’de önceki yol, fiziksel ID ve kabulü korunan örnek sayısı 10/10.
Pilot ölçütü karşılandı mı? hayır.

| TRAIN hedefi | Referans ve ID | P185 A3 ID | P191 A3 ID | Yeni A2 | Yayımlanan ID’ler |
|---|---|---:|---:|---|---|
| Deniz · 20710000_82 | PROPN 336762 | [173286] | [173286] | P181_PAIRED_ACCEPT | [173286] |
| Deniz · bio_619 | NOUN 173286 | [173286] | [173286] | P181_PAIRED_ACCEPT | [173286] |
| Bayram · 00111211_184 | PROPN 327714 | [70709] | [70709] | P181_PAIRED_ACCEPT | [70709] |
| Bayram · ins_249 | NOUN 70709 | [70709] | [70709] | P181_PAIRED_ACCEPT | [70709] |
| Bodrum · bio_1071 | PROPN 332688 | [98114] | [98114] | P181_PAIRED_ACCEPT | [98114] |
| Bodrum · 00006231_30 | NOUN 98114 | [98114] | [98114] | P181_PAIRED_ACCEPT | [98114] |
| Adam · ess_727 | PROPN 316370 | [46095] | [46095] | P181_PAIRED_ACCEPT | [46095] |
| Adam · 00058111_45 | NOUN 46095 | [46095] | [46095] | P181_PAIRED_ACCEPT | [46095] |
| İlham · news_1867 | PROPN 199750 | [10043] | [199750] | P191_NAME_ABSTAIN | [1127, 312, 117] |
| İlham · news_606 | NOUN 10043 | [10043] | [10043] | P181_PAIRED_ACCEPT | [10043] |
| Kaya · bio_186 | PROPN 302321 | [17242] | [17242] | P181_PAIRED_ACCEPT | [17242] |
| Kaya · ins_1324 | NOUN 17242 | [17242] | [17242] | P181_PAIRED_ACCEPT | [17242] |
| Demir · news_1735 | PROPN 336680 | [171780] | [171780] | P181_PAIRED_ACCEPT | [171780] |
| Demir · ins_1183 | NOUN 171780 | [171780] | [171780] | P181_PAIRED_ACCEPT | [171780] |
| Arzu · ess_96 | PROPN 306847 | [26794] | [26794] | P181_PAIRED_ACCEPT | [26794] |
| Arzu · pop_518 | NOUN 26794 | [26794] | [26794] | P181_PAIRED_ACCEPT | [26794] |
| Ay · pop_1000 | PROPN 312958 | [38724] | [38724] | P181_PAIRED_ACCEPT | [38724] |
| Ay · ins_746 | NOUN 38724 | [38724] | [38724] | P181_PAIRED_ACCEPT | [38724] |
| Karanfil · pop_139 | NOUN 15592 | [15592] | [15592] | P181_PAIRED_ACCEPT | [15592] |

| A2 grubu | CALIB öğrenme | CALIB eşik | Sonuç |
|---|---|---|---|
| given | {'wrong': 6} | {'wrong': 2} | FIT_CONFLICT |
| surname | {} | {} | FIT_NO_WITNESS |

| DEV | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P191 | 19514 | 155 | 3 | 3696 | 110 | 2 |

Üç önceki kazanım ve bir veto içinde korunan karar 4/4. DEV’de 9 A3 değişimi ve 8 doğru kabul kaybı var. Yeni yanlış, belirsiz veya hizasız yol yayımı 0.

TRAIN hedefleri geliştirme örnekleridir. DEV daha önce incelenmiştir. Cümleler ve fiziksel yollar focus.json ve dev-changes.json dosyalarında kayıtlıdır.
