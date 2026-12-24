"""One user-run 128-step A3 + fixed A2 fit/threshold + reused DEV assessment."""
import json
import math
import random
import time
import traceback


def execute(out):
    from experiments.p153_hard_selector.run import ROOT, BASE, read, save, digest, progress, structural_check, verify_preparation
    start = time.monotonic()
    tick = lambda phase, **kw: progress(out, start, phase, **kw)
    try:
        config = structural_check()
        tick('verify_sources_and_frozen_P21')
        preparation = verify_preparation()
        from stable_p21 import verify_lock
        lock = verify_lock()
        from experiments.p152_context_selector.run import verify_data
        verify_data()
        frozen = read(ROOT/'results_architecture_p21/experiment-freeze.json')['artifact_sha256']
        for relative in ['native-trained/matrix-split.npz', 'native-trained/training-labels.npz']:
            expected = next(v for k, v in frozen.items() if k.replace('\\', '/') == relative)
            assert digest(ROOT/'results_architecture_p21'/relative) == expected
        save(out/'preregister.json', {'config': config, 'preparation': preparation,
             'a1_contract_id': lock['a1_contract_id'], 'assessment_kind': 'REUSED_DEV', 'sealed_test_read': False})
        tick('load_local_cuda_and_dependencies')
        import numpy as np
        import torch
        # Import P21 before scipy so the existing local scipy dependency is found.
        from a23.runtime import Tokenizer, checked_ranker
        baseline = Tokenizer()
        import scipy
        if not torch.cuda.is_available():
            raise RuntimeError('P153_CUDA_REQUIRED; CPU egitimine gecilmedi.')
        torch.set_num_threads(2)
        torch.manual_seed(config['seed'])
        torch.cuda.manual_seed_all(config['seed'])
        torch.backends.cudnn.benchmark = False
        device = torch.device('cuda:0')
        save(out/'environment.json', {'torch': str(torch.__version__), 'numpy': np.__version__,
             'scipy': scipy.__version__, 'gpu': torch.cuda.get_device_name(device),
             'cuda': torch.version.cuda, 'precision': 'float32', 'seed': config['seed']})
        from experiments.p153_hard_selector.data import split_audit, mine
        cal, dev, docs, shared, audit = split_audit(ROOT, tick)
        save(out/'split-audit.json', audit)
        train, mining = mine(ROOT, config, shared, baseline.scorer, tick)
        save(out/'train-sample.json', train)
        save(out/'mining.json', mining)
        assert {r['document'] for r in train} <= docs['train']
        from experiments.p152_context_selector.model import ContextSelector, collate
        model = ContextSelector(config['model']).to(device)
        optimizer = torch.optim.AdamW(model.parameters(), lr=config['learning_rate'], weight_decay=0.01)
        torch.cuda.reset_peak_memory_stats(device)
        strata = {kind: [r for r in train if r['stratum'] == kind] for kind in ['hard', 'ordinary']}
        rng = random.Random(config['seed'])
        gradient_seen = {'word_encoder': 0.0, 'context_encoder': 0.0, 'path_encoder': 0.0}
        batch = collate(train[:config['batch_size']], device)
        with torch.no_grad():
            assert torch.count_nonzero(model.residual(batch)).item() == 0
        del batch
        tick('train_single_128_step_model')
        times = []
        for step in range(config['steps']):
            picked = rng.sample(strata['hard'], config['hard_per_batch']) + rng.sample(strata['ordinary'], config['batch_size']-config['hard_per_batch'])
            rng.shuffle(picked)
            torch.cuda.synchronize(device)
            before = time.monotonic()
            batch = collate(picked, device)
            model.train()
            optimizer.zero_grad(set_to_none=True)
            logits = model(batch)
            loss = torch.nn.functional.cross_entropy(logits, batch['gold'])
            if not torch.isfinite(loss):
                raise ValueError('P153_NONFINITE_LOSS')
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            if step < 4 or (step+1) % 16 == 0:
                for name in gradient_seen:
                    value = sum(float(p.grad.detach().abs().sum()) for p in getattr(model, name).parameters() if p.grad is not None)
                    gradient_seen[name] = max(gradient_seen[name], value)
            optimizer.step()
            torch.cuda.synchronize(device)
            duration = time.monotonic()-before
            times.append(duration)
            with (out/'steps.jsonl').open('a', encoding='utf8') as stream:
                stream.write(json.dumps({'step': step+1, 'seconds': duration, 'loss': float(loss.detach()),
                                        'gradient_norm': float(norm)})+'\n')
            if (step+1) % 8 == 0:
                tick('train_single_128_step_model', step=step+1, total=config['steps'], loss=float(loss.detach()))
        assert all(v > 0 for v in gradient_seen.values()), gradient_seen
        del optimizer, batch, logits, loss
        model.eval()
        sources = ['a23/runtime.py', 'a23/model_p153.py', 'experiments/p152_context_selector/model.py',
                   'experiments/p152_context_selector/encoding.py', 'experiments/p153_hard_selector/policy.py']
        checkpoint = out/'model.pt'
        torch.save({'format': 'P153-A3-1', 'config': config,
             'state_dict': {k: v.detach().cpu() for k, v in model.state_dict().items()},
             'a1_contract_id': lock['a1_contract_id'], 'base_model_id': baseline.scorer.model_id,
             'inference_sources_sha256': {name: digest(ROOT/name) for name in sources}}, checkpoint)
        from a23.model_p153 import Scorer, load_gate
        scorer = Scorer(checkpoint, 'cuda:0', base=baseline.scorer)
        sample = train[0]
        with torch.no_grad():
            delta = model.residual(collate([sample], device))[0, :len(sample['keys'])].cpu().tolist()
        replay = scorer.score(tuple(sample['words']), sample['index'], tuple(sample['keys']))
        assert max(abs(v-(b+d)) for v, b, d in zip(replay.total, sample['base_total'], delta)) < 2e-4
        del model
        # Only a training diagnostic; it is not used for step count/model selection.
        train_report = {k: {'units': 0, 'p21_correct': 0, 'p153_correct': 0} for k in strata}
        for i in range(0, len(train), config['batch_size']):
            rows = train[i:i+config['batch_size']]
            old, new, active = scorer.score_many([(tuple(r['words']), r['index'], tuple(r['keys'])) for r in rows])
            for r, a, b in zip(rows, old, new):
                c = train_report[r['stratum']]
                c['units'] += 1
                c['p21_correct'] += r['keys'][max(range(len(r['keys'])), key=lambda j:(a.total[j], -j))] == r['gold_key']
                c['p153_correct'] += r['keys'][max(range(len(r['keys'])), key=lambda j:(b.total[j], -j))] == r['gold_key']
        save(out/'train-diagnostic.json', {'scope': 'TRAIN_ONLY_NOT_GAIN_EVIDENCE', 'strata': train_report})
        tick('load_existing_A1_candidate_cache')
        from training_controls.architecture_p21.data import load_provider
        provider = load_provider({r['raw'] for r in cal+dev})
        from experiments.p153_hard_selector.evaluate import predict, save_rows, comparison
        new_cal, cal_counts = predict(cal, scorer, provider, baseline.codec, config, tick, 'predict_CALIB')
        save_rows(out/'calib-proposals.jsonl.gz', new_cal)
        tick('fit_scorer_specific_A2')
        from training_controls.architecture_p21.calibrate import train_fixed
        frequencies = read(ROOT/'results_architecture_p21/full-frequencies.json')
        anchor, gate_model = train_fixed(new_cal, frequencies, lambda d: 'fit' if d in docs['fit'] else 'threshold')
        gate_sources = sources + ['confidence_p21.py', 'training_controls/architecture_p21/gate_train.py',
                                'results_architecture_p21/full-frequencies.json', 'experiments/p153_hard_selector/config.json']
        gate_model.update(version='P153-PAIRED-A2-1', scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
            dependencies_sha256={name: digest(ROOT/name) for name in gate_sources},
            scope='P153_FIXED_CALIB_NO_DEV_THRESHOLD_TUNING', score_is_calibrated_probability=False,
            statistical_population_precision_guarantee=False, production_promoted=False)
        save(out/'baseline-fit.json', anchor)
        save(out/'admission-model.json', gate_model)
        gate = load_gate(scorer, out)
        from training_controls.architecture_p21.calibrate import unit_summary
        support = {}
        for role in ['fit', 'threshold']:
            subset = [r for r in new_cal if r['document'] in docs[role]]
            support[role] = {'units': len(subset), 'changed_score_units': sum(r['p153_score_changed'] for r in subset),
                             'changed_score_documents': len({r['document'] for r in subset if r['p153_score_changed']}),
                             'summary': unit_summary(subset, gate_model, frequencies)}
        save(out/'calibration-support.json', {'scope': 'CALIB_IN_SAMPLE_FIT_OR_THRESHOLD_DIAGNOSTIC',
              'threshold': gate_model['threshold'], 'support': support, 'counts': cal_counts})
        # We do not read DEV outcomes to select steps, model, loss or threshold.
        new_dev, dev_counts = predict(dev, scorer, provider, baseline.codec, config, tick, 'predict_DEV_regression')
        save_rows(out/'dev-proposals.jsonl.gz', new_dev)
        report = comparison(dev, new_dev, baseline.gate, gate)
        save(out/'comparison.json', report)
        tick('runtime_and_pair_checks')
        checks = {'zero_residual_initialization': True, 'all_three_encoders_receive_gradients': True,
                  'checkpoint_score_parity': True, 'all_CALIB_DEV_cached_P21_decisions_replayed': True,
                  'document_disjoint_and_exact_context_overlap_audited': True}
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
            raise AssertionError('P153_WRONG_GATE_ACCEPTED')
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
        save(out/'checks.json', checks)
        c = report['counts']
        result = {'state': 'COMPLETE', 'scope': report['scope'], 'run': str(out), 'production_changed': False,
             'a1_contract_id': lock['a1_contract_id'], 'a3_model_id': scorer.model_id, 'a2_model_id': gate.model_id,
             'a2_fitted': True, 'threshold': gate_model['threshold'], 'steps': config['steps'],
             'training_step_seconds': sum(times), 'elapsed_seconds': time.monotonic()-start,
             'cuda_peak_allocated_mib': torch.cuda.max_memory_allocated(device)/2**20,
             'cuda_peak_reserved_mib': torch.cuda.max_memory_reserved(device)/2**20,
             'train': train_report, 'counts': c, 'CALIB_scope_counts': cal_counts, 'DEV_scope_counts': dev_counts,
             'selection_net_gain': c.get('selection_gains', 0)-c.get('selection_losses', 0),
             'correct_accept_delta': c['p153_accepted_correct']-c['p21_accepted_correct'],
             'mismatch_accept_delta': c['p153_accepted_mismatch']-c['p21_accepted_mismatch'],
             'unknown_accept_delta': c['p153_accepted_unknown']-c['p21_accepted_unknown'],
             'checks': checks, 'gradient_seen': gradient_seen, 'sealed_test_read': False,
             'next_action': 'REVIEW_RESULTS_NO_AUTOMATIC_PROMOTION_OR_RETRAINING'}
        save(out/'result.json', result)
        save(BASE/'result.json', result)
        lines = ['# P153 — Tek pilot tamamlandı', '', 'Yeniden kullanılan DEV/regresyon sonucu; bağımsız test değildir.', '',
                 '| Ölçüm | P21 | P153 |', '|---|---:|---:|']
        for field in ['selected_correct', 'accepted_correct', 'accepted_mismatch', 'accepted_unknown', 'accepted']:
            lines.append(f"| {field} | {c['p21_'+field]} | {c['p153_'+field]} |")
        lines += ['', f"Payda: {c['units']} çalışma birimi. Tam yol seçim kazancı/kaybı: {c.get('selection_gains',0)}/{c.get('selection_losses',0)}.",
                  f"Eski doğru kabul kaybı: {c.get('lost_old_correct_accepts',0)}. Bilinen ama erişilemeyen doğru aday: {c.get('known_unreachable_reference',0)}.",
                  f"Yeni A2 eşiği: {gate_model['threshold']}. Eşik yoksa kabul verilmez; eşik gevşetilmedi.",
                  f"Toplam süre: {result['elapsed_seconds']:.2f} sn; eğitim adımları: {sum(times):.2f} sn.",
                  f"Tepe PyTorch GPU belleği: {result['cuda_peak_allocated_mib']:.1f} MiB ayrılmış / {result['cuda_peak_reserved_mib']:.1f} MiB rezerve.", '',
                  'TRAIN tanısı kazanç kanıtı değildir. Doğru aday eksikliği seçici hatası sayılmaz. Sınır dışı girdiler P21 skoruyla değerlendirmede tutuldu; A2 yeniden fit edildiği için onların kabulü de değişebilir.', '',
                  'Ayrıntılar: comparison.json, split-audit.json, mining.json, calibration-support.json, checks.json. P21 korunur; otomatik terfi yok.']
        for path in [out/'SONUC.md', BASE/'SONUC.md']:
            path.write_text('\n'.join(lines)+'\n', encoding='utf8')
        names = ['model.pt', 'admission-model.json', 'result.json', 'comparison.json', 'checks.json', 'split-audit.json',
                 'train-sample.json', 'calib-proposals.jsonl.gz', 'dev-proposals.jsonl.gz', 'mining.json', 'steps.jsonl']
        save(out/'receipt.json', {'state': 'COMPLETE', 'preparation_sha256': digest(BASE/'preparation-receipt.json'),
             'outputs_sha256': {name: digest(out/name) for name in names}, 'production_changed': False})
        tick('complete', state='COMPLETE')
        return 0
    except BaseException as exc:
        traceback.print_exc()
        tick('worker_failed', state='FAILED', error=str(exc))
        return 1
