# P588 · 109 “ile” konumunda ilgeç ve bağlaç

P587 ek ipucu kolunda 22.204 doğru kabul, 205 yanlış kabul ve 4.634 BPE dönüşü vardı. 109 konumda 104 doğru, iki yanlış ve üç BPE dönüşüyle başlandı.

| Kol | Eski kayıp geri alındı mı? | Kazanım | Kayıp | Doğru kabul | Yanlış kabul | BPE | Hedef ve korumalar |
|---|---|---:|---:|---:|---:|---:|---|
| Özel ad | Evet | 1 | 0 | 22.205 | 204 | 4.634 | Sağlandı |
| Özel ad ve öbek uyumu | Evet | 1 | 0 | 22.205 | 204 | 4.634 | Sağlandı |

## İki uyuşmazlık ve karşıt örnek

### Özel ad

109 konumda 105 doğru, 1 yanlış ve 3 BPE dönüşü var.

- **Eski kayıp** · “Bu sırada Çiller [ile] Kutan arasında da temas sağlandı .” · kaynakla eşleşti (kazanım). Gerekçe olarak “özel ad olabilecek çoğul ipucu güvenilmez” kaydedildi.
- **Karşıt aralık** · “Şaban'ın 27.gecesi,akşam [ile] yatsı arasında iki rekat teşekkür namazı kılını” · kaynakla eşleşti (aynı). Gerekçe olarak “aralıkta bağlaç korundu” kaydedildi.
- **Diğer uyuşmazlık** · “2'LİKLERE DÖNÜŞ VİZESİ Bumin , 4045 sayılı yasa [ile] getirilen ve 1402'liklerin giriş sınavını kazan” · kaynakla uyuşmadı (aynı). Gerekçe olarak “edilgen sıfat-fiil önünde ilgeç korunur” kaydedildi.

### Özel ad ve öbek uyumu

109 konumda 105 doğru, 1 yanlış ve 3 BPE dönüşü var.

- **Eski kayıp** · “Bu sırada Çiller [ile] Kutan arasında da temas sağlandı .” · kaynakla eşleşti (kazanım). Gerekçe olarak “özel ad olabilecek çoğul ipucu güvenilmez” kaydedildi.
- **Karşıt aralık** · “Şaban'ın 27.gecesi,akşam [ile] yatsı arasında iki rekat teşekkür namazı kılını” · kaynakla eşleşti (aynı). Gerekçe olarak “aralıkta bağlaç korundu” kaydedildi.
- **Diğer uyuşmazlık** · “2'LİKLERE DÖNÜŞ VİZESİ Bumin , 4045 sayılı yasa [ile] getirilen ve 1402'liklerin giriş sınavını kazan” · kaynakla uyuşmadı (aynı). Gerekçe olarak “edilgen sıfat-fiil önünde ilgeç korunur” kaydedildi.

## Değişmeyen durum, seçim ve token kimlikleri

| Koruma | Başlangıç | Özel ad | Özel ad ve öbek uyumu |
|---|---:|---:|---:|
| P587 doğru kabulleri | 22.204 | 22.204 | 22.204 |
| P587 kazanımları | 41 | 41 | 41 |
| Yanlış engelleme | 27 | 27 | 27 |
| Tarihsel eşleşme | 489 | 489 | 489 |
| İki yeni ile kazanımı | 2 | 2 | 2 |
| Doğru ile | 104 | 104 | 104 |
| İle BPE dönüşü | 3 | 3 | 3 |
| Ne alaka | 1 | 1 | 1 |
| A1 adayı eksik | 98 | 98 | 98 |

Listeler kesişir. Tarihsel 489 eşleşme 484 doğru ve beş BPE dönüşünü içerir.

## Bağlamlar

| Bağlam | Kol | Sayı | Kazanım | Kayıp | Değişmedi |
|---|---|---:|---:|---:|---:|
| BPE | Özel ad | 3 | 0 | 0 | 3 |
| BPE | Özel ad ve öbek uyumu | 3 | 0 | 0 | 3 |
| aralık | Özel ad | 3 | 1 | 0 | 2 |
| aralık | Özel ad ve öbek uyumu | 3 | 1 | 0 | 2 |
| diğer | Özel ad | 60 | 0 | 0 | 60 |
| diğer | Özel ad ve öbek uyumu | 60 | 0 | 0 | 60 |
| edilgen sıfat-fiil | Özel ad | 3 | 0 | 0 | 3 |
| edilgen sıfat-fiil | Özel ad ve öbek uyumu | 3 | 0 | 0 | 3 |
| iki ad | Özel ad | 40 | 0 | 0 | 40 |
| iki ad | Özel ad ve öbek uyumu | 40 | 0 | 0 | 40 |

## Tam karşılaştırma

| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Hizasız değişim |
|---|---:|---:|---:|---:|---:|---:|
| Özel ad | 1 / 0 | 0 / 0 | 0 | 0 | 0 | 0 |
| Özel ad ve öbek uyumu | 1 / 0 | 0 / 0 | 0 | 0 | 0 | 0 |

28.450 konum karşılaştırıldı. 23.708 kabul biriminin 23.706 tanesi tam hizalı. İki ayrı birim hizasiz_2.tsv dosyasında.

Kaynakla uyuşmazlıklar korunarak sayıldı. 98 A1 eksiği ayrı izlenir. DEV ve P225 geliştirmede kullanıldı. Bağımsız ölçüm, eğitim, kalibrasyon ve yayın değişikliği yapılmadı.
