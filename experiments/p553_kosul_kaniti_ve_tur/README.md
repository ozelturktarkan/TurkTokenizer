# P553 · Üç yüklem ve 13 virgülsüz tür kararı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P552 incelemesi](../p552_takdirde_bag_ve_tur/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek yerel CPU koşusu başlatır. Durum status.json dosyasına, günlük runs altındaki koşunun run.log dosyasına yazılır. Aynı hazırlıkla yeniden başlatıldığında makbuzla kapanmış öneriler tekrar hesaplanmaz. Denetim tamamlanınca SONUC.md ve BAGLANTILAR.md yayımlanır. COMPLETE, ölçüm ve dosya bütünlüğü kontrollerinin tamamlandığını gösterir. Kayıp olması durumunda sonuç ayrıca raporlanır.

## Hedefler ve karşılaştırma

P552’nin bağ taslağı (yerel kayıt) ve başlangıç yolları (yerel kayıt) aynı kalır. Önceki 21 konumun 18’i P547’de doğru ad yolundan sıfat-fiile dönmüş tarihsel kayıplardır. İlk doğruyu korumayı ve sondaki yanlıştan geri dönmeyi ayrı ölç. 16 ranker_fit ve iki fit örneğinin tamamında kaynak türü ad. Bunlar gelişim kayıtlarıdır. Bu dağılımdan genel bir ad seçimi kuralı çıkarılamaz.

| Önceden ayrılan kayıtlar | Konum | İnceleme |
|---|---:|---|
| P552’de ertelenen yüklemler | 3 | “kararlıydı”, “verdi”, “ister” |
| Yüklemi bulunmuş virgülsüzler | 13 | P547’nin son seçiminde tür ve tam yol değişimi |
| Önceki kazanım ve eksiltili soru | 2 | “bıraktığı” ve “olduğu … için mi?” |
| P551’in üç koşulu | 3 | “bulunduğu”, “etmediği”, “istedikleri” |

Alt kümeler P552 kayıtlarından belirlenir. Seçim kodu adresi, grubun adını, kaynak etiketini veya beklenen yüklemi kullanmaz. P552’nin kararları aynı adaylarda yeniden hesaplanır. Öneriler kapatıldıktan sonra aynı konum, yüzey ve uygun yollar arasındaki kaynak çekimi denetlenir. Yüklemde tek çözümleme seçildiği varsayılmaz. 21 yerel eylem ve 20 açık çekimli yüklem vardır. Eksiltili soruda doğru erteleme ayrıca ölçülür. İki koşul aynı cümlede ortak yükleme bağlanır. Üç kapsam yorumu ayrıca izlenir. Bağlar ajan taslağıdır.

## Aynı başlangıçta dört ölçüm

- **P552** önceki kararları ve tarama izlerini yeniden üretir.
- **Yalnız bağ** ad–fiil rekabetinde iki kanıt arar. Mastar sonrasında zarfa ve iyelikli yönelmeye elveren ara birim varsa iç virgülden sonra kısa bir aralıkta ek fiilli yüklem aranır. Cümle sonunda yalın ada rakip çekimli yolda tek çekim, önceki belirleyicili ad veya belirtme hâlli iyelikli fiilimsi gerekir. Tür için önceki açık virgül koşulu sürer.
- **Yalnız tür** P552’nin bulduğu yüklemleri kullanır. Virgülsüz durumda ilgeç ve bulunma hâlli ad okuması, uyumlu aday çifti, yargı sonunda tek kök ve ek bağlam kanıtı aranır. Çekimli ad öbeği, belirleyicili ad, sıfat ve yardımcı fiil ya da içteki iyelikli eylem ile dış yargının bağlantısı değerlendirilebilir.
- **Birlikte** yeni bulunan yüklemleri de tür kararında kullanır. İç virgül geçişi kendi başına virgülsüz geçiş izni vermez. Belirsiz bağlam, rakip kök, çift tire ve açık yüklem eksikliği yeni tür geçişini engeller. “İstedikleri” sıfat-fiili ayrı kontrol edilir. 13 konumluk alt küme yeni bulunan yüklemlerle genişletilmez.

## Denetim ve çıktılar

Üç eski koşul 146 kontrolün ve 142 eşleşmenin içindedir. 18 ek kayıtla 164 farklı TRAIN konumu vardır. Dört eski uyuşmazlık ayrı raporlanır. 515 panel konumunda P552’den devam eden kol ve P185 başlangıcına dönen -DIK kolu için 390 DEV ve 99 P225 web eşleşmesinde hem kanonik yol hem fiziksel kimlik dizisi karşılaştırılır. Doğru adayın eksik olduğu 15 konum seçici hatası sayılmaz. Koşul kuralının panelde kaç kez çalıştığı ayrıca belirtilir.

Koşu klasöründe eksik_3.tsv ve virgulsuz_13.tsv iki ana soruyu, kanit_21.tsv tüm kararları, takdirde_21.tsv konumları ve aday_izleri.tsv arama adımlarını içerir. tur_18.tsv iki başlangıcı, kontrol_146.tsv, ayri_4.tsv ve panel_515.tsv korumayı gösterir. Makbuzlar oneri_makbuzu.json ve receipt.json dosyalarındadır.

P21 sabit, P185 mevcut A2’siyle deney tabanı, P543 A iç karşılaştırmadır. Eğitim, kalibrasyon, yeniden puanlama, etiket veya üretim değişikliği yoktur. Kapalı TEST açılmaz.
