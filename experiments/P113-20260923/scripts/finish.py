from common import *
from profiler_checks import check
import statistics as st,datetime,random,math
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1122026)
 boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000))
 ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,within_five_percent=ci[1]<=1.05)
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 old=read(PREV/'release-receipt.json')
 for rel,h in old['files_sha256'].items():assert sha(PREV/rel)==h,rel
 for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
 checks={name:read(BASE/'results'/(name+'.json')) for name in ['behavior-validation','cache-validation','diagnostic-validation','reference-validation','bpe-validation','source-scope','profiler-selftest','build']}
 assert all(x['status']=='PASS' for x in checks.values())
 v=checks['behavior-validation'];assert v['counts']['exact_physical_id_documents']==2084 and v['counts']['exact_full_audits']==484
 assert v['audit_stream_sha256']==read(PREV/'results/behavior-validation.json')['audit_stream_sha256']
 timings={arm:[read(BASE/'results'/f'timing-{arm}-{i}.json') for i in (range(6) if arm!='bpe' else [0,2,4])] for arm in ['baseline','profile','bpe']}
 expected={'baseline':checks['reference-validation']['wire_sha256'],'profile':checks['reference-validation']['wire_sha256'],'bpe':checks['bpe-validation']['ids_sha256']}
 cache_equal=0
 for i in range(6):
  for a,b in zip(timings['baseline'][i]['runs'],timings['profile'][i]['runs']):
   assert a['after']['candidate_cache']==b['after']['candidate_cache'];check(b['profile'],b['before'],b['after']);cache_equal+=1
 for arm,rr in timings.items():
  for r in rr:
   assert r['arm']==arm and len(r['runs'])==4 and all(p['output_sha256']==expected[arm] for p in r['runs'])
 timing={arm:dict(processes=len(rr),first_seconds=st.median(r['runs'][0]['rpc_seconds'] for r in rr),warm_seconds=st.median(st.median(p['rpc_seconds'] for p in r['runs'][1:]) for r in rr),init_seconds=st.median(r['init_seconds'] for r in rr),positions=rr[0]['runs'][0]['positions'],serialized_bytes=rr[0]['runs'][0]['serialized_bytes'],native_rss_mib=st.median(r['final_memory']['rss_mib'] for r in rr),native_private_commit_mib=st.median(r['final_memory']['private_commit_mib'] for r in rr)) for arm,rr in timings.items()}
 overhead={}
 for name in ['first','warm']:
  vals={a:[r['runs'][0]['rpc_seconds'] if name=='first' else st.median(p['rpc_seconds'] for p in r['runs'][1:]) for r in timings[a]] for a in ['baseline','profile']}
  overhead[name]=comparison([b/a for a,b in zip(vals['baseline'],vals['profile'])])
 usable=all(x['within_five_percent'] for x in overhead.values())
 profiles=[]
 for r in timings['profile']:
  runs=r['runs'][1:];root=[p['profile']['self_total_ns'] for p in runs]
  scopes={}
  for j,x in enumerate(runs[0]['profile']['scopes']):
   label=x['label'];ss=[p['profile']['scopes'][j] for p in runs]
   assert all(t['label']==label for t in ss)
   scopes[label]=dict(inclusive_seconds=st.median(t['inclusive_ns']/1e9 for t in ss),self_seconds=st.median(t['self_ns']/1e9 for t in ss),inclusive_fraction=st.median(t['inclusive_ns']/n for t,n in zip(ss,root)),self_fraction=st.median(t['self_ns']/n for t,n in zip(ss,root)),calls=st.median(t['calls'] for t in ss))
  counters={k:st.median(p['profile']['counters'][k] for p in runs) for k in runs[0]['profile']['counters']}
  assert all(p['profile']['counters']==runs[0]['profile']['counters'] for p in runs)
  profiles.append(dict(run=r['run'],scopes=scopes,counters=counters,phase1_fraction_of_analysis=st.median(p['after']['phase_seconds'][1]/p['analysis_seconds'] for p in runs),state_bytes=runs[0]['profile']['state_bytes']))
 assert all(p['counters']==profiles[0]['counters'] for p in profiles)
 aggregate={label:{key:st.median(p['scopes'][label][key] for p in profiles) for key in profiles[0]['scopes'][label]} for label in profiles[0]['scopes']}
 majority=[label for label in aggregate if label!='ROOT' and usable and all(p['scopes'][label]['inclusive_fraction']>.5 for p in profiles)]
 summary=dict(stage='P113',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),diagnostic_only=True,timing=timing,overhead=overhead,timing_attribution_usable=usable,majority_scopes_local=majority,scopes_warm_process_medians=aggregate,profile_processes=profiles,counters_warm84=profiles[0]['counters'],behavior_validation=v['counts'],raw_output_stats_cases=checks['diagnostic-validation']['raw_cases'],timing_cache_comparisons_equal=cache_equal,public_default_changed=False,research_baseline_unchanged='P107-20260923',memory_candidate_unchanged='P111-20260923',bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Review P113 with Muhalif/user and await direction. No automatic P114.')
 table='\n'.join(f"| {a} | {r['first_seconds']:.4f} | {r['warm_seconds']:.4f} | {r['native_rss_mib']:.3f} |" for a,r in timing.items())
 scopes_table='\n'.join(f"| {label} | {r['inclusive_seconds']:.6f} | {100*r['inclusive_fraction']:.2f}% | {r['self_seconds']:.6f} | {100*r['self_fraction']:.2f}% | {r['calls']:.0f} |" for label,r in sorted(aggregate.items(),key=lambda kv:-kv[1]['self_seconds']))
 report=f"""# P113 — Aday alma aşamasının tanısı

Davranış/eşitlik kontrolleri PASS. Ölçüm yükü koşulu: {usable}. Bu deney optimizasyon değildir.
Süre atfı koşul başarısızsa geçici kabul edilir; sayaçlar ve eşitlik sonuçları geçerlidir.

## Ölçüm yükü

Altı taze süreç çifti, AB/BA dönüşümlü. Her süreçte84metin ilk+3sıcak geçiş; süreç başına sıcak medyan. Profiler reset/snapshot, sayaç doğrulama, çıktı hashleri zaman aralığının dışında. OS sayfa önbelleği temizlenmedi.
Her iki ilk/sıcak ölçümde profiler/referans oranı bootstrap95% üst sınırı <=1.05 koşulu ölçüm öncesi kaydedildi.
{json.dumps(overhead,ensure_ascii=False,indent=2)}

## 84 metin — süre ve Rust PID belleği

| Kol | İlk saniye | Sıcak saniye | Son working set MiB |
|---|---:|---:|---:|
{table}

Bellek anlık süreç sayacıdır; P110/P111 dosya/sayfa muhasebesi burada tekrarlanmadı. Profiler sabit thread-local durum boyutu {profiles[0]['state_bytes']}bayt; JSON snapshot üretiminin geçici bellek etkisi ayrıca ayrıştırılmadı. Python dış sürücü RustPID sayacında değildir.

## Phase1 — sıcak süreç medyanları

| Kapsam | Dahil saniye | Dahil pay | Kendi saniye | Kendi pay | Çağrı |
|---|---:|---:|---:|---:|---:|
{scopes_table}

Dahil süre bütün alt çağrıları içerir. Dahil yüzdeleri TOPLANMAZ. Her ham geçişte kendi süreleri toplamı kök süreye tam eşittir. Tablodaki medyanlar ayrı hesaplandığı için birebir toplamsal olmayabilir.
SEARCH_API arama+çıktı oluşturmayı içerir; saf morfoloji CPU süresi değildir. SEARCH_API kendi süresi normalleştirme/kurallar/graf dolaşımı/sıralama/ara bellek işi ve ölçüm defteri maliyetini kapsar; alt işlevlere ayrı atfedilemez. ANNOTATION_LOOKUP key-format dahil çağrı aralığıdır. Hiçbir süreye tahmini yük düzeltmesi uygulanmadı.
Ön kayıtlı yerel çoğunluk koşulunu sağlayan kapsayıcı düğümler: {majority}. Bunlar iç içedir, birbirinden bağımsız kazançlar değildir.

## İş sayaçları

{json.dumps(summary['counters_warm84'],ensure_ascii=False,indent=2)}

Phase1 istekleri=hazır önbellek hit+serializedJSONhit+gerçek provider miss.
cache_insertions/cache_evictions yalnız faz1 serialized admission bölümünü sayar; faz2 prepared admission evictionları bu sayaca dahil değildir.
Hazır önbellekte bulunmama doğrudan provider miss sayılmaz. Phase2 prepared_misses bu denkleme katılmaz. Arama/replay work sayaçları mevcut Stats alanlarından sadece birer kez alınır, hiçbir kural koşuluna yeni saat konulmadı.

## Eşitlik ve kapsam

2084doküman ID/wire/UTF8,484tam audit; audit hashP111ile eşit. {summary['raw_output_stats_cases']}ham arama/limit çıktısı ve tüm mevcut iş sayaçları eşit. Cache sınırları/oversize/LRU kontrolleri;24ölçüm geçişinde önbellek sayaçları referansla eşit.
Sabit yığın için deterministik iç içe/tekrarlı kapsam, erken None/Err, yanlış kapanış/negatif kendi süresi/aktif reset testleri geçti. 33geri alınabilir kaynak eki çıkarılınca P111kaynaklarına birebir dönüldü; kalan kaynaklar aynıdır.
Aynı kaynak cfg ile iki ikili: referansta tanı ifadeleri tamamen derleme dışı, iki kolda P111lookupindex ve aynı derleyici/bayraklar. Referans84wire özgünP111ile doğrulandı. Eski makbuzlar/veriler yeniden doğrulandı.
BPE kolu aynı yerel Rust hostunda morfoloji açılmadan3taze süreçte ölçüldü ve frozen tokenizersBPE ile ID/decode eşitliği kontrol edildi. TT15940pozisyon/77913bayt fusedword-template wire; BPE18310ID/73240u32bayt. Bu eşit LLMvokabül/embedding işi değildir. Sınıflandırıcı/F1 ölçümü yok; yeni bağımsız doğruluk, BPE genel üstünlük veya CPU zamanı iddiası yok.
Kapalı TEST kullanılmadı. P21/P107/P108/P111durumları değiştirilmedi. Tek yetkili P113 tamamlandı; Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası yönlendirme bekle. P114otomatik başlatma.
"""
 note=f"""# P113 — Aday alma aşamasının tanısı
Deney: {BASE}
Kapsam: P111 davranışını değiştirmeyen coarse Rust scope profiler; %89phase1 içini ölçmek.
Engineering PASS. Ölçüm yükü kabul koşulu={usable}; ilk oran/CI={overhead['first']}; sıcak={overhead['warm']}.
Yerel kapsayıcı çoğunluk düğümleri: {majority}. Ayrıntılar summary.json/REPORT.md; dahil ve kendi süreleri birbirine eklenmez.
2084ID/wire,484tam audit/cache/hamsearch eşit; kapalıTEST kullanılmadı. Optimizasyon veya BPEüstünlüğü gösterilmedi.
P21kararlı, P107araştırma temeli, P108aday, P111bellek adayı korunuyor. Tek tek çalışma: Muhalif incelemesi ve kullanıcı değerlendirmesi; P114otomatik başlatma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P113.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P113.md')]=sha(ROOT/'DEVAM-NOKTASI-P113.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P113',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat()
 sp=BASE.parent/'autonomous-state.json';state=read(sp);state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P113 sealed; review then await user',active_process=None,last_diagnostic=BASE.name,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P113 single experiment consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',timing_attribution_usable=usable,overhead=overhead,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
