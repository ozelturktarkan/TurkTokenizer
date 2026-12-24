# P345 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Kartlar](desenler.json) · [Dosya özetleri](receipt.json)

## Sözcük ve cümle sayımı

P344 sırası (yerel kayıt) 13 hedef ve 252 cümle içi adres verdi. P15 repaired-train içindeki 364.498 sözcükte Türkçe küçük harfe dönüştürülmüş tam yazım aynı adresleri verdi. Büyük harfli örnekler listede 1, 9 ve 12. sıralarda. Her biri cümlesinin 0. sözcüğü.

Tarama (yerel kayıt) önceki ve sonraki cümlelerin satırlarını saklıyor. 63 tam cümle (yerel kayıt) içinde 880 farklı TRAIN adresi (yerel kayıt) var. Hedefler ve komşu cümleleri 632, P344 karşılaştırmaları 39, sıradaki 15 cümle 220 adres içeriyor. 1.9.243 cümlesinin 11 adresi iki grupta ortak. P8 satırları (yerel kayıt) yazım, özgün etiket ve aday kümesiyle eşleştirildi.

Sözcük ve karakter dizinleri sıfırdan başlıyor. Bitiş hariç. Dosya satırları birden başlıyor. HTML vurgusu UTF-16 birimleriyle saklanıyor. İnceleme (yerel kayıt) yerel eylemi, daha geniş bağlamı, özgün kaynak ve öneri anahtarlarını saklıyor. 4. satırda olası iki eylem var. 1 ve 6. satırlarda zarfın komşu eyleme de uzanabileceği kaydedildi.

## Kaynak yolları ve kimlikler

- 47 adresin aday verisi (yerel kayıt) ilk 13 hedefi, iki önceki karşılaştırmayı, 17 komşuyu ve sonraki 15 konumu içeriyor. İlk 13 satır P344 kayıtlarıyla eşleşti. Yan eylem anahtarları bağlamı denetlemek içindir. Komşu notu (yerel kayıt) 1.3.109/10 “kayıp” için ayrı bir inceleme olasılığı saklıyor.
- Önceki adaylarda (yerel kayıt) küçük yazım P11 satır 50183, büyük yazım 12959. Güncel önbellekte (yerel kayıt) P21 fark satırları 3399 ve 637. Küçük yazım 6 anahtardan 10’a, büyük yazım 9’dan 15’e çıkmış. Aday dökümü (yerel kayıt) önceki ve eklenen anahtarları ayırıyor.
- Sözlük parçaları (yerel kayıt) 32 özgün yazım için 152 aday satırı ve 102 farklı ID içeriyor. Kök ve ek yüzeyleri P21 kilidindeki (yerel kayıt) sözlükle karşılaştırıldı. [morphology_p11.py](../early/P011/morphology_p11.py) ve [grammar_p21.py](../early/P021/grammar_p21.py) satırları Without, AsIf ve Ly dönüşümlerini izlemek için saklandı.
- Taslak (yerel kayıt) her konumda P15’in ikinci okumasına karşılık gelen Ly yolunu öneriyor. Yazım ve taban sabit. Doğrudan sessiz sıfatı ve tek parça zarf için ek P15 etiketi üretilmedi. Öneri uygulanmadı.

## Kayıtlı seçimler ve dış karşılaştırmalar

P21 INNER 7749 ve CALIB 2910 (yerel kayıt) kendi kaynaklarıyla uyumlu. P259 7456 (yerel kayıt) aynı INNER cümlesinin sözcük 16, birim 32 kaydı. DEV kaynak hizalamasında sessizce tam yazımı yok. Önceki seçimler (yerel kayıt) yeniden puanlanmadı.

BOUN TRAIN satırları 23401, 30751, 39762, 42197, 92002 ve 109906. Adreslerde @ sonrasındaki değer karakter başlangıcıdır. IMST TRAIN’de tam yüzey yok. “Götürdü tepsiyi sessizce.” eski IMST CALIB kaydı olarak P344 arşivinden taşındı. P6.1 ve P7’deki açık referans korundu. [Özet](summary.json) 880 TRAIN, bir P21 CALIB, altı BOUN ve bir eski IMST adresini sayıyor. INNER, TRAIN kapsamına dahil.

30 konumun dağılımı (yerel kayıt) P344’teki seçilmiş Without ve -CA zinciriyle sınırlı. Bir önceki hareketsizce incelemesi, Ly seçilmiş habersizce karşılaştırması, bu 13 hedef ve kalan 15 adres (yerel kayıt) ayrık. Aynı cümle metninin tekrarı bağımsız örnek olarak yorumlanmadı.
