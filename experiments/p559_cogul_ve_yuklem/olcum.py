"""Kaynaklar sadece kayıtlı önerileri karşılaştırmak için kullanılır."""
import json
from collections import Counter
from experiments.p543_kontrollu_a3.dosya import read,save,export,digest,require,table
from .hazirla import RUN,HERE,FLAGS,OUTPUTS,TAG


def verify_trace(out,tag):
    m=read(out/"oneri_makbuzu.json")
    require(m["phase"]=="P559" and m["preparation"]==tag and m["source"]==digest(RUN/"bag_izleri.json")
            and m["model"]==read(HERE/"plan.json")["components"]["inner_A"] and
            m["proposals"]==digest(out/"oneriler.json"),"Öneri makbuzu")


def controls(out,records):
    def load(name,n):
        rows=table(RUN/(name+".tsv"))
        require(len(rows)==len({w["address"] for w in rows})==n,name)
        return rows
    a,b,c,d=[load(name,n) for name,n in (("koruma_22",22),("koruma_17",17),
                                          ("kontrol_146",146),("panel_515",515))]
    gains={w["address"] for w in a if w["historical_after"]==w["reference"] and w["restored_kept"]=="True"}
    require(gains=={w["address"] for w in b},"17 geri kazanım")
    active={k for k,v in records.items() if v["link"] is not None}
    require(active.isdisjoint(w["address"] for w in a+c+d),"Dış kontrole müdahale")
    require(all(w["proposal"]==w["cold"] and w["ids_after"]==w["cold_ids"] for w in d),"Panel yolu veya ID")
    results=[]
    for name,group,n in (("örnek",a,22),("kazanım",b,17),("kontrol",c,142),("panel",d,489)):
        if name=="örnek":
            hits=sum(w["combined"]==w["reference"] for w in group)
        elif name=="kontrol":
            hits=sum(w["selected"]==w["gold"] for w in group)
        elif name=="panel":
            hits=sum(w["proposal"]==w["reference"] for w in group)
        else:
            hits=len(gains)
        require(hits==n,name)
        results.append(dict(group=name,n=len(group),before=n,kept=hits,changed=0))
    export(out/"koruma.tsv",results)
    return results


def evaluate(w,t,proposal,role):
    addr=w["address"]
    ch=proposal["choice"]
    q=proposal["link"]
    old=t["link"]
    primary=q["primary"] if q else []
    secondary=q["secondary"] if q else []
    diag=q["surface_only"] if q else None
    off=q["offset"] if q else 0
    token=t["offsets"][off-1] if off else None
    pos=token["address"] if token else ""
    require(primary==old["keys"] and (not old["offset"] or off==old["offset"]),addr+" eski yollar")
    require((not off or set(primary+secondary)<=set(token["keys"])) and
            (not diag or token["complete"] and not token["keys"] and not primary+secondary),
            addr+" kapalı adaylar")
    want=w["expected_address"]
    exact=w["expected_key"]
    loc=bool(want and pos==want)
    old_ok=loc and exact in primary
    alt=loc and exact in secondary
    surface_match=False
    if diag and loc and exact:
        root,part,chain,end=json.loads(exact)
        surface_match=(root==diag["infinitive"] and part==end=="NOUN" and
            chain==[["CASE_LOC","-"]] and root+diag["suffix"]==token["raw"].lower())
    require(old_ok==(w["full_match"]=="True") and (want or not pos),addr+" eski bağ ve erteleme")
    paths={v["key"]:v for v in t["paths"] if v["poss"]}
    for name in ("context","model","pick"):
        require(not ch[name] or ch[name] in paths,addr+" eylem adı")
    occupied=bool(w["possessive"])
    number_ok=occupied and ch["number"]==(w["plural"]=="True")
    owner_ok=occupied and ch["owner"]==w["possessive"]
    require((not occupied or w["one_number"]!="True" or number_ok) and
            (w["one_owner"]!="True" or owner_ok),addr+" eski sayı ve kişi")
    return dict(address=addr,raw=w["raw"],role=role,possessed=occupied,source_plural=w["plural"],
        source_owner=w["possessive"],predicted_plural=ch["number"],predicted_owner=ch["owner"],
        number_ok=number_ok,owner_ok=owner_ok,ambiguous=bool(proposal["scores"]),
        context_pick=ch["context"],context_hit=ch["context"]==w["reference"],
        model_pick=ch["model"],model_hit=ch["model"]==w["reference"],
        joint_pick=ch["pick"],joint_hit=ch["pick"]==w["reference"],choice_reason=ch["reason"],
        expected=w["expected"],expected_address=want,prior=w["predicted"],proposed=token["raw"] if token else "",
        position=loc,primary_match=old_ok,alternative_match=alt,available_match=old_ok or alt,
        surface_match=surface_match,including_hypothesis=old_ok or alt or surface_match,
        kept_hold=not want and not pos,prior_keys=json.dumps(primary,ensure_ascii=False),
        alternatives=json.dumps(secondary,ensure_ascii=False),coverage=w["coverage"],
        link_reason=q["reason"] if q else "dal kapalı",context=w["context"])


def metrics(rows):
    fields=("number_ok","owner_ok","position","primary_match","alternative_match","available_match",
            "surface_match","including_hypothesis","kept_hold","context_hit","model_hit","joint_hit")
    return dict(n=len(rows),**{k:sum(w[k] for w in rows) for k in fields})


def summarize(out,tag,source):
    verify_trace(out,tag)
    decisions=read(out/"oneriler.json")
    prior=read(RUN/"bag_izleri.json")
    require(prior.keys()==decisions.keys() and len(prior)==109,"Adres kapsamı")
    ctl=controls(out,decisions)
    groups=table(source/"korumalar.tsv")
    roles={w["address"]:w for w in groups}
    main=[]
    for w in table(RUN/"bag_42.tsv"):
        a=w["address"]
        item=roles[a]
        require(item["draft_fit"]==item["draft_calibration"]=="0",a+" taslak koruması")
        row=evaluate(w,prior[a],decisions[a],item["role"])
        if row["ambiguous"]:
            require(item["original_fit"]=="1" and item["role"]=="ranker_fit",a+" eski öğrenme")
        main.append(row)
    focus=[r for r in main if r["ambiguous"]]
    old={w["address"] for w in table(RUN/"acik_16.tsv")}
    gaps=[r for r in main if r["address"] in old]
    extra=[]
    for w in table(RUN/"diger_67.tsv"):
        a=w["address"]
        old_link=prior[a]["link"]
        q=decisions[a]["link"]
        require(not decisions[a]["scores"] and (q is None or
                q["primary"]==old_link["keys"] and q["offset"]==old_link["offset"]
                and not q["surface_only"] and not q["secondary"]),a+" karşılaştırma")
        extra.append(dict(address=a,raw=w["raw"],active=w["active"],changed=False))
    require([len(g) for g in (main,focus,gaps,extra)]==[42,3,16,67] and
            {w["address"] for w in main+extra}==prior.keys(),"42, 3, 16, 67")
    for name,rows in (("inceleme_42",main),("cogul_3",focus),("yuklem_16",gaps),("diger_67",extra)):
        export(out/(name+".tsv"),rows)
    total,missing=metrics(main),metrics(gaps)
    require(total["primary_match"]==35 and total["position"]>=36 and total["kept_hold"]==5 and
            missing["primary_match"]==10 and missing["position"]>=11 and missing["kept_hold"]==4
            and missing["available_match"]<=11 and sum(w["possessed"] for w in main)==41,"Koruma ve aday sınırı")
    info=read(source/"sonuclar.json")
    require(info["preparation"]==TAG and info["recovery"]["scan_repeated"] is False,"P558 kaynak bağı")
    return dict(phase="P559",preparation=tag,components=info["components"],source558=source.name,
        receipt558=digest(source/"receipt.json"),total=total,gaps=missing,plural=metrics(focus),
        controls=ctl,history=info["counts"],pools=read(source/"egitim_taslagi.json")["a2"]["pools"],
        **FLAGS)


def audit(out,tag,source):
    p=read(out/"receipt.json")
    require(p["phase"]=="P559" and p["preparation"]==tag and p["receipt558"]==digest(source/"receipt.json")
            and p["outputs"]=={f:digest(out/f) for f in OUTPUTS},"P559 çıktı özeti")
    verify_trace(out,tag)
    result=read(out/"sonuclar.json")
    for name,section in (("inceleme_42","total"),("cogul_3","plural"),("yuklem_16","gaps")):
        data=table(out/(name+".tsv"))
        for k,v in result[section].items():
            require(v==(len(data) if k=="n" else sum(w[k]=="True" for w in data)),name+" "+k)
