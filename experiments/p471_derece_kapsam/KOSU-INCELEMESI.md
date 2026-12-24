# P471 · Koşu incelemesi

[Sonuç](SONUC.md) · Ana grup (yerel kayıt) · Yedi kontrol (yerel kayıt) · P470 karşılaştırması (yerel kayıt) · 62 dal (yerel kayıt) · [Konumlar ve P472 planı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

**27 ana TRAIN konumunda 26 ilişki eşleşti.** 23 konumda ilişkiyle birlikte bütün dayanakların kaynak yolları da desteklendi. Fiziksel hedef yolu aranan 19 konumun tamamında tek yol kaldı ve tercih uydu. Diğer sekiz konum yalnız ilişki bildirir.

| Dal | Tam ilişki | İlişki ve dayanak yolları | Tek hedef yolu |
|---|---:|---:|---:|
| K01.2 derece | 12/12 | 12 | 12 |
| K01.3 karşılaştırma | 3/3 | 2 | — |
| K15.4 ölçü | 7/7 | 6 | 7 |
| K18.3 iki ayrı derece | 4/5 | 3 | — |

## Dört konumu ayrı okumak gerekiyor

- 1.1.431/3 “çok düşüncesiz ve çok anii” içinde ilk sıfat bulundu. “anii” için tamamlanmış P21 araması boş. İkinci baş desteklenemediği için K18.3 yerine K01.2 önerildi. İlişki uyuşmazlığı sayımda kaldı. İkinci sözcükte seçici hatası sayılmadı.
- 3.353.12/1 “Kayıtlıdan çok kayıtdışı” içinde iki adres bulundu. Kaynakta “kayıtdışı” sıfat, P21’de yalnız iyelikli ad yolu var. Bağ uyumu kaynak çözümlemesini doğrulamıyor.
- 1.15.313/7 “mümkün olduğunca anlaşılır” içinde ölçü başı sıfat olarak alındı. Kaynakta çekimli geniş zaman var. Kaynak adayı mevcut.
- 1.8.13/4 “çok yakından ve çok erken” içinde iki derece ayrıldı. “Yakından” için kaynakta ad tabanlı ayrılma var. Kaynak adayı mevcut, kuralın desteklediği okuma farklı.

“Hiç hareketsiz ve öyle korkutucu biçimde” içinde iki derece öbeği ayrıldı. K15.4 kanıtı ölçü bildiren “olabildiğince” ve “mümkün olduğunca” örnekleriyle sınırlı. Beş TRAIN karşı örneğinde öneri çıkmadı. Daha önce incelenen “çekmekten çok dürbünle” ve “çok taciz ediyorlar” iki ayrı CALIB kontrolü olarak uydu. Hedef dışındaki beş öneri puana alınmadı.

## P470’te ne değişti?

Eski 40 ilişki korundu. “Yaşamak zorunda kalırlar”, “tesis ederken”, “teşekkür ederken” ve “Seyahat ederken” de eşleşti. Toplam 44/44 bağ, altı değişmeyen kontrol. 33 kayıtlı hedef tercihinin tamamı desteklendi. Fiziksel yolu ölçülen 34 konumun 13’ünde tek yol kaldı. Çoklu adaylar hâlâ açık.

Dört ek öneriden “olsa dahi” ödünlemeye geçti, “varsa” için varlık bildiren ek-fiil rakibi nedeniyle fiil önerisi ertelendi. “Devam ettirebilmek” ve “ateş etmişti” değişmedi.

## İlerleme

P438 ölçütleriyle 62 dalın 50’si kısmi kanıt aldı. 12 dal ilk doğrudan sınamasını bekliyor. İkisinde sözdizimi, dördünde anlam ve gönderge, altısında ikisi birlikte gerekiyor. Üç dörtlü paket kaldı. Kısmi dallardaki açık sorunlar ayrıca izlenecek.

P472 için 34 ana TRAIN konumu, dokuz K16.2 kontrolü ve altı karşı örnek ayrıldı. “anii” yazımını değiştirmeden eksik ikinci başın fark edilip edilmediği de ayrı denetlenecek.

Koşu yinelenmeden 1.675 kaynak, 17 paket dosyası, 10 çıktı, 36 yapay sınama kaydı, 525 yeni ve 717 eski birim incelendi. Önceden görülen veriler ve ajan taslakları kullanıldı. Bağımsız değerlendirme, eğitim, kalibrasyon, üretim değişikliği veya kapalı TEST kullanımı yok.
