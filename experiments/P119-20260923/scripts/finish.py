from common import *
from profiler_checks import check
import statistics as st,datetime,random,math
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1192026)
 boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000));ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,local_gain=ci[1]<1)
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 old=read(PREV/'release-receipt.json')
 for rel,h in old['files_sha256'].items():assert sha(PREV/rel)==h,rel
 for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
 checks={n:read(BASE/'results'/(n+'.json')) for n in ['behavior-validation','cache-validation','diagnostic-validation','reference-validation','bpe-validation','source-scope','rust-selftest','build','mask-oracle','first-query','suffix-oracle-validation']}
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

 local=ratios['first']['local_gain'] and ratios['warm']['local_gain']
 for arm in ['baseline','candidate','bpe']:
  assert all(r['key_info']==[0]*7 for p in timing[arm] for r in p['runs'])
 for r in diag['baseline']['runs']:assert r['key_info']==[0]*7
 for r in diag['candidate']['runs']:
  x=r['key_info'];assert x[0]==x[1]+x[2] and x[5]==0 and x[1]>0 and x[4]>0
 assert checks['mask-oracle']['transition_key_oracle_passed']
 labels=['put_calls','new_keys','replacements','initializer_calls','initializer_fields','oracle_checks','direct_key_copy_bytes_avoided']
 warm_keys={k:st.median(r['key_info'][i] for r in diag['candidate']['runs'][1:]) for i,k in enumerate(labels)}
 assert all(r['key_info']==diag['candidate']['runs'][1]['key_info'] for r in diag['candidate']['runs'][1:])
 diagnosis=read(PREV/'summary.json');assert diagnosis['overhead_gate_passed'] and diagnosis['robust_local_leading_stage']=='TRANSITION'
 summary=dict(stage='P119',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cache_limit_bytes=4194304,entry_limit=1024,timing=perf,paired_candidate_over_baseline=ratios,local_first_and_warm_gain=local,paired_final_native_memory_delta=memory_delta,transition_key_warm_diagnostic=warm_keys,transition_key_oracle=checks['mask-oracle']['actual_encode_key_info'],suffix_oracle_cases=checks['suffix-oracle-validation']['cases'],executable_bytes={a:x['bytes'] for a,x in checks['build']['binaries'].items()},diagnostic_scopes_descriptive_only=scopes,behavior_validation=v['counts'],raw_output_stats_cases=checks['diagnostic-validation']['raw_cases'],timing_cache_equalities=equality,diagnostic_work_cache_equalities=4,source_scope=checks['source-scope'],public_default_changed=False,bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Muhalif review and report finite P118 diagnosis + P119 optimization; await user. No automatic P120.')
 table='\n'.join(f"| {a} | {r['first_seconds']:.5f} | {r['warm_seconds']:.5f} | {r['ready_init_first_seconds']:.5f} | {r['final_native_memory']['rss_mib']:.3f} | {r['final_native_memory']['private_commit_mib']:.3f} |" for a,r in perf.items())
 report=f'''# P119 — Durum geçişlerinde sabit alan adlarını paylaşma
**Mühendislik PASS. İlk ve sıcak süre için birlikte yerel kazanç koşulu: {local}.**
P118 tanısında en büyük ölçülen aşama TRANSITION idi; örneklem toplamı payı yaklaşık32%, tüm programın payı değil. Bu değişiklik o aşamadaki anahtar kopyalarını hedefler; aşamanın tamamını açıklamaz.
## Müdahale
Yalnız rule_transition içindeki alan yazımları ve fs başlangıçları yeni helpera gider. Alan adı &'static str olduğunda yeni kaydın anahtarı Cow::Borrowed; değer sahipli Val olarak aynen üretilir. Mevcut anahtar güncellenince Cow türü korunur, yalnız ilk eşleşmenin değeri değişir. Sıra, yinelenen anahtarlar, bütün değerler ve bayt serileştirmesi aynı. Başka bileşenlerin public ps/put işlevleri değişmedi. Ek interning tablosu veya cevap cache'i yok.
Derleyici bayrağı kapalı referans eski put/ps/fs ifadelerini kullanır. İki ana kolda lookup_index+suffix_plan+allowed_rules açık, rule_sample/profiler/audit/oracle kapalı. Tek ana fark transition_keys. Etki sonraki Out/State kopyaları ve yıkımlara da yayılabilir; yalnız TRANSITION alt-süresine kazanç atfedilmedi.
## Altı eşleştirilmiş süreç
84yeniden kullanılan gelişim metni,ilk+3sıcakgeçiş;6taze AB/BA çift,3taze BPE. Cache4MiB/1024; aynıRPC. OS cache temizlenmedi, hiçbir çift atılmadı. Hash/stats/PIDbellek zamanın dışında.
| Kol | İlk sn | Tekrar sn | Açılış+init+ilk sn | Son WS MiB | Son private MiB |
|---|---:|---:|---:|---:|---:|
{table}

Geometrik aday/referans oranları: {json.dumps(ratios,ensure_ascii=False)}.
50.000 eşleştirilmiş bootstrap seed1192026. İlk ve sıcak için üst95<1 birlikte gerekli; koşul geçmezse belirsiz veya kısmi sonucu birleşik kazanç sayma. Eski P118 tanı zamanları hız referansı olarak kullanılmadı; yeniden araçsız baseline ölçüldü.
## Gerçek iş ve bellek
Ayrı tanı sürecinde sıcak geçiş başına: {json.dumps(warm_keys,ensure_ascii=False)}.
new_keys+initializer_fields eski yolda her biri bir yeni anahtar String'i üretirdi; bu sayılar doğrudan kaldırılan kopya noktalarıdır. Sonraki clone tasarrufu sayılmadı. direct_key_copy_bytes_avoided bu noktaların mantıksal UTF8bayt toplamıdır; tepe veya kalıcıRAM tasarrufu değildir, allocator metaverisi içermez.
Eşleştirilmiş son native sayaç farkı medyanı: {json.dumps(memory_delta,ensure_ascii=False)}. Python dış sürücü; yalnızRustPIDölçüldü. Exe: {json.dumps(summary['executable_bytes'])}.
## Kalite ve sözleşme
2084ID/wire/UTF8/unfuse,484tam audit,396raw/bütçe,cachekenarları,mask/listoracle ve {checks['suffix-oracle-validation']['cases']} suffixoracle vakası geçti.24ana cache/filter eşitliği ve4tanı geçişinde eski çalışma sayaçları birebir.
Ayrı gerçek2084metin oracle'ı her değiştirilmiş alan yazımı/başlangıcını eski owned-key işleviyle karşılaştırdı: {json.dumps(checks['mask-oracle']['actual_encode_key_info'])}. Bunlar performans verisi değildir.
Birim testleri eksik/mevcutOwned/mevcutBorrowed/duplicatefirst, bütünValtürleri,Unicode,aynıCtxbaytları,Eq/Hash ve kopya bağımsızlığını kapsar.
Aday,kurallar,sıra,bütçe,skor,ID,f32 ve temsil aynı; kalite korunumu bu eşitlik ve kaynak kapsamına dayanır. Yeni bağımsız F1/morfoloji başarısı iddiası yok. Kapalı TEST açılmadı.
TT15940konum/77913wirebayt,BPE18310düzID/73240u32bayt eşitLLMişi değildir. BPEgenel üstünlüğü doğrulanmadı. P21kararlıvarsayılanı değiştirilmedi. Bu sonucun Muhalif incelemesi ardından kullanıcıya rapor ver; otomatikP120yok.
'''
 note=f'''# P119 — Durum geçişindeki sabit alan adları
Deney: {BASE}
P118tanı gatePASS;TRANSITION yerellider. P119yalnız yeni transitionfeature anahtarlarını Borrowed tutar, mevcut anahtarın biçimi/değer/sıra aynı.
Tüm kalite/sözleşme/oraclekontrolleri PASS. Araçsız ilk+sıcak yerelkazanç={local}.
İlk: {ratios['first']}; sıcak: {ratios['warm']}.
Kopya noktaları: {warm_keys}. Native bellek ayrıca ölçüldü; mantıksal bayt toplamını RAM tasarrufu sayma.
Kullanıcının maliyeti bulup kaliteyi koruyarak azaltma isteği kapsamında P118+P119 tamamlandı. Muhalif incelemesi ve rapor; otomatikP120başlatma.
'''
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P119.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P119.md')]=sha(ROOT/'DEVAM-NOKTASI-P119.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P119',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P119 sealed; review then report P118/P119',active_process=None,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='Finite P118 diagnosis and P119 optimization completed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',local_first_and_warm_gain=local,ratios=ratios,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
