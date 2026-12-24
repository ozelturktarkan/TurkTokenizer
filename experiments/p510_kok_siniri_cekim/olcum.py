"""Kapanan bağlam ve sınır kayıtlarını P509 ile karşılaştır. Üretim kararı yok."""
from collections import Counter
import csv
import io
import json
from .bag import compare,axes,key
from .dosya import atomic,save
from .hazirla import HERE,PREV,RUN,read,require,table
from .izler import stream


def export(path,rows):
    def clean(v):
        if isinstance(v,(dict,list,tuple)):
            return key(v)
        s=str(v).replace("\n"," ").replace("\r"," ").replace("\t"," ")
        return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s
    f=io.StringIO(newline="")
    w=csv.writer(f,delimiter="\t",lineterminator="\n")
    columns=list(rows[0])
    w.writerow(columns)
    for row in rows:
        w.writerow([clean(row[c]) for c in columns])
    atomic(path,"\ufeff"+f.getvalue())


def counts(items):
    numbers={k:sum(r[k] for r in items) for k in
        ("active","available","anchor","direct","boundary_only","additional_tail","complex","person",
         "case","other","ending","selected","exact","kept","split_hit","shared","rewrite_risk","indirect_risk")}
    return dict(n=len(items),words=len({r["word"] for r in items}),**numbers,
                scope=dict(Counter(r["scope"] for r in items)),decisions=dict(Counter(r["decision"] for r in items)),
                cues=dict(Counter(r["cue"] for r in items)))


def study(row):
    if not row["anchor"]:
        return "dayanak yok"
    if not row["complex"]:
        return "tek çekim"
    if row["other"] or row["ending"]:
        return "ek fiil veya diğer"
    if row["person"] and row["case"]:
        return "iyelik ve hâl"
    if row["person"]:
        return "iyelik kişisi"
    if row["case"]:
        return "hâl"
    return "olay dizisi"


def describe(v):
    _,poss,case,other,end,tail=axes(v)
    return "+".join(mid for mid,_ in tail)+" → "+end


def summarize(out,checks,tick):
    saved=read(out/"girdiler.json")
    prior=table(RUN/"konumlar_807.tsv")
    clues={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    require(len(clues)==len(prior)==807 and len(saved["forms"])==538,"Kapsam")
    reviewed=read(HERE/"inceleme.json")["notes"]
    rows=[]
    for pos,r in enumerate(prior,1):
        a=r["address"]
        clue=clues.pop(a)
        form=saved["forms"][r["raw"]]
        require(all(r[k]==clue[k] for k in ("raw","document")) and form["word"]==r["word"]
                and form["keys"]==json.loads(r["original_keys"]) and form["views"]==json.loads(r["new_views"]),a)
        edges={tuple(v) for v in form["edges"]}
        diff=compare(edges,set(form["keys"]),r["gold"],r["choice"])
        require(all(diff[k]==v for k,v in form["dimensions"].items()) and
                all(diff[k]==(r[old]=="True") for k,old in (("direct","from_gold"),("active","supported"),
                    ("available","available"),("kept","choice_kept"),("exact","correct"),
                    ("split_hit","chosen_hit"),("complex","multiple_views"))),a+" P509")
        if diff["exact"]:
            require(diff["kept"] and diff["rewrite_risk"]==(r["rewrite_risk"]=="True"),a+" koruma")
        anchor=diff["anchor_views"]
        anchor_person=axes(anchor[0])[1] if anchor else ()
        cue_status="öneri yok"
        if clue["suggest"]:
            cue_status=("dayanak yok" if not anchor else "uyum" if anchor_person==(clue["suggest"],)
                        else "incele")
        result=dict(address=a,raw=r["raw"],word=r["word"],group=r["group"],document=r["document"],
            state=r["state"],p509_status=r["status"],selector=r["selector"],fresh=r["fresh"]=="True",
            **diff,axis=study(diff),anchor_tail=" | ".join(map(describe,anchor)),
            all_tails=" | ".join(map(describe,form["views"])),cue=clue["cue"],suggest=clue["suggest"],
            evidence=clue["evidence"],cue_status=cue_status,gold=r["gold"],choice=r["choice"],
            retained_choice=r["choice"],original_keys=form["keys"],views=form["views"],context=clue["context"])
        rows.append(result)
        if pos%300==0:
            tick(f"Çekim ve sınır · {pos}/807")
    require(not clues,"Artan iz")
    targets=[r for r in rows if r["group"]=="hedef"]
    controls=[r for r in rows if r["group"]=="kontrol"]
    direct=[r for r in controls if r["direct"]]
    multiple=[r for r in targets if r["complex"]]
    choices=[r for r in rows if r["selected"]]
    guards=[r for r in controls if r["exact"]]
    focus=[r for r in rows if r["address"] in reviewed]
    require([len(xs) for xs in (targets,controls,direct,multiple,choices,guards,focus)]==
            [90,717,630,57,89,69,6],"P509 paydaları")
    require(all(r["choice"]==r["retained_choice"]==r["gold"] and r["gold"] in r["original_keys"] for r in guards)
            and all(r["choice"]==r["retained_choice"] for r in rows),"Seçim kaybı")
    require(all(r["anchor"] and not r["available"] for r in targets) and
            sum(r["anchor"] for r in rows)==720 and all(r["direct"] for r in direct),"Dayanak")
    require(all(r["address"] in {x["address"] for x in multiple} and
                axes(r["gold"])[1:3]==(("POSS_2_SING",),("CASE_LOC",)) and
                {axes(v)[1:3] for v in r["views"]}=={(("POSS_2_SING",),("CASE_LOC",)),
                                                   (("POSS_3_SING",),("CASE_LOC",))} for r in focus),"Kişi çiftleri")
    groups={k:counts(items) for k,items in (("all",rows),("targets",targets),("controls",controls),
        ("direct",direct),("multiple",multiple),("choices",choices),("correct",guards),("focus",focus),
        ("fresh_targets",[r for r in targets if r["fresh"]]))}
    across=groups["all"]
    require(across["direct"]==groups["direct"]["boundary_only"]+groups["direct"]["additional_tail"]
            and across["exact"]==69 and across["kept"]==89,"Sayım")
    for name,items in (("sinirlar",saved["paths"]),("konumlar_807",rows),("kaynak_630",direct),
                       ("coklu_57",multiple),("koruma_69",guards),("secimler_89",choices)):
        export(out/(name+".tsv"),items)
    small=[dict(address=r["address"],raw=r["raw"],context=r["context"],source=r["anchor_tail"],
                options=r["all_tails"],cue=r["cue"],evidence=r["evidence"],suggest=r["suggest"],
                comparison=r["cue_status"],agent_note=reviewed[r["address"]],label_changed=False) for r in focus]
    export(out/"kisi_6.tsv",small)
    totals=dict(positions=len(rows),controls=len(controls),targets=len(targets),direct=len(direct),
                boundary_only=groups["direct"]["boundary_only"],also_other_tails=groups["direct"]["additional_tail"],
                multiple_targets=len(multiple),choices=len(choices),retained=across["kept"],correct=len(guards),
                correct_kept=groups["correct"]["kept"],rewrite_risk=groups["correct"]["rewrite_risk"],
                indirect=groups["correct"]["indirect_risk"],focus=len(small))
    save(out/"kontroller.json",dict(checks=checks,applied=False,source_run=RUN.name,
        guards=[r["address"] for r in guards],focus=[r["address"] for r in focus],
        original_choice={r["address"]:r["choice"] for r in choices},labels_changed=False))
    return dict(phase="P510",source_run=RUN.name,checks=checks,totals=totals,groups=groups,focus=small,
                multiple_axes=dict(Counter(r["axis"] for r in multiple)),agent_draft=True,
                applied=False,independent_evaluation=False,production_changed=False,model_scored=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False,labels_changed=False)
