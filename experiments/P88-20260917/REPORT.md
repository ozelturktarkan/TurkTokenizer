# P88 — Aday üretiminde geçici kopyalar

P87 motorundaki iki kopyalama maliyeti ayrı ve birleşik kollarla ölçüldü. `state` geçişin Node alanlarını Cow ile ödünç alır, değişince veya kabul edilen Out oluşunca sahiplenir. `rows` değişmez morfoloji satırlarının String alanlarını ödünç alır. `fast` ikisini birleştirir. Adaylar, kurallar, sıra, arama sınırları, hata dalları, puanlar, f32 ve wire değişmedi. Deney dosyaları V diskinde; seçili P21 değişmedi.

## Doğrulama

2.084 metinde fiziksel ID, P85 wire, P84 geri açma ve UTF-8 eşitliği; 484 tam aday/puan/kabul denetimi; 48 smoke ve 56 önbellek denetimi geçti. Üç kolun her birinde ek 86 aday ve 32 tam altın analiz eşit. Kaynaklar karşılaştırmadan önce sabitlendi. Model yeniden eğitilmedi; eşit wire aynı model girdisini korur. Eski geliştirme sınıflandırıcısı olasılıkları 1e-5 toleransı içinde; kapalı TEST yok.

Profilde ilk 14 metinde 1.407 milyon Node.out ve 846.153 satır kopyası görüldü. Tanı zamanlayıcıları iç içe ve maliyetlidir; süreleri toplanmaz, gerçek hız sonucu sayılmaz.

## Aynı oturumda karşılaştırma

Her kol üç yeni süreçte; ilk + üç sıcak geçiş. Dokuz sıcak örneğin ortancası. Python/NumPy ortak başlangıcı dışarıda; işletim sistemi dosya önbelleği temizlenmedi.

| Kol | Sıcak uçtan uca ms | İlk kodlama sn | Yükleme + ilk sn | RSS MiB |
|---|---:|---:|---:|---:|
| baseline | 96.799 | 3.152 | 3.602 | 40.74 |
| state | 95.118 | 2.763 | 3.211 | 40.59 |
| rows | 95.638 | 3.008 | 3.457 | 40.84 |
| fast | 94.897 | 2.604 | 3.050 | 40.78 |
| bpe | 8.068 | 0.004 | 0.137 | 40.86 |

RSS native kollarda yalnız Rust motorunu, BPE'de NumPy modelini de içeren host sürecini gösterir; tek başına adil toplam bellek karşılaştırması değildir. Ayrıntılı host/native/private ölçümleri JSON dosyalarında. Eşlenmiş dosya sayfaları RSS'e dahildir; sistem genelindeki fiziksel RAM farkı ölçülmedi.

84 metin, üç süreç/kol, ilk ve tekrar geçiş: P87 ilk 40.494 sn / tekrar 39.537 sn; P88 ilk 29.136 sn / tekrar 29.018 sn. 4 MiB / 1024 giriş sınırı nedeniyle tekrar geçişi de aday önbellek kayıpları içerir. Her geçişte 15.940 konum ve 77.913 wire baytı aynı.

İlk 14 kodlama hız oranı 1.211×; 84 tekrar hız oranı 1.363×. Sıcak uçtan uca P88/BPE süre oranı 11.761. BPE'ye genel üstünlük kanıtlanmadı. Daha az konumun daha az byte veya daha yüksek bağımsız kalite anlamına geldiği iddia edilmiyor.

## Yeniden üretim ve devam

Rust 1.95.0, opt-level=3, panic=abort, codegen-units=1. `src/engine_fast` seçilen birleşik kol; `bin/fast.exe` aynı P87 CLI. Diğer kollar `engine_state`, `engine_rows`. `scripts/run.py` kenar doğrulaması, 2084 doğrulaması, 14 ve 84 kıyaslamalarını seri çalıştırır. `scripts/implement.py` ilk kaynak üretiminin kaydıdır; mevcut dizinleri yeniden üretmek için çalıştırılmaz. `pre-validation-freeze.json` kaynak/yürütücü sabitlemesini, `release-receipt.json` bitmiş deneyi belgeler.

Sonraki P89, mevcut prefix koşulunun gerekli bir alt koşuluyla imkansız ek satırlarını ucuz eleme hipotezini ayrı deneyde sınayacak. İnceleme; ünlü daralması, sıfır ekler ve özel TAM_IMP/COP_PRESENT dallarını kapsamalı. Sayaçlar değişirse iş miktarı sayacı ile anlamlı sonuçlar açıkça ayrılmalı. Kullanıcının sürekli deney talimatıyla devam edilir; ara rapor sunulmaz.
