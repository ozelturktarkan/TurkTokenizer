from common import *
from raw_verify import raw_check
import statistics as st,datetime,random,math
MIB=2**20;ARMS=['baseline','fast','bpe']
def mean(s,key):return (s['before'][key]+s['after'][key])/2 if s['before'][key] is not None and s['after'][key] is not None else None
def quality(s):return s['quality']['reliable']
def values(s):
 return dict(working_set=mean(s,'working_set'),private_commit=mean(s,'private_commit'),private_working_set=mean(s,'private_working_set'),peak_working_set=max(s['before']['peak_working_set'],s['after']['peak_working_set']),lookup=s['original_lookup_resident_bytes'],index=s['new_index_resident_bytes'],lookup_plus_index=s['lookup_plus_index_resident_bytes'],p81_model=s['mapped_model_resident_virtual_bytes'],all_mapped=s['by_type'].get('mapped_region',{}).get('resident_bytes',0),unresolved_mapped=s['unresolved_mapped_resident_bytes'])
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1112026);boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000))
 ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,classification='improved' if ci[1]<1 else 'regressed' if ci[0]>1 else 'unresolved')
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 for old in [PREV,BASE.parent/'P110-20260923']:
  receipt=read(old/'release-receipt.json')
  for rel,h in receipt['files_sha256'].items():assert sha(old/rel)==h,(old,rel)
  for path,h in receipt['external_files_sha256'].items():assert sha(path)==h,path
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json')
 lookup=read(BASE/'results/lookup-validation.json');bpe=read(BASE/'results/bpe-validation.json');reference=read(BASE/'results/reference-validation.json');fixture=read(BASE/'results/observer-selftest.json')
 assert all(x['status']=='PASS' for x in [checks,cache,lookup,bpe,reference,fixture])
 assert checks['counts']['exact_physical_id_documents']==2084 and checks['counts']['exact_full_audits']==484
 assert checks['audit_stream_sha256']==read(PREV/'results/behavior-validation.json')['audit_stream_sha256']
 timings={arm:[read(BASE/'results'/f'timing-{arm}-{i}.json') for i in range(6)] for arm in ARMS}
 expected={'baseline':reference['wire_sha256'],'fast':reference['wire_sha256'],'bpe':bpe['ids_sha256']}
 cache_equal=0
 for i in range(6):
  for a,b in zip(timings['baseline'][i]['runs'],timings['fast'][i]['runs']):
   assert a['after']['candidate_cache']==b['after']['candidate_cache'];cache_equal+=1
 for arm,rr in timings.items():
  assert [(r['arm'],r['run']) for r in rr]==[(arm,i) for i in range(6)]
  for r in rr:
   assert len(r['runs'])==4 and all(p['output_sha256']==expected[arm] for p in r['runs'])
 timing_summary={arm:dict(processes=6,first_seconds=st.median(r['runs'][0]['rpc_seconds'] for r in rr),warm_seconds=st.median(st.median(p['rpc_seconds'] for p in r['runs'][1:]) for r in rr),init_seconds=st.median(r['init_seconds'] for r in rr),spawn_ready_seconds=st.median(r['spawn_ready_seconds'] for r in rr),first_with_ready_init_seconds=st.median(r['first_with_ready_init_seconds'] for r in rr),positions=rr[0]['runs'][0]['positions'],serialized_bytes=rr[0]['runs'][0]['serialized_bytes']) for arm,rr in timings.items()}
 time_ratios=[st.median(p['rpc_seconds'] for p in timings['fast'][i]['runs'][1:])/st.median(p['rpc_seconds'] for p in timings['baseline'][i]['runs'][1:]) for i in range(6)]
 first_ratios=[timings['fast'][i]['first_with_ready_init_seconds']/timings['baseline'][i]['first_with_ready_init_seconds'] for i in range(6)]
 speed=comparison(time_ratios);cold=comparison(first_ratios)
 memories={arm:[read(BASE/'results'/f'memory-{arm}-{i}.json') for i in range(3)] for arm in ARMS}
 raw_checks=int(raw_check(fixture['snapshot']));q=[];memory_summary={}
 for arm,rr in memories.items():
  memory_summary[arm]={}
  for r in rr:
   assert r['status']=='PASS' and [s['label'] for s in r['snapshots']]==['ready','init','first84','repeat84']
   assert all(p['output_sha256']==expected[arm] for p in r['runs'])
   for s in r['snapshots']:
    raw_checks+=int(raw_check(s));q.append(s['quality'])
    idx=sum(f['counts'].get('resident_bytes',0) for f in s['files'] if f['path'].lower()==str(BASE/'data/lookup-index.bin').lower())
    old=sum(f['counts'].get('resident_bytes',0) for f in s['files'] if f['path'].lower()==str(DATA/'codec/lookup.bin').lower())
    assert idx==s['new_index_resident_bytes'] and old==s['original_lookup_resident_bytes'] and idx+old==s['lookup_plus_index_resident_bytes']
    if arm!='fast':assert idx==0
  for j,label in enumerate(['ready','init','first84','repeat84']):
   vv=[values(r['snapshots'][j]) for r in rr]
   memory_summary[arm][label]={k:st.median(v[k] for v in vv) if all(v[k] is not None for v in vv) else None for k in vv[0]}
   memory_summary[arm][label]['all_reliable']=all(quality(r['snapshots'][j]) for r in rr)
 pairs=[]
 for i in range(3):
  a=memories['baseline'][i]['snapshots'][-1];b=memories['fast'][i]['snapshots'][-1];va,vb=values(a),values(b)
  delta={k:vb[k]-va[k] if vb[k] is not None and va[k] is not None else None for k in va}
  uncertainty=sum(s['quality']['resident_accounting_residual_bytes']+s['quality']['working_set_drift_bytes']+s['page_size'] for s in [a,b])
  supported=quality(a) and quality(b) and -delta['working_set']-uncertainty>=MIB and -delta['lookup_plus_index']-uncertainty>=MIB and delta['private_commit']<=MIB
  pairs.append(dict(run=i,delta_bytes_fast_minus_baseline=delta,reliable=quality(a) and quality(b),observed_accounting_allowance_bytes=uncertainty,support=supported))
 memory_supported=all(p['support'] for p in pairs)
 summary=dict(stage='P111',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),hypothesis=read(BASE/'effective-protocol.json')['hypothesis'],memory_supported=memory_supported,speed=speed,first_with_load=cold,timing=timing_summary,memory_medians_bytes=memory_summary,memory_pairs=pairs,index_build=read(BASE/'results/index-build.json'),lookup_validation=lookup,lookup_profile=read(BASE/'results/lookup-profile.json'),behavior_validation=checks['counts'],cache_validation=cache['counts'],timing_cache_comparisons_equal=cache_equal,raw_snapshot_checks=raw_checks,all_memory_snapshots_reliable=all(x['reliable'] for x in q),max_accounting_residual_bytes=max(x['resident_accounting_residual_bytes'] for x in q),local_warm_memory_benefit=memory_supported and speed['classification']=='improved',first_with_load_improvement_supported=cold['classification']=='improved',public_default_changed=False,research_baseline_unchanged='P107-20260923',base_for_this_ab='P108-20260923',bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Review P111 with Muhalif/user; no P112 or automatic continuation.')
 assert raw_checks==37 and cache_equal==24
 table='\n'.join(f"| {arm} | {r['init_seconds']:.4f} | {r['first_seconds']:.4f} | {r['warm_seconds']:.4f} | {r['first_with_ready_init_seconds']:.4f} |" for arm,r in timing_summary.items())
 memtable='\n'.join('| '+arm+' | '+' | '.join(f'{r["repeat84"][k]/MIB:.3f}' for k in ['working_set','private_commit','peak_working_set','lookup','index','lookup_plus_index'])+' |' for arm,r in memory_summary.items())
 verdict='Bellek kazancı üç eşleştirilmiş süreçte ön kayıtlı eşiği geçti.' if memory_supported else 'Bellek kazancı için ön kayıtlı üç eşleştirilmiş süreç koşulu sağlanmadı.'
 report=f"""# P111 — Exact lookup indeksi

{verdict}
Sıcak süre kararı: {speed['classification']}; ilk açılış+işleme kararı: {cold['classification']}. Yeni indeks disk boyutu {summary['index_build']['index_bytes']} bayt; bellek tablosuna dahil.

P108 üzerinde yalnız codec anahtar→ID araması değişti. Referans/aday aynı derleyici/optimizasyonla aynı kaynak üzerinden cfg ayrımıyla derlendi. P107 araştırma temeli, P108 aday durumu ve kararlı P21 otomatik değiştirilmedi.

32-bit fingerprint +32-bit özgün record offset,524288 yuva,8bayt/yuva. Hash kimlik değildir: NUL dahil bütün UTF8 anahtarı eski dosyadan birebir doğrulanır. Çakışma zinciri devam eder;offset0 boş,hash0 geçerli; arama sınırlıdır. İndeks Rust ile önceden üretildi. Aday üretim açılışı derlemeye sabitlenen indeksSHA'yı mevcut64KiB streaming doğrulayıcıyla kontrol eder; bu maliyet açılışa dahildir. Orijinal bütün model doğrulaması iki kolda aynıdır.

## 84 metin — süre medyanları (saniye)

| Kol | init | İlk geçiş | Süreç başına3tekrar medyanı | Hazır+init+ilk |
|---|---:|---:|---:|---:|
{table}

6 taze süreç/kol, üç kolun6permutasyonu. Hash kontrolleri süre dışında; aynı seri RPC sınırı. OS dosya önbelleği temizlenmedi. Sıcak fast/baseline süreç oranları: {speed['paired_ratios']}.
Geometrik ortalama oran: {speed['geometric_mean_ratio']:.6f}; eşleştirilmiş bootstrap95% {speed['bootstrap95']}.
Bu6süreçli yerel betimleyici aralık, bağımsız genel başarım kanıtı değildir. İlk+açılış sonucu unresolved ise korunmuş olduğu kanıtlanmış sayılmaz; sıcak+bellek kazancı alanı yalnız bu iki ölçüyü ifade eder. İlk+açılış oranları: {cold['paired_ratios']}; CI {cold['bootstrap95']}.

BPE kolu yerel Rust BPE uygulamasıdır; önceki Python/Hugging Face hız ölçümüyle aynı benchmark değildir. Aynı yerel Rust hostunda op=bpe ile çalışır; morfoloji motoru açılmaz, ortak kinds/surface-header başlangıcı dahil kalır. BPE flatID, TürkTokenizer fusedword/template wire döndürür; bunlar aynı düz LLMvokabül/embedding işi değildir. Sınıflandırıcı/LLM/F1 ölçümü yapılmadı. Çıktı pozisyonları TT15940/BPE18310; baytlar TT77913/BPE73240u32.

## Ayrı süreçlerde resident bellek (MiB, tekrar84 medyanı)

| Kol | NativeWS | Privatecommit | PeakWS | Eski lookup | Yeni indeks | İkisinin toplamı |
|---|---:|---:|---:|---:|---:|---:|
{memtable}

Yeni indeks P81 klasörü dışında diye toplamdan çıkarılmadı. Bu resident sanal sayfa hesabıdır; benzersiz fiziksel RAM/PSS değildir. Python dış sürücü/ölçer belleği RustPID değerine dahil değildir. Özel commit ve WS farklı sayaçlardır. Tarama ayrı bellek süreçlerinde yapıldı; hız ölçümüne dahil edilmedi. Medyanlar ayrı hesaplandı.
Eşleştirilmiş farklar (fast−baseline, bayt): {json.dumps(pairs,ensure_ascii=False)}

## Doğrulama

Lookup: {json.dumps(lookup,ensure_ascii=False)}
Davranış: {checks['counts']}. Audit akış özeti P108 ile aynı.
24hız cacheistatistik eşitliği;37ham snapshot yeniden toplama; bütün bellek snapshotları güvenilir: {summary['all_memory_snapshots_reliable']}.
Tanı probe sayaçları ayrı profile ikilisinde; hız/bellek için kullanılmadı: {json.dumps(summary['lookup_profile']['records'],ensure_ascii=False)}.
Eski makbuzlar ve dış veriler tekrar doğrulandı. Kapalı TEST açılmadı; bağımsız doğruluk veya BPE genel üstünlük iddiası yok.

Tek yetkili deney tamamlandı. Otomatik devam kapalı; P112 başlatma.
"""
 note=f"""# P111 — Lookup indeksi deneyi
Deney: {BASE}. P108 referansına tek codec lookup farkı; yeni4MiB indeks toplam belleğe dahil.
Bellek koşulu: {memory_supported}; sıcak süre: {speed['classification']} oran{speed['geometric_mean_ratio']:.6f}; ilk+açılış: {cold['classification']}.
Tümanahtar/çakışma/wire/ID/audit/cache eşitlikleri geçti; kapalı TEST kullanılmadı. Ayrıntılar summary.json/REPORT.md.
P21 kararlı, P107 araştırma temeli; otomatik varsayılan değişmedi. Kullanıcı tek tek istedi. Muhalif incelemesi ve sonuç değerlendirmesi sonrası yönlendirme bekle; P112 otomatik başlatma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P111.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P111.md')]=sha(ROOT/'DEVAM-NOKTASI-P111.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P111',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),diagnostic_receipt_sha256=sha(BASE.parent/'P110-20260923/release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat()
 sp=BASE.parent/'autonomous-state.json';state=read(sp);state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P111 sealed; review then await user',active_process=None,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P111 single experiment consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',memory_supported=memory_supported,speed=speed,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
