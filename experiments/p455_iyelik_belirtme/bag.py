"""K04.1 ve K04.3. Hedef sözcük, kaynak etiketi ve adres listesi kullanılmaz."""
from experiments.p453_arac_adi.bag import lower,unpack
from .hazirla import require

FLAGS={"K04.1":["yerel_gecisli_eylem","hedef_belirtili_nesne"],
       "K04.3":["hedef_tamlanan","hedef_belirtili_nesne"]}
MODES=("komsu","obek","ortak","tercih")
TRANSITIVE=frozenset(("aç","kapat","görüntüle","kullan","seç","değiştir","kaydet","oku",
                      "gör","sil","taşı","yaz","göster","ara","incele","yükle","düzenle"))
POSSESSES=frozenset(("POSS_1_SING","POSS_1_PLUR","POSS_2_SING","POSS_2_PLUR","POSS_3_SING","POSS_3_PLUR"))
THIRD={"POSS_3_SING","POSS_3_PLUR"}


def choices(u):
    if u["word"] and u["complete"]:
        for k in sorted(set(u["keys"])):
            yield (k,*unpack(k))


def nominal(k,case):
    """Bütün olayları tek anahtarda denetle. Yalnız yalın ad tabanının dış çekimi."""
    _,kind,tags,end=unpack(k)
    if kind not in ("NOUN","PROPN") or end not in ("NOUN","PROPN") or tags[-1:]!=(case,):
        return False
    mid=tags[:-1]
    if mid[:1]==("NUMBER_PL",):
        mid=mid[1:]
    return not mid or (len(mid)==1 and mid[0] in POSSESSES)


def owner(k):
    return next((tag for tag in unpack(k)[2] if tag in POSSESSES),None)


def link(u,keys):
    return dict(position=u["address"],raw=u["raw"],keys=sorted(set(keys))) if keys else None


def action(u):
    keys=[]
    for k,root,kind,tags,end in choices(u):
        if kind!="VERB" or lower(root) not in TRANSITIVE or "VOICE_PASS" in tags:
            continue
        finite=end=="VERB" and any(t.startswith("TAM_") for t in tags)
        converb=end=="ADV" and tags[-1:] in (("CONV_KEN",),("CONV_ARAK",))
        infinitive=end=="NOUN" and tags[-1:]==("INF_MAK",)
        if (finite or converb or infinitive) and all(t.startswith(("TAM_","AGR_","COP_","CONV_"))
                    or t in ("ABILITY","POLARITY_NEG","INF_MAK") for t in tags):
            keys.append(k)
    return link(u,keys)


def left_evidence(u):
    gen=[]
    bare=[]
    adj=[]
    for k,_,kind,tags,end in choices(u):
        if nominal(k,"CASE_GEN"):
            gen.append(k)
        if kind in ("NOUN","PROPN") and not tags and end==kind:
            bare.append(k)
        if end=="ADJ":
            adj.append(k)
    return dict(gen=link(u,gen),bare=link(u,bare),adj=link(u,adj))


def following(units,i,blocked):
    for u in units[i+1:i+13]:
        if (not u["word"] or u["group"]!=units[i]["group"] or not u["complete"]
                or not u["keys"] or u["address"] in blocked):
            break
        yield u


def head_after(right):
    for u in right[:4]:
        keys=[k for k,_,kind,tags,end in choices(u)
              if kind in ("NOUN","PROPN") and end in ("NOUN","PROPN") and
              (any(nominal(k,c) for c in ("CASE_DAT","CASE_ACC","CASE_LOC","CASE_ABL"))
               or tags in (("POSS_3_SING",),("NUMBER_PL","POSS_3_SING")))
              and owner(k) in THIRD]
        if keys:
            return link(u,keys)
        if not any(end in ("ADJ","DET") for *_,end in choices(u)):
            break
    return None


def coordinated(right):
    """İki hem öbeği. İlk parça zarf, ikincisi ayrılma hâlli ad öbeği."""
    if not right or lower(right[0]["raw"])!="hem":
        return None,[]
    marks=[j for j,u in enumerate(right[:7]) if lower(u["raw"])=="hem"]
    if len(marks)!=2 or marks[1]<2:
        return None,[]
    second=marks[1]
    start=second+1
    if start<len(right) and lower(right[start]["raw"]) in {"de","da"}:
        start+=1
    for j in (0,second,*range(second+1,start)):
        if not any(end=="CONJ" for *_,end in choices(right[j])):
            return None,[]
    for j in range(1,second):
        u=right[j]
        if not any(end in (("ADV",) if j==second-1 else ("ADJ","ADV","DET","NUM"))
                   for *_,end in choices(u)):
            return None,[]
        if action(u) or any(nominal(k,"CASE_ACC") for k in u["keys"]):
            return None,[]
    for j in range(start,min(start+4,len(right)-1)):
        u=right[j]
        if action(u) or any(nominal(k,"CASE_ACC") for k in u["keys"]):
            return None,[]
        if any(nominal(k,"CASE_ABL") for k in u["keys"]):
            governor=action(right[j+1])
            if governor:
                return governor,[v["address"] for v in right[:j+1]]
            return None,[]
        if not any(end in ("ADJ","DET","NUM") or (kind=="NOUN" and not tags)
                   for _,_,kind,tags,end in choices(u)):
            return None,[]
    return None,[]


def branch(rules,pos,keys,code):
    if not keys:
        return []
    res=rules.review(pos,keys,FLAGS[code],source="P455 TRAIN geliştirme")
    require(not res["applied"] and [r["code"] for r in res["branches"]]==[code],code)
    return sorted(res["branches"][0]["compatible"])


def preference(keys):
    # Açık çoğul ve P3sg yalnız ayrı gösterim karşılaştırması. Belirsizliği silmez.
    if len(keys)<=1:
        return keys
    explicit=[k for k in keys if unpack(k)[2]==("NUMBER_PL","POSS_3_SING","CASE_ACC")]
    if len(explicit)==1 and len({unpack(k)[:2] for k in keys})==1 and all(owner(k) in THIRD for k in keys):
        return explicit
    return keys


def evaluate(rules,units,i):
    u=units[i]
    pos=u["address"]
    keys=u["keys"]
    t=dict(position=pos,raw=u["raw"],kept=keys,reason="kapsam_disi",applied=False,
           left=None,action=None,bridge=[],head=None,genitive=[],branches={b:[] for b in FLAGS},
           modes={m:[] for m in MODES},relation=None)
    if pos in rules.controls or not u["word"] or not u["complete"] or not keys:
        return t
    acc=[k for k in keys if nominal(k,"CASE_ACC")]
    gen=[k for k in keys if nominal(k,"CASE_GEN")]
    if not acc and not gen:
        return t
    right=list(following(units,i,rules.controls))
    left=units[i-1] if i else None
    if left and left["group"]==u["group"] and left["address"] not in rules.controls:
        t["left"]=left_evidence(left)
    if gen:
        t["genitive"]=sorted(gen)
        t["head"]=head_after(right)
        if not acc or t["head"]:
            t["reason"]="ilgi_bagi" if t["head"] else "ilgi_adayi"
            return t
    adjacent=action(right[0]) if right else None
    governor,bridge=(adjacent,[]) if adjacent else coordinated(right)
    if not governor:
        t["head"]=head_after(right)
        t["reason"]="ad_obegi" if t["head"] else "eylem_yok"
        return t
    t["action"]=governor
    t["bridge"]=bridge
    first=branch(rules,pos,keys,"K04.1")
    t["branches"]["K04.1"]=first
    t["modes"]["komsu"]=first if adjacent else []
    t["modes"]["obek"]=first
    plain=sorted(k for k in acc if not owner(k) and k in first)
    owned=sorted(k for k in acc if owner(k) and k in first)
    evidence=t["left"] or {}
    kind=None
    if evidence.get("gen") and owned:
        kind="gen"
    elif evidence.get("bare") and owned and (not evidence["adj"] or not plain):
        kind="bare"
    if kind:
        t["relation"]=kind
        second=branch(rules,pos,keys,"K04.3")
        t["branches"]["K04.3"]=second
        # Aynı yolda iyelikten sonra belirtme. Tamlayanın kişi ve sayı olasılıkları.
        poss=set(THIRD)
        if kind=="gen":
            possessors=evidence["gen"]["keys"]
            if all("NUMBER_PL" not in unpack(k)[2] for k in possessors):
                poss={"POSS_3_SING"}
        selected=sorted(k for k in owned if k in second and owner(k) in poss)
        t["reason"]="iyelik_belirtme" if selected else "kisi_belirsiz"
    elif plain and (not owned or (evidence.get("adj") and not evidence.get("bare"))):
        t["relation"]="adj" if evidence.get("adj") else None
        selected=plain
        t["reason"]="yalin_belirtme"
    else:
        selected=[]
        t["reason"]="tamlayan_belirsiz"
    t["modes"]["ortak"]=selected
    t["modes"]["tercih"]=preference(selected)
    return t
