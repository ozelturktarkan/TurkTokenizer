# P169 — TRAIN iyelik–belirtme kanıt pilotu

Durum: COMPLETE

P21/P168 puanları ve A2 değişmedi. Bu bir kanıt ölçümüdür; seçim/kabul kazanımı değildir.
Temiz = kaynak bütünlüğü denetlenmiş, bilinen şüpheli belgeler ve tam bağlam örtüşmeleri dışlanmış. İnsan doğruluğu garantisi yok.

| Ölçüm | TRAIN | TRAIN iç doğrulama |
|---|---:|---:|
| Önbellekten okunan hedef | 4081 | 477 |
| Dar aday çifti olan hedef | 258 | 35 |
| Referansın çiftte bulunduğu karşıt | 190 | 27 |
| Referansı destekleyen kanıt | 0 | 0 |
| Referansa ters kanıt | 0 | 0 |
| Kararsız karşıt | 190 | 27 |
| Referansı çift dışında kalan karşıt | 68 | 8 |
| İki adaylı tanısal tercih | 0 | 0 |

Sonuç: NO_TWO_SIDED_SUPPORT_IN_REUSED_SAMPLE
Toplam süre: 10.94 saniye. CPU; eğitim, indirme, GPU ve API yok.
104 kontrol + iki radikal + tilki + altı A2 kazanımı: kayıt hash ve dar kural kapsamı denetimi geçti. Canlı regresyon yeniden çalıştırılmadı.
İç doğrulama ayrı TRAIN belgeleridir; P162 seçiminde önceden kullanıldı, bağımsız test değildir.
G1 basit cümle varsayımıdır; fiilin sözcüksel istemi ve anlamı kanıtlanmaz. Destek tek başına doğru seçim garantisi değildir.
Tam kayıtlar: train-evidence.jsonl.gz / heldout-evidence.jsonl.gz. İnceleme kuyruğu: review-queue.json.
Sıfır destek veya çelişki teknik hata sayılmaz; otomatik kural genişletme, eşik arama veya yeniden koşu yok.
