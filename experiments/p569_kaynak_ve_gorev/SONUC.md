# P569 · Kaynak etiketleri ve öbeklerin dilbilgisel görevi

**22.021/22.021 doğru kabul ve 27/27 engelleme aynı kimliklerle korundu.** P568’deki 28.450 konum yeniden karşılaştırıldı.
Bağlam kanıtı bulunan öbekler “yer alan” için 5/5, “sık sık” için 5/5. Öbeklerin toplamı 10, sözcük konumlarının toplamı 15.
Kaynakta ad olarak işaretlenip sıfat-fiil açısından incelenecek 2 konum var.

## Kaynakla uyum

| Öbek | Küme | Konum | Doğru kabul | Yanlış kabul | BPE | İki aday doğrulandı |
|---|---|---:|---:|---:|---:|---:|
| yer alan | DEV | 2 | 2 | 0 | 0 | 2 |
| yer alan | P225 | 3 | 0 | 0 | 3 | 3 |
| yer alan | Toplam | 5 | 2 | 0 | 3 | 5 |
| sık sık | DEV | 8 | 8 | 0 | 0 | 8 |
| sık sık | P225 | 2 | 0 | 2 | 0 | 2 |
| sık sık | Toplam | 10 | 8 | 2 | 0 | 10 |

## İki adayın ayrı karşılaştırması

Kaynak sütunu, aday anahtarının ve kaynakta varsa fiziksel kimliklerin uyuştuğu konumları gösterir. Çıktı sütunu, kayıtlı çıktının o adayı gerçekten kullandığı konumları sayar. BPE iki adaya da yazılmaz.

| Öbek | Küme | 1. okuma | Kaynak | Çıktı | 2. okuma | Kaynak | Çıktı |
|---|---|---|---:|---:|---|---:|---:|
| yer alan | DEV | alan · ad | 2 | 2 | al + an · sıfat-fiil | 0 | 0 |
| yer alan | P225 | alan · ad | 0 | 0 | al + an · sıfat-fiil | 3 | 0 |
| yer alan | Toplam | alan · ad | 2 | 2 | al + an · sıfat-fiil | 3 | 0 |
| sık sık | DEV | sık · sıfat | 8 | 8 | sık · zarf | 0 | 0 |
| sık sık | P225 | sık · sıfat | 0 | 2 | sık · zarf | 2 | 0 |
| sık sık | Toplam | sık · sıfat | 8 | 10 | sık · zarf | 2 | 0 |

## Bağlam kanıtı

“Yer alan” için önceki bulunma hâli ve sağdaki ad başı birlikte aranır. “Sık sık” için ikilemenin hangi eyleme sıklık anlamı kattığı araştırılır. Her ikileme iki sözcükten oluşur ve bir kez sayılır.

| Öbek | Kayıt | Kaynak yolu | Sol kanıt | Bağlandığı sözcük | Bağ | Öbek görevi |
|---|---|---|---|---|---|---|
| yer alan | DEV/3.13.7/37-45 | alan + NOUN → NOUN | sırasında | İsveç'e | ad başı | adı niteleyen sıfat-fiil öbeği |
| sık sık | DEV/3.246.6/58-65 | sık + ADJ → ADJ | — | vurguladıkları | sıfat-fiil | sıklık bildiren zarf öbeği |
| yer alan | DEV/3.270.28/12-20 (ek kontrol) | alan + NOUN → NOUN | Kitabınızda | sayfa | ortak baş | adı niteleyen sıfat-fiil öbeği |
| sık sık | DEV/3.59.18/6-13 | sık + ADJ → ADJ | — | kullanırım | çekimli fiil | sıklık bildiren zarf öbeği |
| sık sık | DEV/3.7.27/11-18 | sık + ADJ → ADJ | — | söylüyormuş | çekimli fiil | sıklık bildiren zarf öbeği |
| sık sık | DEV/3.86.38/58-65 | sık + ADJ → ADJ | — | tekrarladıkları | sıfat-fiil | sıklık bildiren zarf öbeği |
| yer alan | P225/tr-forum:00002048:S031/21-29 | al + VERB + PART_AN → ADJ | kampüsünde | yurttan | ad başı | adı niteleyen sıfat-fiil öbeği |
| yer alan | P225/tr-guide:00000332:S010/34-42 | al + VERB + PART_AN → ADJ | bilgisayarınızda | fotoğraf ve videolarınızı | ortak baş | adı niteleyen sıfat-fiil öbeği |
| yer alan | P225/tr-guide:00000614:S011/31-39 | al + VERB + PART_AN → ADJ | tarafında | organdır | ortak baş | adı niteleyen sıfat-fiil öbeği |
| sık sık | P225/tr-guide:00000689:S017/0-7 | sık + ADV → ADV | — | geçiren | sıfat-fiil | sıklık bildiren zarf öbeği |

Öbek görevi bağlama dayalı bir inceleme önerisidir. Bir öbeğin zarf işlevi, her parçasının sözlük türünün zarf olmasını zorunlu kılmaz. Ad ve sıfat-fiil arasındaki fark gözden geçirme gerekçesidir. Etiketler düzeltilmedi. Adayları karşılaştırmak yeni doğru kabul üretmez.

### Ad okuması yeniden incelenebilecek konumlar

- DEV/3.13.7/41:45
- DEV/3.270.28/16:20

## Tam veri ve korumalar

- 22.021 doğru, 388 yanlış, 1.297 belirsiz kabul, 4.634 BPE ve 110 bölünmüş konum.
- P185’e göre 17 eski ve 10 yeni yanlış engelleme. 46/46 kazanım ve 42/42 geri alınan doğru korundu.
- 489/489 tarihsel öneri doğrulandı. 484 doğru kabul ve 5 ek BPE kararı var. 515 panel çıktısı P568 ile aynı.

DEV ve P225 geliştirme verisidir. Bu değerlendirme bağımsız insan incelemesi değildir. Eğitim, yeniden kalibrasyon, kapalı TEST erişimi ve üretim değişikliği yapılmadı.

## Dosyalar

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261223T234156162729Z/sonuclar.json)
- inceleme_15.tsv (yerel kayıt)
- yer_alan_5.tsv (yerel kayıt)
- sik_sik_10.tsv (yerel kayıt)
- obekler_10.tsv (yerel kayıt)
- okuma_karsilastirma.tsv (yerel kayıt)
- kaynak_olcumleri.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- koruma_22021.tsv.gz (yerel kayıt)
- engellenen_27.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- geri_alinan_42.tsv (yerel kayıt)
- [receipt.json](runs/20261223T234156162729Z/receipt.json)
- run.log (yerel kayıt)
