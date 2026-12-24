"""Hedefler ve kaynak etiketleri tarama sonrasında ölçüm için okunur."""
from collections import defaultdict
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import A1, HERE, RUN, P451, BASE, REF, read, lines, require, exclusions
from .bag import MODES, batch, reconcile
from .dosya import atomic


def encode(row):
    return json.dumps(row,ensure_ascii=False)+"\n"


def document(row, text, blocked):
    units = []
    for i,v in enumerate(row["units"]):
        require(text[v["start"]:v["end"]]==v["raw"],v["address"])
        u = dict(v,index=i,kind="WORD" if v["word"] else "PUNCTUATION")
        if v["address"] in blocked or (v["word"] and not (v["complete"] and v["keys"])):
            u.update(group=None,complete=False)
        units.append(u)
    sid = row["sid"]
    doc,no = sid.rsplit(".",1)
    return dict(code=sid,text=text,doc=doc,order=int(no),units=units)


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rules = Rules()
    blocked = exclusions() | set(rules.controls)
    data = read(HERE/"girdiler.json")
    docs = [document(row,data[row["sid"]],blocked) for row in lines(BASE)]
    prior = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    require(len(docs)==len(data)==84 and len(prior)==1220 and len(blocked)==109,"Kapsam")
    buf = []
    for n,x in enumerate(batch(docs,rules),1):
        for i,u in enumerate(x["units"]):
            if not u["word"]:
                continue
            k = u["address"]
            old = prior[k]
            require(old["kept"]==u["keys"] and old["raw"]==u["raw"] and not old["applied"],k)
            joint = None
            if old["local"] and old["local"]["branch"]:
                joint = {m:reconcile(old["local"],x["units"],x["results"],m,rules) for m in MODES}
            buf.append(encode(dict(old,action_name=x["results"].get(i),local_review=joint)))
        if n%20==0 or n==len(docs):
            tick(f"K08 ve K18.1 · {n}/{len(docs)} cümle kaydı")
    require(len(buf)==len(prior),"İz sayısı")
    atomic(out/"izler.jsonl","".join(buf))
    tick("P451 · 33 doğal örnek ve 16 tasarım için kayıtlı adaylar")
    entries = read(P451/"girdiler.json")
    groups = defaultdict(list)
    for row in lines(REF/"izler.jsonl"):
        code = row["code"]
        d = entries[code]
        groups[d["doc"]].append(dict(code=code,units=row["units"],**d))
    bank = []
    for group in groups.values():
        for x in batch(sorted(group,key=lambda z:z["order"]),rules,remote=True):
            choices = [dict(index=i,start=x["units"][i]["start"],modes=v) for i,v in x["results"].items()]
            bank.append(encode(dict(code=x["code"],traces=choices)))
    require(len(bank)==59,"P451 kontrol metinleri")
    atomic(out/"p451_izler.jsonl","".join(bank))
