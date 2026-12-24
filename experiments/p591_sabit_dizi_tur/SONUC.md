# P591 · Aynı token dizisinde morfolojik tür ayrımı

P590 geniş kolunda 22.226 doğru ve 183 yanlış kabul vardı. 14 konumun tamamında dizi eşleşiyordu. 12 konumda referans çözümlemesi adaylar içinde. İki A1 eksiği ayrı kontrol.

| Kol | Hedefte kaynak uyumu | 14 konumda dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Hedef dışı değişim |
|---|---:|---:|---:|---:|---:|---:|---:|
| P590 geniş | 0/12 | 14/14 | 22.226 | 183 | 0 | 0 | 0 |
| Dar | 5/12 | 14/14 | 22.231 | 178 | 5 | 0 | 0 |
| Geniş | 12/12 | 14/14 | 22.238 | 171 | 12 | 0 | 0 |

2.497 cümlede tüm token kimlikleri, sıraları, sınırlar ve yönlendirmeler P590 ile aynı. İki kolun da metne geri dönüşü doğrulandı. BPE sayısı 4.634. 85 adaydan 38 tanesi ilgili konumun dizisini üretebiliyor.

- **Dar** · Korumalar tam. Hedefte 5 kazanımın 0 tanesinde alternatif yorum işareti var. Farklı yanlışa geçiş 0, diğer değişim 0, hizasız birim değişimi 0.
- **Geniş** · Korumalar tam. Hedefte 12 kazanımın 7 tanesinde alternatif yorum işareti var. Farklı yanlışa geçiş 0, diğer değişim 0, hizasız birim değişimi 0.

## Konumlar

Tür sütunu P590'ın son türünden kaynak türüne yönü gösterir. Yıldız, başka bir dilbilgisel okumanın da mümkün olduğunu belirtir.

| Küme | Sözcük | Tür | Dar | Geniş | Bağlam kanıtı veya durum |
|---|---|---|---|---|---|
| DEV | gerektirdiği ★ | ADJ → NOUN | ertelendi | uyum | iç içe iki tamlayan ve iyelikli eylem adı |
| DEV | kaydettiği ★ | ADJ → NOUN | ertelendi | uyum | sayı, niteleme ve araç hâlinden sonra uzayan tamlayan (ek ipucu) |
| DEV | olduğu | ADJ → NOUN | uyum | uyum | iyelikli içerik adına bağlanan önerme |
| DEV | duyduğu ★ | ADJ → NOUN | ertelendi | uyum | ayrılmalı tümleç ve yönelmeli birleşik eylem zinciri |
| DEV | anlattığı ★ | ADJ → NOUN | ertelendi | uyum | iç nesne, iyelikli yer öbeği ve ayrı yüklem |
| DEV | yazdığı ★ | ADJ → NOUN | ertelendi | uyum | bağlaç sonrası iyelikli ad ve olumsuz zarf-fiil öbeği |
| DEV | duyduğu ★ | ADJ → NOUN | ertelendi | uyum | sıralı tamlayanlar ardından ikinci iyelikli yan cümle (ek ipucu) |
| P225 | yararlı | ADJ → NOUN | aday eksik | aday eksik | Kaynak türü A1 havuzunda yok |
| P225 | sonsuz | ADJ → NOUN | aday eksik | aday eksik | Kaynak türü A1 havuzunda yok |
| P225 | düzenli | ADJ → ADV | uyum | uyum | koşullu yüklemin hemen önünde eylem nitelemesi |
| P225 | yaptıracağınız | NOUN → ADJ | uyum | uyum | belirtmeli baş ve zarf-fiilden sonra ikinci çoğul yüklem |
| P225 | güvenli ★ | ADJ → ADV | ertelendi | uyum | ilgeç öbeğinden sonra birleşik eylemi niteleme |
| P225 | yapacağınız | NOUN → ADJ | uyum | uyum | tamlayan eylem adı ve niteleme sonrası tekrarlanan baş |
| P225 | aldığı | NOUN → ADJ | uyum | uyum | özel ad tamlayanı, yalın baş ve ayrı çekimli yüklem |

### İkinci bir okuma mümkün

- cinin hızlandırılması ve Kopenhag kriterlerinin [gerektirdiği] demokratik açılımların gerçekleştirilmesi arzu  — Sağdaki ad sıfat-fiilin başı da olabilir.
-  ' Defter - i Aşk ' a , yani ' Aşk Defteri ' ne [kaydettiği] dört ayrı sevgilisiyle ilgili bazı mısralarının — Sağdaki ad sıfat-fiilin başı da olabilir.
-  sizi mutlaka telefonla arayacak ve bu karardan [duyduğu] memnuniyeti dile getirip kutlayacaktır . — Sağdaki ad sıfat-fiilin başı da olabilir.
-  Andy Milligan , Beckham'ın markalaşma öyküsünü [anlattığı] kitabında harika iş yapmış . — Sağdaki ad sıfat-fiilin başı da olabilir.
- Fakat [yazdığı] mesajı farkında olmadan yanlış bir adrese gönde — Sağdaki ad sıfat-fiilin başı da olabilir.
- edarlarının , müşterilerinin ve tüketicilerinin [duyduğu] güvenin çok kötü bir şekilde etkilendiğini vurg — Sağdaki ad sıfat-fiilin başı da olabilir.
- Kapsamlı seyahat ve alışveriş sigortaları ile [güvenli] seyahat edersiniz. — Yalın ad da sıfatla nitelenebilir.

## Morfoloji ve token dizisi

Her hücrede önce tam morfolojik çözümleme, sonra sıralı token kimlikleri verilmiştir. İki ölçünün paydaları ayrı hesaplanır.

| Küme | P590 geniş | Dar | Geniş |
|---|---:|---:|---:|
| -DIK | 0/8 · 8/8 | 2/8 · 8/8 | 8/8 · 8/8 |
| -AcAk | 0/2 · 2/2 | 2/2 · 2/2 | 2/2 · 2/2 |
| -lI | 0/2 · 2/2 | 1/2 · 2/2 | 2/2 · 2/2 |
| Adayı olan hedefler | 0/12 · 12/12 | 5/12 · 12/12 | 12/12 · 12/12 |
| A1 kontrolleri | 0/2 · 2/2 | 0/2 · 2/2 | 0/2 · 2/2 |
| İncelenen konumlar | 0/14 · 14/14 | 5/14 · 14/14 | 12/14 · 14/14 |
| Tüm DEV | 19.605/19.706 · 19.035/19.078 | 19.606/19.706 · 19.035/19.078 | 19.612/19.706 · 19.035/19.078 |
| Tüm P225 | 2.621/2.703 · 2.628/2.703 | 2.625/2.703 · 2.628/2.703 | 2.626/2.703 · 2.628/2.703 |
| Toplam | 22.226/22.409 · 21.663/21.781 | 22.231/22.409 · 21.663/21.781 | 22.238/22.409 · 21.663/21.781 |

DEV için referans adayının tekil P578 yolu, P225 için kayıtlı `full_ids` kullanılır. Eksik veya belirsiz dizi referansı token oranının dışında tutulur. Kaynak türüyle uyuşmak, dilbilgisel yorumun tek başına doğrulandığı anlamına gelmez.

## Değişmeden kalanlar

| Kontrol | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.226/22.226 | 22.226/22.226 |
| P590 kazanımı | 2/2 | 2/2 |
| P589 kazanımı | 19/19 | 19/19 |
| P587 kazanımı | 41/41 | 41/41 |
| P588 düzeltmesi | 1/1 | 1/1 |
| Yanlış engelleme | 27/27 | 27/27 |
| Tarihsel eşleşme | 489/489 | 489/489 |
| Yararlı ve sonsuz | 2/2 | 2/2 |
| A1 eksiği | 98/98 | 98/98 |
| Önceki fiil ertelemesi | 11/11 | 11/11 |
| Diğer uyuşmazlık | 49/49 | 49/49 |
| Çoklu yol | 9/9 | 9/9 |
| İkileme | 4/4 | 4/4 |

Kümeler örtüşür. İki P590 kazanımı 22.226 doğrunun, iki A1 kontrolü 98 eksiğin içindedir. 489 tarihsel eşleşme 484 doğru ve beş BPE kararını kapsar.

Bu çalışma DEV ve P225 üzerinde geliştirme denetimidir. Geniş kolun ek işaretleri inceleme amaçlıdır. Kaynak etiketleri, P21, modeller ve yayın değişmedi. Kapalı TEST kullanılmadı.

Koşu klasöründe `inceleme_14.tsv`, `adaylar_85.tsv`, `yorum_inceleme.tsv`, `degisimler.tsv`, `kayiplar.tsv` ve `olcumler.tsv` ayrıntıları içerir.
