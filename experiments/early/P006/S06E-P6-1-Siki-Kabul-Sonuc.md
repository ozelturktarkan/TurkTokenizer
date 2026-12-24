# P6.1 — uyuşmazlık taşıyan analizin morfolojik ID olarak yayımlanmasını engelleme

9 Eylül 2026. Kullanıcının önceliği: kalan 61 uyuşmazlığı ele almadan doğruluk artırma çalışmasına geçmemek.

**Önceki P6'nın kabul ettiği 61 CALIB uyuşmazlığının tamamı artık BPE'ye gidiyor.** Bu sonuç analizleri düzeltmekle değil, morfolojik kabul alanını sert biçimde daraltmakla elde edildi. Referans etiketleri, P5 seçicisi, güven modeli ve olasılık eşiği değiştirilmedi. Desteklenmeyen analizler, doğru olsalar bile bu aşamada morfolojik ID olarak yayımlanmıyor.

## 61 kayıtta ne bulundu?

İç analiz ile kaynak referansı karşılaştırıldığında 47 tür, 3 lemma, 7 özellik ve 4 lemma+tür uyuşmazlığı var. Bunlar tek başına 61 yanlış kök–ek bölünmesini kanıtlamıyor. Özel ad/ortak ad, soru parçacığı/nota adı, ikileme türü, sözlükselleşmiş lemma ve iyelik/sayı gösterimi gibi ayrımlar bulunuyor. Bazı örneklerde kaynak etiketleme sözleşmesi de ayrıca incelenmeli.

[61 kaydın tek tek dökümü](S06E-P6-1-Kalan-61-Kayit.md), her kaydın eski analizini, referansını ve yeni BPE kararını gösterir. Tam cümle, özellikler ve alternatifler tanılama dosyasında (yerel kayıt) korunur. Referanslar üzerinde düzeltme veya silme yapılmadı.

## Kabul politikası

Mevcut P6 olasılık kapısı geçildikten sonra `P6.1-STRICT-FINITE-PATH-1` denetimi uygulanır:

1. Kök ve sonuç türü VERB, fiil biçimi Fin olmalı.
2. Aday üretimi tamamlanmış olmalı; bütün adaylar aynı eksiksiz analiz yolunu göstermeli.
3. İç analiz ile yayımlanacak görünümün lemması, türü ve özellikleri aynı olmalı.
4. Yol yalnız desteklenen olumsuzluk, zaman/kip, isteğe bağlı ek-fiil ve kişi dizisini içermeli. Türetim, çatı, yeterlilik ve desteklenmeyen diziler reddedilir.
5. Ek dizisinden çıkarılan zaman, kip, kişi ve sayı özellikleri iç analizle tam eşleşmeli.
6. Görünür bir zaman/kip eki bulunmalı; sıfır biçimli emir gibi yollar reddedilir.
7. Gerçekleşme izi ek kimlikleriyle eşleşmeli, adım adım yüzeyi üretmeli ve mevcut morfolojik kodlayıcıya yansıtılabilmeli.

Eksik veya tutarsız kanıt BPE'ye yönlenir. Çalışma zamanı referans, belge kimliği, hata etiketi veya 61 sözcüklük bir kara liste kullanmaz. Ret halinde kabul edilmiş analiz ve morfolojik ID yayımlanmaz. BPE metni kayıpsız kodlar; reddedilen analizin anlamını düzeltmez.

Bu kontroller yapısal tutarlılık sağlar; bağlamsal ve dilbilimsel doğruluğun kanıtı değildir. Aday üreticisinin aynı yanlış yolu üretmesi durumunda, görülmemiş bir örneğin bu kapıyı geçmesi mümkündür.

## Ölçülen sonuç ve kapsam kaybı

Tarihsel CALIB, 382 cümle / 2.266 sözcük:

| Ölçüt | P6 v0.1 | P6.1 / runtime v0.2 |
|---|---:|---:|
| Morfolojik kabul | 858 | 98 |
| Referansla uyumlu kabul | 795 | 98 |
| Referansı çözülen uyuşmaz kabul | 61 | 0 |
| Referansı çözülemeyen kabul | 2 | 0 |
| Morfoloji kapsamı | %37,86 | %4,32 |
| BPE sözcük | 1.403 | 2.163 |
| Referansla birebir hizalanamayan | 5 | 5 |
| Üretilen toplam ID | 7.701 | 8.085 |

Ek olarak reddedilen 760 kabulün 61'i uyuşmaz, 2'si referans-belirsiz, **697'si referansla uyumluydu**. Dolayısıyla sıfıra düşen uyuşmaz kabul sayısı, çok büyük bir morfoloji kapsamı kaybıyla birlikte değerlendirilmelidir. Kodlama devam eder; bu sözcükler BPE kimlikleri alır.

DEV'de 4.070 sözcükte kabul 1.421'den 102'ye düştü; 61 uyuşmaz kabul ve 3 referans-belirsiz kabul reddedildi. Referansla uyumlu 1.255 kabul de BPE'ye geçti. Sonuçta 102 uyumlu morfolojik kabul, 3.954 BPE sözcük ve 14 hizalanamayan sözcük var.

İki kümede toplam 6.336 sözcük: 200 MORPH, 6.117 BPE ve 19 birebir hizalanamayan kayıt. Önceden reddedilen hiçbir kayıt yeni morfolojik kabul almadı. Toplam ID sayısı 21.103'ten 22.220'ye çıktı. Model eşiği hâlâ `0.9452748613412489`, sözlük hâlâ 224.309 ID.

## Doğrulama ve geçerlilik sınırı

- 20 sözleşme testi geçti; alternatif yol, kişi çelişkisi, görünüm uyuşmazlığı, bozuk gerçekleşme izi ve eksik kanıtın reddi sınandı.
- 675 cümlede gerçek kodlama yeniden çalıştırıldı; bütün metinler eksiksiz geri döndü.
- 127 eski sorunlu kabulün tamamı reddedildi: CALIB 61+2, DEV 61+3. Reddedilen aralıklarda morfolojik ID sızıntısı sıfır.
- Beş canlı giriş doğrulandı. `Sen geldin mi?` içinde `geldin` MORPH, `mi` BPE; `Bak buzdolabına.` içindeki iki sözcük de BPE. URL, kod bloğu, emoji ve boşluklar kayıpsız korundu.
- Model ve eşik korunarak mevcut seçili giriş etkinleştirildi; kaynak hash'leri seçim kaydına bağlandı.

**DEV ve CALIB bu onarımın tanılamasında kullanıldı. Bu ölçüm tanılama sonrası regresyon kontrolüdür; bağımsız başarı testi değildir.** TEST açılmadı. Uyum ölçütü `native_features` (lemma, tür ve kaynakta belirtilen özellikler); tam morfem yoluna ait altın etiket yok. Yeni veride sıfır hata veya tam kök–ek doğruluğu iddiası yok.

## Kullanım ve kayıtlar

Mevcut giriş güncellendi:

```python
from s06e_p6 import load_selected
codec = load_selected()
encoded = codec.encode('Sen geldin mi?')
```

```powershell
python -X utf8 s06e_p6.py "Sen geldin mi?" --output p6-ornek.json
```

Runtime sürümü `S06E-P6-GuardedEmission-v0.2.0`. Eski P5 girişleri bu kapıyı içermez.

- [Kabul denetimi](admission_p6_1.py), [hibrit giriş](s06e_p6.py), protokol (yerel kayıt).
- [Etkin seçim](results_gate_p6/selection.json), 675 cümle ve canlı doğrulama (yerel kayıt), kayıt başına karar (yerel kayıt).
- Önceki P6 dosyalarının hash doğrulamalı kopyası (yerel kayıt), [önceki P6 sonucu](S06E-P6-Morfolojik-ID-Kabul-Kapisi-Sonuc.md).

Bu aşamada doğruluk veya kapsam artırma çalışmasına başlanmadı. Yeni analiz üretimi ya da dilbilimsel düzeltme yapılmadı; uyuşmazlık taşıyan mevcut kabullerin yayımlanması durduruldu.
