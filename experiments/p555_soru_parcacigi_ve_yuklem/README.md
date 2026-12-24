# P555 · Soru parçacığı ve yüklem bağlantısı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P554 incelemesi](../p554_yerel_kanit_ve_karsitlar/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek yerel CPU koşusu başlatır. İlerleme status.json dosyasında, günlük runs altındaki koşunun run.log dosyasında izlenir. Aynı hazırlıkla yeniden başlatılırsa makbuzu doğrulanan öneriler korunur. Tamamlanınca SONUC.md ve BAGLANTILAR.md yayımlanır. COMPLETE yalnızca ölçümün ve çıktı denetiminin tamamlandığını belirtir.

## Deney sorusu

P554 her iki soruda da dış yüklemi erteledi. Aynı algoritma, iki sözcüğe yayılan bir yüklemi eksiltili bir sorudan ayırabilir mi?

| Bağlam | Bağ beklentisi | Ayrı izlenen tür kararı |
|---|---|---|
| Katılmayı seçmediğim takdirde daha sonra fikrimi değiştirebilir miyim? | “Değiştirebilir” çekimiyle “miyim”deki kişi aynı yargıya bağlanmalı. | “Seçmediğim” kaynakta sıfat-fiil. |
| … böyle bir durum olduğu takdirde … isteyeceği için mi? | “İsteyeceği” yerel eylem olarak kalmalı. İlgeç ile emir rakibi görülmeli, açık yüklem önerilmemeli. | “Olduğu” kaynakta ad. |

Bağ beklentileri P554 incelemesindeki ajan taslağıdır. Her iki başlangıçta da P554 tür kararı saklanır. Yüklem bağlantısının tek başına hedef sözcüğün türünü değiştirmesine izin verilmez. Yanlış türün düzelmesi ile doğru türün korunması ayrı gösterilir.

## Yöntem

1. Kilitli P21, kayıtlı adaylar ve P554 seçimleri doğrulanır. Bağ kuralının girdisi ham komşular, aday yolları ve önceki bağ izidir. Hedef adresi ve kaynak etiketleri kural girdisi değildir.
2. Açık yüklemi bulunmayan bir koşulda soru işaretinden önceki iki sözcük denetlenir. Soru kökü, parçacık türü, şimdiki ek fiil ve kişi aynı adayda bulunmalıdır. “Miyim” için ad köklü ek fiil yolu tek başına yeterli sayılmaz.
3. Parçacıktan önce doğrudan çekilmiş tek bir fiil yolu aranır. İlk denemede geniş zaman, şimdiki zaman, gelecek zaman ve öğrenilen geçmiş zamanın üçüncü tekil biçimleri kapsanır. Parçacıktaki kişi ayrıca kaydedilir. Fiilin fiziksel yolu ve kişi etiketi değiştirilmez. İlgeç, emir, istek, ad rakibi veya eksik bağlamda yeni bağ kurulmaz.
4. Öneriler kaydedildikten sonra P435 kaynak yolları, P554’te işaretlenen sözcükler ve gerçek sözcük konumları karşılaştırılır. Açık soruda iki konum, iki tam yol ve kişi gerekir. Eksiltide aday rekabeti, yerel eylemin korunması ve erteleme birlikte ölçülür.

## Paydalar

- 21 eski koşulun üçü 146 kontrolle ortaktır. 164 farklı konuma doğal “seçmediğim” karşıtı eklenince 165 doğal konum olur. “Olduğu” eksiltisi zaten 21 koşul içindedir.
- 18 ilk doğru ile P547’nin eski yanlışlarından kurtarılan 17 seçim iki ayrı başlangıçtan izlenir. Dokuz karşıtın biri doğal, dördü tasarım, dördü tek kanıt çıkarımıdır.
- 142 kontrol ve 489 panel eşleşmesi aynı konumlarda izlenir. 515 panel konumunda önceki seçimden ve kayıtlı başlangıçtan gelen çözümleme anahtarları ile fiziksel ID dizileri karşılaştırılır. 110 sıfat-fiil bu kümelerin içindedir.
- Koşu dizininde soru_2.tsv, koruma_17.tsv, tur_18.tsv, takdirde_21.tsv, kontrol_146.tsv, panel_515.tsv, karsit_9.tsv ve sifat_fiil_110.tsv ayrıntıları bulunur.

Geliştirme ve regresyon denetimidir. Eğitim, A2 kalibrasyonu, etiket değişikliği, kapalı TEST ve üretim uygulaması yok.
