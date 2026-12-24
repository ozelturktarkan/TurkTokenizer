from common import *
import statistics as st,platform,datetime,shutil
from neural import SEEDS,ALL_ARMS,load_data,macs,schedule

def number(v,d=2):return f'{v:,.{d}f}'.replace(',','_').replace('.',',').replace('_','.')
def integer(v):return number(v,0)
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(str(v) for v in row)+' |' for row in rows])
def run():
 cs=read(BASE/'results/classification-summary.json');reps=read(BASE/'results/representation.json')['groups'];diag=read(BASE/'results/position-diagnostics.json')['groups'];val=read(BASE/'results/native-validation.json');account=read(BASE/'results/model-accounting.json');timing={}
 names={'bpe':'Standart BPE','bpe_rust':'Standart BPE, yeni Rust uygulaması','structured':'P83, ek yapısını okuyan','strong':'P84, güçlü BPE','space':'P84, güçlü BPE + boşluk işareti'}
 for a in ['bpe','bpe_rust','structured','strong','space']:
  rs=[read(BASE/'results'/f'benchmark-{a}-{s}.json') for s in SEEDS];first=[r['timings'][0] for r in rs];warm=[t for r in rs for t in r['timings'][1:]]
  timing[a]=dict(first_pipeline_seconds=st.median(t['total_seconds'] for t in first),load_plus_first_pipeline_seconds=st.median(r['tokenizer_load_seconds']+r['model_load_seconds']+r['timings'][0]['total_seconds'] for r in rs),first_encoding_seconds=st.median(t['encoding_seconds'] for t in first),warm_pipeline_seconds=st.median(t['total_seconds'] for t in warm),warm_encoding_seconds=st.median(t['encoding_seconds'] for t in warm),warm_model_seconds=st.median(t['model_seconds'] for t in warm),warm_feature_seconds=st.median(t['feature_tensor_seconds'] for t in warm),warm_analysis_seconds=st.median(t['p82_analysis_seconds'] for t in warm),warm_representation_seconds=st.median(t['representation_seconds'] for t in warm),first_rss_sum_mib=st.median(t['rss_sum_mib'] for t in first),first_native_rss_mib=st.median(t['native']['rss_mib'] for t in first) if a!='bpe' else None,positions=first[0]['positions'])
 # Verify actual schedule accounting, largest permitted full-batch prefix.
 samples,meta=load_data();budgets=[]
 for seed in SEEDS:
  r=read(BASE/'results'/f'neural-{seed}.json');sched=schedule(seed,meta['task'])
  for a in ['strong','space']:
   m=r['results'][a]['matched'];cost=sum(macs(samples[a],ix,True) for ix in sched[:m['steps']]);assert cost==m['macs'] and cost<=m['budget']<cost+macs(samples[a],sched[m['steps']],True)
   fixed=r['results'][a]['fixed'];assert sum(macs(samples[a],ix,True) for ix in sched[:1000])==fixed['macs']
   budgets.append(dict(seed=seed,arm=a,steps=m['steps'],budget_fraction=m['budget_fraction']))
 tr=meta['task'][:1600];ev=meta['task'][1600:];assert not ({r['movie'] for r in tr}&{r['movie'] for r in ev})
 import unicodedata
 norm=lambda s:' '.join(unicodedata.normalize('NFKC',s).casefold().split())
 overlap=set(norm(r['text']) for r in tr)&set(norm(r['text']) for r in ev)
 write(BASE/'results/accounting-validation.json',dict(status='PASS',budget_checks=budgets,movie_overlap=0,normalized_exact_text_overlap_count=len(overlap),new_independent_accuracy_claim=False))
 # Only a position-count counterfactual for a possible NEXT experiment.
 cache=prepared();docs=read(P82/'fixtures/corpus.json');panelids={d['id'] for d in docs}-{r['id'] for r in meta['task']};future={}
 for group,ids in [('panel',panelids),('evaluation',{r['id'] for r in ev})]:
  pairs=sum(sum(bb[i][0]==1 and bb[i+1][0]==2 for i in range(len(bb)-1)) for ident in ids for bb in [cache[ident]['space']]);positions=reps[group]['space_positions']-pairs
  future[group]=dict(adjacent_root_suffix_pairs=pairs,counterfactual_outer_positions=positions,bpe_positions=reps[group]['bpe_positions'],implemented_or_trained=False)
 write(BASE/'results/next-experiment-position-counterfactual.json',future)
 summary=dict(stage='P84',status='COMPLETE',engineering='PASS',bpe_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,positions=reps,classification=cs['conditions'],timing=timing,
  gains=dict(panel_reduction_vs_p83=1-reps['panel']['space_positions']/30300,panel_excess_vs_bpe=reps['panel']['space_positions']/reps['panel']['bpe_positions']-1,evaluation_reduction_vs_p83=1-reps['evaluation']['space_positions']/34089,evaluation_excess_vs_bpe=reps['evaluation']['space_positions']/reps['evaluation']['bpe_positions']-1,warm_model_time_reduction_vs_p83=1-timing['space']['warm_model_seconds']/timing['structured']['warm_model_seconds'],warm_pipeline_time_reduction_vs_p83=1-timing['space']['warm_pipeline_seconds']/timing['structured']['warm_pipeline_seconds']),validation=val,source_baseline='P82 morphology and frozen P56 standard BPE; P83 structured and BPE models reused, exact matched predictions checked',public_default_changed=False)
 write(BASE/'summary.json',summary)
 from tokenizers import __version__ as tv
 import numpy
 compiler=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
 environment=dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,executable=sys.executable,numpy=numpy.__version__,tokenizers=tv,rust=subprocess.check_output([str(compiler),'--version'],text=True,creationflags=subprocess.CREATE_NO_WINDOW).strip(),platform=platform.platform(),threads={k:os.environ.get(k) for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']},free_v_mib=shutil.disk_usage(BASE).free/2**20)
 write(BASE/'results/environment.json',environment)
 quality=cs['conditions'];g=summary['gains'];time_rows=[]
 for a in ['bpe','bpe_rust','structured','strong','space']:
  t=timing[a];time_rows.append([names[a],number(t['load_plus_first_pipeline_seconds'],4),number(t['warm_pipeline_seconds']*1000,2),number(t['warm_model_seconds']*1000,2),integer(t['positions'])])
 ptable=table(['Küme','P83','P84 güçlü BPE','P84 + boşluk','Standart BPE'],[[label,integer(old),integer(reps[group]['strong_positions']),integer(reps[group]['space_positions']),integer(reps[group]['bpe_positions'])] for group,label,old in [('panel','84 panel metni',30300),('train','1.600 eğitim yorumu',144758),('evaluation','400 değerlendirme yorumu',34089)]])
 qtable=table(['Temsil','Eşit matris bütçesi macro-F1','Aynı 1.000 adım macro-F1','Parametre'],[[names[a],'%'+number(100*quality['matched']['arms'][a]['mean_macro_f1']),'%'+number(100*quality['fixed']['arms'][a]['mean_macro_f1']),integer(quality['matched']['arms'][a]['parameters'])] for a in ALL_ARMS])
 citable=table(['P84 + boşluk eksi','Yüzde puan fark','%95 aralık'],[[names[a],number(100*d['point']),f"[{number(100*d['low'])}; {number(100*d['high'])}]"] for a,d in quality['matched']['space_minus'].items()])
 btable=table(['Küme','P84 + boşluk, ikili biçim','BPE u32 ID dizisi','BPE değişken tamsayı ID yükü'],[[label,integer(diag[group]['space']['binary_wire_bytes']),integer(diag[group]['space']['bpe_u32_bytes']),integer(diag[group]['space']['bpe_uleb128_id_payload_bytes'])] for group,label in [('panel','84 metin'),('evaluation','400 yorum')]])
 mtable=table(['Temsil','İlk tur RSS toplamı, MiB','Yalnız Rust alt süreci, MiB'],[[names[a],number(timing[a]['first_rss_sum_mib']),number(timing[a]['first_native_rss_mib']) if timing[a]['first_native_rss_mib'] is not None else 'Ayrı süreç yok'] for a in ['bpe','bpe_rust','structured','strong','space']])
 report=f'''# P84 — Güçlü BPE ve kökte boşluk işareti

## Sonuç

**Konum sayısı belirgin azaldı; genel BPE üstünlüğü gösterilemedi.** 84 metinde P83'ün 30.300 konumu 19.346'ya indi: %{number(100*g['panel_reduction_vs_p83'])} tasarruf. BPE'nin 18.310 konumundan hâlâ %{number(100*g['panel_excess_vs_bpe'])} fazla. 400 yorumda fark %{number(100*g['evaluation_excess_vs_bpe'])}.

Yeni temsilin macro-F1 ortalaması %78,08; BPE %78,33; P83 %79,99. P84–BPE farkı −0,25 yüzde puan; %95 aralık [−3,45; +3,13]. Bu sonuç ne üstünlük ne de eşdeğerlik kanıtıdır. Morfolojik ID'lerin aynı kalması, morfolojik analizin insan doğruluğunun kanıtı değildir.

Küçük modelin sıcak ileri işlem süresi P83'e göre %{number(100*g['warm_model_time_reduction_vs_p83'])} düştü. Sıcak uçtan uca süre yalnız %{number(100*g['warm_pipeline_time_reduction_vs_p83'])} düştü; morfolojik çözümleme baskın kaldı. Başlangıç dahil ilk kullanım P84'te daha pahalı.

Bu tamamlanmış bir temsil deneyi. Genel giriş turktokenizer.load_selected değiştirilmedi. P21/P81/P82/P83 kaynakları ve kilitleri korunur; 10 MiB sınırı kabul koşulu değildir.

## Ne değişti?

1. P82'nin seçtiği ROOT/AFFIX kimlikleri, A2/A3 ve adayları aynen kaldı. Ardışık eski fallback/yerleşim parçalarının baytları, mevcut standart BPE ile yeniden kodlandı. Yeni BPE eğitilmedi; gerçek sözlük boyutu 26.930.
2. İkinci kolda kökten hemen önceki **yalnız bir ASCII boşluk**, kökün açık prefix bayrağına taşındı. Kökte 24 boyutlu ortak öğrenilen boşluk vektörü var. Boşluk bilgisi hem ikili biçimde hem model girdisinde bulunuyor. Diğer boşluklar, sekmeler, noktalama ve metnin tümü sayıldı.
3. Ek zinciri P83'teki dinamik paket ve sıralı yerel ek kodlayıcısıyla temsil edildi. Bu deneyde kök ve ek paketi hâlâ iki ayrı ana konum.

Örnek: `evlerimizden` = fiziksel `ev` kökü + `ler/imiz/den` ek paketi. ` evlerimizden` aynı iki ana konumda; kök üzerinde prefix=1 bulunur. Ek kayıtları clE0001, ylE0020, hlE0026 ve NUMBER_PL, POSS_1_PLUR, CASE_ABL korunur. Gerçek analizler results/examples.json içinde.

ROOT/AFFIX ID zinciri ve UTF-8 metin tam geri döner. Eski fallback ID zinciri bilerek yenilendi; eski bütün ID dizisinin korunduğu iddia edilmiyor. Yeni BPE ve eski fiziksel ID'ler ayrı tür etiketleriyle ayrılır. Özel yapılı model girdisidir; hazır bir LLM'ye yeni düz sözlük ID'leri gibi takılamaz.

## Konumlar

{ptable}

Panelde boşluk katlaması 5.961 konum kazandırdı. 6.209 kök, 3.471 ek paketi ve 9.666 BPE konumu kaldı. 3.471 ek paketi içinde 6.344 fiziksel ek atomu hâlâ taşınır ve yerel kodlayıcıda işlenir.

84 metnin yalnız 6'sında P84+boşluk BPE'den kısa; 78'inde uzun. 400 yorumda 10 kısa, 12 eşit, 378 uzun. Toplamdaki yaklaşma her metinde üstünlük değildir.

### Bayt maliyeti

{btable}

Bütün değerler bayt. P84 tür etiketleri, kök boşluk bayrağı ve eklerin fiziksel atomlarını taşır. BPE değişken tamsayı sütunu yalnız ID yüküdür; kendi kendini tanımlayan tam dosya değildir. P84, BPE u32 dizisinden bile büyük kaldı. Az ana konum, aynı oranda depolama tasarrufu demek değildir. JSONL wire alanındaki hex karakter sayısı ikili baytın iki katıdır.

## Başarım deneyi

Aynı film ayrımlı 1.600 eğitim / 400 değerlendirme yorumu, 300 değerlendirme filmi; 8301/8302/8303 tohumları. Normalleştirilmiş tam metin örtüşmesi: {len(overlap)}. Bu değerlendirme daha önce görülmüş geliştirme verisidir. Kapalı TEST açılmadı. Etiketler duygu sınıflandırması içindir.

Model: 24 boyut, tek dikkat başlığı, tüm dizi, 8.192 hash embedding kovası, Adam 0,003; kırpma/erken durdurma/evaluasyona göre ayar yok. Ek kollarında 753 semantik satır ve sıralı ek yinelemesi. Boşluk kolu 24 ek parametreye sahip; eşit parametre iddiası yok.

{qtable}

Birincil koşul her tohum için yaklaşık 59,4 milyar ileri+geri matris çarpımı birikimi; dolgu ve yerel ek yinelemesi dahil. Adam, embedding erişimi, scatter, boşluk vektörü ekleme, aktivasyon, softmax ve tokenizer maliyeti bu bütçenin dışında. Tam FLOP veya toplam süre eşitliği değildir. Bütçeye sığan en uzun tam minibatch öneki kullanıldı.

P83 ve BPE modelleri aynı veri, tohum ve bütçeyle önceden eğitildiğinden tekrar eğitilmedi. Altı tarihsel model tekrar yüklendi ve 400 olasılığın tamamı birebir yeniden üretildi; altı yeni P84 modeli de aynı denetimi geçti. Aynı 1.000 adım karşılaştırması saklanmış tahminlere dayanır; bu ara adım ağırlıkları ayrıca teslim edilmiyor.

### Farkların belirsizliği

{citable}

Film kümelerine göre eşli bootstrap, 2.000 tekrar; üç tohum ortalaması. Aralıklar sıfırı içeriyor. Çoklu karşılaştırma düzeltmesi yok ve bu bağımsız yeni test değil. Sonucun istatistiksel olarak belirsiz olması kalite korunmuştur anlamına gelmez; önceden tanımlanmış bir eşdeğerlik sınaması yapılmadı.

Bütün modeller eğitimde %100 sınıflandırma başarısına ulaştı; değerlendirme log-loss değerleri yaklaşık 1,12–1,38. Aşırı öğrenme var. Hash çakışmaları gerçek sözlük maliyetini ve nadir biçim davranışını sınırlar; atomları da kapsayan sayımlar results/model-accounting.json içindedir. Bu bir LLM, üretim, perplexity veya KV-cache deneyi değildir.

## Gerçek süre ve bellek

Eğitim bittikten sonra aynı ilk 14 değerlendirme yorumu, her kol/tohum için ayrı süreçte ölçüldü. İlk kullanım üç süreç ortancası; sıcak kullanım 9 tekrar ortancası. OS dosya önbelleği temizlenmedi. Bu 14 yorum eski ekran görüntüsündeki 14 panel metniyle aynı küme değildir.

{table(['Temsil','Açılış + ilk 14, sn','Sıcak toplam 14, ms','Sıcak yalnız model, ms','Konum'],time_rows)}

Açılış + ilk sütunu tokenizer/model açılışını ve ilk kodlama/özellik/tensor/model işlemini toplar; Python başlangıcı ve ortak NumPy importları hariçtir. Bu toplama gereklidir: P84 P82 motorunu ilk encode çağrısında açarken P83 daha önce açar. Yalnız ilk encode sürelerini yan yana koymak açılış maliyetini farklı sütunlara taşır.

BPE ana referansı mevcut Hugging Face Rust tokenizers kitaplığıdır. Ayrıca aynı standart BPE'nin yeni, oracle ile doğrulanmış saf Rust uygulaması aynı JSONL alt süreç yolu üzerinden ölçüldü. Böylece fark yalnız Python/Rust veya mesaj taşıma farkına bağlanamaz.

P84+boşluğun sıcak turunda yaklaşık {number(timing['space']['warm_analysis_seconds']*1000,2)} ms P82 çözümlemesi, {number(timing['space']['warm_representation_seconds']*1000,2)} ms yeni temsile çevirme, {number(timing['space']['warm_feature_seconds']*1000,2)} ms özellik/tensor hazırlama ve {number(timing['space']['warm_model_seconds']*1000,2)} ms model işlemesi var. Bileşen ortancaları toplam ortancaya tam eşit olmak zorunda değildir. Eski morfolojik çözümleme değiştirilmedi; yeni BPE'ye çevirmenin de ek maliyeti var.

{mtable}

Python/NumPy sınıflandırıcı iki tarafta da araştırma aracıdır; P84 Rust tokenizerı Python başlatmaz. Çıkarımda Adam durumları bütün kollarda atıldı. Bu nedenle RSS değerleri önceki P83 raporundaki optimizer durumu tutulan deneyden farklıdır; bu tablodaki kollar aynı koşullarda yeniden ölçüldü. Toplam RSS paylaşılan sayfaları iki kez sayabilir; eşzamanlı tepe/VRAM veya üretim dağıtımı değildir.

### Eğitim maliyeti

{table(['Temsil','1.000 adım, sn','Eşit matris bütçesi, sn','Bütçeye sığan adımlar'],[[names[a],number(quality['fixed']['arms'][a]['mean_train_seconds']),number(quality['matched']['arms'][a]['mean_train_seconds']),'/'.join(str(v) for v in quality['matched']['arms'][a]['steps_by_seed'])] for a in ALL_ARMS])}

Süreler tensor hazırlama hariç, üç tohum ortalamasıdır. BPE/P83 eğitim süreleri tarihsel P83 ölçümleridir; yeniden zamanlanan çıkarımla karıştırılmamalı. Kısa diziler daha fazla güncelleme sığdırır; bütçe dışındaki Adam maliyeti de artar.

## Doğrulama ve dosyalar

- 2.084 metin, iki yeni temsil: Rust/Python wire eşitliği, birebir UTF-8 ve seçilmiş morfolojik ID sırası.
- Bütün 2.084 metinde yeni Rust standart BPE ID'leri HF referansıyla eşit. Ek {val['bpe_edge_random_unicode_cases']} Unicode/rastgele/sınır durumu geçti. Unicode L/N/boşluk tabloları aynı regex motorundan bütün geçerli kod noktaları taranarak çıkarıldı.
- {val['invalid_packets_rejected']} bozuk/kesilmiş paket reddedildi. 12 tam analiz örneği ve 14 yeni encode P82 referansına eşit.
- 141 sayısal türev koordinatı: en büyük mutlak hata 8,46e-12; dolgu değişmezliği ve küçük eğitim kontrolü geçti.
- Altı yeni ve altı tarihsel model yeniden yüklendi; kaydedilmiş değerlendirme olasılıkları aynen üretildi. Altı yeni koşulun bütçe/toplam adım hesabı ayrıca doğrulandı.
- protocol.json ve pre-training-freeze.json kalite eğitimi başlamadan yazıldı. Kaynak/veri/önceki sürüm SHA-256 denetimleri release-receipt.json ile kapanır.

Ana dosyalar: summary.json, protocol.json, results/classification-summary.json, results/benchmark-*.json, results/native-validation.json, results/examples.json, src/*.rs, scripts/*.py, models/*.npz. Yeni BPE ikili verisi yalnız {integer((BASE/'data/bpe.bin').stat().st_size)} bayt; mevcut P81 model verileri çoğaltılmadı.

## Karar ve sonraki soru

P84 yeni bir araştırma temsili olarak saklanır. Dürüst kazanım: daha az ana model konumu, daha az küçük-model dikkat hesabı ve kayıpsız morfolojik bilgi. Kanıtlanmayanlar: BPE'den daha az toplam konum, daha iyi duygu sınıflandırması, daha hızlı uçtan uca işlem veya daha küçük toplam depolama.

Bir sonraki temsil hipotezi, kök ve ek paketini tek ana konumda birleştirip içeride kök/ek ayrımını korumaktır. Salt konum sayımı, bitişik kök+ek çiftleri birleştirilirse panelde {integer(future['panel']['counterfactual_outer_positions'])}, değerlendirmede {integer(future['evaluation']['counterfactual_outer_positions'])} konum olabileceğini gösteriyor. **Bu henüz uygulanmış/eğitilmiş bir sonuç değil**; yerel birleşim, çıktı/geri çözme ve kalite maliyeti ayrıca sınanmalı. Daha kısa temsil tek başına P82 çözümleme süresini azaltmaz. Yeni A1 kural/aday geliştirme döngüsü açılmadı.

Disk durumu: rapor hazırlanırken V'de yaklaşık {number(environment['free_v_mib'])} MiB boş alan vardı. Eski deneyler silinmedi.
'''
 (BASE/'REPORT.md').write_text(report,encoding='utf8')
 readme='''# TürkTokenizer P84 araştırma prototipi

Sonuçlar: [REPORT.md](REPORT.md), [summary.json](summary.json). Bu sürüm genel girişin yerini almaz.

## Çalıştırma

Derlenmiş dosya: bin/hybrid.exe. Bağımsız Rust sürecidir. Argümanlar sırasıyla:

1. V:\\TurkTokenizer\\Deneyler\\P81-20260916\\data
2. V:\\TurkTokenizer\\Deneyler\\P83-20260916\\data\\kinds.bin
3. Bu dizindeki data/bpe.bin

Standart giriş/çıkış UTF-8 JSONL. Örnek istek:

```json
{"op":"encode","text":" evlerimizden","fold":true}
```

Yanıt `ok`, `result.wire` (hex), `positions`, `bytes`, `p82_positions` ve süre alanlarını içerir. Wire değeri `decode` veya `unpack` isteğine verilir. `fold:false` güçlü BPE koludur; `fold:true` tek ASCII boşluğu köke taşır. `bpe` saf standart BPE ID'lerini; `analyze` özgün P82 analizi ile yeni wire'ı verir. BPE ID'leri ROOT/AFFIX ID'leriyle aynı ad alanı değildir.

Binary: P84HYB1 + NUL, ULEB128 blok sayısı. Blok 0: BPE ID. Blok 1: fiziksel kök ID + bir bayt boşluk bayrağı. Blok 2: uzunluk + P83 dinamik ek paketi. Değişken uzunluklu ek kimliği T0=1, Tnext=(T<<19)|(physical_ID+1); kanonik little-endian baytlar. Hash yalnız deney sınıflandırıcısının embedding tablosundadır; wire kayıpsızdır.

## Yeniden üretme

build.ps1 derler; mevcut P82 rlib ve Rust MSVC 2021 sürüm zincirini kullanır. scripts/common.py Python istemcisi içerir. Python yalnız araştırma, veri hazırlama ve sınıflandırıcı içindir; tokenizer exe onu kullanmaz.

Aşamalar: prepare.py (donmuş BPE ve fixture dönüşümü), validate.py, neural.py (türev kontrolü), run.py (protokol/dondurma ve altı eğitim), benchmark.py, summarize.py, diagnostics.py, report.py, seal.py. Eğitim/değerlendirme çıktıları kasıtlı olarak özel oluşturma kipinde yazılır; tamamlanmış deney üzerinde tekrar çalıştırıp sonuçların üzerine yazmayın. Yeni yeniden üretim dizini kullanın ve yolları gözden geçirin. build_study.py geliştirme sırasında P83 araştırma modelinden P84 kaynaklarını üretmiştir; dondurulan neural.py/train.py asıl kaynaklardır.

P83 BPE ve structured modelleri dışarıdan salt okunur yeniden kullanılır. P81/P82/P83 verileri kopyalanmaz. Tam bağımlılık dosyaları ve SHA-256 değerleri release-receipt.json içindedir. Referans Python ortamı/kitaplık sürümleri results/environment.json'dadır. PyTorch/GPU veya model indirmesi gerekmedi.
'''
 (BASE/'README.md').write_text(readme,encoding='utf8')
 print(json.dumps(dict(gains=g,timing=timing,next_counterfactual=future,free_v_mib=shutil.disk_usage(BASE).free/2**20),indent=2),flush=True)
if __name__=='__main__':run()