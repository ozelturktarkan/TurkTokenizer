# P11 son durum — P11S korumalı giriş

A1 adayları genişletildi; seçici ve öğrenilen güven kapısı birlikte yeniden eğitildi. Ardından TRAIN örnek incelemesi, kaynak etiketinin modeli yanlış köke yönelttiğini gösterdi. Son geliştirme girişi `s06e_p11s.Tokenizer()` bu belirsizlikte BPE'ye döner. %90 doğru morfolojik kabul hedefi henüz tamamlanmadı.

## Son karşılaştırma

Aynı 1985 DEV cümlesi ve 23478 kaynak sözcüğü gerçek metin ayırma, bağlam, seçim, kabul ve ID yolundan geçirildi. Kaynak sözcükleri tek boşlukla birleştirildi; özgün boşluklar bilinmiyor. Aşağıdaki doğruluk, yarı otomatik kaynak işlevsel yol uyumudur.

| Canlı ölçü | P10M | İlk P11 | Son P11S |
|---|---:|---:|---:|
| Referansla uyumlu MORPH | 18789 / %80,03 | 18865 / %80,35 | 18852 / %80,30 |
| Kabul edilen referans uyuşmazlığı | 193 | 171 | 171 |
| Kabul edilen belirsiz etiket | 2 | 2 | 2 |

P10M'ye göre son fark: **+63 uyumlu kabul, -22 uyuşmazlık**. 110 kaynak sözcüğü birden fazla parçaya ayrıldığı için doğru MORPH toplamına eklenmedi. Sıfır hata veya genel doğruluk garantisi yok.

## Neden ek koruma gerekti?

TRAIN'deki Leonardo da Vinci cümlesinde kaynak `Vinci'nin` sözcüğünü `vinç+P3sg+Gen` olarak etiketlemiş. İlk P11 bu yanlış hedefi yüksek güvenle seçip morfolojik ID yayımladı. Dolayısıyla kaynakla uyum artışı tek başına gerçek doğruluk artışı sayılmaz. Bu hata, ilk P11'in olumlu sayısal sonucunun yanında açıkça korunuyor: `results_architecture_p11/reference-review.json`.

P11S'nin genel kuralı: seçilen ekli ad okuması, sözlükteki tam bir özel adın içinden başka bir kök çıkarıyorsa ve tam özel adın yürütülebilir, ID'ye aktarılabilir okuması da mevcutsa, sistem ham sözcüğü BPE'ye gönderir. Kodda Vinci veya kurum adı listesi bulunmaz; başka bir adaya zorla geçilmez. Aynı Vinci bağlamında artık morfolojik ID yayımlanmıyor; kanıt `known-name-verification.json` içinde.

Bu koruma mevcut eğitim etiketini düzeltmez. Sözlükteki tam özel adlar bazı ekli kurum adlarıyla da çakışabildiğinden daha temkinli davranır. Sözcük ölçümünde 13 önceki kabul BPE'ye döndü; bu örneklerin kaynak etiketleri uyumluydu. Örnekler ve tam liste `admission-evaluation.json` içinde. Kapsam maliyeti saklanmıyor.

## Yapılan çalışma ve kontroller

- P11 A1: özel ad olarak kullanılabilen sözlük isim/sıfat kökleri için ayrı aday; kök/çoğul/iyelik sonrasında gerçek kesme sınırı. Ortak okumalar ve kaynak kimlikleri korunur.
- 74.967 yüzey yeniden üretildi; 15.723 yeni işlevsel yol, kaldırılan eski yol 0, eksik kalan arama 0. 54.284 küçük harfli/kesmesiz yüzeyin aday kümesi aynı kaldı.
- TRAIN'de eksik pozitif 21.346 → 18.810. Seçici aynı özellikler ve 100 iterasyonla sıfırdan; risk modeli yeni kararlarla aynı CALIB belge bölmelerinde yeniden eğitildi.
- DEV'de erişim 21.287 → 21.555; kapı öncesi uyumlu seçim 20.752 → 20.971. 267 düzelen ve 48 gerileyen seçim ayrı kayıtta. Aday/temsil boşluğu 1.744, seçim hatası 584; kapı öncesi tüm sözcüklerde uyumlu kodlanabilir yol %89,32.
- P11 eşiği, yeni DEV'den önce ilan edilen Wilson alt puanı >=0,99 kuralıyla seçildi. P11S aynı ağırlıkları ve `0.8745978036573554` eşiğini kullanır; ek koruma parametresizdir. CALIB eşik bölümünde koruma sonrası alt puan `0.9900115699462263`. Bu bir nüfus doğruluğu garantisi değildir. P11S tasarlanırken önceki DEV özeti görülmüştü; kuralın somut hatası TRAIN incelemesinden geldi. Kapalı bölüm açılmadı.
- 23 temel A1 ve 3 yeni koruma testi; son girişte 101 canlı metin denetimi geçti. Bayt geri çözümü, ofsetler, ret durumunda BPE dışı ID sızmaması, Vinci yanlış kökünün yayımlanmaması ve P6 yüklemesi denetlendi.
- P10'un 237.175 ID'si korunarak P11'de 107.920 ID eklendi; toplam 345.095. P11S bu sözlüğü aynen kullanır. Vocab büyümesi gerçek bir maliyettir; çalışma sırasında ID eklenmez.

## Sonraki öncelik

Yeni kurallardan önce kaynak hedeflerinin kalitesini düzeltmek gerekiyor. `oyuncu`, `güreşçi`, `yönetici` gibi örneklerde gerçek kök+ek yolu mevcutken kaynak sözcüğün tamamını kök sayıyor; güven modeli bu ayrımı hata gibi öğrenebiliyor. İnceleme listesi bunları gerçek aday boşluğundan ayırıyor. Açıkça incelenmiş sözlükselleşme eşlemeleri ve hatalı etiket düzeltmeleri, ayrı sürümde eğitim hedeflerine yansıtılmalı. Bütün kök/tür farkları otomatik eşitlenmemeli.

Tam karakter sınırı ve ek kayıt ID anlamı için insan onaylı altın veri hâlâ yok. P11S bu veri sorununu çözmüş sayılmaz. Varsayılan P6 değiştirilmedi; P8/P9/P10/P10G/M/P11 kaynakları ve sonuçları aynı kaldı. İlk P11 raporu `S06E-P11-Uygulama-Sonucu.md`, son devam notu `DEVAM-NOKTASI-P11S.md`.
