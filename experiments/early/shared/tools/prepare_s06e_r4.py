"""Freeze historical R3 and compile TRAIN-only BPE/morphology ID vocabulary."""
import collections, gzip, json, re, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import bootstrap
from common import save_json,sha
from fit_ngram import read_conllu
from runtime_s05 import make_runtime
from morphology_s06e_r4 import project,casing_variants,key
from bpe_s06e_r4 import train,ByteBPE


def main():
    started = time.monotonic(); dest = ROOT/'models/s06e-r4bpe'
    if dest.exists(): raise RuntimeError('Refusing to overwrite R4BPE model')
    historical = json.loads((ROOT/'results_s06e_r3/freeze.json').read_text(encoding='utf-8'))
    historical.update(json.loads((ROOT/'results_s06e_r3/delivery-manifest.json').read_text(encoding='utf-8'))['files'])
    assert all(sha(ROOT/n) == h for n,h in historical.items())
    save_json(ROOT/'results_s06e_r4bpe/historical-freeze.json',historical)
    split = json.loads((ROOT/'training/context-train-split.json').read_text(encoding='utf-8'))
    corpus = ROOT/'upstream/base/data/ngram/tr_imst-ud-train.conllu'
    assert sha(corpus) == split['source_sha256']
    allowed = set(split['fit_ids']); records = [r for r in read_conllu(corpus) if r['id'] in allowed]
    assert len(records) == len(allowed) == 3278
    counts = collections.Counter(m.group().encode('utf-8') for r in records for m in re.finditer(r'\s+|\S+',r['text']))
    model = train(counts); bpe = ByteBPE(model)
    for raw in counts: assert bpe.decode(bpe.encode(raw)) == raw
    print(json.dumps({'stage':'BPE_TRAINED','merges':len(model['merges']),'seconds':round(time.monotonic()-started,2)}),flush=True)
    rt = make_runtime(False); roots = {}; affixes = {}; processed = projected = 0
    for entry in rt.analyzer.lexicon.entries:
        for seed in rt.analyzer.lexicon.seed_variants(entry):
            for surface in casing_variants(seed):
                k = key([entry.id,surface]); roots[k] = {'kind':'ROOT','key':k,'surface':surface,
                    'lexeme_id':entry.id,'lemma':entry.lemma,'root_pos':entry.pos}
    cache = ROOT/'results_s05six/fit/train-candidates.jsonl.gz'; seen = set()
    with gzip.open(cache,'rt',encoding='utf-8') as src:
        for line in src:
            record = json.loads(line); seen.add(record['id'])
            for t in record['tokens']:
                for a in t['analysis']['analyses']:
                    processed += 1
                    parts = project(a,a['surface'])
                    if parts is None: continue
                    projected += 1
                    for part in parts:
                        for surface in casing_variants(part['surface']):
                            target = roots if part['kind'] == 'ROOT' else affixes
                            k = key([part['lexeme_id'],surface]) if part['kind'] == 'ROOT' else key([part['record_id'],part['morpheme_id'],surface])
                            target[k] = {**part,'key':k,'surface':surface}
    assert seen == allowed
    specials = [{'kind':'SPECIAL','name':name,'surface_hex':''} for name in ['PAD','BOS','EOS','RESERVED_3','RESERVED_4','RESERVED_5','RESERVED_6','RESERVED_7']]
    entries = specials + [{'kind':'BPE','local_id':i,'surface_hex':s} for i,s in enumerate(model['pieces_hex'])]
    ranges = {'special':[0,8], 'bpe':[8,len(entries)]}
    for name,items in [('root',roots),('affix',affixes)]:
        start = len(entries)
        for k in sorted(items):
            row = dict(items[k]); row['surface_hex'] = row.pop('surface').encode('utf-8').hex(); entries.append(row)
        ranges[name] = [start,len(entries)]
    vocab = {'format':'R4_MORPH_BPE_VOCAB_1','ranges_half_open':ranges,'entries':entries,
        'runtime_allocation':False,'IDs_stable_within_bundle_only':True}
    dest.mkdir(parents=True)
    save_json(dest/'bpe.json',model); save_json(dest/'vocab.json',vocab)
    dependencies = ['bpe_s06e_r4.py','morphology_s06e_r4.py','s06e_r4bpe.py','S06E-R4BPE-protokol.json',
        's06e_r3.py','context_s06e_r3.py','planner_s06e_r3.py','agreement_s06e_r3.py']
    bundle = {'id':'S06E-R4BPE-v0.1.0','format':'R4_BUNDLE_1',
        'files':{n:sha(dest/n) for n in ['bpe.json','vocab.json']},
        'dependencies':{n:sha(ROOT/n) for n in dependencies},
        'training':{'sentences':len(records),'source_sha256':sha(corpus),'split_sha256':sha(ROOT/'training/context-train-split.json'),
            'cache_sha256':sha(cache),'candidate_analyses':processed,'projectable_candidate_analyses':projected,
            'evaluation_labels_used':False,'BPE_raw_text_only':True},
        'counts':{'bpe_tokens':len(model['pieces_hex']),'root_variants':len(roots),'affix_variants':len(affixes),'vocabulary_size':len(entries)},
        'routing':{'primary':'selective','morphology_confidence_calibrated':False,'fallback_quota_forced':False}}
    save_json(dest/'bundle.json',bundle)
    assert all(sha(ROOT/n) == h for n,h in historical.items())
    save_json(ROOT/'results_s06e_r4bpe/prepare-summary.json',{'status':'PASS','bundle_sha256':sha(dest/'bundle.json'),
        'bundle':bundle,'seconds':round(time.monotonic()-started,2),'historical_files_unchanged':len(historical)})
    print(json.dumps({'stage':'COMPLETE','counts':bundle['counts'],'seconds':round(time.monotonic()-started,2)}),flush=True)


if __name__ == '__main__': main()
