from common import *
from profiler_checks import check
import statistics as st,datetime,random,math
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1172026)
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
 summary=dict(stage='P117',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cache_limit_bytes=4194304,entry_limit=1024,timing=perf,paired_candidate_over_baseline=ratios,local_first_and_warm_gain=local,paired_final_native_memory_delta=memory_delta,common_suffix_plan_unchanged=plan,allowed_rules_warm_diagnostic=allowed_warm,suffix_oracle_cases=checks['suffix-oracle-validation']['cases'],executable_bytes={a:x['bytes'] for a,x in checks['build']['binaries'].items()},diagnostic_scopes_descriptive_only=scopes,behavior_validation=v['counts'],mask_oracle=checks['mask-oracle'],raw_output_stats_cases=checks['diagnostic-validation']['raw_cases'],timing_cache_equalities=equality,diagnostic_work_cache_equalities=4,source_scope=checks['source-scope'],public_default_changed=False,research_baseline_unchanged='P107-20260923',memory_candidate_unchanged='P111-20260923',bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Muhalif review and user report; await direction. No automatic P118.')
 table='\n'.join(f"| {a} | {r['first_seconds']:.5f} | {r['warm_seconds']:.5f} | {r['ready_init_first_seconds']:.5f} | {r['final_native_memory']['rss_mib']:.3f} | {r['final_native_memory']['private_commit_mib']:.3f} |" for a,r in perf.items())
 verdict='İlk ve sıcak süre için ön kayıtlı yerel kazanç koşulları birlikte geçti.' if local else 'İlk ve sıcak süre için birlikte yerel kazanç koşulu sağlanmadı; kısmi veya belirsiz sonucu genel kazanç saymayın.'
 report=f"""# P117 — Hedef başına izinli kural listesi

**Mühendislik PASS. {verdict}**
P116'nın sabit ek planı iki kolda da açık. Ek müdahale yalnız her arama/hedef içinde izinli kural listeleridir; hedefler arasında cevap veya liste saklanmıyor. 4 MiB/1024 kayıt cache, kurallar, adaylar, bütçe, sıralama, skor/ID/f32 ve temsil korundu.

## Uygulama

Her arama 26 sınıf ve bilinmeyen sınıf için boş slotlarla başlıyor. Liste yalnız sınıfa gerçekten ilk erişildiğinde, değişmeyen surface::classes ve PROPN/quote/NoQuote kontrolünden sonra hazırlanıyor. Üyelik ve sıra donmuş by_class ve ROW.mids üzerinden; tekrarlar korunuyor. Aynı aramadaki sonraki sınıf ziyaretleri listeyi tekrar kullanıyor. Reddedilmiş mid sayısı her gerçek sınıf ziyaretinde eski skipped sayacına ekleniyor.
suffix_oracle derlemesi eski iç içe yürüyüşü ve reddedilen apply kontrollerini aynı sırada kullanıyor. Bu, yeni yolun testi diye sayılmadı: yeni yol ayrıca liste eşitliği oracle'ı ve tam çıktı/sayaç karşılaştırmasıyla doğrulandı.
Sınıf listeleri arama sonunda düşüyor. İlk sınıf kurma, listeye erişme ve bırakma maliyeti ana zamanların içinde.

## Aynı koşullardaki ölçüm

Altı taze AB/BA çift; aynı 84 gelişim metni ilk+3 tekrar; primary baseline ve candidate'da profiler/oracle/audit kapalı. BPE üç taze süreç aynı Rust sürücüsünde. Hash/stats/plan bilgisi/PID bellek zaman aralığı dışında. OS cache boşaltılmadı. Bütün çiftler korundu.
İlk ve sıcak süreç-medyan oranları ayrı; geometrik aday/referans oranı, 50.000 eşleştirilmiş bootstrap seed1172026. İlgili üst %95 sınırı <1 ise yerel kazanım. İki birincil koşul birlikte geçmeden birleşik kazanım sayılmaz.

| Kol | İlk sn | Tekrar sn | Açılış+init+ilk sn | Son Rust WS MiB | Son private MiB |
|---|---:|---:|---:|---:|---:|
{table}

Oranlar: {json.dumps(ratios,ensure_ascii=False)}

## Geçici listelerin işi ve belleği

Ayrı aday tanı sürecinin üç sıcak geçiş medyanları: {json.dumps(allowed_warm,ensure_ascii=False)}.
classes_built: ilk kullanımda gerçekten kurulan listeler; class_uses: önceden kontrol edilmiş gerçek sınıf ziyaretleri. logical_skipped_mids eski mantıksal sayaçtır; bu kadar mid yeni yolda tek tek dolaşılmadı. allowed_pair_visits gerçek apply denemelerine eşit olmalı.
peak_retained_list_capacity_bytes tek aramada tutulan Vec kapasitelerinin en yüksek toplamıdır; allocator ek yükü ve realloc anındaki geçici çift tahsis dahil toplam RAM değildir. Primary stack hesaplaması audit-only alanı dışlar. build_ns liste kurma ve bu aradaki tanı muhasebesini içerir; saf kurucu zamanı değildir. Erişim/son bırakma ayrıca izole edilmedi. Tanı sayaçları ana binary'de yoktur.
İki kolda değişmeden tutulan P116 ek planı: {json.dumps(plan,ensure_ascii=False)}.
Eşleştirilmiş son native sayaç farkları medyanı: {json.dumps(memory_delta,ensure_ascii=False)}.
Exe boyutları: {json.dumps(summary['executable_bytes'])}.
Native tepe sayaçları kurulumun küçük tahsislerini ayrı ayrı ayırmaz; önceki büyük init tepesi bunları örtebilir. Python sürücüsü native PID ölçümüne dahil değil. Tek sözcük ilk çağrı ölçümü results/first-query.json içinde ayrı; panelin önbelleksiz olduğu anlamına gelmez.

## Eşitlik

2.084 metin ID/wire/UTF8/unfuse;484tam audit ve P116 audit özeti eşit.396ham arama/bütçe ve cache kenarları geçti.
Yeni yolun gerçek hedeflerinde, kurulan her sınıfın izinli çift dizisi ve skipped adedi bağımsız eski iç içe döngüyle eşleşti. Gerçek2084encode allowed-info: {json.dumps(checks['mask-oracle']['actual_encode_allowed_info'])}.
Eski maskenin bağımsız possible oracle'ı da korundu; {checks['mask-oracle']['actual_encode_row_equalities']} gerçek metin satır karşılaştırması. Sentetik maskeler/alltrue/allfalse/bilinmeyen sınıf/tekrar erişim/yeni arama/boş ve yinelenen mids testleri geçti.
Eski suffix_oracle yolu {checks['suffix-oracle-validation']['cases']} ham arama/limit vakasında çalıştırıldı; elenen adımların eski kontrol sayısı doğrulandı.
24primary cache/filter karşılaştırması; ayrı tanı çiftinin4geçişinde tüm çalışma sayaçları P116 ile aynı. Sekiz profil ağacı tutarlı.

## Tanı süreleri

{json.dumps(scopes,ensure_ascii=False)}
Bunlar yalnız birer ayrı tanı sürecinin betimleyici medyanlarıdır. Yeni bir alt-kapsam güven aralığı veya profil yükü kabulü yapılmadı. Ana hız sonucu araçsız altı çift karşılaştırmasıdır. Kural döngüsü süresi saf apply değildir; liste hazırlama/erişim de bu kapsamda bulunur.

## Sınırlar

Kapalı TEST kullanılmadı; yeni bağımsız morfoloji/F1/LLM başarısı veya genel BPE üstünlüğü yok. TT15940konum/77913wirebayt, BPE18310düzID/73240u32bayt; eşit LLM sözlüğü/embedding işi değiller. P21/P107/P111 konumları ve eski makbuzlar korundu; varsayılan değiştirilmedi.
P117 tek deney olarak tamamlandı. Muhalif ve kullanıcı değerlendirmesi; P118 otomatik başlatma.
"""
 note=f"""# P117 — Arama içinde izinli kural listesi
Deney: {BASE}
P116 suffix_plan iki kolda aynı; yalnız per-search lazyclass izinli(rid,mid) listesi değişti. Cache4MiB/1024; kural/aday/sıra/bütçe/skor/ID/f32 korunuyor.
2084çıktı/484audit/396raw/cache/listoracle/suffixoracle PASS.
Yerel ilk+sıcak koşulu={local}; ilk={ratios['first']}; sıcak={ratios['warm']}.
Geçici liste iş/bellek ve nativePID sonuçları summary.json/REPORT.md içinde. Yeni bağımsız doğruluk veya BPEgenel üstünlüğü yok.
Muhalif incelemesi ve kullanıcı değerlendirmesini bekle; otomatikP118başlatma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P117.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P117.md')]=sha(ROOT/'DEVAM-NOKTASI-P117.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P117',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P117 sealed; review then await user',active_process=None,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P117 single experiment consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',local_first_and_warm_gain=local,ratios=ratios,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
