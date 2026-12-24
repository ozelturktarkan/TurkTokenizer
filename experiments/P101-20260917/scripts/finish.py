from common import *
import statistics as st,datetime,shutil
def run():
 assert read(BASE/'results/source-scope.json')['production_copy_hash_identical']
 assert all(sha(p)==sha(P100/'src/engine'/p.name) for p in (BASE/'src/engine').glob('*.rs'))
 assert read(BASE/'results/audit-validation.json')==dict(status='PASS',full_audits=26)
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 old=read(P100/'release-receipt.json')
 for rel,wanted in old['files_sha256'].items():assert sha(P100/rel)==wanted,rel
 for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 raw={}
 comparisons={}
 for label,repeat_count in [('14',21),('panel',2)]:
  for arm in ['baseline','profile']:
   records=[read(BASE/'results'/f'profile-{label}-{arm}-{run}.json') for run in range(3)]
   assert all(len(r['records'])==repeat_count for r in records)
   raw[label,arm]=records
  for i in range(3):
   aa=raw[label,'baseline'][i]['records'];bb=raw[label,'profile'][i]['records']
   for a,b in zip(aa,bb):
    assert a['wire_sha256']==b['wire_sha256']
    assert a['positions']==b['positions'] and a['wire_bytes']==b['wire_bytes']
    assert a['stats']['candidate_cache']==b['stats']['candidate_cache'],'Timers must not alter cache'
  def med(arm,index):
   rr=raw[label,arm];ss=[t for r in rr for t in (r['records'][-6:] if index=='steady' else [r['records'][index]])]
   return dict(seconds=st.median(t['rpc_and_validation_seconds'] for t in ss),native_rss_mib=st.median(t['memory']['rss_mib'] for t in ss),native_private_commit_mib=st.median(t['memory']['private_commit_mib'] for t in ss),samples=len(ss))
  comparisons[label]={arm:dict(first=med(arm,0),steady=med(arm,'steady') if label=='14' else med(arm,1)) for arm in ['baseline','profile']}
 groups={
 '14_first':[r['records'][0] for r in raw['14','profile']],
 '14_steady':[t for r in raw['14','profile'] for t in r['records'][-6:]],
 'panel_first':[r['records'][0] for r in raw['panel','profile']],
 'panel_repeat':[r['records'][1] for r in raw['panel','profile']]
 }
 stages={}
 for name,ss in groups.items():
  names=[r['name'] for r in ss[0]['stats']['deep_profile']]
  assert len(names)==31 and all([r['name'] for r in x['stats']['deep_profile']]==names for x in ss)
  stages[name]=[dict(name=label,calls=st.median(s['stats']['deep_profile'][i]['calls'] for s in ss),seconds=st.median(s['stats']['deep_profile'][i]['seconds'] for s in ss)) for i,label in enumerate(names)]

 benchmark={}
 for arm in ['baseline','bpe']:
  rr=[read(BASE/'results'/f'benchmark-{arm}-{seed}.json') for seed in [8301,8302,8303]]
  assert all(len(r['timings'])==21 for r in rr)
  assert all(x['probability_max_error']<1e-5 for r in rr for x in r['timings'])
  early=[x for r in rr for x in r['timings'][1:4]];steady=[x for r in rr for x in r['timings'][-6:]]
  benchmark[arm]=dict(early_warm_total_seconds=st.median(x['total_seconds'] for x in early),steady_warm_total_seconds=st.median(x['total_seconds'] for x in steady),steady_encoding_seconds=st.median(x['encoding_seconds'] for x in steady),first_encoding_seconds=st.median(r['timings'][0]['encoding_seconds'] for r in rr),first_with_load_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rr),native_rss_mib=st.median(x['native']['rss_mib'] for x in steady) if arm=='baseline' else None,native_private_commit_mib=st.median(x['native']['private_commit_mib'] for x in steady) if arm=='baseline' else None,host_rss_mib=st.median(x['host']['rss_mib'] for x in steady),host_private_commit_mib=st.median(x['host']['private_commit_mib'] for x in steady),positions=steady[0]['positions'],wire_bytes=steady[0]['serialized_bytes'],processes=3,steady_samples=18,early_samples=9,steady_range_seconds=[min(x['total_seconds'] for x in steady),max(x['total_seconds'] for x in steady)])
 exact_encoded=sum(len(r['records'])*(84 if label=='panel' else 14) for (label,arm),rr in raw.items() for r in rr)
 assert exact_encoded==2772
 next_action='Use P100 as behavior-preserving production research baseline; P101 src/profile is diagnostic only. Inspect first/steady/panel inclusive stage timings and measured timer overhead, then choose one dominant remaining provider/search or warm feature/gate cost for P102. Preserve candidates/rules/scores/IDs/f32 and frozen receipts; compare uninstrumented BPE fairly. No closed TEST or independent-quality claim from reused data. Continue through completion controller.'
 summary=dict(stage='P101',status='COMPLETE',engineering='PASS',kind='diagnostic_only',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reference_stage='P100',production_research_baseline='P100',instrumented_inclusive_stages=stages,paired_wall_controls=comparisons,validation=dict(full_audits=26,exact_encoded_documents=exact_encoded,cache_statistics_equal=True,send_sync=True,production_source_hash_identical=True),uninstrumented_benchmark=benchmark,uninstrumented_p100_bpe_time_ratio=benchmark['baseline']['steady_warm_total_seconds']/benchmark['bpe']['steady_warm_total_seconds'],profile_wall_not_production_benchmark=True,public_default_changed=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,continuation_mode='experiment_completion',next_action=next_action)
 names=[r['name'] for r in stages['14_first']]
 table='\n'.join('| '+name+' | '+' | '.join(f"{stages[g][i]['seconds']*1000:.3f}" for g in ['14_first','14_steady','panel_first','panel_repeat'])+' |' for i,name in enumerate(names))
 wall_table='\n'.join(f"| {label} {phase} | {data['baseline'][phase]['seconds']*1000:.3f} | {data['profile'][phase]['seconds']*1000:.3f} | {data['profile'][phase]['seconds']/data['baseline'][phase]['seconds']:.3f} |" for label,data in comparisons.items() for phase in ['first','steady'])
 bpe_table='\n'.join(f"| {arm} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} | {r['positions']} | {r['wire_bytes']} |" for arm,r in benchmark.items())
 report=f"""# P101 — P100 sonrası darboğaz tanısı

P100 üretim kaynak kopyası hash-identical tutuldu. Yalnız src/profile kopyasına31 aşamalı RAII sayaçları eklendi. Bu sürüm davranışı değiştiren veya hız kazancı iddia eden yeni motor değildir; sonraki optimizasyonu seçmek içindir. Araştırma davranış referansı P100, seçili kararlı sürüm P21 olarak kalır.

26tam audit P100 ile aynı;2772encode sonucu donmuş wire ile birebir eşit. Üç taze süreç çifti/ölçüm kümesi:14metin ilk+20sıcak;84metin ilk+tekrar. Cache sayıları tüm eşleştirilmiş geçişlerde aynıdır; instrumented Runtime Send+Sync doğrulandı. F32/model/ID/kural sözleşmesi korunur. Kapalı TEST kullanılmadı.

## İç süreler — ms, ortanca

| Aşama | 14 ilk (3) | 14 son6 (18) | 84 ilk (3) | 84 tekrar (3) |
|---|---:|---:|---:|---:|
{table}

Süreler iç içedir; satırlar toplanamaz. feature_extract, indeks çıkarma bütününü; signature_build yalnız signature üretimini; feature_sort_unique projeksiyon/sıralama/tekilleştirmeyi içerir. search_expansion kural genişletme döngüsünü içerir, bütün arama maliyeti değildir. gate_frequency iki ayrı değişmez sıklık sorgusunu aynı başlıkta toplar. Her sayaç ek yük getirir.

## Sayaç ek yükü kontrolü

| Küme/geçiş | P100 ms | Tanı ms | Tanı/P100 |
|---|---:|---:|---:|
{wall_table}

Bu kontrol JSON RPC ve Python tarafı wire doğrulamasını içerir; sınıflandırıcı gecikmesi değildir. Native RSS/private her ham kayıt içinde bulunur. P100 ve tanı kolları seri ve dönüşümlü çalışır;OS dosya önbelleği temizlenmedi.

## Ayrı, zamanlayıcısız P100/BPE ölçümü

| Kol | Son6 sıcak ms | Yükleme+ilk sn | Konum | Wire byte |
|---|---:|---:|---:|---:|
{bpe_table}

Her kolda3taze süreç/seed ve ilk+20sıcak;son6=18örnek. Aynı donmuş sınıflandırıcı olasılıkları1e-5 içinde korundu. Ortak Python/NumPy başlangıcı dışarıda, lazy native açılışı ilk kodlamadadır. Host ve native bellek summary.json içinde ayrıdır. Bu tablo profiler iç sürelerinden türetilmedi; P100/BPE sıcak toplam süre oranı {summary['uninstrumented_p100_bpe_time_ratio']:.3f}. Tekrar kullanılmış geliştirme verisi bağımsız kalite kanıtı değildir; genel BPE üstünlüğü gösterilmedi.

P100'ü araştırma referansı olarak tutma gerekçesi results/previous-assessment.json içinde: aynı davranışla daha düşük tutulmuş kapasite ve bu koşularda daha düşük native bellek; ilk/panel ölçümlerinde iyileşme. Sıcak fark%1altında ve tek başına güçlü kazanım sayılmadı. Panel kazancının bir kısmı değişen cache yoğunluğundan gelebilir.

## Sonraki deney

{next_action}

Gerçek süreç bitişi completion-controller-v1 ile aynı göreve tek devam olayı üretir. Teslim kanıtı ayrı events/P101-20260917.json içindedir; rapor teslimi varsaymaz. Eski heartbeat PAUSED; yeniden onay gerekmez.
"""
 note=f"""# P101 — P100 sonrası süre tanısı

Deney {BASE}. Önce autonomous-state.json, completion-controller-v1/control.json/events/P101-20260917.json oku. enabled=false veya kullanıcı durdurduysa başlatma. Aktif işi/işlenmiş olayı çoğaltma. Yeni deneyin tamamını controller.py run <yeni klasör> ile başlat; seçilen eylemi controller.py ack <olayID> <eylem> ile kaydet. Heartbeat PAUSED, devam gerçek süreç bitişine bağlıdır.

Üretim araştırma referansı P100'dür. P101 src/engine aynı kaynakların kopyasıdır; src/profile yalnız31 iç süre sayacı taşır ve yeni üretim motoru değildir.26tam audit/2772wire/aynıcache/Send+Sync geçti. summary.json instrumented_inclusive_stages ve paired_wall_controls alanlarını birlikte oku; iç içe süreleri toplama, profiler sürelerinden üretim kazancı çıkarma.

Ayrı zamanlayıcısız P100/BPE koşusu aynı sınıflandırıcı/protokolle yapıldı; sıcak toplam süre oranı {summary['uninstrumented_p100_bpe_time_ratio']:.3f}. Yeni bağımsız kalite/kapalı TEST/genel BPE üstünlüğü yok. P99'un kontrol aracı derleme hatası P100'de giderildi; başarısız kayıt korunur.

{next_action}
Açık kapsam onayı P91-SCOPE-APPROVAL.md içindedir. Kullanıcı ara rapor istemiyor; sonuçları dosyada tut, aynı izin için yeniden sorma.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P101.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P101.md')]=sha(ROOT/'DEVAM-NOKTASI-P101.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P101',status='COMPLETE',engineering='PASS',kind='diagnostic_only',production_research_baseline='P100',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P100/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P101 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=next_action,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),kind='diagnostic_only',free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
