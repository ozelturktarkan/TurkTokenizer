# P412 · Kaynaklar ve doğrulama

[Sonuç](SONUC.md) · [İki cümle](SENTEZ.md) · Sayımlar (yerel kayıt) · [Özet](summary.json) · [Makbuz](receipt.json)

P411’in devam listesi (yerel kayıt) ile P312’deki iki karar (yerel kayıt) eşleşti. P411’in karşılaştırma kayıtlarında da yer alan iki hedef, o aşamanın 52 ana adresiyle kesişmiyor.

| Adres | P8 satırı | P15 kaydı | P21 boşluk satırı | Son aday |
|---|---:|---:|---:|---:|
| 2.1.5323/1 | 192935 | 12517 | 4148 | 1 |
| 2.1.5387/1 | 193859 | 12581 | 4149 | 1 |

P8 TRAIN (yerel kayıt) ve P15 TRAIN (yerel kayıt) yazımları, ilk etiketler ve tekilleştirilmiş seçenekler kaynak izlerine (yerel kayıt) işlendi. P411’deki 18 bağlam adresi iki tam cümlenin 34 konumu (yerel kayıt) içinde. Yalın araç adı ve rol adı için iki ek cümle (yerel kayıt) 34 konum daha sağladı. 68 adresin 46’sı önceki arşivde vardı. [Desen kayıtları](DESENLER.md) 81.643 arama kaydı ve 1.289 kart var.

İnceleme (yerel kayıt) ve sentez (yerel kayıt) P312 kararlarını koruyor. Bağlar dosyasında (yerel kayıt) sözcük indisleri sıfırdan başlıyor, karakter aralıklarında bitiş dahil edilmiyor. “Okumasını” için kayıtlı yol ve tam eğitim sıklığı, “kullandığı” için eğitim üstverisi ilgili etiketi destekliyor.

## Sözlük ve adaylar

P312’nin 20 önbellek kaydı (yerel kayıt) P11 eğitim dosyasındaki satırlarla karşılaştırıldı. Bu yazımlar için P21 fark kaydı yok. Adaylar (yerel kayıt) ve yol kanıtları (yerel kayıt) iki ROOT_GAP satırını koruyor. Tek yolun parçaları 239244, 224069, kesme, 223551. Kesme bir yerleşim parçası. İki dış ekin karşılığında POSS_3_SING ve CASE_GEN var. Kaynakta V_AGENT türetimi ve son tür NOUN, mevcut yolda son tür PROPN.

Okuyucu sözlük maddesinin (yerel kayıt) 113. satırına bağlanan üç fiziksel yol (yerel kayıt) doğrulandı.

| Örnek | Okuyucu parçasının kimliği | Kayıt |
|---|---:|---|
| Ekran Okuyucusu | 6619 | Ortak ad yolu. Kaynağın seçtiği türetimli yol ayrıca mevcut. |
| Okuyucu’yu | 297279 | ROOT_NAME üzerinden belirtme alan rol adı |
| Ekran Okuyucusu’nun | 239244 | INFLECTED_TITLE üzerinden iyelik ve ilgi alan araç adı |

Yalın araç adında kaynakla eşleşen yol 38507, 224315, 224069. [Desen kayıtları](DESENLER.md) hem oku + yucu hem okuyucu yolu var. Sekizinde sonraki ek kimlikleri aynı, yedisinde sonraki ek yok. Bu yolların P21 tarafından seçildiğine ilişkin çıkarım yapılmadı.

P312’deki 25 ilgi örneğinin (yerel kayıt) 23’ü NO_NATIVE_PATH, ikisi ROOT_GAP. P411’in dokuz ilgi örneği (yerel kayıt) bu 23 konumun içinde. Karşılaştırma kayıtları (yerel kayıt), sözlük parçaları (yerel kayıt), eğitim izleri (yerel kayıt), geçmiş (yerel kayıt) ve boş seçim dosyası (yerel kayıt) ayrı saklandı.

[İnceleme planı](plan.json) 13 sabit adresi ve iki ek adresi birleştiriyor. P413 listesi (yerel kayıt) on eski konum ve 136 bağlam adresi içeriyor. P412’de bu kararlar açık kaldı. Deney ve eğitim başlatılmadı. CALIB, DEV ve kapalı TEST açılmadı.
