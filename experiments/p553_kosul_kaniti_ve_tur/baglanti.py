"""Kapalı önerileri P552'de dondurulmuş 21 dilsel hedefle karşılaştır."""
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p552_takdirde_bag_ve_tur.baglanti import evaluate as measure,counts,type_counts
from .hazirla import PREV,RUN,read,table,require


def groups():
    note=read(PREV/"kosu_incelemesi.json")
    missing=set(note["missing_outer"])
    plain=set(note["unmarked_correct_predicate"])
    require(len(missing)==3 and len(plain)==13 and not missing&plain,"P552 alt kümeleri")
    return missing,plain


def arms(rows):
    def hits(col):
        return sum(w[col]==w["gold"] for w in rows)
    return dict(n=len(rows),base=hits("prior_retry"),link=hits("link_retry"),
        type=hits("type_retry"),both=hits("retry"),
        type_hits=sum(json.loads(w["retry"])[-1]==json.loads(w["gold"])[-1] for w in rows),
        first=hits("selected"),gain=sum(w["prior_retry"]!=w["gold"]==w["retry"] for w in rows),
        loss=sum(w["prior_retry"]==w["gold"]!=w["retry"] for w in rows),
        fixed=sum(w["outer_path"]=="True" for w in rows),
        unresolved=[w["address"]for w in rows if w["retry"]!=w["gold"]])


def summary(rows):
    gaps,plain=groups()
    extra=[w for w in rows if w["retry"]]
    dashed=[w for w in rows if w["phrase"]=="istedikleri takdirde"]
    require(len(dashed)==1 and len(extra)==18 and gaps|plain<={w["address"]for w in extra},"Gruplar")
    mark=dashed[0]
    return dict(added=arms(extra),plain=arms([w for w in extra if w["address"] in plain]),
        gaps=arms([w for w in extra if w["address"] in gaps]),
        protected_adj=mark["prior_selected"]==mark["gold"]==mark["selected"] and json.loads(mark["gold"])[-1]=="ADJ",
        local_lost=[w["address"] for w in rows if w["prior_local"]=="True" and w["local_path"]!="True"],
        prior_kept=sum(w["prior_path"]==w["outer_path"]=="True" for w in rows),
        prior_retry_kept=sum(w["prior_retry"]==w["retry"]==w["gold"] for w in extra),
        changed=[w["address"]for w in rows if w["prior_selected"]!=w["selected"]],
        switch_without_evidence=[w["address"]for w in extra if w["retry"]!=w["later"]
                                 and w["outer_path"]!="True"])


def evidence_rows(out,data):
    gaps,plain=groups()
    prev={w["address"]:w for w in table(RUN/"takdirde_21.tsv")}
    oldtypes={w["address"]:w for w in table(RUN/"tur_18.tsv")}
    current={**data["train"],**data["added"]}
    rows=[]
    for w in table(out/"takdirde_21.tsv"):
        k=w["address"]
        old=prev[k]
        d=current[k]
        s=d["scope"] or {}
        b=d.get("retry",{})
        require(w["prior_address"]==old["outer_address"] and w["prior_path"]==old["outer_path"]
                and w["gold"]==old["gold"] and old["selected"]==d["base"] and
                old["first"]==d["first"] and w["selected"]==d["selected"],k+" P552 izi")
        if b:
            require(oldtypes[k]["retry"]==b["base"] and oldtypes[k]["later"]==b["first"]
                    and all(b[t] in (b["first"],d["first"])for t in ("only_link","only_type","selected"))
                    and b["scope"]==s and b["allowed"]==d["allowed"],k+" yeniden seçim")
        rows.append(dict(address=k,phrase=w["phrase"],subset="eksik" if k in gaps else "virgülsüz" if k in plain
                  else "ek kontrol" if b else "önceki üç",boundary=w["boundary"],context=w["context"],
                  expected=w["outer_word"],predicate=w["outer_raw"],outer_address=w["outer_address"],
                  outer_path=w["outer_path"],prior_path=w["prior_path"],prior_local=old["local_path"],
                  local_path=w["local_path"],repair=s.get("repair",""),support=d["support_note"],
                  reason=d["decision_note"],uncertain=w["uncertain"],allowed=str(d["allowed"]),
                  first=w["first"],prior_selected=old["selected"],selected=w["selected"],gold=w["gold"],
                  later=b.get("first",""),prior_retry=b.get("base",""),link_retry=b.get("only_link",""),
                  type_retry=b.get("only_type",""),retry=b.get("selected","")))
    return rows


def evaluate(out,data,controls):
    # P552'nin sabit referansları ve kaynak konumu eşlemesi. Çıktılar yalnız yeni koşu dizininde.
    result=measure(out,data,controls)
    rows=evidence_rows(out,data)
    export(out/"kanit_21.tsv",rows)
    export(out/"eksik_3.tsv",[w for w in rows if w["subset"]=="eksik"])
    export(out/"virgulsuz_13.tsv",[w for w in rows if w["subset"]=="virgülsüz"])
    result["decisions"]=summary(rows)
    return result


def verify_rows(out,data,result):
    rows=table(out/"kanit_21.tsv")
    x=result["decisions"]
    require(rows==evidence_rows(out,data) and summary(rows)==x and len(rows)==21 and
            len({w["address"] for w in rows})==21,"21 konumda tür ve bağ kanıtı")
    require([w for w in rows if w["subset"]=="eksik"]==table(out/"eksik_3.tsv") and
            [w for w in rows if w["subset"]=="virgülsüz"]==table(out/"virgulsuz_13.tsv"),"3 ve 13")
    require(x["added"]["first"]==result["types"]["first_kept"] and
            x["added"]["both"]==result["types"]["retry_recovered"] and
            x["added"]["base"]==result["types"]["base_retry"]==1 and
            x["gaps"]["fixed"]+x["prior_kept"]==result["all"]["outer_paths"] and
            result["all"]["old_paths"]==17,"P552 karşılaştırması")
