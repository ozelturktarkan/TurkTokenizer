# P522 · Dar koşulun 1.036 değişikliği

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Üç koşul tek yerel CPU koşusunda ölçülür. [Durum](status.json) ve koşunun `run.log` dosyası ilerlemeyi gösterir. Başarıyla tamamlandığında bu klasörde `SONUC.md` oluşur. İzlerin kapandığı doğrulanmış bir koşu kesilirse aynı başlatıcı kayıtlı izlerle devam eder.

[P521 incelemesi](../p521_dort_dal_uyumu/KOSU-INCELEMESI.md) · [Yöntem](YONTEM.md) · [Hazırlık makbuzu](preparation.json)

## Önceki sonuç ve hedef

P521’in dar koşulu, P520 E’ye göre 1.036 konumdaki öneriyi değiştirmişti. Bunların 947’sinde kaynakla eşleşti. Kalan 89 uyuşmazlığın 22’sinde eski bir doğru kaybedilmiş, 45’inde çoklu listeden yanlış tek adaya geçilmiş, 22’sinde eski yanlış başka bir yanlışla değiştirilmişti.

| Dal | Uyuşmazlık | Korunacak eşleşme | Toplam |
|---|---:|---:|---:|
| K02.2 · Tür adı | 14 | 375 | 389 |
| K16.2 · Gelecek sıfat-fiili | 0 | 4 | 4 |
| K15.3 · Niteleyen -CA | 62 | 508 | 570 |
| K04.2 · Yalın iyelikli baş | 13 | 60 | 73 |
| **Toplam** | **89** | **947** | **1.036** |

## Tek koşuda üç karşılaştırma

1. **Dar** koşul önceki kararı 295.907 uygun TRAIN konumunda yeniden hesaplar. Kayıtlı P521 izinden ayrılırsa karşılaştırma durur.
2. **Yapı** koşulu zamir ve eşitlik hâli, yoksunluk ve niteleme ekleri, tarz zarfı ve özel ad gibi özgün aday yollarını karşılaştırır.
3. **Yapı ve bağlam** koşulu yapısal kararları korur. Kalanlarda yakın eylemi, sağdaki adın hâlini, iyelik ilişkisini, derece ifadesini ve ad öbeğini inceler.

Bütün 1.036 konum aynı kurallardan geçer. 89 ve 947 adreslik listeler karar vermek için kullanılmaz. 947 eşleşmenin ne kadarının korunduğunu sonuç gösterecek. Herhangi bir kayıp ayrıca raporlanır.

## Sonuçları okurken

- `odak_89.tsv` her uyuşmazlığın eski ve yeni yollarını gösterir. `koruma_947.tsv` eski eşleşmeleri, `degisimler.tsv` en az bir önerisi değişen adresleri içerir.
- `risk_17.tsv` dokuz eski seçici riski ile dokuz çoklu destek kaybını içerir. İki listede ortak bir adres var.
- `kosullar.tsv` tüm alanı, dört dalın 11.613 konumunu ve kontrol gruplarını karşılaştırır. `dallar.tsv` yalnız 1.036 konumu dallara ayırır.
- `celiski_100.tsv` açık kalan çelişkileri, `kaynak_incelemesi.tsv` farklı kaynak okumalarının incelenebileceği örnekleri gösterir. Hiçbir etiket değişmez.

P522 aynı TRAIN üzerinde geriye dönük bir geliştirme denetimidir. Öneri artışının çalışır modele ya da görülmemiş sözcüklere aktarımı ölçülmez. P21 ve eski seçimler sabittir. Ağ, eğitim, kalibrasyon ve kapalı TEST kullanılmaz.
