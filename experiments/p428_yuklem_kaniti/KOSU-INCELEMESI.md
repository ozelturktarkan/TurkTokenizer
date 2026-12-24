# P428 · Yüklem kanıtının koşu incelemesi

18 Aralık 2026 · Ana TRAIN · Ajan değerlendirmesi · Koşu sonucu (yerel kayıt) · 29 satırlık tablo (yerel kayıt) · Aday izleri (yerel kayıt)

**Bağlam denetimi iki kuşkulu yüklem dayanağını ayırırken “seçin”, “açıklar” ve “istiyorum” desteğini korudu.** P427’de askıdaki 22 bağlantının 20’si askıda kaldı. Diğer ikisi son yüklem desteğini kaybedince önceki yedi açık varsayıma eklendi. Dokuz açık bağlantının dışında bir kaynak kontrolü var.

## Aynı 29 bağlantıdaki karşılaştırma

P427’nin beş konumluk aralığı ve durma noktaları sabit kaldı. İlk iki sayısal sütun yüklem kanıtı olarak kullanılabilen çözümleme yollarını ve bu yolların bulunduğu sözcük konumlarını sayar. Bir bağlantının birkaç dayanağı olabilir.

| Yöntem | Yol / 41 | Konum / 26 | Askı / 29 | Açık / 29 | Ön beklentiyle uyum / 8 |
|---|---:|---:|---:|---:|---:|
| P427 başlangıcı | 41 | 26 | 22 | 7 | 3 |
| KABA | 30 | 19 | 18 | 11 | 6 |
| EMIR | 40 | 25 | 21 | 8 | 4 |
| COGUL | 36 | 22 | 21 | 8 | 7 |
| BAGLAM | 35 | 21 | 20 | 9 | 8 |

**BAGLAM’ı sonraki geliştirme karşılaştırmasının başlangıcı olarak öneriyorum.** KABA, “veri hücresi seçin”deki gerçek talimatı ve “değişkenleri ve seçenekleri açıklar”daki yüklem desteğini de kaybetti. BAGLAM iki desteği de korudu. “Açıklar” için açıkla- yolunun yanı sıra üç başka çekimli yol hâlâ mevcut. Bu ölçüm hangi kökün seçileceğini belirlemiyor.

Sekiz beklenti altı cümle için önceden yazılmış (yerel kayıt) ajan yorumudur. Bu örnekler kurallar geliştirilirken görüldü. Sekizinde de uyum görülmesi bağımsız doğruluk ölçümü sayılmaz.

## Altı yolun etkisi

Beş konumun her birinde o konumdaki bütün çekimli dayanaklar zayıfladı. Kısmi yol kaybıyla birlikte aynı konumda başka bir çekimli yolun korunduğu örnek çıkmadı. P21 adayları aynen duruyor.

| Adres | Konum | Zayıflayan yol | Bağlantıya etkisi |
|---|---|---:|---|
| 2.1.6422/5 | geçiş yapmak **için** | 1 | İkinci “için”de ilgeç adayı ve hemen önce yalnız mastar yolu var. İç- fiilinin çoğul emri tek dayanak olduğu için ilk “için → sertifikaları” bağı askıdan çıktı. |
| 3.321.29/22 | mimarın sunduğu **projeler** | 1 | “Sunduğu” sıfat-fiil adayı, “projeler”de aynı gövdeli çoğul ad yolu var. “Mimarın” kişi uyumu da izde kayıtlı. “İçin → altı” bağı askıdan çıktı. |
| 3.5.159/4 | bazı **şeyler** yapmak istiyorum | 1 | “Bazı” niteleyici olabiliyor. “Şeyler” dayanak olmaktan çıktı. Başka bir konumdaki “istiyorum” desteği sürdüğü için bağ askıda kaldı. |
| 2.1.6543/9 | olan **işlemler** veya diğer **görevler** | 1 + 2 | “Olan” ve “diğer” çoğul ad yorumlarını destekliyor. “Görevler” için gör- ve görev kökenli iki çekimli yol zayıfladı. Sol destek P427’de de eksikti, bağ açık kaldı. |

[Değişim kaydında](kosu_incelemesi.json) konum ve bağlantı ayrı izlenebilir. Dört bağlantıda kanıt değişti. Yalnız ikisinde askı kararı değişti. Bu iki örnekte ilgeç yorumu hâlâ makul. Askıdan çıkmaları ilgi–iyelik ilişkisinin doğrulandığı anlamına gelmiyor.

## Genel toplam ve açık bağlantılar

P425’ten 15 ve P426’dan 98 askı korundu. BAGLAM ile 20 askı eklendi. Böylece 143 bağlantının **133’ü koşullu hesapta askıda**. Geriye dokuz açık bağlantı ve ayrı tutulan 3.149.36/1 “Bunu için” kaynak kaydı kalıyor. P424’teki eşgüdüm engeli sürüyor.

| Açık kalma nedeni | Sayı | Sol uç adresleri |
|---|---:|---|
| Noktalama sınırı | 3 | 2.1.213/11, 2.1.902/3, 3.244.15/12 |
| Beş konum içinde çekimli fiil bulunmadı | 3 | 2.1.505/7, 2.1.4082/4, 2.1.5225/3 |
| Sol öbek desteği eksik | 1 | 2.1.6543/9 |
| Son yüklem dayanağı zayıfladı | 2 | 2.1.6422/5, 3.321.29/22 |

29 bağlantı 28 farklı içerikte ve sekiz belgede. 2.1 belgesinde 22 bağın 15’i, diğer yedi belgede yedi bağın beşi askıda. 2.1.4382/7 ile 2.1.4987/7 aynı metni ve kararı taşıyor. 20 askı 19 farklı içerikten geliyor.

## P429 önerisi

Aynı 29 bağlantıda sağdaki sözcüğün gerçekten iyelikli bir ad başı olup olamayacağını topluca sınayalım. P427’nin işaretlediği beş örneğin dördü P428’de hâlâ askıda. “Aynı birim”, “bazı şeyler”, “yeni bir kampanya” ve “bunu yaptı” kesitlerinde sağ taraftaki belirtme desteği sırasıyla ayn, baz, yen ve bun köklerinden geliyor. “Altı ünlü mimar” kesitinde de alt kökenli çözümlemenin yanında sayı okuması var. Bu son bağ P428’de yüklem desteğini kaybetti.

Sıfat, belirleyici, sayı ve adıl yollarını komşu sözcüklerle sınayalım. “Veri hücresi”, “normal dağılımı” ve iki “beni” örneğini karşılaştırma için koruyalım. Önerilen başın uygunluğunu ve ilgeç yorumuna gelen desteği ayrı raporlayalım. P428’in yüklem izlerini ve pencereyi sabit tutalım.

## Kayıt denetimi

[Koşu makbuzu](runs/20261218T003224277151Z/receipt.json) 25 yapısal sınamanın geçtiğini gösteriyor. [Denetim betiği](kosu_denetimi.py) deney modüllerini çağırmadan 260 kaynak, 13 paket dosyası ve altı koşu çıktısının SHA-256 değerlerini, 29 adresi, 26 konumu, yol izlerini ve beş yöntemin sayımlarını karşılaştırır. [İnceleme makbuzu](kosu_inceleme_makbuzu.json) ayrıca saklandı.

Önceki dört örnek, iki doğal ve beş kurma kontrol ile P417’nin üç yazım ve 52 aday eksikliği kaydı aynen taşındı. Yeniden puanlanmadılar. Koşu tekrarlanmadı. P21 ve modeller değişmedi. Eğitim yapılmadı, kapalı TEST açılmadı.
