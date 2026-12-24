# P12: eğitim hedefi temizliği ve birlikte yeniden eğitim

P12 ayrı deney olarak tamamlandı. A1 adayları ve 345.095 ID sabit kaldı; eğitim hedefleri, seçici ve güven kapısı yenilendi. Ortak incelenmiş referansta canlı doğru morfoloji kapsamı %80,30 → %81,14. Doğru kabul net +197; kabul edilen uyuşmazlık 170 → 181. Bu nedenle sonucu koşulsuz bir kalite iyileşmesi olarak kabul etmiyoruz. %90 hedefi tamamlanmadı; P12 varsayılan üretim sürümüne yükseltilmedi.

## Uygulanan değişiklik

- TRAIN kaynaklı 24 kapalı kök/POS şablonu: `oyuncu → oyun + N_AGENT`, `yönetici → yönet + V_AGENT`, `geleneksel → gelenek + RELATED` gibi açık türetimler. 962 TRAIN hedefinde uygulandı. Her yalın şablon mevcut A1 ve codec üzerinde fiziksel kök/ek kaydıyla doğrulandı; sonraki eklerin sırası ve desteklenmeyen kaynak etiketleri korundu. Özel ad ile cins isim veya isim ile sıfat genel olarak eşitlenmedi.
- Cümle, token indeksi, kaynak satırı, eski etiket ve bağlam özeti sabitlenmiş 16 TRAIN örneği düzeltildi. Örnek: Leonardo da `Vinci'nin` için `vinç + iyelik + ilgi` yerine `Vinci + ilgi` hedefi. Didim'in doğru ad hedefi A1'de hâlâ yok; sahte aday eklenmedi.
- Aynı 12 şüpheli ham sözcük/eski etiket imzasının inceleme dışındaki 124 TRAIN örneği belirsiz hedef olarak tutuldu. Kaynak dosya veya örnekler silinmedi. Diğer bölümlerde aynı sabit imza politikası uygulandı; bilinmeyen hedefin kabulü başarı sayılmadı.
- Aynı özelliklerle seçici baştan eğitildi; TRAIN frekansları yeniden hesaplandı. Güven modeli aynı CALIB belge bölünmesinde yeniden eğitildi. P11S özel ad belirsizlik vetosu eğitim uygunluğuna ve çalıştırmaya birlikte dahil edildi.

İncelemeler ajan tarafından yapıldı; insan hakemli karakter sınırı veya ek kimliği altın verisi değildir. Sözlükte tek kök olarak yazılmış bir sözcüğün türetim olarak temsil edilmesi her bağlam için yeni dilbilimsel doğruluk kanıtı sayılmaz. Özgün referans görünümü bu yüzden ayrıca tutuldu.

## Canlı karşılaştırma

Aynı 1.985 DEV cümlesi ve 23.478 sözcük, iki gerçek tokenizer ile çalıştırıldı. Kaynak sözcükler tek boşlukla birleştirildi; özgün ham boşluk düzeni bilinmiyor.

| Referans | Model | Doğru MORPH / tüm sözcükler | Kabul uyuşmazlığı | Kabulü belirsiz | Tam sözcük BPE |
|---|---|---:|---:|---:|---:|
| Özgün P11 kaynak hedefi | P11S | 18852 / %80,30 | 171 | 2 | 4343 |
| Özgün P11 kaynak hedefi | P12 | 18995 / %80,91 | 237 | 2 | 4134 |
| Ortak P12 incelenmiş hedef | P11S | 18853 / %80,30 | 170 | 2 | 4343 |
| Ortak P12 incelenmiş hedef | P12 | 19050 / %81,14 | 181 | 3 | 4134 |

Runtime'ın ayrıca parçaladığı 110 kaynak sözcük başarı sayılmadı; 87 tanesinde bazı alt parçalar morfolojik ID taşıdı. Tablodaki BPE ile bölünmüş kaynak sözcük sayısı ayrı kategorilerdir.

Referans değişikliğinin donmuş P11S kararlarına etkisi yalnızca +1 doğru kabul. Yeni modelin ortak referanstaki net etkisi +197; bu artış referans değişikliğiyle karıştırılmadı. Ortak referansta kabul edilenlerin gözlenen uyumu %99,10 → %99,04.

## Nerede kazanıldı, nerede eksik var?

Sözcük düzeyindeki eşleştirilmiş DEV ölçümünde seçici 21 seçimi düzeltti, 25 seçimi bozdu: net -4. Dolayısıyla kapsam artışı seçicinin belirgin biçimde geliştiği anlamına gelmiyor; ağırlıkla güven kapısının daha fazla doğru öneriyi kabul etmesinden geliyor.

TRAIN'de pozitif adayı eksik etiketler 18.810 → 17721; bunun tamamı yeni erişilebilir aday değildir. Sabit sözcük evreninde erişilebilir hedef net 965 arttı, belirsiz hedef 124 arttı. A1'nin kendisi genişlemedi.

P12 sözcük düzeyi DEV tanısı:

- Tüm sözcükler: 23478; kaynak hedefi belirsiz: 180.
- Hedefi A1'de bulunmayan: 1678.
- Doğru aday varken yanlış seçilen: 589.
- Kapıdan önce doğru seçilen: 21031 / %89,58.
- Doğru seçilip kapıda reddedilen: 1981.

Yalnızca kapıyı gevşeterek %90 doğru kabul mümkün görünmüyor: mevcut önerilerin doğruluğu tüm sözcüklerde %89,58. Bilinen tüm etiketler üzerinden seçici doğruluğu %90,27; bu, kullanıcının istediği doğru kabul kapsamıyla aynı ölçüt değildir.

CALIB eşiği 0.867576530584. Önceden sabitlenmiş tek taraflı Wilson alt skor ≥0,99, z=1,6448536269514722, en az 300 kabul ve 5 belge koşulu kullanıldı. Bu istatistiksel nüfus garantisi değildir; yeni DEV sonucuna bakıp eşik ayarlanmadı. Seçici 100 iterasyon sınırında durdu (optimizer success=False); kayıp 1.273721 → 0.022819, sonlu ağırlık ve azalan kayıp kontrolleri geçti.

## İncelenen örnekler ve doğrulama

- `Didim`: BPE; öneri incelenmiş hedefle uyuşmuyor veya yok; incelemeye aykırı MORPH kabulü yok.
- `Vinci'nin`: MORPH; öneri incelenmiş hedefle uyumlu; incelemeye aykırı MORPH kabulü yok.
- `oyuncu`: MORPH; öneri incelenmiş hedefle uyumlu; incelemeye aykırı MORPH kabulü yok.
- `güreşçi`: MORPH; öneri incelenmiş hedefle uyumlu; incelemeye aykırı MORPH kabulü yok.
- `yönetici`: MORPH; öneri incelenmiş hedefle uyumlu; incelemeye aykırı MORPH kabulü yok.

Bu örnekler TRAIN inceleme bağlamlarıdır, bağımsız başarı ölçümü değildir. Toplam 19 inceleme örneğinde hedefle uyuşmayan MORPH kabul sayısı: 0.

7 yeni sözleşme testi, 101 canlı metin/offset/ID/byte kontrolü ve iki model için 1.985'er cümle roundtrip geçti. Eski 345.095 ID ve yüzey aynı. Reddedilen öneriden morfolojik ID sızıntısı görülmedi; bu, kabul edilen her anlamsal çözümlemenin doğru olduğu iddiası değildir. Eski seçili P6 hâlâ yükleniyor; P9/P10/P10G/P11/P11S kaynak, sonuç ve belge özetleri doğrulandı. Kapalı TEST açılmadı.

## Sonraki çalışma sırası

1. TRAIN'deki kalan tür/sözlükselleşme farklarını gerçek ek yolu eksiklerinden ayır. Sabit 512 cümle kuyruğunda 79 tür/kaynak geleneği, 20 kök/sözlükselleşme ve 14 işlevsel yol örneği kaldı. Bir sonraki A1 düzenlemesi bu kuyruktan doğrulanmış bir hata ailesini hedeflemeli.
2. Kaynakta karakter sınırı ve bizim ek ID'lerimiz bulunmadığından, sözlük/ek yolu tanıklarıyla desteklenmiş bir sınır ve ek işlevi inceleme kümesi oluştur; öneri ile onaylanmış altın veriyi ayrı tut. Yalnız kaynak etiket uyuşmasını optimize ederek gerçek doğruluk kanıtlanamaz.
3. Seçicinin doğru adayı seçme oranını artır; seçici değişmeden kapı ayarıyla kalan açığı kapatmaya çalışma. Yeni aday/özellik deneyi için eğitim ve kapı protokolünü tekrar önceden dondur.
4. Ortak referansta hem doğru kabulü hem kabul uyuşmazlığını ve belirsiz kabulü birlikte değerlendir. BPE oranı kota değildir; kod, yabancı/çözülemeyen ad ve belirsiz çözümlemeler güvenli byte kodlamasında kalabilir.

Giriş: `s06e_p12.Tokenizer`. Deneyi yeniden inceleme dosyaları: `results_architecture_p12/paired-comparison.json`, `live-dev-comparison.json`, `source-quality-audit.json`, `reviewed-context-runtime.json`, `remaining-train-worklist.json`.
