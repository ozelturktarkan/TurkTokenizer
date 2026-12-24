"""P453'ün donmuş aday ve bağlam izleri üzerinde etiket kullanmadan karşılaştır."""
from experiments.p453_arac_adi.bag import lower,unpack,TECH_NOUN,PERSON,BOUNDARY

MODES=("p453","sinir","eylem","virgul","tekrar","basvuru")
PRIMARY="tekrar"
SUBJECTS=frozenset(("ben","sen","biz","siz","onlar","o","biri","birisi","başkası"))
PEOPLE=PERSON|{"kullanıcı","yazar","çalışan","yönetici","uzman","okur"}
ACTIONS={"başla":("VOICE_CAUS",),"çalış":("VOICE_CAUS",)}
STATES={"etkin","pasif"}


def analyses(u):
    if u["complete"]:
        for key in u["keys"]:
            root,pos,tags,end=unpack(key)
            yield key,lower(root),pos,tags,end


def plain_nouns(u,possessed=False):
    suffix=("POSS_3_SING",) if possessed else ()
    return {root for _,root,pos,tags,end in analyses(u)
            if pos=="NOUN" and tags==suffix and end=="NOUN"}


def agent_roots(t):
    return {unpack(k)[0] for k in t["modes"]["ad"] if unpack(k)[1]=="VERB"}


def has_person(u):
    return any(root in PEOPLE and pos in {"NOUN","PROPN"} for _,root,pos,_,_ in analyses(u))


def anchors(units,old,text):
    """Yalnız eski geçişte zaten teknik dayanağı bulunan tam adları kaydet."""
    for i,u in enumerate(units):
        t=old.get(u["address"])
        if i==0 or not t or not t["modes"]["baglam"] or not t["span"]:
            continue
        if not any(c["kind"]=="teknik" for c in t["cues"]):
            continue
        a,b=t["span"]
        yield dict(pos=t["position"],sentence=lower(text),name=lower(text[a:b]),
                   roots=agent_roots(t),inside=plain_nouns(units[i-1],True),
                   words=sum(a<=v["start"]<=u["start"] for v in units))


def independent(bank,text,roots):
    return [r for r in bank if r["sentence"]!=lower(text) and roots.intersection(r["roots"])]


def witnesses(records):
    # Aynı metindeki tekrarları ve aynı cümlenin kopyalarını tek tanık say.
    seen={}
    for r in records:
        seen.setdefault(r["sentence"],r["pos"])
    return list(seen.values())


def exact(records,name):
    return witnesses(r for r in records if r["name"]==lower(name))


def boundary(units,t,text,records):
    span=t["span"]
    a,b=span
    if len(t["starts"])<2 or exact(records,text[a:b]):
        return span,None
    first=next(u for u in units if u["start"]==a)
    # Yalın sıfat ve yalnız büyük harfe bağlı özel ad rekabeti.
    adj=[k for k,_,pos,tags,end in analyses(first) if pos==end=="ADJ" and not tags]
    if not adj or any(end=="NOUN" for _,_,_,_,end in analyses(first)):
        return span,None
    second=t["starts"][1]
    docs=exact(records,text[second:b])
    if len(docs)<2:
        return span,None
    return [second,b],dict(address=first["address"],key=adj[0],witnesses=docs)


def predicate(units,i,t,start):
    """Fiilin kökünü çatı ve kişi dizisiyle birlikte oku."""
    if i+1>=len(units):
        return None
    u=units[i+1]
    if u["group"]!=units[i]["group"] or not u["word"]:
        return None
    outer={tuple(v["outer"]) for v in t["parts"] if v["key"] in t["modes"]["ad"]}
    members=[v for v in units[:i] if v["start"]>=start]
    nested=len(members)>=2 and any(plain_nouns(v,True) for v in members)
    for key,root,pos,tags,end in analyses(u):
        rule=None
        if (outer=={("CASE_ACC",)} and pos=="VERB" and root in ACTIONS and end=="VERB"
                and tags in (ACTIONS[root]+("TAM_IMP","AGR_2_PLUR"),ACTIONS[root]+("TAM_IMP","AGR_2_SING"))):
            rule="ettirgen_emir"
        elif (outer=={()} and pos=="ADJ" and root in STATES and
              tags[:3]==("A_BECOME","VOICE_CAUS","VOICE_PASS") and
              (tags[3:]==("PART_DIK","POSS_3_SING","CASE_LOC") or
               tags[3:]==("TAM_EVID","COP_COND","AGR_3_SING"))):
            rule="edilgen_durum"
        elif (outer=={()} and nested and pos=="VERB" and root in {"aç","kapat"} and
              tags==("VOICE_PASS","TAM_AOR","AGR_3_SING") and end=="VERB"):
            rule="ic_iyelik_edilgen"
        if rule:
            return dict(rule=rule,address=u["address"],raw=u["raw"],key=key)
    return None


def comma(units,i):
    """Yalnız başın hemen ardından gelen tek virgülün sağındaki kısa devam."""
    if i+1>=len(units) or units[i+1]["raw"]!=",":
        return None
    for u in units[i+2:i+5]:
        raw=u["raw"]
        if (u["group"]!=units[i]["group"] or not u["word"] or not u["complete"]
                or not u["keys"] or raw[:1].isupper() or lower(raw) in BOUNDARY|SUBJECTS
                or has_person(u)):
            return None
        for key,root,pos,tags,end in analyses(u):
            if pos=="NOUN" and root in TECH_NOUN and end=="NOUN":
                return dict(address=u["address"],raw=raw,key=key)
        if all(end=="VERB" for _,_,_,_,end in analyses(u)):
            return None
    return None


def reference(units,i,records):
    # Kısalmış bir adla yardım göndergesi, ancak ayrı bir zayıf öneri.
    if i<1 or i+1>=len(units) or lower(units[i+1]["raw"])!="hakkında":
        return None
    tail=[]
    for u in units[i+1:i+9]:
        if u["group"]!=units[i]["group"] or (not u["word"] and lower(u["raw"]) not in {"bkz","bkz."}):
            break
        tail.append(lower(u["raw"]))
    if "bilgi" not in tail or not any(x in {"bkz","bkz.","bakınız"} for x in tail[tail.index("bilgi")+1:]):
        return None
    roots=plain_nouns(units[i-1])
    linked=witnesses(r for r in records if r["words"]>=3 and roots.intersection(r["inside"]))
    if len(linked)>=2:
        return dict(words=tail,witnesses=linked)
    return None


def evaluate(text,units,i,t,bank):
    m=t["modes"]
    base=m["baglam"]
    options=m["ad"]
    result=dict(position=t["position"],kept=t["kept"],previous=t["span"],span=t["span"],
                modes={mode:base for mode in MODES},step=None,proof={},applied=False)
    if not options or not t["span"] or t["reason"]=="kisi_rakibi":
        return result
    nearby=independent(bank,text,agent_roots(t))
    span,proof=boundary(units,t,text,nearby)
    result["span"]=span
    if proof:
        result["proof"]["sinir"]=proof
    if base:
        return result
    after=units[i+1:i+3]
    if any(has_person(u) for u in after if u["word"]):
        return result
    evidence=predicate(units,i,t,span[0])
    repeats=exact(nearby,text[slice(*span)])
    comma_after=bool(after and after[0]["raw"]==",")
    if evidence:
        step="eylem"
    elif comma_after:
        evidence=comma(units,i)
        if not evidence or not repeats:
            return result
        step="virgul"
        evidence["witnesses"]=repeats
    elif len(repeats)>=2:
        step="tekrar"
        evidence=dict(witnesses=repeats)
    else:
        evidence=reference(units,i,nearby)
        if not evidence:
            return result
        step="basvuru"
    result["step"]=step
    result["proof"][step]=evidence
    for mode in MODES[MODES.index(step):]:
        result["modes"][mode]=options
    return result
