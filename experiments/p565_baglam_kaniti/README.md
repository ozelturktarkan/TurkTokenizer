# P565 · P564’teki kabul ve retler için ek bağlam denetimi

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Hazırlık makbuzu](preparation.json) · [Önceki inceleme](../p564_kabul_ve_ret/KOSU-INCELEMESI.md)

BASLAT.cmd dosyasını çift tıklayın. Tek yerel CPU koşusunda P185, P564 dar, P564 bağlam ve P565 karşılaştırılır. P563’ün 153 kayıtlı bölümünü ve P564’ün kapatılmış kararlarını kullanır. P21, seçilen A3 yolları ve eşikler sabittir. Model çalıştırması, eğitim, kalibrasyon, ağ erişimi, eşik araması, üretim değişikliği veya kapalı TEST yoktur.

## Dört grup

| Önceki karar gerekçesi | Sayı | P565’in denetlediği kanıt |
|---|---:|---|
| Ortak rakip | 28 | İki seçicinin aynı rakibi önermesi tek başına P185 kabulünü engellemez. |
| P546 ve seçici | 19 | Aynı -DIK ve iyelik zincirinde doğrudan ad başı aranır. İlgi eki, öbek sınırı, nesne ve yüklem bağlantısı incelenir. |
| Gelecek zaman ve sıfat-fiil | 5 | Aynı kökte sıfat-fiil rakibi, yalın ad başı ve başı izleyen ayrı çekimli yüklem birlikte aranır. |
| Riskli kabul | 11 | Ayrılma hâli ve -ki, eylem adı ve ad tamlaması, ikinci kişi iyeliği ve kişi uyumu denetlenir. |

Bu 63 konumda 42 kayıp, yedi doğru kazanım, yedi engellenen yanlış, dört yeni yanlış ve üç belirsiz kabulün BPE’ye dönüşü bulunur. Ek 49 kontrol, 39 doğru kazanım ve 10 engellenen yanlıştan oluşur. Toplam 46 kazanım ve 17 engelleme adres ve kimlik dizisiyle izlenir. 63 hedef ve 49 kontrol P564 kayıtlarına göre ölçüm sırasında ayrılır. Bu sayıların hiçbiri P565 için peşinen elde edilmiş bir sonuç değildir.

## İşleyiş

P565 bütün ham metin birimlerini aynı kurala göre inceler. Karar girdileri P21’in grup sınırları, ham sözcükler, aday yolları ve P564 kapanmış karar kanıtlarıdır. Yalnız P564 bağlam kuralının P185’ten ayrıldığı yerlerde değişiklik yapılabilir. Fiziksel kimlikler ya P185’ten ya da P564 bağlamdan aynen alınır. Farklı bir aday seçilemez. Adres, ölçüm grubu, kaynak etiketi ve doğru adayın varlığı karar sırasında kullanılmaz.

Kararlar önce iz dosyasında kapatılır. Sonra P564’ün 28.450 kaynak konumu eski kayıtlarla doğrulanır. DEV’de 23.478, P225 webde 4.972 konum var. Webde 3.148 tam yol ve 3.788 kök ölçümü örtüşür. Üç belirsiz tam yol yeniden kabul edilirse bunlar kazanım sayılmaz. Bir yanlışın BPE’ye dönmesi yanlış engellemedir. Geri kazanım, önceden kaybedilen doğru P185 kabulünün aynı kimlik dizisiyle dönmesidir.

21.975 P185 doğrusunun içindeki 4.218 ortak ret ayrıca raporlanır. 515 panel konumundaki 489 hedef için 484 eski doğru kabul, beş ek öneri ve 26 açık konum ayrı gösterilir. P546’nın kayıtlı öneri kontrolü son kabulden ayrı tutulur. Değerlendirme P564 sonuçları görüldükten sonra aynı geliştirme verisinde yapılır. Genelleme başarısı veya bağımsız test sonucu iddiası taşımaz.

## İzleme

Ana klasörde status.json ve LATEST_RUN.txt, koşu klasöründe run.log bulunur. Kesintide aynı başlatıcıyı açın. Kararlar kapanmışsa ölçümden devam edilir. Daha önce tamamlanan koşuda yalnız kayıt doğrulaması yapılır.

Bitince SONUC.md içindeki bağlantılardan inceleme_63.tsv, kontrol_49.tsv, kazanim_46.tsv, engellenen_17.tsv, kayip_42.tsv, yeni_yanlis_4.tsv ve diğer tablolara ulaşabilirsiniz. degisenler.tsv P564 bağlamdan ayrılan kararları gösterir. Tüm kararlar kararlar.tsv.gz içinde yer alır.
