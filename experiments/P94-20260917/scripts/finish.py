from common import *
import statistics as st,datetime,shutil
def run():
 assert read(BASE/'results/audit-validation.json')==dict(status='PASS',full_audits=26)
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 old=read(P93/'release-receipt.json')
 for rel,wanted in old['files_sha256'].items():assert sha(P93/rel)==wanted,rel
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
  assert len(names)==24 and all([r['name'] for r in x['stats']['deep_profile']]==names for x in ss)
  stages[name]=[dict(name=label,calls=st.median(s['stats']['deep_profile'][i]['calls'] for s in ss),seconds=st.median(s['stats']['deep_profile'][i]['seconds'] for s in ss)) for i,label in enumerate(names)]
 p93=read(P93/'summary.json')
 next_action='P94 stages identify remaining work. Inspect search/provider allocation and descriptor/feature-sort costs. Implement one measured hypothesis in P95; preserve every candidate, score, gate and ID. Reuse exact oracles. Do not modify P93/P94.'
 summary=dict(stage='P94',status='COMPLETE',engineering='PASS',kind='diagnostic_only',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reference_stage='P93',instrumented_inclusive_stages=stages,paired_wall_controls=comparisons,validation=dict(full_audits=26,exact_encoded_documents=2772,cache_statistics_equal=True),p93_preceding_speedup_vs_p92=p93['steady_speedup_vs_baseline'],profile_wall_not_production_benchmark=True,public_default_changed=False,no_new_accuracy_or_bpe_superiority_claim=True,next_action=next_action)
 names=[r['name'] for r in stages['14_first']]
 table='\n'.join('| '+name+' | '+' | '.join(f"{stages[g][i]['seconds']*1000:.3f}" for g in ['14_first','14_steady','panel_first','panel_repeat'])+' |' for i,name in enumerate(names))
 report=f"""# P94 — Kalan sürenin tanısı

P93 motorunun izole kopyasına yalnız RAII zamanlayıcılar eklendi. P93/P21 kaynakları ve çalışma seçimi değişmedi. Tanı, gelecek optimizasyonu seçmek içindir; model eğitimi ve yeni kalite iddiası içermez.

26 tam audit P93 ile aynı. Üçer taze süreç çiftiyle 14 metin ilk+20 tekrar, 84 metin ilk+tekrar ölçüldü. Her 2772 encode sonucu önceden donmuş wire ile eşit; baseline/profile cache sayıları da aynı. Kollar dönüşümlü ve seri çalıştırıldı. Kapalı TEST kullanılmadı.

## İç süreler — ms, ortanca

| Aşama | 14 ilk (3) | 14 son6 (18) | 84 ilk (3) | 84 tekrar (3) |
|---|---:|---:|---:|---:|
{table}

Bu süreler ölçüm eklenmiş motordandır. Üst-alt fonksiyonlar iç içe geçer; satırlar toplanamaz. Timer overhead vardır. paired_wall_controls, aynı oturumdaki değişmemiş P93 ile tanı sürümünü karşılaştırır; wire doğrulama/Python/RPC maliyetini içerir ve sınıflandırıcı gecikmesi değildir. Bellek native RSS/private olarak ayrı tutulur. Aday cache 4 MiB/1024; grup hazırlığı geçicidir.

## Sonraki deney

{next_action}

BPE karşısında genel üstünlük hâlâ gösterilmedi. P93 önceki oturumunda P92'ye göre sürekli sıcak oranı {p93['steady_speedup_vs_baseline']:.3f}, panel tekrar {p93['panel_repeat_speedup_vs_baseline']:.3f}; P93/BPE süre oranı {p93['steady_time_ratio_vs_bpe']:.3f}. Bu sayılar P93 oturumuna aittir; P94 profiler sürelerinden üretilmedi. Tekrar kullanılan geliştirme verisinin küçük F1 farkı bağımsız doğruluk üstünlüğü değildir.

Makbuz P93 hashlerini, protokol ve tanı kaynaklarını doğrular. Eski deneyler korundu; kullanıcı aynı kapsam için açık onay verdi.
"""
 note=f"""# P94 — Kalan süre tanısı tamam

Deney {BASE}; araştırma davranış referansı P93, src/profile yalnız tanı motorudur ve üretim motoru olarak seçilmez. Önce V:\\TurkTokenizer\\Deneyler\\autonomous-state.json oku; çalışan işi çoğaltma. Açık onay P91-SCOPE-APPROVAL.md ve P91 scope-approval.json içinde, aynı izin tekrar istenmez. Heartbeat ACTIVE; kullanıcı genel BPE üstünlüğü olunca bilgi istiyor, ara sonuçlar yerel dosyada.

P93 hız/ID deneyi geçti: P92/P93 sürekli sıcak {p93['steady_speedup_vs_baseline']:.3f}, panel {p93['panel_repeat_speedup_vs_baseline']:.3f}. P94 değişmemiş P93 ile üçer seri taze süreçte 14 ilk+20sıcak ve84 ilk/tekrar tanısıdır. 26 tam audit ve2772 encode/wire eşit, cache sayıları aynı.

summary.json içindeki instrumented_inclusive_stages tablosunu oku; iç içe süreleri toplama ve profiler hızını üretim başarımı sayma. Değişmemiş P93 wall kontrolü ayrı. Sonraki adım: {next_action}

P21 varsayılanı aynı. Aday/kural/skor/ID/f32 sözleşmesi korunur. Kapalı TEST yok; yeni bağımsız kalite kanıtı veya genel BPE üstünlüğü yok. P95 yeni klasörde; P93/P94 ve önceki makbuzlar korunur.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P94.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P94.md')]=sha(ROOT/'DEVAM-NOKTASI-P94.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P94',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P93/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P94 sealed; select P95 from measured costs',active_process=None,next_action=next_action,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
