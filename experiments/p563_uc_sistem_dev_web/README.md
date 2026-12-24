# P563 · P185 ve iki A3–A2 çifti

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Model kimlikleri ve plan](plan.json) · [Hazırlık makbuzu](preparation.json) · [P562 incelemesi](../p562_iki_a2_kalibrasyon/KOSU-INCELEMESI.md)

BASLAT.cmd dosyasını çift tıklayın. Üç sistem sırayla yerel CPU üzerinde çalışır. Yeni eğitim, olasılık kalibrasyonu, eşik araması, ağ erişimi ve üretim seçimi yoktur. P21, sözlük, fiziksel kimlikler ve BPE sabittir. Kapalı TEST kullanılmaz.

| Kol | Seçici | Güven kapısı |
|---|---|---|
| P185 | Kayıtlı P185 çalışma zamanı | Kendi özgün kapısı |
| A | P561 A, 154. adım | P562 A, eşik yaklaşık 0,960634 |
| B | P561 B, 150. adım | P562 B, eşik yaklaşık 0,963025 |

Kayıtlı eşikler tam duyarlıkla kullanılır. Her çalışma zamanı kendi A1, A3 ve A2 kimlikleriyle doğrulanır. P185'in bağlam kuralları yalnız P185 içinde çalışır. A ve B, a23.runtime.Tokenizer ve P562'nin kendi yükleyicisi üzerinden çalışır.

## Veri ve puanlama

- DEV için 36 belgede 1.985 cümlenin 23.478 kaynak sözcüğü yer alır. P21'in kaydedilmiş ham metinleri ve P250'nin kaynak hizası kullanılır. Kanonik tam yol eşleşmesi puanlanır. Bölünmüş kaynak sözcükleri ayrı tutulur.
- P225 için 512 belgede 512 cümlenin 4.972 sözcüğü yer alır. İlk P225 referansı ve puanlama yordamı korunur. Tekil tam yol eşlemesi olan 3.148 konumda hem kanonik yol hem sıralı fiziksel kimlikler karşılaştırılır. 3.788 konumun kökü ayrıca ölçülür. Sözcüğün yalnız bir kısmında morfoloji kabulü, puanlanabilir konumda uyuşmazlıktır. Tamamen BPE'ye dönen sözcükler ayrı tutulur.
- Önce üç sistem ham metni işler. Değerlendirme referansları kapatılmış çıktı izleriyle eşleştirilir. Model girdileri arasında kaynak etiketleri ve panel üyeliği yoktur. Üç sistemde aday anahtarları, fiziksel aday sırası, sözcük sınırları, korunmuş aralıklar ve kod çözme denetlenir. P185 sonuçları P250 ve P225 arşivindeki adres ve kimliklerle doğrulanır.
- Doğru kabul, yanlış kabul, belirsiz kabul, BPE, doğru öneride ret, aday eksiği ve bölünme izlenir. Doğru öneride ret için tam hizalı kodlanabilir yol aranır. A ve B için yalnız eşik nedeniyle reddedilenler ayrıca sayılır. Webde kök ve tam yol tabloları örtüşür. Belirsiz kabuller doğrulanmış yanlışlardan ayrı raporlanır.
- Karşılaştırmalar A eksi P185, B eksi P185 ve B eksi A yönündedir. Her kümede aynı belgeler 2.000 kez eşlenmiş olarak örneklenir. %95 aralıklar 563 başlangıcıyla hesaplanan adet farklarıdır. Yanlış ve belirsiz kabuller önceliklidir. Bu geliştirme verileri bağımsız bir başarı iddiasına yetmez. Kimlik uzunluğu dil modeli bit/bayt sonucunu ölçmez.

## 515 adres

P545 paneli P21'de BPE'ye dönen ve P185'in kabul ettiği konumlardan oluşur. P546 karşılaştırması (yerel kayıt) ile P557 kontrolü (yerel kayıt) adres bazında eşleştirilir.

| Grup | DEV | P225 | Toplam |
|---|---:|---:|---:|
| P185 doğru kabul | 388 | 96 | 484 |
| Sonradan doğru önerilen | 2 | 3 | 5 |
| Korunması izlenen | 390 | 99 | 489 |
| Önceki uyuşmazlık | 22 | 4 | 26 |
| Panel | 412 | 103 | 515 |

Beş ek örnek “yerindedir”, “kaybettiği”, “gönderdiğin”, “kazandığın” ve “Katılmayan”. Eski düzeltmeler yeni modellere zorla uygulanmaz. İlk öneri, son kabul, BPE, tarihsel kimliklerin korunması, kayıp ve geri kazanım ayrı izlenir. 515 konum zaten ana iki kümenin içindedir.

## İzleme ve yeniden açma

Ana dizinde status.json ve LATEST_RUN.txt, koşu altında run.log ve doğrulanmış ara kayıtlar bulunur. Her sistem 50 cümlelik bölümlerle ilerler. Kesinti olursa aynı başlatıcıyı açın. Tam yazılmış ve imzası doğrulanan bölümler korunur. Tamamlanmamış bölüm yeniden hesaplanabilir. Tamamlanmış koşu tekrar açıldığında makbuzlar ve tablolar denetlenir.

Koşu tamamlandığında SONUC.md ana raporu gösterir. panel_515.tsv tüm kontrol adreslerini, bes_kazanim.tsv beş ek örneği, panel_degisimi.tsv tarihsel kayıpları ve kazanımları, yanlis_kabuller.tsv en az bir sistemin tam yolda yanlış kabul ettiği konumları içerir. kararlar.tsv.gz tüm kaynak konumlarını, degisimler.tsv.gz farklı önerileri veya çıktıları taşır. Belge ve geçiş tabloları ile koşu makbuzu rapora bağlıdır.
