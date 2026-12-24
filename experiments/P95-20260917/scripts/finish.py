from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P94,P93]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert [p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P93/'src/engine'/p.name)]==['runtime.rs']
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
 summary=dict(stage='P95',baseline_stage='P93',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_ranker_gate_source_unchanged=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Use P94 diagnostic results and P95 measurements to choose next experiment. Search dominates cold input; descriptor construction/CRC/sort and gate dominate warm input. Investigate one immutable derived preparation or allocation reduction at a time. Maintain exact candidate/score/ID/f32 behavior, charged cache bounds, independent quality discipline and frozen receipts.')

 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P95 — Encode-only rapor nesneleri

P93 temelinde yalnız runtime.rs değişti. Yalnız token isteyen encode çağrısında kullanılmayan ayrıntılı karar/evidence/conflict/admission/boundary JSON nesneleri oluşturulmaz. Kabul kararı gate sonucundaki bool ve aynı boundary veto ile taşınır. ranked.evidence sahipliği gate isteğine aktarılır; gereksiz Vec/String klonu kaldırıldı. Gate kendi eski hesabını aynen yapar.

Full analyze/audit/public candidates içerikleri korunur. A1/ranking/features/gate/numeric kaynakları ve f32 ağırlıklar aynı. Kural/eşik/aday/ID/karar cache değişikliği yok; P21 seçimi aynı. P94 iç ölçümleri bu dış JSON maliyetini sınamak için kullanıldı, kesin kazanç varsayılmadı.

## Doğrulama

2084 encode-only wire ve fiziksel ID; 2084 full ID/wire/kayıpsızlık/P84 açılım, 484 tam aday/skor/karar audit, 48 smoke, 56 cache kontrolü geçti. Ayrıca 444 bağlam/bütçe, 6 clear, 1100 kapasite/ID ve1024 tahliye kontrolü geçti. Runtime Send+Sync; cache payload 4 MiB/1024 sınırında. Model eğitilmedi; aynı sınıflandırıcı olasılıkları 1e-5 içinde korundu. Bunlar geliştirme/regresyon kontrolleridir; yeni bağımsız kalite veya kapalı TEST kullanılmadı.

## Aynı oturum ölçümü

| Kol (baseline=P93) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
{table}

Her kolda3 taze süreç, ilk+20 sıcak; ilk3 için9 ve son6 için18 örnek ortancası. 14-metin kolları dönüşümlü ve seri. Ortak Python/NumPy başlangıcı dışarıda; OS filecache temizlenmedi. Tembel native yükleme ilk encode içindedir.

Sürekli sıcak P93/P95 hız oranı {summary['steady_speedup_vs_baseline']:.3f}. P95/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84 metin P93 ilk/tekrar {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f} sn; P95 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f} sn. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}. Her geçiş15940 ana konum,77913 wire byte; hashler aynı. Native RSS/private ve host belleği summary.json içinde ayrı; RSS toplamı sistem RAM farkı sayılmaz.

Genel BPE üstünlüğü kanıtlanmadı. Daha az ana konum gerçek wire/model maliyeti veya bağımsız doğruluk üstünlüğü demek değildir. P94/P93 makbuzları ve kararlı kilit doğrulandı. Önceki sürümler korunur; açık kapsam onayı geçerli.

## Sonraki adım

{summary['next_hypothesis']}
"""
 note=f"""# P95 — Encode-only JSON maliyeti

Deney {BASE}. Önce V:\\TurkTokenizer\\Deneyler\\autonomous-state.json oku; aktif PID varsa ağır işi çoğaltma. P91-SCOPE-APPROVAL.md ve P91 scope-approval.json içindeki açık kullanıcı onayı geçerli; aynı kapsam için yeniden onay istenmez. Heartbeat ACTIVE; ara sonuçlar yerel, genel BPE üstünlüğü doğrulanınca kullanıcıya haber.

Yalnız runtime.rs: encode-only kullanılmayan ayrıntılı rapor JSON'ları üretilmez; gate'e evidence sahipliği taşınır. Kabul bool'u aynı gate/boundary sonucudur. Full/audit eşit; A1/ranker/features/gate/numeric/ağırlıklar değişmedi. 2084 encode/full/roundtrip ve484audit dahil bütün cache/ID/Send+Sync kontrolleri geçti.

Aynı oturum son6 P93/P95 hız {summary['steady_speedup_vs_baseline']:.3f}; 84 tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f}; P95/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Hedef hâlâ tamamlanmadı. Yeni bağımsız kalite yok, TEST açılmadı. P94 src/profile bir tanı sürümüdür, üretim motoru değildir.

Sonraki: {summary['next_hypothesis']} P96 yeni klasörde; varsayılan P21'i ve geçmiş makbuzları koru.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P95.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P95.md')]=sha(ROOT/'DEVAM-NOKTASI-P95.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P95',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P94/'release-receipt.json'),behavior_baseline_receipt_sha256=sha(P93/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P95 sealed; evaluate and continue P96',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
