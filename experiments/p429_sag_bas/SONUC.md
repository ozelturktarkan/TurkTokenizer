# P429 · Sağ başın iyelikli ad olarak değerlendirilmesi

Ana TRAIN · 29 bağlantı, 28 farklı içerik, sekiz belge · Ajan taslağı

İyelik yolu bulunan 29 başın **7** tanesinde bağlamla desteklenen rakip var. 22 baş için bu denetim alternatif bir görev gösteremedi. Bu başların iyelik yorumu doğrulanmış sayılmaz.

| Ölçüt | Rakip var | Farklı içerik | P428 askıda | P428 açık |
|---|---:|---:|---:|---:|
| ANY | 8 | 8 | 6 | 2 |
| NEXT | 2 | 2 | 2 | 0 |
| PHRASE | 4 | 4 | 3 | 1 |
| PRON | 3 | 3 | 3 | 0 |
| JOINT | 7 | 7 | 6 | 1 |

ANY biçimsel olasılığı, NEXT hemen ardından gelen adı, PHRASE bir ek niteleyiciye de izin veren öbeği ve PRON belirtme durumundaki adıl ile yüklem desteğini gösterir. JOINT son iki ölçütün birleşimidir.

## Rakip görülen bağlantılar

| Adres | Kesit | Rakip görev | Öbekteki ad | P428 yüklem desteği | P428 |
|---|---|---|---|---|---|
| 1.9.90/9 | hissetmem için beni daha çok arkaya yatırıyordu | Adıl | — | yatırıyordu | askıda |
| 2.1.505/7 | birimleri için birimi yalnızca bitişik alana ve yalnızca | Açık | — | — | açık |
| 2.1.2550/3 | ömür için aynı birim kullanılmalıdır | Niteleyici | birim | kullanılmalıdır | askıda |
| 3.5.159/4 | köpekleri için bazı şeyler yapmak istiyorum | Niteleyici | şeyler | istiyorum | askıda |
| 3.42.16/12 | lastikleri için yeni bir kampanya başlatıyor | Niteleyici | kampanya | başlatıyor | askıda |
| 3.134.157/3 | izlemem için beni de davet etti | Adıl | — | etti | askıda |
| 3.307.72/7 | para için bunu yaptı | Adıl | — | yaptı | askıda |
| 3.321.29/22 | Küçükçekmece için yabancı altı ünlü mimarın sunduğu projeler hakkında | Niteleyici | mimarın | — | açık |

## Ön inceleme kontrolleri

| Adres | Baş | Beklenen | Gözlenen |
|---|---|---|---|
| 1.9.90/9 | beni | Adıl | Adıl |
| 2.1.505/7 | birimi | Açık | Açık |
| 2.1.2550/3 | aynı | Niteleyici | Niteleyici |
| 2.1.2901/6 | dağılımı | Açık | Açık |
| 2.1.4419/11 | hücresi | Açık | Açık |
| 3.5.159/4 | bazı | Niteleyici | Niteleyici |
| 3.42.16/12 | yeni | Niteleyici | Niteleyici |
| 3.134.157/3 | beni | Adıl | Adıl |
| 3.307.72/7 | bunu | Adıl | Adıl |
| 3.321.29/22 | altı | Niteleyici | Niteleyici |

20 yapısal sınama geçti. Açık etiketi, bu ölçütlerle güçlü bir rakip bulunmadığını gösterir. Beklentiler önceden incelenmiş geliştirme örneklerine ait.

P428’deki 21 yüklem konumu ve 35 çekimli yol sabit. 20 askı ve dokuz açık varsayım değişmedi. Önceki 113 askı ile kaynak kontrolü ayrı. P424 engeli korunuyor. P21, eğitim ve kapalı TEST üzerinde işlem yapılmadı.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Kontroller (yerel kayıt) · Ayrıntı (yerel kayıt) · [Sonuç](runs/20261218T004525369129Z/result.json) · [Makbuz](runs/20261218T004525369129Z/receipt.json)
