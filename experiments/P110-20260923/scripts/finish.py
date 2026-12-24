from common import *
import statistics as st,datetime
MIB=2**20
PROTOCOL=read(BASE/'effective-protocol.json')
CHECKPOINTS=PROTOCOL['checkpoints']

def mean_counter(s,key):
 a=s['before'][key];b=s['after'][key]
 return (a+b)/2 if a is not None and b is not None else None

def fields(s):
 return dict(working_set=mean_counter(s,'working_set'),private_commit=mean_counter(s,'private_commit'),private_working_set=mean_counter(s,'private_working_set'),scanned_resident=s['resident_virtual_bytes'],shared0_resident=s['private_resident_bytes'],private_region_resident=s['by_type'].get('private_region',{}).get('resident_bytes',0),mapped_region_resident=s['by_type'].get('mapped_region',{}).get('resident_bytes',0),image_region_resident=s['by_type'].get('image_region',{}).get('resident_bytes',0),mapped_model_resident=s['mapped_model_resident_virtual_bytes'],unresolved_mapped_resident=s['unresolved_mapped_resident_bytes'])

def raw_check(s):
 import collections
 with gzip.open(s['raw_path'],'rt',encoding='utf8') as f:r=json.load(f)
 assert r['label']==s['label'] and r['page_size']==s['page_size']
 total=private=model=unknown=0;pages=r['page_size']
 by_type=collections.defaultdict(collections.Counter);views=collections.defaultdict(collections.Counter);files=collections.defaultdict(collections.Counter)
 for region in r['regions']:
  flags=region['page_flags'];assert len(flags)*pages==region['bytes']
  resident=sum(bool(x&1) for x in flags)*pages
  p=sum(bool(x&1) and not bool(x&(1<<15)) for x in flags)*pages
  c=collections.Counter(committed_virtual_bytes=region['bytes'])
  for k,v in [('resident_bytes',resident),('private_resident_bytes',p),('shareable_resident_bytes',resident-p),('nonresident_or_invalid_bytes',region['bytes']-resident)]:
   if v:c[k]=v
  assert dict(c)==region['counts']
  kind=region['type'];by_type[kind].update(c);views[(kind,hex(region['allocation_base']))].update(c)
  path=region['file']['path'] if region['file'] else None
  if path:files[path].update(c)
  if kind=='mapped_region':
   if path and path.lower().startswith(str(DATA).lower()+'\\'):model+=resident
   if not path:unknown+=resident
  total+=resident;private+=p
 assert total==s['resident_virtual_bytes'] and private==s['private_resident_bytes']
 assert {k:dict(v) for k,v in by_type.items()}==s['by_type']
 assert {k:dict(v) for k,v in views.items()}=={(v['type'],v['allocation_base']):v['counts'] for v in s['views']}
 assert {k:dict(v) for k,v in files.items()}=={f['path']:f['counts'] for f in s['files']}
 assert model==s['mapped_model_resident_virtual_bytes'] and unknown==s['unresolved_mapped_resident_bytes']
 return True

def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 old=read(PREV/'release-receipt.json')
 for rel,h in old['files_sha256'].items():assert sha(PREV/rel)==h,rel
 for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
 inputs=read(BASE/'results/input-validation.json')
 fixture=read(BASE/'results/observer-selftest.json')
 roundtrip=read(BASE/'results/roundtrip-validation.json')
 assert inputs['status']==fixture['status']==roundtrip['status']=='PASS'
 assert roundtrip['documents']==84 and roundtrip['wire_sha256']==PROTOCOL['expected_wire_sha256']
 runs=[read(BASE/'results'/f'run-{i}.json') for i in range(3)]
 assert len({r['pid'] for r in runs})==3
 raw_checks=int(raw_check(fixture['snapshot']))
 for r in runs:
  assert r['status']=='PASS' and [s['label'] for s in r['snapshots']]==CHECKPOINTS
  assert [p['label'] for p in r['passes']]==['first84','repeat84','replay84']
  for p in r['passes']:
   assert p['wire_sha256']==PROTOCOL['expected_wire_sha256'] and p['wire_bytes']==77913 and p['positions']==15940
   assert p['cache_after']['payload_bytes']<=4194304
  for s in r['snapshots']:
   assert s['pid']==r['pid']
   assert all(s[k]['private_commit']==s[k]['pagefile_usage'] for k in ['before','after'])
   raw_checks+=int(raw_check(s))
  assert r['clear']['after']['entries']==r['clear']['after']['payload_bytes']==0
 assert raw_checks==19
 reliability_by_checkpoint={label:[r['snapshots'][i]['quality']['reliable'] for r in runs] for i,label in enumerate(CHECKPOINTS)}
 medians={}
 for i,label in enumerate(CHECKPOINTS):
  data=[fields(r['snapshots'][i]) for r in runs]
  medians[label]={k:st.median(d[k] for d in data) if all(d[k] is not None for d in data) else None for k in data[0]}
 transitions=[]
 for r in runs:
  a,b=r['snapshots'][1:3];fa,fb=fields(a),fields(b)
  delta={k:fb[k]-fa[k] if fb[k] is not None and fa[k] is not None else None for k in fa}
  budget=a['quality']['tolerance_bytes']+b['quality']['tolerance_bytes']
  valid=a['quality']['reliable'] and b['quality']['reliable'] and delta['working_set']>=4*MIB
  threshold=0.5*(delta['working_set']+budget)
  support=bool(valid and delta['mapped_model_resident']-budget>threshold)
  contrary=bool(valid and delta['private_region_resident']-budget>threshold)
  cancellation_ambiguity=support and contrary
  if cancellation_ambiguity:support=contrary=False
  transitions.append(dict(run=r['run'],delta_bytes=delta,error_budget_bytes=budget,eligible=bool(valid),cancellation_ambiguity=cancellation_ambiguity,mapped_model_fraction=delta['mapped_model_resident']/delta['working_set'] if delta['working_set'] else None,support=support,contrary=contrary))
 decision='supported' if all(t['support'] for t in transitions) else 'contrary' if all(t['contrary'] for t in transitions) else 'inconclusive'
 paths=sorted({f['path'] for r in runs for s in r['snapshots'] for f in s['files'] if f['path'].lower().startswith(str(DATA).lower()+'\\')})
 assert paths and all(r['snapshots'][2]['mapped_model_resident_virtual_bytes']>0 for r in runs),'Resolved P81 path classification must work'
 file_table=[]
 for path in paths:
  x=dict(path=path,checkpoints={})
  for i,label in enumerate(CHECKPOINTS):
   fs=[next((f for f in r['snapshots'][i]['files'] if f['path']==path),None) for r in runs]
   x['checkpoints'][label]=dict(resident_virtual_bytes=st.median(f['counts'].get('resident_bytes',0) if f else 0 for f in fs),view_counts=[f['view_count'] if f else 0 for f in fs])
  file_table.append(x)
 file_table.sort(key=lambda f:f['checkpoints']['repeat84']['resident_virtual_bytes'],reverse=True)
 clears=[]
 for r in runs:
  before=fields(r['snapshots'][3]);after=fields(r['snapshots'][4])
  clears.append(dict(run=r['run'],before_cache=r['clear']['before'],after_cache=r['clear']['after'],delta_bytes={k:after[k]-before[k] if before[k] is not None and after[k] is not None else None for k in before}))
 qualities=[s['quality'] for r in runs for s in r['snapshots']]
 validation=dict(input_receipt='PASS',observer_fixture='PASS',raw_reaggregation_snapshots=raw_checks,wire_equal_passes=9,roundtrip_documents=84,all_18_snapshots_reliable=all(q['reliable'] for q in qualities),ex2_all_available=all(s['before']['ex2_supported'] and s['after']['ex2_supported'] for r in runs for s in r['snapshots']),max_resident_residual_bytes=max(q['resident_accounting_residual_bytes'] for q in qualities),max_ws_drift_bytes=max(q['working_set_drift_bytes'] for q in qualities),max_private_ws_residual_bytes=max((q['private_working_set_residual_bytes'] for q in qualities if q['private_working_set_residual_bytes'] is not None),default=None))
 limitations=['Virtual resident ranges are not unique physical RAM; multiple views may share physical pages.','Region MEM_PRIVATE is not identical to Shared=0 private resident pages; both dimensions reported.','Observer is external; scans are sequential, not an atomic snapshot, and may perturb scheduling.','Working set under these host/cache conditions is not a cold machine benchmark; no OS cache flush or trimming.','No allocator live-object attribution or causal mapped-file elimination intervention.','Python drives the separate Rust process but is excluded from the Rust PID counters; this is not the total application footprint.','No BPE arm or accuracy task in this diagnostic; no speed, independent quality or BPE superiority claim.']
 now=datetime.datetime.now(datetime.timezone.utc).isoformat()
 summary=dict(stage='P110',status='COMPLETE',engineering='PASS',mode='diagnostic_only',recovery_of='P109-20260923',created_utc=now,hypothesis=PROTOCOL['hypothesis'],decision=decision,validation=validation,checkpoint_medians_bytes=medians,reliability_by_checkpoint=reliability_by_checkpoint,primary_transitions=transitions,model_files=file_table,cache_clear_transitions=clears,diagnostic_rpc_seconds={label:st.median(next(p['rpc_seconds'] for p in r['passes'] if p['label']==label) for r in runs) for label in ['first84','repeat84','replay84']},native_binary=str(PREV/'bin/fast.exe'),native_binary_sha256=sha(PREV/'bin/fast.exe'),limitations=limitations,public_default_changed=False,all_f32_arithmetic_unchanged=True,closed_test_used=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,continuation_mode='manual_single_experiment',next_action='Review diagnostic with Muhalif and user. Keep automatic continuation disabled; no P111 without user direction.')
 labels={'ready':'Hazır','init':'Model açıldı','first84':'İlk 84 metin','repeat84':'84 metin tekrar','clear_candidate_cache':'Aday cache temizlendi','replay84':'84 metin yeniden'}
 table='\n'.join('| '+labels[k]+(' *' if not all(reliability_by_checkpoint[k]) else '')+' | '+' | '.join(f'{v[x]/MIB:.3f}' if v[x] is not None else 'yok' for x in ['working_set','private_commit','private_working_set','private_region_resident','mapped_region_resident','image_region_resident','mapped_model_resident'])+' |' for k,v in medians.items())
 files='\n'.join(f"| {Path(f['path']).relative_to(DATA)} | {f['checkpoints']['init']['resident_virtual_bytes']/MIB:.3f} | {f['checkpoints']['repeat84']['resident_virtual_bytes']/MIB:.3f} | {f['checkpoints']['repeat84']['view_counts']} |" for f in file_table)
 verdict={'supported':'Önceden yazılan ana hipotez üç süreçte de desteklendi.','contrary':'Önceden yazılan ana hipoteze karşı özel bölge büyümesi üç süreçte de baskın çıktı.','inconclusive':'Önceden yazılan karar kuralı kesin ayrım üretemedi.'}[decision]
 report=f"""# P110 — Rust bellek kaynağı tanısı

P109 ölçer fikstüründe Windows venv launcher/yorumlayıcı PID farkı nedeniyle Rust ölçümü başlamadan başarısız oldu. P110 aynı yetkili tanı deneyinin yalnız bu kontrolü düzeltilmiş tekrarıdır. P109 dosyaları/başarısız olay korunur ve doğrulanır; başarısız koşudan bellek sonucu alınmadı.

{verdict}

P108 fast.exe aynı dosyadan çalıştırıldı; kaynak, binary, modeller, aday/puan/ID/f32 ve kararlı P21 değiştirilmedi. Python gözlemci ayrı süreçtir; aşağıdaki sayaçlar yalnız Rust PID'sine aittir.

## Üç taze süreçte altı ölçüm noktasının medyanı (MiB)

| Aşama | Working set | Private commit | Private working set | MEM_PRIVATE resident | MEM_MAPPED resident | MEM_IMAGE resident | P81 dosya resident |
|---|---:|---:|---:|---:|---:|---:|---:|
{table}

Yıldızlı aşama varsa en az bir snapshot güvenilirlik koşulunu geçmemiştir; medyanı yorum için kesin kabul etmeyin. Süreç bazındaki güvenilirlik summary.json içinde kayıtlıdır.

Working set resident sanal sayfaları sayar. Private commit aynı ölçü değildir; birbirinden çıkarılarak dosya belleği hesaplanmadı. P81 sütunu mapped toplamının alt kümesidir; private working set de ayrı Shared=0 boyutudur. Medyan sütunları ayrı hesaplandı; toplamları tam tutmak zorunda değildir.

## Ön kayıtlı karar

Init→first84 için her süreçte ΔWS en az4MiB, iki snapshot güvenilir olmalı. Hata payı iki snapshot tolerans toplamıdır. Model-mapped delta eksi hata payı, (ΔWS+hata payı)/2 değerini üç süreçte de geçerse destek. MEM_PRIVATE delta aynı koşulu üçünde de geçerse karşı sonuç. İki ölçüt aynı anda geçerse (başka bölgelerdeki küçülmenin net artışı maskelemesi) dahil diğer durumlar belirsiz.

{json.dumps(transitions,ensure_ascii=False,indent=2)}

## Dosya düzeyi (resident sanal sayfalar)

| P81 dosyası | Init MiB | Tekrar84 MiB | View sayısı (üç süreç) |
|---|---:|---:|---|
{files}

Bir dosyanın birden fazla sanal görünümü aynı fiziksel sayfaları paylaşabilir. Bu tablo tekil fiziksel RAM veya PSS toplamı değildir; iki view iki fiziksel kopya sayılmaz.

## Doğrulama ve kapsam

{json.dumps(validation,ensure_ascii=False,indent=2)}

Sentetik fixture: dokunulmuş özel tahsis; aynı dosyanın iki dokunulmuş read-only view'ı; dokunulmamış büyük mapping. Gerçek motor belleğini okumadan VirtualQueryEx/QueryWorkingSetEx kullanıldı; Valid/Shared maskeleri ve EX2 desteklendiğinde private working set tutarlılığı sınandı. 19 ham sayfa kaydı tekrar toplandı. 9 panel geçişinde eski wire hash'i korundu; ayrı süreçte84 metin geri çözüldü. Ölçüm süreçlerinde decode yapılmadı.

Aday cache temizliğinin süreç bazında sonuçları summary.json içindedir. Cache temizleme, allocator veya OS working set boşaltma talimatı değildir. Nesne canlılığı/heap analizi yapılmadı. Dış gözlemci taramaları atomik değildir; önce/sonra toleransları bu nedenle kayıtlıdır.

Bu deneyde BPE kolu veya sınıflandırıcı çalıştırılmadı; bellek azaltma uygulanmadı ve hız/kalite kazancı iddia edilmez. Python'un tüm uygulama üzerindeki maliyeti bu Rust PID ölçümüne dahil değildir. Kapalı TEST açılmadı. Sonraki deneyi otomatik başlatma.
"""
 note=f"""# P110 — Rust bellek kaynağı tanısı

P109 ölçer fikstüründe Windows venv launcher/yorumlayıcı PID farkı nedeniyle Rust ölçümü başlamadan başarısız oldu. P110 aynı yetkili tanı deneyinin yalnız bu kontrolü düzeltilmiş tekrarıdır. P109 dosyaları/başarısız olay korunur ve doğrulanır; başarısız koşudan bellek sonucu alınmadı.
Deney: {BASE}
P108 binary değişmeden üç taze süreç × altı snapshot. Karar: {decision}.
Ölçüm/ham sayfa/fixture/9 wire hash/84 ayrı süreç roundtrip kayıtları REPORT.md ve summary.json içinde.
Bu bir optimizasyon veya BPE üstünlük deneyi değil. P107 araştırma temeli ve P108 aday durumu değişmedi; P21 kararlı.
Kullanıcı tek tek ilerleme istedi. P111 başlatma; Muhalif değerlendirmesi ve kullanıcıya sonuç sunumu sonrası yönlendirme bekle. enabled=false.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P110.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P110.md')]=sha(ROOT/'DEVAM-NOKTASI-P110.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P110',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False,diagnostic_only=True))
 sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P110 diagnostic sealed; review then await user',active_process=None,continuation_mode='manual_single_experiment',next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp)
 assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P110 single diagnostic authorization consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',decision=decision,receipt_sha256=sha(BASE/'release-receipt.json'),validation=validation)),flush=True)
if __name__=='__main__':run()
