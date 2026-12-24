# P595 · Adın sayısı ile sahibin sayısı

[BASLAT.cmd](BASLAT.cmd) yerel Python ortamında iki kolu tek koşuda karşılaştırır. [Durum](status.json) ve [sonuç](SONUC.md) bu klasörde güncellenir. Günlük runs altındaki koşu klasöründe run.log dosyasındadır. Kararların kaydı kapandıktan sonra kesinti olursa başlatıcı doğrulanmış kaydı kullanır. Tamamlanan karşılaştırma tekrar açıldığında önceki makbuz denetlenir.

## Altı hedef

P594 geniş koluna göre beş DEV ve bir P225 konumunda 53 adayın 53 fiziksel yolu, konum bazında 36 ayrı token dizisi var. Her hedef hem çözümleme hem de dizi açısından başlangıçta kaynaktan ayrılıyor.

| Hedef | Aday | İncelenen ayrım |
|---|---:|---|
| üstüne | 7 | Açık tamlayan ve ikinci veya üçüncü tekil iyelik |
| ettiklerini | 16 | Yan cümlenin öznesi, iki adlaşmanın ortak dizisi |
| tuşlarına | 12 | Adın ayrı çoğul eki ve çoğul iyelik |
| notları | 12 | İyelik veya belirtmeli nesne |
| alacak | 4 | Ad, sıfat-fiil veya çekimli gelecek |
| göre | 2 | İlgeç, dilek ve olası eksik ikileme |

## Karar

- P594’te güçlü çoğul tamlayan iki rakibe izin verirken zayıf ipucu yalnız ayrı çoğul eki koruyan adayı destekleyebiliyordu. Şimdi iki kanıt düzeyinde de iyelik değişimi sırasında tek bir iyelik etiketi dışındaki tüm yol korunur. Kök, tür, türetim, adın ayrı çoğul eki, hâl ve ek sırası sabit kalır. Bu, başlangıçtaki ad sayısının doğru olduğu varsayımına dayanır. Başlangıçta adın sayısı da hatalıysa bu koşu iki özelliği birlikte değiştirmez.
- Dar kol güçlü bağlam ve adaya özgü tek bir dizi ister. Geniş kol komşu aday ipuçlarını, yalın sıfattan önceki açık kişi zamirini ve P594’ün zayıf çoğul sahip kanıtını da sınar. Her iki kol aynı adayları ve aynı başlangıç bağlamını kullanır.
- Ortak dizi için geniş kolda sınırlı bir denetim vardır. Açık tamlayan güçlü olmalı, komşu ipucu kullanılmamalı, başlangıç ve öneri birbirinden farklı tekil diziler üretmelidir. Her iki dizide de yalnız doğrudan ve sıfır ekli adlaşma çifti bulunmalıdır. Eşleşen iki yolda da yalnız iyelik değişebilir. Eş diziden tek başına bir adlaşma seçilmez.
- “Notları” için belirtme hâli, “alacak” için çekimli gelecek önerileri incelemede kalır. “Göre” için eksik sözcük eklenmez. Adres, beklenen cevap ve kaynak etiketi gerçek karar işlevine verilmez.

## Korumalar ve ayrı sınamalar

1. P594 geniş kolu 22.409 etiketli kabulde 22.255 doğru ve 154 yanlış, ölçülebilir 21.781 dizide 21.680 doğru dizi içeriyor. 2.497 cümlenin 28.450 konumunda değişimler ve kayıplar ayrı sayılır. 23.708 kabul birimi, 73.014 aday ve iki hizasız birim kontrol edilir. DEV için P578 tekil referans yolu, P225 için kayıtlı tam dizi kullanılır.
2. Ana karşılaştırmada önceki müdahaleler kilitlidir. “İhlalleriyle” ve “oranları” için ayrıca P593’e ait başlangıç seçimleri ve komşularıyla iki öneri kilitsiz yeniden hesaplanır. P594 ile hem anahtar hem dizi eşleşmesi aranır. Bu iki sonuç yeni kazanımlara eklenmez.
3. P594’teki 16 yapay karşıt bağlam aynı P593 başlangıcından ve aynı 70 adaydan kurulur. 140 aday değerlendirmesi içinde bağlam ipucu, seçilen rol, adın çoğul eki ve iyelik etiketi ayrı izlenir. P594 geniş kolunun 10/16 rol uyumu ve dört rakipli kararı ayrıca karşılaştırılır. Tasarlanan bağlamlar panel puanının dışındadır.
4. Aynı yazımdaki 41 doğal kullanım, eski kazanımlar, 27 engelleme ve 489 tarihsel eşleşme korunma açısından denetlenir. Olası 41 kaynak hatası ayrı bir kümedir. 98 A1 eksiği ve dokuz çoklu yol da görünür kalır. Listeler örtüşebilir.

## Koşu çıktıları

- inceleme_6.tsv ve adaylar_53.tsv hedefleri, adayları ve kanıtları içerir.
- sayi_ve_iyelik.tsv altı hedefi, iki kazanımı ve diğer iyelik değişimlerini gösterir. Ayrı çoğul ekinin yokluğu anlamca tekil olmayı kesinleştirmez.
- p594_2.tsv ana paneldeki korumayı, yeniden_secim_2.tsv kilitsiz yeniden seçimi gösterir.
- karsit_16.tsv, karsit_adaylar_140.tsv ve ayni_yazim.tsv yapay ve doğal kontrolleri ayırır.
- ortak_dizi.tsv, ucuncu_okuma_3.tsv, degisimler.tsv, kayiplar.tsv ve dizi_kayiplari.tsv ilgili kararları ve kayıpları listeler.
- kararlar.tsv.gz tüm konumları, olcumler.tsv paydaları, sonuclar.json özeti ve receipt.json çıktı özetlerini saklar.

DEV ve P225 geliştirme kayıtlarıdır. Yapay komşular ve yorumlar Codex taslağıdır. Sonuçlar bağımsız değerlendirme sağlamaz. P21, A1, A2/A3, BPE, etiketler ve yayın değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur.
