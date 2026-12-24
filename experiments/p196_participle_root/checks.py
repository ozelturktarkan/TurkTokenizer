"""Synthetic checks only. No corpus scoring, fitting or DEV replay."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from context_p21 import prepare_text
from experiments.p196_participle_root import learn, model, pilot


def check():
    raw="duranlar"
    lookup={}
    pieces={}
    def path(root,pos,events,end,parts):
        key=pilot.canonical([root,pos,events,end])
        segs=[]
        for kind,record,surface in parts:
            if (kind,record) not in lookup:
                n=len(lookup)+1
                lookup[kind,record]=n
                pieces[n]=surface.encode()
            segs.append(dict(kind=kind,key=record,surface=surface))
        return dict(key=key,root=root,root_pos=pos,final_pos=end,events=events,parts=segs)

    pl=("AFFIX","plural","lar")
    noun=path("duran","NOUN",[model.PL],"NOUN",[("ROOT","lex_duran","duran"),pl])
    options=[]
    for n,events in enumerate(model.CHAINS):
        options.append(path("dur","VERB",events,"NOUN",[("ROOT","lex_dur","dur"),("AFFIX",str(n),"an"),pl]))
    verb=path("dur","VERB",[("PART_AN","ADJ"),("COP_PRESENT","VERB"),("AGR_3_PLUR","-")],"VERB",
              [("ROOT","lex_dur","dur"),("AFFIX","pred","an"),pl])
    dat=path("yuva","NOUN",[("CASE_DAT","-")],"NOUN",[("ROOT","yuva","yuva"),("AFFIX","ya","ya")])
    loc=path("yıl","NOUN",[("CASE_LOC","-")],"NOUN",[("ROOT","yıl","yıl"),("AFFIX","date","larında")])
    native={raw:[noun,*options,verb],"yuvaya":[dat],"yıllarında":[loc]}
    provider=SimpleNamespace(candidates=lambda s:dict(search_complete=True,paths=native.get(s,[])))
    def decode(ids):
        return b"".join(pieces[n] if n<1000 else bytes([n-1000]) for n in ids).decode()
    codec=SimpleNamespace(lookup=lookup,decode=decode,encode_bytes=lambda data:[1000+b for b in data],
                          ranges={"bpe":(1000,1256)})
    class Base:
        a1_contract_id="test-A1"
        model_id="test-base"
        def score(self,words,i,keys):
            values={p["key"]:z for p,z in zip([noun,verb,*options],[8.,7.,3.,2.])}
            if words[0]=="1976":
                values[options[1]["key"]]=4.
            t=tuple(values.get(k,0.) for k in keys)
            return Scores(t,t,(0.,)*len(t))
    class Prior:
        reason="P180_BPE"
        def decide(self,*args):
            return dict(accepted=self.reason=="ACCEPT",reason=self.reason,risk_score=.4,calibrated_probability=None)
    base,prior=Base(),Prior()
    parent=SimpleNamespace(a1_contract_id=base.a1_contract_id,scorer=base,ranker=checked_ranker(base),
                           gate=BoundGate(prior,scorer_id=base.model_id,a1_contract_id=base.a1_contract_id,
                                          model_id="test-gate"),analyzer=provider,codec=codec)
    scorer=model.Scorer(parent)
    rank=model.Ranker(parent,scorer)
    def choose(words):
        return rank.choose(words,len(words)-1,native[raw],codec)
    datwords=("yuvaya","önce",raw)
    datpick=choose(datwords)
    w=datpick[model.MARK]
    assert w["key"]==options[0]["key"] and w["frame"]=="dative" and w["margin"]==1.
    assert len(w["options"])==2 and w["old_ids"][0]!=w["ids"][0]
    dt=choose(("1976","yıllarında",raw))[model.MARK]
    assert dt["key"]==options[1]["key"] and dt["frame"]=="dated_locative" and dt["margin"]==1.
    for words in ((raw,),("yıllarında",raw),("1976",".","yıllarında",raw),("yuvaya",",",raw),
                  ("yuvaya","önce","sonra",raw)):
        assert model.MARK not in choose(words)
    for reason in ("ACCEPT","P185_PLURAL_OWNER_CONFLICT"):
        prior.reason=reason
        assert model.MARK not in choose(datwords)
    prior.reason="P180_BPE"
    old=parent.ranker.choose(datwords,2,native[raw],codec)
    assert rank.update(datwords,2,native[raw],codec,old,prior.decide(),False) is old
    extra=path("du","VERB",list(model.CHAINS)[0],"NOUN",
               [("ROOT","lex_du","du"),("AFFIX","ran","ran"),pl])
    def abstains(paths):
        other=copy_parent(parent,raw,paths,provider)
        return model.MARK not in model.Ranker(other,model.Scorer(other)).choose(datwords,2,paths,codec)
    assert abstains([*native[raw],extra])
    assert abstains([dict(noun,name_reading_provenance={"kind":"TITLE"}),*options])
    assert abstains([noun,verb])  # The root is attested but no nominal plural full chain exists.

    rows=[dict(role="fit",document="A",strength=1.,outcome="correct"),
          dict(role="fit",document="A",strength=.5,outcome="wrong"),
          dict(role="threshold",document="B",strength=1.,outcome="correct"),
          dict(role="threshold",document="C",strength=2.,outcome="correct")]
    assert learn.fit_rule(rows)["cut"]==1.
    assert learn.fit_rule(rows[:3])["cut"] is None
    assert learn.fit_rule(rows+[dict(rows[-1],outcome="unknown")])["cut"] is None
    assert learn.fit_rule(rows+[dict(rows[0],outcome="wrong")])["cut"] is None
    assert learn.fit_rule([dict(r,strength=0.) for r in rows])["cut"] is None
    with TemporaryDirectory(dir=model.BASE) as tmp:
        out=Path(tmp)
        rules={k:learn.fit_rule([]) for k in learn.all_buckets()}
        rules[model.bucket(w)]=learn.fit_rule(rows)
        cfg=dict(model.identity(parent,scorer),rules=rules)
        file=out/"gate.json"
        file.write_text(json.dumps(cfg),encoding="utf8")
        tok=model.bind(parent,scorer,out)
        assert tok.gate.decide(raw,datpick,True,True)["accepted"]
        assert not tok.gate.decide(raw,choose(("1976","yıllarında",raw)),True,True)["accepted"]
        assert not tok.gate.decide(raw,datpick,False,True)["accepted"]
        assert not tok.gate.decide(raw,datpick,True,False)["accepted"]
        _,a,b=pilot.paired(prepare_text(" ".join(datwords)),parent,tok)
        assert a[-1]["route"]=="BPE" and b[-1]["input_ids"]==list(w["ids"])
        assert b[-1]["proposal"]["path"]["key"]==w["key"]
        file.write_text(json.dumps(dict(cfg,a3="different")),encoding="utf8")
        try:
            model.bind(parent,scorer,out)
        except ValueError:
            pass
        else:
            raise AssertionError("Uyumsuz A2 bağlandı")
    controls,targets=pilot.cohorts()
    assert len(controls)==261 and len(targets)==2
    print("P196 hazırlığı geçti. Sentetik kök ve iki farklı tam yol, fiziksel yayın, çekimserlik, "
          "A2 belge ayrımı ve 261 arşiv kontrolünün listesi doğrulandı.")


def copy_parent(parent,raw,paths,provider):
    from copy import copy
    other=copy(parent)
    other.analyzer=SimpleNamespace(candidates=lambda w:dict(search_complete=True,paths=paths)
                                   if w==raw else provider.candidates(w))
    return other
