# P338 · Üç “açarken” örneği

[Desen kayıtları](DESENLER.md) · [Desenler ve gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Kaynaklar](KAYNAKLAR.md) · [Sayımlar](summary.json) · [Makbuz](receipt.json)

**Üç ayrı belgedeki üç cümle için de aç + ar + ken öneriyorum.** Her cümlede bir kişi bir şeyi açıyor. Açılan şey iki örnekte belirli, bir örnekte “yeni bir paket” olarak ilk kez tanıtılıyor. Kaynakta seçili olan `açar+Adj^DB+Verb+Zero^DB+Adverb+While` yerine mevcut `aç+Verb+Pos+Aor^DB+Adverb+While` seçeneği bu bağlamları açıklıyor.

| TRAIN konumu | Açılan nesne | Zaman bağı | Özne |
|---|---|---|---|
| [Desen kayıtları](DESENLER.md) | çıkını | açarken ve ceplerimi boşaltırken → kaldırdı | Anlatıcı iki işi yapıyor. Onu başkası kaldırıyor. |
| [Desen kayıtları](DESENLER.md) | yeni bir paket | açarken → alıntı → diyordu | Paketi açan ve konuşan aynı kişi. Önceki cümleler doktora işaret ediyor. |
| [Desen kayıtları](DESENLER.md) | karmaşık kilidi | açarken ve yeniden kapatırken → çıkan → ses | Bağlamda kasayla uğraşan Bay Samsa. Çıkan ise ses. |

Üçüncü cümlede “aradığını” alma eylemine bağlı. “Aldıktan sonra” yeniden kapatmanın sırasını gösteriyor. İki zarf-fiil sesin çıktığı anları belirtiyor. “Çıkan ses” öbeği bütünüyle “duyulabiliyordu” yükleminin öznesi.

## Komşu sözcüklerden ne öğrendik?

“Çıkını” ve “kilidi” için kaynak üçüncü tekil iyelik ve yalın hâl seçmiş. İki hedefin yanında da belirtme hâli okuması daha güçlü. “Yeni bir paket” ise belirtisiz nesne. Üç örneği yakalamak için sol komşuda doğrudan belirtme etiketi arayan bir kural bu kaynakta **üçünü de kaçırır**.

“Bilgisayarın kilidi açıldığında” örneğinde tamlayan ve edilgenlik iyelik okumasını destekliyor. “Kilidi açacak anahtarı” öbeğinde kilit, açma eyleminin nesnesi. Altı yan kayıt (yerel kayıt) ana öneri sayısına eklenmedi.

## P21’de iki ayrı soru

- **Kaynak yoluna erişilebiliyor mu?** Üç kayıtta da `ROOT_POS_GAP` var. Kaynaktaki `açar/ADJ + CONV_KEN` anahtarı bulunmuyor. Önbellekteki sekiz anahtarın ikisi açar adına, altısı aç- fiiline ait. Tam ve iç eğitim sıklık tablolarında kaynak etiketi üçer kez sayılmış.
- **Bağlama uygun yol mevcut mu?** Üçünde de `aç/VERB + TAM_AOR + CONV_KEN` mevcut. Kimlikler `41233 + 224230 + 223366`. P21 önbelleği (yerel kayıt) değişiklik dosyasının 975. satırından doğrulandı.

Üç konum da iç eğitim grubunda. INNER, CALIB, DEV ve P259 değerlendirmesinde tam “açarken” kaydı bulunmadı. [Desen kayıtları](DESENLER.md) içindeki “hediyeyi açarken” ayrı bir karşılaştırma. Bu inceleme A3 hata sayısını veya eski puanları değiştirmiyor.

## Kapsam ve devam

[P337](../p337_gecerken_archive/SONUC.md) ile 13 “geçerken”, P338 ile üç “açarken” incelendi. Sıfat köklü 19 konumun **16’sı** tamamlandı. [P336’nın 120 ad köklü konumu](../p336_ken_pattern_archive/SONUC.md) ayrı tutuldu. Arşivde 39.180 benzersiz adres ve 549 kart var. P338’in 564 adresinin 67’si önceden kayıtlıydı.

P339 için [Desen kayıtları](DESENLER.md) ayrıldı. Bu kez hem uçar sıfatının hem uç- fiilinin yolu mevcut.

Bu çalışma uygulanmamış ajan taslağıdır. Eğitim etiketleri, P21, modeller ve önceki sonuçlar korundu. Deney veya eğitim başlatılmadı. Kapalı TEST açılmadı.
