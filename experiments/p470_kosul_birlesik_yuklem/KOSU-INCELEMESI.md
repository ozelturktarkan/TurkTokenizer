# P470 · Koşu incelemesi

[Sonuç](SONUC.md) · Ana grup (yerel kayıt) · Geçmiş karşılaştırmaları (yerel kayıt) · 62 dal (yerel kayıt) · [Konumlar ve P471 planı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

**44 ana konumdan 40’ında ilişki eşleşti.** Dördü ertelendi. Önerilen 40 bağda ilk dayanağın kaynak yolu da bulundu. Altı karşı örnekte öneri yok. Koşu yeniden çalıştırılmadan 1.637 kaynak, 17 paket dosyası, 10 çıktı, 38 yapay sınama kaydı ve 717 yeni birim denetlendi.

| Dal | İlişki | Erteleme | Hedef yol desteği | Tek hedef yolu |
|---|---:|---:|---:|---:|
| K09.3 koşul | 6/6 | 0 | 6/6 | 6 |
| K10.1 zorunluluk | 9/10 | 1 | — | — |
| K10.2 birleşik fiil | 22/25 | 3 | 22/25 | 1 |
| K13.5 kaçınılmazlık | 3/3 | 0 | 3/3 | 3 |

İki ödünleme örneği ve iki eski kaçınılmazlık kontrolü uydu. Yeni “bakmadan duramayan” da bağlandı. K10.1 yalnız ilişkidir. 34 fiziksel hedefin 31’inde ilişki ile birlikte yol desteği var. 33 önceden atanmış tercihin 30’u desteklendi. Yalnız 10 konumda tek yol kaldı. “Ederken” için eşleşen 18 bağın her birinde altı fiil yolu bulunuyor. Birleşik fiil grubunda tek yol kalan örnek “dikkate almak”.

## Dört erteleme

- 1.1.157/4 “yaşamak zorunda kalırlar” içinde doğrudan geniş zaman üçüncü çoğul kişiyle uyuşuyor. Sıfat-fiil üzerine yeniden kurulan fiil yolu üçüncü tekili de getirdi.
- 3.154.4/26 “fiyat istikrarını kalıcı olarak tesis ederken” içinde nesne ile yardımcı fiilin arasına niteleyici girdi.
- 3.282.27/7 “hocasına sarılıp teşekkür ederken” içinde yönelme öbeği ve zarf-fiil bir arada. Sağdaki yargı alıntının ötesinde.
- 3.319.39/1 “Seyahat ederken … alın” içinde çoğul emir dayanak olarak kabul edilmedi.

Dört hedef dışı öneri puanlanmadı. “Devam ettirebilmek” ve “ateş etmişti” kaynak fiil yoluyla karşılaştırılabilir. “Olsa dahi” ödünleme için ek denetim gerektiriyor. “Varsa” için kayıtlı yol var/ADJ + COP_COND, öneri var/VERB + TAM_COND. Bu ayrım altı karşı örneğin dışında kaldı.

## Önceki bağlar

P469’da 20 eski bağ korundu. “Belirlemek için” hatası düzeldi. “Emin olun” ve “yüklemem gerekiyor” için eylem dayanağı düzeltildi. Adres uyumu 21/22, eylemde kaynak desteği 18/22’den 21/22’ye çıktı. İki kalıp kontrolü değişmedi. “Hiçbir şey düşünmeden … dans ediyordu” açık kaldı.

P468’de 79 eşleşme korundu. “Çizerken → anlaşamadığım” ve “batarken → oralardaysanız” geri kazanıldı. Her iki bağ da kaynak dayanak yolunu içeriyor. Yeni toplam 81/152. Önceki iki grupta gerileme ve hedef dışı iz değişikliği yok.

## İlerleme

P438 ölçütüyle K09.3, K10.1 ve K10.2 kısmi kanıt aldı. K13.5 ikinci kez sayılmadı. 62 dalda 46 kısmi, 16 ilk doğrudan sınama bekliyor. Üçünde sözdizimi, beşinde anlam ve gönderge, sekizinde ikisi birlikte gerekiyor. Dört dörtlü paket kaldı. İlk sınamaların tamamlanması bütün dil sorunlarının çözüldüğü anlamına gelmez.

P471’de 27 ana TRAIN konumu, beş TRAIN karşı örneği ve P256’dan iki ayrı CALIB kontrolü var. Mevcut veriler geliştirme ve ajan taslağı kapsamındadır. P21 ve etiketler korunuyor. Eğitim, kalibrasyon, üretime aktarım ve kapalı TEST yok.
