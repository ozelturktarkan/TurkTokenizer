# P146 · Dört koşul, üç tohum, 128 eğitim adımı

Önceden kaydedilmiş P145 protokolü 145, 146 ve 147 tohumlarıyla tamamlandı. 12 adaptör, toplam 1.536 optimizer güncellemesi. Her adaptör aynı 224 eğitim sorusundan 1.024 örnek sunumu gördü; aynı 112 geliştirme sorusunda ölçüldü. P21'in 166 kilitli dosyası korundu.

**Kapsam:** Ajan üretimi sentetik geliştirme verisi; 40 bağlam, 6 sözcük/kişi ailesi. Eğitim ve geliştirmede ad/nesne aileleri ayrı, şablonlar ortak. Üç modelin aynı sorulara cevap vermesi 336 bağımsız soru oluşturmaz. Genel Türkçe anlama veya bağımsız insan değerlendirmesi iddiası değildir.

## Birincil sonuç

Doğru yanıt sayısı / 112. Son checkpoint; hiçbir tohum veya ara checkpoint seçilmedi.

| Koşul | Tohum 145 | Tohum 146 | Tohum 147 | Ortalama doğruluk |
|---|---:|---:|---:|---:|
| C0 · Yalnız metin | 112/112 | 109/112 | 109/112 | %98.21 |
| C1 · Kök/ek bölümlemesi | 106/112 | 109/112 | 105/112 | %95.24 |
| C2 · Ek işlevleri | 104/112 | 105/112 | 101/112 | %92.26 |
| C3 · Cümle ilişkileri | 112/112 | 112/112 | 112/112 | %100.00 |

| Eşli fark | Ortalama yüzde puan | Üç tohumdaki aralık |
|---|---:|---:|
| C1-C0 | -2.98 | [-5.36, +0.00] |
| C2-C1 | -2.98 | [-3.57, -1.79] |
| C3-C2 | +7.74 | [+6.25, +9.82] |
| C2-C0 | -5.95 | [-7.14, -3.57] |
| C3-C0 | +1.79 | [+0.00, +2.68] |

Aralıklar tohumlar arasındaki min–maks değeridir; güven aralığı veya bağımsız genelleme belirsizliği değildir.

Yorum, tek bir tohumdan değil yukarıdaki bütün eşli farklardan yapılmalıdır. Aynı şablonların paylaşılması ve altı geliştirme ailesi, geniş genelleme iddiasını sınırlar.

**Bu pilotun yorumu:** Etiketli aday listesini eklemek (C2) yalnız metne göre ortalama 5,95 yüzde puan geride kaldı. Cümle ilişkilerini de vermek (C3), C2'ye göre 7,74 puan daha iyi ve yalnız metne göre 1,79 puan daha iyi. C3–C0 farkı bir tohumda sıfır, diğer ikisinde üçer doğru yanıttır. C0'ın zaten %98,21 olması güçlü bir tavan etkisine işaret eder. Sonuç, bu gösterim/veri/eğitim bütçesinde yapılandırılmış ilişki kaydının işe yaradığına dair sınırlı kanıttır; ek işlevlerinin tek başına genel başarı sağladığını göstermiyor.

## Soru türleri

Her hücre üç tohumdaki doğru sayısıdır. Paydalar her tohum için aynıdır.

| Koşul | Sahip /40 | Veren /32 | Alıcı /32 | Olay /8 | Belirsiz sahip /8 | Sahip yok /8 |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 40 / 39 / 37 | 32 / 32 / 32 | 32 / 30 / 32 | 8 / 8 / 8 | 8 / 7 / 7 | 8 / 8 / 6 |
| C1 | 38 / 38 / 38 | 32 / 32 / 32 | 28 / 31 / 27 | 8 / 8 / 8 | 6 / 6 / 6 | 8 / 8 / 8 |
| C2 | 32 / 33 / 29 | 32 / 32 / 32 | 32 / 32 / 32 | 8 / 8 / 8 | 4 / 4 / 2 | 4 / 5 / 3 |
| C3 | 40 / 40 / 40 | 32 / 32 / 32 | 32 / 32 / 32 | 8 / 8 / 8 | 8 / 8 / 8 | 8 / 8 / 8 |

| Koşul | Tüm soruları doğru bağlam /40 | Tüm soruları doğru aile /6 | Alıcıyı sahip söyleme | Kesilen yanıt |
|---|---:|---:|---:|---:|
| C0 | 40 / 37 / 37 | 6 / 4 / 4 | 0 / 0 / 0 | 0 / 0 / 0 |
| C1 | 34 / 37 / 35 | 4 / 4 / 4 | 0 / 0 / 0 | 0 / 0 / 0 |
| C2 | 32 / 33 / 29 | 4 / 4 / 3 | 0 / 0 / 0 | 0 / 0 / 0 |
| C3 | 40 / 40 / 40 | 6 / 6 / 6 | 0 / 0 / 0 | 0 / 0 / 0 |

## Ek bilginin kullanımı

Aşağıdaki kontroller aynı eğitilmiş adaptör üzerinde yapılır. Yeni eğitim değildir. Kayıtların kaldırılması veya değiştirilmesi dağılım değişimi de yaratır; tek başına nedensellik ispatı değildir.

| Koşul | Normal doğru /112 | Kanıt yok /112 | Başka bağlamın kanıtı /112 |
|---|---:|---:|---:|
| C1 | 106 / 109 / 105 | 63 / 73 / 64 | 59 / 61 / 58 |
| C2 | 104 / 105 / 101 | 59 / 65 / 60 | 61 / 59 / 63 |
| C3 | 112 / 112 / 112 | 53 / 39 / 49 | 59 / 60 / 56 |

Karıştırma sahiplik sorularının 40/40'ında farklı sahiplik cevabı taşır. Alıcı sorularının 28/32'sinde ve veren sorularının 24/32'sinde aynı cevap korunur. Bu nedenle toplam karıştırma puanından tek başına kanıta bağımlılık sonucu çıkarılmaz.

| Koşul | Farklı sahiplik kaydıyla doğru /40 (145 /146 /147) |
|---|---:|
| C1 | 2 / 0 / 3 |
| C2 | 4 / 0 / 3 |
| C3 | 0 / 0 / 0 |

Sembolik P143 çözümleyicisi bu dar geliştirme kümesindeki 112 alanın tamamını zaten doğru çıkarır. Dolayısıyla C3'ün bu kümedeki kazanımı olsa bile bunun kayıt okuma/sistemi kullanma mı, yeni muhakeme mi olduğu ayrılmalıdır.

**Ham yanıtların ek denetimi:** C3, başka bağlamın kanıtı verilen 40 sahiplik sorusunun her birinde, üç tohumda da bağlamın doğru sahibini değil **verilen yanlış kaydın sahibini** üretti: tohum başına 40/40 yanlış kaydı takip, 0/40 doğru bağlam cevabı. Bütün ek/rol bloğu birlikte değiştirildi; bu rol alanının tek başına müdahale testi değildir. Bulgular, ek kayda dayanmayı ve yanlış kayda duyarlılığı gösterir; çelişkiyi çözme veya hata dayanıklılığı göstermez. Bu analiz sonuç sonrası betimleyici tanıdır, birincil puanı değiştirmez. Kayıt takip denetimi (yerel kayıt)

Normal değerlendirmedeki 48 yanlış yanıtın tamamı incelendi. C0'ın altı hatası dört sahiplik ve iki alıcı hatası; C1'in 16 hatası altı sahiplik ve on alıcı hatası; C2'nin 26 hatasının tamamı sahiplik hatasıdır. Hatalar eşanlamlı ifade farkından ibaret değildir: belirsizliği tek kişiye indirme, belirtilmemiş sahibi uydurma, yanlış kişi veya eksik/anlamsız yanıt içerir. Bu inceleme ajan değerlendirmesidir; bağımsız insan puanlaması değildir.

## Kaynak maliyeti

| Koşul | Ort. istem tokenı | Ort. 128 adım eğitim süresi | Tepe eğitim belleği (en yüksek) |
|---|---:|---:|---:|
| C0 | 49.9 | 197.0 sn | 2.016 GiB |
| C1 | 125.2 | 202.8 sn | 2.014 GiB |
| C2 | 297.7 | 218.1 sn | 2.014 GiB |
| C3 | 351.7 | 213.8 sn | 2.014 GiB |

Eğitim süreleri yükleme, veri hazırlama, dosya kaydı ve yanıt üreterek değerlendirmeyi içermez. Bellek PyTorch'un ayırdığı tepe eğitim belleğidir. Her kolun 128 adımı aynı padding dahil 524.288 konumu işler; etkin token sayısı farklıdır. Aynı tensör boyutu tam eşit FLOP veya çıkarım maliyeti değildir.

Üç tohum ve bütün kontrollerin toplam duvar süresi: **125.5 dakika**.

Eğitim ve değerlendirme 27 Kasım 2026 Türkiye saatiyle **01:07**'de tamamlandı. Hızlar sıralı yerel koşuların gözlemidir; çalışma boyunca diğer yükler ve saat hızları değişebileceğinden kollar arası küçük süre farklarını mimari hız kazancı olarak yorumlamıyoruz.

## Denetim ve sınırlar

- P21, model checkpoint'i, BPE ve P145 eğitim/özellik kaynaklarının özetleri korundu.
- Her tohumda dört adaptör aynı başlangıç özetine, örnek sırasına ve yanıt tokenı bütçesine sahip.
- 12 kaydın tamamında 128 sonlu kayıp/gradient adımı doğrulandı; 182.492.928 ana parametre donuk kaldı.
- Eğitim öncesi modelin yanıtları her koşul için üç tohumda bire bir aynı.
- Birincil ölçüm sabit exact-match. Eşanlamlı doğru yanıtları kaçırabilir; ham yanıtlar ve hatalar korunur.
- Mevcut 84 metin ve eski kapalı TEST açılmadı/değiştirilmedi. P145'in eski sonuçları korunur.

Makinece okunur karşılaştırma (yerel kayıt) · Tablo (yerel kayıt) · Yanlış yanıtlar (yerel kayıt) · Ön kayıt (yerel kayıt) · Yürütme kaydı (yerel kayıt)
