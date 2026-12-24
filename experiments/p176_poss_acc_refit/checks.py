import json

from experiments.p176_poss_acc_refit.model import ACC, POSS, features, fit, scope, target_id, reference_id
from experiments.p176_poss_acc_refit.pilot import threshold


def check():
    def key(mid):
        return json.dumps(["kitap","NOUN",[[mid,"-"]],"NOUN"],ensure_ascii=False,separators=(",",":"))
    keys = [key(ACC),key(POSS)]
    assert scope(keys) and not scope(keys[:1])
    assert not scope(keys+[keys[0].replace("kitap","kit")])
    assert not scope(keys+[json.dumps(["kitap","NOUN",[[POSS,"-"],[ACC,"-"]],"NOUN"])])
    toy = [dict(words=("onun","kitabı","var"),index=1,keys=keys,gold_key=keys[1]),
           dict(words=("bu","kitabı","okudu"),index=1,keys=keys[::-1],gold_key=keys[0])]
    weights = fit(toy)["weights"]
    for r in toy:
        def score(k):
            return sum(weights.get(f,0) for g in features(r["words"],r["index"],k) for f in g)
        assert max(r["keys"],key=score) == r["gold_key"]
    # Ties cannot be split to make the wrong-accept budget look better.
    items = [(.9,True,True),(.8,True,True),(.8,True,False),(.7,False,False)]
    assert threshold(items,0,0)==.9 and threshold(items,1,0)==.8
    assert threshold([(.9,False,False)],0,0) is None
    class Codec:
        lookup = {("ROOT","root"):0, ("AFFIX","one"):1, ("AFFIX","two"):2}
        entries = [{"key":k} for k in ("root","one","two")]
        def decode(self,ids):
            return "kitabı"
    codec = Codec()
    root = dict(kind="ROOT",key="root",surface="kitab")
    def real(k):
        return dict(key=keys[0],parts=[root,dict(kind="AFFIX",key=k,surface="ı",morpheme_id=ACC)])
    assert target_id(real("one"),codec,"kitabı")==1
    assert reference_id({"paths":[real("one"),real("two")]},keys[0],codec,"kitabı") is None
    assert reference_id({"paths":[real("one"),real("one")]},keys[0],codec,"kitabı")==1
