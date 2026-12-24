# P493 · Ortak karar denetimi

**6.887 izde önceki yol kümesinden farklı 0 kayıt var.** 218 sorudaki 218 öneri yeniden üretildi. 60 varlık adresinde 55 eski öneri yeniden üretildi, 5 adres yine ertelendi.

56 yapay sınama geçti. Önceki öneriler yalnız karşılaştırmada kullanıldı.

## Önceki yol kümeleriyle karşılaştırma

| Kapsam | Toplam | Aynı öneri | İki erteleme | Kayıp | Farklı öneri | Yeni öneri |
|---|---:|---:|---:|---:|---:|---:|
| Tüm sorular | 389 | 232 | 157 | 0 | 0 | 0 |
| Kaynak farkları | 218 | 218 | 0 | 0 | 0 | 0 |
| Kaynak kontrolleri | 122 | 11 | 111 | 0 | 0 | 0 |
| Soru dışı paket önerileri | 66 | 66 | 0 | 0 | 0 | 0 |
| Varlık ve hareket | 60 | 55 | 5 | 0 | 0 | 0 |
| Eski çekim | 13 | 12 | 1 | 0 | 0 | 0 |

Alt gruplar kesişir. 60 adresin yedisi paketlerde de bulunur. Boş kalan iki karar destek sayılmaz.

## 218 soru ve kaynak kontrolü

197 adresteki 218 soruda 51 tek yol, 156 son etiket çifti, 11 başka çoklu öneri ve 0 erteleme var. 122 kontrolde kaynakla kesişmeyen 0 öneri bulundu. 24 çiftin 0 tanesinde öneriler ayrılıyor.

389 soru (yerel kayıt) · Kontroller (yerel kayıt) · Çoklu yollar (yerel kayıt) · Çiftler (yerel kayıt) · Açık ilişkiler (yerel kayıt) · Eski rakipler (yerel kayıt)

## Varlık ve hareket

60 adreste 53 varlık, 2 hareket ve 5 erteleme var. 53 adreste birden fazla P21 yolu kaldı. P489’un 13 ek çekim önerisi için dağılım 12 varlık, 0 hareket ve 1 erteleme.

0 izde çözülemeyen yönelme, çelişki veya farklı genel öneri kaydedildi. Önceki seçimden sapmalar ile aynı bağlamdaki kural ayrılıkları ayrı dosyalarda gösterilir.

Varlık kararları (yerel kayıt) · 13 eski çekim (yerel kayıt) · Değişimler (yerel kayıt) · Kural ayrılıkları (yerel kayıt) · Soru dışı öneriler (yerel kayıt)

Ajan taslağı. Aynı TRAIN kayıtlarını yeniden üretmek bağımsız doğruluk ölçmez. İki doğal hareket örneği de “varmıştı” biçimindedir. P21, etiketler ve üretim sabittir. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
