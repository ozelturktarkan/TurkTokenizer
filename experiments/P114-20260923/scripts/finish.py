from common import *
from profiler_checks import check
import statistics as st,datetime,random,math
def comparison(ratios):
 logs=[math.log(x) for x in ratios];rng=random.Random(1142026)
 boot=sorted(math.exp(st.mean(rng.choices(logs,k=len(logs)))) for _ in range(50000));ci=[boot[int(len(boot)*.025)],boot[int(len(boot)*.975)]]
 return dict(paired_ratios=ratios,geometric_mean_ratio=math.exp(st.mean(logs)),bootstrap95=ci,classification='improved' if ci[1]<1 else 'regressed' if ci[0]>1 else 'unresolved')
def warm(r,key):return st.median(p[key] for p in r['runs'][1:])
def run():
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,h in pre['files_sha256'].items():assert sha(BASE/rel)==h,rel
 for p,h in pre['external_files_sha256'].items():assert sha(p)==h,p
 for old in [PREV,BASE.parent/'P111-20260923']:
  r=read(old/'release-receipt.json')
  for rel,h in r['files_sha256'].items():assert sha(old/rel)==h,(old,rel)
  for p,h in r['external_files_sha256'].items():assert sha(p)==h,p
 checks={n:read(BASE/'results'/(n+'.json')) for n in ['preparation','reference-validation','cache-validation','behavior-validation','bpe-validation']}
 assert all(r['status']=='PASS' for r in checks.values())
 v=checks['behavior-validation'];assert v['counts']['exact_physical_id_documents']==2084 and v['counts']['exact_full_audits']==484
 assert v['audit_stream_sha256']==read(PREV/'results/behavior-validation.json')['audit_stream_sha256']
 timing={arm:[read(BASE/'results'/f'timing-{arm}-{i}.json') for i in (range(6) if arm!='bpe' else [0,2,4])] for arm in ['4','8','bpe']}
 expected={a:checks['reference-validation']['wire_sha256'] for a in ['4','8']};expected['bpe']=checks['bpe-validation']['ids_sha256']
 for arm,rr in timing.items():
  for r in rr:
   assert r['arm']==arm and len(r['runs'])==4 and all(p['output_sha256']==expected[arm] for p in r['runs'])
   if arm!='bpe':
    assert r['cache_limit_bytes']==int(arm)*2**20
    for p in r['runs']:assert p['cache_hits']+p['provider_misses']==8426 and p['after']['candidate_cache']['payload_limit']==int(arm)*2**20
 perf={a:dict(processes=len(rr),first_seconds=st.median(r['runs'][0]['rpc_seconds'] for r in rr),warm_seconds=st.median(warm(r,'rpc_seconds') for r in rr),init_seconds=st.median(r['init_seconds'] for r in rr),first_with_ready_init_seconds=st.median(r['first_with_ready_init_seconds'] for r in rr),warm_provider_misses=None if a=='bpe' else st.median(warm(r,'provider_misses') for r in rr),warm_cache_hits=None if a=='bpe' else st.median(warm(r,'cache_hits') for r in rr),positions=rr[0]['runs'][0]['positions'],serialized_bytes=rr[0]['runs'][0]['serialized_bytes'],native_rss_mib=st.median(r['runs'][-1]['native_memory']['rss_mib'] for r in rr),native_private_commit_mib=st.median(r['runs'][-1]['native_memory']['private_commit_mib'] for r in rr),native_peak_rss_mib=st.median(r['runs'][-1]['native_memory']['peak_rss_mib'] for r in rr),final_entries=None if a=='bpe' else st.median(r['runs'][-1]['after']['candidate_cache']['entries'] for r in rr),final_payload_bytes=None if a=='bpe' else st.median(r['runs'][-1]['after']['candidate_cache']['payload_bytes'] for r in rr)) for a,rr in timing.items()}
 speed=comparison([warm(b,'rpc_seconds')/warm(a,'rpc_seconds') for a,b in zip(timing['4'],timing['8'])])
 first=comparison([b['runs'][0]['rpc_seconds']/a['runs'][0]['rpc_seconds'] for a,b in zip(timing['4'],timing['8'])])
 with_load=comparison([b['first_with_ready_init_seconds']/a['first_with_ready_init_seconds'] for a,b in zip(timing['4'],timing['8'])])
 miss_pairs=[dict(run=i,four=warm(a,'provider_misses'),eight=warm(b,'provider_misses'),delta=warm(b,'provider_misses')-warm(a,'provider_misses'),ratio=warm(b,'provider_misses')/warm(a,'provider_misses')) for i,(a,b) in enumerate(zip(timing['4'],timing['8']))]
 lower=all(p['eight']<p['four'] for p in miss_pairs);supported=lower and speed['classification']=='improved'
 memkeys=['rss_mib','private_commit_mib','peak_rss_mib','peak_private_commit_mib']
 memory_pairs=[dict(run=i,delta_mib_eight_minus_four={k:b['runs'][-1]['native_memory'][k]-a['runs'][-1]['native_memory'][k] for k in memkeys}) for i,(a,b) in enumerate(zip(timing['4'],timing['8']))]
 memory_delta={k:st.median(p['delta_mib_eight_minus_four'][k] for p in memory_pairs) for k in memkeys}
 diagnostics={a:[read(BASE/'results'/f'diagnostic-{a}-{i}.json') for i in range(3)] for a in ['4','8']};diagnostic_summaries={};ncheck=0
 for arm,rr in diagnostics.items():
  process_summaries=[]
  for r in rr:
   assert len(r['runs'])==4
   for j,p in enumerate(r['runs']):
    assert p['output_sha256']==expected[arm];check(p['profile'],p['before'],p['after']);ncheck+=1
    # Compare same capacity and pass position across fresh-process primary/diagnostic runs.
    assert all(p['before']['candidate_cache']==x['runs'][j]['before']['candidate_cache'] and p['after']['candidate_cache']==x['runs'][j]['after']['candidate_cache'] for x in timing[arm])
   counts={k:st.median(p['profile']['counters'][k] for p in r['runs'][1:]) for k in r['runs'][1]['profile']['counters']}
   evictions=[]
   for p in r['runs']:
    q=p['profile']['counters'];total=q['cache_insertions']+p['before']['candidate_cache']['entries']-p['after']['candidate_cache']['entries']
    assert total>=q['cache_evictions'];evictions.append(dict(label=p['label'],phase1_direct=q['cache_evictions'],total_inferred=total,phase2_inferred=total-q['cache_evictions']))
   process_summaries.append(dict(run=r['run'],warm_counters=counts,perpass_provider_misses=[p['provider_misses'] for p in r['runs']],evictions=evictions))
  diagnostic_summaries[arm]=dict(processes=process_summaries,warm_counters_process_median={k:st.median(p['warm_counters'][k] for p in process_summaries) for k in process_summaries[0]['warm_counters']})
 summary=dict(stage='P114',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),hypothesis=read(BASE/'effective-protocol.json')['hypothesis'],identical_executable=True,only_cache_byte_limit_changed=True,entry_limit_unchanged=1024,local_capacity_benefit_supported=supported,warm_speed=speed,first_speed=first,first_with_load=with_load,timing=perf,miss_pairs=miss_pairs,miss_lower_all_pairs=lower,memory_pairs=memory_pairs,memory_paired_median_delta_mib=memory_delta,diagnostics=diagnostic_summaries,diagnostic_profile_checks=ncheck,behavior_validation=v['counts'],cache_validation=checks['cache-validation']['counts'],public_default_changed=False,search_algorithm_changed=False,intrinsic_search_speedup_demonstrated=False,compact_four_mib_benefit_demonstrated=False,research_baseline_unchanged='P107-20260923',memory_candidate_unchanged='P111-20260923',bpe_overall_superiority_demonstrated=False,closed_test_used=False,new_independent_accuracy_claim=False,next_action='Review P114 with Muhalif/user; await direction. No automatic P115.')
 table='\n'.join(f"| {a} | {r['first_seconds']:.4f} | {r['warm_seconds']:.4f} | {r['warm_provider_misses']} | {r['native_rss_mib']:.3f} | {r['native_private_commit_mib']:.3f} |" for a,r in perf.items())
 miss_table='\n'.join(f"| {p['run']} | {p['four']:.0f} | {p['eight']:.0f} | {100*(1-p['ratio']):.2f}% |" for p in miss_pairs)
 mem_table='\n'.join(f"| {p['run']} | "+' | '.join(f"{p['delta_mib_eight_minus_four'][k]:+.3f}" for k in memkeys)+' |' for p in memory_pairs)
 report=f"""# P114 — Aynı Rust ikilisiyle 4 ve 8 MiB aday önbelleği

**Mühendislik kontrolleri PASS. Yerel kapasite etkisi desteklendi: {supported}.**
Arama algoritması değişmedi. Bu deney, önbellek kapasitesinin yeniden hesaplanan iş miktarına ve süreye etkisini ölçtü.

## Müdahale ve yöntem

P113 referans ikilisi iki kolda bit düzeyinde aynı. Yalnız mevcut çalışma zamanı argümanı 4.194.304 → 8.388.608 bayt. 1.024 kayıt sınırı, kayıt çıkarma politikası, P111 lookup indeksi, sözlük/model, arama sınırları, puanlar, ID ve f32 işlemleri aynı.
Altı taze süreç çifti AB/BA sırasıyla; her süreçte özgün sıradaki aynı 84 metin, ilk geçiş ve üç tekrar. İlk geçiş boş aday önbelleğiyle başlar, ancak geçişin içinde önbellek kullanabilir. Sıcak geçiş de bütün isteklerin önbelleğe isabet ettiği anlamına gelmez.
Süre ve miss için önce süreç içindeki üç tekrarın medyanı, sonra süreçler arası özet alındı. Her geçiş ham sonuçlarda saklandı; tekrar sayaçlarının aynı olması şart koşulmadı. İşletim sistemi dosya önbelleği temizlenmedi. Hash, sayaç ve bellek okuma işlemleri zaman aralığı dışında.

## Süre ve bellek medyanları

| Kol | İlk 84 sn | Tekrar 84 sn | Tekrar provider miss | Son Rust WS MiB | Son private commit MiB |
|---|---:|---:|---:|---:|---:|
{table}

BPE aynı yerel Rust hostunda morfoloji açılmadan üç taze süreçte ölçüldü. ID/geri dönüş eşitliği donmuş BPE32k ile doğrulandı.
TürkTokenizer 15.940 konum / 77.913 bayt birleşik sözcük-şablon çıktısı; BPE 18.310 ID / 73.240 bayt u32 çıktısı üretir. Bunlar eşit düz LLM sözlüğü/embedding işi değildir. Yeni F1 veya LLM ölçümü yok.

## Ön kayıtlı karar

Yerel kapasite etkisi için altı çiftin tamamında sıcak miss medyanı azalmalı ve sıcak süre oranı bootstrap %95 üst sınırı 1'in altında olmalıydı. Bu koşul: {supported}.
Sıcak 8/4 oranı: {json.dumps(speed,ensure_ascii=False)}
İlk geçiş oranı: {json.dumps(first,ensure_ascii=False)}
Hazır olma + init + ilk geçiş oranı: {json.dumps(with_load,ensure_ascii=False)}
50.000 eşleştirilmiş bootstrap örneği, seed1142026. Bu altı yerel çifte ait betimleyici aralıklar bağımsız genel hız kanıtı değildir.

| Çift | 4 MiB miss medyanı | 8 MiB miss medyanı | Azalma |
|---|---:|---:|---:|
{miss_table}

Miss azalması ve süre azalması birlikte kapasitenin bu panelde tekrar işi azaltma etkisini destekler. Sabit 4 MiB'de sıkıştırılmış adayların aynı kazancı sağlayacağı kanıtlanmaz; temsil/çözme maliyeti ve 1.024 kayıt sınırı ayrıca kalır. Destek çıkmazsa yalnız bu 4→8 MiB müdahalesi, ortak 1.024 sınırı altında desteklenmemiş olur.

## Gerçek native bellek bedeli

8 MiB bir önbellek yük bütçesidir; gerçek RAM farkı 4 MiB varsayılmadı. Rust PID working set, private commit ve süreç tepe sayaçları ayrı okunur. Python dış sürücünün belleği bu PID'ye dahil değildir. Sayfa bazlı resident dosya muhasebesi burada tekrarlanmadı.

| Çift | ΔWS MiB | ΔPrivate commit MiB | ΔPeak WS MiB | ΔPeak private commit MiB |
|---|---:|---:|---:|---:|
{mem_table}

Δ = 8−4, üçüncü tekrar sonu. Eşleştirilmiş farkların medyanı: {json.dumps(memory_delta,ensure_ascii=False)}.
Tek tek kol medyanlarının farkı, bu eşleştirilmiş medyanla karıştırılmamalı. Ready/init/ilk/her tekrar bellek değerleri ham dosyalarda.

## Ayrı tanı süreçleri

Üç taze tanı süreci/kapasite, aynı P113 profile ikilisi. Süreleri ana hız kararına dahil edilmedi. 24 tanı geçişinde sayaç ağacı ve önbellek denklemleri geçti; aynı kapasite ve geçiş sırasında ana süreçlerle tam önbellek/çıktı eşitliği doğrulandı.
Sıcak iş sayaçları:
{json.dumps({a:r['warm_counters_process_median'] for a,r in diagnostic_summaries.items()},ensure_ascii=False,indent=2)}

Tanı kayıtlarındaki phase1 çıkarma sayısı doğrudan sayaçtır. Toplam çıkarma = eklenen + başlangıç kayıtları − son kayıtlar; phase2 sayısı toplamdan phase1 çıkarılarak kaynak akışıyla hesaplanmıştır.
İki kapasitede miss olan sözcük kümeleri değişebilir. Ortalama arama süresi/miss kıyası, aynı aramanın veya arama algoritmasının hızlandığı kanıtı olarak kullanılmaz. Bu deney hiçbir arama kodunu değiştirmedi.

## Koruma ve doğrulama

8 MiB adayında 2.084 dokümanda fiziksel ID/wire/UTF-8/geri açma eşitliği; 484 tam audit 4 MiB aynı ikiliyle eşit, audit özeti P113 ile aynı. Cache sınırı/bağlam/oversize/1024 kayıt kontrollerine 8 MiB eklendi. Referans 84 çıktı akışı özgün P113 ile aynı.
Ön kayıtlı dosyalar, iki eski makbuz ve model/indeks özetleri tekrar doğrulandı. Kapalı TEST açılmadı; yeni bağımsız doğruluk iddiası yok. Kararlı P21, araştırma temeli P107, aday P108 ve bellek adayı P111 korunuyor.
Tek P114 tamamlandı. Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası yönlendirme bekle; P115 otomatik başlatma.
"""
 note=f"""# P114 — Aynı Rust ikilisi, 4 → 8 MiB aday önbelleği
Deney: {BASE}
Yalnız mevcut cache byte-limit argümanı değişti; aynı binary, aynı 1024 kayıt sınırı. Arama algoritması değişmedi.
Kontroller PASS. Yerel kapasite etkisi={supported}; sıcak oran={speed['geometric_mean_ratio']:.6f}, %95 aralık={speed['bootstrap95']}. İlk ayrı={first['classification']}.
Sıcak miss çiftleri: {miss_pairs}. Native bellek eşleştirilmiş medyan farkları MiB={memory_delta}.
2084 ID/wire/UTF8 ve484audit eşit; kapalı TEST kullanılmadı. Genel BPE üstünlüğü veya arama algoritmasının hızlanması iddiası yok.
Ayrıntılar summary.json/REPORT.md. Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası bekle; P115 otomatik başlatma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P114.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P114.md')]=sha(ROOT/'DEVAM-NOKTASI-P114.md')
 files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P114',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();sp=BASE.parent/'autonomous-state.json';state=read(sp)
 state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P114 sealed; review then await user',active_process=None,last_diagnostic=BASE.name,next_action=summary['next_action'],updated_utc=now)
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
 cp=BASE.parent/'completion-controller-v1/control.json';control=read(cp);assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control.update(last_manual_experiment=BASE.name,authorization='P114 single experiment consumed; await user',updated_utc=now)
 tmp=cp.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,cp)
 print(json.dumps(dict(status='PASS',local_capacity_benefit_supported=supported,warm_speed=speed,memory_paired_delta=memory_delta,receipt_sha256=sha(BASE/'release-receipt.json'))),flush=True)
if __name__=='__main__':run()
