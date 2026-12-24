"""Regression for inventory overlap without changes to the protected decision."""
import hashlib
import json
from pathlib import Path
import tempfile


def check():
    from experiments.p169_poss_acc_evidence.run import protection
    def key(root,pos,events=()):return json.dumps([root,pos,list(events),pos],separators=(',',':'))
    adj=key('kuru','ADJ');noun=key('kuru','NOUN')
    poss=key('kur','NOUN',[['POSS_3_SING','-']]);acc=key('kur','NOUN',[['CASE_ACC','-']])
    temp_root=Path(__file__).resolve().parents[2]/'tmp'
    temp_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='p169-scope-check-',dir=temp_root) as tmp:
        folder=Path(tmp).resolve()
        assert folder.is_relative_to(temp_root.resolve())
        parent=folder/'source';out=folder/'out';parent.mkdir();out.mkdir()
        def save(path,value):path.write_text(json.dumps(value),encoding='utf8')
        for split,groups in (('dev',{'adj59':59,'noun45':45,'radikal2':2,'A2_six':6}),('calib',{'tilki1':1})):
            controls={};ledger=[]
            for name,count in groups.items():
                rows=[]
                for index in range(count):
                    identity=name+str(index)
                    decision={'key':adj,'correct':True,'accepted':True}
                    rows.append({'id':identity,'unit':0,'raw':'kuru','p21':decision.copy(),'p168':decision.copy()})
                    keys=[adj,noun]
                    if name=='adj59' and index==0:keys += [poss,acc]
                    ledger.append({'id':identity,'unit':0,'keys':keys})
                controls[name]={'rows':rows}
            save(parent/(split+'-controls.json'),controls);save(parent/(split+'-score-ledger.json'),ledger)
        save(parent/'result.json',{'state':'COMPLETE','DEV_counts':{},'CALIB_counts':{},'a3_model_id':'fixture-a3','a2_model_id':'fixture-a2'})
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in parent.iterdir()}
        config={'protected_run':str(parent),'score_changes':False,'new_model_or_A2':False}
        report=protection(config,out)
        assert report['groups']['adj59']['narrow_pair_scope_hits']==1
        assert report['groups']['adj59']['frozen_selection_in_pair']==0
        rows=json.loads((out/'protected-control-records.json').read_text(encoding='utf8'))
        assert len(rows)==113 and all(not r['live_decision_changed'] for r in rows)
        assert rows[0]['P169_pair_scope']==[{'poss':poss,'acc':acc}]
        assert rows[0]['frozen_P168']['key']==adj and rows[0]['frozen_P168']['accepted']
        assert all(hashlib.sha256((parent/n).read_bytes()).hexdigest()==h for n,h in hashes.items())
        for field in ('score_changes','new_model_or_A2'):
            try:protection({**config,field:True},out)
            except AssertionError as exc:assert str(exc)=='P169_PROTECTION_REQUIRES_OBSERVER_ONLY'
            else:raise AssertionError('MUTATING_MODE_NOT_REJECTED')
    return {'candidate_overlap_preserved':1,'protected_fixture_records':113,
            'source_files_unchanged':True,'mutating_modes_rejected':2,'real_corpus_read':False}
