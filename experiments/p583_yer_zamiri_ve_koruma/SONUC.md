# P583 · Yer zamiri ve önceki doğrular

İki kol P582 dar seçimlerinden başladı. P582 geniş koluna özgü 27 değişim 21 cümlede incelendi. Önceki 15 kayıp dokuz cümledeydi. Önlenen kayıplar tabandaki 22.100 doğruya dahildir.

| Kol | Kazanım / 12 | Önlenen kayıp / 15 | Kayıp | Doğru | Yanlış | BPE |
|---|---:|---:|---:|---:|---:|---:|
| P582 dar | — | — | — | 22.100 | 309 | 4.634 |
| P582 geniş | 12 | 0 | 15 | 22.097 | 312 | 4.634 |
| Yer kararını ertele | 10 | 15 | 0 | 22110 | 299 | 4634 |
| Yer bağlamını sına | 12 | 15 | 0 | 22112 | 297 | 4634 |

## P582'deki dayanaklara göre dağılım

| Grup | Kol | Konum | Cümle | Kazanım | Önlenen kayıp | Kayıp |
|---|---|---:|---:|---:|---:|---:|
| Önceki kazanımlar | Yer kararını ertele | 10 | 10 | 10 | 0 | 0 |
| Önceki kazanımlar | Yer bağlamını sına | 10 | 10 | 10 | 0 | 0 |
| Yer bildiren sözcükler | Yer kararını ertele | 13 | 7 | 0 | 11 | 0 |
| Yer bildiren sözcükler | Yer bağlamını sına | 13 | 7 | 2 | 11 | 0 |
| Diğer riskler | Yer kararını ertele | 4 | 4 | 0 | 4 | 0 |
| Diğer riskler | Yer bağlamını sına | 4 | 4 | 0 | 4 | 0 |

## Korumalar

| Kol | 22.100 doğru | 27 engel | 489 tarihsel | Önceki 79 | Son 22 | Hedef dışı değişim | Koruma | Tam hedef |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Yer kararını ertele | 22100 | 27 | 489 | 79 | 22 | 0 | geçti | hayır |
| Yer bağlamını sına | 22100 | 27 | 489 | 79 | 22 | 0 | geçti | evet |

**Yer kararını ertele** kolunda DEV'de 2 kazanım ve 0 kayıp, P225'te 8 kazanım ve 0 kayıp var. Kazanım görülen cümle sayısı 10, kayıp görülen cümle sayısı 0.

**Yer bağlamını sına** kolunda DEV'de 2 kazanım ve 0 kayıp, P225'te 10 kazanım ve 0 kayıp var. Kazanım görülen cümle sayısı 12, kayıp görülen cümle sayısı 0.

## Yer bildiren sözcükler

| Bağlam | Önceki geniş | Erteleme | Yer bağlamı | Dayanak |
|---|---|---|---|---|
| Oradan [oraya] koşuyorum . | kayıp | kayıp önlendi | kayıp önlendi | tamlayan veya çıkış ve varış ikilisi |
| Galata Kulesi / [Orada] doğduk orada yaşadık / Orada ağladık orada güld | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| Galata Kulesi / Orada doğduk [orada] yaşadık / Orada ağladık orada güldük / Orada bü | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| Galata Kulesi / Orada doğduk orada yaşadık / [Orada] ağladık orada güldük / Orada büyüttük , orada ö | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| si / Orada doğduk orada yaşadık / Orada ağladık [orada] güldük / Orada büyüttük , orada öldük / Ama bir | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| / Orada ağladık orada güldük / Orada büyüttük , [orada] öldük / Ama bir gün geldi ki orayı terkettik Ga | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| erkettik Galata Kulesi İstanbul'un sembolü / Ay [oradan] yükselir , güneş oradan doğar / Ah Galata Kules | kayıp | kayıp önlendi | kayıp önlendi | ayrılma hâlinde bağımsız yer kanıtı eksik |
| stanbul'un sembolü / Ay oradan yükselir , güneş [oradan] doğar / Ah Galata Kulesi / Seni sevdik , seni y | kayıp | kayıp önlendi | kayıp önlendi | ayrılma hâlinde bağımsız yer kanıtı eksik |
| [Burada] çalışırken gittiği bir Cisco eğitiminde CCIE pr | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| Türkiye'nin diğer ülkelerden geride olmadığını [burada] çalışarak ülkesine faydalı olmak istediğini bel | kayıp | kayıp önlendi | kayıp önlendi | bulunma hâlinde yalnız fiil komşuluğu yeterli değil |
| Biz arkadaşları [buraya] getirdik , onlar kendilerini yukarıda görüyor . | kayıp | kayıp önlendi | kayıp önlendi | yönelme için bağımsız yön ve öbek kanıtı eksik |
| en bile banka alış satış farkı koyuyor o parada [oraya] gider. | kazanım | ertelendi | kazanım | belirleyicili ad öbeği ardından yönelme ve son hareket fiili |
| n Kökleri: Kayaçların çatlaklarına giren kökler [burada] büyüyüp kayaçların parçalanmasına neden olur. | kazanım | ertelendi | kazanım | bulunma hâli, sıralama zarf-fiili, tamlayan ve ayrı yüklem |

## Önceki kazanımlar

| Bağlam | Önceki geniş | Erteleme | Yer bağlamı | Dayanak |
|---|---|---|---|---|
| İkindinin [ardından] kılınan cenaze namazından sonra Özbilgin in cen | kazanım | kazanım | kazanım | tamlayan ve sıfat-fiilli ad öbeği arasında iyelik ve ayrılma |
| oyunu yapıyor FRANCIS Fukuyama , AB'nin çeşitli [kuralları] koyarken izlediği yolların da Bizans entrikalar | kazanım | kazanım | kazanım | çoğul nesne, zarf-fiil ve sonraki tamlayan |
| Allah'ım, indirdiğin [kitabına], gönderdiğin Peygamberine iman ettim. | kazanım | kazanım | kazanım | iki sınır arasında ikinci kişi sıfat-fiili ve yönelme |
| Birçok sinema, tiyatro, televizyon [programı] ve etkinliklerde oyuncu, sunucu ve seslendirmen | kazanım | kazanım | kazanım | sıralama ve çekimli çoğul öğe öncesinde tamlama |
| Senden [yana] yumuşak bir tavır sadece senin fikrine karşı du | kazanım | kazanım | kazanım | ayrılma hâlli zamir ile nitelemeli ad öbeği arasında ilgeç |
| Kocanla [konuş] ewinizi falan ayırın uzak bi yere taşının boşan | kazanım | kazanım | kazanım | ikinci kişi iyelikli araç tümleci ve sıralı emir |
| Tek öğrenmen en [kolay] nasıl yüzde hesaplaması yapabileceğindir. | kazanım | kazanım | kazanım | iki eylem adı arasında üstünlük ve soru zarfı |
| rileri senkronize etmeye çalışmasından rahatsız [olmuş] olabilirsiniz. | kazanım | kazanım | kazanım | sıfat ardından aynı kökte yeterlik bildiren çekimli fiil |
| Bu defa kenarlara [taşacak] büyüklükde olmasın. | kazanım | kazanım | kazanım | yönelme ve olumsuz emir arasında türemiş başın yüzey ipucu |
| Online'ı farklı kılan özellik ``üçgen karşıtlık [sistemi]'' olarak adlandırılan yapı. | kazanım | kazanım | kazanım | tırnakla kapanan türemiş tamlama ve zarf-fiil |

## Diğer riskler

| Bağlam | Önceki geniş | Erteleme | Yer bağlamı | Dayanak |
|---|---|---|---|---|
| Çünkü şu an [işi] doğru yapanı bulmak gerekiyor . | kayıp | kayıp önlendi | kayıp önlendi | ilgeç etiketi tek başına iyeliği doğrulamıyor |
| Tasma sayesinde firmayı ilgilendiren [bütün] hareketler izlenebiliyor . | kayıp | kayıp önlendi | kayıp önlendi | ad ve yüklem tek başına belirleyiciyi ayırmıyor |
| Bumin , " Yetim kalan kız [çocuğu] ile erkek çocuk arasında hukuksal bir farklılık | kayıp | kayıp önlendi | kayıp önlendi | ilgeç etiketi tek başına iyeliği doğrulamıyor |
| nız yedeklemenin en güncel yedekleme olduğundan [emin] olun. | kayıp | kayıp önlendi | kayıp önlendi | yardımcı fiilden önce sıfat korunur |

## Yorum sınırı

Yedi yer kararı tek cümleye ait. Kaynakla uyum dilbilgisel yorumun bağımsız doğrulaması sayılmaz. 489 tarihsel konum 484 doğru kabul ve beş BPE içerir. Koruma grupları örtüşür.

28.450 DEV ve P225 geliştirme konumu karşılaştırıldı. Yalnız 27 kayıtlı öneri değişime açıktı. Hedef dışındaki 28.423 konum tasarım gereği sabit tutuldu. Eğitim, kalibrasyon, etiket değişikliği, kapalı TEST ve yayına aktarım yoktur.
