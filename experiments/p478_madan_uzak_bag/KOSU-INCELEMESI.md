# P478 · “Düşünmeden” ve uzak yüklem

**22 ana bağın 22’si eşleşti.** Önceki 21 karar, iki K13.5 kontrolü ve ana cümlelerde hedef dışındaki kararlar korundu. Ek 13 biçimde yeni uzak bağ önerisi çıkmadı. Bu 13 örnekte yalnız yeni kural izlendi, doğruluk puanı hesaplanmadı.

| Aşama | Bağ | Erteleme | Bağ ve ajan tercihi | Bağ ve kaynak yolu | Tek desteklenen yol |
|---|---:|---:|---:|---:|---:|
| P470 | 21 | 1 | 21 | 5 | 15 |
| Uzak tarama | 21 | 1 | 21 | 5 | 15 |
| İç öbeklerle | 22 | 0 | 22 | 5 | 16 |

## Bağ nasıl bulundu?

“Hiçbir şey düşünmeden … kadın yüreği için … bir çeşit mutluluk bulutu içindeymiş gibi dans ediyordu.” 1.13.118/13’teki “düşünmeden” ile 1.13.118/48’deki “ediyordu” arasında altı virgül var. Arama mesafesini büyütmek tek başına yeterli olmadı. “İçin” sözcüğünün emir okuması ad sonrası ilgeç bağlamında elendi. “İçindeymiş” benzetme öbeğinde kaldı. Böylece “dans” adının ardından gelen “ediyordu” 35 birim ileride hem dayanak hem olay olarak bulundu.

## Kaynak ve ajan yorumu

“Düşünmeden” için P21 iki yolu da üretiyor. Kaynakta eylem adı ve ayrılma hâli (VN_MA + CASE_ABL), ajan taslağında zarf-fiil (CONV_MADAN) var. Koşunun “kaynak yolu yok” ifadesi kaynak yolunun kararla birlikte desteklenmediğini bildiriyor. Kaynak yolu adaylar arasında mevcut.

**22 konumda kaynak yollarının tamamı adaylarda bulunuyor.** Beşinde karar kaynak yolunu destekliyor. K13.1’de yedi örnekte kaynak zarf-fiil, ajan tercihi eylem adı ve ayrılma hâli. K13.3’te sekiz, K13.4’te iki örnekte yön ters. Toplam 17 ayrımın hangilerinde etiket değişmesi gerektiği bu koşuyla belirlenemez. Kaynaklar korunmuştur. 22 yol karşılaştırması (yerel kayıt)

## Dokuz pakette kalanlar

P477 envanterinde (yerel kayıt) aynı 22 soru güncellendi, diğer 367 satır korundu. **389 soruda 383 uyum, üç uyuşmazlık ve üç erteleme** var. 365 adres ve 360 metin konumu değişmedi.

| Altı açık sorudaki engel | Sayı | Örnekler |
|---|---:|---|
| Boş dayanak adayları | 2 | K18.3’te “anii”, K16.3’te “Euro’nun” |
| Eksik ettirgen yol | 1 | “arttırdım” için art + VOICE_CAUS |
| Eksik dönüşlü yol | 3 | “hazırlanıyorum”, “hazırlanıyoruz”, “hazırlanmıştım” için hazırla + VOICE_REFL |

Bu altı kayıt açık tutuldu. Seçiciye aday eksikliği hatası yazılmadı. Eşleşen 383 soruda 304 tek yol, 53 çoklu yol, dokuz desteksiz hedef ve yalnız ilişki ölçen 17 soru bulunuyor. Çoklu yollar 50 ayrı adreste. Üç yazım, 52 eski aday eksiği, 63 kontrol ve 95 etkin ek öneri ana puanın dışında.

Aynı sözcüğe iki ayrı soru sorulan 24 adres var. 21 “ederken” için zaman bağı ve birleşik eylem, üç gelecek zaman biçimi için içerik ilişkisi ve edilgenlik sınandı. P479’da iki görevin aynı fiziksel yolda birleşip birleşemediği ayrı ölçülecek. Tek sorulu diğer 29 çoklu adres karşılaştırma grubudur.

P478 koşusu `20261220T175239102083Z` için 37 yapay sınama, 653 iz ve 11 çıktı doğrulandı. Önceden incelenmiş TRAIN örnekleri ve ajan taslakları kullanıldı. Birikimli sayı tek bir modelin bağımsız başarısı değildir. Yeniden koşu, eğitim, kalibrasyon, kapalı TEST ve üretime aktarım yok.

[Sonuç](SONUC.md) · Aday denetimi (yerel kayıt) · 389 soru (yerel kayıt) · 6 açık (yerel kayıt) · 62 dal (yerel kayıt) · Paketler (yerel kayıt) · Ek öneriler (yerel kayıt) · [Özet](kosu_incelemesi.json) · [Koşu makbuzu](runs/20261220T175239102083Z/receipt.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)
