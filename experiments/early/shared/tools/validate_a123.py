"""Contracts for weighted scoring, schema, unchanged candidates, A2 and frozen IDs."""
import copy
import gzip
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import bootstrap
from common import sha,save_json,Runtime
from s06e_r5 import Tokenizer as R5
from s06e_r5bpe import Tokenizer as R5Codec
from s06e_a123 import Tokenizer,VERSION,read,apply_a2,annotate_features
from s06e_a123bpe import Tokenizer as Codec
from a123_measurement import measure,a2_accept
from a123_ranking import contrast,components,breakdown
from audit_s05_ua_scores import capture_configurations,best,close
from validate_s06 import verify_objective,fixture_results
from validate_s05_ablation import agreement_diagnostic
from validate_s05six import diagnostic
from evaluate_global import validate_graph


def main():
    dest=ROOT/'results_a123/contracts.json'
    if dest.exists():raise RuntimeError('Contract results exist')
    frozen=read(ROOT/'results_a123/historical-freeze.json');assert all(sha(ROOT/n)==h for n,h in frozen.items())
    with gzip.open(ROOT/'results_a123/ranking/control/round-1-contrasts.jsonl.gz','rt',encoding='utf-8') as src:
        replay_control=[json.loads(l) for l in src]
    with gzip.open(ROOT/'results_a123/ranking/hn/round-1-contrasts.jsonl.gz','rt',encoding='utf-8') as src:
        replay_hn=[json.loads(l) for l in src]
    assert len(replay_control)==512 and len(replay_hn)==764
    assert replay_control==replay_hn[:512]
    raw=R5(context_enabled=False)
    texts=['Ben çocuğum.','Benim çocuğum uyudu.','Sen küçüksün.','Çocuk güle güle geldi.','Yemeğinizi yiyin.',
           'Rapor yeniden yazdırıldı.','Gül.','Ali kitabı okurken Ayşe geldi.',"  I\u0307zmir’e 3,5 14.30'da\tgit.\r\n",'',
           'çocuğum 😀 güle, güle.','Güle\ngüle.','Oraları daha önce gördüm.','Bugün hangi kitabı okuyorsun?']
    originals={text:raw.analyze_sentence(text) for text in texts}
    configs={'a1-small':{'arm':'small','weights':[1.]*5},'a1-large':{'arm':'large','weights':[1.]*5},
             'component-contract':{'arm':'small','weights':[.7,.5,1.3,.8,1.7]}}
    for name in ('a3-control','a3-hn'):configs[name]=read(ROOT/'models/a123'/(name+'.json'))
    results={};objectives=decompositions=candidates=0
    for name,config in configs.items():
        rt=Tokenizer(config['arm'],config['weights']);capture_configurations(rt)
        for text in texts:
            out=rt.analyze_sentence(text);s=rt.context_selector;before=originals[text]
            assert Runtime.reconstruct(out)==text;validate_graph(out)
            assert [(t['raw'],t['start'],t['end'],t['analysis']['analyses']) for t in before['tokens']]==[
                (t['raw'],t['start'],t['end'],t['analysis']['analyses']) for t in out['tokens']]
            candidates+=sum(len(t['analysis']['analyses']) for t in out['tokens']);objectives+=verify_objective(s,out)
            for sol in out['global_solutions']:
                block=sol['indices'];values=components(s,out,block);cap=s.audit_captured[tuple(block)]
                choice=best(s,out,block,cap,values);close(choice[0],sol['score'])
                breakdown(s,out,block,choice,values);decompositions+=1
            old_ids=[(t['context_decision'].get('preferred_analysis') or {}).get('analysis_id') for t in out['tokens']]
            projected=copy.deepcopy(out);apply_a2(projected,{'lemma_threshold':8.,'feature_threshold':6.})
            assert old_ids==[(t['context_decision'].get('preferred_analysis') or {}).get('analysis_id') for t in projected['tokens']]
            # Threshold application and offline calibration must agree exactly.
            ref={'id':'contract','document_id':'contract','units':[{'form':t['raw'],'start':t['start'],'end':t['end'],
                 'punctuation':False,'gold':None,'projection':'CONTRACT_ONLY'} for t in out['tokens']]}
            metrics=measure(ref,out)
            assert [a2_accept(r,{'lemma_threshold':8.,'feature_threshold':6.}) for r in metrics]==[
                (t['decision_layers'].get('A2') or {}).get('accepted',False) for t in projected['tokens']]
        first=rt.analyze_sentence('Ben çocuğum.');rt.analyze_sentence('Benim çocuğum uyudu.');again=rt.analyze_sentence('Ben çocuğum.')
        assert first==again
        replay=rt.analyze_prepared(originals['Ben çocuğum.'])
        assert [t['context_decision'] for t in replay['tokens']]==[t['context_decision'] for t in again['tokens']]
        assert rt.analyze_word('çocuğum')['tokenizer_version']==VERSION
        assert rt.analyze_word('çocuğum',1)['output_inventory_complete'] is False
        if name!='component-contract':
            agreement=agreement_diagnostic(rt);seg=diagnostic(rt);fixtures=fixture_results(rt)
            details={'agreement':agreement,'segmentation':seg,'fixtures':fixtures}
            save_json(ROOT/'results_a123/diagnostics'/(name+'.json'),details)
            results[name]={'agreement':agreement['counts'],'segmentation':seg['preferred'],
                           'segmentation_path_matches':seg['path_matches'],'fixtures':fixtures['passed_preferred_path_cases']}
        print(json.dumps({'stage':'CONTRACTS_ARM','condition':name,'checks':len(texts)}),flush=True)
    prior=R5Codec();codec=Codec('small')
    assert codec.entries==prior.entries and codec.surfaces==prior.surfaces and codec.ranges==prior.ranges
    ids=len(codec.entries);del prior
    allbytes=bytes(range(256));assert codec.decode_bytes(codec.encode_bytes(allbytes))==allbytes
    chosen=read(ROOT/'results_a123/A3-selection.json')['config'];a2=read(ROOT/'results_a123/A2-selection.json')['config']
    from s06e_a123bpe import _LazyNative
    codec.native=_LazyNative(chosen['arm'],chosen['weights'],a2)
    codec.a123_arm=chosen['arm'];codec.a123_weights=chosen['weights'];codec.a123_a2=a2
    samples=['','  \t\r\n','Ben çocuğum.','Zürich 😀 xyznotknown123',"I\u0307zmir’e geldik.",'```python\nx = 3\n```',
             'Oku: https://example.org/x?q=ç ve `a + b`.', 'a'*150]
    bytecount=0
    for text in samples:
        out=codec.analyze_sentence(text,True);assert codec.decode(out['input_ids'])==text;bytecount+=len(text.encode('utf-8'))
        for s in out['spans']:
            if s.get('morphology_bypassed'):assert s['route']=='BPE'
    try:codec.encode_from_analysis({'tokenizer_version':'S06E-R5-Lexical-v0.1.0'})
    except ValueError:pass
    else:raise AssertionError('Version mismatch accepted')
    assert all(sha(ROOT/n)==h for n,h in frozen.items())
    result={'status':'PASS','historical_files_verified':len(frozen),'scored_objective_blocks':objectives,
            'A3_first_round_shared_replay_exactly_identical':True,
            'independent_component_decompositions':decompositions,'candidate_records_preserved':candidates,
            'A2_online_offline_acceptance_equivalent':True,'A2_never_changes_preferred_analysis':True,
            'R5_vocabulary_entries_unchanged':ids,'all_256_bytes_roundtrip':True,
            'live_hybrid_roundtrip_texts':len(samples),'live_hybrid_roundtrip_bytes':bytecount,
            'version_mismatch_rejected':True,'diagnostics':results}
    save_json(dest,result);print(json.dumps(result,ensure_ascii=False),flush=True)


if __name__=='__main__':main()
