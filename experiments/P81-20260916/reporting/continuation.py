import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p81_common import *
s=read(BASE/"summary.json")
assert s["status"]=="PASS"
def t(x):return f"{x:.2f}".replace(".",",")
b=s["benchmark"]["default8"];m=s["benchmark"]["memory2"];r=s["regression"];p=s["packaged_encode"]
note=f"""# P81 — Python gerektirmeyen Rust çalışma zamanı tamamlandı

## Son kullanıcı kararı

Kullanıcı 173,70 MiB Python sürecini ortadan kaldırmak için kalan Python çalışma zamanı kodunun tamamını düzgün biçimde Rust'a taşımayı açıkça istedi. Bu, P80 karşılaştırmasından sonraki yeni mimari yöndür. P78 davranış referansı olarak korundu. P79'un doğruluğu kanıtlanmış arama/replay kaynakları yeniden kullanıldı; eski P79 ikilisi veya başarısız performans varsayımı seçilmedi.

P81 çalışma ve teslim konumu: V:\\TurkTokenizer\\Deneyler\\P81-20260916

Rapor: REPORT.md
Kullanım: release/TurkTokenizer-P81/README.md
Uygulama: release/TurkTokenizer-P81/bin/turktokenizer.exe
Rust kütüphanesi: Cargo.toml, src/lib.rs, src/runtime.rs, examples/roundtrip.rs
Kimlik: P81-STANDALONE-RUST-v1

## Tamamlanan taşıma

Ham metin planlama, Unicode/sınırlar, morfolojik arama/replay, projeksiyon/kanonik adaylar, A3 sıralama, A2 kabulü, morfoloji/BPE ID üretimi, tam analiz ve geri çözümleme tek Rust sürecinde. Python yorumlayıcısı, Python DLL'si, PyO3 veya Python alt süreci kullanılmıyor. Temiz PATH ve geçersiz PYTHONHOME ortamında paket test edildi; süreç/modül envanteri uygulamada yalnız bir Rust süreci gösterdi.

P21/P78 sözlüğü, ek kuralları, tüm 345.127 ID, sınırlar ve A2/A3 modelleri değişmedi. Ham 4 MiB f32 dosyası byte eşit. Bit paketleme ve kuantizasyon yok. Python yalnız veri dışa aktarma/eğitim/etiketleme/geçmiş doğrulama araçlarında kaldı; teslim edilen çıkarım paketi bu araçları çağırmıyor.

Eski turktokenizer.load_selected ve P21 kilidi değiştirilmedi. Yeni uygulama ayrı exe/Rust API üzerinden kullanılır. Tam analizdeki eski sürüm/selection alanları çıktı uyumluluğu için aynen korunur; gerçek uygulama kimliği --info içindedir.

## Doğrulama

2.084/2.084 belge, {r['word_occurrences']} sözcük karşılaşması: tam sonuç, adaylar, bütün puanlar, kararlar, ID'ler ve UTF-8 geri dönüş P59/P56 referanslarıyla eşit. Kayan noktalı değerlerin bitleri kanonik özete dahil. Aynı belgelerde hızlı encode API'si tam analiz ID'leriyle de eşit.

Teslim klasöründeki exe ayrıca 2.084 belgeyi temiz ortamda yalnız encode/decode yolundan tekrar geçti. Ek kontroller: 12 küçük tam sonuç, 32 uç tam sonuç, 86 ham analiz, 86 aday kümesi, 288 arama bütçesi, 14 ham bayt geri dönüşü, 15 geçersiz ID, 14 JSON kontrolü, bozuk modelin reddi, önbellek temizleme, Unicode CLI, Rust kütüphane roundtrip. Cargo tüm hedefleri çevrimdışı derlendi; dış crate bağımlılığı yok.

Tekrar kullanılan geliştirme/regresyon verileri; yeni bağımsız doğruluk iddiası değil. Kapalı TEST açılmadı. P81'de sınıflandırıcı eğitimi yapılmadı; P80 F1 değerleri tarihsel sonuçlardır.

## Ölçümler

Aynı 14 metnin ilk kodlanışı, üç yeni sürecin ortancası:

- P80'deki P78 hibrit: 190,00 MiB tüm uygulama RSS, 66,25 sn ilk kodlama.
- P81 varsayılan 8 MiB önbellek: {t(b['rss_after_first_14_mib']['median'])} MiB tüm uygulama RSS, {t(b['first_14_encode_s']['median'])} sn ilk kodlama, {t(b['warm_28_encode_s']['median'])} sn toplam 28 sıcak kodlama.
- P81 2 MiB önbellek: {t(m['rss_after_first_14_mib']['median'])} MiB RSS, {t(m['first_14_encode_s']['median'])} sn ilk kodlama, {t(m['warm_28_encode_s']['median'])} sn toplam 28 sıcak kodlama.

2.084 belgeyi tek süreçte yalnız kodlama/geri çözümleme: son RSS {t(p['final_rss_mib'])} MiB, tepe {t(p['peak_rss_mib'])} MiB. Bütün aday/puan izlerini üreten ayrıntılı doğrulama tepe RSS {t(r['peak_rss_mib'])} MiB.

14 metin sonrası RSS, uzun kullanım tepe değeri ve eski P78 native-only 10,0546875 MiB birbirine karıştırılmamalı. Tam uygulama <10 MiB veya BPE hızı iddiası yok. Önceki P80 sütunu tarihsel ölçüm; aynı oturumda yeniden çalıştırılmadı. Ham örnekler/ölçüm sınırları summary.json ve REPORT.md içinde.

Varsayılan önbellek 8 MiB ve en fazla 1.024 girdi. Daha küçük sınır tekrar hesaplamayı artırır; önbellek limiti tüm RAM kotası değildir. Disk tablolarında en fazla 127 üst arama düğümü tutulur. Model verilerinin disk boyutu yaklaşık 94,35 MiB; hepsi RAM'de tutulmaz.

## Kullanım ve korunma

PowerShell komutlarında README'deki Out-String adımını koru; pencere açmayan exe için bitişi/çıktıyı bekler. JSONL uzun yaşayan süreçle çok sayıda metni kodlar; her ayrı exe başlatma modeli tekrar açar. Özel derleme konumunda --data yolunu açıkça ver. Önek seçenekleri işlemin önünde gelir.

protocol-v1.json kaynak/veri/fixture dosyalarını dondurur. release-receipt.json yeni teslimi ve bu devam notunu kapsar. P56, C kaynakları, P69–P80 dosyaları tekrar SHA-256 ile korundu. Sonraki deneyde makbuzlu P81'i değiştirme; yeni sürüm klasörü aç. Eski P21 kilidini yeniden üretme.

Yeni kaynak, paket, derleme, test ve geçici dosyalar V diskinde. C diskinde yalnız bu yeni devam notu var. İlk hazırlıkta common.py isim çakışması p81_common.py ile giderildi; PowerShell örneğinde çıktı bekleme adımı doğrulama sırasında düzeltildi; kayıtları mevcut. Nihai kaynak testleri ve paket doğrulaması PASS.

Sonraki çalışma kullanıcının yeni yönlendirmesine göre yapılmalı; 10 MiB eşiği uğruna f32 paketlemeye veya kapanmış eski optimizasyon döngülerine otomatik dönme.
"""
(SOURCE/"DEVAM-NOKTASI-P81.md").write_text(note,encoding="utf8")
print("Continuation written",SOURCE/"DEVAM-NOKTASI-P81.md",flush=True)
