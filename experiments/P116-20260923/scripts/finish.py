from common import *
from profiler_checks import check
import statistics as st,datetime,random,math
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1162026)
 boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000));ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,local_gain=ci[1]<1)
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 old=read(PREV/'release-receipt.json')
 for rel,h in old['files_sha256'].items():assert sha(PREV/rel)==h,rel
 for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
 checks={n:read(BASE/'results'/(n+'.json')) for n in ['behavior-validation','cache-validation','diagnostic-validation','reference-validation','bpe-validation','source-scope','rust-selftest','build','mask-oracle','first-query']}
 assert all(x['status']=='PASS' for x in checks.values())
 v=checks['behavior-validation'];assert v['counts']['exact_physical_id_documents']==2084 and v['counts']['exact_full_audits']==484
 assert v['audit_stream_sha256']==read(PREV/'results/behavior-validation.json')['audit_stream_sha256']
 timing={a:[read(BASE/'results'/f'timing-{a}-{i}.json') for i in (range(6) if a!='bpe' else [0,2,4])] for a in ['baseline','candidate','bpe']}
 equality=0
 for i in range(6):
  historical=read(PREV/'results'/f'timing-baseline-{i}.json')
  for a,b,h in zip(timing['baseline'][i]['runs'],timing['candidate'][i]['runs'],historical['runs']):
   assert a['before']['candidate_cache']==b['before']['candidate_cache']==h['before']['candidate_cache']
   assert a['after']['candidate_cache']==b['after']['candidate_cache']==h['after']['candidate_cache']
   assert a['filter_info']==b['filter_info'];assert a['output_sha256']==b['output_sha256'];equality+=1
 diag={a:read(BASE/'results'/f'diagnostic-{a}-0.json') for a in ['baseline','candidate']}
 hd=read(PREV/'results/timing-profile-0.json')
 for a,b,h in zip(diag['baseline']['runs'],diag['candidate']['runs'],hd['runs']):
  for r in [a,b]:check(r['profile'],r['before'],r['after'])
  assert a['profile']['counters']==b['profile']['counters']==h['profile']['counters']
  assert a['before']['candidate_cache']==b['before']['candidate_cache']==h['before']['candidate_cache']
  assert a['after']['candidate_cache']==b['after']['candidate_cache']==h['after']['candidate_cache']
  assert a['filter_info']==b['filter_info']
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
 local=ratios['first']['local_gain'] and ratios['warm']['local_gain']
 summary=dict(stage='P116',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cache_limit_bytes=4194304,entry_limit=1024,timing=perf,paired_candidate_over_baseline=ratios,local_first_and_warm_gain=local,paired_final_native_memory_delta=memory_delta,plan=plan,executable_bytes={a:x['bytes'] for a,x in checks['build']['binaries'].items()},diagnostic_scopes_descriptive_only=scopes,behavior_validation=v['counts'],mask_oracle=checks['mask-oracle'],raw_output_stats_cases=checks['diagnostic-validation']['raw_cases'],timing_cache_equalities=equality,diagnostic_work_cache_equalities=4,source_scope=checks['source-scope'],public_default_changed=False,research_baseline_unchanged='P107-20260923',memory_candidate_unchanged='P111-20260923',bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Muhalif review and user report; await direction. No automatic P117.')
 table='\n'.join(f"| {a} | {r['first_seconds']:.5f} | {r['warm_seconds']:.5f} | {r['ready_init_first_seconds']:.5f} | {r['final_native_memory']['rss_mib']:.3f} | {r['final_native_memory']['private_commit_mib']:.3f} |" for a,r in perf.items())
 verdict='İlk ve sıcak süre için ön kayıtlı yerel kazanç koşulları birlikte geçti.' if local else 'İlk ve sıcak süre için birlikte yerel kazanç koşulu sağlanmadı; kısmi veya belirsiz sonucu genel kazanç saymayın.'
 report=f"""# P116 — Değişmeyen ek ön filtresi planı

**Mühendislik PASS. {verdict}**
Bu deneyde ilk aramada yapılan maske işi değişti; sözcük cevapları için yeni önbellek eklenmedi. P115 kaynaklarında yalnız suffix_filter, yeni suffix_plan ve gözlem RPC'leri değişti. Kurallar, adaylar, sıra, bütçe, puanlar, fiziksel ID, f32, temsil ve 4 MiB/1024 giriş önbelleği korundu.

## Uygulama

Bütün ROW sırası korunuyor. Boş ek/TAM_IMP/COP_PRESENT satırları koşulsuz doğru; diğer satırlar (ek metni, VERB ve sonu a/e koşulu) ile gruplandı. Dört progressive varyantı bir kez hazırlanıyor. Her hedef için yerel grup değerleri hesaplanıp eski uzunluktaki maskeye açılıyor. contains anlamı korunuyor. OnceLock içinde hedef metin veya hedef cevabı tutulmuyor.
Plan ilk gerçek maske çağrısında kuruluyor; önceki init veya gözlem çağrıları onu hazırlamıyor.

## Aynı koşullardaki yerel ölçüm

Altı taze baseline/candidate çifti AB/BA; aynı 84 gelişim metni ilk+3 tekrar. Aynı compiler/flags, primary iki kolda profiler/oracle kapalı. Üç taze BPE süreci aynı Rust sürücüsünde. Hash, stats, plan inceleme, bellek okumaları süre dışında. OS cache boşaltılmadı; ilk panel kendi içinde tekrar sözcüklerden faydalanabilir. Tüm çiftler korundu.
Birincil karar: ilk ve sıcak süreç medyanında eşleştirilmiş aday/referans geometrik oranı; 50.000 bootstrap seed1162026; ilgili üst %95 sınırı <1 ise yalnız o ölçümde yerel kazanım. Açılış+init+ilk ayrıca raporlanır.

| Kol | İlk sn | Tekrar sn | Açılış+init+ilk sn | Son Rust WS MiB | Son private MiB |
|---|---:|---:|---:|---:|---:|
{table}

Eşleştirilmiş oranlar: {json.dumps(ratios,ensure_ascii=False)}

## Bellek ve ilk plan kurma maliyeti

Plan ayrıntıları: {json.dumps(plan,ensure_ascii=False)}.
Heap sayısı Vec/String kapasite hesabıdır; allocator metadata/padding dahil toplam süreç maliyeti iddiası değildir. Query başına grup bool dizisi ek iş; ROW çıktısı zaten vardı. Kurucunun geçici tahsisleri kalıcı hesapta değil, ilk çağrı süresine dahildir. Süreç peak ölçümünün kapsamındadır fakat ayrıca izole edilmedi; init aşamasındaki daha büyük önceki tepe bunları örtebilir.
Altı süreç çiftinde son native sayaç farklarının medyanı: {json.dumps(memory_delta,ensure_ascii=False)}.
Exe dosya boyutları: {json.dumps(summary['executable_bytes'])}. Exe farkı yalnız plan verisinin boyutu değildir.
Altı ek taze süreç çiftiyle tek evlerimizden çağrısı ilk planı içererek results/first-query.json içinde tutuldu; tek sözcük ölçümü genel hızlanma kanıtı değildir. Hazır/init/ilk/son/peak PID okumaları ham kayıtlarda; Python sürücü belleği native PID'ye dahil değil.

## Eşitlik

2.084 fiziksel ID/wire/UTF8/unfuse; 484 tam audit ve P115 audit özeti eşit. Oracle ayrı binary'de 2.084 encode akışının gerçek normalize edilmiş hedeflerindeki her maske bitini değişmemiş possible() ile karşılaştırdı: {checks['mask-oracle']['actual_encode_mask_calls']} çağrı, {checks['mask-oracle']['actual_encode_row_equalities']} satır eşitliği.
Ayrıca doğrudan ve Rust-normalize Unicode/NUL/birleşen/astral/ek/progressive testleri; aynı ekin farklı bayrakları, TAM_IMP/COP_PRESENT/None/boş ve prefix-implication testi geçti. {summary['raw_output_stats_cases']} ham çıktı/sınır durumu, cache kenarları ve profiler erken dönüş/ağaç testleri geçti.
24 primary geçişte cache durumu P115 ve iki güncel kol arasında eşit. Ayrı birer tanı sürecinde 4 geçişin bütün iş sayaçları/cache P115 ile eşit; süre ağaçları geçerli. Kapsam zamanları yalnız betimleyici, yeni bir alt-süre güven aralığı veya ölçüm yükü kabulü değildir: {json.dumps(scopes,ensure_ascii=False)}

## Sınırlar

84 metin yeniden kullanılan geliştirme verisidir. Bağımsız doğruluk/F1/LLM iddiası yok; kapalı TEST kullanılmadı. TT15940 konum/77913 wire bayt, BPE18310 ID/73240 u32 bayt; bunlar eşit düz LLM sözlüğü/embedding işi değildir. BPE genel üstünlüğü gösterilmedi.
P21 kararlı seçim, P107 araştırma temeli, P111 bellek adayı ve eski makbuzlar değişmedi. P116 yerel adaydır; varsayılan değiştirilmedi. Tek deney tamamlandı; Muhalif ve kullanıcı değerlendirmesinden sonra bekle. P117 otomatik başlatma.
"""
 note=f"""# P116 — Sabit ek ön filtresi planı
Deney: {BASE}
P115 üzerine yalnız sabit predicate planı ve gözlem RPC. 4 MiB/1024 cache, kural/aday/puan/ID/f32 korunuyor. 2084 çıktı,484audit,maske oracle,hamlimit/cache kontrolleri PASS.
Yerel ilk+sıcak kazanç koşulu={local}; ilk={ratios['first']}; sıcak={ratios['warm']}.
Bellek/başlangıç maliyetleri ve BPE aynı yerel sürücü ölçümleri summary.json/REPORT.md içinde. BPE genel üstünlüğü veya yeni doğruluk iddiası yok.
P21/P107/P111 konumları değişmedi. Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası bekle; P117 otomatik başlatma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P116.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P116.md')]=sha(ROOT/'DEVAM-NOKTASI-P116.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P116',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P116 sealed; review then await user',active_process=None,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P116 single experiment consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',local_first_and_warm_gain=local,ratios=ratios,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
