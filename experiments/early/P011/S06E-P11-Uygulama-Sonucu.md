# P11 uygulama sonucu

Sözlük köklerinin özel ad okumaları ve ekten sonraki kesme sınırları uygulandı. Tüm adaylar yeniden üretildi; seçici sıfırdan, güven kapısı yeni seçici kararlarıyla yeniden eğitildi. P11 ayrı deneysel girişten çalışıyor. %90 doğru morfolojik kabul hedefi henüz sağlanmadı.

## P10M ile aynı ölçüm

Kaynak işlevsel yol eşlemesi iki sürümde aynıdır. 23478 sözcük, 23299 çözümlenmiş ve 179 belirsiz kaynak etiketi kullanıldı. DEV geliştirme verisidir; kapalı bölüm açılmadı.

| Ölçü | P10M | P11 |
|---|---:|---:|
| Referans adayına erişim | 21287 | 21555 |
| Kapıdan önce seçilen uyumlu yol | 20752 | 20971 |
| Morfolojiye kabul | 18982 | 19034 |
| Doğru MORPH kapsamı | 18788 / %80,02 | 18864 / %80,35 |
| Kabul edilen uyuşmazlık | 192 | 168 |
| Kabul edilen belirsiz etiket | 2 | 2 |
| BPE sözcüğü | 4496 | 4444 |
| Kabul içi referans uyumu | %98,98 | %99,11 |

Seçim karşılaştırmasında 267 düzelen, 48 gerileyen sözcük var. Bireysel seçim ve kabul değişiklikleri `paired-comparison.json` içinde korunuyor.

## Gerçek cümle girişi

Her iki gerçek tokenizer aynı 1985 DEV cümlesinde çalıştırıldı. Kaynak sözcükler tek boşlukla birleştirildi; özgün boşluklar bilinmiyor. Metin ayırma, bağlam, sıralama, kapı ve ID üretimi gerçek çalışma yolundan geçti. Önbellekte olmayan alt parçalar canlı analiz edildi.

| Canlı sonuç | P10M | P11 |
|---|---:|---:|
| Doğru MORPH | 18789 / %80,03 | 18865 / %80,35 |
| Kabul edilen uyuşmazlık / belirsiz | 193 / 2 | 171 / 2 |
| Birden fazla parçaya ayrılan kaynak sözcüğü | 110 | 110 |

Parçalanan kaynak sözcükler doğru MORPH toplamına eklenmez. Canlı doğru kabul farkı +76, uyuşmazlık farkı -22. P11'in hem doğru kabulü koruyup/artırdığı hem uyuşmazlık ve belirsiz kabul sayılarını artırmadığı koşul: `True`. Bu bir bağımsız genel doğruluk kanıtı veya otomatik sürüm terfisi değildir.

## A1 ve eğitim

Sabit 512 TRAIN cümlesinde aday erişimi 5146 → 5203: 57 kazanım, 0 kayıp. Kaynak eşleme değişikliği 0. Bunlar referans uyumlarıdır; tüm referanslar insan doğrulamalı değildir. Örneğin `Vinci'nin` için kaynağın `vinç+P3sg+Gen` okuması yabancı adın bağlamıyla uyuşmayabilir. Bu tür kazanımları bağımsız gerçek bölümleme doğrulaması olarak saymıyoruz; veriyi bu turda sessizce düzeltmedik.

İsim/sıfatın ortak okuması korunur; büyük harf ayrı PROPN adayı için kanıttır. Bilinmeyen sözcüğe uydurma kök atanmaz. `Bankası'ndaki`, `Kulübü'nün`, `Klasörüm'ün`, `Ayarları'nda`, `Omzu'ndaki` gibi ekli başlıklarda kesme gerçek kök/çoğul/iyelik sınırına yerleştirilir. Ek ortasındaki kesme ve durum ekinden sonraki kesme bu yeni kuralla kabul edilmez. Ham yazım ve ek kayıtları korunur.

TRAIN 27512 cümle / 306349 sözcük; eksik pozitif 18810. Eksik kaynak yolu aday listesine eklenmedi. Seçici aynı özellik ailesi ve L2=1e-6 ile 100 iterasyon eğitildi: kayıp 1.27360042 → 0.02298071. İyileştirici yakınsama bayrağı `False`; mesajı `STOP: TOTAL NO. of ITERATIONS REACHED LIMIT`. Sonlu ağırlık ve kayıp azalması kontrol edildi; iterasyon sınırı tam yakınsama diye sunulmaz.

Güven modeli aynı CALIB belge bölmelerinde yeniden öğrenildi. Yeni DEV sonuçları ölçülmeden önce ilan edilen güven payı kuralı kullanıldı: tek taraflı Wilson alt puanı >=0,99; z=1,6448536269514722; en az 300 sözcük ve 5 belge. Eşik `0.8745978036573554`. CALIB eşik bölümünde 9618 kabul / 9538 uyum; %99,17. Belge içi bağımlılık ve eşik seçimi nedeniyle bu bir nüfus doğruluğu garantisi değildir. DEV'e göre eşik gevşetilmedi; BPE kotası yok.

## Doğrulama ve kalan işler

23 A1 sözleşme testi, 99 canlı metin denetimi ve DEV/CALIB'de toplam 51343 sözcük geri çözümü geçti. 237175 eski ID ve bayt yüzeyi aynen korundu; 107920 yeni ID sona eklendi, toplam 345095. Çalışma sırasında ID ayrılmaz. Ret edilen morfolojik yolun ID'leri BPE çıkışına sızmaz. Baytların tamamı ve karakter/ID ofsetleri denetlendi. Serileştirilmiş kapı DEV kabul toplamlarını yeniden üretti. P6 yükleme ve geri çözümü geçti.

Etiket kullanmayan tam aday karşılaştırması 74967 yüzeyi kapsadı. Küçük harfli ve kesmesiz 54284 yüzeyin aday kümeleri aynı kaldı. Eklenen işlevsel yol 15723, kaldırılan eski yol 0, eksik kalan yeni arama 0. Ayrıntılar `all-candidate-comparison.json` içinde.

DEV'de 1744 aday/temsil boşluğu, doğru aday mevcutken 584 seçim hatası kaldı. Kapıdan önce bütün sözcüklerde uyumlu ve kodlanabilir yol %89,32. Kalan sabit TRAIN listesi: `{'words': 5544, 'REACHABLE_ENCODABLE': 5203, 'source_unknown': 32, 'ROOT_POS_OR_SOURCE_CONVENTION': 79, 'NO_ANALYSIS': 73, 'ROOT_OR_LEXICALIZATION': 65, 'NON_ALPHA_OR_OPAQUE': 77, 'UNSUPPORTED_SOURCE': 1, 'FUNCTIONAL_PATH': 14}`.

Sonraki adım, sözlükselleşme ve kaynak etiket sorunlarını açık örneklerle ayırıp doğrulanmış eğitim hedefleri oluşturmaktır. Türetilmiş `yönet+ici` yolu ile kaynakta kök sayılan `yönetici`yi körlemesine eşitlemek, yabancı adları Türkçe iyelikmiş gibi etiketlemek veya bütün PROPN/NOUN farklarını kapatmak uygun bir düzeltme olmaz. İnsan denetimli tam karakter sınırı ve ek kayıt ID altını hâlâ eksiktir. Çok sözcüklü bileşiklerin tümü çözülmüş değildir.

`reference-review.json`, aynı TRAIN bağlamındaki Vinci'nin / oyuncu / güreşçi / yönetici örneklerini iki canlı girişte ayrıca karşılaştırır. Önerilen okumalar ajan incelemesidir; insan onaylı ölçüt veya temsil gücü olan bir doğruluk testi değildir. Bu dört örnek için kaynak etiketler ve eğitim hedefleri değiştirilmedi.

## Kullanım

Deneysel giriş `s06e_p11.Tokenizer()`; karşılaştırma girişi `s06e_p10m.Tokenizer()`. P6 varsayılan seçimi ve önceki dondurulmuş sürümler aynı kaldı. Ayrıntılar `results_architecture_p11/` içinde, devam notu `DEVAM-NOKTASI-P11.md` dosyasında.
