"""One bounded user-run typed-chain pilot, cost probe, paired A2 and regression."""
import json
import math
import random
import time
import traceback


def execute(out):
    from experiments.p160_tiny_selector.run import ROOT, BASE, read, save, digest, progress, structural_check, verify_preparation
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
            raise RuntimeError('P160_CUDA_REQUIRED; CPU egitimine gecilmedi.')
        torch.set_num_threads(2)
        torch.manual_seed(config['seed'])
        torch.cuda.manual_seed_all(config['seed'])
        torch.backends.cudnn.benchmark = False
        device = torch.device('cuda:0')
        free,total = torch.cuda.mem_get_info(device)
        if free < 768*2**20:
            raise RuntimeError('P160_GPU_FREE_MEMORY_BELOW_768_MIB')
        torch.cuda.set_per_process_memory_fraction(min(1.0,config['gpu_reserved_limit_mib']*2**20/total),device)
        save(out/'environment.json', {'torch': str(torch.__version__), 'numpy': np.__version__,
             'scipy': scipy.__version__, 'gpu': torch.cuda.get_device_name(device),
             'cuda': torch.version.cuda, 'precision': 'float32', 'seed': config['seed']})
        from experiments.p160_tiny_selector.data import prepare
        train,heldout,probes,cal,dev,docs,audit = prepare(ROOT,config,tick)
        save(out/'split-audit.json', audit)
        tick('score_selected_TRAIN_cached_candidates')
        for n,r in enumerate(train+heldout+probes):
            old = baseline.scorer.score(tuple(r['words']),r['index'],tuple(r['keys']))
            old.validate(len(r['keys']))
            r['base_total'] = list(old.total)
            if (n+1)%256==0:
                tick('score_selected_TRAIN_cached_candidates',done=n+1,total=len(train+heldout+probes))
        save(out/'train-sample.json', train)
        save(out/'heldout-sample.json',heldout)
        save(out/'probe-sample.json',probes)
        assert {r['document'] for r in train} <= docs['train']
        from experiments.p160_tiny_selector.model import ContextSelector, collate as raw_collate
        from experiments.p160_tiny_selector.policy import vocabulary, parameter_count
        vocab = vocabulary(train)
        assert len(vocab['events'])<=config['max_event_types'] and len(vocab['poses'])<=config['max_pos_types']
        save(out/'vocabulary.json',vocab)
        collate = lambda rows,device: raw_collate(rows,device,vocab)
        model = ContextSelector(config,vocab).to(device)
        parameters = sum(p.numel() for p in model.parameters())
        assert parameters == parameter_count(config,vocab) and 200000<=parameters<=500000
        # Every selected row is visited once per epoch. No endless resampling/search.
        batches = []
        rng = random.Random(config['seed'])
        for epoch in range(config['epochs']):
            order = list(range(len(train)))
            rng.shuffle(order)
            batches.extend([train[j] for j in order[i:i+config['batch_size']]] for i in range(0,len(order),config['batch_size']))
        batches = batches[:config['steps']]
        actual_steps = len(batches)
        optimizer = torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=0.01)
        torch.cuda.reset_peak_memory_stats(device)
        strata = {kind:[r for r in train if r['stratum']==kind] for kind in sorted({r['stratum'] for r in train})}
        gradient_seen = {'word_encoder':0.0,'context_encoder':0.0,'path_encoder':0.0,'path_encoder.rnn':0.0}
        batch = collate(train[:config['batch_size']], device)
        with torch.no_grad():
            assert torch.count_nonzero(model.residual(batch)[torch.isfinite(batch['base'])]).item() == 0
        del batch
        # Cost probe uses only TRAIN; reset parameters, optimizer, RNG afterwards.
        initial = {k:v.detach().cpu().clone() for k,v in model.state_dict().items()}
        heavy = sorted(train,key=lambda r:len(r['words'])*max(len(w.encode('utf8')) for w in r['words'])+len(r['keys'])*max(len(k) for k in r['keys']),reverse=True)
        probe_times = []
        tick('profile_8_TRAIN_steps')
        for n in range(config['profile_steps']):
            rows = heavy[n*config['batch_size']:(n+1)*config['batch_size']]
            torch.cuda.synchronize(device)
            before = time.monotonic()
            batch = collate(rows,device)
            optimizer.zero_grad(set_to_none=True)
            loss = model.loss(batch,config['combined_loss_weight'])
            if not torch.isfinite(loss):
                raise ValueError('P160_PROFILE_NONFINITE_LOSS')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.0,error_if_nonfinite=True)
            optimizer.step()
            torch.cuda.synchronize(device)
            probe_times.append(time.monotonic()-before)
            tick('profile_8_TRAIN_steps',step=n+1,total=config['profile_steps'])
        projected = max(probe_times[2:])*actual_steps
        cost = {'parameters':parameters,'fp32_weight_bytes':parameters*4,'steps_seconds':probe_times,
                'projected_training_seconds_conservative':projected,'planned_steps':actual_steps,
                'gpu_peak_allocated_mib':torch.cuda.max_memory_allocated(device)/2**20,
                'gpu_peak_reserved_mib':torch.cuda.max_memory_reserved(device)/2**20,
                'scope':'TRAIN_HEAVY_EXAMPLES_ONLY; estimate excludes preparation/A2/DEV; total watchdog separate',
                'profile_updates_discarded':True}
        save(out/'cost.json',cost)
        save(BASE/'cost.json',cost)
        if projected>config['training_seconds_limit'] or cost['gpu_peak_reserved_mib']>config['gpu_reserved_limit_mib']:
            raise RuntimeError('P160_COST_LIMIT: cost.json; pilot training was not started')
        model.load_state_dict(initial,strict=True)
        assert all(torch.equal(v.detach().cpu(),initial[k]) for k,v in model.state_dict().items())
        del optimizer,batch,loss,initial
        torch.manual_seed(config['seed'])
        torch.cuda.manual_seed_all(config['seed'])
        optimizer = torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=0.01)
        tick('train_single_tiny_model')
        times = []
        train_started = time.monotonic()
        for step,picked in enumerate(batches):
            if time.monotonic()-train_started>config['training_seconds_limit']:
                raise RuntimeError('P160_TRAIN_TIME_LIMIT')
            torch.cuda.synchronize(device)
            before = time.monotonic()
            batch = collate(picked, device)
            model.train()
            optimizer.zero_grad(set_to_none=True)
            loss = model.loss(batch,config['combined_loss_weight'])
            if not torch.isfinite(loss):
                raise ValueError('P160_NONFINITE_LOSS')
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            if step < 4 or (step+1) % 16 == 0:
                for name in gradient_seen:
                    value = sum(float(p.grad.detach().abs().sum()) for p in model.get_submodule(name).parameters() if p.grad is not None)
                    gradient_seen[name] = max(gradient_seen[name], value)
            optimizer.step()
            torch.cuda.synchronize(device)
            if torch.cuda.max_memory_reserved(device)/2**20>config['gpu_reserved_limit_mib']:
                raise RuntimeError('P160_GPU_MEMORY_LIMIT')
            duration = time.monotonic()-before
            times.append(duration)
            with (out/'steps.jsonl').open('a', encoding='utf8') as stream:
                stream.write(json.dumps({'step': step+1, 'seconds': duration, 'loss': float(loss.detach()),
                                        'gradient_norm': float(norm)})+'\n')
            if (step+1) % 8 == 0:
                tick('train_single_tiny_model', step=step+1, total=actual_steps, loss=float(loss.detach()))
        assert all(v > 0 for v in gradient_seen.values()), gradient_seen
        del optimizer, batch, loss
        model.eval()
        sources = ['a23/runtime.py','a23/model_p160.py','experiments/p152_context_selector/model.py',
                   'experiments/p152_context_selector/encoding.py','experiments/p153_hard_selector/policy.py',
                   'experiments/p160_tiny_selector/model.py','experiments/p160_tiny_selector/policy.py']
        checkpoint = out/'model.pt'
        torch.save({'format': 'P160-A3-1', 'config': config, 'vocabulary':vocab,
             'state_dict': {k: v.detach().cpu() for k, v in model.state_dict().items()},
             'a1_contract_id': lock['a1_contract_id'], 'base_model_id': baseline.scorer.model_id,
             'inference_sources_sha256': {name: digest(ROOT/name) for name in sources}}, checkpoint)
        from a23.model_p160 import Scorer, load_gate
        scorer = Scorer(checkpoint, 'cuda:0', base=baseline.scorer)
        sample = train[0]
        with torch.no_grad():
            delta = model.residual(collate([sample], device))[0, :len(sample['keys'])].cpu().tolist()
        replay = scorer.score(tuple(sample['words']), sample['index'], tuple(sample['keys']))
        assert max(abs(v-(b+d)) for v, b, d in zip(replay.total, sample['base_total'], delta)) < 2e-4
        del model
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
        checks = {'zero_residual_initialization': True, 'all_three_encoders_receive_gradients': True,
                  'ordered_chain_GRU_receives_gradients': True,'cost_profile_weights_reset_exactly':True,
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
        save(out/'checks.json', checks)
        c = report['counts']
        result = {'state': 'COMPLETE', 'scope': report['scope'], 'run': str(out), 'production_changed': False,
             'a1_contract_id': lock['a1_contract_id'], 'a3_model_id': scorer.model_id, 'a2_model_id': gate.model_id,
             'a2_fitted': True, 'threshold': gate_model['threshold'], 'steps': actual_steps,
             'parameters':parameters,'cost':cost,'train_examples':len(train),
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
        lines = ['# P160 — Tek pilot tamamlandı', '', 'Yeniden kullanılan DEV/regresyon sonucu; bağımsız test değildir.', '',
                 f"Parametre: {parameters}; TRAIN: {len(train)}; adım: {actual_steps}. Kaynak tutarlılığı filtresi insan doğrulaması değildir.", '',
                 '| Ölçüm | P21 | P160 |', '|---|---:|---:|']
        for field in ['selected_correct', 'accepted_correct', 'accepted_mismatch', 'accepted_unknown', 'accepted']:
            lines.append(f"| {field} | {c['p21_'+field]} | {c['p160_'+field]} |")
        lines += ['', f"Payda: {c['units']} çalışma birimi. Tam yol seçim kazancı/kaybı: {c.get('selection_gains',0)}/{c.get('selection_losses',0)}.",
                  f"Eski doğru kabul kaybı: {c.get('lost_old_correct_accepts',0)}. Bilinen ama erişilemeyen doğru aday: {c.get('known_unreachable_reference',0)}.",
                  f"Yeni A2 eşiği: {gate_model['threshold']}. Eşik yoksa kabul verilmez; eşik gevşetilmedi.",
                  f"Toplam süre: {result['elapsed_seconds']:.2f} sn; eğitim adımları: {sum(times):.2f} sn.",
                  f"Tepe PyTorch GPU belleği: {result['cuda_peak_allocated_mib']:.1f} MiB ayrılmış / {result['cuda_peak_reserved_mib']:.1f} MiB rezerve.", '',
                  'TRAIN tanısı kazanç kanıtı değildir. Doğru aday eksikliği seçici hatası sayılmaz. Sınır dışı girdiler P21 skoruyla değerlendirmede tutuldu; A2 yeniden fit edildiği için onların kabulü de değişebilir.', '',
                  'Ayrıntılar: comparison.json, split-audit.json, cost.json, heldout-diagnostic.json, calibration-support.json, checks.json. P21 korunur; otomatik terfi yok.']
        for path in [out/'SONUC.md', BASE/'SONUC.md']:
            path.write_text('\n'.join(lines)+'\n', encoding='utf8')
        names = ['model.pt', 'admission-model.json', 'result.json', 'comparison.json', 'checks.json', 'split-audit.json',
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
