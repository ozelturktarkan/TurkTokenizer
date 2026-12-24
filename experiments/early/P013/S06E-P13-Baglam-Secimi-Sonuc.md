# P13 / P13W: komşu adaylarla bağlam seçimi

İkinci kontrollü deney de TRAIN doğrulamasında kazanım göstermedi; tam model ve güven kapısı eğitilmedi. Yeni DEV/CALIB sonucu üretilmedi.

## Değişen ve sabit kalan kısımlar

Seçiciye komşu sözcüğün olası sözcük türü, durum, iyelik ve kişi bilgisi eklendi. P12'nin ham komşu yazılış özellikleri aynen korundu; yeni özellikler ayrı 524.288 boyuta yazıldı. A1 adayları, fiziksel ek kayıtları, ID'ler ve P12 referans etiketleri değişmedi.

Bir görevin komşunun herhangi bir adayında bulunması ile bütün adaylarda ortak olması ayrı öğrenme özellikleridir. Fiziksel aday tekrarları oy üretmez. Eksik arama belirsiz işaretlenir, noktalama ilişkileri sınırlar. Seçilmiş komşu analizi veya kaynak altın etiketi özelliklere girmez. İyelik/kişi uyumu gibi işaretler öğrenilir; zorunlu doğru analiz ilan eden kurallar yoktur.

79 tür/kaynak geleneği örneğini topluca yeniden etiketlemedik. İnceleme kaynakta `Joe` için cins isim, sözlükte özel ad gibi ayrı sorunlar bulunduğunu gösterdi; bu deney seçicinin bağlam bilgisini sınadı.

## İki TRAIN deneyi

P8 TRAIN belgeleri SHA256 `P13-INNER-1:` ile ayrıldı; iki iç bölümde birebir tekrarlanan ham cümleler iç doğrulamadan çıkarıldı. Ortak referansla doğru adayın bulunduğu 20.876 belirsiz örnek ölçüldü. Bu, bütün sözcüklerde doğru MORPH kapsamı değildir.

| Deney | Eski özelliklerle kontrol | Komşu aday özellikleri | Düzeltilen seçim | Bozulan seçim |
|---|---:|---:|---:|---:|
| P13 sıfırdan, 100 adım | 20083 / %96,20 | 20000 / %95,80 | 135 | 218 |
| P13W ortak başlangıç, en çok 100 ek adım | 20091 / %96,24 | 20081 / %96,19 | 99 | 109 |

İlk deney net -83 seçimle reddedildi. Tam model, kapı, CALIB ve DEV değerlendirmesine geçilmedi. Sıfırdan genişletilmiş modelin eğitim kaybı da daha yüksekti. İkinci deney ayrı protokolde, iki kolu aynı öğrenilmiş başlangıçtan başlattı; iki kola aynı durma ölçütü ve en çok 100 ek optimizasyon adımı verildi. İç doğrulama artık model geliştirmede tekrar kullanılan TRAIN verisidir; bağımsız final test olarak sunulmaz. CALIB/DEV bu karara girmedi.

İlk başarısız sonucu, ağırlıklarını ve protokolünü koruyoruz. İkinci deneyi ilk denemenin üzerine yazmadık.

## Fiziksel kök–ek inceleme başlangıcı

13 kısa bağlam karşıtlığı ayrı kaydedildi. Örnekler: `senin kitabını → kitab + ın + ı`, `onun kitabını → kitab + ı + nı`; `kitabın` yüzeyinin iyelik eki veya ilgi durumu olarak farklı ID taşıması. Beklenen yollar mevcut A1, gerçek ek kayıtları, karakter parçaları ve codec ile doğrulandı. Modelle eğitimde veya eşik seçiminde kullanılmadı.

Bunlar ajan tarafından yazılmış inceleme önerileridir; insan tarafından onaylanmış altın veri değildir. Kaynak işlevsel etiketiyle uyum da karakter sınırı ve ek kimliği doğruluğunun bağımsız kanıtı sayılmaz. %90 doğru morfolojik kabul hedefi tamamlanmış ilan edilmiyor.

## Mevcut modelde açığa çıkan somut hatalar

P12, 13 ajan yazımı inceleme bağlamında 8 doğru öneri, 7 doğru kabul, 5 hedefe aykırı MORPH kabulü verdi. Bir doğru öneri BPE'de kaldı. Bu küçük küme genel doğruluk oranı veya bağımsız benchmark değildir.

- `Onun kitabı masada.`: `kitabı` iyelik hedefi taşıyor; P12 belirtme durumu seçip kabul ediyor.
- `Senin kitabın kayboldu.`: `kitabın` ikinci tekil iyelik hedefi taşıyor; P12 ilgi durumu seçip kabul ediyor.
- `Senin kitabını gördüm.`: ikinci tekil iyelik yerine üçüncü tekil iyelik seçip kabul ediyor; fiziksel ek sınırı da değişiyor.
- `Senin evin büyük.`: ikinci tekil iyelik yerine ilgi durumu kabul ediliyor.
- `Evi gördüm.`: belirtme durumu yerine üçüncü tekil iyelik kabul ediliyor.

Bu bulgular kaynak etiketleriyle yüksek uyumun, basit bağlam karşıtlıklarında doğru ek işlevini garanti etmediğini gösteriyor. Yeni komşu özeti özellikleri iki kontrollü TRAIN denemesinde de genel seçim kazanımı sağlamadı. Bu hataları yalnızca komşu zamire bakıp zorunlu değiştirmek de doğru olmaz: `onun kitabı okuması` gibi yapılarda zamir ilerideki isimleşmiş yükleme bağlanabilir. `possessive-train-audit.json` bu ayrımı incelemek üzere TRAIN bağlamlarını kaydeder; otomatik kaynak düzeltmesi yapmaz.

8 özellik sözleşmesi testi ve 13 mevcut ek/ID/karakter parçası tanığı geçti. Tüm TRAIN örneklerinin pozitif etiketleri, aday sırası ve eski özellik matrisinin ilk 524.288 sütunu P12 ile birebir aynı doğrulandı. Bu, sonuçtaki farkın gizli kaynak veya aday değişikliğinden gelmediğini doğrular; yeni bağlam özelliklerinin semantik doğruluğunu kanıtlamaz.


## Devam için

Önce 13 bağlam karşıtlığındaki iyelik/ilgi/belirtme hatalarını ve TRAIN'deki aynı yapıları incele. Sonraki deney için hipotez: komşu adaylarını toplu özetlemek yerine tamlayan–tamlanan ve isimleşmiş yüklem bağlantılarını birlikte puanlamak. Bu henüz doğrulanmış çözüm değildir. İç TRAIN kontrolünde kazanım göstermeden kapıyı yeniden eğitme veya DEV'e geçme. A1'de hedefi bulunmayan örnekler ve tür/kaynak geleneği kuyruğu ayrı kaldı. 13 örnekli fiziksel sınır/ek işlevi incelemesini gerçek TRAIN bağlamlarıyla genişletirken önerileri onaylanmış hedeflerden ayrı tut.

P12 ve öncesi korunuyor. Kapalı TEST açılmadı. Varsayılan üretim seçimi P6. Yeni sonuç dizinleri `results_architecture_p13` ve `results_architecture_p13w`.
