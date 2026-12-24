# P317 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P316](../p316_gunluk_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 148 P8 TRAIN konumunun özgün yazımı, ikinci alanı ve seçenekleri. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | On günlükleri cümlesi ve üç Tanı günlüğü cümlesinin yakın çevresi dahil 57 kayıt. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 148 konumun P15 kaynağı, P21 üstverisi ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | On bağlam kararı, ikisi P316 kontrolü. Üç önerinin kaynak ve aday kimlikleri. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 23 farklı yazılış, 318 fiziksel yol ve parça kimlikleri. |
| Geçmiş (yerel kayıt) | P315 ile iki, P316 ile altı ortak adres. |
| Hizalama taraması (yerel kayıt) | P316’nın karşılaştırma dökümünden günlükler başlangıçları. |
| [Kartlar](desenler.json) | D330–D339 ve bağlı konumlar. |

## Yöntem

1. [P316 makbuzu](../p316_gunluk_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 kaynak alanları (yerel kayıt) kontrol edildi. P8 veri makbuzuna (yerel kayıt) göre 2.1 belgesi TRAIN içinde. İlk verideki (yerel kayıt) yazım ve P8 okuyucusunun (yerel kayıt) kullandığı ikinci alan ile tekilleştirilmiş seçenekler P15 ile karşılaştırıldı. 148 konumun tümünde ilk seçim, P12 ve P15 alanları aynı. Bunlar aynı kaynağın ardışık kayıtları.
2. P15 TRAIN (yerel kayıt) içinde 364.498 konumda NFC ve Türkçe küçük harf eşlemesiyle günlükler başlangıcı arandı. 23 eşleşmenin hepsi 2.1 belgesinde. On tam günlükleri konumu P316 listesiyle aynı. Karşılaştırma için bu belgedeki sayaçlarını, uyarıları, kaynağını, kaynağından, günlüklerden ve yönetebilir konumlarıyla Tanı ardından günlü başlangıçları kaydedildi. Hedef cümlelerle Tanı örneklerinin her iki yanından ikişer kayıt alındı. İndisler sıfır tabanlı, bitişler hariç. HTML vurguları UTF-16 ile denetlendi.
3. P315 (yerel kayıt) ve P316 (yerel kayıt) incelemeleri önceki makbuzlarla doğrulandı. P316’nın günlükleri için iki kararı tekrar kontrol edildi. Diğer dört P316 konumu ayrı sözcüklerdir. Eski öneriler toplama eklenmedi. 148 konumun 78’i önceki arşivde. P23 (yerel kayıt) ile kesişim yok.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) ile karşılaştırılan 23 yazılış değişiklik dosyasında yok. Üstveri (yerel kayıt) anahtarları ve boşluk (yerel kayıt) sayıları kayıtlı yollarla karşılaştırıldı. Her fiziksel parçanın yüzeyi, sözlük kimliği ve sıra birleştirmesi denetlendi. Kesme yerleşimi LAYOUT için ayrı kök kimliği yok.
7. P12 şablonlarında (yerel kayıt) gün, günlük veya kaynak için ayrı eşleme yok. On hedefte on ikişer P15 seçeneği, üç kök gösterimi ve dört çekim biçimiyle eşleştirildi. Her birinin P21’de tam karşılığı var. Kök ve yapım yolu sabitken son ek kimliği değişiyor. Öneriler eğitim verisine aktarılmadı.
8. P316 hizalama taramasından (yerel kayıt) günlükler başlangıçları süzüldü. İç, CALIB, DEV ve IMST TRAIN’de bu başlangıç yok. BOUN TRAIN’de günlüklerdi ve günlükler bulundu. Tam günlükleri eşleşmesi yok. Bu işlem kayıtlı satırlarla sınırlı. Kapalı TEST açılmadı.

## Kayıtlı koşular

| Aşama | Rapor | Veri | Makbuz |
|---|---|---|
| P250 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |
| P252 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p252_agreement_gate/runs/20261215T041314634584Z/receipt.json) |
| P253 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p253_cok_context/runs/20261215T050239990404Z/receipt.json) |
| P254 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p254_cok_crossfit/runs/20261215T053740284876Z/receipt.json) |
| P255 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/receipt.json) |
| P259 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) |

Bütün yorumlar ajan taslağıdır. Yeni model çalıştırılmadı. Kayıtlı sonuçların ve çıktıların SHA-256 özetleri makbuzda saklandı.
