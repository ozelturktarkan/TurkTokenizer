# P288 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P287](../p287_cekilis_archive/SONUC.md)

Sekiz tamamlanmış koşunun durum, hazırlık ve çıktı dosyaları makbuzlarıyla denetlendi. P244’ten yalnız “Kumaratunga,göreve gelir gelmez” konumu alındı. P250 ve P251’den ortak iki panel ve bu tek ek adres karşılaştırıldı.

| Aşama | Belgeler | Özet |
|---|---|---|
| P239 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · Eğitim kopyası (yerel kayıt) | [Özet](../p239_aorist_labels/runs/20261211T202735698826Z/result.json) · [Makbuz](../p239_aorist_labels/runs/20261211T202735698826Z/receipt.json) |
| P240 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · Eğitim kopyası (yerel kayıt) · Tanıklar (yerel kayıt) | [Özet](../p240_aorist_witnesses/runs/20261211T225612632209Z/result.json) · [Makbuz](../p240_aorist_witnesses/runs/20261211T225612632209Z/receipt.json) |
| P241 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · Kalibrasyon (yerel kayıt) | [Özet](../p241_right_aorist/runs/20261212T001544889920Z/result.json) · [Makbuz](../p241_right_aorist/runs/20261212T001544889920Z/receipt.json) |
| P242 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) | [Özet](../p242_dative_aorist/runs/20261212T021428755106Z/result.json) · [Makbuz](../p242_dative_aorist/runs/20261212T021428755106Z/receipt.json) |
| P243 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · Tanıklar (yerel kayıt) | [Özet](../p243_dative_witnesses/runs/20261212T102522287264Z/result.json) · [Makbuz](../p243_dative_witnesses/runs/20261212T102522287264Z/receipt.json) |
| P244 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) | [Özet](../p244_comma_boundary/runs/20261212T104741643777Z/result.json) · [Makbuz](../p244_comma_boundary/runs/20261212T104741643777Z/receipt.json) |
| P250 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) | [Özet](../p250_regression/runs/20261215T024930610319Z/result.json) · [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) | [Özet](../p251_scoped_pairs/runs/20261215T034803953856Z/result.json) · [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |

## Konumlar

| Döküm | Kayıt | İçerik |
|---|---:|---|
| Çiftler (yerel kayıt) | 44 | P238’deki P185 karşılaştırması, P240 ve P241. P239 ölçümü altı adreste. |
| Yönelme (yerel kayıt) | 18 | Dört hedef, altı gelir adı, altı tarz ve iki açık bağsız örnek. |
| Tanıklar (yerel kayıt) | 14 | Dokuz ana eğitim konumu ile beş BOUN veya IMST incelemesi. İki kayıt dış taramada da var. |
| Ek dış tarama (yerel kayıt) | 35 | 37 tarama kaydından iki mevcut tanık çıkarıldı. |
| Ek bağlam (yerel kayıt) | 2 | 27 virgül kaydının 25’i çiftlerde ve yönelme dizininde. |
| Vikipedi (yerel kayıt) | 18 | Üç eğitim tanığı ve bir virgül örneği bu grupta. |

Adresler ilk sözcüğü gösteriyor. Ana kaynakta cümle ve sıfırdan başlayan sözcük sırası, dış kaynaklarda varsa önceki IMST adresi veya @ işaretinden sonra karakter başlangıcı var. Kesit taramasında ~ işaretinden sonra ilk biçim geliyor. Aynı cümlede iki ayrı çift olabiliyor. Kesitteki başlangıç tam cümlenin başlangıcı sayılmadı. P241 panelindeki aynı metnin iki kaynak adresi korundu. Kartlar örtüşür.

P239’un beş düzeltmesi ile P240’ın üç ek düzeltmesi P21 aday üstverisinde (yerel kayıt) örnek sırası, cümle, sözcük, eski etiket ve yeni yol üzerinden denetlendi. P240’ın eklediği iki dış tanık ayrıca sayıldı. P7’deki iki IMST konumu D32 ile bağlandı. P239 ve P240 puan ayrıştırmasında 10⁻¹⁴ altında kalan ondalık farklara izin verildi. Ana tablolarda koşu kayıtları kullanıldı.

P241’in [yol eşlemesi](../p241_right_aorist/model.py) ve P242’nin [komşu kuralı](../p242_dative_aorist/model.py) arşivlenmiş yollar üzerinden karşılaştırıldı. P251 [yönlendirmesi](../p251_scoped_pairs/model.py) için seçilen anahtar, rota ve çıkan ID’ler P250 ve P251’deki kayıtlı konumlara bağlandı. P241 çiftin iki sözcüğünü, P243 odak sözcüğü, ek P244 kaydı ayrıca tam cümleyi denetliyor. Model çağrısı yapılmadı.

P242’nin ParlaMint dizininde 62 konum, raporlanan 61 farklı metin ve önceki kesit taramasıyla yedi ortak cümle kimliği var. Yalnız kaynak adresi veren satırlar arşive ek karar gibi alınmadı. Bağlam yorumları ajan taslağıdır.

## Önceki yerel incelemeler

- p238-bes-isim-secimi-cikar-karsilastirmasi (yerel kayıt)
- p238-genis-zaman-ikilemeleri-a2 (yerel kayıt)
- p239-yer-doner-belge-taniklari (yerel kayıt)
- p240-iki-a2-puan-farkinin-kaynaklari (yerel kayıt)
- p240-ikileme-a2-baglam-kaniti (yerel kayıt)
- p241-gelir-yonelme-bagi (yerel kayıt)
- p241-sag-fiil-train-taniklari (yerel kayıt)
- p241-uc-gelir-a2-puan-farki (yerel kayıt)
- p241-virgullu-zaman-ve-ister-kontrolu (yerel kayıt)
- p242-gelir-gelmez-dis-train-taniklari (yerel kayıt)
