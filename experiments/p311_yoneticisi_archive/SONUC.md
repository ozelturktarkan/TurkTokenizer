# P311 · Yöneticisi’ni, Yöneticisi’nde ve Yöneticisi’nin

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**52 kullanımdaki hâl ekleri bağlama uyuyor. Kaynak, aynı araç adı için iki ayrı kök gösterimi kullanıyor.** 31 belirtme örneğinde **Yönetici** adını, 12 bulunma ve 9 ilgi örneğinde **yönet-** fiilinden **-ici** ile türetimi seçmiş. Her konumda iki kök de seçenekler arasında. Bu dağılımın nedeni kaynakta açıklanmıyor.

| Araç adı | Belirtme · -ni | Bulunma · -nde | İlgi · -nin | Toplam |
|---|---:|---:|---:|---:|
| Yetkilendirme Yöneticisi | 13 | 6 | 6 | 25 |
| Aygıt Yöneticisi | 14 | 0 | 1 | 15 |
| Yazdırma Yöneticisi | 3 | 1 | 1 | 5 |
| Disk Yöneticisi | 0 | 4 | 0 | 4 |
| Görev Yöneticisi | 0 | 1 | 0 | 1 |
| Eklenti Yöneticisi | 1 | 0 | 0 | 1 |
| Bağlantı Yöneticisi | 0 | 0 | 1 | 1 |
| **Toplam** | **31** | **12** | **9** | **52** |

Üç araç adı [Desen kayıtları](DESENLER.md) birden fazla hâlde geçiyor. “Yazdırma Yöneticisi’ni ( Printmanagement.msc )” ile “Yazdırma Yöneticisi’nde ( Printmanagement.msc )” aynı uygulamayı adlandırıyor. Kök seçimi bu iki örnekte de farklı. 52 adres tek belgedeki 51 ayrı metne ait. 2.1.568 ve 2.1.574 aynı cümleyi tekrarlıyor.

## Hâli ayıran bağlam

- **Belirtme** · “Gezinme bölmesinde bulunan Aygıt Yöneticisi’ni tıklatın.” Tıklanan öğe aracın kendisi. 31 nesnenin 21’i kullan-, beşi aç-, üçü başlat-, biri içer- ve biri tıklat- ile bağlantılı.
- **Bulunma** · “Disk Yöneticisi’nde genişletmek istediğiniz temel birimi sağ tıklatın.” Tıklanan öğe birim. Araç adı işlemin gerçekleştiği ortamı gösteriyor.
- **İlgi** · “Yetkilendirme Yöneticisi’nin çalışma biçimini” örneğinde araç adı, “biçimini” sözcüğündeki iyelikle bağ kuruyor. “Yazdırma Yöneticisi’nin yönetmesini istediğiniz” içinde ise yönetme eylemini araç yapıyor.

## Kök ve aday kayıtları

1. P8’in ilk seçimleri (yerel kayıt) 52 konumda da P15’in özgün, P12 ve son etiket alanlarıyla aynı. İlgi biçimindeki dört seçeneğin her kök için iki farklı `Prop` dizilimi var. Belirtme ve bulunmada ikişer seçenek bulunuyor.
2. P12-LEX-yönetici (yerel kayıt) eşlemesi `yönetici/NOUN` kökünü `yönet/VERB + V_AGENT` olarak açıyor. Kesmesiz 53 “Yöneticisi” ile 23 “yöneticisi” konumunun tümünde P21 hedefinde bu türetim ve üçüncü tekil iyelik var. Belirtmedeki `yönetici/PROPN` bu şablonun dışında kalıyor. Bulunma ve ilgide kaynak zaten türetimi seçmiş.
3. [Desen kayıtları](DESENLER.md) üç kesmeli yazılışın her biri için **sıfır ilk çözümleme ve sıfır son yol** var. 52 konumun tamamı `NO_NATIVE_PATH`. Kesmesiz “Yöneticisi” için iki yol aynı harfleri üretiyor. Biri `V_AGENT`, diğeri `V_INHERENT + ZERO_NOUN` içeriyor. Aday listesi boşken kaynak kökünü değiştirmek kullanılabilir bir yol sağlamıyor.

**Arşiv kararı** · Ad ailesini karşılaştırmak için **yönet + ici + si + hâl eki** dizisini ayrı kaydettim. İlk üç parçanın ardından -ni, -nde veya -nin geliyor. Mevcut kök ve özel ad bilgisi korundu. Hâle göre kök değiştirme kuralı çıkarılmadı. 52 kayıt yeni birer düzeltme veya seçici hatası sayılmadı.

Arşivde 26.251 adres ve 279 kart var. 545 TRAIN adresinden 178’i yeni. Bu inceleme geliştirme amaçlı ajan taslağıdır. Üretim, P21 kilidi ve eğitim etiketleri değişmedi. Kapalı TEST açılmadı. Yeni deney çalıştırılmadı.

## P312 önerisi

[Desen kayıtları](DESENLER.md) tek aday var. Kaynağın **oku-** fiilinden türetimiyle adayın **okuyucu** kökü uyuşmuyor. İki `ROOT_GAP` kaydını “okumasını” ve “kullandığı” bağlantılarıyla inceleyelim.
