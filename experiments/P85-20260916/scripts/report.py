from common import *
import statistics as st,datetime,platform,shutil

def fmt(v,d=2):return f'{v:,.{d}f}'.replace(',','_').replace('.',',').replace('_','.')
def integer(v):return fmt(v,0)
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(str(v) for v in row)+' |' for row in rows])
def run():
 cs=read(BASE/'results/classification-summary.json');q=cs['conditions'];rep=read(BASE/'results/representation.json')['groups'];extra=read(BASE/'results/exploratory-simple-comparison.json');diag=read(BASE/'results/diagnostics.json');validation=read(BASE/'results/native-validation.json');grad=read(BASE/'results/gradient-check.json');timing={}
 names={'bpe':'Standart BPE','bpe_rust':'Standart BPE, saf Rust/JSONL','space':'P84, kök + ayrı ek paketi','fused_sum':'P85, basit birleşim','fused_proj':'P85, öğrenilen birleşim'}
 for a in ['bpe','bpe_rust','space','fused_sum','fused_proj']:
  rs=[read(BASE/'results'/f'benchmark-{a}-{s}.json') for s in [8301,8302,8303]];first=[r['timings'][0] for r in rs];warm=[t for r in rs for t in r['timings'][1:]]
  timing[a]=dict(load_plus_first_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rs),first_total_seconds=st.median(t['total_seconds'] for t in first),first_encode_seconds=st.median(t['encoding_seconds'] for t in first),warm_total_seconds=st.median(t['total_seconds'] for t in warm),warm_total_range_seconds=[min(t['total_seconds'] for t in warm),max(t['total_seconds'] for t in warm)],warm_encode_seconds=st.median(t['encoding_seconds'] for t in warm),warm_model_seconds=st.median(t['model_seconds'] for t in warm),warm_features_seconds=st.median(t['feature_tensor_seconds'] for t in warm),warm_analysis_seconds=st.median(t['p82_analysis_seconds'] for t in warm),warm_representation_seconds=st.median(t['representation_seconds'] for t in warm),first_rss_sum_mib=st.median(t['rss_sum_mib'] for t in first),first_native_rss_mib=st.median(t['native']['rss_mib'] for t in first) if a!='bpe' else None,positions=first[0]['positions'])
 gains=dict(panel_fewer_positions_than_bpe=1-rep['panel']['p85_positions']/rep['panel']['bpe_positions'],evaluation_fewer_positions_than_bpe=1-rep['evaluation']['p85_positions']/rep['evaluation']['bpe_positions'],panel_fewer_positions_than_p84=1-rep['panel']['p85_positions']/rep['panel']['p84_positions'],evaluation_fewer_positions_than_p84=1-rep['evaluation']['p85_positions']/rep['evaluation']['p84_positions'],simple_model_time_reduction_vs_p84=1-timing['fused_sum']['warm_model_seconds']/timing['space']['warm_model_seconds'],simple_total_time_reduction_vs_p84=1-timing['fused_sum']['warm_total_seconds']/timing['space']['warm_total_seconds'])
 summary=dict(stage='P85',status='COMPLETE',engineering='PASS',fewer_outer_positions_than_bpe_on_measured_corpora=True,bpe_overall_superiority_demonstrated=False,accuracy_superiority_demonstrated=False,public_default_changed=False,new_independent_accuracy_claim=False,closed_test_used=False,positions=rep,classification=q,exploratory_simple_comparisons=extra,gains=gains,timing=timing,validation=validation,decision='Preserve both arms as an experiment. Simpler fusion is a practical next research reference, not a validated accuracy winner or new stable selection. Main remaining bottleneck is unchanged P82 morphology time.')
 write(BASE/'summary.json',summary)
 import numpy,tokenizers
 compiler=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
 env=dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=sys.version,python_executable=sys.executable,numpy=numpy.__version__,tokenizers=tokenizers.__version__,platform=platform.platform(),rust=subprocess.check_output([str(compiler),'--version'],text=True,creationflags=subprocess.CREATE_NO_WINDOW).strip(),threads={k:os.environ.get(k) for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']},free_v_mib=shutil.disk_usage(BASE).free/2**20)
 write(BASE/'results/environment.json',env)
 ptable=table(['Küme','P84','P85, her iki birleşim','Standart BPE','BPE’ye göre azalma'],[[label,integer(rep[g]['p84_positions']),integer(rep[g]['p85_positions']),integer(rep[g]['bpe_positions']),'%'+fmt(100*(1-rep[g]['p85_positions']/rep[g]['bpe_positions']))] for g,label in [('panel','84 panel metni'),('train','1.600 eğitim yorumu'),('evaluation','400 değerlendirme yorumu')]])
 qtable=table(['Temsil','Eşit matris bütçesi macro-F1','Aynı 1.000 adım macro-F1','Eşit bütçe log-loss ↓','Parametre'],[[names[a],'%'+fmt(100*q['matched']['arms'][a]['mean_macro_f1']),'%'+fmt(100*q['fixed']['arms'][a]['mean_macro_f1']),fmt(q['matched']['arms'][a]['mean_log_loss'],3),integer(q['matched']['arms'][a]['parameters'])] for a in ['bpe','space','fused_sum','fused_proj']])
 citable=table(['Ön kayıtlı öğrenilen birleşim eksi','Fark, yüzde puan','%95 aralık'],[[names[a],fmt(100*d['point']),f"[{fmt(100*d['low'])}; {fmt(100*d['high'])}]"] for a,d in q['matched']['fused_proj_minus'].items()])
 etable=table(['Ek keşifsel basit birleşim eksi','Fark, yüzde puan','%95 aralık'],[[names[a],fmt(100*d['point']),f"[{fmt(100*d['low'])}; {fmt(100*d['high'])}]"] for a,d in extra['conditions']['matched'].items()])
 ttable=table(['Temsil','Açılış + ilk 14, sn','Sıcak toplam 14, ms','Sıcak yalnız model, ms','Ana konum'],[[names[a],fmt(timing[a]['load_plus_first_seconds'],4),fmt(timing[a]['warm_total_seconds']*1000),fmt(timing[a]['warm_model_seconds']*1000),integer(timing[a]['positions'])] for a in ['bpe','bpe_rust','space','fused_sum','fused_proj']])
 mtable=table(['Temsil','İlk tur RSS toplamı, MiB','Yalnız Rust alt süreci, MiB'],[[names[a],fmt(timing[a]['first_rss_sum_mib']),fmt(timing[a]['first_native_rss_mib']) if timing[a]['first_native_rss_mib'] is not None else 'Ayrı süreç yok'] for a in ['bpe','bpe_rust','space','fused_sum','fused_proj']])
 btable=table(['Küme','P84 ikili','P85 ikili','BPE u32 dizisi','BPE değişken tamsayı yükü'],[[label,integer(rep[g]['p84_wire_bytes']),integer(rep[g]['p85_wire_bytes']),integer(rep[g]['bpe_u32_bytes']),integer(rep[g]['bpe_varint_bytes'])] for g,label in [('panel','84 metin'),('evaluation','400 yorum')]])
 unseen=diag['unseen_combinations'];simpleci=extra['conditions']['matched']['bpe'];primaryci=q['matched']['fused_proj_minus']['bpe']
 report=f'''# P85 — Kök ve ek paketini tek ana konumda birleştirme

## Sonuç

**BPE'den daha az ana model konumu üreten, kayıpsız bir temsil artık çalışıyor.** 84 metinde {integer(rep['panel']['p85_positions'])} konum, BPE'de {integer(rep['panel']['bpe_positions'])}: %{fmt(100*gains['panel_fewer_positions_than_bpe'])} azalma. 400 yorumda azalma %{fmt(100*gains['evaluation_fewer_positions_than_bpe'])}. Bu sonuç bu ölçülen veri grupları içindir; bütün metinler için garanti değildir.

Basit birleşim macro-F1 %78,75; BPE %78,33. +0,42 yüzde puanlık farkın ek keşifsel %95 aralığı [−2,69; +3,59]; **doğruluk üstünlüğü veya eşdeğerlik kanıtı yok**. Önceden birincil seçilen öğrenilen birleşim %77,08 verdi; BPE'ye −1,25 puan, %95 aralık [−4,66; +1,91]. Ek parametreli birleşim bu pilotta beklenen faydayı vermedi. İki sonuç da saklandı; birincil sonuç sonradan basit birleşimle değiştirilmedi.

Basit birleşimde yalnız küçük model süresi P84'e göre %{fmt(100*gains['simple_model_time_reduction_vs_p84'])} kısaldı. Uçtan uca sıcak süre yaklaşık {fmt(timing['fused_sum']['warm_total_seconds']*1000)} ms; BPE {fmt(timing['bpe']['warm_total_seconds']*1000)} ms. Morfolojik çözümleme baskın kaldı. Depolama ve toplam çalışma süresinde BPE üstünlüğü gösterilmedi.

Genel giriş ve kararlı sürüm değişmedi. P21/P81/P82/P83/P84, f32 ağırlıklar ve morfolojik kararlar korunur. 10 MiB hedefi yoktur.

## Birleştirme ne yapıyor?

P84'ün her bitişik ROOT + ek paketi çifti yeni bir bileşik bloğa dönüşür. Bloğun içinde fiziksel kök ID, önceki ASCII boşluğun açık bayrağı ve sıralı fiziksel ek ID paketi tutulur. Diğer BPE, kök ve kökü olmayan ek blokları aynen kalır. Arada başka blok varsa birleştirme yapılmaz.

`evlerimizden` artık **bir ana konum**: kök `ev`, ek zinciri `ler + imiz + den`. ` evlerimizden` de bir ana konum; boşluk bayrağı 1. clE0001 / ylE0020 / hlE0026 kayıtları ve NUMBER_PL / POSS_1_PLUR / CASE_ABL işlevleri aynı fiziksel ID'lerle korunur. Gerçek çalıştırılmış örnekler results/examples.json içinde.

Ek zinciri, P83/P84'teki sıralı yerel kodlayıcıdan geçirilir. İki seçenek:

- **Basit birleşim:** `(kök_vektörü + ek_vektörü) / sqrt(2)`. Yeni öğrenilen parametre yok.
- **Öğrenilen birleşim:** `tanh(kök_vektörü @ R + ek_vektörü @ T + f)`. R ve T başlangıçta I/sqrt(2), f sıfır; 1.176 ek parametre.

Ardından varsa ortak boşluk vektörü eklenir. Böylece ana dikkat katmanı tek konum görür, yerel ek kodlayıcısı ekleri okumaya devam eder. Bileşik sözcük başına yeni embedding satırı ayrılmaz. BPE'yi değiştiren ön işlem P84'ten aynen kullanıldı; bu deneyde yeni BPE eğitilmedi.

**Kayıpsız olan ikili veri biçimidir.** Öğrenilen tek vektörden özgün kök/ek ID'lerinin geri çıkarılabildiği iddia edilmiyor. `unfuse` P84'ün bütün blok dizisini birebir geri verir; `decode` metni verir. Bu özel bir yapılı model girdisidir; hazır LLM'ye sıradan düz token ID'leri gibi takılamaz. Üretim için ayrıca uygun çıktı/çözme modeli gerekir.

## Konumlar ve gerçek bayt maliyeti

{ptable}

Panelde 3.406 kök+ek çifti birleştirildi. 2.803 kök tek başına, 65 ek paketi bitişik kök olmadan kaldı. Ana konumlar azalsa da paneldeki 6.344 ek atomu ve değerlendirmedeki 6.980 ek atomu hâlâ taşınır/işlenir.

84 metnin tamamı BPE'den kısa. 400 yorumun 333'ü kısa, 67'si eşit; bu grupta uzun çıkan yok. Eğitim dahil 2.084 belge boyunca kayıpsızlık ve BPE referans ID'leri doğrulandı. Bu, görülmemiş metinler için uzunluk garantisi değildir.

{btable}

Tablodaki değerler bayt. P85, P84'ten küçük fakat BPE u32 dizisinden büyük: panelde 77.913'e karşı 73.240, değerlendirmede 87.118'e karşı 67.828. Değişken tamsayı sütunu yalnız BPE ID yüküdür; tam kendini tanımlayan dosya değildir. JSONL hex alanı ikili veriden iki kat karakter taşır. **Daha az ana konum, daha az toplam bayt anlamına gelmedi.**

## Kalite deneyi

Aynı 1.600 eğitim / 400 değerlendirme yorumu; 300 değerlendirme filmi, üç tohum 8301/8302/8303. Eğitim/değerlendirme film ve normalleştirilmiş tam metin örtüşmesi sıfır. Değerlendirme daha önce tekrar tekrar görüldüğünden geliştirme verisidir. Kapalı TEST kullanılmadı; insan morfolojik doğruluk sınaması yapılmadı.

24 boyut, tek dikkat başlığı, tüm dizi, 8.192 hash embedding kovası, 753 semantik ek satırı, Adam 0,003, norm kırpma 5. Dizi kesme ve değerlendirmeye göre erken durdurma/ayar seçimi yok. BPE'nin gerçek sözlük boyutu 26.930; deney sınıflandırıcısı tam sözlük embedding/softmax tablosu kullanmıyor.

{qtable}

Log-loss küçük olduğunda daha iyidir. Basit birleşimin F1'i sayısal olarak BPE'den yüksek olsa da log-loss'u daha kötü. Bütün kollar eğitimde %100 sınıflandırma başarısına ulaştı; bu küçük görevde aşırı öğrenme var. Morfolojik kimliklerin korunması, bu kararların insan referansına göre doğru olduğu anlamına gelmez.

### Hesap bütçesi ve referanslar

Birincil koşul, her tohumda yaklaşık 59,4 milyar ileri+geri matris çarpımı birikimi. Dolgulu dikkat, projeksiyonlar, ek yinelemesi ve öğrenilen birleşimin iki projeksiyonu dahil. Bütçeye sığan en uzun tam minibatch öneki kullanıldı ve ayrıca tekrar hesaplandı. Adam, embedding/scatter, doğrusal olmayan işlemler, basit toplama, boşluk vektörü ekleme, softmax ve tokenizer hariç. **Eşit toplam FLOP veya duvar süresi iddiası yok.** İlk 1.000 adım sonuçları da saklandı.

BPE/P84 modelleri aynı veri, tohum ve bütçeyle daha önce eğitildiği için yerinde yeniden kullanıldı. Altı referans ve altı yeni model yüklendi; 400 değerlendirme olasılığı tamamında birebir yeniden üretildi. 1.000 adım ara sonuçlarında saklanmış tahminler kullanılır; bu ara ağırlıklar ayrıca teslim edilmez.

P84 ve iki P85 kolu aynı kök, BPE ve ek atomu embedding anahtarlarını kullanır; tüm atomları içeren hash çakışma sayıları aynıdır. Basit birleşimin P84'e göre parametre sayısı da aynı. Öğrenilen kol 1.176 parametre ekler. BPE daha az parametre kullanır; eşit parametre iddiası yok.

### Ön kayıtlı birincil ve ikincil farklar

{citable}

Film kümelerine göre eşli bootstrap, 2.000 tekrar, üç tohum ortalaması; çoklu karşılaştırma düzeltmesi yok. Aralıklar sıfırı içeriyor; bu sonuçlardan üstünlük veya eşdeğerlik çıkarılamaz.

### Basit birleşimin ek keşifsel karşılaştırması

{etable}

Bu iki aralık eğitim sonuçları görüldükten sonra basit birleşimi yorumlamak için eklendi; ön kayıtlı birincil sınama değildir. Protokol, model, eşik veya eğitim sonuçları değiştirilmedi. Bu ayrım results/exploratory-simple-comparison.json içinde açıkça kayıtlı.

### Yeni kök-ek birleşimleri

Eğitimde {integer(unseen['training_unique_root_suffix_combinations'])} farklı fiziksel kök+ek birleşimi vardı. Değerlendirmedeki {integer(unseen['fused_occurrences'])} bileşik karşılaşmanın {integer(unseen['root_suffix_combination_unseen_occurrences'])}'i eğitimde görülmemiş kök+ek birleşimi; {integer(unseen['suffix_chain_unseen_occurrences'])}'i görülmemiş fiziksel ek zinciri içeriyor. Hepsi yeni sözlük satırı ayırmadan kayıpsız kodlandı. Bu sayılar nadir sözcük doğruluğu kanıtı değildir.

## Süre ve bellek

Eğitim bittikten sonra her kol/tohum için yeni süreç, aynı ilk 14 değerlendirme yorumu kullanıldı. Bu yorumlar eski ekran görüntüsündeki 14 panel metni değildir. Açılış ve ilk tur üç süreç ortancası; sıcak değerler dokuz tekrar ortancası. OS dosya önbelleği temizlenmedi.

{ttable}

Açılış + ilk sütunu model/tokenizer açılışı ve ilk kodlama/özellik/tensor/model işlemini kapsar; Python başlangıcı ve ortak NumPy importları hariç. P84/P85 P82 motorunu ilk encode sırasında açar. Basit ve öğrenilen birleşim aynı Rust wire çıktısını kullanır; sadece küçük modelin birleşim hesabı farklıdır.

BPE ana referansı Hugging Face'in Rust tokenizers kitaplığıdır. Ek saf Rust/JSONL satırı aynı BPE ID'lerini, P85 ile aynı alt süreç taşımasını kullanarak üretir. Bu satır da BPE'nin çok daha hızlı olduğunu gösteriyor; fark yalnız Python/Rust diline bağlanamaz.

Basit birleşimin sıcak turunda yaklaşık {fmt(timing['fused_sum']['warm_analysis_seconds']*1000)} ms P82 çözümleme, {fmt(timing['fused_sum']['warm_representation_seconds']*1000)} ms temsile çevirme, {fmt(timing['fused_sum']['warm_features_seconds']*1000)} ms özellik/tensor ve {fmt(timing['fused_sum']['warm_model_seconds']*1000)} ms model var. Bileşen ortancaları toplam ortancaya tam eşit olmak zorunda değildir.

Daha az konum, modelin kendi süresini P84'e göre azalttı. Uçtan uca P84/P85 farkları yaklaşık yüzde birin altında; bu gürültülü küçük zaman farklarını güvenilir hız üstünlüğü diye yorumlamıyoruz. Yerel ek kodlayıcısının maliyeti sürdüğünden yalnız model süresi de bu CPU/küçük-model koşulunda BPE'den düşük değil. Büyük LLM veya GPU için genelleme yapılmadı.

{mtable}

NumPy sınıflandırıcısı bütün kollarda Python içindedir. Rust tokenizer Python başlatmaz. Çıkarımda optimizer durumlarının belleği bütün kollarda serbest bırakıldı; yukarıdaki RSS toplamları paylaşılan sayfaları iki kez sayabilir. Eşzamanlı tepe, VRAM veya üretim dağıtımı değildir. Yalnız Rust BPE yaklaşık 6,39 MiB; Rust P85 yaklaşık 14,47–14,50 MiB. Bellekte genel BPE üstünlüğü gösterilmedi.

### Eğitim süresi

{table(['Temsil','Aynı 1.000 adım, sn','Eşit matris bütçesi, sn','Bütçeye sığan adımlar'],[[names[a],fmt(q['fixed']['arms'][a]['mean_train_seconds']),fmt(q['matched']['arms'][a]['mean_train_seconds']),'/'.join(str(v) for v in q['matched']['arms'][a]['steps_by_seed'])] for a in ['bpe','space','fused_sum','fused_proj']])}

Üç tohum ortalaması, tensor hazırlama hariç. BPE/P84 eğitim süreleri önceki deneylerin tarihsel ölçümleridir; çıkarım süreleri bu deneyde yeniden ölçüldü. Daha kısa dizi bütçeye daha çok güncelleme sığdırabilir; bütçe dışındaki optimizer maliyeti büyür. Birinci 1.000 adımda P85 basit kolunun matris bütçesi BPE'den küçük olsa da duvar süresi daha uzundur.

## Doğrulama ve yeniden üretme

- 2.084 metin: Rust/Python wire eşitliği, tam P84 blok dizisine geri dönüş, seçilmiş fiziksel kök/ek ID'leri ve UTF-8 eşitliği.
- Aynı 2.084 metinde P85'in kullandığı donmuş Rust BPE, HF oracle ID'leriyle eşit. P84'teki 5.331 Unicode/sınır testi korunmuş kaynak makbuzunun parçasıdır; bu deneyde tekrar çalıştırılmış gibi sayılmadı.
- 1–150 ek uzunluğunda 150 rastgele akış; {validation['bad_packets_rejected']} bozuk/kesilmiş/kanonik olmayan paket reddi. 12 tam analiz ve 14 yeni encode P82 referansıyla eşit.
- Basit birleşim 153, öğrenilen birleşim 189 sayısal türev koordinatı; en büyük mutlak hata 1,14e-11 altında. Dolgu değişmezliği ve küçük sentetik öğrenme kontrolü geçti.
- Altı yeni + altı eski modelin tamamı yeniden yüklendi. Altı yeni bütçe ve azami tam-adım hesabı tekrar doğrulandı. 15 zamanlama süreci, 60 fazda gerçek metin -> wire -> model tahminleri kontrol edildi.
- protocol.json ve pre-training-freeze.json kalite eğitimi başlamadan yazıldı. Kapanış makbuzu önceki sürümlerin ve yeni çıktıların SHA-256 değerlerini korur.

Çalıştırma ve wire biçimi README.md'de. Native kaynak src/word.rs ve src/main.rs; önceki motor kaynakları yerinde salt okunur kullanılır. Betikler scripts altında; altı yeni model models altında. Hiçbir eski model/veri çoğaltılmadı ve eski deney silinmedi.

## Karar

Kullanıcının dinamik kök:ek fikrinin **konum sayısı ve kayıpsız bilgi taşıma** kısmı bu deneyde çalıştı. Basit birleşim yeni araştırmalar için daha sade bir referans; doğruluk kazananı veya yeni kararlı sürüm ilan edilmedi. Öğrenilen birleşim de olumsuz sonucu ile korunur.

Şimdiki dürüst cevap: Bu veri gruplarında BPE'den kısa ana diziler, korunmuş morfolojik bilgi ve birleşim başına yeni dev sözlük gerektirmeyen giriş temsili elde ettik. BPE'den genel olarak daha doğru, daha hızlı veya daha az bellek/depolama kullanan bir tokenizer elde ettiğimizi söyleyemiyoruz.

Bir sonraki yararlı adım, aynı aday/puan/ID sonuçlarını koruyarak P82 çözümleme süresinin hangi Rust aşamalarında harcandığını ölçmektir. Bu öneri yeni A1 kural/aday genişletme döngüsü değildir. Daha güçlü kalite iddiası için bu eski 400 yorumu tekrar ayarlamak yerine bağımsız değerlendirme gerekir. Bu deneyde yeni ayar döngüsü başlatılmadı.

Disk: rapor yazılırken V'de yaklaşık {fmt(env['free_v_mib'])} MiB boş alan kaldı. Yeni büyük veri/model kopyası için alan yetersiz; mevcut sürümler korunuyor.
'''
 (BASE/'REPORT.md').write_text(report,encoding='utf8')
 print(json.dumps(dict(gains=gains,timing=timing,free_v_mib=shutil.disk_usage(BASE).free/2**20),indent=2),flush=True)
if __name__=='__main__':run()