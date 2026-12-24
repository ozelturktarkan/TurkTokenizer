# P8: uygulanan mimari ve ölçülen sonuç

**Yeni çekirdek kuruldu ve eğitildi; %90+ doğru morfolojik kapsam hedefi henüz tamamlanmadı.** Eski puan katmanlarının üzerine yeni bir bonus eklemek yerine, işlevsel kök–ek yolunu tek hedef yapan bir seçici, gerçek gramer geçişi denetimi ve bu hattın kendi risk modeli oluşturuldu. [Mimari gerekçe ve yol haritası](S06E-P8-Mimari-Cozum-ve-Yol-Haritasi.md).

## Asıl bulgu

Doğru adayın bulunduğu sözcüklerde son seçici %97,62 uyum sağlıyor. Fakat referansla uyumlu adayın bulunma oranı %88,31. Dolayısıyla yalnız seçim puanını veya kabul eşiğini değiştirmek %90 doğru morfolojik kapsamı sağlayamıyor. Bir sonraki ağırlık, **aday üretimi ile referans/yol temsilinin uyumunda** olmalı.

Bu, bütün eksiklerin gerçek dilbilgisi hatası olduğu anlamına gelmez: farklı kök/türetim gelenekleri ve kaynak etiket hataları da ayrıştırılmalıdır. Etiketler otomatik değiştirilmedi.

## Aynı yeni DEV üzerinde karşılaştırma

36 belge; 23.478 sözcük; 23.299 etiketli, 179 kaynak etiketi belirsiz. Noktalama dışarıda; sayılar, özel adlar ve çözülemeyen sözcükler genel paydada kalıyor. Bu küme önceki 2.266 sözcüklük UD kümesi değil. Ölçüt, ortak işlevsel kök–ek yolu uyumu; ham sınır veya kayıt ID doğruluğunun insan doğrulamalı ölçümü değil.

| Model ve aday kümesi | Etiketli sözcükte işlevsel yol uyumu |
|---|---:|
| TRAIN sıklık tabanı, kaynak adayları | %94,75 |
| İlk P8 bağlam modeli, kaynak adayları | %97,58 |
| Aynı model, kendi motorumuzun ilk P8 eşlemesi | %79,11 |
| Aynı model, tür geçişi doğrulanmış kendi adaylarımız | %79,19 |
| **Kendi adaylarımızla eğitilen son model, aynı doğrulanmış adaylar** | **%86,21** |

Son iki satır aynı aday sağlayıcısını kullanır. Birebir karşılaştırmada **1.696 düzeltme, 60 gerileme; net 1.636 daha fazla uyumlu seçim** var. Bütün değişen örnekler eşli karşılaştırmada (yerel kayıt). Kaynak adaylarında görülen %97,58, tokenizer'ın genel başarısı gibi sunulmadı.

Son modelin CALIB etiketli yol uyumu %87,03. Yeni DEV'de 2.723 kayıt için uyumlu aday/eşleme yok; 490 kayıtta doğru aday mevcutken yanlış seçim var. Kabulden önce 20.040 doğru seçim mevcut ID sözlüğüne aktarılabiliyor: bütün sözcüklerin %85,36'si.

## Kabul ve BPE

Risk modeli CALIB'in bir belge grubunda öğrenildi; eşik ayrı belge grubunda seçildi. Eşik grubunda 11.681 sözcükten 9.211 kabul, 9.119 uyumlu ve 92 uyuşmaz sonuç verdi. Bu eşik seçimi sonucudur, bağımsız son test değildir.

Sabit eşik yeni DEV'de:

| Ölçü | Sonuç |
|---|---:|
| Morfolojiye kabul | 18.112 / 23.478 — %77,14 |
| Referansla uyumlu morfolojik kabul | 17.918 |
| Kabul içindeki uyuşmazlık | 192 |
| Kabul edilmiş, kaynak etiketi belirsiz | 2 |
| **Bütün sözcüklerde doğru morfolojik kapsam** | **%76,32** |
| Kabul içindeki gözlenen uyum | %98,93 |
| BPE | 5.366 — %22,86 |

Deneyde eşik seçimi için kullanılan %99 gözlenen uyum noktası yeni DEV'de tutmadı. Eşik DEV sonucuna bakılarak yeniden ayarlanmadı. P8 **deneysel** kaldı; seçili P6 değişmedi. Bu sonuçları “yanlış bölümleme yapmayan model” diye adlandırmak doğru olmaz. Sigmoid risk puanı kalibre edilmiş doğruluk olasılığı olarak yayımlanmıyor; `calibrated_probability` boş.

## Gerçekten uygulanan değişiklikler

- Kök, kök türü, sıralı türetim/çekim olayları ve dış morfolojik tür aynı hipotezde tutuluyor. Zaman ve çatı sırası korunuyor; iyelik kişisi ile yüklem kişisi ayrılıyor.
- Her aday yorumu motorun gerçek geçiş/bağlam fonksiyonlarıyla tekrar doğrulanıyor. İlk P8 ara eşleyicisindeki serbest çıktı türü birleşimleri kaldırıldı. 74.967 farklı yüzeyde 27.403 gerçekleştirilemez **yorum** çıkarıldı; hiçbir sözcük bütün adaylarını kaybetmedi. Bu sayı eski R5'in yanlış yerel analiz sayısı değildir.
- 912 açık sözlük bileşiğinin bileşenleri ve kökteki iyeliği bağlandı. `cezaevine`, `kitabevinde`, `zeytinyağından` yolları ve iki farklı apostrof türü doğrulandı. Bileşik çoğulunun bütün gövde değişimleri veya çok sözcüklü bileşikler tamamlanmış değil.
- 27.512 TRAIN cümlesi / 306.349 sözcükten 192.730 gerçek karşıt örnek ve 832.545 aday satırında yeni model eğitildi. Eksik 30.977 pozitif aday ayrı sayıldı; sahte doğru aday eklenmedi. Eski UA/AB04/lexical-head puanları bu yeni seçicinin girdisi değil.
- Morfolojik kabul ve BPE aynı kayıpsız kodlayıcıda birleştirildi. Seçilen yol ID'ye aktarılamazsa başka bir anlamsal aday sessizce seçilmiyor. Ret durumunda yalnız ham baytlardan BPE ID'leri üretiliyor.

L-BFGS-B önceden belirlenen 100 iterasyon sınırında durdu; tam yakınsama bildirmedi. Son amaç değeri 1,2529681 → 0,0215615; ağırlıklar sonlu. Değerlendirmeden sonra ilave iterasyon veya hiperparametre araması yapılmadı.

## Doğrulama ve kullanım

14 sözleşme testi geçti. 81 canlı metin, bütün bayt değerleri, UTF-8/offset, kod/URL koruması ve reddedilen yollarda morfolojik ID sızıntısı kontrol edildi. Son modelin DEV+CALIB değerlendirmesinde 51.343 sözcük geri dönüşü geçti. Serileştirilmiş güven modeliyle yeni DEV'deki bütün kararlar tekrar aynı çıktı. Bunlar morfolojik anlam doğruluğu testleriyle karıştırılmamalı.

224.309 eski sözlük ID'si korundu. Eski seçili P6 hâlâ yükleniyor ve metni geri kuruyor. Doğrulama kaydı (yerel kayıt), [yayına geçmeme kararı](results_architecture_p8/selection.json).

```powershell
python -X utf8 s06e_p8.py "Cezaevine gittim. Kitabı okudum." --compact
```

Python girişi `from s06e_p8 import Tokenizer`; `encode`, `decode` ve `analyze_sentence` var. `proposal` yalnız tanı alanıdır; kabul edilen yol `accepted_path` alanındadır. Model, veri ve sonuçlar yerel projede; dış hizmete metin gönderilmez.

## Sonraki somut iş listesi

Sabit 512 TRAIN cümlesindeki sıra aday eksikliği listesinde (yerel kayıt). 210 opak/aday bulunmayan kayıt; 124 kök türü/etiket geleneği; 101 kök/sözlükselleşme; 100 yol/eşleme; 15 desteklenmeyen kaynak etiketi; 5 ID yüzey çeşidi; 32 belirsiz etiket var. 4.957 kayıt doğru ve kodlanabilir aday içeriyor. Bu sınıflar otomatik hata hükümleri değil, inceleme kuyrukları.

Bir sonraki mimari adım bu boşlukları çözmek ve **değişen aday sağlayıcısıyla seçici ve güven modelini birlikte yeniden eğitmek**. İnsan doğrulamalı ham sınır/ID verisi olmadan genel sıfır hata iddiası kurulmayacak. [Tam yol haritası](S06E-P8-Mimari-Cozum-ve-Yol-Haritasi.md).
