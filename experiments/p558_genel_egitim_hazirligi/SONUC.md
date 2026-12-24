# P558 · Genel eğitim hazırlığı

Dört rolün de kullanılabilir kayıtları var. Eğitim ve A2 kalibrasyonu başlatılmadı. Bu rapor eski kararları ve yeni veri dizinlerini denetler.

İlk koşunun dokuz dosyasından devam edildi. TRAIN yeniden taranmadı.

## A1 · Donmuş P21

295.907 uygun TRAIN konumunda 287.389 erişilebilir kaynak yolu, 8.050 aday eksiği ve 468 karşılaştırma dışı konum var. Aday eksiğini seçici hatasına yazmayın. 345.127 kimlik, sınırlar, sözlük ve BPE sabit.

## A3 ve A2 · Veri ayrımı

| Rol | Uygun | Aday eksik | P21 matris örneği | Ayrılan matris örneği | A3 taslağı | Kapı için ön havuz |
|---|---:|---:|---:|---:|---:|---:|
| ranker_fit | 265.130 | 7.046 | 189.155 | 4.661 | 184.494 | 0 |
| fit | 9.854 | 332 | 6.754 | 2.573 | 0 | 6.165 |
| threshold | 10.583 | 318 | 7.120 | 2.494 | 0 | 7.024 |
| assessment | 10.324 | 354 | 7.053 | 3.706 | 0 | 4.989 |
| excluded | 16 | 0 | 14 | 0 | 0 | 0 |

Geçmiş A3 öğrenmesinde 189.155 doğal örnek var. Önerilen ayırmadan sonra 184.494 örnek ve 832.411 aday satırı kalıyor. 576 yardımcı örnek ayrı doğrulandı. İçerik kontrolünden sonra 576 tanesi yardımcı taslakta kaldı.

1.485 tekil izleme adresi ile aynı cümle ve içeriklerin toplamı 1.227 cümle. 22 örnek ve bunların içindeki 17 kazanım, 146 kontroldeki 142 ve 515 paneldeki 489 eşleşme kayıtlardan doğrulandı. Yeni model için henüz ölçüm yok.

Kapı ön havuzu P542 ortak kapsamındaki konumlardan kontrol cümleleri ve karşılaştırma dışı etiketler çıkarılarak sayıldı. Gerçek kabul olasılıkları, başvuru koşulları ve eşik için yeni A3 çıktıları gerekiyor. Eşik ve iç değerlendirme ayrı. A3 ve A2 sütunlarının kapsamı farklı.

## Eski P543 kararları · Daha önce görülmüş iç değerlendirme

| Kesit | Örnek | A | B | B kazancı | B kaybı |
|---|---:|---:|---:|---:|---:|
| Tümü | 7.053 | 6.790 | 6.794 | 5 | 1 |
| Yeni yüzey | 1.210 | 1.092 | 1.093 | 1 | 0 |
| Yeni kök ve yüzey | 99 | 80 | 81 | 1 | 0 |
| Koruma cümleleri | 3.706 | 3.568 | 3.571 | 4 | 1 |
| Diğer cümleler | 3.347 | 3.222 | 3.223 | 1 | 0 |

Yeni yüzey ve yeni kök, eski P543 öğrenme havuzuna göre tanımlı. Kesitler örtüşür. Yeni kök kesiti, yeni yüzeyde hem eski kaynakta hem aday havuzunda kökü görülmemiş ve türü sözlükte olan örnekleri kapsar.

## Eğitimden önce

1. Aynı taranmış eğitim dizininde bir temel A3 ve bir aday A3 tarifini birlikte kararlaştır. P543 A yalnız tarihsel referans.
2. Her seçiciyi kendi A2 modeliyle eşleştir. P185 kapısını kopyalama. Eşik kararından sonra iç değerlendirmeyi raporla.
3. P185 ile DEV ve P225 üzerinde doğru kabul, yanlış kabul, belirsiz kabul ve BPE dönüşü ile fiziksel kimlikleri karşılaştır. Bu paneller geliştirme amaçlı. Kapalı TEST kullanılmadı.

## Kayıtlar

- aday_kapsami.tsv (yerel kayıt)
- roller.tsv (yerel kayıt)
- ayrim.tsv (yerel kayıt)
- korumalar.tsv (yerel kayıt)
- ic_referans.tsv (yerel kayıt)
- a3_dizin.tsv.gz (yerel kayıt)
- a2_havuz.tsv.gz (yerel kayıt)
- yardimci_576.tsv (yerel kayıt)
- egitim_taslagi.json (yerel kayıt)
- [sonuclar.json](runs/20261223T181415162938Z/sonuclar.json)
- [receipt.json](runs/20261223T181415162938Z/receipt.json)
