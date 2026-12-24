"""Preparation-only tests on a fabricated ambiguity with two physical suffix IDs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from a23.runtime import Scores, checked_ranker
from experiments.p195_chain_selector import learn, model


def check():
    raw = "gülü"
    def path(root, pos, event, root_id, suffix):
        events = [[event,pos]]
        key = json.dumps([root,pos,events,pos], ensure_ascii=False, separators=(",",":"))
        return dict(key=key, root=root, root_pos=pos, final_pos=pos, events=events,
                    parts=[dict(kind="ROOT",key=root_id,surface="gül"),dict(kind="AFFIX",key=suffix,surface="ü")])
    poss = path("gül","NOUN","POSS_3SG","noun","poss")
    acc = path("gül","NOUN","CASE_ACC","noun","acc")
    wrong_root = path("gülmek","NOUN","OTHER","noun","acc")
    wrong_pos = path("gül","VERB","AGR_3SG","noun","acc")
    alt_id = path("gül","NOUN","CASE_GEN","other","acc")
    same_ids = path("gül","NOUN","CASE_DAT","noun","poss")
    missing = path("gül","NOUN","CASE_INS","noun","missing")
    paths = [poss,acc,wrong_root,wrong_pos,alt_id,same_ids,missing]
    codec = SimpleNamespace(lookup={("ROOT","noun"):1,("ROOT","other"):2,("AFFIX","poss"):3,("AFFIX","acc"):4},
                            decode=lambda ids:raw)
    class Base:
        model_id = "base"
        a1_contract_id = "A1"
        def score(self,words,i,keys):
            local = tuple(float(k==poss["key"]) for k in keys)
            return Scores(local,local,(0.,)*len(keys))
    class Prior:
        model_id = "prior"
        reason = "P180_BPE"
        def decide(self,*args):
            return dict(accepted=self.reason=="ACCEPT",reason=self.reason,risk_score=.3,calibrated_probability=None)
    class Provider:
        def candidates(self, w):
            return dict(search_complete=True, paths=paths if w==raw else [])
    class Inv:
        provider = Provider()
        def context(self, words, i):
            return "L:X","R:X","LR:"+words[-1]
    base, prior, inv = Base(), Prior(), Inv()
    parent = SimpleNamespace(a1_contract_id="A1",scorer=base,gate=prior,codec=codec,analyzer=inv.provider,
                             ranker=checked_ranker(base))
    shape = model.structural.shape
    physical = model.physical_paths(raw,paths,codec)
    assert model.rivals(poss["key"],physical) == {acc["key"]}
    assert not model.scope(raw,paths+[path("gül","PROPN","CASE_ACC","noun","acc")])
    assert not model.scope(raw,[dict(poss,name_reading_provenance={"kind":"TITLE"}),acc])
    assert not any(model.scope(w,paths) for w in ("Gülü","GÜLÜ","gül’ü"))
    with TemporaryDirectory(dir=model.BASE) as tmp:
        out = Path(tmp)
        table = out/"structure.json"
        weights = {shape(p["key"]):5. for p in paths if p not in (acc,poss)}
        weights[shape(acc["key"])] = 2.
        table.write_text(json.dumps(dict(weights={"LR:gördü":weights})),encoding="utf8")
        scorer = model.Scorer(parent,inv,table)
        rank = model.Ranker(parent,scorer)
        words = (raw,"gördü")
        d = rank.choose(words,0,paths,codec)
        assert d[model.MARK]["channel"] == "switch" and d["path"]["key"] == acc["key"]
        assert d[model.MARK]["ids"] == (1,4)
        kept = rank.choose((raw,"vardı"),0,paths,codec)
        assert kept[model.MARK]["channel"] == "keep" and kept["path"]["key"] == poss["key"]
        original = parent.ranker.choose(words,0,paths,codec)
        assert d == rank.update(words,0,paths,codec,original,prior.decide(),True)
        assert rank.update(words,0,paths,codec,original,prior.decide(),False) is original
        for reason in ("ACCEPT","P185_PLURAL_OWNER_CONFLICT"):
            prior.reason = reason
            assert model.MARK not in rank.choose(words,0,paths,codec)
        prior.reason = "P180_BPE"
        row = dict(weights=[0.]*len(d[model.MARK]["x"]),cut=0.)
        cfg = dict(model.identity(parent,scorer),channels={"switch":row,"keep":dict(row,cut=None)})
        file = out/"gate.json"
        file.write_text(json.dumps(cfg),encoding="utf8")
        tok = model.bind(parent,scorer,out)
        assert tok.gate.decide(raw,d,True,True)["accepted"]
        assert not tok.gate.decide(raw,kept,True,True)["accepted"]
        assert not tok.gate.decide(raw,d,False,True)["accepted"]
        assert not tok.gate.decide(raw,d,True,False)["accepted"]
        assert tok.gate.decide(raw,original,True,True) == prior.decide()
        file.write_text(json.dumps(dict(cfg,a3="mismatch")),encoding="utf8")
        try:
            model.bind(parent,scorer,out)
        except ValueError:
            pass
        else:
            raise AssertionError("Uyumsuz A3 ile kapı bağlandı")
    rows = [dict(x=[4.],document="a",root="x",outcome="correct"),
            dict(x=[3.],document="b",root="y",outcome="correct"),
            dict(x=[2.],document="c",root="z",outcome="wrong")]
    assert learn.threshold(rows,[1.]) == (3.,2)
    assert learn.threshold(rows[:1],[1.]) == (None,0)
    assert learn.threshold(rows+[dict(rows[-1],x=[3.],outcome="unknown")],[1.]) == (None,0)
    assert learn.fit_channel([])["cut"] is None
    print("P195 hazırlığı geçti. Sentetik ek ID, bağlam, iki kapı kanalı ve kapsam korumaları doğrulandı.")
