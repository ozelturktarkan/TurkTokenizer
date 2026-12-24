# P594 · Sekiz konumda karşıt bağlam denetimi

P593 geniş kolundaki sekiz konum için 70 çözümleme, 70 fiziksel yol ve konum bazında 48 farklı token dizisi karşılaştırıldı. Her hedefte başlangıçta hem kaynak çözümlemesi hem dizi farklıydı.

| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P593 geniş | 0/8 | 0/8 | 22.253 | 156 | 0 | 0 | 0 | 0 |
| Dar | 0/8 | 0/8 | 22.253 | 156 | 0 | 0 | 0 | 0 |
| Geniş | 2/8 | 2/8 | 22.255 | 154 | 2 | 0 | 2 | 0 |

- **Dar** · Tüm korumalar sağlandı. Hedefte 0 kazanım, hedef dışında 0 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.
- **Geniş** · Tüm korumalar sağlandı. Hedefte 2 kazanım, hedef dışında 0 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.

Geniş kolda çoğul sahip aktarımı 2 kararı değiştirdi. 2 kazanım, 0 kayıp ve hedef dışında 0 değişim var. İç öbeğin veya eş görevli başların çokluğu, sahibin sayısını tek başına kanıtlamaz.

## Grup ve panel sonuçları

Hücrelerde ilk oran tam çözümleme, ikinci oran sıralı token kimlikleridir.

| Küme | P593 geniş | Dar | Geniş |
|---|---:|---:|---:|
| İyelik ve kişi | 0/5 · 0/5 | 0/5 · 0/5 | 2/5 · 2/5 |
| İki okuma da tartışmalı | 0/3 · 0/3 | 0/3 · 0/3 | 0/3 · 0/3 |
| Hedef | 0/8 · 0/8 | 0/8 · 0/8 | 2/8 · 2/8 |
| Hedef dışı aynı yazımlar | 41/41 · 41/41 | 41/41 · 41/41 | 41/41 · 41/41 |
| Paylaşılan referans dizisi | 0/1 · 0/1 | 0/1 · 0/1 | 0/1 · 0/1 |
| 41 ayrı kontrol | 0/41 · 0/41 | 0/41 · 0/41 | 0/41 · 0/41 |
| DEV | 19.617/19.706 · 19.040/19.078 | 19.617/19.706 · 19.040/19.078 | 19.619/19.706 · 19.042/19.078 |
| P225 | 2.636/2.703 · 2.638/2.703 | 2.636/2.703 · 2.638/2.703 | 2.636/2.703 · 2.638/2.703 |
| Toplam | 22.253/22.409 · 21.678/21.781 | 22.253/22.409 · 21.678/21.781 | 22.255/22.409 · 21.680/21.781 |

DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. Her iki kolun çıktısı da özgün metne geri çözüldü.

Hedefler dışında aynı yazıma sahip 41 konum bulundu. Büyük ve küçük harfler Türkçe kurallarla karşılaştırıldı. Bu konumlar panel toplamının içinde.

## Karşıt bağlamlar

Her sözcüğün P593 başlangıç seçimi ve adayları sabit. Komşuların biçim ve çözümlemeleri tasarlandı. Sınanan rol, tam kaynak anahtarından daha dar bir özelliktir. Bu tablo panel puanına eklenmez.

140 aday değerlendirmesinde 16/16 bağlamda beklenen ipucu, 8/8 çiftte iki ipucu birden bulundu. Seçilen adayın rol uyumu başlangıçta 8/16, dar kolda 9/16 ve geniş kolda 10/16. Taban rolüyle uyum kaybı dar kolda 0, geniş kolda 0.

| Yapay bağlam | Beklenen rol | Bulunan ipucu | Rolü taşıyan aday | Dar | Geniş |
|---|---|---|---:|---|---|
| Onun [ihlalleriyle] ilgilendik . | POSS_3_SING | POSS_3_SING | 3/5 | uyumlu · erteleme | uyumlu · erteleme |
| Onların [ihlalleriyle] ilgilendik . | POSS_3_PLUR | POSS_3_PLUR | 2/5 | uyumsuz · rakip | uyumsuz · rakip |
| Senin [üstüne] düştü . | POSS_2_SING | POSS_2_SING | 2/7 | uyumlu · öneri | uyumlu · öneri |
| Onun [üstüne] düştü . | POSS_3_SING | POSS_3_SING | 2/7 | uyumlu · erteleme | uyumlu · erteleme |
| Onun [ettiklerini] unutmadım . | POSS_3_SING | POSS_3_SING | 6/16 | uyumsuz · rakip | uyumsuz · rakip |
| Onların [ettiklerini] unutmadım . | POSS_3_PLUR | POSS_3_PLUR | 4/16 | uyumlu · ortak dizi | uyumlu · ortak dizi |
| Öğrencinin [notları] yükseldi . | POSS_3_SING | POSS_3_SING | 5/12 | uyumlu · erteleme | uyumlu · erteleme |
| Bu [notları] inceledim . | CASE_ACC | CASE_ACC | 1/12 | uyumsuz · inceleme | uyumsuz · inceleme |
| Bankanın [oranları] değişti . | POSS_3_SING | POSS_3_SING | 5/12 | uyumlu · erteleme | uyumlu · erteleme |
| Bankaların [oranları] değişti . | POSS_3_PLUR | POSS_3_PLUR | 2/12 | uyumsuz · rakip | uyumsuz · rakip |
| Ödülü [alacak] öğrenci geldi . | sıfat-fiil | sıfat-fiil | 1/4 | uyumlu · erteleme | uyumlu · erteleme |
| Kim ödülü [alacak] ? | çekimli gelecek | çekimli gelecek | 1/4 | uyumsuz · inceleme | uyumsuz · inceleme |
| Bana [göre] doğru . | ilgeç | ilgeç | 1/2 | uyumlu · erteleme | uyumlu · erteleme |
| Dilerim o mutluluğu [göre] ! | istek | istek | 1/2 | uyumsuz · zayıf | uyumlu · öneri |
| Klavyenin [tuşlarına] dokundum . | POSS_3_SING | POSS_3_SING | 5/12 | uyumlu · erteleme | uyumlu · erteleme |
| Klavyelerin [tuşlarına] dokundum . | POSS_3_PLUR | POSS_3_PLUR | 2/12 | uyumsuz · rakip | uyumsuz · rakip |

Tek bir rol birden çok adaya uyabilir. İncelemeye ayrılan alternatifler, ortak diziler ve birden çok uyumlu aday seçim değişikliği için yeterli sayılmaz.

## Üçüncü okuma incelemesi

Öneriler bağlamı tartışmak için ayrıldı. Hiçbiri kazanım sayısına veya seçimlere eklenmedi.

### notları

galanmalara karşın ekonomik verilerin , varolan [notları] desteklediğini belirtti .

- Taban · not + NUMBER_PL + POSS_3_SING → NOUN
- Kaynak · not + NUMBER_PL + POSS_3_PLUR → NOUN
- İkisi dışındaki aday sayısı 10.
- İnceleme · not + NUMBER_PL + CASE_ACC → NOUN. niteleyici ve adlaşmış yüklem arasında iç nesne olasılığı. Token yolları [[37856, 222970, 223448]].

### alacak

yaparak az da olsa kaybettiği pazarı nasıl geri [alacak] sorgulamadan edemiyorum .

- Taban · al + PART_FUT → ADJ
- Kaynak · alacak → NOUN
- İkisi dışındaki aday sayısı 2.
- İnceleme · al + TAM_FUT + AGR_3_SING → VERB. soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek olasılığı (komşu ipucuyla). Token yolları [[216243, 224206, 223729]].

### göre

yrediyor Daum , nasıl oluyor da , bir maçın göz [göre] kaybedilişine haftalardır aynı şekilde seyirci 

- Taban · göre → ADP
- Kaynak · gör + TAM_OPT + AGR_3_SING → VERB
- İkisi dışındaki aday sayısı 0.
- Üçüncü aday yok. olası eksik ikileme, yönelme tümleci ve bağımsız dilek kanıtı yok.

## Aynı diziye giden adaylar

**ettiklerini** için 2 aday aynı kaynak dizisini üretiyor. Dizi eşleşmesi tek başına birini seçmeye yetmez.
- et + PART_DIK + ZERO_NOUN + NUMBER_PL + POSS_3_SING + CASE_ACC → NOUN
- et + PART_DIK + NUMBER_PL + POSS_3_SING + CASE_ACC → NOUN
Virgül sonrası · hayvan başına ortalama 30 litre süt aldıklarını söylüyorlar

## Sekiz konum

| Sözcük | Küme | Aday | Dar | Geniş | Geniş kol gerekçesi |
|---|---|---:|---|---|---|
| ihlalleriyle | İyelik ve kişi | 5 | zayıf | kazanım | risk sınaması, eş görevli çoğul öbeklerden dış başa çoğul sahip aktarımı |
| üstüne | İyelik ve kişi | 7 | erteleme | erteleme | alıntı sonunda ikinci kişi için açık tamlayan yok |
| ettiklerini | İyelik ve kişi | 16 | erteleme | erteleme | paralel yan cümle ve çoğul yüklem, örtük öznenin tekilliği belirsiz |
| notları | İki okuma da tartışmalı | 12 | inceleme | inceleme | niteleyici ve adlaşmış yüklem arasında iç nesne olasılığı |
| oranları | İyelik ve kişi | 12 | zayıf | kazanım | risk sınaması, ortak tamlayanlı eş görevli iki baştan çoğul sahip çıkarımı |
| alacak | İki okuma da tartışmalı | 4 | erteleme | inceleme | soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek olasılığı |
| göre | İki okuma da tartışmalı | 2 | erteleme | erteleme | olası eksik ikileme, yönelme tümleci ve bağımsız dilek kanıtı yok |
| tuşlarına | İyelik ve kişi | 12 | erteleme | erteleme | tuş dizisindeki işaretler sahibin sayısını göstermiyor |

## Koruma denetimi

| Küme | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.253/22.253 | 22.253/22.253 |
| Doğru token dizisi | 21.678/21.678 | 21.678/21.678 |
| P593 kazanımı | 6/6 | 6/6 |
| Zayıf kanıtlı P593 kazanımı | 5/5 | 5/5 |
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

Kümeler örtüşür. Altı P593 kazanımı önceki doğruların içinde. Beş zayıf kanıtlı kazanım bu altının içinde. 41 kaynak şüphesi ana ölçümde kalır. Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.

DEV ve P225 geliştirme kayıtlarıdır. Gerekçeler inceleme taslağıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
