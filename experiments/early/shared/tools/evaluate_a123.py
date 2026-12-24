"""New corpus evaluation, with a single shared, label-free R5 raw cache per split."""
import argparse
import copy
import gzip
import json
import sys
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha, Runtime
from s06e_r5 import Tokenizer as R5, VERSION as R5_VERSION
from s06e_a123 import Tokenizer, annotate_features, read
from a123_measurement import measure, summarize
from validate_s06 import verify_objective
from evaluate_global import validate_graph

SOURCES = ['s06e_a123.py', 'a123_measurement.py', 'tools/evaluate_a123.py', 'A1-A2-A3-kosu-v1.json']


def make(condition):
    if condition == 'r5': return R5(), {}
    if condition.startswith('a1-'):
        arm = condition[3:]; config = {'arm': arm, 'weights': [1.] * 5}
    else:
        config = read(ROOT / 'models/a123' / (condition + '.json'))
    return Tokenizer(config['arm'], config['weights']), config


def main(condition, split):
    started = time.monotonic(); dest = ROOT / 'results_a123/eval' / condition / split
    if dest.exists(): raise RuntimeError('Refusing to overwrite evaluation')
    if split == 'test':
        seal = read(ROOT / 'results_a123/pre-test-seal.json')
        assert condition in seal['test_conditions']
        assert all(sha(ROOT / n) == h for n, h in seal['files'].items())
    refpath = ROOT / 'training/a1-large-v1' / (split + '.jsonl')
    hashes = {n: sha(ROOT / n) for n in SOURCES}
    hashes[str(refpath.relative_to(ROOT)).replace('\\','/')] = sha(refpath)
    rt, config = make(condition)
    if condition != 'r5':
        for name, h in rt.context_selector.a123_models.items():
            hashes['models/a123/' + config['arm'] + '/' + name] = h
        if condition.startswith('a3-'): hashes['models/a123/' + condition + '.json'] = sha(ROOT / 'models/a123' / (condition + '.json'))
    dest.mkdir(parents=True); save_json(dest / 'pre-evaluation-freeze.json', hashes)
    refs = [json.loads(line) for line in refpath.read_text(encoding='utf-8').splitlines()]
    cachedir = ROOT / 'results_a123/raw'; cachedir.mkdir(exist_ok=True)
    rawpath = cachedir / (split + '.jsonl.gz'); receipt = cachedir / (split + '-receipt.json')
    create_raw = not rawpath.exists()
    if not create_raw:
        meta = read(receipt); assert meta['sha256'] == sha(rawpath) and meta['reference_sha256'] == sha(refpath)
    source = gzip.open(rawpath, 'rt', encoding='utf-8') if not create_raw else None
    rawdest = gzip.open(rawpath, 'wt', encoding='utf-8', compresslevel=6) if create_raw else None
    allrows = []; blocks = 0; candidate_records = 0
    with gzip.open(dest / 'outputs.jsonl.gz', 'wt', encoding='utf-8', compresslevel=6) as output:
        for n, ref in enumerate(refs, 1):
            if source:
                rec = json.loads(next(source)); assert rec['id'] == ref['id']; raw = rec['raw_output']
            else:
                raw = rt._raw_schema_sentence(ref['text']); raw['tokenizer_version'] = R5_VERSION
                rawdest.write(json.dumps({'id': ref['id'], 'raw_output': raw}, ensure_ascii=False, separators=(',',':')) + '\n')
            assert raw['raw'] == ref['text']
            assert all(t['analysis']['search_complete'] for t in raw['tokens'])
            if condition == 'r5':
                out = rt.context_selector.apply(copy.deepcopy(raw)); out['tokenizer_version'] = R5_VERSION
                annotate_features(out, rt.context_selector)
            else:
                out = rt.analyze_prepared(raw)
            assert [t['analysis']['analyses'] for t in out['tokens']] == [t['analysis']['analyses'] for t in raw['tokens']]
            assert Runtime.reconstruct(out) == ref['text']; validate_graph(out)
            blocks += verify_objective(rt.context_selector, out)
            candidate_records += sum(len(t['analysis']['analyses']) for t in out['tokens'])
            allrows.extend(measure(ref, out))
            output.write(json.dumps({'id': ref['id'], 'output': out}, ensure_ascii=False, separators=(',',':')) + '\n')
            if n % 50 == 0: print(json.dumps({'stage':'EVAL', 'condition':condition, 'split':split, 'sentences':n, 'seconds':round(time.monotonic()-started,1)}), flush=True)
    if source: assert next(source, None) is None; source.close()
    if rawdest:
        rawdest.close(); save_json(receipt, {'sha256':sha(rawpath), 'reference_sha256':sha(refpath), 'sentences':len(refs),
                                           'contains_reference_labels':False, 'candidate_source':R5_VERSION})
    assert all(sha(ROOT / n) == h for n, h in hashes.items())
    with gzip.open(dest / 'word-metrics.jsonl.gz', 'wt', encoding='utf-8', compresslevel=6) as sink:
        for row in allrows: sink.write(json.dumps(row, ensure_ascii=False, separators=(',',':')) + '\n')
    result = {'status':'COMPLETE','condition':condition,'split':split,'config':config,'sentences':len(refs),
              'counts':summarize(allrows),'objective_blocks_verified':blocks,'candidate_records_verified':candidate_records,
              'source_hashes':hashes,'raw_cache_sha256':sha(rawpath),'outputs_sha256':sha(dest/'outputs.jsonl.gz'),
              'word_metrics_sha256':sha(dest/'word-metrics.jsonl.gz'),'seconds':round(time.monotonic()-started,2),
              'metric_scope':'SOURCE_PROJECTED_ORTHOGRAPHIC_UNITS; unresolved MWT and unaligned included in all-word denominator',
              'full_morpheme_path_accuracy_measured':False,'new_test':split=='test'}
    save_json(dest / 'summary.json', result)
    print(json.dumps({'stage':'EVAL_DONE', **{k:result[k] for k in ('condition','split','counts','seconds')}}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--condition',choices=['r5','a1-small','a1-large','a3-control','a3-hn'],required=True)
    p.add_argument('--split',choices=['dev','calib','test'],required=True); a=p.parse_args(); main(a.condition,a.split)
