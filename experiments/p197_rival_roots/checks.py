"""Verify pilot wiring on fabricated candidates; never run the calibration or DEV experiment."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from experiments.p197_rival_roots import learn, model, pilot
from experiments.p196_participle_root import model as part


def check():
    lookup,surfaces={},[]
    def path(root,pos,events,end,pieces):
        parts=[]
        for kind,record,surface in pieces:
            if (kind,record) not in lookup:
                lookup[kind,record]=len(surfaces)
                surfaces.append(surface.encode())
            parts.append(dict(kind=kind,key=record,surface=surface))
        return dict(key=pilot.canonical([root,pos,events,end]),root=root,root_pos=pos,
                    final_pos=end,events=events,parts=parts)

    plural=("AFFIX","pl","lar")
    old=path("duran","NOUN",[part.PL],"NOUN",[("ROOT","duran","duran"),plural])
    variants=[path("dur","VERB",events,"NOUN",[("ROOT","dur","dur"),("AFFIX","an","an"),plural])
              for events in part.CHAINS]
    argument=path("yuva","NOUN",[("CASE_DAT","-")],"NOUN",[("ROOT","yuva","yuva"),("AFFIX","ya","ya")])
    # Two executable ways to read the invented surface, with distinct physical roots.
    anchor=path("sali","NOUN",[],"NOUN",[("ROOT","sali","sali")])
    acc=path("sal","NOUN",[("CASE_ACC","-")],"NOUN",[("ROOT","sal","sal"),("AFFIX","acc_i","i")])
    poss=path("sal","NOUN",[("POSS_3_SING","-")],"NOUN",[("ROOT","sal","sal"),("AFFIX","poss_i","i")])
    path("sav","NOUN",[("CASE_ACC","-")],"NOUN",[("ROOT","sav","sav"),("AFFIX","acc_dotless","ı")])
    prop=path("elif","PROPN",[],"PROPN",[("ROOT","elif","Elif")])
    candidates={"duranlar":[old,*variants],"yuvaya":[argument],"sali":[anchor,acc,poss],"Elif":[prop]}
    def native(raw):
        return dict(paths=candidates.get(raw,[]),search_complete=True)
    def decode(ids):
        return b"".join(surfaces[n] for n in ids).decode()
    codec=SimpleNamespace(lookup=lookup,surfaces=surfaces,decode=decode,entries=surfaces)
    class Base:
        a1_contract_id="A1"
        model_id="old"
        def score(self,words,i,keys):
            table={old["key"]:8.,variants[0]["key"]:3.,variants[1]["key"]:2.,
                   anchor["key"]:4.,acc["key"]:2.,poss["key"]:1.}
            v=tuple(table.get(k,0.) for k in keys)
            return Scores(v,v,(0.,)*len(keys))
    class Prior:
        reason="P180_BPE"
        def decide(self,*args):
            return dict(accepted=self.reason=="ACCEPT",reason=self.reason,risk_score=.4,calibrated_probability=None)
    base,prior=Base(),Prior()
    parent=SimpleNamespace(a1_contract_id=base.a1_contract_id,scorer=base,ranker=checked_ranker(base),
                           gate=BoundGate(prior,scorer_id="old",a1_contract_id="A1",model_id="old_gate"),
                           analyzer=SimpleNamespace(candidates=native),codec=codec)
    scorer=model.Scorer(parent)
    scorer.lex={"sali|R|oku":{acc["key"]:3.},"sali|L|hala":{anchor["key"]:3.},
                "sali|R|yaz":{acc["key"]:2.},"duranlar|R|burada":{variants[0]["key"]:3.}}
    scorer.consensus={}
    scorer.types={}
    rank=model.Ranker(parent,scorer)
    def decision(words,i):
        raw=words[i]
        return rank.choose(words,i,native(raw)["paths"],codec)
    general=decision(("sali","oku"),0)
    w=general[model.MARK]
    assert w["key"]==acc["key"] and w["source"]=="train_context" and w["physical_choices"]==2
    assert w["ids"][-1]==lookup["AFFIX","acc_i"] and w["deficit"]==2.
    assert model.MARK not in decision(("hala","sali","oku"),1)
    assert model.MARK not in decision(("sali","yaz"),0)
    structured=decision(("yuvaya","önce","duranlar"),2)
    sw=structured[model.MARK]
    assert sw["physical_choices"]==1 and len(sw["options"])==2 and model.bucket(sw)=="participle/one_id_path"
    assert decision(("yuvaya","duranlar","burada"),1)[model.MARK]["source"]=="both"
    assert model.MARK not in decision(("duranlar",),0)
    assert all(scorer.name(w) for w in ("Tarkan","Hakan","Hakan’a","Tarkan'ın","Elif","Elif’e"))
    assert not scorer.name("Sakin")
    for reason in ("ACCEPT","P185_PLURAL_OWNER_CONFLICT"):
        prior.reason=reason
        assert model.MARK not in decision(("sali","oku"),0)
    prior.reason="P180_BPE"
    assert pilot.affix_ids(codec)=={lookup["AFFIX","acc_i"]:"i",lookup["AFFIX","poss_i"]:"i",
                                    lookup["AFFIX","acc_dotless"]:"ı"}
    rows=[dict(role="fit",document="F",deficit=2.,outcome="correct"),
          dict(role="fit",document="F",deficit=3.,outcome="wrong"),
          dict(role="threshold",document="A",deficit=2.,outcome="correct"),
          dict(role="threshold",document="B",deficit=1.,outcome="correct")]
    opened=learn.fit_rule(rows)
    assert opened["max_deficit"]==2.
    for test in (rows[:3],rows+[dict(rows[0],outcome="wrong")],rows+[dict(rows[-1],outcome="unknown")],[]):
        assert learn.fit_rule(test)["max_deficit"] is None
    with TemporaryDirectory(dir=model.BASE) as tmp:
        out=Path(tmp)
        cfg=dict(model.identity(parent,scorer),rules={model.bucket(w):opened,model.bucket(sw):learn.fit_rule([])})
        file=out/"gate.json"
        file.write_text(json.dumps(cfg),encoding="utf8")
        child=model.bind(parent,scorer,out)
        assert child.gate.decide("sali",general,True,True)["accepted"]
        assert not child.gate.decide("duranlar",structured,True,True)["accepted"]
        assert not child.gate.decide("sali",general,False,True)["accepted"]
        assert not child.gate.decide("sali",general,True,False)["accepted"]
        file.write_text(json.dumps(dict(cfg,a3="different")),encoding="utf8")
        try:
            model.bind(parent,scorer,out)
        except ValueError:
            pass
        else:
            raise AssertionError("Uyumsuz kapı bağlandı")
    controls,targets=pilot.cohorts()
    assert (len(controls),len(targets))==(261,2)
    print("P197 hazırlığı geçti. Sentetik rakip kök, çelişki, özel ad, normal ek ID, fiziksel yol ve A2 kontrolleri doğrulandı.")
