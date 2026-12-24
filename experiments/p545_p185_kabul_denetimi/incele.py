"""İki tarama da kapandıktan sonra referans yollarını ve korumaları denetle."""
from collections import Counter
import csv
import io
import json
from experiments.p543_kontrollu_a3.dosya import atomic,digest,read,table,require
from .hazirla import HERE,OLD,PANELS,OUTPUTS,A1

STAGES={
    "absent":"A1’de kanonik yol yok",
    "incomplete":"Arama tamamlanmadı",
    "unencodable":"Anahtar var, kodlanabilir yol yok",
    "missing_ids":"Kanonik yol var, web kimlik dizisi yok",
    "choice":"Ulaşılabilir başka aday seçildi",
    "realization":"Aynı anahtarın başka fiziksel yolu seçildi",
    "ok":"Kaynak eşleşti"
}
DIFF={"lemma":"kök","pos":"kök türü","chain":"ek zinciri","final":"son tür",
      "ids":"fiziksel kimlikler","same":"aynı yol","unknown":"belirsiz"}


def prefix(a,b):
    x,y=json.loads(a),json.loads(b)
    return next((j for j in range(4) if x[j]!=y[j]),4)


def diff(level):
    return ("lemma","pos","chain","final","same")[level]


def classify(candidates,complete,wanted,expected_ids,selected_ids):
    """Kanonik yol ile fiziksel gerçekleşmeyi ayrı denetle. İlk sıra A3'ün seçimi."""
    index=next((j for j,t in enumerate(candidates) if t["key"]==wanted),None)
    if not complete:
        return "incomplete",None,"unknown"
    if index is None:
        common=max((prefix(t["key"],wanted) for t in candidates),default=0)
        return "absent",None,diff(common)
    rank=index+1
    physical=candidates[index]["ids"]
    if not physical:
        return "unencodable",rank,"ids"
    if expected_ids is not None and expected_ids not in physical:
        return "missing_ids",rank,"ids"
    if rank>1:
        return "choice",rank,diff(prefix(candidates[0]["key"],wanted))
    if expected_ids is not None and selected_ids!=expected_ids:
        return "realization",rank,"ids"
    return "ok",rank,"same"


def outcome(p,q,ref,word):
    code=word["address"]
    require(p["route"]=="BPE" and q["route"]=="MORPH" and q["chosen"]==ref["chosen"]
            and q["ids"]==ref["ids"] and q["old_choice"]==p["chosen"],code+" P21/P185 geçmişi")
    candidates=q["candidates"]
    require(candidates and candidates[0]["key"]==q["chosen"] and q["ids"] in candidates[0]["ids"]
            and len(candidates)==len({a["key"] for a in candidates}),code+" sıralama")
    status,rank,level=classify(candidates,q["search_complete"],ref["gold"],ref["gold_ids"],q["ids"])
    root=prefix(ref["gold"],q["chosen"])>=2
    if word["panel"]=="DEV":
        require(q["reason"]==ref["reason"] and p["chosen"]==ref["old_choice"]
                and (ref["a1"]=="present")==bool(rank) and q["search_complete"],code+" DEV A1")
    else:
        root=json.loads(q["chosen"])[:2]==ref["root_key"] and q["ids"][0]==ref["root_id"]
        require(root==(ref["root_state"]=="correct"),code+" P225 kök eşi")
    require((status=="ok")==(ref["group"]=="new_match"),code+" kaynak ya da koruma farkı")
    expected=candidates[rank-1] if rank else None
    a,b=word["start"],word["end"]
    text=word["text"]
    context=text[max(0,a-55):a]+"["+text[a:b]+"]"+text[b:b+55]
    roots={tuple(json.loads(row["key"])[:2]) for row in candidates}
    return dict(panel=word["panel"],address=code,document=word["document"],sentence=word["sentence"],
        token=ref["token"],start=a,end=b,raw=word["raw"],context=context,group=ref["group"],
        status=status,detail=level,selected_diff=("ids" if status=="realization" else
            diff(prefix(ref["gold"],q["chosen"]))),root_match=root,search_complete=q["search_complete"],
        candidate_count=len(candidates),root_count=len(roots),physical_count=q["physical"],
        gold_rank=rank,gold_score_gap=None if not expected else candidates[0]["score"]-expected["score"],
        gold_key=ref["gold"],gold_ids=ref["gold_ids"],selected_key=q["chosen"],selected_ids=q["ids"],
        P21_choice=p["chosen"],choice_changed=p["chosen"]!=q["chosen"],P21_reason=p["reason"],
        P185_reason=q["reason"],P21_risk=p["risk"],P21_threshold=p["threshold"],
        P185_risk=q["risk"],P185_threshold=q["threshold"],margin=q["margin"],
        multiple_roots=len(roots)>1,witness_agrees=q["witness_choice"]==q["chosen"],
        same_ids_rival=any(q["ids"] in t["ids"] for t in candidates[1:]))


def cell(v):
    if v is None:
        return ""
    if isinstance(v,list):
        return json.dumps(v,ensure_ascii=False,separators=(",",":"))
    if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")):
        return "'"+v
    return v


def write_table(path,rows,fields):
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=fields,delimiter="\t",lineterminator="\n")
    writer.writeheader()
    for t in rows:
        writer.writerow({k:cell(v) for k,v in t.items()})
    atomic(path,buf.getvalue().encode("utf-8-sig"))


def group_counts(rows):
    result=[]
    for panel in PANELS:
        block=[t for t in rows if t["panel"]==panel]
        for feature in ("P185_reason","P21_reason","multiple_roots","witness_agrees","same_ids_rival","choice_changed"):
            for value in sorted({t[feature] for t in block}):
                matches=[t for t in block if t[feature]==value]
                bad=[t for t in matches if t["group"]=="new_mismatch"]
                result.append(dict(panel=panel,feature=feature,value=value,n=len(matches),
                       controls=len(matches)-len(bad),mismatches=len(bad),
                       absent=sum(t["status"]=="absent" for t in bad),
                       reachable=sum(t["status"]=="choice" for t in bad)))
    return result


def summarize(out,raw,refs):
    a,b=(read(out/(k+".json")) for k in ("p21","p185"))
    require(a.keys()==b.keys()==raw.keys()==refs.keys(),"İki tarama ve referans kapsamı")
    rows=[outcome(a[code],b[code],refs[code],raw[code]) for code in sorted(raw)]
    issues=[t for t in rows if t["group"]=="new_mismatch"]
    kept=[t for t in rows if t["group"]=="new_match"]
    absent=[t for t in issues if t["status"]=="absent"]
    other=[t for t in issues if t["status"] not in ("absent","choice")]
    require(len(issues)==31 and len(kept)==484 and all(t["status"]=="ok" for t in kept),
            "31 uyuşmazlık ve 484 koruma")
    for f,part in (("uyusmazlik_31",issues),("koruma_484",kept),("aday_eksikleri",absent),("diger_engeller",other)):
        write_table(out/(f+".tsv"),part,list(rows[0]))
    groups=group_counts(rows)
    write_table(out/"gruplar.tsv",groups,list(groups[0]))
    counts={}
    for panel,n,m in (("DEV",24,388),("P225",7,96)):
        target=[t for t in issues if t["panel"]==panel]
        control=[t for t in kept if t["panel"]==panel]
        require(len(target)==n and len(control)==m,panel+" konum sayısı")
        counts[panel]=dict(n=n,protected=m,control_choice_changes=sum(t["choice_changed"] for t in control),
             classified=dict(Counter(t["status"] for t in target)),
             missing=dict(Counter(t["detail"] for t in target if t["status"]=="absent")),
             mismatch_choice_changes=sum(t["choice_changed"] for t in target),
             root_matches=sum(t["root_match"] for t in target),
             gates=dict(Counter(t["P185_reason"] for t in target)),
             distinct_surfaces=len({t["raw"] for t in target}),
             documents=len({t["document"] for t in target}))
    require(counts["DEV"]["classified"].get("absent",0)==12 and counts["P225"]["root_matches"]==3,
            "Geçmiş aday ve kök sayıları")
    return dict(phase="P545",source_run=OLD.name,components=read(HERE/"plan.json")["models"],counts=counts,
        targets=issues,groups=groups,training_applied=False,calibration_applied=False,labels_changed=False,
        threshold_search=False,production_changed=False,applied=False,sealed_test_used=False,independent_result=False)


def audit(out):
    proof=read(out/"receipt.json")
    tag=digest(HERE/"preparation.json")
    result=read(out/"sonuclar.json")
    model=read(HERE/"plan.json")["models"]
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==result["phase"]=="P545" and proof["preparation"]==tag
        and proof["outputs"]=={k:digest(out/k) for k in OUTPUTS} and model["a1"]==A1 and
        proof["components"]==result["components"]==model and
        len(tests)==len(set(tests))==proof["checks"]==read(HERE/"preparation.json")["checks"],"P545 makbuzu")
    for flag in ("training_applied","calibration_applied","labels_changed","threshold_search",
                 "production_changed","applied","sealed_test_used","independent_result"):
        require(not proof[flag] and not result[flag],flag)
    for k in ("p21","p185"):
        check=read(out/(k+"_makbuz.json"))
        require(check["preparation"]==tag and check["arm"]==k and check["count"]==515
                and check["sha256"]==digest(out/(k+".json")),k+" kayıtları")
    bad=table(out/"uyusmazlik_31.tsv")
    good=table(out/"koruma_484.tsv")
    require(len(bad)==31 and len(good)==484 and {t["address"]for t in good+bad}==
            {t["address"] for t in read(HERE/"konumlar.json")} and
            all(t["status"]=="ok" for t in good) and all(t["status"]!="ok" for t in bad),
            "Sonuçtaki konumlar")
    require(table(out/"aday_eksikleri.tsv")==[t for t in bad if t["status"]=="absent"] and
            table(out/"diger_engeller.tsv")==[t for t in bad if t["status"] not in ("absent","choice")],
            "Ayrı listeler")
    for name in PANELS:
        plan=read(HERE/"plan.json")["panels"][name]
        totals=result["counts"][name]
        require(sum(t["panel"]==name for t in good)==totals["protected"]==plan["new_match"] and
                sum(t["panel"]==name for t in bad)==totals["n"]==plan["new_mismatch"] and
                Counter(t["status"] for t in bad if t["panel"]==name)==totals["classified"],
                name+" paneli")
