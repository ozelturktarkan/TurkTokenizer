"""Ortak ad ve eylem araması. Yalnız ham sıra, P21 yolları ve kayıtlı sınırlar."""
from collections import defaultdict
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p445_niteleyici_ad.nitele import cues, properties, locate, CA, LINK

MODES=("noun","action","joint","context")
LABELS=("P445 ad araması","Yerel eylem","Birlikte","Birlikte ve önceki cümleler")
STYLE="eylemin_tarzi"


def features(u):
    attrs=properties(u)
    signal=cues(u)
    if signal and signal["ca"]:
        attrs.add("ca")
        if signal["manner"]:
            attrs.add("manner")
    for key in u["keys"]:
        _,root,chain,end=_parse(key)
        tags=set(chain)
        if end=="ADJ" and tags & {"CONV_CASINA","DERIV_SIMILAR_CA"}:
            attrs.add("quality")
        if "WITHOUT" in tags and "DERIV_MANNER_CA" in tags and end=="ADV":
            attrs.add("without")
        if end=="NOUN" and tags & {"CASE_DAT","CASE_LOC","CASE_ABL","CASE_ACC","CASE_GEN"}:
            attrs.add("case")
        if end in {"PRON","PROPN"}:
            attrs.add("referent")
        if end=="VERB" and any(t.startswith("TAM_") for t in tags) and any(t.startswith("AGR_") for t in tags):
            attrs.add("predicate")
        if end=="ADV" and any(t.startswith("CONV_") and t!="CONV_CASINA" for t in tags):
            attrs.add("converb")
        if end in {"ADJ","NOUN"} and any(t.startswith("PART_") for t in tags):
            attrs.add("participle")
            if "PART_DIK" in tags:
                attrs.add("dik")
        if end=="NOUN" and "VN_MA" in tags and any(t.startswith("CASE_") for t in tags):
            attrs.add("verbal_noun")
    return attrs


def event_kind(a):
    for k in ("converb","predicate","participle","verbal_noun"):
        if k in a:
            return k
    return None


def local_event(units,attrs,i):
    # Noktalamanın ötesine yalnız kapalı alıntıda, sıralı tarzda veya ikilemede bak.
    n=len(units)
    def marked(j,s):
        return j<n and units[j]["state"]=="mark" and units[j]["raw"]==s
    j=i+1
    cue="right"
    if marked(j,","):
        if marked(j+1,'"'):
            close=next((k for k in range(j+2,min(n,j+18)) if marked(k,'"')),None)
            if (close is not None and close+1<n and "predicate" in attrs[close+1]
                    and not any(v["state"]=="stop" for v in units[j+2:close])):
                return close+1,"quote"
            return None,"open_quote"
        if j+1<n and "manner" in attrs[j+1]:
            j+=2
            cue="series"
        elif (j+2<n and units[j+1]["state"]==units[j+2]["state"]=="word"
              and units[j+1]["keys"] and units[j+1]["raw"]==units[j+2]["raw"]):
            j+=3
            cue="repeat"
    for k in range(j,min(n,j+4)):
        if units[k]["state"]!="word" or not units[k]["keys"] or "conj" in attrs[k] or "ca" in attrs[k]:
            break
        if event_kind(attrs[k]):
            return k,cue
    if i+1>=n or units[i+1]["state"]!="word":
        for k in range(i-1,max(-1,i-4),-1):
            if units[k]["state"]!="word" or "conj" in attrs[k] or "ca" in attrs[k]:
                break
            if "predicate" in attrs[k]:
                return k,"left"
            # Özel ad olabilecek büyük harfli ara sözcüklerin üzerinden geriye bak.
            if not units[k]["raw"].istitle():
                break
    return None,"no_event"


def joint(attrs,i,loc,event):
    a=attrs[i]
    noun=loc["head"]
    near=loc["phrase"]
    if event is not None and event==i+1 and "converb" in attrs[event]:
        return "action",event,"converb",False
    if event is not None and near is not None and event>near:
        if "without" in a and ("case" in attrs[near] or "referent" in attrs[near] or
                "bare" in attrs[near] or "det" in attrs[i+1]):
            return "action",event,"argument",True
        if "manner_or_modifier" in loc["guards"]:
            return "action",event,"bare_predicate",True
    if noun is not None:
        return "noun",noun,loc["cue"],"participle_alternative" in loc["guards"]
    if event is not None:
        if event==i+1 and "dik" in attrs[event] and "quality" in a and "without" not in a:
            return None,None,"predication_possible",True
        return "action",event,"event",False
    return None,None,"abstain",False


def trial(rules,u,kind,head,reason,ambiguous=False,protect=False):
    flags=[CA]
    if kind:
        flags.append(STYLE if kind=="action" else LINK)
    t=rules.review(u["address"],u["keys"],flags,source="P446 geliştirme")
    codes=[b["code"] for b in t["branches"]]
    if not set(codes)<={"K15.2","K15.3"} or t["applied"]:
        raise ValueError("Dal sınırı")
    compatible=sorted(t["compatible"])
    kept=set(compatible or u["keys"])
    for key in u["keys"]:
        _,_,seq,end=_parse(key)
        if ambiguous and end=="ADV" and "DERIV_MANNER_CA" in seq:
            kept.add(key)
        if protect and ambiguous and end=="ADJ" and set(seq)&{"CONV_CASINA","DERIV_SIMILAR_CA"}:
            kept.add(key)
        if protect and kind=="noun" and "CASE_EQU" in seq and "ZERO_NOUN" not in seq:
            kept.add(key)
    return dict(kind=kind,head=head,linked=head if compatible else None,flags=flags,branches=codes,
                compatible=compatible,kept=sorted(kept),reason=reason,ambiguous=ambiguous,
                status=t["status"],applied=False)


def local(rules,units):
    attrs=[features(u) for u in units]
    traces=[]
    for i,a in enumerate(attrs):
        if "ca" not in a:
            continue
        u=units[i]
        loc=locate(units,attrs,i,cues(u))
        j,way=local_event(units,attrs,i)
        noun=loc["head"]
        kind,k,why,ambiguous=joint(attrs,i,loc,j)
        def addr(idx):
            return units[idx]["address"] if idx is not None else None
        result=dict(
            noun=trial(rules,u,"noun" if noun is not None else None,addr(noun),loc["cue"],
                       "participle_alternative" in loc["guards"]),
            action=trial(rules,u,"action" if j is not None else None,addr(j),way),
            joint=trial(rules,u,kind,addr(k),why,ambiguous,True))
        result["context"]=result["joint"]
        traces.append(dict(index=i,location=loc,event=addr(j),direction=way,
                           event_type=event_kind(attrs[j]) if j is not None else None,modes=result))
    return traces


def with_context(rules,units,traces,history):
    # Geçmişten yalnız yerel kararları al. Zincir oluşturarak önceki tahmini çoğaltma.
    for t in traces:
        i=t["index"]
        u=units[i]
        m=t["modes"]["joint"]
        if m["reason"]!="abstain" or "manner" not in features(u):
            continue
        if i+1<len(units) and units[i+1]["raw"] not in ("!","...","..","…",'”','"'):
            continue
        if any(event_kind(features(v)) or v["state"]=="stop" for v in units[:i]):
            continue
        # Önceki cümlede aynı eyleme bağlı en az iki farklı tarz anlatımı aranır.
        options=defaultdict(set)
        for sentence in history:
            for link in sentence:
                old=link["modes"]["joint"]
                if old["kind"]=="action" and old["linked"] and link["event_type"]=="predicate":
                    options[old["linked"]].add(link["index"])
        candidates=sorted(k for k,v in options.items() if len(v)>=2)
        t["prior_candidates"]=candidates
        if len(candidates)==1:
            t["modes"]["context"]=trial(rules,u,"action",candidates[0],"prior_series",True,True)
    return traces
