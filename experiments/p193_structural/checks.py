"""Preparation-only synthetic contracts. Does not train or evaluate the corpus."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from experiments.p193_structural import learn,model,pilot
from stable_p21 import digest


def check():
    def key(raw,pos):
        return json.dumps([raw,pos,[],pos],separators=(",",":"))
    def path(raw,pos):
        k=key(raw,pos)
        return dict(key=k,root=raw,root_pos=pos,final_pos=pos,events=[],
                    parts=[dict(kind="ROOT",key=k,surface=raw)])
    raw="belge"
    paths=[path(raw,p) for p in ("NOUN","ADJ")]
    codec=SimpleNamespace(lookup={("ROOT",p["key"]):j+1 for j,p in enumerate(paths)},
                          decode=lambda ids:raw)
    assert model.shape(key("belge","NOUN"))==model.shape(key("masa","NOUN"))
    assert model.scope(raw,paths)
    for name in ("Belge","BELGE","belge'nin","belge2"):
        assert not model.scope(name,paths)
    assert not model.scope(raw,paths+[path(raw,"PROPN")])
    assert not model.scope(raw,[dict(paths[0],name_reading_provenance={"kind":"TITLE"})])

    class Base:
        a1_contract_id="A1"
        model_id="base"
        def score(self,words,i,keys):
            local=tuple(float(model.parse(k)[1]=="NOUN") for k in keys)
            return Scores(local,local,(0.,)*len(keys))
    class Prior:
        model_id="parent"
        def __init__(self):
            self.reason="P180_BPE"
        def decide(self,*args):
            return dict(reason=self.reason,accepted=self.reason=="ACCEPT",risk_score=.4,calibrated_probability=None)
    prior=Prior()
    provider=SimpleNamespace(candidates=lambda w:dict(search_complete=True,paths=paths))
    parent=SimpleNamespace(a1_contract_id="A1",scorer=Base(),codec=codec,analyzer=provider,gate=prior)
    parent.ranker=checked_ranker(parent.scorer)
    words=(raw,)
    with TemporaryDirectory(dir=model.BASE) as tmp:
        directory=Path(tmp)
        struct=directory/"structure.json"
        struct.write_text(json.dumps({"weights":{"LR:BREAK/BREAK":{model.shape(key(raw,"ADJ")):2.}}}),encoding="utf8")
        scorer=model.Scorer(parent,model.Inventory(provider),struct)
        configs={}
        for arm,layer in (("A2",parent.scorer),("A3_A2",scorer)):
            ranker=model.Ranker(parent,layer,arm)
            d=ranker.choose(words,0,paths,codec)
            assert model.MARK in d and d["path"]["key"]==paths[int(arm=="A3_A2")]["key"]
            x=d[model.MARK]["x"]
            configs[arm]=dict(arm=arm,a1="A1",a3=layer.model_id,parent="parent",code=digest(model.BASE/"model.py"),
                              fit_code=digest(model.BASE/"learn.py"),cut=0.,weights=[0.]*len(x))
            gate=BoundGate(model.Gate(prior,configs[arm],arm),scorer_id=layer.model_id,a1_contract_id="A1",model_id="gate")
            assert gate.decide(raw,d,True,True)["accepted"] and not gate.decide(raw,d,False,True)["accepted"]
            assert not gate.decide(raw,d,True,False)["accepted"]
            assert not model.Gate(prior,dict(configs[arm],cut=None),arm).decide(raw,d,True,True)["accepted"]
            for reason in ("ACCEPT","P185_PLURAL_OWNER_CONFLICT","P21_KNOWN_NAME_ROOT_AMBIGUITY"):
                prior.reason=reason
                same=ranker.choose(words,0,paths,codec)
                assert model.MARK not in same and gate.decide(raw,same,True,True)==prior.decide()
            prior.reason="P180_BPE"
        (directory/"gates.json").write_text(json.dumps(configs),encoding="utf8")
        for arm,layer in (("A2",parent.scorer),("A3_A2",scorer)):
            tok=model.bind(parent,layer,arm,directory)
            d=tok.ranker.choose(words,0,paths,codec)
            assert tok.gate.scorer_id==tok.scorer.model_id and tok.gate.decide(raw,d,True,True)["accepted"]
    rows=[dict(x=[4.],document="a",root="x",outcome="correct"),
          dict(x=[3.],document="b",root="y",outcome="correct"),
          dict(x=[2.],document="b",root="z",outcome="wrong")]
    assert learn.threshold(rows,[1.])==(3.,2)
    assert learn.threshold(rows[:1],[1.])==(None,0)
    assert learn.threshold(rows+[dict(rows[-1],x=[3.],outcome="unknown")],[1.])==(None,0)
    assert learn.threshold(rows,None)==(None,0)
    assert model.proper(key("ankara","PROPN")) and not model.proper(None)
    plan=pilot.plan_and_verify()
    assert plan["fit_documents"] and plan["threshold_documents"]
    print("P193 hazırlığı doğrulandı. Sentetik A3 seçimi, ayrı A2 kapıları, belge eşiği ve özel ad koruması geçti.")
