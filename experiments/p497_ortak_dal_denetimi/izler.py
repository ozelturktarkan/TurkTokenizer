"""Kayıtlı yol önerilerini ortak sözleşmeye getir. P496 izleri ölçümde açılır."""
import json
from .hazirla import HERE,A1,P416,read,require
from .kayit import recorded,links
from .dosya import atomic
from .bag import inspect,check_link


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    excluded=set(goal["excluded"])
    specs={r["id"]+"."+str(i):b["match"] for r in read(P416/"kurallar.json")["rules"]
           for i,b in enumerate(r.get("branches",[]),1) if r["id"]+"."+str(i) in goal["branches"]}
    require(len(specs)==26,"26 eski dal")
    def write(name,records):
        atomic(out/name,"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in records))
    records=[]
    for row in recorded(goal["anchors"]):
        require(not {row["anchor"],row["position"]}.intersection(excluded),"Kontrol ayrımı")
        records.append(dict(**row,**inspect(row,specs),applied=False))
    require(len(records)==393 and len({r["anchor"] for r in records})==310,"Eski kayıtlar")
    write("izler.jsonl",records)
    tick("310 ana adres ve ikilemelerin ikinci sözcükleri kaydedildi")
    tests=[]
    for link in links():
        require(not set(link["positions"]).intersection(excluded),"Ayrı bağlantı")
        tests.append(dict(**link,**check_link(link,specs),applied=False))
    require(len(tests)==3532,"P441")
    write("baglar.jsonl",tests)
    tick("3.532 bağlantı kaydedildi")
