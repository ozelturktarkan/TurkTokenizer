"""Kapalı P606 izlerini P601 ve P605 ile karşılaştır. Burada model çağrısı yok."""
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from itertools import zip_longest

from experiments.p604_rust_uc_kol.karsilastir import STRUCT, position, load_trace
from experiments.p605_rust_ortak_kabul.karsilastir import table, targets
from experiments.p605_rust_ortak_kabul.hazirla import P571, SEAL_571
from .hazirla import P601, SEAL_601, ARMS, PANELS, STAGES, read, verify, require, sha, pack

GOALS = dict(original=22021, original_token=21458, gains=238, token_gains=222, same_ids=12,
             prior4=4, correct=22259, token=21680, remaining=150, gaps=98, suspect=41, pending=6,
             multiple=5, blocks=27, history=489, panel=515, unaligned=2)
FIXED = dict(sentences=2497, spans=65129, positions=28450, slots=28065, candidates=73014,
             paths=75176, tokens=99675, accepted=23708, aligned=23706, unaligned=2,
             correct=22259, wrong=150, unknown=1297, bpe=4634, split=110, applied=238, veto=0,
             same_positions=28450, same_sequences=2497, token_scored=21781, token_ok=21680,
             multi_scored=586, multi_hit=581)


def groups_for(row):
    groups = []
    if row["p571_state"] == "correct":
        groups.append("original")
    if row["p571_token"] == "True":
        groups.append("original_token")
    if row["live_state"] == "correct":
        groups.append("correct")
    if row["live_token"] == "True":
        groups.append("token")
        if row["p571_token"] != "True":
            groups.append("token_gains")
    if row["group"] == "gains":
        groups.append("gains")
        if row["ids_changed"] == "False":
            groups.append("same_ids")
        if row["live_in_set"] == "True":
            groups.append("prior4")
    if row["live_state"] == "wrong":
        groups.extend(("remaining", row["group"]))
    if row["P185_state"] == "wrong" and row["live_state"] == "bpe":
        groups.append("blocks")
    if row["shadow_hit"] == "True" and row["subset"] in ("original", "additional"):
        groups.append("history")
    if row["subset"]:
        groups.append("panel")
    return groups


def controls(files):
    def rows(name):
        return table(verify(P601 / name, files[name]))
    saved = {}
    groups = defaultdict(set)
    for r in rows("kararlar.tsv.gz"):
        addr = r["address"]
        require(addr not in saved and r["match"] == "True", addr)
        saved[addr] = r
        for group in groups_for(r):
            groups[group].add(addr)
    extra = {r["address"]:r for r in rows("hizasiz_2.tsv")}
    groups["unaligned"].update(extra)
    require(len(saved)==28450 and {k:len(v) for k,v in groups.items()}==GOALS, "P601 adres grupları")
    for name, group in [("kazanim_238","gains"),("kalan_150","remaining"),("sabit_dizi_12","same_ids"),
                        ("coklu_yol_4","prior4"),("engel_27","blocks"),("tarihsel_489","history")]:
        require({r["address"] for r in rows(name+".tsv")}==groups[group], name)
    return saved, extra


def compare_positions(panel, doc, pairs, saved, extra, final, bank, guards, c, gains, diff):
    spans = final["spans"]
    edges = {(s["start"],s["end"]):str(i) for i,s in enumerate(spans)}
    remaining = {j for j in bank if spans[int(j)]["route"]=="MORPH"}
    for row, old, _ in pairs:
        addr = row["address"]
        r = saved.pop(addr)
        lo,hi = int(row["start"]),int(row["end"])
        require(doc["text"][lo:hi]==r["raw"]==row["raw"] and r["sentence"]==doc["sentence"]
                and r["reference"]==row["reference"] and r["known"]==row["known"]
                and doc["document"]==r["document"] and r["panel"]==panel,addr+" kaynak")
        j = edges.get((lo,hi))
        actual = position(row, spans)
        ids,key,state = actual["ids"],actual["choice"] or "",actual["state"]
        accepted = j in remaining
        if accepted:
            remaining.remove(j)
        c["aligned"] += int(accepted)
        options = bank.get(j,{}).get(row["reference"],[]) if accepted else []
        ref = None
        if state in ("correct","wrong"):
            if panel=="P225":
                ref = json.loads(row["full_ids"])
            elif len(options)==1 and options[0]:
                ref = options[0]
        if len(options)>1 and state in ("correct","wrong"):
            c["multi_scored"]+=1
            c["multi_hit"]+=int(ids in options)
        ok = ids==ref if ref else None
        if ok is not None:
            c["token_scored"]+=1
            c["token_ok"]+=int(ok)
        c["positions"]+=1
        c[state]+=1
        c["lost_correct"]+=int(r["live_state"]=="correct" and state!="correct")
        c["lost_token"]+=int(r["live_token"]=="True" and not ok)
        c["new_wrong"]+=int(r["live_state"]!="wrong" and state=="wrong")
        wanted = [r["live_state"],r["live_route"],r["live_choice"],json.loads(r["live_ids"]),
                  json.loads(r["ref_ids"]) if r["ref_ids"] else None,r["live_token"],json.loads(r["steps"])]
        got = [state,actual["route"],key,ids,ref,str(ok) if ok is not None else "",final["steps"].get(j,[])]
        good = got==wanted
        if not good:
            diff("konum",addr,wanted,got)
        c["same_positions"]+=int(good)
        for group in groups_for(r):
            hit = good
            if group=="history":
                hit &= json.loads(old["expected_ids"]) in bank.get(j,{}).get(old["shadow"],[])
                if not hit:
                    diff("tarihsel yol",addr,old["expected_ids"],bank.get(j,{}).get(old["shadow"],[]))
            if group=="prior4":
                hit &= len(options)>1 and ids in options
            if group=="gains":
                hit &= r["p571_state"]=="wrong" and state=="correct" and j in final["applied"]
                if hit:
                    gains[got[-1][-1]]+=1
            guards[group]+=int(hit)
    for j in remaining:
        s=spans[int(j)]
        addr=f"{panel}/{doc['sentence']}/{s['start']}:{s['end']}"
        prev=extra.pop(addr,None)
        hit=bool(prev and s["chosen"]==prev["choice"] and s["ids"]==json.loads(prev["ids"]))
        c["unaligned"]+=1
        guards["unaligned"]+=int(hit)
        if not hit:
            diff("hizasız",addr,prev,s)


def compare(out, batches, traces, prev, prior, source, tick):
    ref=read(verify(P601/"receipt.json", SEAL_601))
    cfg=read(out/"motor.json")
    require(ref["passed"] and all(cfg[k]==ref[k] for k in ("models","selector","gate","a1_contract_id")),
            "P601 model kimlikleri")
    files=ref["outputs"]
    index=read(verify(P601/"iz_makbuzu.json", files["iz_makbuzu.json"]))["batches"]
    base=read(verify(prev/"iz_makbuzu.json", prior["outputs"]["iz_makbuzu.json"]))["files"]
    require(index.keys()==batches.keys()==base.keys()==traces.keys(),"51 parti")
    grouped=targets(read(verify(P571/"receipt.json", SEAL_571))["outputs"], source)
    saved,extra=controls(files)
    guards=Counter(dict.fromkeys(GOALS,0))
    gains=Counter(dict.fromkeys(STAGES,0))
    events=gains.copy()
    scores=Counter(different=0, above=0, missing=0, max_abs=0.)
    fields=Counter()
    per={p:Counter(dict.fromkeys([*FIXED,"lost_correct","lost_token","new_wrong","token_scored"],0)) for p in PANELS}
    with gzip.open(out/"farklar.tsv.gz","wt",encoding="utf-8-sig",newline="") as dest:
        writer=csv.writer(dest,delimiter="\t",lineterminator="\n")
        writer.writerow(["parti","cümle","alan","birim","referans","Rust"])
        def diff(field,slot,expected,got):
            fields[field]+=1
            writer.writerow([name,doc["sentence"],field,slot,pack(expected).decode(),pack(got).decode()])
        for idx,(name,docs) in enumerate(batches.items(),1):
            panel=name.split("_")[0]
            c=per[panel]
            marker=read(verify(P601/"partiler"/(name+".sha.json"),index[name]))
            require(marker==dict(phase="P601",preparation=ref["preparation"],panel=panel,batch=name,
                                 n=len(docs),inputs=sha(docs),sha256=marker["sha256"]),name+" P601")
            archive=load_trace(P601/"partiler"/(name+".json.gz"),marker["sha256"])
            earlier=load_trace(prev/"izler"/(name+".json.gz"),base[name])
            current=load_trace(out/"izler"/(name+".json.gz"),traces[name])
            for doc,rust,past,old in zip(docs,current,earlier,archive,strict=True):
                sid=doc["sentence"]
                require(all(q["sentence"]==sid and q["text_sha"]==sha(doc["text"]) for q in (rust,past,old)),sid)
                for arm in (*ARMS,"P571"):
                    if rust[arm]!=past[arm]:
                        diff("P605/"+arm,"",sha(past[arm]),sha(rust[arm]))
                parent=rust["P571"]
                final=rust["P601"]
                spans=final["spans"]
                bank={str(i):parent["paths"][str(i)] for i,s in enumerate(spans) if s["route"]=="MORPH"}
                c.update(sentences=1,spans=len(spans),slots=len(parent["stages"]),tokens=final["tokens"],
                         accepted=len(bank),applied=len(final["applied"]),veto=len(final["veto"]),
                         candidates=sum(len(v) for v in bank.values()),
                         paths=sum(len(q) for v in bank.values() for q in v.values()))
                for field,value in [("candidates",bank),("steps",final["steps"]),("applied",final["applied"]),
                                    ("veto",final["veto"]),("tokens",final["tokens"]),("slots",len(parent["stages"]))]:
                    if old[field]!=value:
                        diff(field,"",old[field],value)
                for stage,edits in final["history"]:
                    events[stage]+=len(edits)
                for layer,actual in (("baseline",parent["spans"]),("spans",spans)):
                    for j,(a,b) in enumerate(zip_longest(old[layer],actual)):
                        if a==b:
                            continue
                        if a is None or b is None:
                            diff(layer,j,a,b)
                            continue
                        for key in STRUCT:
                            if a[key]!=b[key]:
                                diff(layer+"/"+key,j,a[key],b[key])
                        if layer=="baseline":
                            continue
                        for key in ("prob","risk"):
                            x,y=a[key],b[key]
                            if x==y:
                                continue
                            scores["different"]+=1
                            if x is None or y is None or not math.isfinite(y):
                                scores["missing"]+=1
                            else:
                                delta=abs(x-y)
                                scores["max_abs"]=max(scores["max_abs"],delta)
                                scores["above"]+=int(delta>1e-12)
                            diff("puan/"+key,j,x,y)
                left=[n for s in old["spans"] for n in s["ids"]]
                right=[n for s in spans for n in s["ids"]]
                if left!=right:
                    diff("token dizisi","",left,right)
                c["same_sequences"]+=int(left==right)
                compare_positions(panel,doc,grouped.pop((panel,sid),()),saved,extra,final,parent["paths"],
                                  guards,c,gains,diff)
            if idx%10==0 or idx==51:
                tick(f"Karşılaştırma · {idx}/51 parti")
    require(not grouped and not saved,"Eksik kaynak konumu")
    total=Counter()
    for v in per.values():
        total.update(v)
    expected_gains={s["stage"]:s["last_step_gains"] for s in read(out/"motor.json")["policy"]}
    structural=(not extra and guards==GOALS and gains==expected_gains
                and all(total[k]==n for k,n in FIXED.items())
                and all((per[p]["sentences"],per[p]["positions"])==v for p,v in PANELS.items())
                and not any(not k.startswith("puan/") for k in fields))
    close=not (scores["missing"] or scores["above"])
    return dict(expected=GOALS, guards=guards, goals=FIXED, total=total, panels=per, differences=fields,
                scores=scores, scores_close=close, structural_match=structural, exact=structural and not fields,
                stages=events, last_gain=gains, expected_gain=expected_gains, passed=structural and close)
