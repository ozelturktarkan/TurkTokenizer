"""Artificial provenance/router contracts; no corpus, model or fitted gate load."""
import copy
import json
from experiments.p167_scoped_a2.provenance import Proofs, Router, FIELD, clean


def check():
    keys=tuple(json.dumps(['x',p,[],p],separators=(',',':')) for p in ('ADJ','NOUN'))
    def decision(i,score):
        return {'candidate_paths':2,'path':{'key':keys[i]},'score':score,
                'context_evidence':{'features':{'ev_local_margin':2 if i==0 else -2}},'known_name_ambiguity':{'veto':False}}
    old,new=decision(1,2.),decision(0,3.)
    before={'total':(1.,2.),'local':(3.,1.),'context':(-2.,1.)}
    after={'total':(3.,1.),'local':(3.,1.),'context':(0.,0.)}
    p=Proofs('a3','base','a1')
    changed=p.vectors('x',keys,before,after,old,new)
    same=p.vectors('x',keys,after,after,new,new)
    class Gate:
        def __init__(self,answer):self.answer=answer;self.calls=0
        def decide(self,raw,d,complete,encodable):
            assert FIELD not in d
            self.calls+=1
            return {'accepted':self.answer,'reason':'FAKE','risk_score':None,'calibrated_probability':None}
    base,fresh=Gate(True),Gate(False);router=Router(p,base,fresh)
    assert router.decide('x',same,True,True)['p167_branch']=='P21_UNCHANGED'
    assert not router.decide('x',changed,True,True)['accepted']
    assert base.calls==fresh.calls==1 and clean(changed)==new
    failures=0
    def reject(fn):
        nonlocal failures
        try:fn()
        except ValueError:failures+=1
        else:raise AssertionError('Invalid provenance accepted')
    reject(lambda:p.resolve('x',new))
    reject(lambda:p.resolve('another',same))
    altered=copy.deepcopy(same);altered['path']['key']=keys[1]
    reject(lambda:p.resolve('x',altered))
    altered=copy.deepcopy(same);altered['known_name_ambiguity']['veto']=True
    reject(lambda:p.resolve('x',altered))
    reject(lambda:p.inactive_cache('x',old,old,(True,True),(True,True)))
    reject(lambda:p.inactive_cache('x',new,new,(True,False),(True,True)))
    # Same winner/total is insufficient: local/context vectors and evidence matter.
    altered_vectors=dict(after,local=(2.,1.),context=(1.,0.))
    reject(lambda:p.vectors('x',keys,after,altered_vectors,new,new))
    altered=copy.deepcopy(new);altered['context_evidence']['features']['ev_local_margin']=99
    reject(lambda:p.vectors('x',keys,after,after,new,altered))
    reject(lambda:p.vectors('x',keys+('extra',),after,after,new,new))
    assert clean(p.inactive_cache('x',new,new,(True,True),(True,True)))==new
    assert base.calls==fresh.calls==1
    from a23.runtime import BoundGate
    bound=BoundGate(router,scorer_id='a3',a1_contract_id='a1',model_id='composite')
    veto=copy.deepcopy(same);veto['known_name_ambiguity']['veto']=True
    missing=copy.deepcopy(same);missing['context_evidence']=None
    unsafe=[(None,True,True),(same,False,True),(same,True,False),(veto,True,True),(missing,True,True)]
    for d,complete,encodable in unsafe:
        assert not bound.decide('x',d,complete,encodable)['accepted']
    assert base.calls==fresh.calls==1, 'Safety rejection reached a delegate'
    return {'routing_branches_checked':2,'invalid_proofs_rejected':failures,
            'shared_safety_rejections':len(unsafe),'model_loaded':False,'corpus_scored':False}


if __name__=='__main__':print(json.dumps(check()))
