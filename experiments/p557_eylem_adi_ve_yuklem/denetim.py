"""Kapalı izleri P435 morfolojisi, P556 sonuçları ve ayrı bağ taslağıyla karşılaştır."""
from collections import Counter
from experiments.p543_kontrollu_a3.dosya import export
from .hazirla import PREV,HERE,RUN,LEDGER,require,read,stream,table
from .bag import path


def index(rows):
    return {w["address"]:w for w in rows}


def source_rows(wanted):
    rows={}
    for w in stream(LEDGER):
        addr=w["address"]
        if addr in wanted:
            rows[addr]=w
            if rows.keys()==wanted:
                break
    require(rows.keys()==wanted,"P435 hedef ve yüklem adresleri")
    return rows


def target_row(k,w,obs,ref,ledger):
    q=obs["link"]
    g=w["source_key"]
    p=path(g)
    wanted=ref["expected"]
    prev=w["outer_address"]
    require(ledger[k]["gold_key"]==g and ledger[k]["raw"]==w["raw"]==obs["raw"],k+" P435 kaynak yolu")
    paths=obs["paths"]
    match=[v for v in paths if v["key"]==g]
    require(len(match)<=1,k+" yinelenen eylem adı yolu")
    active=[v for v in paths if v["poss"]]
    candidates=active if w["possessive"] else paths
    plural="NUMBER_PL" in p.tags
    owners={a["poss"] for a in candidates}
    numbers={a["plural"] for a in candidates}
    roots={(a["root"],a["start"],a["formation"]) for a in candidates}
    slot={v["address"]:v for v in obs["offsets"] if v["address"]}
    main=obs["offsets"][q["offset"]-1] if q["offset"] else None
    actual=main["address"] if main else ""
    if main:
        require(main["offset"]==q["offset"] and q["keys"] and set(q["keys"])<=set(main["keys"]),
                k+" fiziksel komşu yolu")
    expected_key=ledger[wanted]["gold_key"] if wanted else ""
    if wanted:
        require(ledger[wanted]["raw"]==ref["word"],k+" yüklem taslağı")
    token=slot.get(wanted)
    if not wanted:
        coverage="erteleme"
    elif not token or token["raw"]!=ref["word"]:
        coverage="pencere veya hiza"
    elif not token["complete"]:
        coverage="eksik arama"
    elif not token["keys"]:
        coverage="aday yok"
    elif not expected_key:
        coverage="kaynak yok"
    elif expected_key not in token["keys"]:
        coverage="kaynak yolu yok"
    elif expected_key not in token["finite"]:
        coverage="çekim dışında"
    else:
        coverage="çekim adayı var"
    hit=bool(wanted and actual==wanted and main["raw"]==ref["word"])
    exact=bool(hit and expected_key and expected_key in q["keys"])
    before=bool(prev and prev==wanted and w["outer_ref"]=="uyum")
    old_hit=bool(prev and actual==prev and ledger[prev]["gold_key"] in q["keys"])
    old_in_pool=bool(prev and prev in slot and ledger[prev]["gold_key"] in slot[prev]["keys"])
    old_alt=bool(prev and prev in slot and slot[prev]["offset"]in q["alternatives"] and
                 ledger[prev]["gold_key"] in slot[prev]["finite"])
    return dict(address=k,group=w["group"],raw=w["raw"],spelling=w["spelling"],role=ref["role"],
        reference=g,root=p.root,root_pos=p.pos,plural=plural,possessive=w["possessive"],
        candidate_count=len(candidates),source_found=bool(match),one_path=bool(match and len(candidates)==1),
        one_base=bool(match and len(roots)==1),one_number=bool(match and numbers=={plural}),
        one_owner=bool(match and w["possessive"] and owners=={w["possessive"]}),
        possible_owners=" / ".join(sorted(owners)),owner_ambiguous=len(owners)>1,
        active=obs["active"],agreement=obs["agreement"],predicate_person=" / ".join(obs["predicate_person"]),
        previous=w["outer"],previous_address=prev,previous_status=w["outer_ref"],
        previous_path_in_pool=old_in_pool,previous_primary=old_hit,previous_alternative=old_alt,
        expected=ref["word"],expected_address=wanted,expected_key=expected_key,coverage=coverage,
        predicted=main["raw"] if main else "",predicted_address=actual,proposed_paths=len(q["keys"]),
        predicted_pos=hit,full_match=exact,unique_match=bool(exact and len(q["keys"])==1),
        joint=bool(match and exact and obs["active"]),old_draft_hit=before,
        hold=bool(not wanted and not q["offset"]),reason=q["reason"],note=ref["note"],context=w["context"])


def flag(w,name):
    return str(w[name])=="True"


def statistics(rows):
    def yes(part,name):
        return sum(flag(w,name)for w in part)
    noun=[w for w in rows if w["possessive"]]
    links=[w for w in rows if w["expected_address"]]
    controls=[w for w in rows if not w["expected_address"]]
    gaps=[w for w in rows if w["previous_status"]=="yok"]
    prior=[w for w in rows if w["previous_status"]=="uyum"]
    old_hit=[w for w in rows if flag(w,"old_draft_hit")]
    conflict=[w for w in rows if w["previous_status"]=="uyuşmazlık"]
    require(len(noun)==41 and len(links)==37 and len(controls)==5 and len(gaps)==16 and
            len(prior)==25 and len(conflict)==1,"42 alt küme")
    return dict(total=len(rows),possessed=len(noun),groups=dict(Counter(w["group"] for w in rows)),
        found=yes(rows,"source_found"),one_path=yes(rows,"one_path"),one_base=yes(rows,"one_base"),
        number=yes(noun,"one_number"),owner=yes(noun,"one_owner"),ambiguous=yes(noun,"owner_ambiguous"),
        active=yes(noun,"active"),bare_held=all(not flag(w,"active") for w in rows if not w["possessive"]),
        expected=len(links),possible=sum(w["coverage"]=="çekim adayı var" for w in links),
        position=yes(links,"predicted_pos"),exact=yes(links,"full_match"),unique=yes(links,"unique_match"),
        old_expected=len(old_hit),old_expected_retained=yes(old_hit,"full_match"),joint=yes(links,"joint"),
        held=yes(controls,"hold"),control_count=len(controls),coverage=dict(Counter(w["coverage"]for w in links)),
        gap_links=sum(bool(w["expected_address"]) for w in gaps),gap_position=yes(gaps,"predicted_pos"),
        gap_exact=yes(gaps,"full_match"),gap_hold=yes(gaps,"hold"),
        primary=yes(prior,"previous_primary"),
        alternative=sum(flag(w,"previous_alternative") and not flag(w,"previous_primary") for w in prior),
        lost=[w["address"]for w in prior if not flag(w,"previous_primary")],
        absent=[w["address"]for w in prior if not flag(w,"previous_primary") and not flag(w,"previous_alternative")],
        remaining=[w["address"]for w in links if not flag(w,"full_match")],
        conflict_held=flag(conflict[0],"hold"),conflict_available=flag(conflict[0],"previous_path_in_pool"))


def assess(out):
    raw=read(out/"bag_izleri.json")
    inputs=table(PREV/"inceleme_42.tsv")
    refs=index(read(HERE/"beklentiler.json")["targets"])
    require(len(raw)==109 and len(inputs)==len(refs)==42 and index(inputs).keys()==refs.keys(),"İz kapsamı")
    wanted=set(refs)|{r["expected"] for r in refs.values()}|{w["outer_address"] for w in inputs}
    ledger=source_rows(wanted-{""})
    result=[]
    paths=[]
    others=[]
    for w in inputs:
        k=w["address"]
        obs=raw[k]
        result.append(target_row(k,w,obs,refs[k],ledger))
        for z in obs["paths"]:
            paths.append(dict(address=k,raw=w["raw"],**z,match=z["key"]==w["source_key"]))
    for k,v in raw.items():
        if k not in refs:
            others.append(dict(address=k,raw=v["raw"],count=len(v["paths"]),active=v["active"],
                proposed=bool(v["link"]["offset"]),reason=v["link"]["reason"]))
    export(out/"bag_42.tsv",result)
    export(out/"ek_yollari.tsv",paths)
    export(out/"diger_67.tsv",others)
    for status,name in (("uyum","koruma_25"),("yok","acik_16"),("uyuşmazlık","uyusmazlik_1")):
        export(out/(name+".tsv"),[r for r in result if r["previous_status"]==status])
    return dict(metrics=statistics(result),other_active=sum(w["active"] for w in others),
                other_proposed=sum(w["proposed"]for w in others),paths=len(paths))


def regressions(out):
    known=table(out/"koruma_22.tsv")
    old=index(table(RUN/"koruma_22.tsv"))
    trace=read(out/"bag_izleri.json")
    keep=[w for w in known if w["combined"]==old[w["address"]]["combined"]==w["reference"]]
    gains=[w for w in known if old[w["address"]]["restored_kept"]=="True" and
           w["historical_after"]==old[w["address"]]["historical_after"]==w["reference"]]
    controls=index(table(RUN/"kontrol_146.tsv"))
    panel=index(table(RUN/"panel_515.tsv"))
    ctrl=sum(w["selected"]==controls[w["address"]]["selected"]==w["gold"]for w in table(out/"kontrol_146.tsv"))
    unchanged=preserved=0
    for w in table(out/"panel_515.tsv"):
        prior=panel[w["address"]]
        same=all(w[col]==prior[col]for col in ("proposal","cold","ids_after","cold_ids"))
        unchanged+=int(same)
        preserved+=int(same and prior["after"]==w["after"]=="True")
    return dict(known=len(keep),gains=len(gains),control=ctrl,panel=preserved,all_panel=unchanged,
                overlap=sum(trace[k]["active"] for k in old))


def check_tables(out,summary):
    rows=table(out/"bag_42.tsv")
    groups=table(out/"diger_67.tsv")
    paths=table(out/"ek_yollari.tsv")
    trace=read(out/"bag_izleri.json")
    require(len(index(rows))==len(rows)==42 and len(groups)==67 and
            set(index(groups)).isdisjoint(index(rows)) and set(index(rows))|set(index(groups))==set(trace),
            "42 + 67")
    require(statistics(rows)==summary["metrics"] and summary["paths"]==len(paths) and
            sum(flag(w,"match") for w in paths)==summary["metrics"]["found"],"Ek ve bağ paydaları")
    for status,name in (("uyum","koruma_25"),("yok","acik_16"),("uyuşmazlık","uyusmazlik_1")):
        require(table(out/(name+".tsv"))==[w for w in rows if w["previous_status"]==status],name)
    for w in rows:
        obs=trace[w["address"]]
        off=obs["link"]["offset"]
        require((obs["offsets"][off-1]["address"] if off else "")==w["predicted_address"] and
                str(obs["active"])==w["active"],w["address"]+" yargı hizası")
    require(sum(flag(w,"active")for w in groups)==summary["other_active"] and
            sum(flag(w,"proposed")for w in groups)==summary["other_proposed"],"Diğer 67")
