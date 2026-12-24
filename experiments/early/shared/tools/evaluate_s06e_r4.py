"""Measure routing and accepted-analysis risk; BPE roundtrip is not accuracy."""
import collections, gzip, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import bootstrap
from common import save_json,sha,compatible
from s06e_r4bpe import Tokenizer
from s06e_r3 import make_runtime
from report_s05six import read,rows
import evaluation_common as ev

DEST = ROOT/'results_s06e_r4bpe'


def stream(path):
    with gzip.open(path,'rt',encoding='utf-8') as src:
        for line in src:
            if line.strip(): yield json.loads(line)


def gold_pairs(ref,out):
    byspan = {(t['start'],t['end']):t for t in out['tokens']}; cursor = 0
    for g in ref['tokens']:
        start = ref['text'].find(g['form'],cursor); end = start+len(g['form']) if start >= 0 else -1
        if start >= 0: cursor = end
        if g['upos'] != 'PUNCT': yield g,byspan.get((start,end))


def percentages(c):
    aligned = c['aligned_words']; accepted = c['morph_words']
    return {'aligned_denominator':aligned,'all_gold_denominator':c['gold_words'],
        'morph_route_percent_aligned':100*accepted/aligned if aligned else None,
        'fallback_percent_aligned':100*c['bpe_words']/aligned if aligned else None,
        'accepted_lemma_pos_precision_percent':100*c['morph_correct_lemma_pos']/accepted if accepted else None,
        'accepted_original_match_precision_percent':100*c['morph_correct_original']/accepted if accepted else None,
        'correct_morph_lemma_pos_percent_all_gold':100*c['morph_correct_lemma_pos']/c['gold_words'],
        'BPE_input_byte_percent':100*c['bpe_bytes']/c['input_bytes'] if c['input_bytes'] else 0,
        'BPE_output_ID_percent':100*c['bpe_ids']/c['output_ids'] if c['output_ids'] else 0}


def main():
    started = time.monotonic()
    if (DEST/'routing-summary.json').exists(): raise RuntimeError('Refusing to overwrite R4 evaluation')
    assert read(DEST/'contracts.json')['status'] == 'PASS'
    frozen = read(DEST/'historical-freeze.json'); assert all(sha(ROOT/n) == h for n,h in frozen.items())
    names = ['s06e_r4bpe.py','bpe_s06e_r4.py','morphology_s06e_r4.py','S06E-R4BPE-protokol.json',
        'tools/prepare_s06e_r4.py','tools/validate_s06e_r4.py','tools/evaluate_s06e_r4.py',
        'models/s06e-r4bpe/bpe.json','models/s06e-r4bpe/vocab.json','models/s06e-r4bpe/bundle.json']
    sources = {n:sha(ROOT/n) for n in names}; rt = Tokenizer(); policies = ['selective','available']
    counts = {p:{pool:collections.Counter() for pool in ['MAIN','CALIB','CHECK','RESERVE']} for p in policies}
    details = {p:[] for p in policies}; originals = collections.Counter()
    def score(pool,out,pairs,identifier):
        pairs = list(pairs)
        for policy in policies:
            encoded = rt.encode_from_analysis(out,policy); c = counts[policy][pool]
            assert rt.decode(encoded['input_ids']) == out['raw']; c['roundtrip_documents'] += 1
            byspan = {(s['start'],s['end']):s for s in encoded['spans'] if s['token_index'] is not None}
            c['input_bytes'] += len(out['raw'].encode('utf-8')); c['output_ids'] += len(encoded['input_ids'])
            c['pure_BPE_ids'] += len(rt.encode_bytes(out['raw'].encode('utf-8')))
            for s in encoded['spans']:
                if s['route'] == 'BPE':
                    c['bpe_bytes'] += len(out['raw'][s['start']:s['end']].encode('utf-8'))
                    c['bpe_ids'] += len(s['input_ids'])
            for g,t in pairs:
                c['gold_words'] += 1
                if t is None:
                    c['unaligned_words'] += 1
                    details[policy].append({'pool':pool,'document':identifier,'surface':g.get('surface',g.get('form')),'route':'UNALIGNED_REFERENCE','correct':False})
                    continue
                c['aligned_words'] += 1; s = byspan[t['start'],t['end']]
                a = t['context_decision']['preferred_analysis']
                literal = ev.match(a,g)
                broad = compatible(a,g,False) if pool in ['CALIB','CHECK'] else literal
                original = compatible(a,g) if pool in ['CALIB','CHECK'] else literal
                c['base_preferred_lemma_pos'] += broad; c['base_preferred_original'] += original
                if s['route'] == 'MORPH':
                    c['morph_words'] += 1; c['morph_correct_lemma_pos'] += broad; c['morph_correct_original'] += original
                    c['morph_wrong_lemma_pos'] += not broad; c['morph_wrong_original'] += not original
                else:
                    c['bpe_words'] += 1; c['reason:'+s['reason']] += 1
                    c['fallback_would_have_been_correct'] += broad
                details[policy].append({'pool':pool,'document':identifier,'surface':t['raw'],
                    'route':s['route'],'reason':s['reason'],'correct_lemma_pos':broad,'correct_original':original,
                    'gold_lemma':g['lemma'],'gold_pos':g['upos'],'preferred':ev.pair(a),'analysis_id':s['analysis_id']})
    docs = {d['id']:d for d in rows(ROOT/'upstream/base/evaluation/context-corpus.jsonl')}
    print('MAIN cached R3 routing',flush=True)
    for out in stream(ROOT/'results_s06e_r3/matched/context-runtime-decisions.jsonl.gz'):
        doc = docs[out['document_id']]; byspan = {(t['start'],t['end']):t for t in out['tokens']}
        pairs = [(g,byspan.get((g['document_start'],g['document_end']))) for sentence in doc['sentences'] for g in sentence['tokens'] if g['upos'] != 'PUNCT']
        score('MAIN',out,pairs,doc['id'])
    for pool in ['calib','check']:
        print(pool.upper()+' cached R3 routing',flush=True)
        refs = read(ROOT/f'upstream/training/{pool}256.json')
        saved = read(ROOT/f'results_s06e_r3/matched/{pool}.json')
        for ref,out in zip(refs,saved['outputs'],strict=True):
            assert ref['text'] == out['raw'] and ref['id'] == out['sentence_id']
            score(pool.upper(),out,gold_pairs(ref,out),ref['id'])
        del saved
    print('RESERVE R3 replay (full paths absent from historical reserve file)',flush=True)
    native = make_runtime()
    reserve = read(ROOT/'upstream/base/evaluation/imst-reserve128.json')['rows']
    for n,ref in enumerate(reserve,1):
        out = native.analyze_sentence(ref['text']); score('RESERVE',out,gold_pairs(ref,out),ref['id'])
        if n % 32 == 0: print('RESERVE '+str(n)+'/128',flush=True)
    baseline = read(ROOT/'results_s06e_r3/matched/summary.json')
    for p in policies:
        for pool,expected in [('MAIN',2655),('CALIB',2094),('CHECK',1942),('RESERVE',923)]:
            assert counts[p][pool]['base_preferred_lemma_pos'] == expected
        total = sum(counts[p].values(),collections.Counter()); assert total['gold_words'] == 10023
        assert total['base_preferred_original'] == 7352 and total['base_preferred_lemma_pos'] == 7614
        assert total['morph_words']+total['bpe_words'] == total['aligned_words']
        counts[p]['TOTAL'] = total
        save_json(DEST/(p+'-routing-rows.json'),details[p])
    result = {'status':'COMPLETE','id':'S06E-R4BPE-v0.1.0','primary_policy':'selective',
        'counts':counts,'rates':{p:{pool:percentages(c) for pool,c in pools.items()} for p,pools in counts.items()},
        'baseline':{'main_lemma_pos':{'correct':2655,'total':3000,'percent':88.5},
            'pooled_existing_lemma_pos':{'correct':7614,'total':10023,'percent':100*7614/10023},
            'heterogeneous_index':{'correct':7352,'total':10023,'normalized_percent_not_uniform_accuracy':100*7352/10023},
            'main_candidate_coverage_percent':100*2888/3000,'main_structural_first_percent':100*2265/3000},
        'R3_scores_reproduced':True,'R3_decisions_changed':False,'new_semantic_training':False,
        'BPE_training_evaluation_texts_used':False,'new_unseen_test':False,
        'unaligned_gold_words_not_counted_as_fallback':True,'source_hashes':sources,
        'historical_files_unchanged':len(frozen),'seconds':round(time.monotonic()-started,2)}
    rates = result['rates']['selective']['TOTAL']
    result['targets'] = {'base_semantic_92_met':False,
        'accepted_lemma_pos_precision_92_met':rates['accepted_lemma_pos_precision_percent'] >= 92,
        'morph_route_92_met_on_aligned':rates['morph_route_percent_aligned'] >= 92,
        'fallback_at_most_8_met_on_aligned':rates['fallback_percent_aligned'] <= 8,
        'lossless_byte_coverage':True,'semantic_OOV_solved':False}
    assert all(sha(ROOT/n) == h for n,h in frozen.items()) and all(sha(ROOT/n) == h for n,h in sources.items())
    save_json(DEST/'routing-summary.json',result)
    print(json.dumps({'rates':{p:result['rates'][p]['TOTAL'] for p in policies},'targets':result['targets'],'seconds':result['seconds']},ensure_ascii=False),flush=True)


if __name__ == '__main__': main()
