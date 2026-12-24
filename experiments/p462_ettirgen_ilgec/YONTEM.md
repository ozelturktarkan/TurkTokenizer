# P462 · K18.2 için iki farklı ortak baş

## Kapsam

[P461 incelemesi](../p461_paylasilan_bas/KOSU-INCELEMESI.md) iki bağlaçta ortak belirtme adayı bulmuş, eylem koşulunda durmuştu. Bu iki konum önceden görüldü. Beklentiler (yerel kayıt) geliştirme amaçlı ajan önerileridir. Bağımsız ilişki etiketi yoktur.

| Bağlaç | İki öge | Beklenen ortak baş | Ayrı denetim |
|---|---|---|---|
| 2.1.5387/7 | şiddetini veya aralığını | değiştirebilirsiniz | sesin hızını, … |
| 2.1.2928/11 | hataları ve uyarıları | için | sistem günlüğünü denetlemek |

[Tarama](izler.py) P453’ün kayıtlı 84 cümlesini, noktalamasını ve 1.220 sözcüğün fiziksel adaylarını kullanır. 20 “veya” ve 18 “ve” aynı [algoritmadan](bag.py) geçer. Bağlantı işlevi yalnız ham birimler, P21 adayları, grup sınırları ve kontrol engellerini alır. Hedef adresleri, kaynak yolu ve önceki puanlar girdi olmaz. Eski 54 kontrol ve P416’nın üç yazım ve 52 aday eksikliği adresi ayrı kalır.

## İki öneri

**Ettirgen eylem.** Bağlacın yanındaki adların ikisinde de belirtme aranır. Sağdaki ilk sözcükte fiil kökünden sonra tek ettirgenlik, isteğe bağlı yeterlik ve olumsuzluk, zaman veya kip ve kişi aynı adayda olmalıdır. Fiil kökü listesine “değiş” eklenmez. Yalın fiil, edilgen, sıfat-fiil veya farklı adaylardan birleştirilmiş ekler bu öneriyi açamaz. Kural yeni ettirgenler için geçişlilik varsayımını sınar. Her ettirgenin nesne alacağı sonucunu vermez.

**Liste kapsamı.** İkili bağlantıdan ayrı olarak tamlayan, ilk ad ve tek virgül aranır. Tamlayanda ilgi hâli, üç adın her birinde aynı yolda üçüncü tekil iyelik ve belirtme gerekir. Virgül yalnız bu alt ölçümde aşılabilir. İkili bağlantının ikinci kişi adayları saklanır. [P312’deki](../p312_ekran_okuyucusu_archive/SONUC.md) “Okuyucusu’nun” korunan konumdur.

**Ortak ilgeç.** “İçin”in fiziksel ilgeç adayı ile “iç-” emir adayı ayrı kaydedilir. Eşgüdümlü iki adın her birinde yalın ad kökü, isteğe bağlı çoğul ve üçüncü kişi iyeliği aranır. Bu yollarda dış hâl bulunmaz. Öncesinde yalın ad ve iyelikli ad, sonrasında yalın ad, iyelikli belirtili nesne ve mastar gerekir. Sonraki nesne için türemiş adlar da uygundur. Bu dar çevre koşulu, “için” ile biten bağlamsız bir komutta acele karar vermeyi engeller. “Sistem günlüğünü denetlemek” ayrı tutulur. [P319](../p319_uyarilari_archive/SONUC.md) ve [P320](../p320_hatalari_archive/SONUC.md) tercihleri ölçüm bağlamıdır. Bu deney adların sayı belirsizliğini çözmez.

K18.2 yalnız eşgüdüm sınırı ve ortak baş kanıtı birlikte bulunduğunda ilişki önerir. P461’in kabul ettiği bağlantı önceliğini korur. İki yeni mekanizma aynı adreste yarışırsa ortak karar ertelenir. Tüm rakip öneriler kayıtta kalır.

## Ölçüm ve koruma

[Ölçüm](olcum.py) izler kapandıktan sonra dört koşulu karşılaştırır. P461 temel koşuldur. Ettirgen ve ilgeç ayrı ayrı, sonra birlikte eklenir. İki ad, ortak baş, dış hâl ve görev uyuşmalıdır. Tek bir yoldaki iyelik ve belirtme, farklı adaylarda bulunan eklerden ayrı tutulur. Üç kaynak anahtarının desteklenmesi ve üç ögenin de tek adaylı kalması ayrı sayılır. Ertelemeler, uyuşmazlıklar ve diğer 30 bağlaçtaki yeni öneriler görünür kalır.

Beş eski bağlantı iki kez “açın”, iki kez “ekleyin” ve bir kez “görüntüleyebilirsiniz” içerir. P461’in aynı ham girdideki temel işlevi yeni taramada kullanılır. Eski izlerin tamamı karşılaştırılır. Üç kaynak üçlüsü, P317’nin iki “günlükleri” önerisi ve ikinci komut destekleri aynı adreslerde aranır. “Açabilir ve … görüntülerken” ayrı eylem, “birden çok günlük” sayılan ad kontrolüdür. P460’ın 11 ana ve sekiz karşılaştırma konumu ile önceki koruma kayıtları taşınır.

[Denetim](kosu_denetimi.py) makbuzları, yolları ve sayımları karşılaştırır. COMPLETE işlemin tamamlandığı anlamına gelir. Yeni örneklerin kabul edilmesi koşul değildir. P21, adaylar, etiketler ve üretim değişmez. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST kullanılmaz.
