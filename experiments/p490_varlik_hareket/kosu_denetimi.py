"""Tamamlanan P490 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p490_varlik_hareket.hazirla import (
    BANK, A1, HERE, ROOT, RUN, PHYSICAL, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P490" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","ek_train.json","varlik.tsv","adresler.tsv","diger_bicimler.tsv","ek_train.tsv","koruma.tsv","yan_etkiler.tsv","inceleme.tsv","kaynak_kontrol.tsv","acik.tsv","coklu.tsv","rakipler.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    docs=list(lines(out/"birimler.jsonl"))
    require(docs==[dict(package=n,units=r["units"]) for n in range(466,475)
                   for r in lines(BANK[n]/"birimler.jsonl")],"Ham birimler")
    data={(z["package"],w["address"]):w for z in docs for w in z["units"] if z["package"]!=466 or w["word"]}
    prior={(v["package"],v["position"]):v for v in lines(PHYSICAL/"izler.jsonl")}
    before={(r["package"],r["position"]):r for r in lines(RUN/"izler.jsonl")}
    traces=list(lines(out/"izler.jsonl"))
    bank={(v["package"],v["position"]):v for v in traces}
    require(len(traces)==len(bank)==totals["traces"]==6834 and bank.keys()==before.keys()==prior.keys()==data.keys()
            and len({k for n,k in data})==totals["units"]==5913 and len(ctrl["excluded"])==55
            and not set(ctrl["excluded"])&{k for n,k in bank},"Kapsam")
    require(mark["external_sha256"]==digest(out/"ek_train.json"),"Ek kayıt")
    previous=read(RUN/"result.json")
    old=previous["comparison"]
    reference={(r["package"],r["position"]):r for r in previous["rows"]}
    questions={(r["package"],r["position"]):r for r in goal["questions"]}
    current={(r["package"],r["position"]):r for r in result["rows"]}
    require(len(current)==len(result["rows"])==totals["questions"]==389 and current.keys()==reference.keys()==questions.keys()
            and len({k for n,k in current})==totals["addresses"]==365,"Soru kapsamı")
    for k,q in questions.items():
        r=current[k]
        require(all(r[f]==v for f,v in q.items()) and r["test"]["both"]==reference[k]["test"]["both"]==q["previous"]
                and r["full"]==q["baseline"]==reference[k]["full"] and bank[k]["probe"] is None,k)
    require(result["controls"]==ctrl["rows"]==[r for r in result["rows"] if r["group"]=="korunan"]
            and ctrl["unresolved"]==[r for r in result["rows"] if r["status"]!="uyum"]
            and len(ctrl["rows"])==351 and len(ctrl["unresolved"])==6 and len(cmp["paired"])==24
            and cmp["paired"]==old["paired"] and cmp["rivals"]==old["rivals"] and len(cmp["rivals"])==7
            and all(ctrl[f]==goal[f] for f in ("active","controls","excluded"))
            and not cmp["applied"] and not ctrl["applied"],"Eski kontroller")
    def fold(v):
        return v.replace("I","ı").replace("İ","i").lower()
    def probe(v,keys):
        z=v["probe"]
        require(not v["applied"] and len(z["context"])<=5 and z["extended"]==(z["strict"]!=z["full"]),v["position"])
        if z["extended"]:
            require(not z["strict"]["paths"] and z["full"]["kind"]=="varlık" and len(z["context"])==4,v["position"])
        for mode in ("near","strict","full"):
            decision=z[mode]
            kind=decision["kind"]
            p=decision["paths"]
            require(kind in ("varlık","hareket","ertele") and bool(p)==(kind!="ertele") and decision["reason"]
                    and set(p)<=set(keys) and len(p)==len(set(p)),v["position"])
            for path in p:
                root,pos,events,end=json.loads(path)
                require(root=="var" and end=="VERB" and events[-1][0]=="AGR_3_SING" and
                        ((kind=="varlık" and pos in ("ADJ","NOUN") and events[0][0].startswith("COP_"))
                        or (kind=="hareket" and pos=="VERB" and events[0][0].startswith("TAM_"))),v["position"])
    targets={}
    others=[]
    forms={"vardı","varsa","varmıştı"}
    for k,r in bank.items():
        u=data[k]
        require(r["raw"]==before[k]["raw"]==prior[k]["raw"]==u["raw"] and not r["applied"]
                and (r["probe"] is not None)==(fold(r["raw"]) in forms),k)
        if r["probe"] is not None:
            probe(r,u["keys"] if u["complete"] and u["word"] and u["group"] is not None else [])
            targets[k]=r
        elif r["related"]:
            others.append(r)
    require(len(targets)==9 and cmp["related"]==others and len(others)==12 and
            not {k for _,k in targets}&{k for _,k in current},"Dokuz iz")
    def indexed(rows):
        a={(r["package"],r["position"]):r for r in rows}
        require(len(a)==len(rows),"Yinelenen iz")
        return a
    oldextra=indexed(old["extra"])
    final=indexed(cmp["extra"])
    saved=indexed(cmp["targets"])
    keep={k:r for k,r in oldextra.items() if k not in targets}
    require(len(keep)==totals["retained"]==57 and all(final[k]==v for k,v in keep.items())
            and final.keys()==keep.keys()|{k for k,r in targets.items() if r["probe"]["full"]["paths"]}
            and len(final)==totals["extra"] and saved.keys()==targets.keys(),"Ek öneriler")
    first={}
    for k,v in targets.items():
        t=saved[k]
        require(t["raw"]==v["raw"] and t["previous"]==oldextra.get(k,{}).get("paths",[]) and
                all(t[f]==value for f,value in v["probe"].items()) and
                (k not in final or all(final[k][f]==value for f,value in t["full"].items())),k)
        a=first.setdefault(k[1],t)
        require(all(a[f]==t[f] for f in ("near","strict","full","previous","context")),k)
    require(len(first)==7 and cmp["unique"]==list(first.values()) and
            Counter(fold(v["raw"]) for v in first.values())=={"vardı":4,"varsa":2,"varmıştı":1},"Tekil adresler")
    external=read(out/"ek_train.json")
    items=external["rows"]
    inv=external["counts"]
    require(not external["applied"] and inv==totals["inventory"] and inv["sentences"]==27512 and inv["tokens"]==364498
            and inv.get("hits",0)==len(items)+sum(inv.get(k,0) for k in ("metin","belge","tekrar","kontrol"))
            and len(items)==len({r["position"] for r in items}),"Ek sayım")
    blocked={pos.rsplit("/",1)[0] for pos in goal["excluded"]}
    seen_docs={k.rsplit("/",1)[0].rpartition(".")[0] for _,k in data}
    seen_texts={tuple(fold(x["raw"]) for x in doc["units"]) for doc in docs}
    texts={}
    for r in items:
        sid,idx=r["position"].rsplit("/",1)
        text=tuple(map(fold,r["words"]))
        require(sid not in blocked and r["document"] not in seen_docs and text not in seen_texts
                and texts.setdefault(text,sid)==sid and r["words"][int(idx)]==r["raw"] and fold(r["raw"]) in forms
                and set((r["prior"] or {}).get("paths",[]))<=set(r["keys"]),sid)
        probe(r,r["keys"])
    def validate(counts,rs):
        require(counts["n"]==len(rs) and counts["extended"]==sum(z["extended"] for z in rs),"Profil")
        for mode in ("near","strict","full"):
            require(Counter(z[mode]["kind"] for z in rs)==Counter(counts[mode]),mode)
    validate(totals["external"],[r["probe"] for r in items])
    validate(totals["by_address"],cmp["unique"])
    validate(totals["watched"],[r for r in cmp["unique"] if r["previous"]])
    require(totals["watched"]["n"]==3 and totals["external_docs"]==len({r["document"] for r in items}),"Ek belgeler")
    for name,rs in (("primary",cmp["unique"]),("external",items)):
        for f in forms:
            validate(totals["by_form"][name][f],[(r if name=="primary" else r["probe"]) for r in rs if fold(r["raw"])==f])
    for f,n in (("varlik.tsv",9),("adresler.tsv",7),("diger_bicimler.tsv",12),("ek_train.tsv",len(items)),
                ("koruma.tsv",57),("kaynak_kontrol.tsv",122),("rakipler.tsv",7),("inceleme.tsv",389),
                ("acik.tsv",6),("coklu.tsv",6),("yan_etkiler.tsv",len(final))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P490 makbuzu, 7 adres, ek TRAIN taraması ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
