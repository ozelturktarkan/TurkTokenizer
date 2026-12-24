"""Paired P185/P197 replay with the physical vocabulary and separate name accounting."""
from collections import Counter

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p196_participle_root.pilot import canonical, cohorts, key, paired, path_ids
from experiments.p197_rival_roots import learn, model
from stable_p21 import digest

NAME_PROBES=(("Tarkan geldi.","Tarkan"),("Hakan geldi.","Hakan"),
             ("Tarkan’ın şarkısı.","Tarkan"),("Hakan’a haber verdim.","Hakan"))


def affix_ids(codec):
    vowels={"ı".encode():"ı","i".encode():"i"}
    return {idx:vowels[codec.surfaces[idx]] for (kind,_),idx in codec.lookup.items()
            if kind=="AFFIX" and codec.surfaces[idx] in vowels}


def name_probes(parent,child):
    rows=[]
    for text,stem in NAME_PROBES:
        first=parent.analyze_sentence(text)
        second=child.analyze_sentence(text)
        word=text.split()[0]
        before=[s for s in first["spans"] if s["start"]<len(word)]
        after=[s for s in second["spans"] if s["start"]<len(word)]
        if not word.startswith(stem) or "".join(s["raw"] for s in after)!=word or len(before)!=len(after):
            raise ValueError("Özel ad kontrol hizası farklı "+text)
        if not child.scorer.name(word):
            raise ValueError("Özel ad ayrılamadı "+word)
        for a,b in zip(before,after,strict=True):
            if (a["raw"],key(a),a["admission"],a["input_ids"])!=(b["raw"],key(b),b["admission"],b["input_ids"]):
                raise ValueError("Özel ad kontrolü farklı "+text)
        rows.append(dict(text=text,word=word,ids=[i for s in after for i in s["input_ids"]],
                         routes=[s["route"] for s in after],reasons=[s["reason"] for s in after]))
    return rows


def evaluate(parent,child,out,plan,tick):
    controls,targets=cohorts()
    old_guards={(r["id"],r["unit"]):r for r in read(P185_RUN/"decisions.json")["dev"]}
    reviews={(r["id"],r["unit"]):r["cohort"] for r in read(model.p185.PARENT/"inceleme-214.json")}
    parent_counts,child_counts=Counter(),Counter()
    ctrls,focus,changes=[],[],[]
    guard_seen=set()
    risk,by_source,names=Counter(),{s:Counter() for s in model.SOURCES},Counter()
    names_by_arm={arm:Counter() for arm in ("P185","P197")}
    affixes=affix_ids(parent.codec)
    emitted_affixes={arm:Counter() for arm in ("P185","P197")}
    limit=len(parent.codec.entries)
    if child.codec is not parent.codec or limit!=345127 or set(affixes.values())!={"ı","i"}:
        raise ValueError("P185 fiziksel sözlüğü farklı")
    for n,(sid,rows,ctx) in enumerate(dev_sentences(plan),1):
        proposals,before,after=paired(ctx,parent,child)
        aligned={r["unit"]:r for r in rows if r["runtime_status"]=="EXACT_MORPH"}
        for j,(a,b) in enumerate(zip(before,after,strict=True)):
            loc=sid,j
            old,new=key(a),key(b)
            p=proposals.get(j)
            w=b["proposal"].get(model.MARK) if b["proposal"] else None
            raw=b["raw"]
            named=bool(p and child.scorer.name(raw))
            same=(old,a["admission"],a["input_ids"])==(new,b["admission"],b["input_ids"])
            if named:
                names["candidate_name_units"]+=1
                if not same or w:
                    raise ValueError("Özel ad değişti "+raw)
            for arm,span in (("P185",a),("P197",b)):
                for idx in span["input_ids"]:
                    if not 0<=idx<limit:
                        raise ValueError("P185 sözlüğü dışından ID yayımlandı")
                    if idx in affixes:
                        emitted_affixes[arm][affixes[idx]]+=1
            if loc in old_guards:
                ref=old_guards[loc]
                if not same or a["input_ids"]!=ref["P185_ids"] or a["reason"]!=ref["P185_reason"]:
                    raise ValueError("P185 kazanım veya veto kontrolü değişti")
                guard_seen.add(loc)
            row=aligned.get(j)
            gold=row["gold_key"] if row and row["source_label_resolved"] else None
            if loc in controls or loc in targets:
                ref=(controls if loc in controls else targets)[loc]
                if not (raw==ref["word"] and ref["text"]==ctx.text and old==canonical(ref["selected"])
                        and gold==canonical(ref["reference"]) and a["reason"]=="P180_BPE" and a["route"]=="BPE"):
                    raise ValueError(f"P185 arşiv kaydı uyuşmuyor {loc}")
                oldids,ids=path_ids(a,parent.codec),path_ids(b,child.codec)
                if loc in controls:
                    ctrls.append(dict(id=sid,unit=j,word=raw,reference=gold,before=old,after=new,
                                 prior_ids=oldids,path_ids=ids,prior_emitted=a["input_ids"],emitted=b["input_ids"],
                                 preserved=(same and old==gold and oldids==ids)))
                else:
                    phys=child.scorer.inventory(raw)
                    if gold not in phys:
                        raise ValueError("P196 hedefinin fiziksel referansı eksik")
                    focus.append(dict(id=sid,unit=j,word=raw,text=ctx.text,before=old,after=new,reference=gold,
                               root_correct=model.parse(new)[:2]==model.parse(gold)[:2],full_correct=new==gold,
                               physical_correct=tuple(ids)==phys[gold],accepted=b["route"]=="MORPH",reason=b["reason"],
                               emitted=b["input_ids"],path_ids=ids,gold_ids=phys[gold],proof=w))
            if not w:
                if not same:
                    raise ValueError("Kapsam dışı P185 çıktısı farklı")
                continue
            if not p["boundary"]["allowed"]:
                if a["admission"]!=b["admission"] or a["input_ids"]!=b["input_ids"]:
                    raise ValueError("Sınır koruması farklı")
                continue
            if (not p["search_complete"] or a["reason"]!="P180_BPE" or a["route"]!="BPE" or named
                    or new not in p["candidate_keys"] or (old,new)!=(w["old_key"],w["key"])
                    or model.parse(old)[:2]==model.parse(new)[:2] or w["old_ids"][0]==w["ids"][0]
                    or tuple(path_ids(b,child.codec))!=w["ids"]):
                raise ValueError("Rakip kök veya fiziksel yol sözleşmesi farklı")
            opened=b["route"]=="MORPH"
            if b["input_ids"]!=(list(w["ids"]) if opened else a["input_ids"]):
                raise ValueError("Yayımlanan ID önerilen yoldan farklı")
            m=by_source[w["source"]]
            m["proposed"]+=1
            outcome=(source_state(row,after)[0] if row else "unaligned") if opened else "bpe"
            gold_ids=child.scorer.inventory(raw).get(gold)
            physical_correct=gold_ids is not None and w["ids"]==gold_ids
            if gold:
                m["root_correct"]+=int(model.parse(new)[:2]==model.parse(gold)[:2])
                m["full_correct"]+=int(new==gold)
                m["physical_correct"]+=int(physical_correct)
                risk["lost_choice"]+=int(old==gold and new!=gold)
                risk["hidden_name_touched"]+=int(model.proper(gold))
            if opened:
                m["opened_"+outcome]+=1
                risk["opened_"+outcome]+=1
                risk["physical_mismatch"]+=int(not physical_correct)
                risk["review_open"]+=int(reviews.get(loc) in ("suspect","open_reading"))
            changes.append(dict(id=sid,unit=j,document=rows[0]["document"],word=raw,text=ctx.text,
                           reference=gold,reference_ids=gold_ids,proof=w,outcome=outcome,reason=b["reason"],
                           emitted=b["input_ids"],prior_emitted=a["input_ids"]))
        for r in rows:
            for arm,spans,c in (("P185",before,parent_counts),("P197",after,child_counts)):
                state,part=source_state(r,spans)
                c.update({state:1,"words":1,"partial_morph":int(part)})
                if r["runtime_status"]=="EXACT_MORPH" and child.scorer.name(r["raw"]):
                    names_by_arm[arm][state]+=1
        if n%250==0:
            tick(f"DEV {n} cümle")
    if (parent_counts!=Counter(read(P185_RUN/"result.json")["source"]["P185"]) or
            guard_seen!=set(old_guards) or len(old_guards)!=4 or len(ctrls)!=261 or len(focus)!=2 or
            {(r["id"],r["unit"]) for r in ctrls}!=set(controls) or {(r["id"],r["unit"]) for r in focus}!=set(targets)):
        raise ValueError("P185 veya kontrol paydası eksik")
    probes=name_probes(parent,child)
    kept=sum(r["preserved"] for r in ctrls)
    safe=(kept==261 and not any(risk[k] for k in ("lost_choice","opened_unaligned","physical_mismatch",
                                                   "review_open","hidden_name_touched")) and
          all(parent_counts[k]==child_counts[k] for k in ("wrong","unknown","split","partial_morph","words")))
    for file,value in (("controls",ctrls),("targets",focus),("changes",changes),("name_checks",probes)):
        atomic_json(out/(file+".json"),value)
    return dict(counts={"P185":parent_counts,"P197":child_counts},by_source=by_source,targets=focus,
                names=names,name_source_counts=names_by_arm,name_probes=len(probes),regular_affixes=emitted_affixes,
                vocabulary=limit,controls=kept,prior_controls=len(guard_seen),risk=risk,safe=safe,
                passed=safe and child_counts["correct"]>parent_counts["correct"] and child_counts["bpe"]<parent_counts["bpe"])


def execute(out,tick):
    plan=plan_and_verify()
    parent=model.p185.tokenizer()
    prior=read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id)!=(prior["a1"],prior["a3"],prior["gate"]):
        raise ValueError("P185 taban kimlikleri farklı")
    scorer=model.Scorer(parent)
    tick("Gerçek rakip kök önerileri için ayrı CALIB belgelerinde A2")
    cfg=learn.calibrate(parent,scorer,plan,out,tick)
    frozen=digest(out/"gate.json")
    child=model.bind(parent,scorer,out)
    tick("Donmuş kapıyla tam DEV, özel adlar ve normal ek ID’leri")
    result=evaluate(parent,child,out,plan,tick)
    if digest(out/"gate.json")!=frozen:
        raise ValueError("DEV sırasında A2 değişti")
    return dict(result,a1=child.a1_contract_id,a3=scorer.model_id,a2=child.gate.model_id,rules=cfg["rules"])
