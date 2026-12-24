"""One offline, user-run ID selector; paired A2 only after checkpoint selection."""
from collections import Counter
import math
import time
import traceback

INFERENCE_SOURCES = [
    'a23/runtime.py','a23/model_p162.py','experiments/p162_id_selector/model.py',
    'experiments/p162_id_selector/policy.py','experiments/p162_id_selector/packing.py','experiments/p160_tiny_selector/policy.py',
    'experiments/p152_context_selector/encoding.py','experiments/p153_hard_selector/policy.py']


def diagnostic(rows, scorer, config, progress, label):
    counts = Counter(units=len(rows),p21_correct=0,p162_correct=0,gains=0,losses=0,in_scope=0)
    details = []
    for start in range(0,len(rows),config['batch_size']):
        part = rows[start:start+config['batch_size']]
        old,new,active = scorer.score_many([(tuple(r['words']),r['index'],tuple(r['keys'])) for r in part])
        for j,(r,a,b) in enumerate(zip(part,old,new)):
            pick = lambda s:r['keys'][max(range(len(r['keys'])),key=lambda k:(s.total[k],-k))]
            x,y = pick(a),pick(b)
            ca,cb = x==r['gold_key'],y==r['gold_key']
            counts['p21_correct'] += ca
            counts['p162_correct'] += cb
            counts['gains'] += cb and not ca
            counts['losses'] += ca and not cb
            counts['in_scope'] += j in active
            details.append({'id':r['id'],'unit':r['unit'],'raw':r['raw'],'text':r['text'],
                            'gold_key':r['gold_key'],'old_key':x,'new_key':y,'in_scope':j in active,
                            'classification':r.get('review_classification'),'eligible_as_training_label':False})
        progress(label,done=start+len(part),total=len(rows))
    return {'counts':dict(counts),'rows':details,'metrics':'SOURCE_REFERENCE_AGREEMENT_NOT_HUMAN_GOLD'}


def execute(out):
    from experiments.p162_id_selector.run import ROOT,BASE,read,save,digest,progress,structural_check,verify_preparation
    started = time.monotonic()
    tick = lambda phase,**kw:progress(out,started,phase,**kw)
    try:
        config = structural_check()
        tick('verify_sources_and_frozen_P21')
        preparation = verify_preparation()
        from stable_p21 import verify_lock
        lock = verify_lock()
        from experiments.p152_context_selector.run import verify_data
        verify_data()
        save(out/'preregister.json',{'config':config,'preparation_sha256':digest(BASE/'preparation-receipt.json'),
             'a1_contract_id':lock['a1_contract_id'],'sealed_test_read':False,'assessment_kind':'REUSED_DEV'})
        tick('load_local_CUDA_no_download')
        import torch
        from a23.runtime import Tokenizer
        baseline = Tokenizer()
        if not torch.cuda.is_available():
            raise RuntimeError('P162_CUDA_REQUIRED; no CPU training fallback')
        torch.set_num_threads(2)
        torch.backends.cudnn.benchmark = False
        device = torch.device('cuda:0')
        free,total = torch.cuda.mem_get_info(device)
        if free < 768*2**20:
            raise RuntimeError('P162_GPU_FREE_MEMORY_BELOW_768_MIB')
        torch.cuda.set_per_process_memory_fraction(min(1,config['gpu_reserved_limit_mib']*2**20/total),device)
        save(out/'environment.json',{'torch':str(torch.__version__),'cuda':torch.version.cuda,
             'gpu':torch.cuda.get_device_name(device),'precision':'float32','seed':config['seed']})
        from experiments.p162_id_selector.data import prepare
        train,validation,probes,cal,dev,docs,audit = prepare(ROOT,config,tick)
        save(out/'split-audit.json',audit)
        # Provider is frozen A1; source labels are never passed into its calls.
        from training_controls.architecture_p21.data import load_provider
        wanted = {w for r in train+validation+probes for w in r['words']}|{r['raw'] for r in cal+dev}
        tick('load_frozen_candidate_cache',words=len(wanted))
        provider = load_provider(wanted)
        from experiments.p162_id_selector.reuse_dataset import restore
        train,validation,vocab,cache,manifest = restore(ROOT,BASE,train,validation,audit,out,tick,save)
        payload = {'format':'P162-A3-1','config':config,'vocabulary':vocab,'a1_contract_id':lock['a1_contract_id'],
                   'base_model_id':baseline.scorer.model_id,
                   'inference_sources_sha256':{name:digest(ROOT/name) for name in INFERENCE_SOURCES}}
        from experiments.p162_id_selector.train import fit,measure
        cost,training = fit(train,validation,config,vocab,device,out,payload,save,tick)
        from a23.model_p162 import Scorer,load_gate
        scorer = Scorer(out/'model.pt','cuda:0',base=baseline.scorer,provider=provider)
        scorer.context_cache.update(cache)
        # Verify the selected file really reproduces its saved validation measure.
        measured = measure(scorer.model,validation,config,device)
        chosen = training['selected']
        assert measured['correct'] == chosen['correct']
        assert math.isclose(measured['loss'],chosen['validation_loss'],rel_tol=1e-5,abs_tol=1e-6)
        diag = {'validation_scope':'CHECKPOINT_SELECTION_DATA_NOT_INDEPENDENT_TEST',
                'validation':diagnostic(validation,scorer,config,tick,'diagnostic_selected_validation'),
                'review_probes':diagnostic(probes,scorer,config,tick,'diagnostic_reserved_review_probes')}
        save(out/'diagnostics.json',diag)
        from experiments.p162_id_selector.evaluate import predict,save_rows,comparison
        new_cal,cal_counts = predict(cal,scorer,provider,baseline.codec,config,tick,'predict_CALIB')
        save_rows(out/'calib-proposals.jsonl.gz',new_cal)
        tick('fit_A2_for_selected_checkpoint_only')
        from training_controls.architecture_p21.calibrate import train_fixed,unit_summary
        frequencies = read(ROOT/'results_architecture_p21/full-frequencies.json')
        anchor,gate_model = train_fixed(new_cal,frequencies,lambda d:'fit' if d in docs['fit'] else 'threshold')
        dependencies = INFERENCE_SOURCES+['confidence_p21.py','training_controls/architecture_p21/gate_train.py',
                                         'results_architecture_p21/full-frequencies.json','experiments/p162_id_selector/config.json']
        gate_model.update(version='P162-PAIRED-A2-1',scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
             dependencies_sha256={name:digest(ROOT/name) for name in dependencies},
             scope='FIXED_CALIB_AFTER_CHECKPOINT_SELECTION_NO_DEV_TUNING',score_is_calibrated_probability=False,
             statistical_population_precision_guarantee=False,production_promoted=False)
        save(out/'baseline-fit.json',anchor)
        save(out/'admission-model.json',gate_model)
        gate = load_gate(scorer,out)
        support = {}
        for role in ('fit','threshold'):
            subset = [r for r in new_cal if r['document'] in docs[role]]
            support[role] = {'units':len(subset),'changed_score_units':sum(r['p162_score_changed'] for r in subset),
                             'summary':unit_summary(subset,gate_model,frequencies)}
        save(out/'calibration-support.json',{'threshold':gate_model['threshold'],'support':support,'counts':cal_counts})
        new_dev,dev_counts = predict(dev,scorer,provider,baseline.codec,config,tick,'predict_DEV_regression')
        save_rows(out/'dev-proposals.jsonl.gz',new_dev)
        report = comparison(dev,new_dev,baseline.gate,gate)
        save(out/'comparison.json',report)
        tick('runtime_and_checkpoint_controls')
        experiment = Tokenizer(scorer,gate)
        for text in ('Çocuklar kitapları gördü.','ÖZGÜR BİR KİTAP ALDI.','Adres https://example.com ve sayı 42.'):
            answer = experiment.analyze_sentence(text)
            assert experiment.decode(answer['input_ids']) == text
            for span in answer['spans']:
                if span['accepted_path']:
                    assert span['accepted_path']['key'] in {p['key'] for p in experiment.analyzer.candidates(span['raw'])['paths']}
        try:
            Tokenizer(scorer,baseline.gate)
        except ValueError as exc:
            assert str(exc)=='A2_A3_MODEL_PAIR_MISMATCH'
        else:
            raise AssertionError('P162_WRONG_A2_ACCEPTED')
        r = validation[0]
        w,i,k = tuple(r['words']),r['index'],tuple(r['keys'])
        a = scorer.score(w,i,k)
        reverse = scorer.score(w,i,tuple(reversed(k)))
        batch = scorer.score_many([(w,i,k),(w,i,k)])[1]
        assert all(math.isclose(x,y,abs_tol=2e-4,rel_tol=1e-4) for x,y in zip(a.total,reversed(reverse.total)))
        assert all(math.isclose(x,y,abs_tol=2e-4,rel_tol=1e-4) for x,y in zip(a.total,batch[0].total))
        from experiments.p162_id_selector.model import collate
        with torch.no_grad():
            raw = scorer.model(collate([r],device))[0,:len(k)].cpu().tolist()
        assert all(math.isclose(x,y,abs_tol=2e-4,rel_tol=1e-4) for x,y in zip(a.total,raw))
        checks = {'selected_checkpoint_validation_reproduced':True,'lossless_existing_paths':True,
                  'paired_A2_old_gate_rejected':True,'candidate_permutation_and_batch_parity':True,
                  'neural_total_has_no_P21_score_addition':True,'no_gold_in_encoded_input':True,
                  'all_encoder_gradient_controls':True,'P21_lock_verified':True,'sealed_test_read':False}
        verify_lock()
        verify_preparation()
        save(out/'checks.json',checks)
        c = report['counts']
        result = {'state':'COMPLETE','scope':report['scope'],'run':str(out),'production_changed':False,
                  'a1_contract_id':lock['a1_contract_id'],'a3_model_id':scorer.model_id,'a2_model_id':gate.model_id,
                  'a2_fitted':True,'threshold':gate_model['threshold'],'training':training,'cost':cost,
                  'train_examples':len(train),'validation_examples':len(validation),'dataset':manifest,
                  'parameters':training['parameters'],'counts':c,
                  'selection_net_gain':c.get('selection_gains',0)-c.get('selection_losses',0),
                  'correct_accept_delta':c['p162_accepted_correct']-c['p21_accepted_correct'],
                  'mismatch_accept_delta':c['p162_accepted_mismatch']-c['p21_accepted_mismatch'],
                  'CALIB_scope_counts':cal_counts,'DEV_scope_counts':dev_counts,
                  'fallback_counts_all_diagnostics_and_evaluations':dict(scorer.fallback_counts),
                  'elapsed_seconds':time.monotonic()-started,
                  'cuda_peak_allocated_mib':torch.cuda.max_memory_allocated(device)/2**20,
                  'cuda_peak_reserved_mib':torch.cuda.max_memory_reserved(device)/2**20,
                  'checks':checks,'next_action':'REVIEW_ONLY_NO_AUTOMATIC_PROMOTION'}
        save(out/'result.json',result)
        save(BASE/'result.json',result)
        lines = ['# P162 — Mikro ID seçici pilotu tamamlandı','','Kaynak referansıyla uyum; bağımsız insan doğruluğu değildir.','',
                 f"Model: {training['parameters']} parametre. TRAIN: {len(train)}, doğrulama: {len(validation)}.",
                 f"Tam epoch: {training['epochs_completed']}; seçilen epoch: {chosen['epoch']}; durma: {training['stop_reason']}.",
                 f"Seçilen kayıp oranı: {chosen['ratio']:.4f}. Checkpoint: {training['selected_checkpoint']}.",'',
                 '| Ölçüm | P21 | P162 |','|---|---:|---:|']
        for f in ('selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted'):
            lines.append(f"| {f} | {c['p21_'+f]} | {c['p162_'+f]} |")
        lines += ['',f"Kazanç/kayıp: {c.get('selection_gains',0)}/{c.get('selection_losses',0)}; payda: {c['units']}.",
                  f"Süre: {result['elapsed_seconds']:.1f} sn. GPU: {result['cuda_peak_allocated_mib']:.1f} MiB ayrılmış / {result['cuda_peak_reserved_mib']:.1f} MiB rezerve.",
                  'P21, fiziksel ID’ler, BPE ve eski etiketler korundu. Yeni A2 yalnız seçilen modele bağlı.',
                  'Bilinmeyen hedef kök/ek veya sınır aşımı tüm örneği P21 puanına döndürür; A2 nedeniyle kabulü yine değişebilir.',
                  'Doğrulama checkpoint seçiminde kullanıldı; bağımsız test değildir. Üç TRAIN görev görünümü tek kaynaktan gelir.',
                  'Ayrıntılar: epochs.json, dataset-manifest.json, diagnostics.json, comparison.json, checks.json.']
        for path in (out/'SONUC.md',BASE/'SONUC.md'):
            path.write_text('\n'.join(lines)+'\n',encoding='utf8')
        names = [p.name for p in out.iterdir() if p.is_file() and p.suffix in ('.json','.pt','.gz') and p.name!='status.json']
        save(out/'receipt.json',{'state':'COMPLETE','preparation_sha256':digest(BASE/'preparation-receipt.json'),
             'outputs_sha256':{name:digest(out/name) for name in names},'production_changed':False})
        tick('complete',state='COMPLETE')
        return 0
    except BaseException as exc:
        message = str(exc) or repr(exc)
        state = 'COST_LIMIT' if any(x in message for x in ('P162_COST_LIMIT','P162_GPU_MEMORY_LIMIT')) else 'FAILED'
        if state == 'COST_LIMIT':
            result = {'state':state,'error':message,'run':str(out),'elapsed_seconds':time.monotonic()-started,
                      'actual_training_started':False if 'P162_COST_LIMIT' in message else None,
                      'a2_fitted':False,'metrics':None,'production_changed':False,
                      'cost':read(out/'cost.json') if (out/'cost.json').exists() else None}
            save(out/'result.json',result)
            save(BASE/'result.json',result)
            report = '# P162-R1 — Bütçe koruması durdurdu\n\n'+message+'\n\nBu bir başarı/başarısızlık ölçümü değildir. cost.json ve run.log korunur; otomatik tekrar yok.\n'
            for path in (out/'SONUC.md',BASE/'SONUC.md'):
                path.write_text(report,encoding='utf8')
            tick('budget_stopped',state=state,error=message)
            return 2
        traceback.print_exc()
        tick('worker_stopped',state=state,error=message,error_type=type(exc).__name__)
        return 1
