"""Artificial syntax/candidate/provenance checks, no model or corpus execution."""
import copy
import json
from types import SimpleNamespace
from a23.runtime import Scores
from a23.model_p168 import Scorer,Proofs
from experiments.p168_noun_guard.rules import noun_list_evidence
from experiments.p167_scoped_a2.check_contract import check as parent_check


def key(root,pos,events=None):return json.dumps([root,pos,events or [],pos],ensure_ascii=False,separators=(',',':'))


class Provider:
    def __init__(self,entries,incomplete=()):self.entries=entries;self.incomplete=set(incomplete);self.calls=0
    def candidates(self,raw):
        self.calls+=1
        return {'search_complete':raw not in self.incomplete,'paths':[{'key':k} for k in self.entries.get(raw,())]}


def check():
    words=('yengeç',',','tilki',',','kurt','ve','kuş','gibi','hayvanlara')
    data={w:[key(w,'NOUN')] for w in ('yengeç','tilki','kurt','kuş')}
    data['tilki']+=[key('tilki','ADJ')];data['kurt']+=[key('kurt','ADJ')]
    data['hayvanlara']=[key('hayvan','NOUN',[['NUMBER_PL','-'],['CASE_DAT','-']])]
    evidence=noun_list_evidence(words,2,Provider(data));assert evidence
    assert evidence['noun_anchor_indices']==[0,6]
    # Same structural condition works without any target-word whitelist.
    other=('elma',',','nesne','ve','armut','gibi','ürünler')
    entries={w:[key(w,'NOUN')] for w in ('elma','nesne','armut')}
    entries['nesne']+=[key('nesne','ADJ')];entries['ürünler']=[key('ürün','NOUN',[['NUMBER_PL','-']])]
    assert noun_list_evidence(other,2,Provider(entries))
    negatives=[(words,2,Provider(data,{'yengeç'})),(words,2,Provider(data,{'hayvanlara'})),
        (words,2,Provider({**data,'kuş':[key('kuş','ADJ')]})),
        (words,2,Provider({**data,'kuş':[key('kuş','NOUN'),key('kuş','ADJ')]})),
        (words,2,Provider({**data,'hayvanlara':[key('hayvan','NOUN')]})),
        (words,2,Provider({**data,'hayvanlara':data['hayvanlara']+[key('hayvan','ADJ')]})),
        (('kuş',',','tilki','ve','kuş','gibi','hayvanlara'),2,Provider(data)),
        (('tilki','ve','kuş','gibi','hayvanlara'),0,Provider(data)),
        (('yengeç',',','tilki',',','kuş','gibi','hayvanlara'),2,Provider(data)),
        (('yengeç',',','tilki','ve','kuş','olur'),2,Provider(data)),
        (('radikal','sağın','kazanmasına'),0,Provider(data)),
        (('çekirdek','değerler'),0,Provider(data)),
        (('lirik','fok','destanı'),0,Provider(data)),
        (('maksat','hasıl','olur'),1,Provider(data))]
    adj_words=('ceberut',',','ters','ve','huysuz','gibi','insanlar')
    adj_data={w:[key(w,'ADJ')] for w in ('ceberut','ters','huysuz')}
    adj_data['insanlar']=[key('insan','NOUN',[['NUMBER_PL','-']])]
    negatives.append((adj_words,0,Provider(adj_data)))
    for w,i,p in negatives:assert noun_list_evidence(w,i,p) is None
    scorer=Scorer.__new__(Scorer);scorer.provider=Provider(data)
    scorer.model_id='synthetic-p168';scorer.a1_contract_id='a1';scorer.base=SimpleNamespace(model_id='p21')
    keys=(key('tilki','ADJ'),key('tilki','NOUN'))
    before=Scores((1.,2.),(3.,1.),(-2.,1.))
    after,guard=scorer.transform(words,2,keys,before)
    assert after is before and guard
    no_guard,proof=scorer.transform(('radikal','sağın'),0,keys,before)
    assert not proof and no_guard.total==(3.,1.)
    inactive=Scores((3.,1.),(3.,1.),(0.,0.));calls=scorer.provider.calls
    assert scorer.transform(words,2,keys,inactive)==(inactive,None) and scorer.provider.calls==calls
    d={'candidate_paths':2,'path':{'key':keys[1]},'score':2.}
    registry=Proofs(scorer)
    to_dict=lambda s:{k:getattr(s,k) for k in ('total','local','context')}
    stamped=registry.vectors(words,2,keys,to_dict(before),to_dict(after),d,d)
    assert registry.resolve('tilki',stamped)[0] is False
    rejected=0
    for fn in [lambda:registry.vectors(words,2,keys,to_dict(before),to_dict(no_guard),d,{'candidate_paths':2,'path':{'key':keys[0]},'score':3.}),
               lambda:registry.resolve('another',stamped),lambda:registry.resolve('tilki',d)]:
        try:fn()
        except ValueError:rejected+=1
        else:raise AssertionError('P168 invalid proof accepted')
    return {'positive_structural_cases':2,'negative_context_cases':len(negatives),
            'new_invalid_proofs_rejected':rejected,'parent_scope_contract':parent_check(),
            'model_loaded':False,'corpus_scored':False}


if __name__=='__main__':print(json.dumps(check()))
