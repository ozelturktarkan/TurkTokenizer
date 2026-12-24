# P78 — A1 kuralları ve durum genişletmesi

## Sonuç
Donmuş P21 kurallarının geçiş, bağlam, koşul, sonraki ek ve son durum kontrolleri Rust'a taşındı. Bir arama durumunun seçenekleri artık tek Rust çağrısında işleniyor. Yeni kural, aday, ID veya model eklenmedi. Binary, seçili P21 yapılandırmasına bağlıdır (combined fonetik kolu, sabit bayraklar, allow_repeated=False); tarihsel farklı bayrak/kural kolları için genel bir uygulama değildir.

**Tam tokenizer için 10 MiB altı hedefi henüz tamamlanmadı.** Ölçülen RSS, yeni kuralları ve önceki P71–P77 parçalarını içeren Rust alt sürecine aittir. Python doğrulayıcı, arama yığını, aday projeksiyonu, replay döngüsü ve sonuç/API nesneleri dışarıdadır. Son tam motor ölçümü P70: son 91,05078125 MiB; tepe 102,5390625 MiB. Başlangıç referansı 228,734375 MiB idi.

## Eşitlik
- 64 sözcükten 1.916 erişilmiş durum; 260.818 sonraki-ek kontrolü.
- 750 farklı durumda bütün 752 etkin kayıt/MID seçeneği: **564.000 geçiş**, None/boş liste ayrımı, tüm çıktı sırası ve özellik değerleri. Aynı kapsamda bağlam ve tam/yerel kayıt kontrolleri.
- 1.432 telaffuz girdisi, 1.289 üç değerli koşul denemesi; 876 kaydın 16 sesli/ötümsüzlük kombinasyonu ve eksik bağlamı: 14.892 kontrol.
- 12 pilot; **2.084 mevcut regresyon metni / 67.594 aday çağrısı** geçti.
- 193.977 aday vektörü / 581.931 skor; 3,263,952 A2 özellik değeri / 61,584 logit eşit.
- 26.064 tam ham analiz / 758.372 ziyaret durumu / 0 bütçe durması eşit.
- 121,161,329 kural denemesi ve 69.710.768 yüzey adımının genişletme sayaçları eşit; geçerli dalların tüm geçiş/bağlam değerleri karşılaştırıldı.
- Taşınan Python kural yöntemlerine geri dönüş: **0**. Aynı süreçte 69 yoğun ham metin planı geçti.
- Tam sonuç, aday/puan/karar, ID ve UTF-8 eşitliği özgün P59 makbuzlarına karşı doğrulandı. Bunlar geliştirme/regresyon verileridir; kapalı TEST açılmadı, yeni bağımsız doğruluk iddiası yok.

Entegrasyon sırasında elenen her geçişin bütün tuple içeriği dışarı aktarılmaz; eleme aşaması sayaçları karşılaştırılır. Bu geçişlerin doğrudan değer kontrolleri yukarıdaki yardımcı testlerinde yapılmıştır. Sözdizimsel olarak geçersiz Python değerlerinin istisna sınıflarını taklit etmek bu dahili ABI'nin kabul ölçütü değildir.

## Rust süreci belleği
| Ölçüm | MiB |
|---|---:|
| Regresyon yükleme | 7.765625 |
| Regresyon son RSS | 9.449219 |
| Regresyon tepe RSS | 9.667969 |
| Bütün sabit sürüm kontrollerinde tepe | 10.054688 |
| Regresyon son özel bellek | 5.414062 |

Çalışma kümesi kırpılmadı. 4 MiB A3 ağırlıkları, sözlük ve codec dosyaları ölçülen süreç tarafından kullanılır. Büyük salt okunur veri dosyaları önceki deneylerden paylaşılır. Kural verisi 337.660 baytlık üretilmiş Rust kaynağıyla binary içine alınmıştır; bu kaynak boyutu RSS ölçümü değildir. Doğrulayıcı masrafları nedeniyle çalışma süresi hız karşılaştırması olarak sunulmaz.

Rust çekirdeği de bütün kontroller boyunca 10 MiB altında kalmadı: üçüncü stres döngüsünde 10,0546875 MiB tepe görüldü (sınırın 56 KiB üstü). Son RSS değerinin daha düşük olması bu tepeyi ortadan kaldırmaz.

## Koruma ve devam
P70–P77/P69 kayıtları ve C üzerindeki 323 korunan dosyanın SHA-256 değerleri değişmedi. P21 seçimi, 345.127 ID, sözlük, morfotaktik kurallar, ham sınırlar ve BPE sabit.

İlk geliştirme helper çalışması, referans nesnesinin eksik _cache başlangıcı nedeniyle durdu; hata kaydı korundu. Test düzeneği düzeltildi. Dört cümle ve geniş geliştirme testleri geçti; sonra v1 sabitlendi ve yayımlanacak binary/protokol altında yardımcı testler yeniden doğrulandı. Native kural kaynağı bu kontroller sırasında değiştirilmedi.

Ek salt okunur ağırlık analizi: 1.048.576 katsayının 59.788 tanesi pozitif sıfırdır. Bütün bitleri koruyan bitmap/sıra tablosu hesabı yalnızca 91.692 bayt (~89,54 KiB) tasarruf öngörür; bu bir RSS sonucu değildir ve binary içine uygulanmadı. Kayıt: reporting/weights-lossless-size-analysis.json. Arama belleği tasarım notu: reporting/next-dfs-memory-design.json.

Öncelik: DFS taşınmadan önce bellek payı açmak. reporting/weights-exponent-size-analysis.json, işaret/mantis bitlerini ve üs bitlerini kayıpsız ayrı saklama boyut hesabını içerir; henüz native uygulama veya RSS sonucu değildir.

Ardından uygulama parçası, donmuş DFS arama döngüsü ile ham analiz oluşturma ve kimlik hesaplamasıdır; ardından tipli replay ve aday projeksiyonu gelir. Kaynak haritası: reporting/next-a1-slice.json.

Dosyalar: protocol-v1.json, binary-v1.json, results/*-v1.json, summary.json ve release-receipt.json. Tüm deney/derleme/geçici dosyalar V diskindedir.
