from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P100,P101,P94]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P100/'src/engine'/p.name))==['json.rs']
 oracle=read(BASE/'results/json-oracle.json');manifest=read(BASE/'fixtures/json-cases-manifest.json');assert oracle['status']=='PASS' and oracle['cases']==manifest['cases']==7062 and oracle['byte_comparisons']==oracle['roundtrips']==14124 and oracle['parse_error_cases']==read(BASE/'fixtures/json-invalid-manifest.json')['cases']==270
 results={}
 for arm in ['baseline','fast','bpe']:
  rr=[read(BASE/'results'/f'benchmark-{arm}-{seed}.json') for seed in [8301,8302,8303]];assert all(len(r['timings'])==21 for r in rr);early=[x for r in rr for x in r['timings'][1:4]];steady=[x for r in rr for x in r['timings'][-6:]]
  assert all(t['probability_max_error']<1e-5 for r in rr for t in r['timings'])
  if arm=='fast':assert all(x['stats']['candidate_cache']['payload_bytes']<=4194304 for r in rr for x in r['timings'])
  results[arm]=dict(early_warm_total_seconds=st.median(x['total_seconds'] for x in early),steady_warm_total_seconds=st.median(x['total_seconds'] for x in steady),steady_encoding_seconds=st.median(x['encoding_seconds'] for x in steady),first_encoding_seconds=st.median(r['timings'][0]['encoding_seconds'] for r in rr),first_with_load_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rr),native_rss_mib=st.median(x['native']['rss_mib'] for x in steady) if arm!='bpe' else None,native_private_commit_mib=st.median(x['native']['private_commit_mib'] for x in steady) if arm!='bpe' else None,host_rss_mib=st.median(x['host']['rss_mib'] for x in steady),host_private_commit_mib=st.median(x['host']['private_commit_mib'] for x in steady),early_samples=9,steady_samples=18,processes=3,positions=steady[0]['positions'],wire_bytes=steady[0]['serialized_bytes'],steady_range_seconds=[min(x['total_seconds'] for x in steady),max(x['total_seconds'] for x in steady)],final_cache=rr[-1]['timings'][-1]['stats']['candidate_cache'] if arm!='bpe' else None)
 panel={};digests=set()
 for arm in ['baseline','fast']:
  rr=[read(BASE/'results'/f'panel-{arm}-{i}.json') for i in range(3)]
  for r in rr:
   for x in r['runs']:
    digests.add(x['wire_sha256'])
    if arm=='fast':assert x['stats']['candidate_cache']['payload_bytes']<=4194304
  panel[arm]={name:st.median(r['runs'][index]['rpc_seconds'] for r in rr) for index,name in enumerate(['first_seconds','repeat_seconds'])}
  panel[arm].update(rss_mib=st.median(r['runs'][1]['memory']['rss_mib'] for r in rr),private_commit_mib=st.median(r['runs'][1]['memory']['private_commit_mib'] for r in rr),repeat_cache_misses=st.median(r['runs'][1]['cache_misses'] for r in rr),repeat_cache_hits=st.median(r['runs'][1]['cache_hits'] for r in rr),positions=15940,wire_bytes=77913,final_cache=rr[-1]['runs'][-1]['stats']['candidate_cache'])
 assert len(digests)==1
 summary=dict(json_oracle=oracle,continuation_mode='experiment_completion',stage='P102',baseline_stage='P100',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_ranker_gate_runtime_numeric_source_unchanged=True,json_string_unescaped_scan_changed=True,json_escape_number_serializer_unchanged=True,parse_errors_exact=True,compact_and_spaced_bytes_exact=True,allocation_capacities_may_change=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Assess P102 against contemporaneous P100 on first, steady, panel and memory, including exact candidate-cache equality. Keep only useful measured changes. P101 still identifies search expansion and state/provider work as the dominant diverse-text cost; investigate one such substantial cost next while preserving candidate/rule/score/ID/f32 contracts. No overall BPE claim from reused data. Continue through completion controller.')






 cache_equal=[]
 for seed in [8301,8302,8303]:
  a=read(BASE/'results'/f'benchmark-baseline-{seed}.json')['timings'];b=read(BASE/'results'/f'benchmark-fast-{seed}.json')['timings']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 for i in range(3):
  a=read(BASE/'results'/f'panel-baseline-{i}.json')['runs'];b=read(BASE/'results'/f'panel-fast-{i}.json')['runs']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 summary.update(candidate_cache_statistics_equal=all(cache_equal),cache_comparisons=len(cache_equal),diagnostic_basis='P101')
 assert len(cache_equal)==69
 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P102 — JSON dizgilerinde toplu UTF8 kopyalama

P100 temelinde yalnız json.rs string parser içindeki kaçışsız dal değişti. Her Unicode scalar için chars().next()/push yerine, tırnak/backslash/kontrol karakterine kadar aynı bayt aralığı tek push_str ile kopyalanır. Bu sınırlayıcılar ASCII olduğu için geçerli UTF8 dizgesinin ortasında durulmaz. Kaçış/surrogate/hata, sayı/kapsayıcı ve JSON yazma kodu aynı; aday/rule/features/ranking/gate/runtime/numeric/f32 ağırlıkları hash-identical. Seçili P21 korunur.

P101 tanısında provider_json_parse yaklaşık48ms ilk14metin ve741ms panel tekrar ortancasıydı. İç içe zamanlar toplanmaz ve kazanç tahmini değildir. Ana çeşitli-metin maliyeti hâlâ arama genişletmesidir; bu deney, ayrıştırmada doğrudan görülen tekrar kopyalama maliyetini sınar.

7062 geçerli JSON değerinde14124 kompakt/boşluklu bayt eşitliği ve14124 roundtrip;270geçersiz JSON örneğinde P100 ile aynı hata metni doğrulandı. C0kontrolleri, geçersiz kaçış/surrogate, kesilmiş çokbaytlı metin, tekrar anahtar, sayı ve derinlik sınırı kapsandı. Serializer zaten değişmedi; bu çıktı eşitliği aynı parse değerlerini denetler. Kapasite toplamları dump çıktısına aittir, parsed String veya süreç RAM ölçümü değildir.

2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım;484tam aday/puan/karar;48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Aynı donmuş sınıflandırıcı olasılıkları1e-5 içinde korundu. Kapalı TEST kullanılmadı; yeni bağımsız kalite iddiası yok.

| Kol (baseline=P100) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3taze süreç/kol;ilk+20sıcak;ilk3=9 ve son6=18 ölçüm ortancası. Kollar seri ve dönüşümlü, ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi.
P100/P102 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f};P102/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84metin P100 ilk/tekrar {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s;P102 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.

14metin sıcak native RSS/private: P100 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB;P102 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84metin tekrar native RSS/private: P100 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB;P102 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB.
Host bellekleri ayrı JSON alanlarında. Tek bellek farkı genel RAM üstünlüğü değildir.

69eşleştirilmiş ölçümde candidate cache istatistiklerinin/payload hesaplarının tamamı eşit: {summary['candidate_cache_statistics_equal']}. Sayım kodu ve4MiB/1024 sınırları değiştirilmedi; parsed String kapasitesinin değişmesi mümkün olduğu için bu ayrıca kaydedildi.
84tekrarda P100 hit/miss {panel['baseline']['repeat_cache_hits']:.0f}/{panel['baseline']['repeat_cache_misses']:.0f};P102 {panel['fast']['repeat_cache_hits']:.0f}/{panel['fast']['repeat_cache_misses']:.0f}. Bütün panel wire hashleri aynı:15940konum/77913byte.

P101, kaynakları değiştirmeyen tanı deneyi olarak korunur; P102 üretim davranış referansı P100'dür. P101 iç süreler, ham süreç kontrolleri ve makbuz doğrulaması results/previous-assessment.json içindedir. Daha az konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

Gerçek süreç bitişi completion-controller-v1 ile aynı göreve devam mesajı üretir. Teslim kanıtı ayrı events/P102-20260917.json içindedir; rapor teslimi varsaymaz. Eski heartbeat PAUSED; aynı kapsam için yeniden onay gerekmez.
Sonraki adım: {summary['next_hypothesis']}
"""
 note=f"""# P102 — JSON string ayrıştırma deneyi

Deney {BASE}. Önce autonomous-state.json ve completion-controller-v1/control.json/events/P102-20260917.json oku. enabled=false veya kullanıcı durdurduysa başlatma. Aktif işi/işlenmiş olayı çoğaltma. Yeni deneyin tamamını controller.py run <yeni klasör> ile başlat; eylemi controller.py ack <olayID> <eylem> ile kaydet. Heartbeat PAUSED; devam gerçek süreç bitişiyle aynı görevde.

P100 temelinde yalnız json.rs kaçışsız string dalı: tek tek scalar kopyalamak yerine ASCII sınırlayıcıya kadar UTF8 span kopyası. Kaçış/surrogate/sayı/kapsayıcı/serializer değişmedi; f32 ve aday/ranker/gate/runtime kaynakları aynı.7062geçerli JSON/14124bayt+roundtrip/270aynıhata;2084metin/484audit/cache/Send+Sync geçti.69ölçümde cache istatistikleri eşit: {summary['candidate_cache_statistics_equal']}.

P100/P102 sıcak hız {summary['steady_speedup_vs_baseline']:.3f};84tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f};P102/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. İlk/sıcak/panel/bellek ve cache alanlarını birlikte değerlendir; varyantı otomatik kazanım sayma. Genel hedef tamamlanmadı, TEST kapalı, bağımsız kalite yok.

{summary['next_hypothesis']}
P101 src/profile tanı içindir; gerekiyorsa üretim kaynağı P100 veya doğrulanmış P102 src/engine'den alınır. Açık onay P91-SCOPE-APPROVAL.md içinde; ara raporlar dosyada, aynı izin tekrar sorulmaz.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P102.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P102.md')]=sha(ROOT/'DEVAM-NOKTASI-P102.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P102',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P100/'release-receipt.json'),diagnostic_receipt_sha256=sha(P101/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P102 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
