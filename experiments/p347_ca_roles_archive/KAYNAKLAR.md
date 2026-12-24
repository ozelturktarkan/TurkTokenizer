# P347 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Özet](summary.json) · [Dosya özetleri](receipt.json)

## Hedefler ve bağlam

P346’dan devralınan (yerel kayıt) dört adres D629’un üç cümlesinde, 43 sözcük konumunda bulunuyor. P15 repaired-train içindeki 364.498 sözcüğün Türkçe küçük harfe göre tam yazım eşleşmesi sekiz adres verdi. Dağılım (yerel kayıt) ilk dört adresi ve geri kalanları ayrı tutar. Büyük harfle başlayan Babaca örneği başka bir kaynak olan IMST’ye ait.

Tarama (yerel kayıt) ilk konuşma için önceki iki ve sonraki dört cümleyi içeriyor. Diğer iki cümlede her iki yönde ikişer cümle var. Hedef ve yakın bağlam toplamı 241 adres. Sonraki dört cümlede 82 adres daha var. 21 cümlede (yerel kayıt) toplam 323 TRAIN adresi (yerel kayıt) bulunuyor. Yazım, özgün etiket ve aday kümeleri P8 satırlarıyla (yerel kayıt) eşleştirildi. Komşu kayıtlarında (yerel kayıt) önceki iki hesapsızca, çaresizce ve tedbirsizce bağları korunuyor.

İncelemede (yerel kayıt) sözcük ve karakter dizinleri sıfırdan başlar, bitiş hariçtir. Dosya satırları birden başlar. HTML vurguları UTF-16 birimleridir. `anchor_phrase` yerel dayanağı gösterir. Babaca için şefkat bir ad, adice ve alçakça için hareket ettim ise bir eylem öbeğidir. Bunlar insan tarafından doğrulanmış bağımlılık etiketleri olarak kullanılmadı.

## Adaylar ve kimlikler

- 28 konumun üstverisi (yerel kayıt) 4 hedefi, 4 önceki karşılaştırmayı, bağlam sözcüklerini ve 4 sonraki adresi kapsıyor. Dört hedefte P8, P12 ve P15 kaynak etiketleri uyuşuyor. P21’deki etiket kökeni EXACT_WORD. İlk üç konumun önceki SAME_ROOT_PATH_GAP kayıtları P21’de geri kazanılmış.
- P11’deki önceki yollar (yerel kayıt) ve P21 güncellemeli önbellek (yerel kayıt) ayrı tutuldu. Aday kanıtı (yerel kayıt) dört yazımda 19 anahtar, kimlik dökümü (yerel kayıt) aynı hedeflerde 17 farklı fiziksel dizi gösteriyor. Bağlamlarla 23 yazımda 94 yolun bütün parçaları 345.127 öğeli sabit sözlükle eşleştirildi.
- Sözlük izleri (yerel kayıt) 7 kök kaydı ve 3 ek kaydını içerir. Baba 1976, baba sıfatı 1977, babaç 1981. Bunlar sözlük satırlarıdır. Sözcük parçalarının kimlikleri sırasıyla 45934, 45970 ve 46137. Eşitlik vtE0005, yönelme hlE0013, ad tabanından benzerlik isE0011 kaydında. P21 ve P11 eşlemeleri kilitli kaynak dosyalarından kontrol edildi.

## Önceki seçimler

P21 INNER satırı 1125 (yerel kayıt) ve P259 satırı 1122 (yerel kayıt) 1.18.94/9, birim 18 üzerinde aynı kaynak ve aynı seçimi gösteriyor. Babaca dökümü (yerel kayıt) önceki koşunun görülme alanlarını içerir. P259 material.py içindeki kök ve desen sayımlarının tanımı hazırlık makbuzuyla karşılaştırıldı. 236 ve 70, P259’un kendi sayımlarıdır. [P259 sonuçları](../p259_unseen_forms/SONUC.md) geliştirme ve inceleme kaydıdır.

Aynı yazımlarla ikinci INNER eşleşmesi 1.18.54/9 alçakça. INNER satırı 706 ve P259 satırı 703 bir sonraki incelemeye ayrıldı. Geçmiş (yerel kayıt) ana kapsam ile sonraki kapsamı ayırır. CALIB ve DEV’de tam yazım eşleşmesi yok. BOUN TRAIN 55952 ve IMST TRAIN 29740 satırları hizalamalara (yerel kayıt) alındı. IMST Babaca satırında önceki P7 adresi, metni ve D32 bağı korundu.

## Arşiv bütünlüğü

[Desen kayıtları](DESENLER.md) 42.090 adres ve 629 kart içeriyordu. P347’deki 325 adresin 213’ü orada da vardı. [Desen kayıtları](DESENLER.md) 112 ek adresle 42.202 adres ve 639 karta ulaştı. [D630–D639 kartlarının](desenler.json) üyelikleri ve hedef vurguları, önceki kartların korunması ve toplam 745 hızlı filtre denetlendi. P348 için dört adres (yerel kayıt) ana inceleme dışında bırakıldı.

Yalnız mevcut dosyalar incelendi. Model çalıştırılmadı. A1 sözleşmesine, P21 kilidine ve eğitim etiketlerine müdahale edilmedi. Kapalı TEST kullanılmadı.
