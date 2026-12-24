# P357 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · Dağılım (yerel kayıt) · Bağlar (yerel kayıt) · [SHA-256 makbuzu](receipt.json)

## Kaynak zinciri

P356 (yerel kayıt) tek hedef ve 13 cümle içi konum sağladı. Önceki notun sahibi P345 (yerel kayıt) içinde 1.3.109/9 “sessizce”. P357 hedefi 1.3.109/10 “kayıp”. P270 R123 (yerel kayıt) 1.3.109/8 “zorlanmadan” adresine ait.

| Sözcük | P8 satırı | P15 satırı | P21 eğitim örneği | Kayıt |
|---|---:|---:|---:|---|
| zorlanmadan | 20380 | 1582 | 8812 | P270 |
| sessizce | 20381 | 1582 | 8813 | P345 |
| kayıp | 20382 | 1582 | 8814 | P357 |

P8 ve P15 dosya satırları birden başlıyor. P15 sözcük, karakter ve P21 dizi konumları sıfırdan başlıyor. Aralıkların bitiş sınırı hariç. P15 sözcükleri tek boşlukla birleştirildi. Hedef için P8, P12 ve P15 alanları kayıp+Adj ile uyuşuyor. P15’teki ikinci okuma kay+Verb+Pos^DB+Adverb+AfterDoingSo.

## TRAIN taraması

Tarama (yerel kayıt) P15 repaired-train içindeki 27.512 cümle ve 364.498 konumu kapsıyor. Türkçeye göre küçük harf yalnız aramada kullanıldı. Özgün yazımlar ve etiketler korundu.

- Tam yazım aramasında sekiz “kayıp”, bir “Kayıp”, bir “KAYIP” bulundu. Bunlar on cümle ve dokuz belgeye ait. Yalnızca 1.3.109/10 yeni karar aldı.
- 60 komşu çiftinde (yerel kayıt) solda ıp, ip, up veya üp ile biten bir yüzey ve AfterDoingSo adayı, sağda git- fiil adayı arandı. 59 cümle ve 31 belge var. Kaynak solda 59 kez zarf-fiil, sağda 58 kez git- fiili, 57 kez ikisini birlikte seçmiş. Bu sayılar adaylarla kaynak etiketlerini karşılaştırıyor.
- 1.3 belgesinde aynı sol ölçütü sağlayan 44 sözcük var. Hedef çevresinde 1.3.100–119 ayrıca saklandı. Gölge gibi dizisi, gidiyordu çekimi ve kay- adayları ayrı izlendi. 74 kay- adayı taşıyan konumun 34’ünde kaynak bu kökü seçmiş. Türemiş biçimler ve adlarla karışan yazımlar da bulunduğu için bunları 74 hareket örneği saymadım.

[258 odak konumuna](karsilastirma.json) tek hedef ve 257 karşılaştırma giriyor. Gruplar kesişir. Kalan üç ayrı sorunun cümleleri dahil 58 belgedeki 197 cümle kaydının (yerel kayıt) 196’sı farklı metin. 3.572 adresin (yerel kayıt) yüzey, etiket ve aday kümeleri P8 satırlarıyla (yerel kayıt) karşılaştırıldı. P23’ün 248 incelemesiyle (yerel kayıt) dört bağlam kesişimi var. Hedef ve iki sol komşusu bu dört adresin dışında.

## Aday ve etiket denetimi

276 konum (yerel kayıt) için 127 üstveri, 143 tek anahtarlı sıklık ve altı eksik yol kaydı var. 154 yazımdan (yerel kayıt) 152’sinde toplam 420 aday yolu (yerel kayıt) doğrulandı. 11 önceki kayıt (yerel kayıt) P21 farkından önceki biçimi gösteriyor. 345.127 kimlikli sözlükte her fiziksel parçanın yüzeyi doğrulandı. “Türkiye'nin” içindeki kesme LAYOUT olarak kayıtlı ve tek baytlık sözlük karşılığı 47. Hedef sözcükte kesme yok.

Eğitim izlerinde (yerel kayıt) on tam eşleşme ile iki sol komşunun örnek sırası, aday aralığı ve işaretli hedefi P21 example-metadata.jsonl.gz ile training-labels.npz kayıtlarından karşılaştırıldı. Aynı cümledeki üç sözcüğün bağlam imzası eşleşiyor. Yedi küçük harfli kayıt iç eğitim, biri iç değerlendirme grubunda. İki ekonomik karşılaştırma iç değerlendirme grubunda ve yalnız gelişim incelemesi için kullanıldı.

## UD ve birleşik arşiv

BOUN ve IMST TRAIN (yerel kayıt) içinde sırasıyla 7.803 ve 3.435 cümle tarandı. Tam sayı dizinli sözcükte eşleşme arandı, özgün metinde sözcüğün sınırı ayrıca denetlendi. @ sonrasında karakter başlangıcı var. Altı tam eşleşmeden üçünde sıradaki sözcüğün kökü git-. Bağ yönü, tür ve kök ayrı kaydedildi. Bu alanlar P15’e aktarılmadı.

P356’nın 49.989 adresinden 624’ü yeniden kullanıldı. 2.954 yeni bağlam adresiyle toplam [Desen kayıtları](DESENLER.md) var. 888 hızlı filtre, kart üyelikleri ve P357’deki 3.578 metin vurgusu denetlendi. P358 için iki adres (yerel kayıt) 31 cümle içi konumla birlikte hazır.
