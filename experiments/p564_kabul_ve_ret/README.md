# P564 · P185 kabul ve ret denetimi

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Paket makbuzu](preparation.json) · [P563 incelemesi](../p563_uc_sistem_dev_web/KOSU-INCELEMESI.md)

BASLAT.cmd dosyasını çift tıklayın. Yerel CPU üzerinde tek koşuda P185, dar kural ve ek bağlam kuralı karşılaştırılır. P563’ün 153 kayıtlı bölümünden 1.985 DEV ve 512 web cümlesi okunur. Modeller yeniden çalıştırılmaz. Eğitim, yeni kalibrasyon, eşik arama, ağ erişimi, üretim değişikliği ve kapalı TEST yoktur. Bu veriler yöntem geliştirmede kullanıldığı için sonuçlar regresyon denetimi içindir.

## Karar nasıl veriliyor?

Tüm ham metin birimleri aynı kuralla taranır. P185 ve A/B için kayıtlı seçim, kabul, fiziksel kimlik ve P21 adayları kullanılır. Sıklıklar P21’in donmuş doğal eğitim kayıtlarından gelir. Kişi, hâl, sözcük türü ve yakın komşular P21 sözcük sınırları içinde değerlendirilir. Kaynak etiketi, hedef adresi, kontrol üyeliği ve referans yolun adaylar arasında olup olmadığı karar kuralına girmez. Önce kararlar kapatılır. Ardından kaynak ve grup kayıtlarıyla ölçüm yapılır.

- **P185** kendi seçimi ve kabul kapısıyla referans sistemdir.
- **Dar** kural, P180_BPE nedeniyle reddedilmiş, sınırı açık, tamamlanmış ve kodlanabilir bir P185 yolunu inceler. A ve B aynı yolu ve kimlikleri önermeli, en az biri kabul etmelidir. P546 rakip önermemeli, yazım veya bağlam engeli bulunmamalıdır. Baskın doğal sıklık ve uygun bağlam ya da iki kabul ve tek gözlenen ad yolu aranır. Eski bir kabulün reddi için iki eşik reddine ek olarak P546 ve yeni seçicilerden en az biri aynı rakibi önermelidir.
- **Bağlam** kuralı ek çekim ve komşu kanıtını da sınar. Birleşen rakip seçimleri, başsız belirleyici, gelecek zaman ve sıfat-fiil ayrımı, karşıtlık, başlıkta özel ad ve koşut nesne ipuçları iki eşik reddiyle birlikte değerlendirilir. Genişletilen kabul ve retlerin ek kazançları ve maliyetleri ayrı gösterilir.
- İki kural da P185’in fiziksel yolunu değiştiremez. A ve B’nin veto ettiği bir kabulde BPE’ye dönmek için kayıtlı BPE dizileri aynı olmalıdır. Engellenen yanlış kabul, düzeltilmiş morfolojik yol sayılmaz. Geniş kural otomatik seçilmez.

## Hedefler ve koruma

| Kayıt | Sayı | İzlenen sonuç |
|---|---:|---|
| Yeni doğru fırsatı | 66 | Aynı yoldan kazanım ve farklı öneri gereksinimi |
| Aday eksikliği | 65 | Yeni yanlış kabul |
| Doğru adayı olan uyuşmazlık | 13 | Yeni yanlış kabul |
| Belirsiz referans | 4 | Belirsiz kabul |
| Önceki yanlışlar | 110 | Engellenen yanlış ve kalan uyuşmazlık |
| Tüm P185 doğruları | 21.975 | Kayıp ve kimlik dizisi aynı kalanlar |
| İki kolun birlikte reddettiği doğrular | 4.218 | P185 korumasının alt grubu |
| Tarihsel panel | 515 | 484 eski doğru kabul, beş ek öneri ve 26 açık konum |

258 hedefin 30’u panelde de bulunur. Sayılar genel toplama tekrar eklenmez. 489 tarihsel hedef için P546 kuralı ayrı öneri üretir. Kimlikleri eski P545 adaylarıyla doğrulanır. Beş ek öneri P185’in eski yanlışlarından geldiği için sabit A3 ile bu beşinde doğru kabul elde edilemez. P546 önerisinin korunması, çıktıdaki doğru kabul ve yanlışın BPE’ye dönmesi ayrı sayılır.

Tüm değişimler 23.478 DEV ve 4.972 P225 web konumunda karşılaştırılır. P225’te 3.148 tam yol ve 3.788 kök puanlanabilir. Belirsiz ve bölünmüş konumlar ayrı tutulur. Toplamlar ve kimlikler dosyalardan ikinci kez sayılır.

## Kayıtlar

İlerleme status.json ve runs altındaki run.log dosyasına yazılır. Kesintiden sonra aynı başlatıcıyı açın. Kararlar kapatılmışsa iz makbuzu denetlenir ve ölçümden devam edilir. Daha erken kesintide yalnız P564 taraması yenilenir. Tamamlanmış deney yeniden açıldığında kayıtlar doğrulanır.

Bittiğinde SONUC.md üzerinden inceleme_258.tsv, degisenler.tsv, panel_515.tsv, bes_ek.tsv, koruma_21975.tsv.gz, ortak_ret_4218.tsv.gz, kararlar.tsv.gz, karsilastirma.tsv ve belgeler.tsv dosyalarına ulaşabilirsiniz. Kararlardaki shadow ayrı P546 önerisi, same ise tarihsel kimlikleriyle doğrulanan son kabul bilgisidir.
