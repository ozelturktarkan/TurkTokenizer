"""Historical recovery/regression reporting, preserving the original pool matchers."""
import argparse
import collections
import gzip
import json
import sys
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import bootstrap
from bootstrap import UPSTREAM
from common import compatible,align_gold,sha,save_json,Runtime
from report_s05six import read,rows
from evaluate_a123 import make
from evaluate_global import validate_graph
from validate_s06 import verify_objective
import evaluation_common as ev


def pool_data(pool):
    baseline=ROOT/'results_s06e_r5/lexical'
    if pool=='main':
        refs=rows(UPSTREAM/'base/evaluation/context-corpus.jsonl')
        with gzip.open(baseline/'context-runtime-decisions.jsonl.gz','rt',encoding='utf-8') as src:before=[json.loads(l) for l in src]
    elif pool in ('calib','check'):
        refs=read(UPSTREAM/f'training/{pool}256.json');before=read(baseline/(pool+'.json'))['outputs']
    else:
        refs=read(UPSTREAM/'base/evaluation/imst-reserve128.json')['rows']
        with gzip.open(baseline/'reserve-runtime.jsonl.gz','rt',encoding='utf-8') as src:before=[json.loads(l) for l in src]
    return refs,before


def pairs(pool,ref,out):
    if pool=='main':
        spans={(t['start'],t['end']):t for t in out['tokens']}
        return [(g,spans.get((g['document_start'],g['document_end']))) for s in ref['sentences'] for g in s['tokens'] if g['upos']!='PUNCT']
    return list(align_gold(ref,out))


def main(condition,pools):
    started=time.monotonic();rt,config=make(condition)
    hnids={json.loads(l)['id'] for l in (ROOT/'training/a1a2a3-v0.1/hard-negatives.jsonl').read_text(encoding='utf-8').splitlines()}
    for pool in pools:
        dest=ROOT/'results_a123/history'/condition/pool
        if dest.exists():raise RuntimeError('Historical evaluation exists')
        dest.mkdir(parents=True);refs,baseline=pool_data(pool);counts=collections.Counter();metrics=[];blocks=0
        def broad(a,g):return compatible(a,g,False) if pool in ('calib','check') else ev.match(a,g)
        def original(a,g):return compatible(a,g) if pool in ('calib','check') else ev.match(a,g)
        hashes={n:sha(ROOT/n) for n in ('s06e_a123.py','tools/evaluate_a123_history.py')}
        with gzip.open(dest/'outputs.jsonl.gz','wt',encoding='utf-8',compresslevel=6) as sink:
            for n,(ref,before) in enumerate(zip(refs,baseline,strict=True),1):
                out=rt.analyze_sentence(ref['text']);validate_graph(out);assert Runtime.reconstruct(out)==ref['text']
                assert out['raw']==before['raw']
                assert [t['analysis']['analyses'] for t in out['tokens']]==[t['analysis']['analyses'] for t in before['tokens']]
                blocks+=verify_objective(rt.context_selector,out)
                oldpairs=pairs(pool,ref,before);newpairs=pairs(pool,ref,out)
                for index,((g,t),(_,old)) in enumerate(zip(newpairs,oldpairs,strict=True)):
                    d=t.get('context_decision',{}) if t else {};old_d=old.get('context_decision',{}) if old else {}
                    p=d.get('preferred_analysis');sel=d.get('selected_analysis');bp=old_d.get('preferred_analysis')
                    aa=t['analysis']['analyses'] if t else [];good=broad(p,g);was=broad(bp,g)
                    ident=g.get('id',ref['id']+':'+str(index))
                    row={'id':ident,'document_id':ref['id'],'surface':g.get('surface',g.get('form')),
                         'words':1,'aligned':t is not None,'candidate_lemma_pos':any(broad(a,g) for a in aa),
                         'preferred_lemma_pos':good,'preferred_original':original(p,g),
                         'selected':sel is not None,'selected_correct_original':original(sel,g),
                         'selected_wrong_original':sel is not None and not original(sel,g),
                         'fixed_vs_R5':good and not was,'regressed_vs_R5':was and not good,
                         'MAIN_252_target':ident in hnids,'MAIN_252_recovered':ident in hnids and good,
                         'before_preferred':ev.pair(bp),'preferred':ev.pair(p),'gold':g}
                    counts.update({k:row[k] for k in ('words','aligned','candidate_lemma_pos','preferred_lemma_pos','preferred_original',
                                  'selected','selected_correct_original','selected_wrong_original','fixed_vs_R5','regressed_vs_R5',
                                  'MAIN_252_target','MAIN_252_recovered')});metrics.append(row)
                sink.write(json.dumps({'id':ref['id'],'output':out},ensure_ascii=False,separators=(',',':'))+'\n')
                if n%50==0:print(json.dumps({'stage':'HISTORY','condition':condition,'pool':pool,'documents':n,'seconds':round(time.monotonic()-started,1)}),flush=True)
        assert all(sha(ROOT/n)==h for n,h in hashes.items())
        counts['preferred_lemma_pos_pct']=100*counts['preferred_lemma_pos']/counts['words']
        with gzip.open(dest/'word-metrics.jsonl.gz','wt',encoding='utf-8',compresslevel=6) as sink:
            for row in metrics:sink.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
        result={'status':'COMPLETE','condition':condition,'pool':pool,'counts':dict(counts),'config':config,'source_hashes':hashes,
                'objective_blocks_verified':blocks,'same_R5_candidate_objects':True,'new_unseen_test':False,
                'MAIN_training_exposed':condition=='a3-hn','outputs_sha256':sha(dest/'outputs.jsonl.gz')}
        save_json(dest/'summary.json',result)
        print(json.dumps({'stage':'HISTORY_DONE','condition':condition,'pool':pool,'counts':dict(counts)},ensure_ascii=False),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--condition',choices=['a1-small','a1-large','a3-control','a3-hn'],required=True)
    p.add_argument('--pools',nargs='+',choices=['main','calib','check','reserve'],default=['main','calib','check','reserve'])
    a=p.parse_args();main(a.condition,a.pools)
