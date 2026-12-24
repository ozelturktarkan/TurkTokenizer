# P159 — Hazır yerel karar motoru

Kullanıcı Jev benzeri küçük bir tahmin motoru istedi. Bu paket hazır eğitilmiş **Kev-0.8B** karar modelini mevcut P21 adaylarına bağlayan ayrı bir bileşen ekler. Yerel model gövdesi ve karar başlığı yüklenir; model verilen adaylar üzerinde sayısal dağılım üretir. Serbest cevap üretimi, optimizer veya yeni eğitim yoktur. P153 sıfırdan küçük sinir ağı, P157 kaynak etiketli lojistik başlıktı; P159 hazır ön eğitim ve karar eğitimi görmüş ağırlıkları kullanır.

## Kaynak ve seçim

Kullanıcının verdiği https://jevai.net/ sayfası kendi altında bağımsız/resmî olmayan kaynak olduğunu belirtiyor. Jev arayüzü için resmî belge: https://docs.typesafe.ai/introduction. Yerel çözümün kendi deposu: https://github.com/jaredpalmer/kev; model kartı: https://huggingface.co/jaredpalmer/kev-0.8b. Jev ile aynı model veya doğruluk garantisi iddia edilmez.

Kev kodu `6b719c3c3f367295f6ef336f4f751cf5ff970abc` (Kev 1.0), ağırlık revizyonu `9a45d25e`, temel model `Qwen/Qwen3.5-0.8B-Base` / `dc7cdfe2` başlangıçlı revizyon. Tam Hub revizyonları indirme sırasında doğrulanır ve kaydedilir. Sonraki yerel yüklemelerde dosya SHA-256'ları karşılaştırılır. Model kartı İngilizce kapsam bildiriyor; Türkçe morfoloji başarısı ölçülmüş varsayılmaz. Karttaki 4 GB GPU çalışabilirliği bizim RTX 4070 ölçümümüz değildir.

## Projeye eklenen API

Yeni ayrı ortamın Python'ında, proje kökünde:

```python
import json
from pathlib import Path
from experiments.p159_kev_engine.engine import LocalDecisionEngine

folder = Path('experiments/p159_kev_engine')
config = json.loads((folder / 'config.json').read_text('utf8'))
receipt = json.loads((folder / 'model-receipt.json').read_text('utf8'))
engine = LocalDecisionEngine(receipt['adapter'], config)
# words: P21'in verdiği bağlam; keys: aynı birimin değişmeyen aday anahtarları.
result = engine.decide(words, index, keys)
```

Bu API kendi kanonik aday envanterini üretmez. Girdi: gözlenen cümle grubu, hedef konumu, P21'in mevcut adayları. Çıktı: seçilen aynı anahtar, aday başına olasılık, süre ve token sayısı. Kök, tam sıralı olay listesi ve son tür bütünüyle gösterilir; ek kodlarının açıklamaları ayrı sunum katmanıdır. Bilinmeyen kod korunur. Etiket, P21/P157 skoru veya önceki inceleme hükmü modele verilmez. Upstream encoder'ın zorunlu `label` alanı sabit 0'dır; ileri hesapta kullanılmaz, eğitim yapılmaz.

Varsayılan karşılaştırma sırası kanoniktir; ters sıra ayrıca tanı içindir, en iyi sıra seçilmez. 512 bağlam tokenı / 4096 toplam dal tokenı / 48 aday sınırı. Uzun girdi kırpılmaz, OUT_OF_SCOPE olarak paydada tutulur. Çıktı olasılığı Türkçe morfoloji için kalibre edilmiş güven sayılmaz.

Karar motoru **gölge modunda** bağlıdır: `accepted_path=None`. Henüz yeni A2 eğitilmemiştir; `turktokenizer.load_selected` ve `a23.runtime` üretim seçimi aynen P21'dir. Yeni motorun A3 olarak kabul yoluna alınması ayrı model kimliğiyle A2 fit/kalibrasyonu gerektirir. Bu paket A2 kazancı veya eksiksiz üretim entegrasyonu iddia etmez; önceden kalibre edilmiş İngilizce sıcaklığı bizim A2 yerine kullanmaz.

## Kullanıcı çalıştırır

Kök `BASLAT.cmd` P159'a yönelir; önceki P157 başlatıcı pakette arşivlidir. İlk çalıştırmada ayrı Python 3.12, Kev kaynak kodu, paketler ve model indirilir. Birkaç GB indirme/depolama gerekir; kesin boyut çözülmüş paketlere bağlıdır. Yerel P145/P21 ortamları değiştirilmez. `uv sync --frozen --no-dev` ile upstream kilidi kurulur, CUDA 12.4 PyTorch 2.6.0 ve gereken bağımlılıkları ayrıca yüklenir; son ortam `uv pip check` ile doğrulanır ve tam freeze kaydedilir. PyPI'daki başka projeye ait `kev` paketi kullanılmaz.

Kurulum üst sınırı 45 dakika; model indirme 30 dakika; model yükleme + 40 ileri hesap için 10 dakika. Bunlar süre tahmini değil durdurma sınırıdır. GPU zorunlu; CPU'ya sessiz geçiş, büyük modele geçiş veya başarısızlıkta otomatik tekrar yok. Kurulu ortam ve indirilmiş model tekrar kullanılır. Tamamlanan aynı paket yeniden çalıştırılmaz (`--force` açık tekrar içindir).

İndirmeden sonra çıkarım ayrı **offline** süreçte yapılır. Türkçe cümleler yerel modelde kalır; Jev/başka ücretli API çağrılmaz. İnternete yalnız herkese açık kod/paket/ağırlık indirmek için çıkılır. Yeni modelin Windows/CUDA çalışma zamanı bu hazırlıkta çalıştırılmadı; yalnız AST ve saf sözleşmeler doğrulandı. Kaynak okumak için bu oturumda yapılan git ls-remote, ortamın DNS hatasıyla başarısız oldu; bu kullanıcı bilgisayarında kurulum denemesi değildir.

## Sabit karşılaştırma ve kayıtlar

P157'deki aynı 20 kayıt, P158'de düzeltilmiş tanı sınıfları ve saklı P21 seçimleri kullanılır. İki seçenek sırası: toplam 40 karar, **eğitim sıfır**. Referans şüpheleri ayrı tutulur; Selanikli ve yedi NOUN karşı örneği ayrı raporlanır. Bu tekrar kullanılan ajan inceleme tanısıdır, bağımsız değerlendirme değildir. Kapalı TEST/84 metin açılmaz. DEV/A2 sonuçları bu 20 örnekten tahmin edilmez.

`status.json`, `result.json`, `GUNLUK.log`, `SONUC.md` ve her koşunun `setup.log`, `download.log`, `run.log`, `predictions.jsonl`, model/ortam makbuzları saklanır. `LATEST_RUN.txt` / `LATEST_COMPLETE.txt` koşuyu gösterir. Süre/GPU belleği/sıra duyarlılığı ve kapsam dışı sayılar sonuçta yer alır. P21 kilidi koşu öncesi/sonrası doğrulanır. Hazırlıktaki `--check` ağ/indirme/eğitim/çıkarım başlatmaz.
