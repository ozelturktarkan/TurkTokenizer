"""P160-R1: evaluate the pinned checkpoint, never enter an optimizer/training path."""
import json
import math
import shutil
import time
import traceback


def execute(out):
    from experiments.p160_tiny_selector.run import ROOT,BASE,read,save,digest,progress,structural_check,verify_preparation
    from experiments.p160_tiny_selector.resume_state import verify_resume,evaluation_rows
    start = time.monotonic()
    tick = lambda phase,**kw:progress(out,start,phase,**kw)
    try:
        config = structural_check()
        preparation = verify_preparation()
        parent,plan,steps,audit = verify_resume(ROOT,BASE,config)
        from stable_p21 import verify_lock
        lock = verify_lock()
        tick('verify_saved_checkpoint_no_retraining')
        copy_names = ['model.pt','train-sample.json','heldout-sample.json','probe-sample.json',
                      'split-audit.json','cost.json','vocabulary.json','steps.jsonl']
        for name in copy_names:
            shutil.copyfile(parent/name,out/name)
            assert digest(out/name)==plan['parent_files_sha256'][name]
        resume_info = {'parent_run':str(parent),'parent_files_sha256':plan['parent_files_sha256'],
                       'model_sha256':digest(out/'model.pt'),'new_training_steps':0,'new_cost_profile_steps':0,
                       'parent_gradient_magnitudes_available':False,
                       'restart_phase':'heldout_diagnostic_then_A2_and_DEV',
                       'partial_diagnostic_recomputed':True,'parent_run_modified':False}
        save(out/'resume.json',resume_info)
        save(out/'preregister.json',{'config':config,'preparation':preparation,
              'a1_contract_id':lock['a1_contract_id'],'assessment_kind':'REUSED_DEV',
              'resume':resume_info,'sealed_test_read':False})
        import numpy as np
        import torch
        from a23.runtime import Tokenizer
        baseline = Tokenizer()
        import scipy
        if not torch.cuda.is_available():
            raise RuntimeError('P160_CUDA_REQUIRED; no automatic CPU fallback')
        torch.set_num_threads(2)
        torch.backends.cudnn.benchmark = False
        device = torch.device('cuda:0')
        free,total = torch.cuda.mem_get_info(device)
        if free<768*2**20:
            raise RuntimeError('P160_GPU_FREE_MEMORY_BELOW_768_MIB')
        torch.cuda.set_per_process_memory_fraction(min(1.0,config['gpu_reserved_limit_mib']*2**20/total),device)
        torch.cuda.reset_peak_memory_stats(device)
        save(out/'environment.json',{'torch':str(torch.__version__),'numpy':np.__version__,
             'scipy':scipy.__version__,'gpu':torch.cuda.get_device_name(device),
             'cuda':torch.version.cuda,'precision':'float32','training_reused':True})
        train = read(out/'train-sample.json')
        heldout = read(out/'heldout-sample.json')
        probes = read(out/'probe-sample.json')
        vocab = read(out/'vocabulary.json')
        cost = read(out/'cost.json')
        times = [r['seconds'] for r in steps]
        actual_steps = len(steps)
        gradient_seen = None
        strata = {r['stratum'] for r in train}
        docs = {k:set(v) for k,v in audit['documents'].items()}
        tick('restore_same_CALIB_DEV_rows')
        cal,dev = evaluation_rows(ROOT,audit)
        sources = ['a23/runtime.py','a23/model_p160.py','experiments/p152_context_selector/model.py',
                   'experiments/p152_context_selector/encoding.py','experiments/p153_hard_selector/policy.py',
                   'experiments/p160_tiny_selector/model.py','experiments/p160_tiny_selector/policy.py']
        from a23.model_p160 import Scorer,load_gate
        from experiments.p160_tiny_selector.model import collate
        scorer = Scorer(out/'model.pt','cuda:0',base=baseline.scorer)
        parameters = sum(p.numel() for p in scorer.model.parameters())
        assert parameters==cost['parameters']==plan['checkpoint_inspection']['parameters']
        assert 200000<=parameters<=500000
        assert all(torch.isfinite(p).all().item() for p in scorer.model.parameters())
        sample = train[0]
        with torch.no_grad():
            delta = scorer.model.residual(collate([sample],device,vocab))[0,:len(sample['keys'])].cpu().tolist()
        replay = scorer.score(tuple(sample['words']),sample['index'],tuple(sample['keys']))
        assert max(abs(v-(b+d)) for v,b,d in zip(replay.total,sample['base_total'],delta))<2e-4
        from experiments.p160_tiny_selector.diagnostics import assess
        diagnostic = assess(heldout,probes,scorer,config,tick)
        save(out/'heldout-diagnostic.json',diagnostic)
        # Only a training diagnostic; it is not used for step count/model selection.
        train_report = {k: {'units': 0, 'p21_correct': 0, 'p160_correct': 0} for k in strata}
        for i in range(0, len(train), config['batch_size']):
            rows = train[i:i+config['batch_size']]
            old, new, active = scorer.score_many([(tuple(r['words']), r['index'], tuple(r['keys'])) for r in rows])
            for r, a, b in zip(rows, old, new):
                c = train_report[r['stratum']]
                c['units'] += 1
                c['p21_correct'] += r['keys'][max(range(len(r['keys'])), key=lambda j:(a.total[j], -j))] == r['gold_key']
                c['p160_correct'] += r['keys'][max(range(len(r['keys'])), key=lambda j:(b.total[j], -j))] == r['gold_key']
        save(out/'train-diagnostic.json', {'scope': 'TRAIN_ONLY_NOT_GAIN_EVIDENCE', 'strata': train_report})
        tick('load_existing_A1_candidate_cache')
        from training_controls.architecture_p21.data import load_provider
        provider = load_provider({r['raw'] for r in cal+dev})
        from experiments.p160_tiny_selector.evaluate import predict, save_rows, comparison
        new_cal, cal_counts = predict(cal, scorer, provider, baseline.codec, config, tick, 'predict_CALIB')
        save_rows(out/'calib-proposals.jsonl.gz', new_cal)
        tick('fit_scorer_specific_A2')
        from training_controls.architecture_p21.calibrate import train_fixed
        frequencies = read(ROOT/'results_architecture_p21/full-frequencies.json')
        anchor, gate_model = train_fixed(new_cal, frequencies, lambda d: 'fit' if d in docs['fit'] else 'threshold')
        gate_sources = sources + ['confidence_p21.py', 'training_controls/architecture_p21/gate_train.py',
                                'results_architecture_p21/full-frequencies.json', 'experiments/p160_tiny_selector/config.json']
        gate_model.update(version='P160-PAIRED-A2-1', scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
            dependencies_sha256={name: digest(ROOT/name) for name in gate_sources},
            scope='P160_FIXED_CALIB_NO_DEV_THRESHOLD_TUNING', score_is_calibrated_probability=False,
            statistical_population_precision_guarantee=False, production_promoted=False)
        save(out/'baseline-fit.json', anchor)
        save(out/'admission-model.json', gate_model)
        gate = load_gate(scorer, out)
        from training_controls.architecture_p21.calibrate import unit_summary
        support = {}
        for role in ['fit', 'threshold']:
            subset = [r for r in new_cal if r['document'] in docs[role]]
            support[role] = {'units': len(subset), 'changed_score_units': sum(r['p160_score_changed'] for r in subset),
                             'changed_score_documents': len({r['document'] for r in subset if r['p160_score_changed']}),
                             'summary': unit_summary(subset, gate_model, frequencies)}
        save(out/'calibration-support.json', {'scope': 'CALIB_IN_SAMPLE_FIT_OR_THRESHOLD_DIAGNOSTIC',
              'threshold': gate_model['threshold'], 'support': support, 'counts': cal_counts})
        # We do not read DEV outcomes to select steps, model, loss or threshold.
        new_dev, dev_counts = predict(dev, scorer, provider, baseline.codec, config, tick, 'predict_DEV_regression')
        save_rows(out/'dev-proposals.jsonl.gz', new_dev)
        report = comparison(dev, new_dev, baseline.gate, gate)
        save(out/'comparison.json', report)
        tick('runtime_and_pair_checks')
        checks = {'reused_checkpoint_hash_matches_parent': True,
                  'parent_training_completed_512_steps': True,
                  'checkpoint_score_parity': True,
                  'all_CALIB_DEV_cached_P21_decisions_replayed': True,
                  'document_disjoint_and_exact_context_overlap_audited': True,
                  'parent_training_check_provenance': 'Parent log reached diagnostic stage after hash-verified engine assertions; not reexecuted; gradient magnitudes unavailable'}
        # Live pipeline smoke checks: no draft labels, just path/byte preservation.
        experiment = Tokenizer(scorer, gate)
        for text in ['Çocuklar kitapları gördü.', 'ÖZGÜR BİR KİTAP ALDI.', 'Adres https://example.com ve sayı 42.']:
            result = experiment.analyze_sentence(text)
            assert experiment.decode(result['input_ids']) == text
            for span in result['spans']:
                if span['accepted_path']:
                    keys = {p['key'] for p in experiment.analyzer.candidates(span['raw'])['paths']}
                    assert span['accepted_path']['key'] in keys
        checks['live_lossless_and_existing_paths'] = True
        try:
            Tokenizer(scorer, baseline.gate)
        except ValueError as exc:
            assert str(exc) == 'A2_A3_MODEL_PAIR_MISMATCH'
        else:
            raise AssertionError('P160_WRONG_GATE_ACCEPTED')
        checks['old_A2_rejected'] = True
        # Check candidate permutation and batch/single inference within FP32 tolerance.
        w, i, k = tuple(sample['words']), sample['index'], tuple(sample['keys'])
        a = scorer.score(w, i, k)
        b = scorer.score(w, i, tuple(reversed(k)))
        assert all(math.isclose(x, y, abs_tol=2e-4, rel_tol=1e-4) for x, y in zip(a.total, reversed(b.total)))
        batched = scorer.score_many([(w, i, k), (w, i, k)])[1][0]
        assert all(math.isclose(x, y, abs_tol=2e-4, rel_tol=1e-4) for x, y in zip(a.total, batched.total))
        assert a.local == baseline.scorer.score(w, i, k).local
        checks['permutation_batch_parity_local_preserved'] = True
        verify_lock()
        verify_preparation()
        verify_resume(ROOT,BASE,config)
        save(out/'checks.json', checks)
        c = report['counts']
        result = {'state': 'COMPLETE', 'scope': report['scope'], 'run': str(out), 'production_changed': False,
             'a1_contract_id': lock['a1_contract_id'], 'a3_model_id': scorer.model_id, 'a2_model_id': gate.model_id,
             'a2_fitted': True, 'threshold': gate_model['threshold'], 'steps': actual_steps,
             'parameters':parameters,'cost':cost,'train_examples':len(train),
             'resumed_from':str(parent),'training_reused':True,'new_training_steps':0,
             'elapsed_scope':'THIS_EVALUATION_RESUME_PROCESS_ONLY',
             'cuda_peak_scope':'THIS_EVALUATION_RESUME_PROCESS_ONLY_NOT_PARENT_TRAINING',
             'heldout_diagnostic':diagnostic['summary'],
             'training_step_seconds': sum(times), 'elapsed_seconds': time.monotonic()-start,
             'cuda_peak_allocated_mib': torch.cuda.max_memory_allocated(device)/2**20,
             'cuda_peak_reserved_mib': torch.cuda.max_memory_reserved(device)/2**20,
             'train': train_report, 'counts': c, 'CALIB_scope_counts': cal_counts, 'DEV_scope_counts': dev_counts,
             'selection_net_gain': c.get('selection_gains', 0)-c.get('selection_losses', 0),
             'correct_accept_delta': c['p160_accepted_correct']-c['p21_accepted_correct'],
             'mismatch_accept_delta': c['p160_accepted_mismatch']-c['p21_accepted_mismatch'],
             'unknown_accept_delta': c['p160_accepted_unknown']-c['p21_accepted_unknown'],
             'checks': checks, 'gradient_seen': gradient_seen, 'sealed_test_read': False,
             'next_action': 'REVIEW_RESULTS_NO_AUTOMATIC_PROMOTION_OR_RETRAINING'}
        save(out/'result.json', result)
        save(BASE/'result.json', result)
        lines = ['# P160-R1 — Kayıtlı modelin değerlendirmesi tamamlandı', '', 'Yeniden kullanılan DEV/regresyon sonucu; bağımsız test değildir.', '',
                 f"Parametre: {parameters}; TRAIN: {len(train)}; adım: {actual_steps}. Kaynak tutarlılığı filtresi insan doğrulaması değildir.", '',
                 '| Ölçüm | P21 | P160 |', '|---|---:|---:|']
        for field in ['selected_correct', 'accepted_correct', 'accepted_mismatch', 'accepted_unknown', 'accepted']:
            lines.append(f"| {field} | {c['p21_'+field]} | {c['p160_'+field]} |")
        lines += ['', f"Payda: {c['units']} çalışma birimi. Tam yol seçim kazancı/kaybı: {c.get('selection_gains',0)}/{c.get('selection_losses',0)}.",
                  f"Eski doğru kabul kaybı: {c.get('lost_old_correct_accepts',0)}. Bilinen ama erişilemeyen doğru aday: {c.get('known_unreachable_reference',0)}.",
                  f"Yeni A2 eşiği: {gate_model['threshold']}. Eşik yoksa kabul verilmez; eşik gevşetilmedi.",
                  f"Bu devam koşusu: {result['elapsed_seconds']:.2f} sn; önceki koşunun eğitim adımları: {sum(times):.2f} sn. Yeni eğitim adımı: 0.",
                  f"Bu değerlendirme sürecindeki tepe PyTorch GPU belleği: {result['cuda_peak_allocated_mib']:.1f} MiB ayrılmış / {result['cuda_peak_reserved_mib']:.1f} MiB rezerve.", '',
                  'TRAIN tanısı kazanç kanıtı değildir. Doğru aday eksikliği seçici hatası sayılmaz. Sınır dışı girdiler P21 skoruyla değerlendirmede tutuldu; A2 yeniden fit edildiği için onların kabulü de değişebilir.', '',
                  'Ayrıntılar: comparison.json, split-audit.json, cost.json, heldout-diagnostic.json, calibration-support.json, checks.json. P21 korunur; otomatik terfi yok.']
        for path in [out/'SONUC.md', BASE/'SONUC.md']:
            path.write_text('\n'.join(lines)+'\n', encoding='utf8')
        names = ['resume.json','model.pt', 'admission-model.json', 'result.json', 'comparison.json', 'checks.json', 'split-audit.json',
                 'train-sample.json','heldout-sample.json','probe-sample.json','vocabulary.json','cost.json',
                 'heldout-diagnostic.json','calib-proposals.jsonl.gz','dev-proposals.jsonl.gz','steps.jsonl']
        save(out/'receipt.json', {'state': 'COMPLETE', 'preparation_sha256': digest(BASE/'preparation-receipt.json'),
             'outputs_sha256': {name: digest(out/name) for name in names}, 'production_changed': False})
        tick('complete', state='COMPLETE')
        return 0
    except BaseException as exc:
        traceback.print_exc()
        message = str(exc) or repr(exc)
        state = 'COST_LIMIT' if any(code in message for code in ('P160_COST_LIMIT','P160_TRAIN_TIME_LIMIT','P160_GPU_MEMORY_LIMIT')) else 'FAILED'
        tick('worker_stopped',state=state,error=message,error_type=type(exc).__name__)
        return 1
