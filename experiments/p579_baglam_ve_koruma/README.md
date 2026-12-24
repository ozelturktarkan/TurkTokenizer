# P579 · Bağlam ve koruma

Bu klasördeki **BASLAT.cmd** dosyasına çift tıklayın. Deney yerel CPU üzerinde çalışır. Ana kol ve soru kontrolü tek koşuda aynı P577 seçimlerinden başlar.

## Ne ölçülüyor?

P577 ana kolu 22.056 doğru, 353 yanlış kabul ve 4.634 BPE dönüşü verdi. P578 geniş kolu 14 konumu düzeltirken dokuz eski doğruyu kaybetti. P579, bu 23 önerinin hangilerinin ek bağlam denetiminden geçebildiğini ölçer. Kayıpsız tam hedef 22.070 doğru ve 339 yanlış kabuldür.

| P578'de kuralın gözlenen etkisi | Konum | Kazanım | Kayıp |
|---|---:|---:|---:|
| Yalnız kazanım | 11 | 11 | 0 |
| Karma | 8 | 3 | 5 |
| Yalnız kayıp | 4 | 0 | 4 |

Bu ayrım sadece sonuçları açıklamak için kullanılır. Kaynak etiketleri, deney grupları, sözcük adresleri ve kazanım listeleri karar kuralına girmez.

## Kararlar

- Seçenek sorularında iki tarafta da soru parçacığı aranır. Ana kol, iki odaktan sonra ortak bir sözcük çifti de arar. Soru kontrolü yalnızca bu ek koşulu kaldırır. Kısa veya eksiltili sorularda ana kol bir bağlaç önerisini erteleyebilir. Bu ölçüt keşif amaçlıdır.
- Gösterme zamiri önerisinde sağdaki çekimli fiilin yanında nesne ve öbek sınırı da incelenir.
- Sayıdan sonra miktar nitelemesi ve eylemden sonra zaman bağlantısı ayrılır.
- İkinci kişi iyelik önerilerinde ardışık tamlayanlar, komşu emir, aktarma yüklemi ve koşuldan sonra cümleyi bitiren emir denetlenir. Çözümlenmemiş sol komşuda belirgin koşul sonları yardımcı ipucu olarak kullanılabilir. Komşunun BPE yolu korunur.
- Diğer P578 geniş önerileri aynen taşınır. Yeni bir rakip üretilmez. Her iki kol da aynı sabit bağlamı kullanır.

## Kapsam ve yorum

1. P21 sözleşmesi, P571 kaynakları ve P577–P578 makbuzları doğrulanır. 2.497 cümlenin 23.708 kabul birimindeki 73.014 kayıtlı aday denetlenir. P578'in fiziksel aday taraması tekrarlanmaz. Öneri kimlikleri ve metne geri çözüm denetlenir.
2. İzler kapatıldıktan sonra 28.450 DEV ve P225 konumu durum, çözümleme ve token kimlikleriyle karşılaştırılır. 23 önerinin dışı tasarım gereği sabit kalır. 22.056 doğru, 27 engel ve 489 tarihsel konum (484 doğru kabul, beş BPE) korunma açısından ayrı raporlanır. Bu gruplar örtüşür.
3. P578'deki dokuz kayıp P577'nin 22.056 doğrusu içindedir. Önlenen kayıplar tabana yeniden eklenmez. Kolların kazanımları da birbirine eklenmez. Olası etiket uyuşmazlıkları puandan çıkarılmaz.
4. Geliştirmede incelenen örnekler kullanılır. Bağımsız değerlendirme, eğitim, kalibrasyon, kapalı TEST veya yayın değişikliği yoktur.

## Kayıtlar

- `status.json` koşu durumunu, `SONUC.md` özeti gösterir. `runs/<koşu>/run.log` günlük dosyasıdır.
- `inceleme_23.tsv`, `kazanim_14.tsv`, `kayip_9.tsv` ve `secenek_sorulari.tsv` eski grupları ve yeni kararları içerir. `kayiplar.tsv` iki yeni koldan en az birinde oluşan kayıpları gösterir.
- `kararlar.tsv.gz`, `degisimler.tsv` ve koruma tablolarında `baglam_effect` ana kola, `soru_effect` soru kontrolüne aittir. `genis_effect` P578 karşılaştırmasıdır.
- Kesintide aynı başlatıcı tamamlanmış izleri doğrulayarak ölçüme devam eder. Makbuzu bulunan tam koşu tekrarlanmaz. `COMPLETE` işlemin bittiğini bildirir. Kazanımlar ve koruma sonucu ayrıca raporlanır.
