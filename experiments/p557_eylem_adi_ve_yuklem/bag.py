"""Yalnız komşu birimler ve donmuş P21 adayları. Etiket ve adres almaz."""
from experiments.p556_kosul_kisi_ve_obek.bag import Word,path,key,lower,marker_keys
from experiments.p552_takdirde_bag_ve_tur.bag import inflected,nominal

WINDOW=64
FORMS={"halinde","hâlinde","durumunda"}
END={".","?","!","…",";",":"}
QUOTES={'"':'"','“':'”','«':'»'}
POSSESSORS={"POSS_"+p+"_"+n for p in ("1","2","3")for n in ("SING","PLUR")}


def chain(p):
    # Tek bir kanonik yolun içinden fiilleşme, çatı, eylem adı, sayı ve iyelik oku.
    if p.end!="NOUN" or p.tags.count("VN_MA")!=1:
        return None
    j=p.tags.index("VN_MA")
    if p.chain[j]!=("VN_MA","NOUN"):
        return None
    state=p.pos
    for tag,end in p.chain[:j]:
        if state=="NOUN" and tag in ("BECOME","MAKE") and end=="VERB":
            state="VERB"
        elif state=="ADJ" and tag in ("A_BECOME","A_MAKE") and end=="VERB":
            state="VERB"
        elif not (state=="VERB" and end in ("VERB","-") and
                  (tag.startswith("VOICE_") or tag in ("ABILITY","POLARITY_NEG"))):
            return None
    if state!="VERB":
        return None
    tail=p.chain[j+1:]
    plural=tail[:1]==(("NUMBER_PL","-"),)
    if plural:
        tail=tail[1:]
    poss=""
    if tail:
        if len(tail)!=1 or tail[0][0] not in POSSESSORS or tail[0][1]!="-":
            return None
        poss=tail[0][0]
    return dict(key=key(p),root=p.root,start=p.pos,formation=" + ".join(p.tags[:j]) or "yalın",
                plural=plural,poss=poss)


def paths(w):
    items={}
    if w.complete:
        for p in w.paths:
            a=chain(p)
            if a:
                items[a["key"]]=a
    return [items[k]for k in sorted(items)]


def finite(w):
    # Ek fiil ve kişi aynı yolda. Emir ve istek rakipleri yeni yüklem üretmez.
    if not w.complete:
        return []
    options=set(inflected(w))
    for p in w.paths:
        if (p.end=="VERB" and "COP_GENERAL" in p.tags and any(t.startswith("AGR_")for t in p.tags)
            and (p.pos in ("NOUN","ADJ","PROPN","PRON") or
                 ("INF_MAK","NOUN") in p.chain and "CASE_LOC" in p.tags)):
            options.add(key(p))
    return sorted(k for k in options if not set(path(k).tags)&{"TAM_IMP","TAM_OPT"})


def is_heading(left,target,right):
    if len(right)<3 or not all(w.raw[:1].isupper()for w in [target,*right[:3]]):
        return False
    # Numaralı, büyük harfle başlayan başlık ile onu izleyen cümle bitişebilir.
    return (any(w.raw.isdecimal()for w in left[:16]) and
            sum(w.raw[:1].isupper()for w in left[:12])>=4)


def supported_end(w,previous,options):
    if not options:
        return False
    if not nominal(w):
        return True
    # Adla karışabilen son biçime dar destek.
    return any(("TAM_FUT" in path(k).tags and "VOICE_PASS" in path(k).tags) or
               (path(k).root=="ol" and "TAM_AOR" in path(k).tags and previous and
                any(not n.tags for n in nominal(previous))) for k in options)


def joined(w,nxt,options,local):
    if not nxt or nxt.form not in ("ve","ama","fakat","ancak") or not nxt.complete:
        return []
    if not any(p.end=="CONJ" for p in nxt.paths):
        return []
    if nxt.form=="ve" and not local:
        return []
    return [k for k in options if path(k).pos=="VERB" and
            set(path(k).tags)&{"TAM_PROG1","TAM_PROG2","TAM_EVID","TAM_PAST"}]


def follow(left,target,right,old):
    result=dict(offset=0,keys=[],reason="",events=[],missing=[],alternatives=[],bridges=0)
    def stop(note):
        result["reason"]=note
        return result
    def accept(off,opts,note):
        result.update(offset=off,keys=opts)
        return stop(note)
    if is_heading(left,target,right):
        return stop("Numaralı başlık sınırı")
    if len(right)<2:
        return stop("İşaretin sağında sözcük yok")
    # Önceki yargıdan daha erken biten bir eşgüdüm varsa ilk yargıyı ayrıca tut.
    old=old or {}
    prior=old.get("outer",0)
    local=old.get("local",0)
    i=1
    comma=0
    while i<min(WINDOW,len(right)):
        w=right[i]
        if w.raw in END or w.raw in ("—","–","-","(",")","»","”"):
            return stop("Öbek veya cümle sınırı")
        if w.raw in QUOTES:
            finish=next((n for n in range(i+1,min(i+8,len(right),WINDOW))
                         if right[n].raw==QUOTES[w.raw]),None)
            if (finish is None or finish==i+1 or any(t.raw in END or not t.complete or finite(t)
                    for t in right[i+1:finish])):
                return stop("Açık alıntı veya ayrı yargı")
            result["events"].append(dict(offset=i+1,raw=w.raw,kind="kapalı alıntı",end=finish+1))
            i=finish+1
            continue
        if w.raw==",":
            if i>1:
                comma+=1
                if comma>3:
                    return stop("Virgül sınırı")
                result["bridges"]=comma
            i+=1
            continue
        if not w.complete:
            return stop("Eksik aday araması")
        if w.form in FORMS|{"takdirde"} and i>1 and paths(right[i-1]):
            return stop("Sonraki koşul sınırı")
        options=finite(w)
        nxt=right[i+1] if i+1<len(right) else None
        edge=nxt is not None and nxt.raw in END
        if not w.paths and any(c.isalpha()for c in w.raw):
            result["missing"].append(i+1)
        if options:
            result["events"].append(dict(offset=i+1,raw=w.raw,kind="çekim",keys=options))
        coord=joined(w,nxt,options,0<local<i+1)
        if coord:
            if prior>i+1:
                result["alternatives"].append(prior)
            return accept(i+1,coord,"Bağlaç öncesindeki ilk yargı")
        if i+1==prior and old.get("outer_keys"):
            return accept(prior,sorted(set(options)|set(old["outer_keys"])),"Önceki yargı ve aynı konumdaki yollar")
        if edge:
            if supported_end(w,right[i-1],options):
                return accept(i+1,options,"Cümle sınırında çekim veya ek fiil")
            if not w.paths:
                return stop("Son sözcükte aday yok")
            return stop("Son sözcükte yeterli yargı kanıtı yok")
        i+=1
    return stop("Pencere veya kaynak öbeği sonu")


def analyze(left,target,right,old):
    choices=paths(target)
    with_poss=[p for p in choices if p["poss"]]
    owners=sorted({p["poss"]for p in with_poss})
    plural=sorted({p["plural"] for p in with_poss})
    bases=sorted({(p["root"],p["start"],p["formation"])for p in with_poss})
    marker=marker_keys(right[0]) if right and lower(right[0].raw) in FORMS else []
    active=bool(marker and with_poss)
    if active:
        link=follow(left,target,right,old)
    else:
        reason=("İşaret kapsam dışında" if not marker else "İyelik yok" if choices else "Eylem adı yolu yok")
        link=dict(offset=0,keys=[],reason=reason,events=[],missing=[],alternatives=[],bridges=0)
    agr=sorted({t for k in link["keys"] for t in path(k).tags if t.startswith("AGR_")})
    # Yüklemin kişisi koşulun öznesini belirlemez. Farklı öznelere izin ver.
    agreement="belirsiz"
    if len(owners)==len(agr)==1:
        agreement="aynı" if owners[0].replace("POSS_","AGR_")==agr[0] else "farklı"
    return dict(paths=choices,marker=marker,active=active,owners=owners,numbers=plural,
        base_count=len(bases),link=link,agreement=agreement,predicate_person=agr)
