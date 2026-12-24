"""User-run bounded P162 pilot; --check is stdlib-only."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from experiments.p162_id_selector.io_guard import atomic_json, publish_status
_last_progress = {}

def structural_check():
    from experiments.p162_id_selector.policy import pure_checks
    for path in [*BASE.glob('*.py'), ROOT/'a23/model_p162.py']:
        ast.parse(path.read_text(encoding='utf8'), filename=str(path))
    config = read(BASE/'config.json')
    pure_checks(config)
    from experiments.p162_id_selector.test_contracts import check
    check()
    from experiments.p162_id_selector.test_io import check as check_io
    check_io()
    from experiments.p162_id_selector.test_policy import check as check_policy
    check_policy(config)
    from experiments.p162_id_selector.test_packing import check as check_packing
    check_packing()
    return config

def worker(out):
    from experiments.p162_id_selector.engine import execute
    return execute(out)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def save(path, value):
    atomic_json(path,value)

def stamp():
    return datetime.now(timezone.utc).isoformat()

def progress(out, started, phase, state='RUNNING', **details):
    row = {'state': state, 'phase': phase, 'updated_utc': stamp(),
           'elapsed_seconds': round(time.monotonic()-started, 3), 'run': str(out), **details}
    now = time.monotonic()
    previous = _last_progress.get(str(out))
    marker = (state,phase)
    terminal = state != 'RUNNING' or details.get('done',details.get('step')) == details.get('total',-1)
    if previous and previous[0]==marker and now-previous[1]<1.0 and not terminal:
        return
    warn = lambda message: print(message,file=sys.stderr,flush=True)
    publish_status(out/'status.json',row,warn)
    publish_status(BASE/'status.json',row,warn)
    _last_progress[str(out)] = (marker,now)
    with (BASE/'GUNLUK.log').open('a', encoding='utf8') as stream:
        stream.write(json.dumps(row, ensure_ascii=False)+'\n')
    print(json.dumps(row, ensure_ascii=False), flush=True)

def verify_preparation():
    receipt = read(BASE/'preparation-receipt.json')
    for name, expected in receipt['sources_sha256'].items():
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError('P162_PREPARED_SOURCE_CHANGED:'+name)
    from stable_p21 import verify_lock
    verify_lock()
    from experiments.p162_id_selector.reuse_dataset import verify
    verify(ROOT,BASE)
    return receipt

def launch(force=False):
    config = structural_check()
    verify_preparation()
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
        print('P162 RUNNING.lock var. Ikinci kosu baslatilmadi. onceki pencereyi/durumu kontrol et; hata surerse bu mesaji ilet.')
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
        print('P162: 8 adim maliyet olcumu, tek ID secici, 9/3 durdurma, yeni A2 ve regresyon. Ust sinir 20 dakika.', flush=True)
        env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1',
               'HF_HUB_OFFLINE': '1', 'TRANSFORMERS_OFFLINE': '1', 'OMP_NUM_THREADS': '2', 'OPENBLAS_NUM_THREADS': '2', 'MKL_NUM_THREADS': '2'}
        with (out/'run.log').open('w', encoding='utf8') as log:
            child = subprocess.Popen([sys.executable, '-B', '-u', str(Path(__file__).resolve()), '--worker', str(out)],
                cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, env=env)
            last_phase = None
            while child.poll() is None:
                if time.monotonic()-started > config['wall_seconds']:
                    child.kill()
                    child.wait(timeout=10)
                    raise TimeoutError('1200 saniye toplam sure siniri; pilot durduruldu, otomatik tekrar yok.')
                try:
                    state = read(out/'status.json')
                    marker = (state['phase'], state.get('epoch'), state.get('step'), state.get('done'), state.get('no_best_epochs'), state.get('ratio_epochs'))
                    if marker != last_phase:
                        suffix = ' '+str(state.get('step',state.get('done','')))
                        if 'epoch' in state:
                            suffix += f" epoch={state['epoch']} best_sayaci={state.get('no_best_epochs','-')}/9 oran_sayaci={state.get('ratio_epochs','-')}/3"
                        if 'ratio' in state:
                            suffix += f" kayip_orani={state['ratio']:.4f}"
                        print(state['phase']+suffix, flush=True)
                        last_phase = marker
                except (FileNotFoundError, json.JSONDecodeError, PermissionError):
                    pass
                time.sleep(0.5)
        if child.returncode == 2 and read(out/'result.json')['state'] == 'COST_LIMIT':
            print('BUTCE KORUMASI: maliyet siniri asildi; sonuc ve olcumler korundu. '+str(out/'SONUC.md'))
            return 2
        if child.returncode != 0:
            raise RuntimeError('Isci hata verdi. run.log ve status.json ayrintilari korunuyor.')
        if read(out/'result.json')['state'] != 'COMPLETE':
            raise RuntimeError('P162 tamamlanma kaydi eksik.')
        latest.write_text(str(out)+'\n', encoding='utf8')
        print('BITTI. Codex\'e P162 bitti diyebilirsin. Sonuc: '+str(out/'SONUC.md'))
        return 0
    except BaseException as exc:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait(timeout=10)
        if out.exists():
            try:
                detail = read(out/'status.json') if (out/'status.json').exists() else {}
            except (OSError, json.JSONDecodeError):
                detail = {}
            state = 'TIME_LIMIT' if isinstance(exc, TimeoutError) else 'INTERRUPTED' if isinstance(exc, KeyboardInterrupt) else 'COST_LIMIT' if detail.get('state')=='COST_LIMIT' else 'FAILED'
            message = detail.get('error') or str(exc) or repr(exc)
            result = {'state': state, 'error': message, 'last_worker_status': detail, 'run': str(out),
                      'elapsed_seconds': time.monotonic()-started, 'metrics': None, 'a2_fitted': (out/'admission-model.json').exists()}
            save(out/'result.json', result)
            save(BASE/'result.json', result)
            progress(out, started, 'stopped', state=state, error=message, last_worker_status=detail)
            report = f"# P162 — {state}\n\n{message}\n\nKoşu: `{out}`\n\nAyrıntılar: run.log, cost.json (üretildiyse) ve status.json. Otomatik yeniden deneme yapılmadı.\n"
            (out/'SONUC.md').write_text(report, encoding='utf8')
            (BASE/'SONUC.md').write_text(report, encoding='utf8')
        print(str(exc), file=sys.stderr)
        return 1
    finally:
        lockfile.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--force', action='store_true', help='Explicitly repeat the complete pilot in a new run folder')
    parser.add_argument('--worker', type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.check:
        structural_check()
        verify_preparation()
        print('GECTI: AST, kaynak makbuzu, saf kodlama/etiket/raporlama denetimleri. Torch, model ve deney calistirilmadi.')
        return 0
    if args.worker:
        resolved = args.worker.resolve()
        if not resolved.is_relative_to((BASE/'runs').resolve()) or not resolved.is_dir():
            raise ValueError('P162_INVALID_RUN_PATH')
        return worker(resolved)
    return launch(args.force)

if __name__ == "__main__":
    raise SystemExit(main())
