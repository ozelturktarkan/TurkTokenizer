# P364 · Kayıt izi ve doğrulama

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## P363’ten gelen üç adres

[Desen kayıtları](DESENLER.md) üç hedefi ve 47 bağlam adresini belirledi. P8, P12 ve P15’teki üç kaynak etiketi de aynı kaldı. Satır numaraları birden, sözcük ve aday dizinleri sıfırdan başlar. Aralıkların sağ ucu dışarıda kalır.

| Adres | P8 | P15 | P21 üstveri | Birim | Aday aralığı | İşaret |
|---|---:|---:|---:|---:|---|---:|
| 3.303.9/6 | 478552 | 25038 | 189254 | 12 | [854074, 854099) | 854098 |
| 3.342.28/11 | 512448 | 26756 | 203777 | 22 | [917404, 917414) | 917408 |
| 3.352.4/12 | 519454 | 27005 | 206037 | 24 | [927302, 927317) | 927316 |

P8 kaynak alanları (yerel kayıt), P15 sözcükleri (yerel kayıt), belge bağlamları (yerel kayıt) ve öbek bağlantıları (yerel kayıt) adres üzerinden eşleşiyor. P23 inceleme listesiyle bu dilimde ortak adres yok. Üç hedefin her birinde P15 iki aday sunuyor. Seçili son `Noun+FutPart+A3sg+P3sg+Nom`. P21’de bu üç anahtar da erişilebilir.

## Karşılaştırmalar

P15 TRAIN’de 27.512 cümle ve 364.498 konum üzerinden mevcut kaynak etiketleri okundu. Filtreler (yerel kayıt) örtüşen gruplar oluşturdu. 3.303, 3.342 ve 3.352 belgelerinde 52, 51 ve 37 kayıt var. Karşılaştırmalar dahil 262 cümle, 259 ayrı metin, 62 belge ve 4.414 adres arşivlendi. 1.041 adres önceki arşivdeydi.

- Hedef yazımlar toplam dört kez geçiyor. “Tamamlanamayacağı” aynı belgede farklı iki cümlede. “Görüşünde” ile biten öbek P365’e ayrıldı.
- Türkçe küçük harfle “karşılan”, “düşürül”, “tamamlan” başlangıçları 21, 7 ve 55 konumda bulundu. Başlangıç eşleşmesi tek başına çözümleme kararı vermiyor.
- P363’teki iki etiket sonunu da aday olarak taşıyan, seçili etiketi bu ikisinden biri olan “-acağı / -eceği” bitişli 303 konumdan 41’inin kaynak etiketinde olumsuzluk var. 39 ad ve 2 sıfat etiketi görülüyor. Edilgen ve olumsuz yedi, ettirgen ve edilgen dört, edilgen ve olumsuz yeterlikli beş konum karşılaştırıldı. Dağılım (yerel kayıt) ile [konumlar](karsilastirma.json) ayrı tutuldu.
- P11 geçmiş kayıtları (yerel kayıt) ve P21 farklarıyla 134 yazım (yerel kayıt) okundu. 345.127 ID’lik sözlükte 1.101 yol (yerel kayıt) ham yazıma geri bağlandı. 189 adresten 173’ünde üstveri, 14’ünde tekil sıklık anahtarı ve ikisinde eksik aday kaydı var.
- “Bankacı” için P21’de `banka + cı` yolu var. Kaynaktaki tek parça `bankacı` kökü yok, durum `ROOT_GAP`. Karşılaştırmadaki “tamamlanıncaya” için `NO_NATIVE_PATH` kayıtlı. İkisi de hedef dışı. Aday kayıtları (yerel kayıt) korundu.

## İç eğitim ile iç değerlendirme ayrımı

[P259 tanımına](../p259_unseen_forms/preparation.json) göre yazım kimliği NFC, Türkçe küçük harf ve kesme normalleştirmesiyle belirleniyor. “Karşılanmayacağı” için ham iç eğitim, bağlam birimi, doğal etiket ve P17 yazım göstergelerinin dördü de olumsuz. Arama tamamlanmış, kaynak anahtarı erişilebilir, konum tam sözcükle eşleşiyor. P21 iç seçim kaydı ile P259 birim kaydı aynı anahtarı gösteriyor. Bu iki kayıt tek gözlemi belgeliyor.

| Kaynak yolu | İç eğitimde fiil kökü | Aynı ek deseni ve son tür | Tam anahtar | Aynı desenin işaretli yazımları |
|---|---:|---:|---:|---|
| karşılanmayacağı | 58 | 5 | 0 | edilmeyeceği, bulunmayacağı, kesilmeyeceği, sağlanmayacağı, alınmayacağı |
| düşürüleceği | 205 | 4 | 1 | oluşturulacağı × 2, kapatılacağı, düşürüleceği |
| tamamlanamayacağı | 117 | 4 | 2 | tutulamayacağı × 2, tamamlanamayacağı × 2 |

Sayımda (yerel kayıt) kök ve kök türü, sıralı ek olayları ile son tür, tam anahtar ayrı tutuldu. P17 bu üç hedefin söz konusu sayımlarına sıfır katkı veriyor. Bu sayılar iç eğitim etiketlerinden geliyor. İkinci ve üçüncü satır kendi konumlarını da içeriyor.

Seçim dosyasındaki (yerel kayıt) ikinci iç değerlendirme kaydı “karşılanamayacağı ortamlar” örneğine ait. Bu adres P365’e ayrıldı. Geçmiş kaydında (yerel kayıt) P363 önerisi korunuyor. Yeni bağımsız ölçüm, eğitim veya model puanı üretimi yapılmadı. Kararlar ajan taslağıdır.
