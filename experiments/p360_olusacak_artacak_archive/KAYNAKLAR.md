# P360 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Özet](summary.json) · [Makbuz](receipt.json)

## Hedefler

P359 devri (yerel kayıt) ile aynı cümlenin 13 adresi eşleştirildi. Satır numaraları birden, karakter, sözcük ve eğitim dizinleri sıfırdan başlar.

| Adres | P8 satırı | P15 satırı | Başlangıç | P21 üstveri satırı | İç birim | P21 iç satırı | P259 satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.337.45/5 | 508894 | 26668 | 38 | 202914 | 10 | 30087 | 29417 |
| 3.337.45/9 | 508898 | 26668 | 77 | 202917 | 18 | 30091 | 29421 |

- P8 izleri (yerel kayıt), P15 TRAIN (yerel kayıt) ve cümle kayıtları (yerel kayıt) yüzey ve etiketleri koruyor. Öbekler ve bağlar (yerel kayıt) yorum katmanıdır. Kaynak sınırları değiştirilmedi.
- Kök ve ek tercihleri (yerel kayıt), taslak (yerel kayıt) ve aday kanıtı (yerel kayıt) ayrı kaydedildi. Kaynak `oluş+Verb+Pos+Fut+A3sg` yerine P15’te bulunan `oluş+Verb+Pos^DB+Adj+FutPart+Pnon` önerildi. `art+Verb+Pos+Fut+A3sg` korundu.
- Eğitim izlerinde (yerel kayıt) oluşacak için [913618, 913621) aralığındaki 913620 işaretli. Öneri 913618. Artacak için [913635, 913638) aralığındaki 913637 korunuyor. Dizinler P21 üstverisi ve `training-labels.npz` ile doğrulandı. Kaydedilen öneri uygulanmadı.
- Önceki kararlar (yerel kayıt) P359’daki “kayıplarımız”ı ve [P351’deki “bakmaya gider gibi”](../p351_ki_gibi_archive/SONUC.md) kararını karşılaştırma olarak taşıyor. P23’ün bu bağlamlarla kesişen iki adresi ana hedeflerle örtüşmüyor.

## Söz dizimi karşılaştırması

[Özlem Çetinoğlu, Building a Lexical Functional Grammar for Turkish, örnek 223](https://research.sabanciuniv.edu/id/eprint/14355/1/OzlemCetinoglu.pdf#page=129) “gibi” ile “görün-” arasındaki yapıda iç fiilin kişi uyumu taşıyabildiğini gösterir. Örneğin zamanı ve kişisi buradaki “artacak”tan farklı. Kaynak, çekimli fiilin mümkün olduğuna dayanak sağlıyor. Bu çalışmanın hedef etiketleri yerel cümle üzerinden değerlendirildi.

## Kapsam ve sınırlar

Tarama (yerel kayıt) 27.512 P15 TRAIN cümlesinde 364.498 sözcük üzerinden yapıldı. Dağılım (yerel kayıt) ve [karşılaştırmalar](karsilastirma.json) örtüşen grupları ayrı gösteriyor.

| Grup | Konum | Kaynak dağılımı veya seçim ölçütü |
|---|---:|---|
| İki hedef yazım | 8 | Türkçe küçük harfle 5 oluşacak ve 3 artacak, kaynakların tamamı Fut+A3sg |
| Arada sıfat olan dizi | 17 | 9 çekimli ve 8 sıfat-fiil. 16 farklı metin |
| acak/ecek sonu ve gibi | 15 | 11 çekimli, 2 sıfat-fiil ve 2 yiyecek adı |
| Bu 15 içinde gibi görün… | 3 | Üçü de çekimli. Hedef dahil |
| Bu 15 içinde gibi gözük… | 1 | Kaynak sıfat-fiil |
| Öncesinde sözcük bulunan gibi görün… | 22 | Gibi öncesinde belirli bir tür koşulu yok |
| Aynı belgedeki acak/ecek sonları | 7 | 4 çekimli ve 3 sıfat-fiil |

Önbellek (yerel kayıt), önceki kayıtlar (yerel kayıt), adaylar (yerel kayıt) ve sözlük parçaları (yerel kayıt) 79 konumda 62 yazım ve 263 yolu kapsıyor. 68 üstveri kaydı, 9 tek aday sıklığı ve 2 kayıtlı açık var. Açıklar “yüzer” ile “Yapar” karşılaştırmalarına ait. İki hedef için de kaynak ve tercih anahtarı hazır.

Destek sayıları (yerel kayıt) P21 doğal iç eğitim sıklıkları ve P17 yazılmış hedefleri üzerinden doğrulandı. Artacak için doğal iç eğitimde bir, P17’de bir çekimli hedef var. İki yazım da P259’da görülmüş biçim. P21 ve P259 kayıtları (yerel kayıt) aynı iç seçimlere dayanıyor. Eğitim veya puanlama çalıştırılmadı.

[Desen kayıtları](DESENLER.md) bu aşamaya 102 cümle kimliği, 101 farklı metin, 37 belge ve 1.511 konum bağlıyor. 747 adres eskiden vardı, 764 adres eklendi. Eski 759 kart korundu. Açık konular (yerel kayıt) ve P361 devri (yerel kayıt) ayrı kaydedildi.
