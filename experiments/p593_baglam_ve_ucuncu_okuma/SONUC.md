# P593 · Bağlam ve üçüncü okuma denetimi

P592 geniş kolundaki 14 konum için 129 çözümleme, 132 fiziksel yol ve konum bazında 91 farklı token dizisi karşılaştırıldı. Her hedefte başlangıçta hem kaynak çözümlemesi hem dizi farklıydı.

| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P592 geniş | 0/14 | 0/14 | 22.247 | 162 | 0 | 0 | 0 | 0 |
| Dar | 1/14 | 1/14 | 22.248 | 161 | 1 | 0 | 1 | 0 |
| Geniş | 6/14 | 6/14 | 22.253 | 156 | 6 | 0 | 6 | 0 |

- **Dar** · Tüm korumalar sağlandı. Hedefte 1 kazanım, hedef dışında 0 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.
- **Geniş** · Tüm korumalar sağlandı. Hedefte 6 kazanım, hedef dışında 0 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.

## Grup ve panel sonuçları

Hücrelerde ilk oran tam çözümleme, ikinci oran sıralı token kimlikleridir.

| Küme | P592 geniş | Dar | Geniş |
|---|---:|---:|---:|
| Gösterim farkı | 0/3 · 0/3 | 1/3 · 1/3 | 3/3 · 3/3 |
| Belirsiz bağlam | 0/8 · 0/8 | 0/8 · 0/8 | 3/8 · 3/8 |
| İki okuma da tartışmalı | 0/3 · 0/3 | 0/3 · 0/3 | 0/3 · 0/3 |
| Hedef | 0/14 · 0/14 | 1/14 · 1/14 | 6/14 · 6/14 |
| Paylaşılan referans dizisi | 0/1 · 0/1 | 0/1 · 0/1 | 0/1 · 0/1 |
| 41 ayrı kontrol | 0/41 · 0/41 | 0/41 · 0/41 | 0/41 · 0/41 |
| DEV | 19.615/19.706 · 19.038/19.078 | 19.615/19.706 · 19.038/19.078 | 19.617/19.706 · 19.040/19.078 |
| P225 | 2.632/2.703 · 2.634/2.703 | 2.633/2.703 · 2.635/2.703 | 2.636/2.703 · 2.638/2.703 |
| Toplam | 22.247/22.409 · 21.672/21.781 | 22.248/22.409 · 21.673/21.781 | 22.253/22.409 · 21.678/21.781 |

DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. Her iki kolun çıktısı da özgün metne geri çözüldü.

## Üçüncü okuma incelemesi

Öneriler bağlamı tartışmak için ayrıldı. Hiçbiri kazanım sayısına veya seçimlere eklenmedi.

### notları

galanmalara karşın ekonomik verilerin , varolan [notları] desteklediğini belirtti .

- Taban · not + NUMBER_PL + POSS_3_SING → NOUN
- Kaynak · not + NUMBER_PL + POSS_3_PLUR → NOUN
- İkisi dışındaki aday sayısı 10.
- İnceleme · not + NUMBER_PL + CASE_ACC → NOUN. niteleyiciden sonra iç nesne, iyelikli yan cümle ve ayrı üst yüklem. Token yolları [[37856, 222970, 223448]].

### alacak

yaparak az da olsa kaybettiği pazarı nasıl geri [alacak] sorgulamadan edemiyorum .

- Taban · al + PART_FUT → ADJ
- Kaynak · alacak → NOUN
- İkisi dışındaki aday sayısı 2.
- İnceleme · al + TAM_FUT + AGR_3_SING → VERB. soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek zaman (komşu ipucuyla). Token yolları [[216243, 224206, 223729]].

### göre

yrediyor Daum , nasıl oluyor da , bir maçın göz [göre] kaybedilişine haftalardır aynı şekilde seyirci 

- Taban · göre → ADP
- Kaynak · gör + TAM_OPT + AGR_3_SING → VERB
- İkisi dışındaki aday sayısı 0.
- Üçüncü aday yok. yönelme tümleci yok, olası eksik ikilemeden bağımsız istek kipi çıkarılamaz.

## Aynı diziye giden adaylar

**ettiklerini** için 2 aday aynı kaynak dizisini üretiyor. Dizi eşleşmesi tek başına birini seçmeye yetmez.
- et + PART_DIK + ZERO_NOUN + NUMBER_PL + POSS_3_SING + CASE_ACC → NOUN
- et + PART_DIK + NUMBER_PL + POSS_3_SING + CASE_ACC → NOUN
Virgül sonrası · hayvan başına ortalama 30 litre süt aldıklarını söylüyorlar

## On dört konum

| Sözcük | Küme | Aday | Dar | Geniş | Geniş kol gerekçesi |
|---|---|---:|---|---|---|
| ihlalleriyle | Belirsiz bağlam | 5 | erteleme | erteleme | iç tamlamadaki ad çoğulu ile dış tamlamanın sahibi ayrı tutuldu |
| üstüne | Belirsiz bağlam | 7 | erteleme | erteleme | alıntı sonu, ikinci kişi için açık tamlayan kanıtı aranmalı |
| Tatlı | Gösterim farkı | 8 | zayıf | kazanım | tırnaklı iki sözcüklü başlıktaki ad okuması, sıfat görevi de mümkün |
| ettiklerini | Belirsiz bağlam | 16 | erteleme | erteleme | virgülden sonraki paralel adlaşma ve çoğul yüklem tekil sahip değişimini desteklemiyor |
| notları | İki okuma da tartışmalı | 12 | inceleme | inceleme | niteleyiciden sonra iç nesne, iyelikli yan cümle ve ayrı üst yüklem |
| oranları | Belirsiz bağlam | 12 | erteleme | erteleme | eş görevli başlar tek başına çoğul sahip kanıtı sağlamıyor |
| alacak | İki okuma da tartışmalı | 4 | erteleme | inceleme | soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek zaman |
| göre | İki okuma da tartışmalı | 2 | erteleme | erteleme | yönelme tümleci yok, olası eksik ikilemeden bağımsız istek kipi çıkarılamaz |
| yerleri | Belirsiz bağlam | 24 | zayıf | kazanım | gibi öncesinde birden çok ad ve sonrasında eylem adlı tamlama |
| programlarının | Belirsiz bağlam | 12 | zayıf | kazanım | aynı kökten çoğul kişi adı ve onu izleyen iyelik zinciri |
| tuşlarına | Belirsiz bağlam | 12 | erteleme | erteleme | işaret dizisindeki çokluk sahibin sayısını göstermiyor |
| etlerinin | Belirsiz bağlam | 8 | zayıf | kazanım | virgülle sıralı iki ad ve iyelikli yönelme başı, ortak sahip yorumu |
| Ertesi | Gösterim farkı | 3 | kazanım | kazanım | zaman adından önce kök ve iyelik çözümlemesi, ardından zarf ve yüklem |
| önceden | Gösterim farkı | 4 | zayıf | kazanım | nesne ile yüklem arasında zaman bildiren ayrılma biçimi |

## Koruma denetimi

| Küme | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.247/22.247 | 22.247/22.247 |
| Doğru token dizisi | 21.672/21.672 | 21.672/21.672 |
| P592 kazanımı | 9/9 | 9/9 |
| P591 kazanımı | 12/12 | 12/12 |
| P591 alternatif yorum | 7/7 | 7/7 |
| P590 kazanımı | 2/2 | 2/2 |
| P589 kazanımı | 19/19 | 19/19 |
| P587 kazanımı | 41/41 | 41/41 |
| P588 düzeltmesi | 1/1 | 1/1 |
| Engelleme | 27/27 | 27/27 |
| Tarihsel eşleşme | 489/489 | 489/489 |
| Kaynak şüphesi | 41/41 | 41/41 |
| A1 eksiği | 98/98 | 98/98 |
| Çoklu yol | 9/9 | 9/9 |

Kümeler örtüşür. Dokuz P592 kazanımı önceki doğruların içindedir. 41 kaynak şüphesi ana ölçümde kalır. Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.

DEV ve P225 geliştirme kayıtlarıdır. Gerekçeler inceleme taslağıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
