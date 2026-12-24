# P312 · İki “Ekran Okuyucusu’nun” örneği

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Ayrıntılı okuma](DESENLER.md) · Kararlar (yerel kayıt) · Kök karşılaştırması (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**İki kaynak etiketini de korumayı öneriyorum.** İki cümlede de Ekran Okuyucusu, yan cümledeki eylemi yapan program. Aynı belgedeki kesmesiz “Ekran Okuyucusu” örneği de kaynağın **oku + yucu + su** ayrımını destekliyor.

| TRAIN konumu | Bağlantı | Görev |
|---|---|---|
| 2.1.5323/1 | Ekran Okuyucusu’nun … okuma**sı**nı | Ekrandaki bilgileri program okuyor. “Okumasını” sözcüğünün sonundaki -nı bütün okuma olayını “sağlayabilir”e bağlıyor. |
| 2.1.5387/1 | Ekran Okuyucusu’nun kullan**dığı** sesin … | Program sesi kullanıyor. “Kullandığı” sıfat-fiili “ses” adını niteliyor. “Sesin” ayrı bir ilgi bağıyla “hızını, şiddetini veya aralığını” ögelerine bağlanıyor. |

## Uyuşmazlık nerede?

- **Kaynak** · `oku/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN` yolunu bekliyor. Yüzey yorumu **Oku + yucu + su + nun**. Özgün etikette türetimden sonra özel ad bilgisi de var.
- **P21** · Kayıtlı tek yol `okuyucu/PROPN + POSS_3_SING + CASE_GEN → PROPN`. Fiziksel parçalar **Okuyucu + su + ’ + nun**. Bu okuma P8’deki üç seçenekten (yerel kayıt) biri. Diğer ikisi türetimli okumada `Prop` etiketinin sırasını değiştiriyor.

İyelik **-su** ve ilgi **-nun** iki gösterimde ortak. Kök, türetim ve son sözcük türü farklı. Her iki adreste de beklenen yol adaylar arasında bulunmadığı için P21 **ROOT_GAP** kaydetmiş. Bunlar P309’dan bilinen iki kayıt. Yeni düzeltme veya A2/A3 hatası sayılmadı.

## Aynı adı kesmesiz gördüğümüzde

> Evet , Ekran Okuyucusu ve diğer programlar … sesli okuyabilirler .

[Desen kayıtları](DESENLER.md) konumunda ilgi eki yok, **-su** duruyor. P21’in üç yolundan biri kaynağın `oku + yucu + su` ayrımıyla uyuşuyor. Bir diğerinde `okuyucu + su` var. Üçüncü yol aynı harfleri farklı bir türetimle açıklıyor. Bu karşılaştırma adayın sunulup sunulmadığını gösteriyor. Kayıtlı bir model seçimi değerlendirilmedi.

## Sözlük çalışması için çıkarım

TRAIN’deki 18 okuyucu aile kaydının [Desen kayıtları](DESENLER.md) hem **oku + yucu** hem **okuyucu** adı sunuluyor. Kaynak 15’inde de fiilden türetimi seçmiş. Sekizinde sonraki eklerin kimlikleri birebir aynı. Yedisinde iki yol da ek almadan bitiyor.

Gelecekte sözlük maddesi **okuyucu**, türetim ilişkisi **oku + yucu**, araç adı **Ekran Okuyucusu** olarak ayrı alanlarda tutulabilir. BOUN TRAIN’de iki kayıtta `lemma=okuyucu` ile `DerivedFrom=oku` birlikte bulunuyor. Bu kayıtlar sözlük gösterimi için örnek. İki hedef cümlenin doğruluğuna bağımsız kanıt sağlamıyor.

Arşivde 26.322 adres ve 289 kart var. 110 TRAIN adresinden 71’i yeni. Bu inceleme geliştirme amaçlı ajan taslağıdır. P21, kaynaklar ve eğitim verisi değişmedi. Kapalı TEST açılmadı. Yeni deney çalıştırılmadı.

## P313 önerisi

[Desen kayıtları](DESENLER.md) inceleyelim. “Kapanma Olayı Görüntüleyicisi” geçen tek kaydı ayrı karşılaştırma olarak kullanalım. Özellikle üç **-nde** ve iki **-ndeki** biçiminin cümlede neye bağlandığına bakalım.
