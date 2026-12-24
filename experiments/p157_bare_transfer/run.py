"""User-run bounded P157 pilot; --check is stdlib-only."""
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

def structural_check():
    from experiments.p157_bare_transfer.policy import pure_checks
    for path in [*BASE.glob('*.py'), ROOT/'a23/model_p157.py']:
        ast.parse(path.read_text(encoding='utf8'), filename=str(path))
    config = read(BASE/'config.json')
    pure_checks(config)
    from experiments.p157_bare_transfer.test_contracts import check
    check()
    return config

def worker(out):
    from experiments.p157_bare_transfer.engine import execute
    return execute(out)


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
    with (BASE/'GUNLUK.log').open('a', encoding='utf8') as stream:
        stream.write(json.dumps(row, ensure_ascii=False)+'\n')
    print(json.dumps(row, ensure_ascii=False), flush=True)

def verify_preparation():
    receipt = read(BASE/'preparation-receipt.json')
    for name, expected in receipt['sources_sha256'].items():
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError('P157_PREPARED_SOURCE_CHANGED:'+name)
    return receipt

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
        print('P157 RUNNING.lock var. Ikinci kosu baslatilmadi. onceki pencereyi/durumu kontrol et; hata surerse bu mesaji ilet.')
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
        print('P157 CPU yalin kok aktarimi + A2 pilotu; en fazla 15 dakika. Uzun egitime otomatik gecis yok.', flush=True)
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
                    raise TimeoutError('900 saniye toplam sure siniri; tam egitim baslatilmadi.')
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
            raise RuntimeError('P157 tamamlanma kaydi eksik.')
        latest.write_text(str(out)+'\n', encoding='utf8')
        print('BITTI. Codex\'e P157 bitti diyebilirsin. Sonuc: '+str(out/'SONUC.md'))
        return 0
    except BaseException as exc:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait(timeout=10)
        if out.exists():
            detail = read(out/'status.json') if (out/'status.json').exists() else {}
            state = 'TIME_LIMIT' if isinstance(exc, TimeoutError) else 'INTERRUPTED' if isinstance(exc, KeyboardInterrupt) else 'FAILED'
            result = {'state': state, 'error': str(exc), 'last_worker_status': detail, 'run': str(out),
                      'elapsed_seconds': time.monotonic()-started, 'metrics': None, 'a2_fitted': (out/'admission-model.json').exists()}
            save(out/'result.json', result)
            save(BASE/'result.json', result)
            progress(out, started, 'stopped', state=state, error=str(exc), last_worker_status=detail)
            report = f"# P157 — {state}\n\n{exc}\n\nKoşu: `{out}`\n\nAyrıntılar: run.log ve status.json. Otomatik yeniden deneme yapılmadı.\n"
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
            raise ValueError('P157_INVALID_RUN_PATH')
        return worker(resolved)
    return launch(args.force)

if __name__ == "__main__":
    raise SystemExit(main())
