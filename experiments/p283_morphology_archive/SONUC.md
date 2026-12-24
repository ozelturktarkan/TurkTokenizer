# P283 · Geçmişe dönük morfolojik desen arşivi

15 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [15 desen kartı](DESENLER.md) · [P130–P282 kaynak dizini](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**İlk aktarımda 2.470 ayrı sözcük konumu var.** P130–P282 arasındaki 153 aşamanın tümü dizinde. 26 aşamadan seçilen kayıtlar konum düzeyinde birleştirildi. Tarihsel 291 kayıt ayrıca aranabiliyor. Geri kalan aşamaların tekil konumları henüz taranmadığı için geçmişteki bütün düzeltmelerin toplamını bilmiyoruz.

## Ne öğrendik?

- **Bir düzeltme birden fazla deneyde kullanılmış olabilir.** P226, P239 ve P240’ın eğitim makbuzlarına bağlı 3, 5 ve 8 değişikliği inceledim. P239’daki beş değişiklik P240’ta aynen kullanılmış. 16 satırdan 11 ayrı değişiklik kalıyor. Her birinde P21’in eski hedefini ve önerilen yolun adaylar arasında bulunduğunu doğruladım. Bu 11 değişiklik ilgili deneylerin eğitiminde kullanıldı. Kararlı P21’e işlenmedi.
- **Doğru yolun seçilmesi, o yolun çıktıya geçmesini garanti etmiyor.** “Döner dönmez” ve “yer yemez” örneklerinde A3 her iki deneyde de hedefle uyumlu. P240’ta “döner” morfolojik çıktı verdi, “yer” BPE’de kaldı. “Cüzdanı”, “komutanları” ve “bayrakları” için P185’teki doğru yol P249’da da seçildi ama üçü de BPE’ye döndü. [D03, D06 ve değişiklik tablosu](DESENLER.md) bu ayrımı gösteriyor.
- **Aynı biçimi farklı görevlerde karşılaştırmak mümkün.** [D02](DESENLER.md) için “bir kitabı bugün yayınlayamıyoruz” ile “bir kitabı yayımlandı” örneklerinde yüklemin çatısı ve sahiplik ilişkisi farklı okumaları destekliyor. [P282’de](../p282_once_inventory/SONUC.md) ise 449 “önce” konumunun tamamında edat adayı bulunmasına rağmen hedef hep zarf. Sol öbeğin neye bağlandığını incelemeden yalnız “-dan önce” dizisine dayanarak toplu etiket değişikliği yapılamaz.

## Hangi kayıtlar sayıldı?

| Kaynak | Ayrı konum | Kapsam |
|---|---:|---|
| İç TRAIN (yerel kayıt) | 558 | 11 deney değişikliği, 48 uygulanmamış ajan önerisi, 2 açık karar, 48 karşılaştırma ve 449 “önce” hedefi |
| DEV (yerel kayıt) | 1.098 | P147 ve P148 uyuşmazlıkları, P183 iyelik ve belirtme incelemesi, P250’de durumu değişen konumlar |
| İç değerlendirme (yerel kayıt) | 814 | P260’taki 767 eksik yol ile P261 ve P262’nin kesişen incelemeleri |
| **P130–P282 ilk aktarımı** | **2.470** | **Tekil kaynak adresleri** |
| Ayrı tarihçe (yerel kayıt) | 291 | P14’ten 21, P15’ten 22, P23’ten 248 kayıt |

Aramadaki 2.761 satırın her biri bir kaynak adresine karşılık geliyor. Aynı cümlenin başka bir adresteki tekrarı korunuyor. Ayrı adresler bağımsız tanık, yanlış etiket veya başarılı düzeltme sayılmaz. P282’de yedi tam tekrar çıkarılınca kalan 442 konumun hesabı [ayrı tutuldu](../p282_once_inventory/summary.json).

- **TRAIN** · P267’deki 98 konumdan 47’sinde yalnız son ek, B05’te kök ve tür değişikliği önerildi. B06 ile R023 açık. Kalan 48 konumun P278 karşılaştırmaları aynı satırlara eklendi. P279’daki on sağ komşu ve P280–P281’deki 30 inceleme P282’nin 449 konumu içinde.
- **DEV** · P147’nin 174 kaydındaki 41 hedefe aday listesinden erişilemedi. P148’in 20 kaydı aynı kümede. P183’te 308 satır 278 konuma indirildi. Bunların 160’ında referans destekli, 87’sinde şüpheli, 31’inde tam yol açık. P250’nin 709 durum değişikliğiyle birleştirilirken aynı konumun önceki incelemeleri korundu.
- **İç değerlendirme** · P260’ta 392 konumun hiç adayı yok, 375’inde başka adaylar var. P261’in 25 incelemesi ve P262’nin üç zarf-fiil ve yönelme örneği bu sayıya dahil. P262’deki 49 “-madan” örneğinden ikisi P260 ile ortak, 47’si yeni.
- **Tarihçe** · P14, P15 ve P23 dosyalarında düzeltme durumuyla işaretlenen satırlar sırasıyla 19, 21 ve 93. Bu 133 satırın uygulanma aşamaları farklı. Örneğin P15’in 21 kaydı sonraki eğitim için hazırlanmıştı. Bu sayılar 11 deney değişikliğiyle toplanmadı.

## Gerilemeler nasıl korundu?

[P250](../p250_regression/SONUC.md) karşılaştırmasında P185 ve P249’un aynı 23.478 DEV konumundaki durumlarına baktım. BPE’den 194 doğru kabule ve 53 uyuşmayan kabule geçildi. Ters yönde 436 doğru kabul ve 26 uyuşmayan kabul BPE’ye döndü. Toplamda doğru kabul 242 azaldı, uyuşmayan kabul 27 arttı. Yeni 53 uyuşmazlığın 20’sinde referans yolu A1’de yoktu. Tüm farkın tek bir müdahaleden kaynaklandığı söylenemez.

## Arşivi kullanma

[Desen kayıtları](DESENLER.md) çevrimdışı çalışır. “kitabı” sözcüğünü ara veya D02’yi seç. Satırı açınca cümle ve eldeki kararlar görünür. Aşama filtresi tekil kayıtların geldiği aşamaları gösterir. D04 kişi adları, D08 “geri vokal” ve D09 “çok” şimdilik raporlara dayanıyor. Bu üç kartı seçince açıklama görünür ve konum listesi boş kalır. Diğer 12 kartta seçili örnek konumlar bağlıdır.

Kaynak dizininde (yerel kayıt) aşama, konu, devam dosyası, kullanılan rapor ve SHA-256 özeti bulunur. [Kartlarda](desenler.json) soru, bulgu, karşı örnek veya sınır ve yeni sözcükte aranacak kanıt ayrı kaydedildi. Konum adresi cümle kimliği ile sıfırdan başlayan kaynak sözcük sırasından oluşur. DEV’de eski satırları P250’deki cümle kimliği ve karakter aralığıyla eşledim. Belgeyi, metni ve sözcüğü de karşılaştırdım. TRAIN’de kaynak satırı ve sözcük sırasını kullandım. Aynı konumdaki farklı aşamaların kararları ayrı korundu.

Bu çalışma mevcut kayıtların ajan incelemesidir. Eğitim, yeniden puanlama, etiket değişikliği veya bağımsız başarı ölçümü yapılmadı. P21 sabit. Kapalı TEST açılmadı. DEV ve iç değerlendirme daha önce görüldü. Yeni sözcüklere aktarım henüz ölçülmedi.

## P284 önerisi

Önce D09’u tekil konumlara bağla. [P256’daki](../p256_cok_review/SONUC.md) üç DEV uyuşmazlığı ile iki doğru CALIB örneğini ve [P258’deki](../p258_cok_inner_review/SONUC.md) 160 iç konumu veri ayrımlarını koruyarak incele. Miktar, derece ve karşılaştırma için sağ komşunun yetmediği durumları örnekle. Kaynak hedefi, modelin seçimi ve ajan yorumunu ayrı tut. Sonraki kartlar D08 ve D04.
