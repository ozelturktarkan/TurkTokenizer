# P603 · Rust çekirdeği ile P601’in mimari karşılaştırması

**v0.2.0-rc.2 yayını Rust aktarımı tamamlanana kadar beklemede.** P602’nin ZIP’i doğrulanmış Python referansıdır. P603, P602’deki yayın önerisini geçersiz kılar. Rust’a taşınacak bölüm P21’in üzerine kurulan seçim, kabul ve cümle bağlamı katmanlarıdır. Mevcut aday üreticisini, sözlüğü, ID’leri ve BPE’yi koruyabiliriz.

[Aktarım sırası, model bilgileri ve hedefler](aktarim.json) · Kaynaklar ve dosya özetleri (yerel kayıt) · [P601 sonuçları](../p601_canli_genis/SONUC.md) · [P602 kurulumu](../p602_bagimsiz_rc2/SONUC.md)

## 1. Hangi sürümleri karşılaştırdık?

- **Rust** — [GitHub kaynak kaydı](https://github.com/ozelturktarkan/TurkTokenizer/commit/8e5ffc8affffe284e6a4f23a4d64ad797692b304) ve yerel v0.1.0-rc.1 araştırma paketi. [Sürüm notları](https://github.com/ozelturktarkan/TurkTokenizer/blob/8e5ffc8affffe284e6a4f23a4d64ad797692b304/RELEASE_NOTES.md) çekirdeği P119, YÖNT katmanını P128 olarak tanımlıyor. Çıktı sözleşmesi P21. P129 değerlendirme aşaması.
- **Python** — [P601 motoru](../p601_canli_genis/motor.py) ve [karar sırası](../p601_canli_genis/zincir.py). P602 temiz kurulumunda doğrudan Python sınıfı yükleniyor. [Yükleyici](../p602_bagimsiz_rc2/yukleyici/__init__.py) Rust süreci başlatmıyor.
- **Doğrulama sınırı** — Kaynak kodları, veri tabloları, ağırlık dosyaları ve önceki koşu kayıtları incelendi. Rust derlenmedi, motorlar çalıştırılmadı. P601 ile Rust arasındaki çıktı eşitliği henüz ölçülmedi.

## 2. Ortak temel

| Bileşen | Dosyalarda doğrulanan | Aktarım kararı |
|---|---|---|
| Rust kaynakları | GitHub’daki 48 Rust kaynağı hem yerel depo kopyasıyla hem araştırma paketindeki kaynaklarla birebir aynı | P119 kaynaklarını temel al |
| Çalışma verileri | 16 P81 dosyasının SHA-256 özeti Rust’ın sabit listesiyle aynı. P111 dizini, P84 BPE verisi, P128 çerçeveleri ve önceki EXE de yerel dağıtım kaydıyla eşleşiyor | Büyük veriler yerelde hazır. Kaynak ZIP’i tek başına çalışma paketi oluşturmuyor |
| A1 ve ID alanı | P21 sözleşme kimliği aynı. Her iki taraf 345.127 ID tanımlıyor. Kilitli 166 dosya doğrulandı | Mevcut sınırları, sözcük çözümlemesini, adayları ve ID sırasını koru. Kimlik ve boyut eşitliği her girdide eşit çıktı garantisi vermez |
| BPE | 2.048 birleşmenin iki girdisi, sırası ve yeni ID’si eşleşti. 256 baytlık parçalar kullanılıyor | MORPH dışındaki yollar için mevcut Rust codec’i koru. Ayrı `bpe` komutunun P84 verisini karıştırma |
| P21 A3 | Python NPY başlığı çıkarıldığında 1.048.576 ağırlığın (`f32`) 4.194.304 baytı Rust dosyasıyla aynı | Temel puanlayıcıyı koru. A ve B kendi ağırlıklarını yüklemeli |
| P21 A2 | 26 kanıt ve 48 temel özellik için sıralı adlar, ağırlıklar, ortalamalar, ölçekler ve eşik 64 bit düzeyinde eşleşti | P21 kabul hesabı ve ön kontroller yeniden kullanılabilir |
| P21 sıklıkları | Rust ikili tablolarındaki 64.417 yazım ve 58.250 çözümleme anahtarı sayımlarıyla birlikte Python tablolarına eşit | P185 ve P571’in kullandığı temel sıklıkları koru |

Dayanaklar Rust runtime.rs (yerel kayıt), codec.rs (yerel kayıt), ranking.rs (yerel kayıt), gate.rs (yerel kayıt), tables.rs (yerel kayıt) ve P21 kilidi (yerel kayıt). Rust dosya bağlantıları P603’ün yerel kaynak kopyasına işaret eder. Aynı kaynaklar [sabit GitHub ağacında](https://github.com/ozelturktarkan/TurkTokenizer/tree/8e5ffc8affffe284e6a4f23a4d64ad797692b304/native/src) bulunuyor.

## 3. Kararın verildiği yer değişiyor

Rust’ta Runtime::process (yerel kayıt) ham metni öbeklere ayırıyor. Her konumda metin bağlamını kullanarak tek sıralama, tek kabul kararı ve hemen ardından ID üretimi yapıyor. Komşuların kararları bu geçişte hazır değil. Komut satırı (yerel kayıt) analizden sonra isteğe bağlı YÖNT çözümünü (yerel kayıt) ekliyor. YÖNT temel seçimi değiştirmiyor. Mevcut Python arayüzü ayrı Rust sürecine (yerel kayıt) JSONL iletiyor.

P601’de önce tüm cümlenin adayları ve üç kolun kararları gerekiyor. Önerilen Rust akışı aşağıdadır.

```text
Ham metin → P21 sınırları ve ortak fiziksel adaylar
                 ├─ P185 ana öneri ve kapı
                 ├─ P561 A → P562 A
                 └─ P561 B → P562 B
           → P564–P568 kabul kararı ve P567 alternatifleri
           → P574–P597 bağlam seçimi
           → fiziksel yol doğrulama ve P601 kabul denetimi
           → ID üretimi, aralıklar, özgün metne geri çözüm
```

Önerim Rust’ta cümle için tek bir aday havuzu tutmak. Her kol, aynı fiziksel yollara dizinle erişsin. Temel yol ve alternatifleri son seçime kadar saklayalım. Geçici ID dizileri bazı kurallar için gerekli. Son diziyi bütün kararlar tamamlandıktan sonra birleştirelim. Sadece son anahtarı değiştirmek, eski yolun ID ve güven bilgilerinin yeni adaya taşınmasına yol açabilir.

### 3.1 P185 ana kolu

1. [P180](../p180_bulk_admission/model.py#L26) P21 güvenine öğrenilmiş ek kanıt uygular. Temel kapının puan vermediği durumlar korunur.
2. [P181](../p181_path_support/combined.py#L22) özgün okuma, işlevsel okuma ve tanıklık desteğini karşılaştırır. Temel kabulde anahtarların uyuşmasını arar. Temel ret durumunda işlevsel kapıyı değerlendirir. İşlevsel modelde etkin aile `isaret`. Sadece en yüksek puanlı yolu saklamak yeterli olmaz.
3. [P184](../p184_compound_gate/model.py#L121) eşleşen çift desteğiyle sınırlı bir kabul açar. Kayıtlı etkin koşul `P180_BPE/linked_pair`. [P185](../p185_plural_owner/model.py#L109) çoğul sahip çelişkisi bulursa bu kabulü engeller. P182’den kullanılan gözlem yardımcılarını da taşı.

### 3.2 İki ek A3 ve bunlara bağlı A2

| Özellik | A | B |
|---|---:|---:|
| A3 ağırlık sayısı | 1.048.576 | 1.048.628 |
| Ek sütun | 0 | 52 |
| Kalibrasyon çarpanı | 1.0698912129351923 | 1.0722066635694576 |
| Kalibrasyon sabiti | −0.05175109504658838 | −0.0540042269540007 |
| Kabul eşiği | 0.9606343680306926 | 0.9630253023322626 |

[B’nin ek özellikleri](../p561_iki_a3_9_3/ozellik.py#L55) adayların birlikte bulunmasına bağlıdır. Dört aile eylem adı (15), iyelik–belirtme (12), -DIK (10) ve edilgen gelecek (15) ayrımlarını kapsar. Özellikleri her adaya tek başına bakarak üretmek eksik kalır. P21’in yerel ve bağlam özellikleri iki ayrı 524.288’lik alanda sıralanır. B’nin ekleri bağlam tarafına katılır. Üç puanın toplam, yerel ve bağlam sırası ile 32 bit toplama sırası korunmalı.

**Kritik veri farkı** — A ve B aynı P562 sıklık dosyasını paylaşır. Bu dosyada 37.343 yazım ve 34.385 yol var. Rust’ın P21 tablosunu burada kullanmak model girdilerini değiştirir. P562’nin özellik adları P21 ile aynı sırada olsa da katsayılar, ölçekler ve kalibrasyon her kola özel. [P562](../p562_iki_a2_kalibrasyon/kalibrasyon.py#L138) iki katmanın toplamından elde edilen `z` için `sigmoid(a × z + b) >= eşik` kararını verir. Eski P21 eşik kararını bu kollara kopyalamayalım. A1, A3, A2 ve sıklık dosyalarının kimliklerini birbiriyle doğrulayalım. Eğitim veya yeniden kalibrasyon bu aktarımın parçası değil.

### 3.3 Kabul ile aday seçimini ayır

- [P601’in P571 tabanı](../p601_canli_genis/motor.py#L17) P564, P565, P566, P567 ve P568’i sırayla çalıştırır. A2 yalnız kabul veya BPE yönünü belirler. P185’in anahtarı ve önerdiği fiziksel yol korunur. P567’nin rakipleri sonraki aşamaya aktarılır. [P571 sonucu](../p571_ortak_motor/SONUC.md) P185’e göre 46 doğru kabul ekledi ve 27 yanlış kabulü engelledi.
- [Bağlam zincirinde](../p601_canli_genis/zincir.py#L68) 21 seçim adımı var. Her adım aynı başlangıç görünümünü okuyup sonuçlarını birlikte uygular. Aynı adımda soldan sağa yerinde değişiklik yapmak sonraki sözcüklerin girdisini değiştirir. P578 ortak fiziksel havuzu kurar. P580 önerileri P581’e gider. P586 ayrıca P584 görünümünü kullanır. P590–P592 P589 kanıtlarını paylaşır. P596, P594 genişten devam eder ve P595 ölçütlerini içerir. P598 ve P599 uygulanmaz.
- 238 kazanımın son seçimleri 19 ayrı adıma dağılıyor. P588 ve P596 son kazanım olarak görünmese de önceki seçimleri ve kayıp önleme koşullarını koruyabilir. Bu iki adımı atlamayalım. Adım başına sayı bağımsız nedensel katkı ölçümü değildir.
- [Son bağlama](../p601_canli_genis/motor.py#L96) yalnız daha önce MORPH kabulü bulunan konumlarda çalışır. Aday mevcut olmalı. Aynı anahtar için kodlanabilir fiziksel yollar arasında P21 tercih sırası korunur. ID’ler ve geri çözüm doğrulanır. Özel ad, arama bütünlüğü ve kanıt kontrollerinden geçmeyen yeni seçimde P571 kararı kalır. Değişen yolda eski güven ve olasılık alanları boşaltılır.

## 4. Uygulama ve eşitlik sırası

| Sıra | Rust’ta yapılacak iş | Hazır karşılaştırma kaydı |
|---|---|---|
| 1 | P119’u ayrı çalışma kopyasında temel al. Mevcut P21 yolunu koru. P185, A ve B için aynı adaylar üzerinde ayrı karar izi çıkar | P563 (yerel kayıt) üç kol için 51’er parti içeriyor. Model kimlikleri ve eşikleri P601’inkilerle aynı |
| 2 | P564–P568’i ve P567 alternatiflerini ekle. Kabul ve fiziksel seçimi ayrı karşılaştır | P571 (yerel kayıt) 22.021 doğru, 388 yanlış, 4.634 BPE. P571 kol özetleri puanları dışarıda bıraktığından `prob` ve `risk` için P563 satırlarına dön |
| 3 | 21 adımı, temsilci seçimini, yeni kapıyı ve geri dönüşü aktar | P601 (yerel kayıt) 23.708 kabulde 73.014 aday ve 75.176 fiziksel yol. İki hizasız kabul ayrı |
| 4 | Kararları ham metinden Rust üretsin. Python arayüzü yalnız Rust sürecine istek iletsin. Kaynak etiketlerini ve adresleri dış karşılaştırıcıda tut | 2.497 cümle, 65.129 metin aralığı, 28.450 konum ve 99.675 sıralı ID. 238 kazanım, 22.259 doğru, 21.680 doğru tekil dizi, 27 engelleme ve 489 tarihsel karar. 150 uyuşmazlığın da aynı adreslerde kaldığını göster |
| 5 | Gerçek Rust dağıtımını Python olmadan ve isteğe bağlı Python arayüzüyle temiz ortamda sına. Belleği ve süreyi ayrı ölç | P602 yalnız Python referansıdır. Rust paketi için ayrı kurulum kaydı gerekir |

Önce aynı girdi için her kolun ilk ayrıldığı noktayı raporlayalım. Dizi eşitliği tek başına yeterli değil. 12 kazanım aynı ID’lerde farklı çözümleme, dördü çoklu yol ve 222’si yeni doğru tekil dizidir. Eşik, sıralama ve fiziksel tercih farklarını gizlemeyelim. Türkçe büyük–küçük harfler, birleşik Unicode dizileri, kesmeler ve emoji için Python karakter konumlarıyla Rust UTF-8 bayt konumlarını karıştırmayalım.

Mevcut `baseline`, `analyze`, `decode`, `solve` ve `bpe` davranışlarını koruyup yeni akışı ayrı bir sürüm seçeneğiyle açmayı öneriyorum. Rust’ta hem `encode` hem ayrıntılı analiz aynı son kararı kullanmalı. YÖNT için eski aday izini koruyalım. Yeni yol P21’in kararlı sürüm kimliğiyle raporlanmamalı. Rust’ın mevcut matematik modülü Windows UCRT’ye bağlı. İlk eşitlik hedefi Windows x64.

## 5. Yayın durumu

P603’te yayın, eğitim, kalibrasyon, kapalı TEST, P21 değişikliği veya ana README düzenlemesi yapılmadı. Önceki GitHub kaynak listesindeki README özeti, sabit commit’teki README ile farklı. İncelenen Rust motoru, derleme betiği ve Python arayüzü aynı dosya listesiyle eşleşiyor. İleride Rust paketi üretilirken kendi dosya listesi çıkarılmalı. Yayın bekleme kaydı (yerel kayıt) bu kararı belgeler.
