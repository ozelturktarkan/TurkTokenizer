# P566 · Türemiş tamlayan ve eylem adı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Hazırlık makbuzu](preparation.json) · [P565 incelemesi](../p565_baglam_kaniti/KOSU-INCELEMESI.md)

**BASLAT.cmd dosyasına çift tıklayın.** Yerel CPU üzerinde tek koşuda P185, P565 ve P566’yı aynı adreslerde karşılaştırır. Başlatıcı önce kayıtları ve P21 kilidini doğrular, ardından yapay örnekleri sınar. P563’ün kayıtlı adaylarını, P564 ve P565’in kararlarını kullanır. Ağ bağlantısı, eğitim, kalibrasyon veya eşik araması gerekmez.

## Hedef

“Güzellik yarışmasına girecek” bağlamında “güzel” sıfatına gelen -lik, “güzellik” adını oluşturuyor. P565, sol komşunun kök türü nedeniyle bu kanıtı kullanamadı. Sağda kaynak “yarışma” adını bekliyor. P21’in kaydettiği tek aday “yarış” fiiliyle başlıyor. Bu adreste yanlış kabulü önlemenin yolu P185’in BPE çıktısına dönmek. Aday eksiği ayrıca kaydedilir.

[Kural](kural.py) sözcük veya adres listesi kullanmaz. Yalnız P185’in BPE’ye gönderip P565’in kabul ettiği konumlarda aşağıdaki koşulları birlikte arar.

- Arama tamamlanmış, sınır doğrulanmış ve tek yol seçilmiş olmalı. Fiil kökünü doğrudan -ma / -me ve üçüncü tekil iyelik izlemeli. Sonda tek bir hâl eki de bulunabilir.
- Bitişik sol komşunun seçilmiş yolunda sıfat kökü -lık / -lik / -luk / -lük ile ada dönüşmeli. Araya noktalama veya satır sonu girmemeli. Bir önceki konumun güvenilir yolunda açık ilgi eki varsa karar korunur.
- Donmuş P21 sıklıklarında gövde eksiz ad olarak kayıtlı olmalı. Aynı yazım ve seçili eylem adı yolu birlikte gözlenmişse karar korunur.

Kural yeni aday üretmez. Önceki bir BPE kararını açmaz. P185’in kabul ettiği yolu değiştirmez. Karar izleri ve makbuzu kapandıktan sonra kaynaklar ve inceleme grupları ölçüme katılır.

## Karşılaştırma

| P185’in seçili yolunda eylem adı | Konum | İşlev |
|---|---:|---|
| Üçüncü tekil iyelik ve yönelme | 32 | Ana grup |
| Üçüncü tekil iyelikli diğer yollar | 252 | Kontrol |
| Kalan eylem adları | 468 | Kontrol |

Üç grup 752 ayrı konumu kapsar. Diğer 27.698 konumla birlikte 23.478 DEV ve 4.972 P225 web konumunun tamamında karar ve fiziksel kimlikler karşılaştırılır. Web kök ölçümü tam yolla örtüşür. Grup sayıları koruma sayılarına eklenmez.

- P565’in 22.021 doğru kabulü içinde 46 kazanım ve geri alınan 42 doğru ayrıca izlenir. Yanlış kabulü önleyen 17 BPE çıktısının kimlikleri de karşılaştırılır.
- 515 konumluk panelde 489 tarihsel önerinin arşivdeki anahtarı ve kimlikleri doğrulanır. P565’in 484 doğru kabulü, BPE’de kalan beş ek öneri ve diğer 26 konum ayrı gösterilir.
- Her değişiklik, gerileme olsa da rapora yazılır. Teknik tamamlanma deney hedeflerine ulaşıldığı anlamına gelmez. DEV ve P225 geliştirme verisidir. Kapalı TEST açılmaz, üretim seçimi değişmez.

## Koşu kaydı

İlerleme status.json ve koşu klasöründeki run.log dosyasındadır. Tamamlanınca SONUC.md üzerinden hedef.tsv, eylem_adi_752.tsv, kontrol_720.tsv, degisenler.tsv, panel_515.tsv, belge ve koruma tabloları ile sonuç makbuzuna ulaşılır. Aynı başlatıcı kesintiden sonra mühürlenmiş izleri doğrulayıp ölçümden devam eder. İzler tamamlanmadıysa iz üretimini yeniler. Tamamlanmış bir koşuda kayıtları denetler.
