from common import *
from profiler_checks import check
import statistics as st,datetime,random,math
DEEP=read(BASE/'effective-protocol.json')['scopes']
DIRECT=[k for k in DEEP if k!='SEARCH_CHILDREN_PUSH']
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1152026)
 boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000));ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,within_five_percent=ci[1]<=1.05)
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for path,h in pre['external_files_sha256'].items():assert sha(path)==h,path
 for previous in [PREV,BASE.parent/'P114-20260923']:
  old=read(previous/'release-receipt.json')
  for rel,h in old['files_sha256'].items():assert sha(previous/rel)==h,(previous,rel)
  for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
 checks={n:read(BASE/'results'/(n+'.json')) for n in ['behavior-validation','cache-validation','diagnostic-validation','reference-validation','bpe-validation','source-scope','profiler-selftest','build']}
 assert all(x['status']=='PASS' for x in checks.values())
 v=checks['behavior-validation'];assert v['counts']['exact_physical_id_documents']==2084 and v['counts']['exact_full_audits']==484
 assert v['audit_stream_sha256']==read(PREV/'results/behavior-validation.json')['audit_stream_sha256']
 active=checks['diagnostic-validation']['active_root_cases'];assert len(active)==32
 for r in active:check(r['profile'],raw_root=True)
 check(checks['diagnostic-validation']['active_limit_rejection'],raw_root=True)
 timing={a:[read(BASE/'results'/f'timing-{a}-{i}.json') for i in (range(6) if a!='bpe' else [0,2,4])] for a in ['baseline','profile','bpe']}
 expected={'baseline':checks['reference-validation']['wire_sha256'],'profile':checks['reference-validation']['wire_sha256'],'bpe':checks['bpe-validation']['ids_sha256']}
 comparisons=0;historical=0
 for i in range(6):
  old=read(PREV/'results'/f'timing-profile-{i}.json')
  for a,b,p113 in zip(timing['baseline'][i]['runs'],timing['profile'][i]['runs'],old['runs']):
   assert a['after']['candidate_cache']==b['after']['candidate_cache'];check(b['profile'],b['before'],b['after']);comparisons+=1
   assert b['before']['candidate_cache']==p113['before']['candidate_cache'] and b['after']['candidate_cache']==p113['after']['candidate_cache']
   assert b['profile']['counters']==p113['profile']['counters'];historical+=1
 for arm,rr in timing.items():
  for r in rr:assert r['arm']==arm and len(r['runs'])==4 and all(p['output_sha256']==expected[arm] for p in r['runs'])
 perf={a:dict(processes=len(rr),first_seconds=st.median(r['runs'][0]['rpc_seconds'] for r in rr),warm_seconds=st.median(st.median(p['rpc_seconds'] for p in r['runs'][1:]) for r in rr),init_seconds=st.median(r['init_seconds'] for r in rr),positions=rr[0]['runs'][0]['positions'],serialized_bytes=rr[0]['runs'][0]['serialized_bytes'],native_rss_mib=st.median(r['final_memory']['rss_mib'] for r in rr),native_private_commit_mib=st.median(r['final_memory']['private_commit_mib'] for r in rr)) for a,rr in timing.items()}
 overhead={}
 for name in ['first','warm']:
  vals={a:[r['runs'][0]['rpc_seconds'] if name=='first' else st.median(p['rpc_seconds'] for p in r['runs'][1:]) for r in timing[a]] for a in ['baseline','profile']}
  overhead[name]=comparison([b/a for a,b in zip(vals['baseline'],vals['profile'])])
 usable=all(x['within_five_percent'] for x in overhead.values());profiles=[]
 for r in timing['profile']:
  runs=r['runs'][1:];root=[p['profile']['self_total_ns'] for p in runs]
  search=[next(s['inclusive_ns'] for s in p['profile']['scopes'] if s['label']=='SEARCH_API') for p in runs]
  scopes={}
  for j,x in enumerate(runs[0]['profile']['scopes']):
   label=x['label'];ss=[p['profile']['scopes'][j] for p in runs];assert all(t['label']==label for t in ss)
   scopes[label]=dict(inclusive_seconds=st.median(t['inclusive_ns']/1e9 for t in ss),self_seconds=st.median(t['self_ns']/1e9 for t in ss),inclusive_fraction_phase1=st.median(t['inclusive_ns']/n for t,n in zip(ss,root)),self_fraction_phase1=st.median(t['self_ns']/n for t,n in zip(ss,root)),inclusive_fraction_search=st.median(t['inclusive_ns']/n for t,n in zip(ss,search)),self_fraction_search=st.median(t['self_ns']/n for t,n in zip(ss,search)),calls=st.median(t['calls'] for t in ss))
  counters={k:st.median(p['profile']['counters'][k] for p in runs) for k in runs[0]['profile']['counters']}
  profiles.append(dict(run=r['run'],scopes=scopes,counters=counters,state_bytes=runs[0]['profile']['state_bytes'],phase1_fraction_of_analysis=st.median(p['after']['phase_seconds'][1]/p['analysis_seconds'] for p in runs)))
 aggregate={label:{k:st.median(p['scopes'][label][k] for p in profiles) for k in profiles[0]['scopes'][label]} for label in profiles[0]['scopes']}
 majority=[label for label in DIRECT if usable and all(p['scopes'][label]['inclusive_fraction_search']>.5 for p in profiles)]
 summary=dict(stage='P115',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),diagnostic_only=True,cache_limit_bytes=4194304,entry_limit=1024,timing=perf,overhead=overhead,timing_attribution_usable=usable,robust_local_majority_direct_search_scopes=majority,scopes_warm_process_medians=aggregate,search_denominator_note='Only SEARCH_API-contained scopes are component shares; outer/shared scopes divided bySEARCH_API are normalized ratios, possibly>1.',profile_processes=profiles,counters_warm84=profiles[0]['counters'],behavior_validation=v['counts'],raw_output_stats_cases=checks['diagnostic-validation']['raw_cases'],active_root_cases=len(active),active_limit_rejection_passed=True,timing_cache_comparisons_equal=comparisons,historical_p113_work_cache_matches=historical,source_scope=checks['source-scope'],public_default_changed=False,research_baseline_unchanged='P107-20260923',memory_candidate_unchanged='P111-20260923',intrinsic_search_speedup_demonstrated=False,bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Review P115 with Muhalif/user; await direction. No automatic P116.')
 table='\n'.join(f"| {a} | {r['first_seconds']:.4f} | {r['warm_seconds']:.4f} | {r['native_rss_mib']:.3f} |" for a,r in perf.items())
 rows=['SEED_FETCH',*DEEP,'ANALYSIS_RECORD_BUILD','SEARCH_OUTPUT_JSON','SEARCH_API']
 scope_table='\n'.join(f"| {label} | {aggregate[label]['inclusive_seconds']:.6f} | {100*aggregate[label]['inclusive_fraction_search']:.2f}% | {aggregate[label]['self_seconds']:.6f} | {100*aggregate[label]['self_fraction_search']:.2f}% | {aggregate[label]['calls']:.0f} |" for label in rows)
 verdict='Ön kayıtlı iki ölçüm yükü koşulu geçti; süre dağılımı bu yerel tanı için kullanılabilir.' if usable else 'Ölçüm yükü koşulu geçmedi veya belirsiz; süre dağılımı geçicidir. Çıktı ve iş sayaçları geçerli olsa da belirli bir alt süreyi kesin darboğaz saymayın.'
 report=f"""# P115 — 4 MiB referansta aramanın iç maliyeti

**Mühendislik kontrolleri PASS. {verdict}**
Bu deney arama optimizasyonu değildir; hiçbir kural, aday, skor veya arama sınırı değiştirilmedi.

## Ölçüm ve yük sınırı

P113 kaynaklarına 15 geri alınabilir tanı eki; dokuz yeni kapsam, sabit yığın/RAII ve aynı 4 MiB / 1.024 kayıt sınırı. Aynı güncel kaynak aynı derleyici/optimizasyonla iki kola derlendi: baseline'da candidate_profile kapalı, profile'da açık. P111 indeksi iki kolda aynı SHA ile doğrulanıyor.
Altı taze süreç çifti AB/BA; her süreçte özgün sıradaki 84 metin, ilk geçiş + üç tekrar. OS dosya önbelleği temizlenmedi. Çıktı hashleri, stats/reset/snapshot ve native bellek okumaları zaman aralığı dışında.
Birincil yük koşulu: hem ilk RPC süresinin hem sıcak süreç-içi medyanın eşleştirilmiş bootstrap %95 üst sınırı <=1.05. 50.000 örnek, seed1152026; bütün altı çift korunur.
{json.dumps(overhead,ensure_ascii=False,indent=2)}

Bir bütün olarak yük sınırının geçmesi, her küçük kapsamın ayrı hata sınırını garanti etmez. Ölçüm defteri maliyeti sürelerde bulunur; tahmini düzeltme çıkarılmaz. Aynı deney içinde kapsamlar seyreltilip kabul sonucu yeniden aranmadı.

## 84 metin süreleri ve native bellek

| Kol | İlk sn | Tekrar sn | Son Rust WS MiB |
|---|---:|---:|---:|
{table}

Bellek anlık native PID sayacıdır; profiler durum/snapshot tahsisleri dahil olabilir. Sabit thread-local durum {profiles[0]['state_bytes']} bayt; bu değer toplam RAM maliyeti değildir. Dosya/sayfa bazlı bellek tanısı tekrarlanmadı. Python dış sürücünün belleği Rust PID sayacına dahil değildir.

## Arama kapsamları — sıcak süreç medyanları

| Kapsam | Dahil sn | Arama içindeki dahil pay | Kendi sn | Arama içindeki kendi pay | Çağrı |
|---|---:|---:|---:|---:|---:|
{scope_table}

Yüzdelerin paydası SEARCH_API süresidir; bütün program veya faz1 değildir. SEARCH_CHILDREN_PUSH, SEARCH_RULE_LOOP'un içindedir; dahil payları TOPLANMAZ. SEARCH_API satırı bütün kapsamı içerir. Ayrı medyanlar tabloda tam toplamsal olmayabilir; her ham geçişte kendi süreleri toplamı kök süreye ve kaydedilen ebeveyn-çocuk denklemlerine tam eşittir.

- PREFILTER: mevcut suffix maskesi çağrısı.
- SEED_ALLOWED / INITIAL_STATE: bir sözlük başlangıcının uygunluk kontrolü / ilk arama durumunun kurulması.
- STATE_VISIT: stack.pop sonrasında seen anahtarı/ekleme, yinelenen durum kontrolü, ziyaret/bütçe kontrolü, node_reuse. Pop işlemi ve döngü sonundaki durum yıkımı bu kapsama dahil değil.
- FINAL_CHECK: mevcut final_ok çağrısı.
- RULE_LOOP: surface_node, sınıf/kural yönlendirmesi, mevcut ön filtre ve rules::apply çağrıları, children ve max_stack güncellemesi. **Kendi süresi de saf rules::apply değildir.**
- CHILDREN_PUSH: children oluşturma ve stack.extend; RULE_LOOP'un çocuğu.
- FOUND_INSERT: sonuç haritasına ekleme çağrısı; benzersiz nihai analiz sayısıyla aynı sayaç değildir.
- RESULT_SORT: sort_by; önceki toplama ve sonraki yıkım başka kapsamda kalır.

Ön kayıtlı yerel çoğunluk: yalnız yeni eklenen doğrudan SEARCH_API alt kapsamlarından biri, altı sürecin hepsinde sıcak dahil süre payı >%50 ise ve yük koşulu geçtiyse ilan edilir. Sağlayan kapsamlar: {majority}. Bu bir optimizasyon kazancı veya nedenleri ayrıştırılmış CPU profili değildir.

## Doğrulama

2.084 dokümanda fiziksel ID/wire/UTF-8/geri açma; 484 tam audit ve P113 audit özeti eşit. {summary['raw_output_stats_cases']} normal ham arama/limit çıktısı ve iş sayaçları referansla eşit.
32 küçük rawsearch testi tanı sürümündeki explicit ROOT altında çalıştı; boş/raw/normal/sıfır/tiny-budget/step-limit yolları kontrol edildi. Üst sınırı aşan limit reddedildi ve açık guard kalmadı. Bu sentetik kökte ROOT→SEARCH_API ağacı kullanıldı; encode cache çağrı denklemleri uygulanmadı. Aynı yardımcı ölçülen encode akışında hiç kullanılmadı.
Altı profiler testi: deterministik yığın muhasebesi, erken None/Err, yanlış sıralama/negatif self/aktif reset ve continue/break/child kapanışı.
24 ana profil geçişinde bütün ağaç ve çağrı denklemleri; mevcut baseline ile cache eşitliği; P113'ün aynı geçiş konumundaki iş sayaçları ve cache durumuyla eşitlik geçti. SEED_ALLOWED sayısı bütçe erken keserse seed_entries'den küçük olabilir; STATE_VISIT yinelenen durumları içerir; bulunan kayıt ekleme sayısı nihai benzersiz analiz sayısıyla karıştırılmaz.

## Korunan sınırlar

P21 kararlı sürüm, P107 araştırma temeli, P111 bellek adayı ve bütün eski makbuzlar korundu. Kapalı TEST açılmadı. Yeni bağımsız morfoloji/F1/LLM başarısı veya intrinsik arama hızlanması iddiası yok.
BPE aynı yerel Rust hostunda morfoloji açılmadan üç taze süreçte ölçüldü ve frozen BPE32k ID/decode eşitliği doğrulandı. TT15.940 konum/77.913 bayt birleşik sözcük-şablon; BPE18.310 ID/73.240 bayt u32. Bunlar eşit düz LLM sözlüğü/embedding işi değildir; genel BPE üstünlüğü gösterilmedi.
Tek P115 tamamlandı; Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası bekle. P116 otomatik başlatma.
"""
 note=f"""# P115 — 4 MiB aramanın iç maliyeti tanısı
Deney: {BASE}
P113 üzerine yalnız dokuz compile-time tanı kapsamı; model/arama/puan/ID/f32/cache değişmedi. Kontroller PASS.
Ölçüm yükü kabulü={usable}; ilk={overhead['first']}; sıcak={overhead['warm']}.
Altı süreçte arama içi çoğunluk sağlayan doğrudan kapsamlar={majority}. Dahil ve kendi süreleri toplanmaz; RULE_LOOP kendi süresi saf rules::apply değildir.
2084 ID/wire,484audit,396normalraw+32aktifroot+limitreject,24eskiiş/cache eşitliği geçti. Kapalı TEST kullanılmadı.
Sonuçlar summary.json/REPORT.md. Muhalif incelemesi ve değerlendirme sonrası kullanıcıyı bekle; P116 otomatik başlatma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P115.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P115.md')]=sha(ROOT/'DEVAM-NOKTASI-P115.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P115',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(BASE.parent/'P114-20260923/release-receipt.json'),source_baseline_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P115 sealed; review then await user',active_process=None,last_diagnostic=BASE.name,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P115 single experiment consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',timing_attribution_usable=usable,overhead=overhead,majority=majority,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
