# P348 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · [Gerekçeler](DESENLER.md) · [Özet](summary.json) · [Dosya özetleri](receipt.json)

## Cümle ve adres sayımı

P347’nin listesi (yerel kayıt) D639 içindeki 82 adresi ve dört hedefi sağladı. P15 repaired-train içindeki 364.498 sözcükte Türkçe küçük harfe göre adice, alçakça, düşmanca, babaca tam yazımlarının sekiz adresi önceki sayımla (yerel kayıt) karşılaştırıldı. P348 bu adreslerin son dördünü inceliyor. P334 [Desen kayıtları](DESENLER.md) bağlamındaki 1.3.138/10 adresi ve eski kaynak kaydı eşleştirildi.

Tarama (yerel kayıt) her hedefin kendi cümlesini ve aynı belgeden en çok ikişer komşu cümleyi gösteriyor. 1.15.1 belge başı olduğu için yalnız sonrasını aldım. Dört hedef ve yakın çevreleri 238 adres. P347’nin dört hedef cümle konumu üç cümleye, P346’daki huysuzca bir cümleye ait. Karşılaştırmalarla birlikte 22 cümle (yerel kayıt) ve 287 TRAIN adresi (yerel kayıt) var. Yazım, özgün etiket ve adaylar P8 satırlarıyla (yerel kayıt) eşleştirildi.

İncelemede (yerel kayıt) sözcük ve karakter dizinleri sıfırdan, dosya satırları birden başlar. Karakter aralıklarının bitişi hariçtir. Arşiv vurguları UTF-16 birimleridir. Yerel bağ ve eylem alanları bağlamsal yorumdur. Tavır alan ve cevap verdim için alternatif okumalar saklandı.

## Yol ve seçim kayıtları

- Üstveri (yerel kayıt) dört hedef dahil 25 adres içeriyor. Dört özgün etiket P8, P12 ve P15’te aynı. P21 eğitim üstverisinde etiket kökeni EXACT_WORD. İlk üç konumda tarihsel SAME_ROOT_PATH_GAP, P21’e gelindiğinde giderilmiş. Bunlar yeni boşluk sayılmadı.
- Önceki yollar (yerel kayıt) ve P21 güncellemeli önbellek (yerel kayıt) sözcük bazında karşılaştırıldı. Düşmanca için P11’den P21’e 4’ten 6’ya, alçakça için 1’den 3’e çıkan anahtar sayıları aday kanıtında (yerel kayıt). 21 yazımdaki 75 yolun (yerel kayıt) parçaları 345.127 öğeli sabit sözlükteki anahtar ve yüzeylerle eşleştirildi. Sözlük izleri (yerel kayıt) P347 ile ortak tabanları içeriyor.
- INNER 706 (yerel kayıt) ve P259 satırı 703 (yerel kayıt) özgün dosyalardan okundu. Birim 18 ve 1.18.54/9 aynı. P259 kaydı seen, same_path, multi_ok. Önceki karar (yerel kayıt) kaynakla uyumlu. Bağlam önerisi yeni bir seçim hatası olarak değerlendirilmedi.
- P347 tam yazım taramasından iki hedef yazımı alındı. CALIB ve DEV’de eşleşme yok. Tek BOUN TRAIN karşılaştırması 55952. IMST’de bu iki yazım yok. Bunlar bağımsız değerlendirme sayılmadı.
- Dağılım (yerel kayıt) sekiz adresi aşamaya göre ayırıyor. “Alan” ve “sıktı” okumaları komşu dosyasında (yerel kayıt). Bunlar dört hedefteki öneri sayısına ve önceki 141 konumluk listeye eklenmedi.

## Açık kararlar ve arşiv

Devreden işler (yerel kayıt) P347 makbuzundaki açık kararlar, P277 ve P279’dan eşlenen konumlar, kayıp notu ve P348 hedefleriyle sınırlı. Aynı konum birden fazla başlıkta geçerse adres bir kez sayıldı. Bu sayı tüm veri kümesinin hata tahmini değildir.

P349 aday listesi (yerel kayıt) P311, P316 ve P317’deki önceki okumaların birleşimidir. 52 + 48 + 10 kayıt içinde P316 ve P317’nin iki ortak adresi var. 108 konum, 107 cümle adresi ve 106 farklı cümle metni tek belgeden geliyor. Kök ölçütü, sayı ve iyelik kararlarından ayrı tutuluyor.

[Desen kayıtları](DESENLER.md) 42.202 adresin tamamı korundu. 287 TRAIN adresi, bir BOUN karşılaştırması ve sonraki 108 adres [10 kartta](desenler.json) yer alıyor. Bu 396 adresin 245’i eski arşivde de vardı. 151 yeni adresle [Desen kayıtları](DESENLER.md) oldu. Kart üyelikleri, 396 vurgu, 18 yeni hızlı filtrenin sayıları ve önceki filtrelerin sonuç vermesi denetlendi.

Yalnızca mevcut kaynak ve sonuç kayıtları kullanıldı. Etiket, model veya P21 kilidi değişmedi. Kapalı TEST kullanılmadı.
