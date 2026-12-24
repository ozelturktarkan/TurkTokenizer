"""P69: fixed P68 lean vs P66, full finite streams; all experiment writes on V:."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parents[1]
SOURCE = Path('C:/TurkTokenizer')
PYTHON = Path('C:/Program Files/Python311/python.exe')
RESULTS = BASE/'results'
sys.dont_write_bytecode = True
os.environ.update(TEMP=str(BASE/'tmp'), TMP=str(BASE/'tmp'), TMPDIR=str(BASE/'tmp'))
sys.path.insert(0, str(SOURCE))
sys.path.insert(0, str(SOURCE/'training_controls/architecture_p60'))
from p60_support import read, write, digest, object_digest, corpus, reference_rows, memory


def inside(path):
    if isinstance(path, int):
        return True
    if isinstance(path, bytes):
        path = os.fsdecode(path)
    return Path(path).resolve().is_relative_to(BASE)


def audit(event, values):
    if event in ('socket.connect', 'socket.getaddrinfo'):
        raise RuntimeError('P69_NETWORK_NOT_NEEDED')
    if event == 'open':
        path, mode, flags = values
        writing = (mode and any(c in mode for c in 'wax+')) or (flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))
        if writing and not inside(path):
            raise RuntimeError('P69_WRITE_OUTSIDE_EXPERIMENT:' + str(path))
    if event in ('os.mkdir', 'os.remove', 'os.rmdir') and not inside(values[0]):
        raise RuntimeError('P69_MUTATION_OUTSIDE_EXPERIMENT:' + str(values[0]))
    if event == 'os.rename' and not all(inside(x) for x in values[:2]):
        raise RuntimeError('P69_RENAME_OUTSIDE_EXPERIMENT')


sys.addaudithook(audit)


def create(arm):
    import optimized_p66
    if arm == 'p66':
        return optimized_p66.load()
    import optimized_p68
    return optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(
        identity=2048, descriptors=2048, hash_feature=0))


def features(model):
    if hasattr(model, '_p68_caches'):
        return model._p68_caches
    import path_ranker_p21, context_evidence_p18
    return dict(identity=context_evidence_p18.identity,
                descriptors=path_ranker_p21.descriptors, hash_feature=path_ranker_p21.hash_feature)


def cache_snapshot(model):
    info = model.info()
    provider = info['cache']
    for key in ('raw', 'candidates'):
        c = provider[key]
        assert 0 <= c['entries'] <= c['max_entries']
        assert 0 <= c['charged_bytes'] <= c['max_bytes']
    lookup = info['compact_storage']['lookup_cache_state']
    assert 0 <= lookup['entries'] <= lookup['max_entries']
    assert 0 <= lookup['charged_bytes'] <= lookup['max_charged_bytes']
    feature = {n: f.cache_info()._asdict() for n, f in features(model).items()}
    assert all(0 <= c['currsize'] <= c['maxsize'] for c in feature.values())
    return dict(provider=provider, lookup=lookup, features=feature)


def verify_protocol():
    protocol = read(BASE/'protocol.json')
    for name, sha in protocol['experiment_sources_sha256'].items():
        assert digest(BASE/name) == sha, name
    for name, sha in protocol['input_files_sha256'].items():
        assert digest(SOURCE/name) == sha, name
    return protocol


def stream(arm, pilot=False):
    protocol = None if pilot else verify_protocol()
    docs = corpus(); expected = reference_rows()
    full_hash = object_digest(docs)
    if pilot:
        # The shortest and longest P55 documents exercise checkpoint/close paths.
        p55 = sorted((d for d in docs if d['corpus'] == 'p55'), key=lambda d:len(d['text']))
        docs = [p55[0], p55[-1]]
    else:
        assert full_hash == protocol['input_sha256'] and len(docs) == 2084
    name = ('pilot2-' if pilot else 'stream-') + arm
    directory = RESULTS/name
    directory.mkdir(parents=True, exist_ok=False)
    assert Path(tempfile.gettempdir()).resolve() == (BASE/'tmp').resolve()
    before = memory(); started = time.perf_counter(); model = create(arm)
    load_seconds = time.perf_counter() - started; loaded = memory()
    if arm == 'p68':
        assert model.info()['runtime_contract_id'] == read(SOURCE/'results_architecture_p68/runtime-environment.json')['runtime_contract_id']
    runtime = model.info()
    import numpy
    environment = dict(python=sys.version, executable=sys.executable, numpy=numpy.__version__,
        numpy_source=numpy.__file__, tempfile_directory=tempfile.gettempdir(), cwd=str(Path.cwd()),
        bytecode_writes_disabled=sys.dont_write_bytecode, nonexperiment_writes_denied=True,
        hash_seed=os.environ.get('PYTHONHASHSEED'), numeric_threads=os.environ.get('OPENBLAS_NUM_THREADS'))
    assert numpy.__version__ == '1.26.4'
    passes = []; calls = 0; panels = Counter()
    count_passes = 2 if pilot else 3
    opened = time.perf_counter()
    with (directory/'checkpoints.jsonl').open('x', encoding='utf8', newline='\n') as checkpoints, (directory/'validated-documents.jsonl').open('x', encoding='utf8', newline='\n') as journal:
        def checkpoint(turn, count):
            row = dict(pass_number=turn, documents=count, memory=memory(), caches=cache_snapshot(model))
            checkpoints.write(json.dumps(row, ensure_ascii=False)+'\n'); checkpoints.flush()
            print(name, 'pass',turn,'docs',count,'RSS',round(row['memory']['working_set_bytes']/2**20,2),
                'private',round(row['memory']['private_commit_bytes']/2**20,2),flush=True)
            return row
        checkpoint(0, 0)
        for turn in range(1, count_passes+1):
            phase_start = time.perf_counter(); analyze_seconds = decode_seconds = 0.0
            bytes_count = ids_count = 0
            for i, doc in enumerate(docs,1):
                start = time.perf_counter(); result = model.analyze_sentence(doc['text']); analyze_seconds += time.perf_counter()-start
                ids = result['input_ids']
                assert ids == doc['expected'], (arm,turn,doc['id'],'ids')
                start = time.perf_counter(); decoded = model.decode(ids); decode_seconds += time.perf_counter()-start
                assert decoded.encode('utf8') == doc['text'].encode('utf8'), (arm,turn,doc['id'],'roundtrip')
                sha = object_digest(result)
                assert sha == expected[doc['id']]['result_sha256'], (arm,turn,doc['id'],'full-result')
                journal.write(json.dumps(dict(pass_number=turn,id=doc['id'],result_sha256=sha,ids_equal=True,utf8_equal=True))+'\n')
                bytes_count += len(doc['text'].encode('utf8')); ids_count += len(ids); calls += 1
                if turn == 1: panels[doc['panel']] += 1
                del result, ids, decoded
                if i % 200 == 0 or i == len(docs):
                    journal.flush(); checkpoint(turn,i)
            last = dict(pass_number=turn,documents=len(docs),memory=memory(),caches=cache_snapshot(model),
                utf8_bytes=bytes_count,output_ids=ids_count,analyze_seconds=analyze_seconds,
                decode_seconds=decode_seconds,total_seconds_including_validation=time.perf_counter()-phase_start,
                all_full_results_ids_utf8_equal=True)
            passes.append(last)
            write(directory/f'pass-{turn}.json',last)
            assert model.verify_integrity()
    elapsed = time.perf_counter() - opened
    feature_refs = dict(features(model))
    # Save actual handles before close resets the image fields.
    image = model._engine.codec._p63_image.map
    image_file = model._engine.codec._p63_image.stream
    surface = model._surface_table.map
    surface_file = model._surface_table.stream
    model.close(); model.close()
    assert image.closed and image_file.closed and surface.closed and surface_file.closed
    try: model.encode('evler')
    except RuntimeError: pass
    else: raise AssertionError('closed model reused')
    if arm == 'p68':
        assert all(f.cache_info().currsize == 0 for f in feature_refs.values())
    growth = (passes[-1]['memory']['private_commit_bytes']-passes[-2]['memory']['private_commit_bytes'])/2**20
    write(directory/'summary.json',dict(status='PASS',arm=arm,pilot=pilot,documents_per_pass=len(docs),
        passes=passes,document_calls=calls,input_sha256=full_hash,panels=dict(panels),before_runtime=before,
        after_load=loaded,load_seconds=load_seconds,elapsed_seconds=elapsed,runtime=runtime,environment=environment,
        last_pass_private_growth_mib=growth,finite_plateau_observed=growth<=8,
        all_results_ids_utf8_equal=True,all_cache_bounds_respected=True,
        maps_and_files_closed=True,repeat_close=True,closed_calls_rejected=True,
        private_feature_caches_cleared=(arm=='p68'),
        scope='One direct-API process per arm plus identical retained inputs/reference hashes and validation. No candidate trace or IPC parent. A single stream per arm is not a replicated speed experiment or a global RAM ceiling.'))
    print(name,'PASS',calls,'last private growth MiB',round(growth,3),flush=True)


def execute(mode, arm):
    log=BASE/'logs'/((f'pilot2-{arm}.log') if mode=='pilot' else f'{mode}-{arm}.log')
    env=dict(os.environ,TEMP=str(BASE/'tmp'),TMP=str(BASE/'tmp'),TMPDIR=str(BASE/'tmp'),
        PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='69',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
        MKL_NUM_THREADS='1',TOKENIZERS_PARALLELISM='false')
    with log.open('x',encoding='utf8') as handle:
        process=subprocess.run([str(PYTHON),'-s','-B','-u','-X','utf8',str(Path(__file__)),mode,'--arm',arm],
            cwd=BASE,env=env,stdout=handle,stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if process.returncode:raise RuntimeError(str(log))
    print('COMPLETE',mode,arm,flush=True)


def pilots():
    for arm in ('p66','p68'):execute('pilot',arm)


def prepare():
    for arm in ('p66','p68'):assert read(RESULTS/f'pilot2-{arm}/summary.json')['status']=='PASS'
    protected=read(SOURCE/'results_architecture_p68/prior-sha256.json')
    protected.update(read(SOURCE/'results_architecture_p68/release-receipt.json')['files_sha256'])
    protected['results_architecture_p68/release-receipt.json']=digest(SOURCE/'results_architecture_p68/release-receipt.json')
    for name,sha in protected.items():assert digest(SOURCE/name)==sha,name
    write(BASE/'source-protection.json',protected)
    docs=corpus()
    inputs=['results_architecture_p68/selection.json','results_architecture_p68/runtime-environment.json',
        'results_architecture_p56/p55-inputs.json','results_architecture_p56/task-inputs.json',
        'training_controls/architecture_p59/p59_support.py','training_controls/architecture_p60/p60_support.py']
    inputs += [p.relative_to(SOURCE).as_posix() for p in sorted((SOURCE/'results_architecture_p59/regression').glob('all-baseline-*.jsonl'))]
    inputs += [p.relative_to(SOURCE).as_posix() for p in sorted((SOURCE/'results_architecture_p56/encoded').glob('p21-*.jsonl'))]
    write(BASE/'protocol.json',dict(stage='P69',created_utc=datetime.now(timezone.utc).isoformat(),
        experiment_root=str(BASE),source_root=str(SOURCE),order=['p66','p68'],documents=2084,passes=3,
        selected_feature_limits=dict(identity=2048,descriptors=2048,hash_feature=0),input_sha256=object_digest(docs),
        input_files_sha256={n:digest(SOURCE/n) for n in inputs},
        experiment_sources_sha256={p.relative_to(BASE).as_posix():digest(p) for p in sorted((BASE/'scripts').glob('*.py'))},
        unchanged_runtime=True,closed_test_used=False,independent_accuracy_claim=False,packaging_in_this_stage=False,
        criteria=dict(functional='Every full result hash, ID list and UTF-8 round trip exact in all six passes; cache budgets and resource closure pass.',
            memory_reduction='Compare last-pass RSS of the two fresh processes; >=10% reduction is the predetermined long-stream memory observation target.',
            finite_plateau='Last-pass private-memory growth <=8 MiB, only a finite-stream diagnostic; no general leak or RAM-ceiling claim.',
            time='Analyze/decode and total times retained descriptively; one stream per arm does not establish a replicated speed percentage.'),
        all_new_experiment_writes_on_v=True,bytecode_cache_disabled=True,temp_root=str(BASE/'tmp')))
    print('P69 PROTOCOL FROZEN',len(protected),'protected source files',flush=True)


def run():
    protocol=verify_protocol()
    for arm in protocol['order']:execute('stream',arm)
    write(RESULTS/'execution-complete.json',dict(status='PASS'))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['pilot','pilots','prepare','stream','run'])
    parser.add_argument('--arm',choices=['p66','p68']);args=parser.parse_args()
    if args.mode in ('pilot','stream'):stream(args.arm,pilot=args.mode=='pilot')
    else:globals()[args.mode]()

