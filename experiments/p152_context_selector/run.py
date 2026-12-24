"""User-run bounded GPU cost pilot. --check is stdlib-only and never runs a model."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
import traceback

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    tmp = path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    tmp.replace(path)


def stamp():
    return datetime.now(timezone.utc).isoformat()


def progress(out, started, phase, state='RUNNING', **details):
    row = {'state': state, 'phase': phase, 'updated_utc': stamp(),
           'elapsed_seconds': round(time.monotonic()-started, 3), 'run': str(out), **details}
    save(out/'status.json', row)
    save(BASE/'status.json', row)
    print(json.dumps(row, ensure_ascii=False), flush=True)


def structural_check():
    from experiments.p152_context_selector.encoding import pure_checks
    for path in [*BASE.glob('*.py'), ROOT/'a23/model_p152.py']:
        ast.parse(path.read_text(encoding='utf8'), filename=str(path))
    c = read(BASE/'config.json')
    assert c['purpose'] == 'COST_AND_TRAINING_PIPELINE_ONLY'
    assert c['a2_status'] == 'NOT_FITTED_DO_NOT_DEPLOY'
    assert 0 < c['wall_seconds'] <= 300
    assert c['examples'] >= c['batch_size'] and c['sample_pool'] >= c['examples']
    assert c['warmup_steps'] >= 2 and 1 <= c['measured_steps'] <= 32
    pure_checks()
    return c


def verify_preparation():
    receipt = read(BASE/'preparation-receipt.json')
    for name, expected in receipt['sources_sha256'].items():
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError('P152_PREPARED_SOURCE_CHANGED:'+name)
    return receipt


def verify_data():
    # Check cache provenance against the original locked experiment freeze.
    frozen = read(ROOT/'results_architecture_p21/experiment-freeze.json')['artifact_sha256']
    for name in ['native-trained/example-metadata.jsonl.gz', 'document-plan.json']:
        expected = next(v for k, v in frozen.items() if k.replace('\\', '/') == name)
        if digest(ROOT/'results_architecture_p21'/name) != expected:
            raise ValueError('P152_P21_CACHE_CHANGED:'+name)
    source = ROOT/'results_architecture_p15/repaired-train.jsonl.gz'
    if digest(source) != read(source.with_name('repaired-train-manifest.json'))['export_sha256']:
        raise ValueError('P152_RAW_TRAIN_EXPORT_CHANGED')


def worker(out):
    started = time.monotonic()
    tick = lambda phase, **kw: progress(out, started, phase, **kw)
    try:
        config = structural_check()
        tick('verify_inputs')
        receipt = verify_preparation()
        from stable_p21 import verify_lock
        lock = verify_lock()
        verify_data()
        save(out/'preregister.json', {'config': config, 'preparation': receipt,
             'a1_contract_id': lock['a1_contract_id'], 'started_utc': stamp(),
             'selection_claims_allowed': False, 'a2_fitted': False})
        tick('load_local_torch')
        # Import installed numpy before P21's legacy dependency path injection.
        import numpy as np
        import torch
        if not torch.cuda.is_available():
            raise RuntimeError('P152_CUDA_REQUIRED: GPU bulunamadi; CPU egitimine gecilmedi. P145 ortamindaki CUDA PyTorch gerekir.')
        torch.set_num_threads(2)
        torch.manual_seed(config['seed'])
        torch.cuda.manual_seed_all(config['seed'])
        torch.backends.cudnn.benchmark = False
        device = torch.device('cuda:0')
        free, total = torch.cuda.mem_get_info(device)
        save(out/'environment.json', {'python': sys.version, 'executable': sys.executable,
             'torch': str(torch.__version__), 'numpy': np.__version__, 'cuda_runtime': torch.version.cuda,
             'gpu': torch.cuda.get_device_name(device), 'gpu_total_bytes': total,
             'gpu_free_before_model_bytes': free, 'precision': 'float32', 'cpu_threads': 2,
             'seed': config['seed'], 'bitwise_determinism_promised': False})
        from experiments.p152_context_selector.data import prepare
        from experiments.p152_context_selector.model import ContextSelector, collate
        tick('sample_unchanged_p21_train')
        data_started = time.monotonic()
        rows, counts, baseline = prepare(ROOT, config, tick)
        preparation_seconds = time.monotonic()-data_started
        # Full sample is persisted so another run can inspect every retained candidate.
        save(out/'sample.json', rows)
        save(out/'sample-summary.json', {'counts': counts,
             'context_words': [len(r['words']) for r in rows],
             'candidates': [len(r['keys']) for r in rows],
             'documents': sorted({r['document'] for r in rows}),
             'label_origins': sorted({r['label_origin'] for r in rows}),
             'unreachable_targets': 'not in this reachable/ambiguous TRAIN cache; not an A1 coverage measurement',
             'selection': 'seeded reservoir before context limits; bounded profile sample, not representative evaluation'})
        tick('initialize_small_model')
        model = ContextSelector(config['model']).to(device)
        optimizer = torch.optim.AdamW(model.parameters(), lr=config['learning_rate'], weight_decay=0.01)
        torch.cuda.reset_peak_memory_stats(device)
        batches = [rows[i:i+config['batch_size']] for i in range(0, len(rows), config['batch_size'])]
        first = collate(batches[0], device)
        model.eval()
        with torch.no_grad():
            initial = model(first)
            valid = torch.isfinite(first['base'])
            if not torch.equal(initial[valid], first['base'][valid]):
                raise ValueError('P152_ZERO_RESIDUAL_NOT_P21')
            initial_loss = torch.nn.functional.cross_entropy(initial, first['gold']).item()
        del first, initial
        model.train()
        durations, losses = [], []
        gradient_seen = {'word_encoder': 0.0, 'context_encoder': 0.0, 'path_encoder': 0.0}
        steps = config['warmup_steps'] + config['measured_steps']
        for step in range(steps):
            torch.cuda.synchronize(device)
            before = time.monotonic()
            batch = collate(batches[step % len(batches)], device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(batch)
            loss = torch.nn.functional.cross_entropy(logits, batch['gold'])
            if not torch.isfinite(loss):
                raise ValueError('P152_NONFINITE_LOSS')
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            for name, module in [(k, getattr(model, k)) for k in gradient_seen]:
                norm_sum = sum(float(p.grad.detach().abs().sum()) for p in module.parameters() if p.grad is not None)
                gradient_seen[name] = max(gradient_seen[name], norm_sum)
            optimizer.step()
            torch.cuda.synchronize(device)
            duration = time.monotonic()-before
            value = float(loss.detach())
            measured = step >= config['warmup_steps']
            if measured:
                durations.append(duration)
                losses.append(value)
            with (out/'steps.jsonl').open('a', encoding='utf8') as stream:
                stream.write(json.dumps({'step': step+1, 'measured': measured,
                    'seconds_including_collate_backward_optimizer_and_checks': duration,
                    'loss': value, 'gradient_norm_before_clip': float(norm)})+'\n')
            tick('measured_training' if measured else 'warmup_training', step=step+1, total=steps,
                 loss=value, step_seconds=round(duration, 4))
            del logits, loss, batch
        if not all(v > 0 for v in gradient_seen.values()):
            raise ValueError('P152_ENCODER_RECEIVED_NO_GRADIENT:'+str(gradient_seen))
        tick('save_and_check_profile_checkpoint')
        model.eval()
        with torch.no_grad():
            first = collate(batches[0], device)
            after = model(first)
            final_loss = torch.nn.functional.cross_entropy(after, first['gold']).item()
            # Candidate order must not influence scores associated with a key.
            row = rows[0]
            reversed_row = {**row, 'keys': list(reversed(row['keys'])), 'base_total': list(reversed(row['base_total']))}
            forward = model(collate([row], device))[0, :len(row['keys'])]
            reverse = model(collate([reversed_row], device))[0, :len(row['keys'])].flip(0)
            if not torch.allclose(forward, reverse, atol=1e-5, rtol=1e-5):
                raise ValueError('P152_CANDIDATE_ORDER_DEPENDENCE')
        sources = ['a23/model_p152.py', 'a23/runtime.py',
                   'experiments/p152_context_selector/model.py', 'experiments/p152_context_selector/encoding.py']
        checkpoint = out/'profile-only.pt'
        torch.save({'format': 'P152-PROFILE-ONLY-1', 'model_config': config['model'],
             'state_dict': {k: v.detach().cpu() for k, v in model.state_dict().items()},
             'a1_contract_id': lock['a1_contract_id'], 'base_model_id': baseline.model_id,
             'a2_fitted': False, 'training_steps': steps,
             'inference_sources_sha256': {name: digest(ROOT/name) for name in sources}}, checkpoint)
        from a23.model_p152 import Scorer
        # Check the real score contract on CPU; retain the GPU high-water mark.
        scorer = Scorer(checkpoint, device='cpu')
        scored = scorer.score(tuple(row['words']), row['index'], tuple(row['keys']))
        if not torch.allclose(torch.tensor(scored.total), forward.cpu(), atol=2e-4, rtol=1e-4):
            raise ValueError('P152_CHECKPOINT_ADAPTER_MISMATCH')
        old = baseline.score(tuple(row['words']), row['index'], tuple(row['keys']))
        if scored.local != old.local:
            raise ValueError('P152_LOCAL_SCORE_CHANGED')
        if any(abs((t-l)-c) > 2e-4 for t, l, c in zip(scored.total, scored.local, scored.context)):
            raise ValueError('P152_SCORE_COMPONENT_MISMATCH')
        verify_lock()
        verify_preparation()
        median = statistics.median(durations)
        result = {'state': 'COMPLETE', 'purpose': config['purpose'], 'run': str(out),
             'a1_contract_id': lock['a1_contract_id'], 'a3_model_id': scorer.model_id,
             'base_model_id': baseline.model_id, 'a2_status': config['a2_status'],
             'parameters': sum(p.numel() for p in model.parameters()),
             'data_preparation_seconds': preparation_seconds,
             'elapsed_seconds': time.monotonic()-started,
             'warmup_steps': config['warmup_steps'], 'measured_steps': len(durations),
             'step_seconds_median': median, 'step_seconds_max': max(durations),
             'measured_training_seconds': sum(durations),
             'profile_examples_per_second': config['batch_size']*len(durations)/sum(durations),
             'cuda_peak_allocated_mib': torch.cuda.max_memory_allocated(device)/2**20,
             'cuda_peak_reserved_mib': torch.cuda.max_memory_reserved(device)/2**20,
             'projection_same_shape_128_steps_seconds': 128*median,
             'projection_scope': 'training steps only, same bounded cached shapes; excludes full A1 generation, dataset preparation, A2 and evaluation; not full training estimate',
             'first_batch_loss_before': initial_loss, 'first_batch_loss_after': final_loss,
             'loss_scope': 'reused TRAIN batch engineering diagnostic, not generalization or success metric',
             'encoder_gradient_max_abs_sum': gradient_seen,
             'checks': ['P21 lock before/after', 'unchanged cache targets and complete candidate lists',
                        'zero residual equals P21', 'all encoders receive gradients', 'finite losses/gradients',
                        'candidate permutation equivariance', 'checkpoint/runtime score parity', 'local scores unchanged'],
             'sample': counts, 'production_changed': False, 'a2_fitted': False,
             'independent_evaluation': False, 'sealed_test_read': False}
        save(out/'result.json', result)
        save(BASE/'result.json', result)
        report = ('# P152 — Maliyet pilotu tamamlandı\n\n'
            f"- Parametre: {result['parameters']:,}\n"
            f"- Ölçülen adım: {len(durations)}; ortanca süre: {median:.4f} sn/adım\n"
            f"- Tepe CUDA ayrılmış bellek: {result['cuda_peak_allocated_mib']:.1f} MiB; rezerve: {result['cuda_peak_reserved_mib']:.1f} MiB\n"
            f"- Veri hazırlığı: {preparation_seconds:.2f} sn\n"
            f"- Aynı örnek boyutlarıyla 128 adım tahmini: {128*median:.2f} sn (yalnız eğitim adımları)\n\n"
            'Bu bir maliyet ve öğrenme hattı denetimidir. TRAIN kaybı başarı kanıtı değildir. '
            'A2 eğitilmedi; model kabul kararı/kararlı kullanım için hazır değildir. '
            'Uzun bağlamlar ve aday sayıları bu örneklemin dışında kalabilir. P21 korundu.\n\n'
            f"Koşu: `{out}`\n")
        (out/'SONUC.md').write_text(report, encoding='utf8')
        (BASE/'SONUC.md').write_text(report, encoding='utf8')
        save(out/'receipt.json', {'state': 'COMPLETE', 'preparation_sha256': digest(BASE/'preparation-receipt.json'),
             'checkpoint_sha256': digest(checkpoint), 'result_sha256': digest(out/'result.json'),
             'sample_sha256': digest(out/'sample.json'), 'production_changed': False})
        tick('complete', state='COMPLETE')
    except BaseException as exc:
        traceback.print_exc()
        tick('worker_failed', state='FAILED', error=str(exc))
        return 1
    return 0


def launch(force=False):
    config = structural_check()
    if not (BASE/'preparation-receipt.json').is_file():
        raise RuntimeError('Hazirlik makbuzu yok; paketi yeniden hazirlamak gerekiyor.')
    latest = BASE/'LATEST_COMPLETE.txt'
    if latest.exists() and not force:
        previous = Path(latest.read_text(encoding='utf8').strip())
        if (previous/'receipt.json').exists() and read(previous/'receipt.json')['preparation_sha256'] == digest(BASE/'preparation-receipt.json'):
            verify_preparation()
            print('Bu paket zaten tamamlandi; yeniden egitim baslatilmadi: '+str(previous/'SONUC.md'))
            return 0
    lockfile = BASE/'RUNNING.lock'
    try:
        fd = os.open(lockfile, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print('P152 RUNNING.lock var. Ikinci kosu baslatilmadi. onceki pencereyi/durumu kontrol et; hata surerse bu mesaji ilet.')
        return 2
    out = BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    child = None
    started = time.monotonic()
    try:
        with os.fdopen(fd, 'w', encoding='utf8') as stream:
            stream.write(str(os.getpid()))
        out.mkdir(parents=True)
        (BASE/'LATEST_RUN.txt').write_text(str(out)+'\n', encoding='utf8')
        progress(out, started, 'starting')
        initial = {'state': 'RUNNING', 'purpose': config['purpose'], 'run': str(out), 'metrics': None}
        save(out/'result.json', initial)
        save(BASE/'result.json', initial)
        print('Gunluk: '+str(out/'run.log'), flush=True)
        print('GPU maliyet pilotu; en fazla 5 dakika. Uzun egitime otomatik gecis yok.', flush=True)
        env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1',
               'HF_HUB_OFFLINE': '1', 'TRANSFORMERS_OFFLINE': '1'}
        with (out/'run.log').open('w', encoding='utf8') as log:
            child = subprocess.Popen([sys.executable, '-B', '-u', str(Path(__file__).resolve()), '--worker', str(out)],
                cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, env=env)
            last_phase = None
            while child.poll() is None:
                if time.monotonic()-started > config['wall_seconds']:
                    child.kill()
                    child.wait(timeout=10)
                    raise TimeoutError('300 saniye toplam sure siniri; tam egitim baslatilmadi.')
                try:
                    state = read(out/'status.json')
                    marker = (state['phase'], state.get('step'), state.get('done'))
                    if marker != last_phase:
                        print(state['phase']+' '+str(state.get('step', state.get('done', ''))), flush=True)
                        last_phase = marker
                except (FileNotFoundError, json.JSONDecodeError, PermissionError):
                    pass
                time.sleep(0.5)
        if child.returncode != 0:
            raise RuntimeError('Isci hata verdi. run.log ve status.json ayrintilari korunuyor.')
        if read(out/'result.json')['state'] != 'COMPLETE':
            raise RuntimeError('P152 tamamlanma kaydi eksik.')
        latest.write_text(str(out)+'\n', encoding='utf8')
        print('BITTI. Codex\'e P152 bitti diyebilirsin. Sonuc: '+str(out/'SONUC.md'))
        return 0
    except BaseException as exc:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait(timeout=10)
        if out.exists():
            detail = read(out/'status.json') if (out/'status.json').exists() else {}
            state = 'TIME_LIMIT' if isinstance(exc, TimeoutError) else 'INTERRUPTED' if isinstance(exc, KeyboardInterrupt) else 'FAILED'
            result = {'state': state, 'error': str(exc), 'last_worker_status': detail, 'run': str(out),
                      'elapsed_seconds': time.monotonic()-started, 'metrics': None, 'a2_fitted': False}
            save(out/'result.json', result)
            save(BASE/'result.json', result)
            progress(out, started, 'stopped', state=state, error=str(exc), last_worker_status=detail)
            report = f"# P152 — {state}\n\n{exc}\n\nKoşu: `{out}`\n\nAyrıntılar: run.log ve status.json. Otomatik yeniden deneme yapılmadı.\n"
            (out/'SONUC.md').write_text(report, encoding='utf8')
            (BASE/'SONUC.md').write_text(report, encoding='utf8')
        print(str(exc), file=sys.stderr)
        return 1
    finally:
        lockfile.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--force', action='store_true', help='Explicitly repeat a completed profile in a new run folder')
    parser.add_argument('--worker', type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.check:
        structural_check()
        print('GECTI: AST, config ve saf kodlama/yol denetimleri. Torch, model, veri taramasi ve deney calistirilmadi.')
        return 0
    if args.worker:
        resolved = args.worker.resolve()
        if not resolved.is_relative_to((BASE/'runs').resolve()) or not resolved.is_dir():
            raise ValueError('P152_INVALID_RUN_PATH')
        return worker(resolved)
    return launch(args.force)


if __name__ == '__main__':
    raise SystemExit(main())
