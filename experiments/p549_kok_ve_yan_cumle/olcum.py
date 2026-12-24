"""Yalnız kapatılmış öneriler için referans karşılaştırması ve rapor denetimi."""
from collections import Counter
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p548_dik_iki_yon.olcum import panel_eval,transition
from experiments.p548_dik_iki_yon.bag import identity
from .hazirla import HERE,PREV,RUN,LEDGER,OUTPUTS,GROUPS,FLAGS,read,stream,table,require,digest
from .bag import path
from .tarama import verify_trace


def metrics(seq):
    d=dict(n=len(seq),roles=dict(Counter(v["role"]for v in seq)),modes=dict(Counter(v["mode"]for v in seq)))
    for col in ("first","previous","broad","selected"):
        d[col]=sum(v[col]==v["gold"]for v in seq)
    for col,label in (("first","base"),("previous","prior")):
        c=Counter(transition(v[col],v["selected"],v["gold"])for v in seq)
        d[label]={k:c[k]for k in ("gain","loss","miss","kept","other")}
        require(d["selected"]-d[col]==c["gain"]-c["loss"],"Net değişim")
    return d


def row(k,v,gold,group):
    e=v["evidence"]
    root=v["root"]
    require(all(v[c]in v["keys"] for c in ("first","previous","broad","selected")),k+" aday havuzu")
    require(v["first"]==v["selected"] or any(v["first"]in pair and v["selected"]in pair
            for pair in v["pool"]),k+" dar karar çift sınırı")
    return dict(address=k,group=group,origin=v["origin"],document=v["doc"],raw=v["raw"],context=v["context"],
        role=e["role"],head=e["head"],distance=e["distance"],basis=e["why"],support=e["support"],
        strong=e["strong"],mode=v["mode"],genitive_options=json.dumps(root["options"],ensure_ascii=False),
        root_choice=root["choice"],root_basis=root["basis"],root_link=root["link"],root_echo=root["echo"],
        root_determiner=root["determiner"],gold=gold,source_type=path(gold).end,first=v["first"],
        previous=v["previous"],broad=v["broad"],selected=v["selected"],
        from_baseline=transition(v["first"],v["selected"],gold),
        from_p548=transition(v["previous"],v["selected"],gold),
        broad_hit=v["broad"]==gold,source_changed=False)


def compare_peers(out,ref,train,ledger):
    rows=[]
    for w in ref:
        a=w["address"]
        for b in json.loads(w["related"]):
            v,t=train[a],train[b]
            refa,refb=ledger[a]["gold_key"],ledger[b]["gold_key"]
            require(v["raw"]==t["raw"]==ledger[b]["raw"] and identity(refa) is not None and
                    identity(refa)==identity(refb) and path(refa).end!=path(refb).end,b+" karşıt iz")
            l,r=v["evidence"],t["evidence"]
            relation=("belirsiz" if not (l["support"]and r["support"]) else
                      "aynı yön" if l["support"]==r["support"] else "farklı yön")
            rows.append(dict(address=a,peer=b,raw=v["raw"],context=v["context"],peer_context=t["context"],
                      role=l["role"],peer_role=r["role"],support=l["support"],peer_support=r["support"],
                      target_head=l["head"],peer_head=r["head"],target_key=refa,peer_key=refb,
                      peer_key_present=refb in t["keys"],peer_complete=t["complete"],comparison=relation,
                      same_document=v["doc"]==t["doc"],source_changed=False))
    require(len(rows)==len({(v["address"],v["peer"])for v in rows})==25 and
            len({v["peer"]for v in rows})==20,"25 karşıt bağlantı")
    export(out/"karsit_25.tsv",rows)
    return dict(links=25,peers=20,targets=len({v["address"]for v in rows}),
                directions=dict(Counter(v["comparison"]for v in rows)),same_doc=sum(v["same_document"]for v in rows))


def evaluate(out,train):
    ref=table(PREV/"oncelikli_27.tsv")
    target={v["address"]for v in ref}
    peers={a for v in ref for a in json.loads(v["related"])}
    index={w["address"]:w for w in table(RUN/"iki_yon.tsv") if w["role"]=="assessment"and int(w["pairs"])}
    require(len(index)==146 and len(index.keys()&target)==13 and len(train)==180 and
            set(train)==target|peers|index.keys(),"180 konum")
    ledger={v["address"]:v for v in stream(LEDGER)if v["address"]in target|peers}
    require(len(ledger)==47,"Kaynak yolları")
    rows=[]
    for w in ref:
        k=w["address"]
        v=train[k]
        require(v["raw"]==w["raw"]==ledger[k]["raw"] and v["doc"]==w["document"]==ledger[k]["document"]
                and ledger[k]["gold_key"]==w["source"],k+" kaynak bağlantısı")
        if w["P543_A"]:
            require(v["origin"]=="inner" and w["P543_A"]==v["first"] and w["P548_inner"]==v["previous"]
                    and index[k]["gold"]==w["source"],k+" P543 A")
        else:
            require(v["origin"]=="prior" and v["first"]==w["source"] and
                    (v["previous"]!=v["first"])==(w["P548_repeated"]=="True"),k+" P185")
        r=row(k,v,w["source"],w["group"])
        r.update(old_loss=w["P547_loss"],root_hypothesis=w["root_alternative"],
                 root_present=bool(w["root_alternative"]and w["root_alternative"]in v["keys"]),
                 hypothesis_found=bool(w["root_alternative"]and w["root_alternative"]==v["root"]["choice"]),
                 previous_agent_note=w["draft"])
        rows.append(r)
    require(Counter(w["group"]for w in rows)==GROUPS and len(target)==27 and
            all(w["source_type"]=="NOUN"for w in rows),"Dört grup")
    export(out/"hedef_27.tsv",rows)
    peer_result=compare_peers(out,ref,train,ledger)
    checks=[]
    for k,w in index.items():
        v=train[k]
        require(v["origin"]=="inner" and v["first"]==w["A"] and v["previous"]==w["proposal"] and
                v["raw"]==w["raw"] and v["doc"]==w["document"],k+" P548 iç karşılaştırması")
        checks.append(row(k,v,w["gold"],"hedef" if k in target else "diğer"))
    export(out/"kontrol_146.tsv",checks)
    primary=metrics(checks)
    require(primary["first"]==138 and primary["previous"]==132,"146 başlangıç")
    controls={"all":primary,"outside":metrics([r for r in checks if r["group"]=="diğer"])}
    for pos in ("NOUN","ADJ"):
        controls[pos]=metrics([w for w in checks if w["source_type"]==pos])
    require(controls["NOUN"]["n"]==46 and controls["ADJ"]["n"]==100,"Karşıt tür denetimi")
    return dict(groups={g:metrics([r for r in rows if r["group"]==g]) for g in GROUPS},
        roots=dict(present=sum(r["root_present"]for r in rows),found=sum(r["hypothesis_found"]for r in rows)),
        controls=controls,peers=peer_result,main=metrics(rows))


def summarize(out,tag,tick):
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    results=evaluate(out,data["train"])
    tick("Anahtar ve fiziksel kimlikler · P548 ve P185 başlangıçları")
    # P548'de 515 P547 kararının tümü aynen korundu. Aynı kontrol sözleşmesini kullan.
    panel=panel_eval(out,data["panel"])
    previous={w["address"]:w for w in table(RUN/"panel_515.tsv")}
    seq=table(out/"panel_515.tsv")
    diff=[]
    for w in seq:
        k=w["address"]
        v=previous[k]
        require(v["proposal"]==w["P547"] and json.loads(v["ids_after"])==json.loads(w["ids_before"])
                and w["before"]==v["after"],k+" panel çapası")
        if v["cold_preserved"]!=w["cold_preserved"]:
            diff.append(dict(address=k,raw=w["raw"],prior=v["cold_preserved"]=="True",
                current=w["cold_preserved"]=="True",context=w["context"],reason=w["why"]))
    require(sum(v["cold_preserved"]=="True"for v in previous.values())==488,"P548 yeniden bulma")
    return dict(phase="P549",components=read(HERE/"plan.json")["components"],source_run=RUN.name,
               panel=panel,cold_changes=diff,preserves_489=panel["all"]["exact"]==489,
               review="agent_draft",**results,**FLAGS)


def audit(out,tag):
    proof=read(out/"receipt.json")
    res=read(out/"sonuclar.json")
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==res["phase"]=="P549" and proof["source_run"]==RUN.name==res["source_run"]
        and proof["preparation"]==tag and proof["components"]==res["components"]==read(HERE/"plan.json")["components"]
        and all(proof[k]==res[k]==v for k,v in FLAGS.items()) and len(tests)==len(set(tests))==
        proof["checks"]==read(HERE/"preparation.json")["checks"] and
        proof["outputs"]=={name:digest(out/name)for name in OUTPUTS},"P549 makbuzu")
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    main=table(out/"hedef_27.tsv")
    primary=table(out/"kontrol_146.tsv")
    links=table(out/"karsit_25.tsv")
    panel=table(out/"panel_515.tsv")
    require(len(main)==len({w["address"]for w in main})==27 and
            Counter(w["group"]for w in main)==GROUPS and metrics(main)==res["main"],"Ana sayılar")
    require(len(primary)==len({w["address"]for w in primary})==146 and metrics(primary)==res["controls"]["all"]
            and sum(w["group"]=="hedef"for w in primary)==13,"İç kontrol")
    require(len(links)==25 and len({w["peer"]for w in links})==20 and
            len({w["address"]for w in links})==10,"Karşıt konumlar")
    for w in main+primary:
        rec=data["train"][w["address"]]
        require(all(w[x]==rec[x]for x in ("first","previous","broad","selected")) and
                w["source_changed"]=="False",w["address"]+" seçim")
    require(len(panel)==len({w["address"]for w in panel})==515 and sum(w["before"]=="True"for w in panel)==489,
            "515 ve 489")
    for w in panel:
        rec=data["panel"][w["address"]]
        require(rec["selected"]==w["proposal"] and rec["ids"]==json.loads(w["ids_after"]) and
            rec["cold"]==w["cold"] and rec["cold_ids"]==json.loads(w["cold_ids"]),w["address"]+" fiziksel")
    exact=sum(w["before"]=="True" and w["P547"]==w["proposal"] and
              json.loads(w["ids_before"])==json.loads(w["ids_after"])for w in panel)
    cold=sum(w["before"]=="True" and w["P547"]==w["cold"] and
             json.loads(w["ids_before"])==json.loads(w["cold_ids"])for w in panel)
    require(exact==res["panel"]["all"]["exact"] and cold==res["panel"]["all"]["cold_exact"] and
            (exact==489)==res["preserves_489"],"Tam koruma")
