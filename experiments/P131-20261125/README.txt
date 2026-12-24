P131 — Olay ve açık sahiplik pilotu
Durum: hazırlık paketi; bu görevde eğitim başlatılmaz.

BASLAT.cmd                Yalnız durum.
BASLAT.cmd --prepare      Veri üretimi ve native kanıt çıkarımı; eğitim yok.
BASLAT.cmd --check        CPU/veri/rapor + gerçek GPU ileri hesap; backward/optimizer yok.
BASLAT.cmd --ready        Prepare + check; eğitim yok.
BASLAT.cmd --train        Kullanıcı daha sonra açıkça başlatmak istediğinde: dört koşu, sonra değerlendirme.
DURDUR.cmd               STOP işareti; eğitimde mevcut optimizer adımı bitince checkpoint.
STOP varsa otomatik kaldırılmaz; kullanıcı devam etmek istediğinde kaldırır.

Plan: V:\TurkTokenizer\Deneyler\P131-PLAN-20261125
Koşullar P (ham metin), E (örtük yokluk), N (açık yokluk), X (özne/sahip yanlış olaya kaydırılır).
144 aile / 576 bağlam / 1152 soru. Eğitim 512, DEV 128, pilot değerlendirme 512.
Tek seed 13111; 4 kol x 96 adım; 3 epoch, efektif batch16/microbatch2, LR2e-4.
Aynı göreve eğitilmemiş Qwen3-0.6B-Base, rank8 q/v LoRA. Yeni embedding adaptörü/yardımcı baş yok.
P21, P119/P128, sözlük, ID, aday, ham skor, BPE ve A2/A3 değişmez.
P128/P119 yan bilgisi kullanan tüketen model deneyi; P21 doğruluk ölçümü olarak sunulmaz.
Genel Türkçe/BPE üstünlüğü veya bağımsız insan gold iddiası yoktur.
Mevcut kapalı TEST açılmaz. 35 hata + 35 kontrol yeni değerlendirme hesabına katılmaz.

Veri: data/families.json, contexts.json, train/dev/assessment.jsonl, native-cache.sqlite.
Kanıt çıkarıcı yalnız ham üç cümle ve native binding alır; soru/cevap/üretici etiketleri almaz.
Eksik/kararsız native analiz ÇÖZÜLEMEDİ olur; açık sahip belirtilmemiş ile karıştırılmaz.
Native başarısızlığı örnek elemek için kullanılmaz. Temsil ve veri sürümü yeni protokolde açık kayıtlıdır.
X kontrolü sütun değerlerini kaynak atıflarıyla birlikte taşır; yanlış satırda çelişki görünür.
Yeni dataset, P129'dan alınan sözcük çekim tablolarını kullanır; yalnız tam bağlam/olay-aile örtüşmesi sıfırlanır.
Tek cümle/sözcük/şablon paylaşımı data/overlap.json'da raporlanır.

Kontroller: tests/cpu.json, tests/report.json, tests/gpu.json, tests/preflight.json.
tests/initial-state.pt yalnız başlangıç LoRA durumudur; eğitim checkpoint'i değildir.
Gerçek optimizer/adım ve eğitimden devam bu hazırlıkta çalıştırılmayacaktır.
Kaynak/veri/model parmak izleri farklıysa devam reddedilir. Çift koşu ortak OS worker.lock ile engellenir.
Kullanıcı --train çağırınca controls/training-request.json oluşturulur; alt worker bu kayıt olmadan çalışmaz.
Tamamlanmış deney yeniden eğitilmez. Bütün dört eğitim bitmeden model pilot değerlendirmeyi görmez.
Son checkpoint kullanılır. Seed/LR/checkpoint taraması ve otomatik P132 devamı yoktur.

Maliyet: aktif/padded token, native/cache hazırlığı ve model süreleri ayrı tutulur.
Kayıtlı hazırlık + microbatch süre payı aşama toplamıdır; soğuk native tek-istek gecikmesi diye sunulmaz.
HAZIRLIK-RAPORU.txt ve preparation-receipt.json yalnız kontroller geçince oluşturulur.
