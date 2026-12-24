# P505 · Mevlevihane, Melami ve toplu sözlük denetimi

**TDK sorguları tamamlandı.** Yerel denetim 416 çiftte 573 konumu kapsadı. TDK’de 409 yazımın 409 tanesine yanıt alındı. 0 yazım bekliyor.

18 konumun 16 tanesinde eski aday kümesi boştu. Sınırlı isim taslağı 18 kaynak dizisini içeriyor. 1 konumda birden çok olasılık var. Bu sayılar seçici başarısını veya düzeltilmiş hata sayısını ölçmüyor.

## İki maddeyi neden ayırıyoruz?

TDK’de iki maddede de isim etiketi var. [Mevlevihane](https://sozluk.gov.tr/gts?ara=mevlevihane) için `ozel_mi=0`, [Melami](https://sozluk.gov.tr/gts?ara=melami) için `ozel_mi=1`. Özel ad ve sıfat rakiplerini koru. Her kök yalnız bir belgede görülüyor.

- “Galata Mevlevihanesi” öbeğinde baş iyelik eki taşıyabilir. “Mevlevihane Caddesi’nde” örneğinde aynı kök sokak adının sol ögesidir.
- “Geriye kalan mevlevihaneleri keşfedebilirler” için kaynak çoğul ve iyelik taşıyor. Nesne bağlamı çoğul ve belirtme okumasını da destekliyor. Bu adresi kaynak incelemesinde tut.
- “Onlar da Melamiydi” ek fiilli bir yüklem. Ek fiil, kökün türü konusunda tek başına karar vermiyor.

 | Ajanın bağlam yorumu | Konum |
|---|---:|
| tür adı | 7 |
| ad öbeği başı | 7 |
| nesne incelemesi | 1 |
| cümle başı | 1 |
| sokak adı | 1 |
| ad yüklemi | 1 |

18 ham yazımın 2 tanesinde P21 aynı kökte özel ad yolu verdi. 13 kesme denemesinin 1 tanesinde kök, ekler ve son tür uyuştu. Bunlar yazım önerisi değildir. 18 + 10 konumdaki 10 eski seçimin 10 tanesi ham adaylarda yeniden göründü. Tüm yazımlarda araması eksik kalan benzersiz biçim sayısı 0.

On sıfat kontrolünde kaynakla tam uyum 0/10. İsim taslağı sıfat önermiyor. Kontroller karşılaştırma içindir.

Odak (yerel kayıt) · Sıfatlar (yerel kayıt) · Yazım denemeleri (yerel kayıt)

## Toplu sözlük denetimi

Önbellekten 0, bu çalıştırmada 409 yanıt. Özel ad sütunu kaynak türünü, inceleme sütunu kaynakta veya sözlükte özel ad işareti bulunan çiftleri sayıyor. Tür desteği, yalnız birebir yazımlardaki açık tür etiketlerine dayanıyor.

| TDK kanıtı | Çift | Konum | Özel ad | Özel ad incelemesi | Çok belgeli çift |
|---|---:|---:|---:|---:|---:|
| eşleme yok | 3 | 7 | 1 | 1 | 0 |
| sonuç yok | 329 | 446 | 73 | 73 | 2 |
| tür destekli | 42 | 49 | 0 | 4 | 1 |
| tür farklı | 38 | 65 | 14 | 17 | 3 |
| yazım farklı | 4 | 6 | 0 | 0 | 0 |

| P21 sözlük durumu | Çift | Konum | Özel ad | Özel ad incelemesi | Çok belgeli çift |
|---|---:|---:|---:|---:|---:|
| missing | 302 | 402 | 85 | 85 | 1 |
| other_pos | 114 | 171 | 3 | 10 | 5 |

| İnceleme konusu | Çift | Konum | Özel ad | Özel ad incelemesi | Çok belgeli çift |
|---|---:|---:|---:|---:|---:|
| kaynak türü | 21 | 24 | 0 | 0 | 2 |
| kök sınırı | 30 | 33 | 0 | 0 | 0 |
| rakip tür | 8 | 9 | 0 | 0 | 1 |
| tür eşlemesi | 2 | 6 | 0 | 0 | 0 |
| yazım karşılaştırması | 4 | 6 | 0 | 0 | 0 |
| yazım veya kapsam | 256 | 335 | 0 | 0 | 2 |
| özel ad kaynağı | 88 | 149 | 88 | 88 | 0 |
| özel ad ve tür | 7 | 11 | 0 | 7 | 1 |

Önce birden çok belgede görülen, yazımı ve türü desteklenen çiftlerin kök sınırlarını incele. Sonuçsuz sorgular ve özel adlar için eksik sözlük kararı verme. 34 önceki konum, 132 yol ve 78 kontrol ayrı tutuldu.

416 çift (yerel kayıt) · 573 konum (yerel kayıt) · TDK kayıtları (yerel kayıt) · Kontroller (yerel kayıt) · [Sayımlar](runs/20261221T004326130001Z/result.json)

49 yapay sınama. İç geliştirme ve ajan taslağı. P21, etiketler ve üretim sabit. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
