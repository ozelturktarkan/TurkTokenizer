from common import *
import shutil

def fmt(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def run():
 s=read(BASE/'summary.json');b=s['benchmark_14'];p=s['benchmark_84'];g=s['gains']
 content=f'''# P86 — Aynı morfoloji, bellek eşlemeli Rust dosya erişimi

2026-09-16. Kullanıcı V diskinde alan açtığını belirterek devam istedi. P85'in önerdiği profil ve davranışı koruyan hızlandırma deneyi tamamlandı. Yeni dosyalar `V:\\TurkTokenizer\\Deneyler\\P86-20260916` içinde: `REPORT.md`, `README.md`, `summary.json`, `protocol.json`, `release-receipt.json`.

## Değişiklik

P82'nin 8 sayfalık dosya okuyucusu, Windows salt okunur dosya eşlemesiyle değiştirildi. Codec yüzeyleri ve P84 gösterim katmanının yüzey okuyucusu da aynı yöntemi kullanıyor. P85 kök + sıralı ek paketi, güçlü BPE, fiziksel ID'ler ve puanlar aynı. Aday önbelleği 4 MiB yük / 1.024 kayıt; f32 ağırlıklar değişmedi. Yeni aday/kural, eğitim veya eşik seçimi yok. 35 P82 Rust dosyası byte düzeyinde aynıdır.

`bin/fast.exe` Python gerektirmeyen çalışan deney yürütücüsüdür; önceki P81/P83/P84 veri dosyalarına bağımlıdır. `baseline.exe` donmuş P82 rlib ile güncel karşılaştırma; `mapped.exe` yalnız P82 eşleme ara kolu; `profile.exe` teşhis kopyası. Kullanım ve yeniden derleme `README.md` / `build.ps1` içinde. Genel `turktokenizer.load_selected` / P21 seçimi değişmedi.

## Hız ve bellek

Aynı 14 yorum, üç ayrı süreç/kol ve dokuz sıcak ölçüm ortancası; aynı donmuş P85 basit model:

- Uçtan uca: eski yol {fmt(b['baseline']['warm_seconds']['total_seconds']*1000)} ms, P86 {fmt(b['fast']['warm_seconds']['total_seconds']*1000)} ms, HF BPE {fmt(b['bpe']['warm_seconds']['total_seconds']*1000)} ms.
- P86 sıcak kullanımda {fmt(g['warm_e2e_speedup'])}× hızlı, süre %{fmt(g['warm_e2e_time_reduction_percent'])} kısa; hâlâ BPE süresinin {fmt(g['fast_vs_bpe_warm_time_ratio'])} katı.
- Model/tokenizer açılışı + ilk 14: eski {fmt(b['baseline']['load_plus_first_seconds'],3)} sn, P86 {fmt(b['fast']['load_plus_first_seconds'],3)} sn; ortak Python/NumPy başlangıcı hariç.
- 84 metinlik akışta ilk geçiş: eski {fmt(p['baseline']['first']['seconds'],3)} sn, P86 {fmt(p['fast']['first']['seconds'],3)} sn. İkinci geçiş: {fmt(p['baseline']['repeat']['seconds'],3)} / {fmt(p['fast']['repeat']['seconds'],3)} sn. Kazanç yaklaşık %{fmt(100*(1-1/g['panel_repeat_speedup']))}; kısa sıcak setteki kazanç genele taşınamaz. İkinci geçişte {p['fast']['repeat']['cache_misses']} aday önbelleği kaçırması var.
- Yalnız Rust RSS, 14 sıcak yorum: eski {fmt(b['baseline']['native_memory']['rss_mib'])} MiB / P86 {fmt(b['fast']['native_memory']['rss_mib'])} MiB. 84 metin ikinci geçiş: eski {fmt(p['baseline']['repeat']['memory']['rss_mib'])} / P86 {fmt(p['fast']['repeat']['memory']['rss_mib'])} MiB.
- 84 metinde özel commit: eski {fmt(p['baseline']['repeat']['memory']['private_commit_mib'])} / P86 {fmt(p['fast']['repeat']['memory']['private_commit_mib'])} MiB. Eşlenmiş dosya sayfaları RSS içinde sayılır; eski okuyucu da Windows dosya önbelleğini RSS dışında kullanabilir. Toplam sistem RAM farkı ölçülmedi. 10 MiB hedefi ve genel RAM tavanı yok.

15 kısa + 6 geniş süreç, toplam 72 ölçüm fazı; işler seri. OS dosya önbelleği temizlenmedi. İlk geçiş uygulama aday önbelleği boş demektir, soğuk disk testi değil. Yerel araştırma modeli NumPy; Rust tokenizer Python açmıyor.

## Korunan sonuçlar

2.084 metinde özgün fiziksel ID'ler, P85 wire baytları, P84 dizisine geri dönüş ve UTF-8 tam aynı. 84 panel + 400 değerlendirme yorumunda bütün aday/puan/karar denetimleri birebir eşit. Önbellek kapalı/açık ilk/tekrar geçişlerde 48 smoke analizi ve 56 ek tam denetim geçti. Yeni okuyucunun üç testi, 12.000 rastgele okuma, sayfa/EOF/seek/yazma kilidi sınırları geçti.

Altı donmuş P85 modelinin 400 yorumdaki olasılıkları sıfır farkla yeniden üretildi. Basit birleşim üç tohum mean macro-F1 %{fmt(100*s['quality']['mean_macro_f1']['fused_sum'])}; öğrenilen birleşim %{fmt(100*s['quality']['mean_macro_f1']['fused_proj'])}. Eski geliştirme sonuçlarıdır; yeni doğruluk veya eşdeğerlik kanıtı değil. Kapalı TEST açılmadı.

Ana konumlar korundu: 84 metinde P85/P86 15.940, BPE 18.310; 400 yorumda 15.576 / 16.957. P85 wire baytları BPE u32'den büyük kalıyor. Her alanda BPE üstünlüğü gösterilmedi.

## Sonraki anlamlı yön

İlk kullanımda aday üretimi, sıcak kullanımda kodlanabilirlik ve puanlama baskın. Sonraki deney, mevcut adaylar/puanlar sabitken aday üretimindeki tekrarları veya her aday için tekrar hesaplanan bağlam özelliklerini azaltabilir. Bu yalnız test edilecek performans hipotezi; yeni A1 kural/aday genişletme veya kapalı TEST ile ayar önerisi değil. Bitmiş P83–P86 temsil/doğruluk deneylerini sebepsiz tekrarlama.

Eski P21/P81/P82/P83/P84/P85 makbuzları kapanışta doğrulanır. Yeni deneyler V'de kalmalı; eski dosyaları silme/taşıma. Not yazılırken V boş alanı yaklaşık {fmt(shutil.disk_usage(BASE).free/2**30)} GiB.
'''
 with (ROOT/'DEVAM-NOKTASI-P86.md').open('x',encoding='utf8') as f:f.write(content)
 print('Continuation note written',flush=True)
if __name__=='__main__':run()