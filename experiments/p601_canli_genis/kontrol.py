"""Yapay sözleşme kontrolleri ve kullanıcının başlattığı yeni metin kontrolleri."""
from copy import deepcopy
from a23.runtime import BoundGate
from .hazirla import require
from .motor import RuleAdmission, FixedAdmissions
from .zincir import merge, snapshot
from .izler import marker


def tests():
    checks = []
    def check(name,ok):
        require(ok and name not in checks,name)
        checks.append(name)
    gate = BoundGate(RuleAdmission(),scorer_id="kural",a1_contract_id="sabit",model_id="kapı")
    cue = dict(steps=["P591"],previous_route="MORPH",selected_key="b",previous_key="a",same_ids=True)
    d = dict(path=dict(key="b"),known_name_ambiguity=dict(veto=False),context_evidence=cue)
    untouched = deepcopy(d)
    ok = gate.decide("örnek",d,True,True)
    check("Aynı dizide farklı anahtar",ok["accepted"])
    check("Kabul kararı yolu değiştirmedi",d==untouched)
    check("Eski puan aktarılmadı",ok["risk_score"] is None and ok["calibrated_probability"] is None)
    check("Dizi değişimi",gate.decide("örnek",dict(d,context_evidence=dict(cue,same_ids=False)),True,True)["accepted"])
    for name,entry,done,enc in (
        ("Yol yok",None,True,True),("Eksik arama",d,False,True),("Kodlanamayan",d,True,False),
        ("Ad belirsizliği",dict(d,known_name_ambiguity=dict(veto=True)),True,True),
        ("Ad kontrolü yok",dict(d,known_name_ambiguity=None),True,True),
        ("Kanıt yok",dict(d,context_evidence={}),True,True),
        ("Aşama yok",dict(d,context_evidence=dict(cue,steps=[])),True,True),
        ("BPE açılmaz",dict(d,context_evidence=dict(cue,previous_route="BPE")),True,True),
        ("Yabancı aday",dict(d,path=dict(key="c")),True,True),
        ("Aynı aday",dict(d,context_evidence=dict(cue,previous_key="b")),True,True)):
        check(name,not gate.decide("örnek",entry,done,enc)["accepted"])
    order = FixedAdmissions({0:{"decision":d}},[{"raw":"a"}],{0:ok})
    check("Kabul sırası",order.decide("a",d,True,True)==ok and next(order.rows,None) is None)
    check("Farklı girdi makbuzu",marker("p","D","x",["a"])!=marker("p","D","x",["b"]))
    check("Farklı paket makbuzu",marker("p","D","x",["a"])!=marker("q","D","x",["a"]))
    check("Aşama sözleşmesi",snapshot({"x":("genis",)})=={"x":["genis"]})
    prior = {"0":{"key":"a"}}
    merged = merge(prior,{"0":{"lock":"","decisions":{"genis":{"arms":["genis"]}}}},
                   [dict(chosen="a",ids=[1])])
    check("Önceki seçim korunur",merged["0"]["original_ids"]==[1] and prior["0"]=={"key":"a"})
    check("Geniş seçim",merged["0"]["applied"]==["genis"])
    return checks


def live_tests(engine,cfg):
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    check("P21 kilidi",engine.a1_contract_id==cfg["a1_contract_id"] and len(engine.codec.entries)==345127)
    check("Üç kol",engine.models==cfg["models"] and set(engine.components)=={"P185","A","B"})
    check("A3 ve A2 bağları",all(g.scorer_id==engine.models[k]["a3"] and g.model_id==engine.models[k]["a2"]
                                   for k,(_,g) in engine.components.items()))
    check("Kural kimliği",engine.rule_gate.scorer_id==cfg["selector"] and engine.rule_gate.model_id==cfg["gate"])
    for i,text in enumerate(("", "  \t\r\n","Bugün kütüphaneye yürüdüm.",
                             "İzmir’deki okurların bir bölümü geldi.", "Sık sık yeni bir şeyler yazıyor.",
                             "BÖLÜMÜ… 12,5\t🌿", "Deneme https://example.org/ ve ad@example.org")):
        a = engine.analyze_sentence(text)
        check(str(i)+" · geri çözüm",engine.decode(a["input_ids"])==text and a["raw"]==text)
        check(str(i)+" · tekrar",engine.encode(text)==a["input_ids"])
        check(str(i)+" · anahtar",all((s["route"]=="BPE" and not s["accepted_path"]) or
               (s["route"]=="MORPH" and s["accepted_path"]==s["proposal"]["path"]) for s in a["spans"]))
    return passed
