# P554 · “Geldiği” ve “değiştirmediği” için yerel bağlam kanıtı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P553 incelemesi](../p553_kosul_kaniti_ve_tur/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek yerel CPU deneyi başlatır. P21 kilidi ve kaynak makbuzları denetlenir. Koşu günlüğü runs altındaki run.log dosyasına, ilerleme status.json dosyasına yazılır. Aynı hazırlıkta kapanmış öneri makbuzu varsa öneriler yeniden üretilmez. Son denetim tamamlanınca SONUC.md ve BAGLANTILAR.md yayımlanır. COMPLETE yalnızca ölçümün ve dosya denetiminin tamamlandığını gösterir. Kayıplar da rapora girer.

## Araştırma sorusu

P553’te 21 yerel eylemin ve 20 açık dış yüklemin konumu ile kaynak yolu bulundu. P547’de kaybedilmiş 18 seçimin 15’i eski yanlış seçimden başlanınca düzeldi. Kalan iki açık yüklemli örnekte, aynı kök ve çekimdeki sıfat-fiil adayından ad adayına geçmek için hangi ek kanıt yeterli olur? Eksiltili “olduğu takdirde … isteyeceği için mi?” sorusunda dış yüklem ve tür değişimi beklenmiyor. Bu kayıt iki hedefin paydasına katılmaz.

| Hedef | P553’te kalınan nokta | Ek koşul |
|---|---|---|
| geldiği takdirde | “tamamlayabileceklerini” ile “bildirmişler” bağlanıyor. Dış yüklemde iki kök var. | Doğrudan çekimler kip ve kişide uzlaşmalı. İki kökün çatı yolları bir ettirgenlik adımıyla ilişkili olmalı. Belirtili nesne ve iç eylem birlikte aranır. |
| değiştirmediği takdirde | “kesileceğini” ve “okudum” arasında bağ var. “Sosyalisleri” için aday yok. | Tek aday boşluğu, büyük harfle başlayan bir özel ad öbeğinin içinde kalmalı. İyelikli baş, ilgeç, tamlayan, iç eylem, sıfat-fiil ve nesne yolları ayrıca doğrulanır. |

İki kolda da gelecek sıfat-fiili, üçüncü kişi iyeliği ve belirtme aynı ad yolunda aranır. Dış yüklemin ardından cümle sınırı gerekir. Bağlantı P553’ten gelir. Kural sözcük adresine, hedefin yazımına veya kaynak etiketine bakmaz. Eksik arama ile tamamlanmış ama adaysız arama ayrılır. Özgün “Sosyalisleri” yazımı ve P21 adayları korunur.

## Karşıt denetimler

- TRAIN içinden ayrı bir doğal örnek seçildi. “Katılmayı seçmediğim takdirde …” satırında kaynak sıfat-fiil gösteriyor. Bu etiket öneri makbuzu kapandıktan sonra karşılaştırılır. Satır 164 konumun dışındadır.
- Dört tasarımda “geldiği gün”, “değiştirmediği karar” ve iki çift tireli ara söz kullanılır. İki başlangıçtaki seçimler ayrı gösterilir. Sıfat-fiil girişinin korunması davranış denetimidir.
- Dört ek denetimde özgün yazım sabitken yalnız deneme kopyasındaki tek dayanak çıkarılır. Sırayla “üstünü”nde belirtme, “de”de bağlaç, “Partisi”nde iyelik ve “ilişkisinin”de ilgi kanıtı kaldırılır. Her kayıtta P553 ve P554 aynı eksiltilmiş bağlamı görür.
- Dokuz karşıt tek bir doğruluk oranına çevrilmez. “İstedikleri” ve daha önce doğru seçilmiş 100 TRAIN, 8 DEV ve 2 P225 sıfat-fiili de ayrıca izlenir. Bu 110 konum mevcut kontrol ve panelin alt kümesidir.

## Sayım ve sınırlar

1. Her iki başlangıç için 18 eski kayıtta tam çözümleme anahtarı karşılaştırılır. İlk seçimin 18 doğruyu tutması ile eski yanlıştan 15 kazanımı koruyup iki hedefi geri alması ayrı sayılır. Bu 18 kaydın tümü kaynakta ad etiketlidir.
2. 21 koşulun üçü 146 kontrol içindedir. Birleşimde 164 farklı konum vardır. 142 önceki eşleşme adres bazında izlenir. Dört açık kayıt ayrı raporlanır.
3. DEV ve P225 web panelinde 515 konum hem önceki karardan hem kayıtlı başlangıçtan değerlendirilir. 489 koruma için aynı konumda hem kanonik anahtar hem fiziksel ID dizisi aranır. Doğru adayı bulunmayan 15 konum ayrı kalır.
4. Koşu klasöründe hedef_2.tsv, eksilti_1.tsv, koruma_15.tsv, karsit_9.tsv ve sifat_fiil_110.tsv ayrıntıları bulunur. Bağlamlar ve iki yöndeki kararlar BAGLANTILAR.md dosyasındadır. sonuclar.json ile receipt.json ölçümü ve dosya özetlerini içerir.

Yerel geliştirme ve regresyon incelemesidir. Yüklem bağları ajan taslağıdır. Adayların içinde kaynak yolunun bulunması o yolun tek başına seçildiği anlamına gelmez. Eğitim, A2 kalibrasyonu, etiket düzeltmesi, kapalı TEST kullanımı veya kararlı sürüme uygulama yok.
