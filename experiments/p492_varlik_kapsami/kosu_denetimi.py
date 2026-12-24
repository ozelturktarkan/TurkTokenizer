"""Tamamlanan P492 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p492_varlik_kapsami.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P492" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","gruplar.tsv","adresler.tsv","oneriler.tsv","ertelemeler.tsv","korunan_47.tsv","eski_cekim.tsv","cakismalar.tsv","inceleme.tsv","kaynak_kontrol.tsv","acik.tsv","coklu.tsv","rakipler.tsv","yan_etkiler.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md","dayanaklar.tsv"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    prior=read(RUN/"result.json")
    prev=prior["comparison"]
    require(result["rows"]==prior["rows"] and len(result["rows"])==totals["questions"]==389 and
            result["controls"]==ctrl["rows"]==prior["controls"] and len(ctrl["rows"])==351
            and all(cmp[f]==prev[f] for f in ("paired","rivals","extra"))
            and not (cmp["applied"] or ctrl["applied"]),"Sabit kayıtlar")
    require(all(ctrl[f]==goal[f] for f in ("active","controls","excluded")) and len(ctrl["excluded"])==55
            and ctrl["unresolved"]==[r for r in prior["rows"] if r["status"]!="uyum"],"Koruma")
    def index(rows):
        items=list(rows)
        by={v["position"]:v for v in items}
        require(len(items)==len(by),"Tekil adres")
        return by
    refs=index(prev["targets"])
    primary={k for k,v in refs.items() if v["origin"]=="ana"}
    extended=set(refs)-primary
    data=index(lines(out/"birimler.jsonl"))
    bank=index(lines(out/"izler.jsonl"))
    current=index(cmp["targets"])
    facts=index(cmp["facts"])
    groups=goal["review_groups"]
    require(len(data)==totals["traces"]==60 and len(primary)==7 and len(extended)==53
            and data.keys()==bank.keys()==current.keys()==refs.keys()==facts.keys()
            and digest(out/"birimler.jsonl")==digest(RUN/"birimler.jsonl")
            and not data.keys() & (set(ctrl["excluded"])|{q["position"]for q in prior["rows"]}),"60 adres")
    fields=("raw","group","word","complete","keys")
    for pos,row in current.items():
        local=pos in primary
        r=refs[pos]
        base=r["final"]
        initial=r["past"]
        z=bank[pos]
        p=z["probe"]
        proposed=p["decision"]
        seq=data[pos]["units"]
        i=data[pos]["index"]
        u=seq[i]
        require(i==int(pos.rsplit("/",1)[1]) and row["raw"]==u["raw"]==r["raw"]==z["raw"]
                and all(set(v)==set(fields) for v in seq) and not z["applied"],pos)
        keys=u["keys"] if u["complete"] and u["word"] and u["group"] is not None else []
        f=facts[pos]
        require(f["old"]==r["probe"]["evidence"] and f["current"]==p["evidence"]
                and f["notes"]==p["warnings"] and f["diagnostic"]==p["diagnostic"]
                and f["prior_blocked"]==r["probe"]["blocked"]
                and f["released"]==bool(f["prior_blocked"] and row["new"]),pos)
        require(p==row["probe"] and row["previous"]==base and row["past"]==initial and
                row["origin"]==("ana" if local else "ek") and row["group"]==groups.get(pos,"koruma")
                and (pos in groups)==(not base["paths"]) and row["final"]==(base if base["paths"] else proposed)
                and not (p["blocked"] and proposed["paths"]) and set(p["evidence"])<=
                {"yönelme","öbek","ara yapı","dayanak"},pos)
        a,b=set(base["paths"]),set(proposed["paths"])
        require((a|b)<=set(keys) and row["new"]==bool(b and not a) and row["conflict"]==bool(a and b and a!=b)
                and row["agreement"]==bool(a and b and a==b) and len(b)==len(proposed["paths"]),pos)
        require(proposed["kind"] in ("ertele","varlık","hareket") and
                (not b)==(proposed["kind"]=="ertele") and proposed["reason"],pos)
        if proposed["kind"]=="varlık":
            require(p["evidence"] and b=={k for k in keys if json.loads(k)[1] in ("ADJ","NOUN")},pos)
        for k in b:
            root,start,steps,end=json.loads(k)
            require(root=="var" and end=="VERB" and steps[-1][0]=="AGR_3_SING" and
                    ((start=="VERB" and proposed["kind"]=="hareket" and steps[0][0].startswith("TAM_")) or
                     (start in ("ADJ","NOUN") and proposed["kind"]=="varlık" and steps[0][0].startswith("COP_"))),pos)
    rows=list(current.values())
    focus=[r for r in rows if r["position"] in groups]
    kept=[r for r in rows if r["previous"]["paths"]]
    former=[r for r in rows if r["past"] and r["origin"]=="ek"]
    require((len(focus),len(kept),len(former))==(13,47,13) and sum(bool(r["previous"]["paths"]) for r in former)==9
            and sum(r["previous"]["kind"]=="hareket" for r in kept)==2,"Gruplar")
    require(sum(v["released"] for v in facts.values())==totals["released"] and
            sum(bool(v["diagnostic"]) for v in facts.values())==totals["diagnostics"] and
            sum(bool(v["notes"]) for v in facts.values())==totals["warnings"],"Dayanaklar")
    def counts(t,rs):
        kinds=Counter(v["final"]["kind"] for v in rs)
        require(t["n"]==len(rs) and (t["exist"],t["arrive"],t["pending"])==
                (kinds["varlık"],kinds["hareket"],kinds["ertele"]) and
                t["blocked"]==sum(r["probe"]["blocked"] for r in rs) and
                t["multiple"]==sum(len(r["final"]["paths"])>1 for r in rs) and
                all(t[x]==sum(r[y] for r in rs) for x,y in
                    (("additions","new"),("agree","agreement"),("different","conflict"))),"Özet")
    for name,items in (("focus",focus),("combined",rows),("preserved",kept),("former",former),
                       ("primary",[current[k] for k in primary]),("external",[current[k] for k in extended])):
        counts(totals[name],items)
    require(set(totals["groups"])==set(groups.values()) and len(totals["groups"])==4,"Dört grup")
    for g,c in totals["groups"].items():
        counts(c,[v for v in focus if v["group"]==g])
    for name,c in totals["rules"].items():
        matches=[v for v in focus if name in v["probe"]["evidence"]]
        require(c["hits"]==len(matches) and c["added"]==sum(v["new"] for v in matches) and
                c["only"]==sum(v["new"] and len(v["probe"]["evidence"])==1 for v in matches) and
                c["blocked"]==sum(v["probe"]["blocked"] for v in matches),name)
    require(totals["review"]==sum(v["conflict"] or v["probe"]["blocked"] for v in rows),"Çakışmalar")
    for f,n in (("gruplar.tsv",4),("adresler.tsv",60),("oneriler.tsv",totals["focus"]["additions"]),
                ("ertelemeler.tsv",totals["focus"]["pending"]),("korunan_47.tsv",47),("dayanaklar.tsv",60),("eski_cekim.tsv",13),
                ("cakismalar.tsv",totals["review"]),("kaynak_kontrol.tsv",122),("rakipler.tsv",7),
                ("inceleme.tsv",389),("acik.tsv",6),("coklu.tsv",6),("yan_etkiler.tsv",66)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P492 makbuzu, 60 adres, dört grup ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
