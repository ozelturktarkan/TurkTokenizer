# P595 · Adın ve sahibin sayısı

P594 geniş kolundaki altı konum için 53 çözümleme, 53 fiziksel yol ve konum bazında 36 farklı token dizisi karşılaştırıldı. Her hedefte başlangıçta hem kaynak çözümlemesi hem dizi farklıydı.

| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P594 geniş | 0/6 | 0/6 | 22.255 | 154 | 0 | 0 | 0 | 0 |
| Dar | 0/6 | 0/6 | 22.249 | 160 | 0 | 6 | 0 | 6 |
| Geniş | 0/6 | 0/6 | 22.247 | 162 | 0 | 8 | 0 | 8 |

- **Dar** · Koruma veya kapsam sapması var. Hedefte 0 kazanım, hedef dışında 6 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.
- **Geniş** · Koruma veya kapsam sapması var. Hedefte 0 kazanım, hedef dışında 8 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.

Geniş kolda zayıf çoğul sahip kanıtı 0 kararı değiştirdi. 0 kazanım, 0 kayıp ve hedef dışında 0 değişim var. İç öbeğin veya eş görevli başların çokluğu, sahibin sayısını tek başına kanıtlamaz.

## Önceki iki kazanımın yeniden seçimi

Ana panelde P594 düzeltmeleri kilitlidir. Ayrı denetim aynı adaylarla P593 başlangıcını kullanır. Bu iki seçimde kilit yoktur. Aynı morfolojik anahtar ve sıralı kimlik dizisi birlikte aranır.

Dar kol 0/2, geniş kol 2/2 kararı yeniden üretti. Bunlar yeni kazanım sayılmadı. Ayrıntılar yeniden_secim_2.tsv dosyasındadır.

## Grup ve panel sonuçları

Hücrelerde ilk oran tam çözümleme, ikinci oran sıralı token kimlikleridir.

| Küme | P594 geniş | Dar | Geniş |
|---|---:|---:|---:|
| İyelik ve kişi | 0/3 · 0/3 | 0/3 · 0/3 | 0/3 · 0/3 |
| İki okuma da tartışmalı | 0/3 · 0/3 | 0/3 · 0/3 | 0/3 · 0/3 |
| Hedef | 0/6 · 0/6 | 0/6 · 0/6 | 0/6 · 0/6 |
| Hedef dışı aynı yazımlar | 41/41 · 41/41 | 41/41 · 41/41 | 41/41 · 41/41 |
| Paylaşılan referans dizisi | 0/1 · 0/1 | 0/1 · 0/1 | 0/1 · 0/1 |
| 41 ayrı kontrol | 0/41 · 0/41 | 0/41 · 0/41 | 0/41 · 0/41 |
| DEV | 19.619/19.706 · 19.042/19.078 | 19.614/19.706 · 19.037/19.078 | 19.612/19.706 · 19.035/19.078 |
| P225 | 2.636/2.703 · 2.638/2.703 | 2.635/2.703 · 2.637/2.703 | 2.635/2.703 · 2.637/2.703 |
| Toplam | 22.255/22.409 · 21.680/21.781 | 22.249/22.409 · 21.674/21.781 | 22.247/22.409 · 21.672/21.781 |

DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. Her iki kolun çıktısı da özgün metne geri çözüldü.

P594’ün sekiz örneği dışında aynı yazıma sahip 41 konum bulundu. Büyük ve küçük harfler Türkçe kurallarla karşılaştırıldı. Bu konumlar panel toplamının içinde.

## Karşıt bağlamlar

Her sözcüğün P593 başlangıç seçimi ve adayları sabit. Komşuların biçim ve çözümlemeleri tasarlandı. Sınanan rol, tam kaynak anahtarından daha dar bir özelliktir. Bu tablo panel puanına eklenmez.

140 aday değerlendirmesinde 16/16 bağlamda beklenen ipucu, 8/8 çiftte iki ipucu birden bulundu. Seçilen adayın rol uyumu başlangıçta 8/16, dar kolda 12/16 ve geniş kolda 14/16. Taban rolüyle uyum kaybı dar kolda 0, geniş kolda 0.

| Yapay bağlam | Beklenen rol | Bulunan ipucu | Rolü taşıyan aday | Dar | Geniş |
|---|---|---|---:|---|---|
| Onun [ihlalleriyle] ilgilendik . | POSS_3_SING | POSS_3_SING | 3/5 | uyumlu · erteleme | uyumlu · erteleme |
| Onların [ihlalleriyle] ilgilendik . | POSS_3_PLUR | POSS_3_PLUR | 2/5 | uyumlu · öneri | uyumlu · öneri |
| Senin [üstüne] düştü . | POSS_2_SING | POSS_2_SING | 2/7 | uyumlu · öneri | uyumlu · öneri |
| Onun [üstüne] düştü . | POSS_3_SING | POSS_3_SING | 2/7 | uyumlu · erteleme | uyumlu · erteleme |
| Onun [ettiklerini] unutmadım . | POSS_3_SING | POSS_3_SING | 6/16 | uyumsuz · ortak dizi | uyumlu · öneri |
| Onların [ettiklerini] unutmadım . | POSS_3_PLUR | POSS_3_PLUR | 4/16 | uyumlu · erteleme | uyumlu · erteleme |
| Öğrencinin [notları] yükseldi . | POSS_3_SING | POSS_3_SING | 5/12 | uyumlu · erteleme | uyumlu · erteleme |
| Bu [notları] inceledim . | CASE_ACC | CASE_ACC | 1/12 | uyumsuz · inceleme | uyumsuz · inceleme |
| Bankanın [oranları] değişti . | POSS_3_SING | POSS_3_SING | 5/12 | uyumlu · erteleme | uyumlu · erteleme |
| Bankaların [oranları] değişti . | POSS_3_PLUR | POSS_3_PLUR | 2/12 | uyumlu · öneri | uyumlu · öneri |
| Ödülü [alacak] öğrenci geldi . | sıfat-fiil | sıfat-fiil | 1/4 | uyumlu · erteleme | uyumlu · erteleme |
| Kim ödülü [alacak] ? | çekimli gelecek | çekimli gelecek | 1/4 | uyumsuz · inceleme | uyumsuz · inceleme |
| Bana [göre] doğru . | ilgeç | ilgeç | 1/2 | uyumlu · erteleme | uyumlu · erteleme |
| Dilerim o mutluluğu [göre] ! | istek | istek | 1/2 | uyumsuz · zayıf | uyumlu · öneri |
| Klavyenin [tuşlarına] dokundum . | POSS_3_SING | POSS_3_SING | 5/12 | uyumlu · erteleme | uyumlu · erteleme |
| Klavyelerin [tuşlarına] dokundum . | POSS_3_PLUR | POSS_3_PLUR | 2/12 | uyumlu · öneri | uyumlu · öneri |

P594 geniş kolunda rol uyumu 10/16 idi. Aşağıdaki kazanım ve kayıplar aynı yapay örneklerin P594 geniş seçimleriyle karşılaştırıldı. Başın korunması, iyelik etiketinin dışındaki çözümlemenin aynı kalmasıdır. Yapay rol beklentisi adın sayısını bağımsız olarak doğrulamaz.

| Kol | Yeni rol uyumu | Kaybedilen rol | Eski dört rakipte uyum | İyelik rolü | Baş korundu |
|---|---:|---:|---:|---:|---:|
| Dar | 3 | 1 | 3/4 | 10/11 | 11/11 |
| Geniş | 4 | 0 | 4/4 | 11/11 | 11/11 |

Ayrı çoğul eki iki kolda da sabit tutuldu. Ortak dizi tek başına seçim gerekçesi olamaz. Geniş kol açık tamlayanla desteklenen aynı adlaşma yolunu ve iki taraftaki eş dizili çifti birlikte denetler.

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

## Altı konum

| Sözcük | Küme | Aday | Dar | Geniş | Geniş kol gerekçesi |
|---|---|---:|---|---|---|
| üstüne | İyelik ve kişi | 7 | erteleme | erteleme | alıntı sonunda ikinci kişi için açık tamlayan yok |
| ettiklerini | İyelik ve kişi | 16 | erteleme | erteleme | paralel yan cümle ve çoğul yüklem, örtük öznenin tekilliği belirsiz |
| notları | İki okuma da tartışmalı | 12 | inceleme | inceleme | niteleyici ve adlaşmış yüklem arasında iç nesne olasılığı |
| alacak | İki okuma da tartışmalı | 4 | erteleme | inceleme | soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek olasılığı |
| göre | İki okuma da tartışmalı | 2 | erteleme | erteleme | olası eksik ikileme, yönelme tümleci ve bağımsız dilek kanıtı yok |
| tuşlarına | İyelik ve kişi | 12 | erteleme | erteleme | tuş dizisindeki işaretler sahibin sayısını göstermiyor |

## Çoğul eki ve iyelik

İlk değer ayrı NUMBER_PL ekinin varlığını, ikinci değer iyelik etiketini gösterir. Ayrı çoğul ekinin yokluğu tekil anlamı kesinleştirmez.

| Hedef | P594 geniş | Dar | Geniş | Kaynak |
|---|---|---|---|---|
| üstüne | yok · POSS_3_SING | yok · POSS_3_SING | yok · POSS_3_SING | yok · POSS_2_SING |
| ettiklerini | var · POSS_3_PLUR | var · POSS_3_PLUR | var · POSS_3_PLUR | var · POSS_3_SING |
| tuşlarına | var · POSS_3_SING | var · POSS_3_SING | var · POSS_3_SING | yok · POSS_3_PLUR |

## Koruma denetimi

| Küme | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.249/22.255 | 22.247/22.255 |
| Doğru token dizisi | 21.674/21.680 | 21.672/21.680 |
| P594 kazanımı | 2/2 | 2/2 |
| P593 kazanımı | 6/6 | 6/6 |
| Zayıf kanıtlı P593 kazanımı | 5/5 | 5/5 |
| Aynı yazımlı doğal kontrol | 41/41 | 41/41 |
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

Kümeler örtüşür. İki P594 kazanımı önceki doğruların içinde. Beş zayıf kanıtlı seçim önceki altı P593 kazanımının içinde. 41 kaynak şüphesi ana ölçümde kalır. Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.

DEV ve P225 geliştirme kayıtlarıdır. Gerekçeler inceleme taslağıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
