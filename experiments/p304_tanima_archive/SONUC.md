# P304 · “tanıma” ve “Tanıma” için bağlam incelemesi

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**14 konumun tamamında “tanı-” eyleminin -ma ile adlaşmasını öneriyorum.** Küçük harfli dokuz konumun sekizinde yeni düzeltme var. 1.10.54/6 için P303’ün önerisi korunuyor. Beş büyük harfli konumda mevcut etiket bağlamla uyumlu.

| Yazılış | TRAIN konumu | P15 kaynak yolu | Yeni öneri | P303’ten | Korunan kaynak |
|---|---:|---|---:|---:|---:|
| tanıma | 9 | tanım + CASE_DAT | 8 | 1 | 0 |
| Tanıma | 5 | tanı + VN_MA | 0 | 0 | 5 |
| **Toplam** | **14** | | **8** | **1** | **5** |

Öneriler beş belgedeki 14 farklı cümleye dayanan ajan taslakları. P15 kaynak etiketleri ve P21 değişmedi. Dokuz konum aynı teknik belgeden geliyor. Büyük harfli beş örneğin tümünde “Konuşma Tanıma” geçiyor. Kaynak etiketleri bu örneklemde yazım biçimine göre eksiksiz ayrılıyor. Bunun nedenini yalnız bu veriden belirleyemiyoruz.

## Aynı cümlede iki farklı etiket

> Fazladan el yazısı örneği vermek el yazısı **tanımayı** iyileştirmezse, el yazısı **tanıma** kişiselleştirme bilgilerinizi silmeyi tercih edebilirsiniz.

2.1.4286/7 adresinde kaynak “tanı + ma + yı” yolunu vermiş. İyileştirilecek işlem, el yazısını tanıma. Aynı cümlenin devamında, 2.1.4286/12 adresinde aynı işlem adı daha uzun bir öbeğin içinde geçiyor. Kaynak bu kez “tanım + a” diyor. İkinci sözcükte de **tanı + ma** okuması öbeğin anlamını koruyor. [Desen kayıtları](DESENLER.md).

## Dört bağlam grubu

| Grup | Konum | Ayırıcı kanıt |
|---|---:|---|
| [Desen kayıtları](DESENLER.md) | 4 | Fırsat, zevk, şeref ve istek adlarına bağlanıyor. Üç cümlede tanınan kişi nesne olarak yazılmış. |
| [Desen kayıtları](DESENLER.md) | 4 | Üç el yazısı örneği ile sesleri tanıma doğruluğu, bir işlemi adlandırıyor. |
| [Desen kayıtları](DESENLER.md) | 5 | Aynı özellik adı özne olarak, komutları nitelerken veya “ile” ve “için” sözleriyle kullanılıyor. |
| [Desen kayıtları](DESENLER.md) | 1 | “TÜRKİYE’yi ya eksik tanıma ya da tanımama” iki seçeneği ortak nesneyle sıralıyor. |

Son örnekte “eksik tanıma” biçiminde yalnız adlaşma eki var. “Tanımama” ise **tanı + ma + ma**. İlk ek olumsuzluk, ikincisi adlaşma bildiriyor. Böylece “tanıma” ile olumsuz emir aynı yazılışı taşısa da bu cümlenin yapısı adlaşmayı destekliyor.

## Başka okumalara ne zaman ihtiyaç var?

[Desen kayıtları](DESENLER.md) örneğinde “tanım” bir ad. “Tanımına” biçiminde iyelik ve yönelme var. “Çevreyi tanımaya çalıştım” örneğinde ise yönelme adlaşmadan sonra geliyor. Bu karşılaştırmalardan, “tanım + a” yolunun başka cümlelerde elenmesi gerektiği sonucu çıkmıyor.

[Desen kayıtları](DESENLER.md) doğrudan olumsuz emir örnekleri. Ana 14 konumda böyle bir buyruk bulmadım. Örneğin “Konuşma Tanıma için kullandığınız mikrofonu çift tıklatın” yönergesinde emir “tıklatın” üzerinde.

## Aday kapsamı ile seçim

- **14 ana konumda** P15 ve P21 aynı beşer alternatifi sunuyor. P21’de adlaşma, olumsuz emir, “tanım” adının yönelmesi ve iki ayrı iyelikli ad yolu var. Önerilen kanonik anahtar tanı/VERB + VN_MA → NOUN. [Desen kayıtları](DESENLER.md) küçük harfle 59091 ve 223150, büyük harfle 59089 ve 223150 kimliklerini gösteriyor.
- **Yedi ekli karşılaştırmada** P21’in kaynak taramasında aday sayısı sıfır. Beş “Tanıma’yı”, bir “Tanıma’da” ve bir “Tanıma’nın” için NO_NATIVE_PATH kaydı var. [Desen kayıtları](DESENLER.md) ana sayıma ve seçici hatalarına eklenmedi. Kesme işaretiyle birlikte durum eki ve kaynak gösterimi de değiştiğinden nedenini tek bir etkene bağlamadım.
- **14 hedefin tamamı iç eğitimde.** İç değerlendirme, CALIB, DEV, BOUN TRAIN ve IMST TRAIN içinde aynı tam yazılış bulunmadı. [Desen kayıtları](DESENLER.md) yalnız karşılaştırma sunuyor. Ana hedeflerde seçicinin hangi yolu seçeceğini bu kayıtlardan çıkaramayız.

## Arşiv ve devam

P304’te işaretlenen 136 konumun 20’si arşivde vardı. 116 yeni adresle toplam **25.013 kayıt ve 209 kart** oldu. D200–D209 bu incelemeye ait. Deney veya eğitim başlatılmadı. Kapalı TEST açılmadı. Yeni bir bağımsız başarı ölçümü yapılmadı.

**P305 önerisi** [Desen kayıtları](DESENLER.md) konumunda adlaşma ile olumsuz emri karşılaştırmak. P15 altısında da “tanımla + olumsuzluk + emir” vermiş. “Tanımlama becerisi” ile “tanımlama bilgileri” ve kısa yönergelerin aynı biçimde etiketlenmesi özellikle incelenmeye değer. Bu altı kayıt P304 düzeltmelerine dahil edilmedi.
