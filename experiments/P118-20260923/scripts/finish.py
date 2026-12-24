from common import *
from profiler_checks import check
from sample_checks import check_sample
import statistics as st,datetime,random,math
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1182026)
 boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000));ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,local_gain=ci[1]<1)
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 old=read(PREV/'release-receipt.json')
 for rel,h in old['files_sha256'].items():assert sha(PREV/rel)==h,rel
 for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
 checks={n:read(BASE/'results'/(n+'.json')) for n in ['behavior-validation','cache-validation','diagnostic-validation','reference-validation','bpe-validation','source-scope','rust-selftest','build','mask-oracle','first-query','suffix-oracle-validation','sampler-validation']}
 assert all(x['status']=='PASS' for x in checks.values())
 v=checks['behavior-validation'];assert v['counts']['exact_physical_id_documents']==2084 and v['counts']['exact_full_audits']==484
 assert v['audit_stream_sha256']==read(PREV/'results/behavior-validation.json')['audit_stream_sha256']
 timing={a:[read(BASE/'results'/f'timing-{a}-{i}.json') for i in (range(6) if a!='bpe' else [0,2,4])] for a in ['baseline','candidate','bpe']}
 equality=0
 for i in range(6):
  historical=read(PREV/'results'/f'timing-candidate-{i}.json')
  for a,b,h in zip(timing['baseline'][i]['runs'],timing['candidate'][i]['runs'],historical['runs']):
   assert a['before']['candidate_cache']==b['before']['candidate_cache']==h['before']['candidate_cache']
   assert a['after']['candidate_cache']==b['after']['candidate_cache']==h['after']['candidate_cache']
   assert a['filter_info']==b['filter_info'];assert a['output_sha256']==b['output_sha256'];equality+=1
 diag={a:read(BASE/'results'/f'diagnostic-{a}-0.json') for a in ['baseline','candidate']}
 hd=read(PREV/'results/diagnostic-candidate-0.json')
 for a,b,h in zip(diag['baseline']['runs'],diag['candidate']['runs'],hd['runs']):
  for r in [a,b]:check(r['profile'],r['before'],r['after'])
  assert a['profile']['counters']==b['profile']['counters']==h['profile']['counters']
  assert a['before']['candidate_cache']==b['before']['candidate_cache']==h['before']['candidate_cache']
  assert a['after']['candidate_cache']==b['after']['candidate_cache']==h['after']['candidate_cache']
  assert a['filter_info']==b['filter_info']
  al=b['allowed_info'];sc={x['label']:x for x in b['profile']['scopes']}
  assert al[0]==sc['SEARCH_PREFILTER']['calls']
  assert al[5]==b['filter_info'][0] and al[9]==b['profile']['counters']['search_rule_attempts']
  assert al[1]<=al[0]*27 and al[2]>=al[1] and al[8]==0
 perf={}
 for arm,rr in timing.items():
  expected=checks['bpe-validation']['ids_sha256'] if arm=='bpe' else checks['reference-validation']['wire_sha256']
  for r in rr:assert r['arm']==arm and len(r['runs'])==4 and all(t['output_sha256']==expected for t in r['runs'])
  perf[arm]=dict(processes=len(rr),first_seconds=st.median(r['runs'][0]['rpc_seconds'] for r in rr),warm_seconds=st.median(st.median(t['rpc_seconds'] for t in r['runs'][1:]) for r in rr),ready_seconds=st.median(r['spawn_ready_seconds'] for r in rr),init_seconds=st.median(r['init_seconds'] for r in rr),ready_init_first_seconds=st.median(r['first_with_ready_init_seconds'] for r in rr),final_native_memory={k:st.median(r['runs'][-1]['native_memory'][k] for r in rr) for k in rr[0]['runs'][-1]['native_memory']},first_native_memory={k:st.median(r['runs'][0]['native_memory'][k] for r in rr) for k in rr[0]['runs'][0]['native_memory']},positions=rr[0]['runs'][0]['positions'],serialized_bytes=rr[0]['runs'][0]['serialized_bytes'])
 ratios={}
 for name in ['first','warm','ready_init_first']:
  def val(r):return r['runs'][0]['rpc_seconds'] if name=='first' else st.median(t['rpc_seconds'] for t in r['runs'][1:]) if name=='warm' else r['first_with_ready_init_seconds']
  ratios[name]=comparison([val(c)/val(b) for b,c in zip(timing['baseline'],timing['candidate'])])
 memory_delta={k:st.median(c['runs'][-1]['native_memory'][k]-b['runs'][-1]['native_memory'][k] for b,c in zip(timing['baseline'],timing['candidate'])) for k in timing['baseline'][0]['runs'][-1]['native_memory']}
 info=checks['mask-oracle']['plan_info'];assert info[0:2]==[1,1]
 plan=dict(rows=info[2],predicates=info[3],estimated_reserved_heap_bytes=info[4],static_cell_bytes=info[5],variant_string_capacity_bytes=info[6],extra_query_bool_elements=info[3],original_output_bool_elements=info[2],estimate_excludes_allocator_overhead=True)
 scopes={}
 for arm,r in diag.items():
  scopes[arm]={label:dict(inclusive_seconds=st.median(next(s['inclusive_ns'] for s in t['profile']['scopes'] if s['label']==label)/1e9 for t in r['runs'][1:]),calls=st.median(next(s['calls'] for s in t['profile']['scopes'] if s['label']==label) for t in r['runs'][1:])) for label in ['SEARCH_PREFILTER','SEARCH_API','SEARCH_RULE_LOOP']}
 allowed_labels=['search_plans_created','classes_built','class_uses','source_rows_scanned','pair_elements_built','logical_skipped_mids','peak_retained_list_capacity_bytes','build_ns','oracle_class_checks','allowed_pair_visits','primary_stack_estimate_bytes','pair_element_bytes']
 allowed_warm={k:st.median(t['allowed_info'][i] for t in diag['candidate']['runs'][1:]) for i,k in enumerate(allowed_labels)}
 assert checks['mask-oracle']['allowed_list_oracle_passed']
 assert checks['mask-oracle']['actual_encode_allowed_info'][0]==checks['mask-oracle']['actual_encode_mask_calls']

 overhead_ok=all(ratios[k]['bootstrap95'][1]<=1.05 for k in ['first','warm'])
 sample_records=[];attribution=[]
 for i,r in enumerate(timing['candidate']):
  for j,x in enumerate(r['runs']):
   s=x['sample'];check_sample(s,diag['candidate']['runs'][j]['profile']['counters']['search_rule_attempts'],118202600+1009*i+31*j)
   sample_records.append(dict(process=i,pass_index=j,sample=s))
  ss=[x['sample'] for x in r['runs'][1:]];total=sum(x['root_ns'] for x in ss);labels=ss[0]['stage_labels']
  stages={label:dict(ns=sum(x['stage_ns'][k] for x in ss),calls=sum(x['stage_calls'][k] for x in ss),fraction=sum(x['stage_ns'][k] for x in ss)/total) for k,label in enumerate(labels)}
  lead=max(stages,key=lambda k:stages[k]['ns'])
  attribution.append(dict(process=i,samples=sum(x['samples'] for x in ss),sample_total_ns=total,residual_fraction=sum(x['residual_ns'] for x in ss)/total,stages=stages,leading_stage=lead))
 for j,r in enumerate(diag['candidate']['runs']):check_sample(r['sample'],r['profile']['counters']['search_rule_attempts'],118202600+31*j)
 leading=attribution[0]['leading_stage']
 robust=overhead_ok and all(x['leading_stage']==leading and x['samples']>=5000 and x['stages'][leading]['calls']>=200 for x in attribution)
 majority=robust and all(x['stages'][leading]['fraction']>.5 for x in attribution)
 summary=dict(stage='P118',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cache_limit_bytes=4194304,entry_limit=1024,timing=perf,paired_sample_over_baseline=ratios,overhead_gate_passed=overhead_ok,robust_local_leading_stage=leading if robust else None,sampled_majority=majority,warm_attribution_by_process=attribution,sample_validation_passes=28,paired_final_native_memory_delta=memory_delta,executable_bytes={a:x['bytes'] for a,x in checks['build']['binaries'].items()},behavior_validation=v['counts'],raw_output_stats_cases=checks['diagnostic-validation']['raw_cases'],timing_cache_equalities=equality,diagnostic_work_cache_equalities=4,source_scope=checks['source-scope'],public_default_changed=False,bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Review diagnostic and choose one evidence-backed behavior-preserving optimization under latest explicit user authorization; keep automatic loop disabled.')
 write(BASE/'results/sample-consistency.json',dict(status='PASS',records=sample_records,diagnostic_passes=4))
 table='\n'.join(f"| {a} | {r['first_seconds']:.5f} | {r['warm_seconds']:.5f} | {r['final_native_memory']['rss_mib']:.3f} | {r['final_native_memory']['private_commit_mib']:.3f} |" for a,r in perf.items())
 fractions='\n'.join(f"| {label} | {100*st.median(x['stages'][label]['fraction'] for x in attribution):.2f}% | {min(x['stages'][label]['calls'] for x in attribution)} |" for label in sorted(attribution[0]['stages'],key=lambda k:st.median(x['stages'][k]['fraction'] for x in attribution),reverse=True))
 report=f'''# P118 — Kural uygulamasının örneklemeli maliyet tanısı
Mühendislik PASS. Ölçüm yükü kabulü: {overhead_ok}. Sağlam yerel lider: {summary['robust_local_leading_stage']}; örneklem toplamının çoğunluğu: {majority}.
P117 iki kolda aynı. Tek fark rule_sample tanı kodu; bu bir üretim hızlandırması değildir.
Altı taze AB/BA süreç çifti,84gelişim metni ilk+3tekrar;3taze BPE. Cache4MiB/1024. Python dış sürücü; yalnız RustPID belleği. Saat/RPC/snapshot kapsamı protokolde.
| Kol | İlk sn | Tekrar sn | Son WS MiB | Son private MiB |
|---|---:|---:|---:|---:|
{table}

Ölçüm yükü oranları: {json.dumps(ratios,ensure_ascii=False)}.
Ön kayıtlı kabul: ilk ve sıcak örneklem/referans üst95<=1.05;50.000 eşleştirilmiş bootstrap seed1182026. Başarısız kabulde aşama süreleri geçicidir, ölçüm tekrarlanıp eşik kovalanmaz.
## Örneklenen apply maliyeti
Aşağıdaki paylar seçilmiş apply çağrılarının toplam süresi içindedir; tüm SEARCH veya tüm tokenize süresinin payı değildir. Sıfırla sonuçlanan denemeler ve erken dönüşler toplamda kalır. İşlem başına üç sıcak geçiş toplanıp altı sürecin medyanı verilir.
| Aşama | Örneklem toplamındaki payın medyanı | Süreç başına en az çağrı |
|---|---:|---:|
{fractions}

Örneklem paydası dışına ekstrapolasyon veya eski profil ağacına ekleme yapılmadı. Kalıntı payı işlem bazında summary.json içindedir; destructor/diğer iş/ölçüm muhasebesi içerir. Küçük aşamalar saat maliyetinden etkilenebilir; toplam5% kabul aşama hassasiyet sınırı değildir. Hiçbir tahmini saat düzeltmesi uygulanmadı.
Örnek seçimi ordinalhash1/128; tüm aşamalar aynı örneği takip eder. Seedler önceden sabit.24ana+4ayrı tanı geçişinde attempt/workcount,terminal,erken dönüş,hata,stage çağrıları ve bağımsız NumPy seçim/xor doğrulaması geçti. Gerçek veri aborted0.
2084fizikselID/wire/UTF8/unfuse,484audit,396raw/bütçe/cache,mask/list/suffixoracle,48samplervakası veRustbirimtestleri PASS. Aday/kurallar/sıra/bütçe/skor/ID/f32 değişmedi.
BPE ile ölçüm aynı paneldedir; TT15940konum/77913wirebayt,BPE18310düzID/73240u32bayt eşit LLM işi değildir. Genel BPE üstünlüğü veya yeni bağımsız doğruluk iddiası yok; kapalı TEST kullanılmadı.
Sonraki adım: Muhalif incelemesi ve kullanıcının bu turdaki açık optimizasyon isteği kapsamında yeni klasörde tek somut değişiklik.
'''
 note=f'''# P118 — Örneklemeli kural uygulama tanısı
Deney: {BASE}
Engineering PASS; ölçüm yükü kabulü={overhead_ok}; sağlam yerel lider={summary['robust_local_leading_stage']}; çoğunluk={majority}.
Tam eşitlik kontrolleri geçti. Yalnız tanı; üretim hızlandırması sayılmaz.
Kullanıcının en son talimatı maliyeti bulup kalite kaybı olmadan optimize etmektir. Tanıyı inceleyip kanıta dayalı tek değişikliği yeni klasörde bu turda gerçekleştir. Otomatik döngü kapalı; her deney manual permit ve controller wrapper ile.
'''
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P118.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P118.md')]=sha(ROOT/'DEVAM-NOKTASI-P118.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P118',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='MANUAL',last_completed=BASE.name,current_phase='P118 sealed; review and choose authorized optimization',active_process=None,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P118 diagnosis consumed; latest user also authorizes evidence-backed optimization in this turn',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',overhead_gate_passed=overhead_ok,leading_stage=summary['robust_local_leading_stage'],receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
