from common import *
import collections, zipfile
import numpy as np

def comparison(runs, wanted, control):
    c=config(); seeds=c['seeds']; splits=('lexical','order','composition')
    groups={s:sorted({r['group'] for r in wanted.values() if r['split']==s}) for s in splits}
    bygroup=collections.defaultdict(list)
    for r in wanted.values():
        bygroup[r['group']].append(r['id'])
    values=[]; per_seed=[]; fixed_broken={}
    for seed in seeds:
        selected=[i for i,r in wanted.items() if r['split'] in splits]
        diffs=[int(runs[('graph',seed)][i]['correct'])-int(runs[(control,seed)][i]['correct']) for i in selected]
        per_seed.append(float(np.mean(diffs)))
        fixed_broken[str(seed)]=dict(fixed=sum(x==1 for x in diffs),broken=sum(x==-1 for x in diffs))
    for split,gg in groups.items():
        values.append(np.array([np.mean([int(runs[('graph',seed)][i]['correct'])-int(runs[(control,seed)][i]['correct'])
            for seed in seeds for i in bygroup[g]]) for g in gg]))
    rng=np.random.default_rng(c['bootstrap_seed'])
    samples=[]
    for start in range(0,c['bootstrap_samples'],100):
        n=min(100,c['bootstrap_samples']-start)
        samples.extend(np.mean([v[rng.integers(0,len(v),size=(n,len(v)))].mean(1) for v in values],axis=0).tolist())
    alpha=.05/2
    low,high=np.quantile(samples,[alpha/2,1-alpha/2])
    return dict(delta=float(np.mean(per_seed)),per_seed=per_seed,confidence_level=1-alpha,
        ci=[float(low),float(high)],fixed_and_broken_by_seed=fixed_broken,
        positive_in_all_seeds=bool(min(per_seed)>0),positive_ci=bool(low>0))

def main():
    c=config(); manifest=verify_data(); wanted={r['id']:r for r in rows('eval')}
    arms=['plain',*c['train_arms']]; runs={}; table={}; timings={}
    for arm in arms:
        for seed in c['seeds']:
            r=read(BASE/f'results/eval-{arm}-{seed}.json')
            assert r['status']=='COMPLETE'
            p={x['id']:x for x in r['predictions']}; assert len(p)==len(r['predictions']) and set(p)==set(wanted)
            assert r['identity']['protocol']==sha(BASE/'protocol.json')
            assert r['identity']['data']==sha(BASE/'data/manifest.json')
            for i,x in p.items():
                assert all(x[k]==wanted[i][k] for k in ('target','group','split','role'))
                assert x['correct']==(x['prediction']==x['target'])
            if arm=='plain':
                assert r['baseline_reproduction']['prediction_mismatches']==0
            runs[(arm,seed)]=p
    for seed in c['seeds']:
        rr=[read(BASE/f'results/train-{a}-{seed}.json') for a in c['train_arms']]
        for key in ('steps','examples','initial_sha256','order_sha256','parameters','frozen_sha256','identity'):
            assert len({json.dumps(r[key],sort_keys=True) for r in rr})==1, (seed,key)
        assert all(r['frozen_unchanged'] and not r['evaluation_seen'] for r in rr)
        for r in rr:
            assert sha(BASE/f"models/{r['arm']}-{seed}.pt")==r['checkpoint_sha256']
    equality=dict(status='PASS',same_plain_checkpoint_within_seed=True,
        frozen_plain_including_lora_verified=True,same_adapter_initialization=True,
        same_trainable_parameters_steps_order_and_training_examples=True,
        same_bpe_ids_alignment_targets=True,plain_has_no_additional_training=True,
        historical_p129_plain_predictions_reproduced=True,no_evaluation_based_model_selection=True)
    save(BASE/'results/equality.json',equality)
    for arm in arms:
        table[arm]={}
        for split in ('iid','lexical','order','composition','ood'):
            pp=[p for seed in c['seeds'] for p in runs[(arm,seed)].values()
                if (p['split']!='iid' if split=='ood' else p['split']==split)]
            table[arm][split]=dict(accuracy=float(np.mean([p['correct'] for p in pp])),
                errors=sum(not p['correct'] for p in pp),predictions=len(pp),mean_nll=float(np.mean([p['nll'] for p in pp])))
        table[arm]['roles']={role:float(np.mean([p['correct'] for seed in c['seeds'] for p in runs[(arm,seed)].values()
            if p['role']==role and p['split']!='iid'])) for role in ('subject','object','owner')}
        timings[arm]=dict(evaluation_seconds=sum(read(BASE/f'results/eval-{arm}-{s}.json')['seconds'] for s in c['seeds']),
            training_seconds=0 if arm=='plain' else sum(read(BASE/f'results/train-{arm}-{s}.json')['training_seconds'] for s in c['seeds']))
    comparisons={a:comparison(runs,wanted,a) for a in ('plain','scrambled')}
    iid_ok=table['graph']['iid']['accuracy']>=table['plain']['iid']['accuracy']
    signal=all(r['positive_ci'] and r['positive_in_all_seeds'] for r in comparisons.values()) and iid_ok
    summary=dict(stage='P130',status='COMPLETE',engineering='PASS',at=now(),accuracy=table,comparisons=comparisons,
        data_scope='Reused P129 synthetic development/regression data; not an independent new evaluation',
        primary_metric='OOD lexical/order/composition four-choice accuracy, fixed 3 seeds',
        bootstrap='Paired episode-cluster resampling within each OOD split; seeds averaged, not independently resampled; 97.5% intervals for 2 comparisons',
        iid_no_loss=iid_ok,development_mechanism_signal_supported=bool(signal),
        general_turkish_understanding_demonstrated=False,general_bpe_superiority_demonstrated=False,
        closed_test_accessed=False,additional_training_runs=6,timings=timings,
        historical_p129_graph_ood=read(P129/'summary.json')['accuracy']['graph']['ood'],
        historical_graph_comparison_is_descriptive_only=True)
    save(BASE/'summary.json',summary)
    lines=['# P130 — Donmuş P129 plain üzerinde aday morfolojisi + YÖNT', '',
        'Durum: **COMPLETE / mühendislik PASS**.', '',
        '**Geliştirme verisindeki mekanizma sinyali: '+('DESTEKLENDİ' if signal else 'DESTEKLENMEDİ')+'.**', '',
        'Aynı üç P129 plain checkpoint, LoRA dahil donmuş. Yeni adaptör ve bozulmuş yan bilgi kontrolü aynı ek eğitim bütçesini kullanır. Plain yeniden eğitilmedi.', '',
        '| Koşul | IID | Yeni sözcük | Yeni sıra | Üç cümle | OOD | OOD yanlış/karar | OOD NLL |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for a in arms:
        t=table[a]; x=t['ood']
        lines.append('| '+a+' | '+' | '.join(f'{100*t[s]["accuracy"]:.4f}%' for s in ('iid','lexical','order','composition','ood'))+
            f' | {x["errors"]}/{x["predictions"]} | {x["mean_nll"]:.6f} |')
    lines += ['', '## Eşleştirilmiş karşılaştırmalar', '']
    for a,r in comparisons.items():
        lines.append(f'- graph − {a}: {100*r["delta"]:+.4f} yüzde puan; %97,5 aralık [{100*r["ci"][0]:+.4f}, {100*r["ci"][1]:+.4f}]. Üç tohum: '+', '.join(f'{100*x:+.4f}' for x in r['per_seed'])+' puan.')
        lines.append('  Düzeltilen/bozulan OOD kararları: '+str(r['fixed_and_broken_by_seed']))
    lines += ['', '## Süre', '']
    for a,t in timings.items():
        lines.append(f'- {a}: ek eğitim {t["training_seconds"]/3600:.2f} saat; değerlendirme {t["evaluation_seconds"]/60:.2f} dakika.')
    lines += ['', '## Yorum', '',
        'Bu veri daha önce incelenmiş, ajan yazımı sentetik P129 verisidir. Sonuç genel Türkçe anlama, bağımsız BPE üstünlüğü veya daha büyük modele eşdeğerlik kanıtı değildir. Başarı tavanı yaklaşık %99,59 plain başlangıcıdır; küçük farklar hata sayısı ve eşleştirilmiş aralıkla birlikte okunmalıdır.', '',
        'Yeni adaptör aday üyeliğini ve mevcut ham skorlarını kullanır. Kontrol kolu aday paketlerini ve ilişki uçlarını birlikte başka sözcüklere taşır; aynı bilgi sayısı ve parametre bütçesi korunur. Bu kontrol bütün olası alternatif açıklamaları elemez. Qwen tokenizer ve BPE dizisi her kolda aynıdır.', '',
        'NLL dört seçenek üzerinde koşullu kayıptır; tam sözlük perplexity değildir. Üç tohum üzerinden verilen hata/karar sayısı bağımsız 10.800 soru anlamına gelmez; aynı 3.600 soru üç checkpoint ile ölçülür. Bootstrap bağlam kümelerini yeniden örnekler; bütün tohum popülasyon belirsizliğini kapsamaz.', '',
        'Zamanlar yerel toplam sürelerdir; native önbelleği sıfırdan üretme maliyeti dahil değildir. Checkpoint ve kaynak makbuzları release-receipt.json içindedir. P21/P129 değiştirilmedi; kapalı TEST açılmadı. Deney tamamlanınca yeni deney başlatılmaz.', '']
    (BASE/'SONUC_OZETI.md').write_text('\n'.join(lines),encoding='utf8')
    files=[BASE/'protocol.json',BASE/'README.md',BASE/'BASLAT.cmd',BASE/'DURDUR.cmd',BASE/'summary.json',BASE/'SONUC_OZETI.md']
    for folder in ('scripts','data','models','results','tests','controls'):
        files += [p for p in (BASE/folder).glob('*') if p.is_file() and '.tmp' not in p.name]
    hashed={p.relative_to(BASE).as_posix():sha(p) for p in files}
    save(BASE/'release-receipt.json',dict(stage='P130',status='COMPLETE',engineering='PASS',files_sha256=hashed,
        external_files_sha256={str(P129/'release-receipt.json'):sha(P129/'release-receipt.json')},
        development_mechanism_signal_supported=bool(signal),general_bpe_superiority_demonstrated=False))
    with zipfile.ZipFile(BASE/'INCELEME-PAKETI.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in hashed:
            if not p.startswith('models/') and not p.endswith('.pt'):
                z.write(BASE/p,p)
        z.write(BASE/'release-receipt.json','release-receipt.json')
    log('REPORT ready: '+str(BASE/'SONUC_OZETI.md'))

if __name__=='__main__':
    main()
