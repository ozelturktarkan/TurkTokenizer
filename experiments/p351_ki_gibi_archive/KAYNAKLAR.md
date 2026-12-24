# P351 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · Dağılım (yerel kayıt) · [SHA-256 makbuzu](receipt.json)

## Kaynak zinciri

P350 D669 (yerel kayıt) iki hedef ve 40 sözcük konumu içeriyor. P315 (yerel kayıt) araç adını, P321 (yerel kayıt) “gider”i ilk kez bu iki soruyla birlikte kaydetmişti. Önceki kayıtlar (yerel kayıt) hedefler, iki yalın bulunma örneği, “görmeye gider” karşılaştırması ve P350’nin iki nesne başına ilişkin kayıtlarını içeriyor.

| Adres | P15 TRAIN satırı | P8 kaynak satırı | P21 eğitim önbelleği |
|---|---:|---:|---|
| 2.1.5662/13 | 12856 | 198396 | Kaynak yolu yok |
| 1.13.466/11 | 5532 | 80199 | Kaynak yolu var |

Her iki hedef için aynı belgedeki önceki ve sonraki üçer cümleyi de aldım. Karşılaştırmalar ve sonraki iki cümleyle 60 cümle adresi, 59 farklı metin ve 25 belge (yerel kayıt) var. 1.033 konumun (yerel kayıt) P8 izleri (yerel kayıt) yazım, özgün etiket alanı ve aday kümesiyle doğrulandı. Özet alıntılarda noktalama aralıklarını okuma kolaylığı için düzenledim. Arşivde P15 sözcükleri tek boşlukla birleştirildi. Dosya satırları birden, cümledeki sözcük ve karakter konumları sıfırdan başlar. Aralıkların son sınırı hariçtir.

## Karşılaştırma ölçütleri

Tarama (yerel kayıt) yalnızca P15 repaired-train üzerindeki 27.512 cümle ve 364.498 konumu kapsıyor. Aynı cümle içindeki komşular kullanıldı.

- Kaynak etiketleri sırayla Adj+Rel, Ins ve PresPart ile biten dört üçlü bulundu. Dördü de 2.1 belgesinde. Etiketler bağımlılık ağacı vermiyor. Doğrudan niteleme bağı ve “sağlanan”ın kapsamı ajan taslağında (yerel kayıt) ayrı tutuldu.
- Öncesinde sözcük bulunan 1.065 küçük harfli “gibi” konumunda bir önceki sözcüğe bakıldı. Aynı çözüm başlangıcına +Aor+A3sg veya ^DB+Adj+AorPart eklenen iki kaynak adayını birlikte taşıyan 41 adres bulundu. Doğrudan bu iki etiketle biten kaynak seçimleri de denetlendi. İki adayın birden bulunmadığı ek bir eşleşme çıkmadı.
- 41 adres 22 belgede 40 farklı cümle metni veriyor. 3.304.25/1 ve 3.304.145/1 aynı cümle metnini taşıyor. Geniş zaman sayımındaki 28 adresin biri hedef. Hedef dışındaki 27 adres 26 farklı metin içeriyor. “Çalışır” tek sıfat-fiil etiketi. [Desen kayıtları](DESENLER.md) karşılaştırmada tutuldu.
- [Karşılaştırma dosyasının](karsilastirma.json) 46 satırı dört -ki dizisi, 41 “gibi” öncesi sözcük ve 3.165.22/6 “görmeye gider” adresinden oluşuyor. İki ana konum bu toplamın içinde. Yalnızca iki ana konum için kapsam kararı verildi.

## Adaylar ve arşiv

66 adres (yerel kayıt) için 56 farklı yazım (yerel kayıt) P11 eğitim önbelleği ve P21 fark dosyasından alındı. Önceki aday kaydı (yerel kayıt) fark dosyasındaki bir yazımın eski karşılığını içeriyor. 56 adreste üstveri, dört adreste eksik yol kaydı, altı yardımcı adreste ise tam sıklık dosyasındaki tek anahtar kullanıldı. 301 yol (yerel kayıt) S06E sözlüğü ve P9, P10, P11, P21 uzantılarındaki 345.127 kimlikle karşılaştırıldı. Hedeflerin aday durumları (yerel kayıt) ayrıca kayıtlı. 66 adres P23 kaynak incelemesindeki 248 adresle kesişmiyor.

P350’nin 43.477 arama kaydından 205’i bu aşamada yeniden kullanıldı. 828 yeni bağlam adresiyle [Desen kayıtları](DESENLER.md) var. Tüm kartların üyelikleri, 817 hızlı filtre ve yeni on kartta yer alan 1.033 adresin vurguları doğrulandı.

P352’ye ayrılan iki kayıt (yerel kayıt) P341 (yerel kayıt) incelemesini taşıyor. Bu kayıtların eski kararları değiştirilmedi. Yeni eğitim, model çalıştırma ve bağımsız insan değerlendirmesi yapılmadı.
