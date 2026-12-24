from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [PREV,P101,P94]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if not (PREV/'src/engine'/p.name).exists() or sha(p)!=sha(PREV/'src/engine'/p.name))==['lib.rs','rule_context.rs','rule_literal.rs']
 oracle=read(BASE/'results/literal-oracle.json');assert oracle['status']=='PASS' and oracle['counts']['wire_documents']==2084 and oracle['corpus_checks']['total']>0 and all(x>0 for x in oracle['synthetic_checks'].values())

 for arm in ['baseline','oracle','fast']:
  for group,count in [('raws',86),('budgets',288),('candidates',86),('full_edge_audits',32)]:assert oracle['counts'][arm+'_'+group]==count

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
 summary=dict(literal_oracle=oracle,continuation_mode='experiment_completion',stage='P104',baseline_stage='P103',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,rule_data_and_value_predicate_unchanged=True,ranker_gate_runtime_numeric_source_unchanged=True,borrowed_literal_predicate=True,literal_results_and_errors_exact=True,raw_search_work_counters_exact=True,json_source_unchanged=True,allocation_capacities_may_change=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Assess P104 exact borrowed predicates against P103 on first/steady/panel/memory and preserve the validated fallback. The remaining cold cost is dominated by search expansion; next instrument its transition/surface/context/predicate sub-stages with counted calls and contemporaneous uninstrumented controls before a larger change. Nested times must not be added. Keep fixed candidates/scores/IDs/f32 and closed TEST; independent overall BPE superiority remains unproven. Continue through completion controller.')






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
 report=f"""# P104 — Kural sabitlerini kopyalamadan karşılaştırma

P103 üzerine yeni rule_literal.rs eklendi; rule_context.rs içinde yalnız test çağrısı yönlendirildi. Donmuş rule_data.rs ve rule_values.rs aynıdır. Her koşulda Lit::value ile yeni String/Vec oluşturmak yerine Lit ve Val içerikleri ödünç alınarak karşılaştırılır. Hiçbir kural, aday, arama sırası, sınır, ID, puan veya f32 işlem değişmez. lib.rs yalnız modül ve cfg tanı girişleri ekler.

Önemli eşitlik ayrıntısı: Bool/Int dönüşümü yalnız üst karşılaştırmada uygulanır; iç içe List elemanları eski derived Val equality gibi tür bakımından sıkıdır. Set/List ayrımı, substring, ilk tekrar anahtar, eksik alan, bilinmeyen işlem ve hata türü/metni korunur. Yeni kalıcı önbellek veya normalize kural tablosu yoktur.

Ayrı cfg tanı derlemesinde 2084 metindeki {oracle['corpus_checks']['total']} gerçek predicate sonucu eski tahsisli uygulamayla birebir doğrulandı. Sentetik çapraz kontrol {oracle['synthetic_checks']['total']} karşılaştırma içerir: {oracle['synthetic_checks']['errors']} hata, {oracle['synthetic_checks']['missing']} eksik alan, {oracle['synthetic_checks']['list_contexts']} liste bağlamı. Her donmuş literal ve ek Null/Int/nested/Unicode/Set olguları kapsanır. Tanı derlemesi ölçümlere dahil değildir.

Üç kolda 86 raw, 288 sınır bütçesi, 86 aday, 32 tam edge analizi ve bütün raw arama iş sayaçları eski donmuş referansla aynı. Normal 2084 encode-only/full ID/wire/UTF8/P84 açılım; 484 tam aday/puan/karar; 48 smoke, 56 cache audit; 444 bağlam/bütçe, 6 clear, 1100 tahliye ve Send+Sync geçti. Sınıflandırıcı olasılıkları 1e-5 içinde. Kapalı TEST kullanılmadı; mevcut veri geliştirme/regresyondur.

| Kol (baseline=P103) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3 taze süreç/kol; ilk+20 sıcak, erken 9 ve son 18 ölçüm ortancası. Kollar seri/dönüşümlü; ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi.
P103/P104 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f}; P104/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84 metin P103 ilk/tekrar {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s; P104 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.

14 metin native sıcak RSS/private P103 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB; P104 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84 metin tekrar native RSS/private P103 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB; P104 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB.
Host ölçümleri ayrı ham alanlarda; tahsis azaltımı doğrudan RAM veya genel hız üstünlüğü sayılmaz.

69 eşleşmiş ölçümde candidate cache sayaç/payload eşitliği: {summary['candidate_cache_statistics_equal']}. Mevcut 4MiB/1024 sınırı korunur. Panel wire hashleri aynı: 15940 konum/77913 byte; 14 metin TürkTokenizer 755 konum/3850 byte, BPE 798 konum/3192 byte. Daha az konum daha az byte veya yüksek doğruluk demek değildir. BPE'ye genel üstünlük ve bağımsız kalite artışı kanıtlanmadı.

P103'ün üç eşleşmiş panel tekrarındaki küçük fayda ile üretim temelinde tutulma kararı results/previous-assessment.json içinde; sıcak ve bellek etkileri karışıktır. Seçili P21 ve önceki bütün makbuzlar korunur.
Sonraki adım: {summary['next_hypothesis']}
Gerçek süreç bitişi completion controller ile aynı göreve devam olayı üretir; teslim makbuzu events/P104-20260917.json içindedir. Heartbeat PAUSED; aynı kapsam onayı tekrar gerekmez.
"""
 note=f"""# P104 — Ödünç alınmış kural sabitleri

Deney {BASE}. Önce completion-controller-v1/control.json, autonomous-state.json ve events/P104-20260917.json doğrula. enabled=false veya kullanıcı durdurduysa başlatma. Aktif işi/işlenmiş olayı çoğaltma; yeni deney controller.py run <klasör>, önceki olay controller.py ack <olay> <eylem>. Aynı görev, alt ajan/zamanlayıcı yok.

P103 üzerine rule_literal.rs ve rule_context.rs test çağrısı; lib.rs modül/cfg tanı. Rule data/Val predicate ve diğer kaynaklar aynıdır. Literal String/Vec tahsisi kaldırıldı; top-level bool/int eşitliği ve nested type-strict eşitlik korunur. {oracle['corpus_checks']['total']} gerçek/{oracle['synthetic_checks']['total']} sentetik karşılaştırma, eski hata tür/metni dahil geçti. 2084 corpus, 484 audit, raw/bütçe/edge ve iş sayaçları, cache, Send+Sync geçti.

P103/P104 sıcak {summary['steady_speedup_vs_baseline']:.3f}; panel tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f}; P104/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Ham eşleşmiş süreçleri ve bellek/ilk/sıcak/panel etkisini birlikte incele; varyant otomatik kazanç değildir. Genel hedef tamamlanmadı, TEST kapalı ve bağımsız kalite kanıtı yok.

{summary['next_hypothesis']}
P101 src/profile tanı amaçlı. Kapsam onayı P91-SCOPE-APPROVAL.md; ara raporlar dosyada tutulur.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P104.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P104.md')]=sha(ROOT/'DEVAM-NOKTASI-P104.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P104',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),diagnostic_receipt_sha256=sha(P101/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P104 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
