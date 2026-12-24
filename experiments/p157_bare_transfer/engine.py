"""One local CPU fit, diagnostic-only ablations, paired A2 and full reused DEV."""
from collections import Counter
import json
import math
import time
import traceback


def execute(out):
    from experiments.p157_bare_transfer.run import ROOT,BASE,read,save,digest,progress,structural_check,verify_preparation
    start = time.monotonic()
    tick = lambda phase,**kw: progress(out,start,phase,**kw)
    try:
        config = structural_check()
        tick('verify_preparation_and_frozen_P21')
        preparation = verify_preparation()
        from stable_p21 import verify_lock
        lock = verify_lock()
        from experiments.p152_context_selector.run import verify_data
        verify_data()
        save(out/'preregister.json',{'config':config,'preparation':preparation,
            'a1_contract_id':lock['a1_contract_id'],'assessment_kind':'REUSED_DEVELOPMENT','sealed_test_read':False})
        # numpy before P21's legacy scipy paths; no torch or GPU initialization.
        import numpy as np
        from a23.runtime import Tokenizer
        baseline = Tokenizer()
        import scipy
        save(out/'environment.json',{'numpy':np.__version__,'scipy':scipy.__version__,
            'device':'CPU','gpu_used':False,'seed':config['seed'],'precision':'float64'})
        from experiments.p157_bare_transfer.data import prepare
        tick('prepare_source_labels_and_document_audit')
        train,heldout,probes,cal,dev,docs,audit = prepare(ROOT,config,tick)
        for name,value in [('train-sample',train),('heldout-bare-sample',heldout),('probe-sample',probes),('split-audit',audit)]:
            save(out/(name+'.json'),value)
        from experiments.p157_bare_transfer.model import fit,diagnostic
        tick('fit_bare_root_head_CPU')
        weights,fit_report = fit(train,config,tick)
        save(out/'fit.json',fit_report)
        with (out/'steps.jsonl').open('w',encoding='utf8') as stream:
            for step in fit_report['iterations']:
                stream.write(json.dumps(step)+'\n')
        support = {}
        for r in train:
            entry = support.setdefault(r['root'],{'noun':0,'propn':0,'documents':set()})
            entry['propn' if r['label'] else 'noun'] += 1
            entry['documents'].add(r['document'])
        support = {k:{**v,'documents':sorted(v['documents'])} for k,v in support.items()}
        assert '3.93' not in {d for v in support.values() for d in v['documents']}
        sources = ['a23/runtime.py','a23/model_p157.py','experiments/p157_bare_transfer/policy.py',
                   'experiments/p157_bare_transfer/config.json']
        checkpoint = out/'model.json'
        save(checkpoint,{'format':'P157-A3-1','config':config,'weights':weights,'root_support':support,
            'fit_documents':sorted({r['document'] for r in train}),
            'a1_contract_id':lock['a1_contract_id'],'base_model_id':baseline.scorer.model_id,
            'inference_sources_sha256':{n:digest(ROOT/n) for n in sources},
            'label_authority':'UNCHANGED_P21_BARE_GOLD_ROOT_POS','agent_review_labels_imported':False})
        save(out/'train-diagnostic.json',diagnostic(train,weights,set(support)))
        save(out/'heldout-bare-diagnostic.json',diagnostic(heldout,weights,set(support)))
        from a23.model_p157 import Scorer,load_gate
        from experiments.p157_bare_transfer.policy import bare_target,components
        scorer = Scorer(checkpoint,base=baseline.scorer)
        probe_report = []
        for r in probes:
            w,i,k = tuple(r['words']),r['index'],tuple(r['keys'])
            old = baseline.scorer.score(w,i,k)
            chosen = lambda s: min(range(len(k)),key=lambda j:(-s.total[j],k[j]))
            detail = {'id':r['id'],'unit':r['unit'],'document':r['document'],'raw':r['raw'],'text':r['text'],
                'gold_key':r['gold_key'],'review_classification':r['review_classification'],
                'agent_review_only':True,'eligible_as_training_label':False,'p21_key':k[chosen(old)],'ablations':{}}
            for mode in ('zero','full','root_only','context_only'):
                new,why = scorer.proposal(w,i,k,old,mode)
                if mode=='zero':
                    assert new==old
                detail['ablations'][mode] = {'selected_key':k[chosen(new)],'matches_source_reference':k[chosen(new)]==r['gold_key'],
                    'score_changed':new.total!=old.total,'in_scope':why is not None,'transfer':why}
            bare = bare_target(r)
            if bare:
                parts = components(weights,w,i,bare[0])
                detail['bare_head'] = {'root':bare[0],'source_label':bare[1],'components':parts,
                    'predicted_propn':sum(parts.values())>0,'fit_root_support':support.get(bare[0],{})}
            probe_report.append(detail)
        save(out/'transfer-probes.json',{'scope':'HELD_OUT_FROM_NEW_HEAD_BUT_REUSED_AGENT_REVIEW_DEVELOPMENT',
            'ablations':'Same fitted weights; score-only diagnostics, no ablation A2 or acceptance claim',
            'reference_warning':'Suspect source references are listed, never pooled as clean gains','rows':probe_report})
        tick('load_existing_A1_candidate_cache')
        from training_controls.architecture_p21.data import load_provider
        provider = load_provider({r['raw'] for r in cal+dev})
        from experiments.p157_bare_transfer.evaluate import predict,save_rows,comparison
        new_cal,cal_counts = predict(cal,scorer,provider,baseline.codec,config,tick,'predict_CALIB')
        save_rows(out/'calib-proposals.jsonl.gz',new_cal)
        tick('fit_scorer_specific_A2')
        from training_controls.architecture_p21.calibrate import train_fixed,unit_summary
        frequencies = read(ROOT/'results_architecture_p21/full-frequencies.json')
        anchor,gate_model = train_fixed(new_cal,frequencies,lambda d:'fit' if d in docs['fit'] else 'threshold')
        gate_sources = sources+['confidence_p21.py','training_controls/architecture_p21/gate_train.py',
            'training_controls/architecture_p21/calibrate.py','results_architecture_p21/full-frequencies.json']
        gate_model.update(version='P157-PAIRED-A2-1',scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
            dependencies_sha256={n:digest(ROOT/n) for n in gate_sources},scope='FIXED_CALIB_NO_DEV_TUNING',
            score_is_calibrated_probability=False,statistical_population_precision_guarantee=False,production_promoted=False)
        save(out/'baseline-fit.json',anchor); save(out/'admission-model.json',gate_model)
        gate = load_gate(scorer,out)
        calibration = {}
        for role in ('fit','threshold'):
            rows = [r for r in new_cal if r['document'] in docs[role]]
            calibration[role] = {'units':len(rows),'changed_score_units':sum(r['p157_score_changed'] for r in rows),
                'changed_score_documents':len({r['document'] for r in rows if r['p157_score_changed']}),
                'summary':unit_summary(rows,gate_model,frequencies)}
        save(out/'calibration-support.json',{'threshold':gate_model['threshold'],'support':calibration,'counts':cal_counts})
        new_dev,dev_counts = predict(dev,scorer,provider,baseline.codec,config,tick,'predict_DEV_regression')
        save_rows(out/'dev-proposals.jsonl.gz',new_dev)
        report = comparison(dev,new_dev,baseline.gate,gate)
        save(out/'comparison.json',report)
        # Score-only ablation on ALL in-scope DEV units, with fixed denominator.
        # No extra fitting, no per-ablation gate and no selecting the best arm.
        tick('score_only_ablation_diagnostics')
        ablations = {mode:Counter(units=len(dev)) for mode in ('zero','root_only','context_only','full')}
        from context_p21 import prepare_text
        for old_row,new_row in zip(dev,new_dev,strict=True):
            if not new_row['p157_in_scope']:
                for c in ablations.values():
                    c['unchanged_outside_scope']+=1; c['selected_correct']+=old_row['correct']
                continue
            ctx = prepare_text(old_row['text']); unit=ctx.units[old_row['unit']]
            words,index = tuple(ctx.words(unit)),unit.index
            keys = tuple(sorted({p['key'] for p in provider.candidates(old_row['raw'])['paths']}))
            old = baseline.scorer.score(words,index,keys)
            for mode,c in ablations.items():
                new,_ = scorer.proposal(words,index,keys,old,mode)
                selected = keys[min(range(len(keys)),key=lambda j:(-new.total[j],keys[j]))]
                correct = selected==old_row['gold_key']
                if mode=='full':
                    assert correct==new_row['correct']
                if mode=='zero':
                    assert new==old and correct==old_row['correct']
                c['in_scope']+=1; c['selected_correct']+=correct
                c['gains']+=bool(old_row['reachable'] and not old_row['correct'] and correct)
                c['losses']+=bool(old_row['reachable'] and old_row['correct'] and not correct)
        save(out/'score-only-ablations.json',{'scope':'REUSED_DEV_NO_ACCEPTANCE_OR_MODEL_SELECTION_CLAIM',
            'note':'Root/context removal uses same fitted weights; diagnostic, not separately trained baselines',
            'counts':{k:dict(v) for k,v in ablations.items()}})
        tick('runtime_contract_checks')
        checks = {'exact_root_ordered_chain_final_pos_pair_guard':True,'zero_ablation_P21_parity':True,
            'new_head_document_and_exact_content_isolation':True,'cached_P21_CALIB_DEV_replay':True,
            'source_labels_unchanged_no_agent_labels':True,'paired_A2_fitted':True}
        experiment = Tokenizer(scorer,gate)
        for text in ['Selanikli milletvekilleri geldi.','Duygulu bir ses duyuldu.','Adres https://example.com ve sayı 42.']:
            result = experiment.analyze_sentence(text)
            assert experiment.decode(result['input_ids'])==text
            for span in result['spans']:
                if span['accepted_path']:
                    assert span['accepted_path']['key'] in {p['key'] for p in experiment.analyzer.candidates(span['raw'])['paths']}
        checks['live_lossless_existing_paths']=True
        try:
            Tokenizer(scorer,baseline.gate)
        except ValueError as exc:
            assert str(exc)=='A2_A3_MODEL_PAIR_MISMATCH'
        else:
            raise AssertionError('P157_OLD_GATE_ACCEPTED')
        checks['old_A2_rejected']=True
        for r in probes:
            w,i,k=tuple(r['words']),r['index'],tuple(r['keys'])
            a=scorer.score(w,i,k); b=scorer.score(w,i,tuple(reversed(k)))
            assert all(math.isclose(x,y,abs_tol=1e-8,rel_tol=1e-8) for x,y in zip(a.total,reversed(b.total)))
            assert a.local==baseline.scorer.score(w,i,k).local
        checks['permutation_local_preservation']=True
        verify_lock(); verify_preparation()
        checks['frozen_sources_reverified']=True
        save(out/'checks.json',checks)
        c=report['counts']
        result={'state':'COMPLETE','run':str(out),'scope':'REUSED_DEVELOPMENT_SOURCE_LABEL_PILOT',
            'a1_contract_id':lock['a1_contract_id'],'a3_model_id':scorer.model_id,'a2_model_id':gate.model_id,
            'a2_fitted':True,'threshold':gate_model['threshold'],'elapsed_seconds':time.monotonic()-start,
            'training_seconds':fit_report['seconds'],'optimizer_iterations':len(fit_report['iterations']),
            'parameters':fit_report['parameters'],'device':'CPU','gpu_used':False,'gpu_memory_allocated_by_pilot_mib':0,
            'counts':c,'CALIB_scope_counts':cal_counts,'DEV_scope_counts':dev_counts,
            'selection_net_gain':c.get('selection_gains',0)-c.get('selection_losses',0),
            'correct_accept_delta':c['p157_accepted_correct']-c['p21_accepted_correct'],
            'mismatch_accept_delta':c['p157_accepted_mismatch']-c['p21_accepted_mismatch'],
            'checks':checks,'sealed_test_read':False,'production_changed':False,
            'next_action':'REVIEW_NO_AUTO_PROMOTION_OR_REPEAT'}
        save(out/'result.json',result); save(BASE/'result.json',result)
        lines=['# P157 — Yalın kök aktarım pilotu tamamlandı','','Kaynak etiketli, yeniden kullanılan geliştirme ölçümü; bağımsız test veya insan doğruluğu değildir.','',
            '| Ölçüm | P21 | P157 |','|---|---:|---:|']
        for field in ('selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted'):
            lines.append(f"| {field} | {c['p21_'+field]} | {c['p157_'+field]} |")
        lines += ['',f"Payda {c['units']}; seçim kazancı/kaybı {c.get('selection_gains',0)}/{c.get('selection_losses',0)}.",
            f"Eski doğru kabul kaybı {c.get('lost_old_correct_accepts',0)}; A3 skoru aynı kaldığı halde kayıp {c.get('lost_correct_accepts_with_unchanged_A3_scores',0)}.",
            f"Toplam {result['elapsed_seconds']:.2f} sn; başlık eğitimi {fit_report['seconds']:.2f} sn; CPU, GPU kullanılmadı.",
            f"A2 eşik {gate_model['threshold']}; eşik yoksa kabul yok, gevşetme yok.",'',
            'Selanikli ve karşı örnekler: transfer-probes.json. Yalın görev: heldout-bare-diagnostic.json. Kök/bağlam/sıfır karşılaştırması: score-only-ablations.json.',
            'Şüpheli referanslar temiz kazanç diye birleştirilmez. P21 daha önce bu TRAIN belgelerini gördü; belge ayrımı yalnız yeni başlık içindir.',
            'ORIGINAL kaynak etiketi hatasızlık anlamına gelmez. Ekli çiftlerde seyrek pozitif destek nedeniyle genelleme iddiası kurulmaz. P21 seçimi değişmedi.']
        for path in (out/'SONUC.md',BASE/'SONUC.md'):
            path.write_text('\n'.join(lines)+'\n',encoding='utf8')
        names=['model.json','admission-model.json','result.json','comparison.json','checks.json','split-audit.json',
            'train-sample.json','heldout-bare-sample.json','transfer-probes.json','score-only-ablations.json',
            'calib-proposals.jsonl.gz','dev-proposals.jsonl.gz','fit.json','steps.jsonl']
        save(out/'receipt.json',{'state':'COMPLETE','preparation_sha256':digest(BASE/'preparation-receipt.json'),
            'outputs_sha256':{n:digest(out/n) for n in names},'production_changed':False})
        tick('complete',state='COMPLETE')
        return 0
    except BaseException as exc:
        traceback.print_exc()
        tick('worker_failed',state='FAILED',error=str(exc) or repr(exc),error_type=type(exc).__name__)
        return 1
