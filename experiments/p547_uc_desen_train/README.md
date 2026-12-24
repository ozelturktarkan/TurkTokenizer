# P547 · Üç ortak desenin TRAIN denetimi

[Başlatıcı](BASLAT.cmd) · [Plan](plan.json) · [Durum](status.json) · [P546 incelemesi](../p546_ortak_baglam/KOSU-INCELEMESI.md)

Bu klasördeki **BASLAT.cmd** dosyasını çalıştır. Yerel CPU ve mevcut Python ortamı kullanılır. Günlük runs altındaki koşunun run.log dosyasına yazılır. Durum hem burada hem koşu dizinindeki status.json içindedir. Tamamlandığında SONUC.md ile UC-ORNEK.md oluşur. Aynı hazırlıkla yeniden başlatılırsa makbuzu doğrulanan TRAIN parçaları atlanır. Başlatıcı çalışan ikinci bir kopyaya izin vermez.

## Karşılaştırma

P546’nın kazandıran üç karşılaştırması doğrudan sabitlenmiş baglam.py içinden çağrılır.

- **Sağ ad başı** aynı kök ve iyelikte -DIK adlaşması ile sıfat-fiili karşılaştırır.
- **Değerlendirme yüklemi** ad, iyelik, bulunma ve ek fiil yolunu sıfat ile ek fiil yoluyla karşılaştırır.
- **Etkin kök ve edilgen çatı** kişi bildiren ad başı, yönelme, yeterlik ve fail kanıtlarını birlikte inceler.

P185’in A3 sıralaması ilk tercihi verir. Tek adaylı konumda puanlama atlanır. Çok adaylı konumda aynı P185 seçicisi ve kanonik anahtar sırası kullanılır. İlgili üç desenin zorunlu giriş biçimini taşımayan ilk tercihler korunur. Alternatif için tek bir desteklenen rakip, tamamlanmış arama ve tekil kodlama aranır. P546’daki çatışma ertelemesi sürer. Adaylar değişmez. Yeni bir A2 kabulü veya BPE kararı üretilmez.

## TRAIN

P542’nin 27.512 cümlesindeki 364.498 kaynak konumu, cümle kimliği ve ham bağlam imzası üzerinden doğrulanır. P542’nin uygun bulduğu 295.907 konum incelenir. 55 ayrılmış kontrol ve diğer dış konumlar tarama paydasına sokulmaz. P11 önbelleği ve P21 farkı birleştirilir. Her uygun konumda anahtar sayısı ve sırası arşiv özetiyle karşılaştırılır. Komşular P21 ham metin sınırlarında okunur. Rakip taşıyan konumlarda fiziksel yollar ayrıca P21’den doğrulanır.

Eğitim kaydından yalnız yüzey, cümle ve belge alanları karar hazırlığında kullanılır. Önerilerin ve 515 konumun makbuzu kapandıktan sonra P435 kaynakları ve P546 sonuçları karşılaştırılır. TRAIN’de erişilebilir tam kanonik çözüm esas alınır. Aday eksiği ve ölçülemeyen konumlar ayrı sayılır. Kayıp veya puan düşüşü çıkarsa rapora olduğu gibi yazılır. Eşik aranmaz.

**Panel dışı kök** P185’in ilk tercihindeki kökün 515 konumdaki bütün adayların kök kümesinde yer almamasıdır. TRAIN kayıtlarında modelin o kökü hiç görmediğini göstermez. Kök ve belge sayıları ayrıca raporlanır. Aynı kökün tekrarlanan kullanımları ayrı konum, tek kök sayılır.

## 515 konum ve üç tanı

| Panel | Konum | P546 eşleşmesi | Benzer kontrol | Eksik aday |
|---|---:|---:|---:|---:|
| DEV | 412 | 390 | 22 | 12 |
| P225 web | 103 | 99 | 3 | 3 |
| Toplam | 515 | 489 | 25 | 15 |

515 konumda başlangıç P185’tir. Üç desen yeniden değerlendirilir. P546 önerileri başlangıç olarak verilmez. Eşleşme için DEV’de anahtar, P225’te anahtar ve fiziksel dizi aranır. Koruma için ayrıca P546’daki 489 eşleşmenin her birinde anahtar ve kimlik dizisi birebir karşılaştırılır. İlk 484 kazanım ile beş yeni kazanım ayrı izlenir. 25 benzer kontrol ilk 484’ün içindedir.

“Ettiklerini” ve “vardıklarını” için koşut yan cümle, “ister” için tekrar, öbek hâli ve yüklem işaretleri gösterilir. Kişi ve bağlaç kararları tanı kapsamındadır. P546’nın bu dallardaki alternatifleri uygulanmaz. Komşuda bir adayın bulunması o okumanın seçildiğini tek başına kanıtlamaz.

## Çıktılar

- train_01 ile train_06 arasındaki sıkıştırılmış kayıtlar bütün uygun konumların ilk tercihini ve ilgili rakiplerin izlerini taşır.
- train_karsilastirma.tsv üç yapısal karşılaştırmadan en az birine giren konumları gösterir. kazanimlar.tsv ve kayiplar.tsv erişilebilir referanslardaki değişimleri ayırır.
- panel_515.tsv, panel.json, UC-ORNEK.md ve uc_ornek.json panel sonuçlarını, komşuları ve durma gerekçelerini gösterir.
- sonuclar.json, SONUC.md, kontroller.json, oneri_makbuzu.json ve receipt.json sonuçları ve denetim kayıtlarını saklar.

P185, TRAIN verisi üzerinde daha önce eğitilmiş bileşenler içerir. DEV ve web paneli geliştirme sırasında incelendi. Buradaki sayılar bağımsız bir test ya da dil modeli karşılaştırması sağlamaz. Eğitim, kalibrasyon, kaynak değişikliği, kapalı TEST erişimi ve üretim dağıtımı yapılmaz.
