# P580 · Zayıf kanıt ve ek bağlam

P578'de tek başına öne çıkıp düşük puan alan 1051 kaynak konumu P579 ana seçimleriyle karşılaştırıldı. Sekiz hedefin farklı, iki hedefin ortak kimlik dizisi var.

| Kol | Hedef / 8 | Tüm kazanımlar | Kayıp | Farklı yanlış | Diğer değişim | Doğru | Yanlış | BPE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P579 | — | — | — | — | — | 22.070 | 339 | 4.634 |
| Dar | 8 | 8 | 2 | 0 | 0 | 22076 | 333 | 4634 |
| Geniş | 8 | 8 | 3 | 0 | 0 | 22075 | 334 | 4634 |

## Sekiz farklı kimlikli hedef

| Bağlam | Kaynak farkı | Dar | Geniş | Dayanak |
|---|---|---|---|---|
| Etraf karanlık olunca ise ay [az] enerji verdiğinden daha net gözükür. | kök türü | kazanım | kazanım | iki ad arasında niteleme ve ayrılma hâlli yan cümle |
| En [az] yağış kış devresinde düşer. | kök türü | kazanım | kazanım | üstünlük, yer veya zaman öbeği ve son yüklem |
| Ancak öğrencilik dönemine [denk] geldiği için insanlar ayda birden çok kitap oku | kök türü | kazanım | kazanım | yönelme, yardımcı fiilin kişi ekli sıfat-fiili ve ilgeç |
| Tüm forumlar '' (Donanım / Hardware) '' [Teknik] Yardım '' PC açılıyor 2 sn. sonra kendiliğinden | kök türü | kazanım | kazanım | tırnak içinde iki büyük harfli sözcük ve yalın ad başı |
| Ya da yan veya [eğri] durabilir. | kök türü | kazanım | kazanım | bağlaçla sıralı niteleyiciler ve sonda yeterlik yüklemi |
| ıyı ve iletişimi bozacak konsantrasyon problemi [oluşturur] hale gelmişse mutlaka tedavi edilmesi öneriliyo | son tür | kazanım | kazanım | eylem öncesinde yönelme hâlli baş ve durum değişimi |
| [Merkezi] sınavlar o anki performansı sorulan sorular doğ | kök | kazanım | kazanım | cümle başında çoğul ad ve ayrı ilgi sıfatı öbeği |
| ıyasla Silkroad Online'ı farklı kılan özellik ``[üçgen] karşıtlık sistemi'' olarak adlandırılan yapı. | kök türü | kazanım | kazanım | tırnak içindeki türemiş ad ve iyelikli baş olasılığı |

## Aynı kimlikli iki okuma

Destek sütunu yalnız bağlam ipucunu gösterir. Çözümleme ve token dizisi değiştirilmedi. Bu iki konum kazanıma eklenmedi.

| Sözcük | Taban → kaynak | Ortak dizi | Destek | Dayanak |
|---|---|---|---|---|
| yaptıracağınız | NOUN → ADJ | [70014,223030,223219,224099] | Dar, Geniş | kişi ekli gelecek sıfat-fiili, çekimli ad başı ve zarf-fiil |
| yapacağınız | NOUN → ADJ | [70014,223219,224099] | Dar, Geniş | kişi ekli gelecek sıfat-fiili ve ilgi ekli adın ardından derece öbeği |

## Koruma

| Kol | 22.070 doğru | 27 engel | 489 tarihsel | Önceki 49 | 224 karşılaştırma | 2 ortak | Hedef dışı değişim | Denetim |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Dar | 22068 | 27 | 489 | 49 | 224 | 2 | 2 | incele |
| Geniş | 22067 | 27 | 489 | 49 | 224 | 2 | 3 | incele |

Dar kolda DEV'de 0 kazanım ve 2 kayıp, P225'te 8 kazanım ve 0 kayıp var. Bire bir hizalanmayan 0 motor kararı değişti.

Geniş kolda DEV'de 0 kazanım ve 3 kayıp, P225'te 8 kazanım ve 0 kayıp var. Bire bir hizalanmayan 0 motor kararı değişti.

489 tarihsel konum 484 doğru kabul ve beş BPE içerir. Gruplar örtüşür. İki kolun sonuçları toplanmaz. Tüm değişimler degisimler.tsv dosyasındadır.

28.450 DEV ve P225 kaydı üzerinde geliştirme denetimi yapıldı. On hedefin tamamı P225 içindedir. Kural tasarımında bu örnekler görüldü. Bağımsız test, eğitim, etiket değişikliği ve yayıma aktarım yoktur.
