"""Kayıtlı aday ve puanların özeti. Öğrenme veya eşik seçimi yapılmaz."""
from collections import Counter
import json
import math
from experiments.p543_kontrollu_a3.dosya import export,table,stream,save,read,digest,require
from .hazirla import HERE,PREV,SOURCE,ROLES,FAMILIES,prior
from .katki import PAIRS,MODES,PARTS,DIMENSIONS,kind,choice,nll


def visible(x):
    if isinstance(x,str) and x.lstrip().startswith(("=","+","-","@")):
        return "'"+x
    return x


def summary(scope,rows,start,end):
    gain=lost=before=after=changes=0
    delta=Counter()
    for w in rows:
        a=w["wins"][start]
        b=w["wins"][end]
        first=a==w["target"]
        last=b==w["target"]
        before+=first
        after+=last
        changes+=a!=b
        gain+=last and not first
        lost+=first and not last
        delta[w["document"]]+=last-first
    def avg(key):
        return math.fsum(w["loss"][key] for w in rows)/len(rows) if rows else None
    require(after-before==gain-lost,scope)
    return dict(scope=scope,pair=start+end,n=len(rows),documents=len(delta),before=before,after=after,
                gain=gain,lost=lost,net=gain-lost,changed=changes,changed_wrong=changes-gain-lost,
                doc_gain=sum(d>0 for d in delta.values()),doc_loss=sum(d<0 for d in delta.values()),
                nll_before=avg(start),nll_after=avg(end))


def detail(w):
    d=w["detail"]
    keys=w["keys"]
    wins=w["wins"]
    return dict(address=w["address"],raw=visible(w["raw"]),role=w["role"],family=w["family"],
                previous=w["old"],transition=w["transition"],step=w["step"],gold=keys[w["target"]],
                **{k:keys[wins[k]] for k in MODES},
                affected_candidates=sum(bool(cols) for cols in w["extra"]),
                different_columns=len({col for cols in w["extra"] for col in cols}),
                first=keys[d["ref"]],challenger=keys[d["rival"]],
                **{"margin_"+k:d["margins"][k] for k in MODES},
                common_change=d["shared"],extra_change=d["extra"],**d["parts"],rounding=d["rounding"],
                **{"nll_"+k:w["loss"][k] for k in MODES})


def inventory(out,focus):
    import numpy as np
    vocab=read(SOURCE/"B/vocabulary.json")
    weights=np.load(SOURCE/"B/weights.npy",allow_pickle=False)
    uses,positions,differences=Counter(),Counter(),Counter()
    for w in focus:
        local=Counter(c for ids in w["extra"] for c in ids)
        uses.update(local)
        positions.update(local.keys())
        differences.update(i for i,n in local.items() if n<len(w["keys"]))
    rows=[]
    used=Counter()
    for i,feature in enumerate(vocab,DIMENSIONS):
        group,core,*other=json.loads(feature)
        if positions[i]:
            used[group]+=1
        rows.append(dict(index=i,component=group,family=core[0],weight=float(weights[i]),positions=positions[i],
                         varying=differences[i],candidate_rows=uses[i],feature=feature))
    require(len(rows)==20672 and sum(used.values())==len(positions),"Sütun dökümü")
    export(out/"ozellik_20672.tsv",rows)
    return dict(total=len(rows),active=len(positions),unused=len(rows)-len(positions),varying=len(differences),
                by_component={k:used[k] for k in PARTS},positions_with_column=sum(any(v["extra"]) for v in focus))


def verify_rows(rows):
    require(len(rows)==len({w["address"] for w in rows})==20927,"İz sayısı")
    for w,prev in zip(rows,prior(),strict=True):
        a=w["address"]
        keys=w["keys"]
        wins=w["wins"]
        require(a==prev["address"] and w["role"]==prev["role"] and w["old"]==prev["old_change"] and
                w["family"]==prev["family"] and w["raw"]==prev["raw"] and w["document"]==prev["document"]
                and w["focus"]==(prev["distinct"]=="1") and w["transition"]==prev["transition"]
                and w["step"]==kind(wins["A"],wins["C"],wins["B"]),a+" önceki konum")
        require(keys[w["target"]]==prev["gold"] and len(keys)==len(w["extra"]) and
                all(keys[wins[k]]==prev[k] for k in ("A","B")),a+" adaylar")
        for k in MODES:
            vals=w["values"][k]
            require(wins[k]==choice(keys,vals) and math.isclose(w["loss"][k],nll(vals,w["target"]),
                    abs_tol=1e-12,rel_tol=1e-12),a+" puan")
        if not w["focus"]:
            require(w["values"]["C"]==w["values"]["B"] and w["values"]["A"]==w["values"]["D"]
                    and not any(w["extra"]),a+" kapsam")
        d=w["detail"]
        require(math.isclose(d["margins"]["B"]-d["margins"]["A"],d["shared"]+d["extra"],
                             abs_tol=1e-10),a+" puan farkı")


def summarize(out):
    rows=list(stream(out/"izler.jsonl.gz"))
    verify_rows(rows)
    changed=[w for w in rows if w["wins"]["A"]!=w["wins"]["B"]]
    focus=[w for w in rows if w["focus"]]
    outside=[w for w in rows if not w["focus"]]
    control=[w for w in rows if w["old"] in ("lost","gain")]
    historical={t["adres"]:t for t in table(PREV/"degisen_21.tsv")}
    require(len(changed)==21 and {w["address"] for w in changed}==historical.keys() and
            len(focus)==307 and len(outside)==20620 and len(control)==100,"Alt gruplar")
    changed.sort(key=lambda w:(not w["focus"],ROLES.index(w["role"]),w["address"]))
    export(out/"degisen_21.tsv",[dict(**detail(w),context=historical[w["address"]]["bağlam"]) for w in changed])
    export(out/"odak_307.tsv",[detail(w) for w in focus])
    export(out/"kontrol_100.tsv",[detail(w) for w in control])
    inv=inventory(out,focus)
    sets={"tümü":rows,"odak":focus,"işaretsiz":outside,"değişen":changed,
          "değişen işaretli":[w for w in changed if w["focus"]],
          "değişen işaretsiz":[w for w in changed if not w["focus"]],
          "kontrol":control,"eski kayıp":[w for w in control if w["old"]=="lost"],
          "eski kazanım":[w for w in control if w["old"]=="gain"],
          "adayı yarışan 699":[w for w in rows if w["old"]],
          "dengelenen":[w for w in rows if w["step"]=="dengelendi"]}
    for name in FAMILIES:
        sets[name]=[w for w in focus if w["family"]==name]
    for role in ROLES:
        subset=[w for w in rows if w["role"]==role]
        sets[role]=subset
        sets[role+"/odak"]=[w for w in subset if w["focus"]]
        for name in FAMILIES:
            sets[role+"/"+name]=[w for w in subset if w["family"]==name]
    stats={name:{x+y:summary(name,part,x,y) for x,y in PAIRS} for name,part in sets.items()}
    export(out/"gruplar.tsv",[v for group in stats.values() for v in group.values()])
    for g in stats.values():
        require(g["AB"]["net"]==g["AC"]["net"]+g["CB"]["net"]==g["AD"]["net"]+g["DB"]["net"],
                "Net değişim ayrımı")
    previous=read(SOURCE/"result.json")["groups"]
    for k in ROLES:
        for key,old in ((k,k),(k+"/odak",k+"/iki işaret")):
            data=stats[key]["AB"]
            require(all(data[i]==previous[old][i] for i in ("n","gain","lost","net","changed")),
                    key+" eski sayım")
    require(stats["tümü"]["AB"]["gain"]==9 and stats["tümü"]["AB"]["lost"]==12
            and stats["işaretsiz"]["CB"]["changed"]==0 and stats["değişen işaretsiz"]["AC"]["changed"]==18
            and stats["kontrol"]["AB"]["before"]==83 and stats["kontrol"]["AB"]["after"]==84
            and stats["adayı yarışan 699"]["AB"]["n"]==699,"Denetim grupları")
    return dict(phase="P544",source_run=SOURCE.name,groups=stats,inventory=inv,
                steps=dict(Counter(w["step"] for w in changed)),
                max_abs_rounding=max(abs(w["detail"]["rounding"]) for w in rows),
                primary="assessment",training_applied=False,calibration_applied=False,applied=False,
                sealed_test_used=False,production_changed=False,independent_result=False,selected=None,
                scorer_ids=read(HERE/"plan.json")["scorer_ids"])


def audit(out):
    rc=read(out/"receipt.json")
    from .hazirla import OUTPUTS
    require(rc["phase"]=="P544" and rc["preparation"]==digest(HERE/"preparation.json") and
            rc["outputs"]=={name:digest(out/name) for name in OUTPUTS},"P544 makbuzu")
    result=read(out/"result.json")
    require(result["scorer_ids"]==read(HERE/"plan.json")["scorer_ids"] and result["selected"] is None
            and not any(result[k] for k in ("training_applied","calibration_applied","sealed_test_used",
                    "applied","production_changed")),"Yalnız puanlama")
    controls={t["address"] for t in table(SOURCE/"kontrol_100.tsv")}
    selected={}
    for f,n in (("degisen_21",21),("odak_307",307),("kontrol_100",100)):
        data=table(out/(f+".tsv"))
        selected[f]={t["address"] for t in data}
        require(len(selected[f])==len(data)==n,f)
    require(len(selected["degisen_21"]&selected["odak_307"])==3 and controls==selected["kontrol_100"],
            "Kesişimler")
    columns=table(out/"ozellik_20672.tsv")
    require(len(columns)==len({v["index"] for v in columns})==20672 and
            sum(int(v["positions"])>0 for v in columns)==result["inventory"]["active"],"Döküm")
    require(len(table(out/"gruplar.tsv"))==len(result["groups"])*len(PAIRS) and
            len(read(out/"kontroller.json")["checks"])==rc["checks"]==read(HERE/"preparation.json")["checks"],
            "Gruplar ve kontroller")
