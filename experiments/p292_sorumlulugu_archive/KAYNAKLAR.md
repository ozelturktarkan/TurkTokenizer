# P292 · Kaynaklar ve doğrulama

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P291](../p291_sorumluluk_archive/SONUC.md)

## Kayıtlar

| Döküm | İçerik |
|---|---|
| Hedefler (yerel kayıt) | Dokuz ana TRAIN ve bir CALIB kaydı. Tam metin, kaynak anahtarı, A3 seçimi veya yakın adaylar, parça ID’leri ve ayrıca ajan yorumu. |
| Bağlam sözcükleri (yerel kayıt) | İlişkiyi anlamaya yarayan 28 konum. Sekizinde P21 hizalaması da kayıtlı. |
| Aynı belge (yerel kayıt) | 3.146.46/7 önceki cümle ve 3.166.15/18 aynı cümledeki “sorumsuzluğunu” karşılaştırması. İkinci adres bağlamda da yer alıyor. |
| BOUN (yerel kayıt) · Dış bağlam (yerel kayıt) | Altı tam yazılış, bir yazım kontrolü ve iki cümlede altı komşu sözcük. Kaynak satırları, özellikler ve bağlar korundu. |
| İnceleme (yerel kayıt) | Üç TRAIN ve iki BOUN etiketi için ayrı ajan önerileri. Kaynaklara uygulanmadı. |
| [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) | 52 ayrı adres. Bunların 33’ü P292’de eklenen bağlam sözcükleri. |

## Sayım ve eşleştirme

1. [P291 makbuzu](../p291_sorumluluk_archive/receipt.json), [Desen kayıtları](DESENLER.md), TRAIN (yerel kayıt), hizalama (yerel kayıt) ve dış etiketler (yerel kayıt) kullanıldı. Hedef yalnız “sorumluluğu” veya “sorumluluğunu” ile bütünüyle eşleşen yazılış. P291’de DEV için bu iki biçim yok. Ana adres cümle kimliği ve sıfır tabanlı sözcük dizininden, dış adres cümle kimliği ve sıfır tabanlı karakter konumundan oluşuyor. Arşivde vurgu konumu UTF-16 biriminde.
2. P15 ana TRAIN (yerel kayıt) satırı, etiketi, adayları ve tam cümlesi doğrulandı. Ana TRAIN’de sekiz “sorumluluğu” sözcüğünün her birinde aynı dört kaynak adayı var. P15 etiketinin sonundaki P3sg+Nom yerine Pnon+Acc taşıyan alternatif, aynı kök ve yapım adımlarıyla adaylar içinde tek tek doğrulandı. “Sorumluluğunu” için aynı kökte P2sg+Acc ve P3sg+Acc var. Kaynak ile ajan değerlendirmesi ayrı alanlarda tutuldu.
3. Belge ayrımı (yerel kayıt), tam (yerel kayıt) ve iç sayımlar (yerel kayıt) karşılaştırıldı. P21 açık listesi (yerel kayıt) yedi iç eğitim adresinde ROOT_POS_GAP ve tamamlanmış arama bildiriyor. Adresler kurtarma listesinde (yerel kayıt) bulunmuyor. Yedi kayıtta altı adayın yalnız en yakın üçü saklı. Tam hedefin eksikliği kayıtlı arama sonucuna dayanıyor. P21 üstverisinde (yerel kayıt) aynı cümlenin “sorumsuzluğunu” sözcüğü tam yoluyla mevcut.
4. İç hizalama (yerel kayıt) ve CALIB (yerel kayıt) seçimi, konum ve tam anahtarla eşleştirildi. P259 birimleri (yerel kayıt), [alan tanımları](../p259_unseen_forms/material.py), [özet](../p259_unseen_forms/runs/20261215T091030921930Z/result.json) ve [makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) üzerinden iç değerlendirmedeki iki konum incelendi. path_count kaynak yolu sıklığı, fit_path_count iç eğitim maskesindeki üstveri etiket sayısı, candidate_count konumdaki aday sayısı. P259 tekrar çalıştırılmadı.
5. Her fiziksel parçanın anahtarı kilitli ID tablosunda (yerel kayıt) bulundu. Parça yüzeylerinin UTF-8 baytları birleştirilerek sözcükle karşılaştırıldı. Bu işlem 21 yakın aday ve üç kayıtlı seçim için yapıldı. A2 kabulü ölçülmedi. P21 kilidi (yerel kayıt) değişmedi.
6. BOUN TRAIN (yerel kayıt) dosyasındaki satır numaraları, cümleler ve üst sözcükler doğrudan kontrol edildi. “sorumluğu” yalnız yazım denetiminde kaldı. IMST TRAIN (yerel kayıt) kaynağında bu iki yazılışa rastlanmadı. BOUN’daki durum ve bağımlılık bulguları ana TRAIN sayımından ayrı. İki kaynak arasında içerik bağımsızlığı varsayılmadı.

BOUN’da ess_42 cümlesinin 42625. satırında “sorumluluğu”, 42624. satırdaki “sorumluluğudur” yüzeyinin ilk alt parçasıdır. Bu alt satır ayrıca bir hedef olarak sayılmadı.

## Kapsam

Bağlam yorumları ajan taslağıdır. P21 seçimi bulunan üç konum geliştirme kaydıdır. Başarı tahmini yapılmadı. Makbuz kaynakların ve çıktıların SHA-256 özetlerini içerir.
