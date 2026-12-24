import hashlib
import json
from collections import Counter
from itertools import combinations,groupby
import bootstrap
from context_p21 import source_view,signature
from r5.lexicon import lower
from .hazirla import HERE,PREV,RUN,OBS,BASE,LEDGER,SPLITS,ROLES,require,read,table,stream,export
from .dosya import save
from .girdi import NAMES,BIT,SURFACE,CONSENSUS,PAIR,SURF,TARGET,PAIR_MASK
from .egitim import Natural,aux_data,fingerprint

STATUS={"B":("doğrudan","words[index]","Aday yorumuyla birlikte karşılaştır"),
        "A":("koşullu","keys + arama tamlığı","Eksik aramayı ayıran girdi gerekir"),
        "C":("komşu gerekli","tam komşu adayları, aralık ve sınır","İki yönlü ön geçiş gerekir"),
        "Y":("bağ gerekli","öbek veya sözdizimsel ilişki","Bağ çözülmeden kullanma"),
        "S":("anlam gerekli","gönderge veya anlamsal rol","Bağımsız anlam kanıtı gerekir")}
GAPS={"empty","root_gap","pos_gap","path_gap"}
KNOWN={"multiple","unique"}


def role_of(record):
    if record["group"]==-1:
        return "excluded"
    return record["role"]


def split_check(rows):
    require(len({s["id"] for s in rows})==len(rows),"Tekil cümle")
    return {a+"+"+b:{field:sorted({s[field] for s in rows if role_of(s)==a} &
                                 {s[field] for s in rows if role_of(s)==b})
            for field in ("document","signature","old","folded")} for a,b in combinations(sorted(ROLES[:-1]),2)}


def aligns(s,ctx,raw,plan):
    pieces=[lower(ctx.text[u.start:u.end]) for u in ctx.units if u.kind!="LAYOUT"]
    doc=s["document"]
    group=-1 if (s["signature"] in plan["excluded_cross_inner_context_signatures"] or
                 s["old"] in plan["previous_cross_inner_source_signatures"]) else int(plan["documents"][doc]!=0)
    require(s["signature"]==signature(ctx) and s["old"]==fingerprint(raw) and
            s["folded"]==fingerprint(pieces) and s["role"]==plan["roles"].get(doc,"ranker_fit") and
            s["group"]==group and role_of(s) in ROLES and
            s["signature"] not in plan["excluded_external_context_signatures"],s["id"]+" bölüm")


def compare(obs,old):
    if isinstance(old,str):
        require(obs==old,"P501 kapsamı")
        return ()
    raw,pre,post,visible=old
    direct,common,n,varied,stamp=obs
    require(raw==pre==post and visible==raw&SURF and direct&SURF==direct and common&TARGET==common and
            n>0 and varied in (0,1) and len(stamp)==64,"İşaret şeması")
    return [(k,bool(raw&BIT[k]),bool((direct|common)&BIT[k])) for k in NAMES]


def panels():
    result={}
    for file,name,n in [(PREV/"koruma_6982.tsv","koruma",6982),(PREV/"kayip_36.tsv","eski kayıp",36),
                        (RUN/"tek_uyusmazliklar.tsv","uyuşmazlık",650),(RUN/"celiski_100.tsv","çelişki",100),
                        (RUN/"niteleme_100.tsv","niteleme",100),(RUN/"kaynak_kuskusu_152.tsv","kaynak şüphesi",152)]:
        ids={v["address"] for v in table(file)}
        require(len(ids)==n,name)
        result[name]=ids
    prior={v["address"]:v for v in table(PREV/"secici_908.tsv")}
    require(Counter(v["change"] for v in prior.values())=={"gain":17,"lost":83,"both_hit":797,"both_miss":11},
            "Eski seçici karşılaştırması")
    for change in ("gain","lost","both_hit","both_miss"):
        result[change]={a for a,v in prior.items() if v["change"]==change}
    return result,prior


def summarize(out,checks,tick):
    split=read(SPLITS)
    rows=split["sentences"]
    shared=split_check(rows)
    require(shared==split["shared"] and len(shared)==6,"P436 rol karşılaştırması")
    plan=read(BASE/"document-plan.json")
    require(not plan["sealed_read"],"Kapalı veri")
    authored,aux=aux_data()
    hits=sorted(authored&{s["folded"] for s in rows if s["group"]==1})
    require(hits==split["authored_hits"],"P17 içerik kontrolü")
    old=read(OBS/"girdiler.json")
    inputs=read(out/"girdiler.json")
    require(old["counts"]==inputs["counts"] and old["flags"]==inputs["flags"]==list(NAMES),"P501 paydaları")
    signal={r["feature"]:r for r in table(RUN/"isaret_denetimi_98.tsv")}
    require({k for k,v in signal.items() if v["train"]}==set(NAMES),"12 tanım")
    roles={k:Counter() for k in ROLES}
    docs={k:set() for k in roles}
    flags={(k,l):Counter() for k in NAMES for l in ROLES}
    controls,prior=panels()
    addresses={}
    for group,items in controls.items():
        for addr in items:
            addresses.setdefault(addr,[]).append(group)
    groups={(g,l):Counter() for g in controls for l in ROLES}
    paired=[]
    separated=[]
    ledger=groupby(stream(LEDGER),lambda r:r["address"].rsplit("/",1)[0])
    tick("P21 aday sırası, etiket dizisi ve kayıtlı özellik matrisi")
    matrix=Natural()
    sources=zip(rows,ledger,stream(OBS/"izler.jsonl"),stream(out/"izler.jsonl.gz"),strict=True)
    for number,(s,(sid,refs),obs,trace) in enumerate(sources,1):
        batch=list(refs)
        require(trace[:3]==[sid,s["document"],s["signature"]]==[obs["sid"],obs["document"],obs["signature"]]
                and s["id"]==sid,sid+" P501 ve P436")
        role=role_of(s)
        c=roles[role]
        c["sentences"]+=1
        docs[role].add(s["document"])
        raw=[v["raw"] for v in batch]
        ctx,bounds,_=source_view([dict(raw=w) for w in raw])
        aligns(s,ctx,raw,plan)
        sizes=matrix.sentence(s,batch,ctx,bounds,trace[3])
        for i,(ref,old_pos,val) in enumerate(zip(batch,obs["positions"],trace[3],strict=True)):
            a=f"{sid}/{i}"
            require(ref["address"]==a and all(ref[k]==s[k] for k in ("document","signature","role","group")),a)
            c["tokens"]+=1
            found=compare(val,old_pos)
            eligible=bool(found)
            status=ref["status"]
            if eligible:
                c["eligible"]+=1
                c["present" if status in KNOWN else "gap" if status in GAPS else "outside"]+=1
                require(ref["complete"] and ref["candidates"]==val[2],a+" aday sayısı")
            elif val=="kontrol":
                c["held"]+=1
            size=sizes.get(i,0)
            require(bool(size)==ref["metadata"],a+" örnek kapsamı")
            c["examples"]+=bool(size)
            c["rows"]+=size
            c["projected"]+=int(bool(size) and ref["origin"]=="PROJECTED_WORD")
            aligned=bool(size and eligible)
            c["aligned"]+=aligned
            c["aligned_rows"]+=size if aligned else 0
            if size and (not eligible or role=="excluded"):
                separated.append(dict(address=a,role=role,origin=ref["origin"],reason=val if not eligible else "rol dışı",
                                      candidates=size))
            for k,before,visible in found:
                f=flags[k,role]
                f["reference"]+=before
                if k not in PAIR:
                    f["observed"]+=visible
                    f["diff"]+=int(before!=visible)
                if visible:
                    f["multi"]+=int(val[2]>1)
                    f["examples"]+=aligned
                    f["varied"]+=int(aligned and val[3])
                    f["rows"]+=size if aligned else 0
            for g in addresses.pop(a,()):
                t=groups[g,role]
                t["positions"]+=1
                t["aligned"]+=aligned
                t["eligible"]+=eligible
                if eligible:
                    t["surface"]+=int(bool(val[0]))
                    t["conditional"]+=int(bool(val[1]))
            if a in prior:
                v=prior[a]
                require(eligible and ref["gold_key"]==v["gold"] and ref["proposal_key"]==v["prior"] and
                        (v["change"] in ("gain","both_hit"))==(v["gold"]==v["ek41"]) and
                        (v["change"] in ("lost","both_hit"))==(v["gold"]==v["prior"]),a+" P541 karşılaştırması")
                paired.append(dict(address=a,role=role,change=v["change"],branch=v["branch"],metadata=int(aligned),
                                   surface=val[0],conditional=val[1],candidates=val[2],varied=val[3]))
        if number%3000==0 or number==len(rows):
            tick(f"P21 · {number} cümle · {matrix.n} örnek · {matrix.rows} satır")
    require(not addresses and len(paired)==908,"P541 kontrol adresleri")
    natural=matrix.finish()
    del matrix
    return finish(out,checks,inputs,shared,hits,aux,natural,signal,flags,groups,roles,docs,paired,separated)

def finish(out,checks,inputs,shared,hits,aux,natural,signal,flags,groups,roles,docs,paired,separated):
    cross=[dict(pair=name,**{k:len(v) for k,v in values.items()}) for name,values in shared.items()]
    role_fields="sentences tokens eligible present gap outside held examples rows projected aligned aligned_rows".split()
    scope=[dict(role=role,documents=len(docs[role]),**{k:roles[role][k] for k in role_fields}) for role in ROLES]
    ledger=Counter()
    for c in roles.values():
        ledger.update(c)
    require(ledger["examples"]==natural["examples"] and ledger["rows"]==natural["rows"] and
            (ledger["eligible"],ledger["present"],ledger["gap"],ledger["outside"])==
            (295907,287389,8050,468) and ledger["held"]==55,"Kapsam toplamları")
    require(len(separated)==natural["examples"]-sum(roles[k]["aligned"] for k in ROLES[:-1]),
            "Ayrılan eğitim örnekleri")
    controls=[dict(panel=g,role=role,**{k:f[k] for k in ("positions","eligible","aligned","surface","conditional")})
              for (g,role),f in groups.items()]
    per_role=[dict(feature=k,role=role,reference=v["reference"],
                   **{f:v[f] if k not in PAIR else "" for f in ("observed","diff","multi","examples","rows","varied")})
              for (k,role),v in flags.items()]
    summary=[]
    for name,z in signal.items():
        level=z["level"]
        result,need,action=STATUS[level]
        measured=name in NAMES
        observable=name in SURFACE+CONSENSUS
        total=Counter()
        if measured:
            for role in ROLES:
                total.update(flags[name,role])
            require(total["reference"]==int(z["train"]),name+" P501")
        fit=flags.get((name,"ranker_fit"),Counter())
        summary.append(dict(feature=name,label=z["label"],level=level,route=z["route"],
            transfer=result,needs=need,reference=total["reference"] if measured else "",
            visible=total["observed"] if observable else "",difference=total["diff"] if observable else "",
            multiple=total["multi"] if observable else "",fit_examples=fit["examples"] if observable else "",
            fit_varied=fit["varied"] if observable else "",fit_rows=fit["rows"] if observable else "",
            next=action,guard=z["guard"],branches=z["branches"],references=z["references"]))
    direct_diff=sum(z["difference"] for z in summary if z["level"]=="B")
    conditional_diff=sum(z["difference"] for z in summary if z["level"]=="A")
    blockers=[]
    if direct_diff: blockers.append("A3 yüzey farkı")
    if hits or any(any(row[k] for k in row if k!="pair") for row in cross):
        blockers.append("Rol veya yardımcı içerik örtüşmesi")
    if natural["row_differences"] or natural["order_differences"]:
        blockers.append("Doğal örnek özellik veya sıra farkı")
    if aux["label_differences"]: blockers.append("Yardımcı hedef dizisi farkı")
    if any(z["role"]=="ranker_fit" for z in paired):
        blockers.append("Eski iç seçici grubunda A3 öğrenme örneği")
    candidates=[z["feature"] for z in summary if z["level"]=="B" and not z["difference"] and z["fit_varied"]]
    matrix=dict(natural=natural,auxiliary=aux,authored_hits=hits)
    contract=dict(scorer="a23.runtime.Scorer.score",inputs=["words","index","keys"],
        excluded_inputs=["gold_key","good","selector","address","role","group","document","ek41",
          "search_complete","neighbor_keys","candidate_scores","accepted","label_origin","search_boundary"],
        supervised_target_only=["good","gold_key"],feature_candidates=candidates if not blockers else [],
        conditional=list(CONSENSUS),deferred_pairs=list(PAIR),split_roles={
        "ranker_fit":"A3 iç öğrenme havuzu","fit":"A2 için ayrılmış","threshold":"eşik için ayrılmış",
        "assessment":"önceden görülmüş iç değerlendirme","excluded":"kesişen içerik, kullanma"},
        blocked=blockers,training_authorized=False,applied=False)
    inv=dict(sentences=ledger["sentences"],tokens=ledger["tokens"],eligible=ledger["eligible"],
        held=ledger["held"],signals=len(summary),branches=len(table(RUN/"dal_denetimi_62.tsv")),
        examples=natural["examples"],rows=natural["rows"],exact=natural["origins"]["EXACT_WORD"],
        projected=natural["origins"]["PROJECTED_WORD"],authored=aux["examples"],overlap_pairs=len(cross),
        excluded_sentences=roles["excluded"]["sentences"],prior_selection=len(paired),
        prior_loss=sum(v["change"]=="lost" for v in paired),prior_gain=sum(v["change"]=="gain" for v in paired),
        protection=sum(z["positions"] for z in controls if z["panel"]=="koruma"))
    require(inv==read(HERE/"hedefler.json")["expected"],"Denetim kapsamı")
    for name,batch in (("aktarim_98",summary),("roller",scope),("isaret_rol",per_role),("ortusme",cross),
                       ("kontrol_gruplari",controls),("risk_908",paired),("ayrik_ornekler",separated)):
        export(out/(name+".tsv"),batch)
    save(out/"matris.json",matrix)
    save(out/"sozlesme.json",contract)
    save(out/"kontroller.json",dict(checks=checks,shared=shared,counts=inputs["counts"],blocks=blockers))
    return dict(phase="P542",source_run=RUN.name,checks=checks,totals=inv,roles=scope,training_data=matrix,
        inventory=summary,coverage=ledger,contract=contract,panels=controls,overlap=cross,
        direct_diff=direct_diff,conditional_diff=conditional_diff,agent_draft=True,
        applied=False,model_scored=False,training_applied=False,calibration_applied=False,
        labels_changed=False,gate_changed=False,bpe_applied=False,production_changed=False,
        sealed_test_used=False,independent_evaluation=False)
