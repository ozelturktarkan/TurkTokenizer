"""P540 karar katmanı. Yalnız yüzey, yerel P21 adayları ve mevcut yol."""
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import parse, chain, compatible, THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p527_gelecek_sifat_fiil.bag import QUESTIONS, REPORT, WH, RELATION, TIME
from experiments.p531_gelecek_kaynak_ayrimi.bag import REPORT_NOUN

BASE="ek39"
MODES=(BASE,"dar40","ek40","genis40")
POLICIES=("yok","karşı kanıt","çatışma","zayıf bağ")
ADJ,VERB,NOM,LEX="niteleme","yüklem","adlaşma","sözlük"
PERSON={"ben":"1_SING","sen":"2_SING","o":"3_SING","biz":"1_PLUR","siz":"2_PLUR","onlar":"3_PLUR"}
QUANT={"bir","birkaç","birçok","her","herhangi","hiçbir","tek","tüm","bütün","bazı","böyle","şöyle","diğer"}
DEGREE={"en","çok","pek","fazla","daha","oldukça"}
MANNER={"şekil","biçim","tarz","derece","durum","cins","tür"}
TEMPORAL=TIME|{"zaman","süre","vakit","an"}
PARTICLES={"de","da","bile","dahi","ise"}
BOUND={"ve","veya","yahut","ama","fakat","ancak","ki","çünkü"}


def applicable40(code,paths):
    return code=="K16.2" and len(paths)==1 and paths!=["!"]


def role(v):
    if v.pos=="VERB":
        if compatible(v,"K16.2"):
            return ADJ
        if v.finite() and "TAM_FUT" in v.tags:
            return VERB
        if v.end=="NOUN" and "PART_FUT" in v.tags:
            return NOM
    return LEX


def stem(v):
    """Çatı, yeterlik ve olumsuzluk dahil gelecek ekine kadar tek bir gövde."""
    kind=role(v)
    if kind==LEX:
        return None
    mark="TAM_FUT" if kind==VERB else "PART_FUT"
    idx=v.tags.index(mark)
    suffix=v.tags[idx+1:]
    if kind==VERB:
        if len(suffix)!=1 or not suffix[0].startswith("AGR_"):
            return None
        person=suffix[0][4:]
    elif not suffix and kind==ADJ:
        person="3_SING"
    elif len(suffix)==1 and suffix[0].startswith("POSS_"):
        person=suffix[0][5:]
    else:
        # Çoğul + hâl ile çoğul iyeliği ve öteki dış ekleri birleştirme.
        return None
    return v.lemma,v.tags[:idx],person


def related(v,w):
    if stem(v) is None or stem(v)!=stem(w):
        return False
    if {role(v),role(w)}=={NOM,ADJ}:
        return v.tags==w.tags
    # Üçüncü tekil iyelikli sıfat-fiili eksiz çekimli gelecek varsayma.
    if VERB in (role(v),role(w)) and any(p.suffix("POSS_3_SING") for p in (v,w)):
        return False
    return True


def genitive(v):
    if v.end not in {"NOUN","PROPN","PRON"} or not v.suffix("CASE_GEN"):
        return ""
    if v.pos=="PRON":
        return PERSON.get(lower(v.lemma),"")
    if chain(v):
        return "3_PLUR" if "NUMBER_PL" in v.tags else "3_SING"
    return ""


def context(seq,i):
    left=list(window(seq,i,-1,4))
    right=list(window(seq,i,1,7))
    raw=[lower(w) for w,_ in right]
    w=raw[0] if raw else ""
    first=right[0][1] if right else []
    owners=[]
    objects=[]
    for j,(s,vs) in enumerate(left,1):
        people={v.key:genitive(v) for v in vs if genitive(v)}
        if people and not owners:
            owners=[dict(distance=j,key=k,person=x) for k,x in sorted(people.items())]
        if j<=2:
            objects.extend(v.key for v in vs if v.end in {"NOUN","PROPN","PRON"} and v.suffix("CASE_ACC"))
        if any(v.finite() and "TAM_IMP" not in v.tags for v in vs):
            break
    predicates=[]
    for j,(s,vs) in enumerate(right,1):
        pp=sorted(v.key for v in vs if v.finite() and "TAM_IMP" not in v.tags and v.pos=="VERB")
        if pp:
            predicates.append(dict(distance=j,keys=pp))
    # Yalnız aynı yol üzerinde yalın ad, çokluk, iyelik ve hâl kanıtı.
    heads=[]
    bridge=[]
    for j,(s,vs) in enumerate(right,1):
        word=lower(s)
        if word in PARTICLES|QUESTIONS|REPORT|RELATION|{"kadar","diye","olarak"}:
            break
        firm=any(v.finite() and "TAM_IMP" not in v.tags for v in vs)
        nouns=[v for v in vs if chain(v)]
        modifier=word in QUANT|DEGREE or any(v.end in {"DET","ADJ"} for v in vs)
        if nouns and word not in QUANT|DEGREE:
            heads.append(dict(distance=j,raw=word,keys=sorted(v.key for v in nouns),
                plural=any("NUMBER_PL" in v.tags for v in nouns),
                case=any(v.tags and v.tags[-1].startswith("CASE_") for v in nouns),
                content=sorted(v.key for v in nouns if lower(v.lemma) in REPORT_NOUN and
                         any(tag in THIRD for tag in v.tags)),
                manner=any(lower(v.lemma) in MANNER for v in nouns),
                time=any(lower(v.lemma) in TEMPORAL for v in nouns),
                finite=firm,bridge=list(bridge)))
        if firm or not modifier or j>=4:
            break
        bridge.append(word)
    head=next((h for h in heads if h["bridge"] and not h["finite"]),heads[0] if heads else None)
    span=head["distance"] if head else 0
    later=any(p["distance"]>span for p in predicates)
    # Bağlaç ve soru parçacığı kendi yerinde okunur, sınırın ötesi taranmaz.
    def beside(j):
        return lower(seq[j]["raw"]) if adjacent(seq,i,j) else ""
    nxt=beside(i+1)
    coord=bool(head and adjacent(seq,i+span,i+span+1) and lower(seq[i+span+1]["raw"]) in {"ve","veya","yahut"})
    q=sorted(v.key for v in first if v.pos=="PART" and lower(v.lemma) in QUESTIONS)
    focus=any(lower(s) in WH for s,_ in left[:3])
    return dict(words=raw,left=[lower(s) for s,_ in left],head=head,heads=heads,owners=owners,
        objects=sorted(set(objects)),predicates=predicates,later=later,coordinated=coord,
        question=q,report=w in REPORT,wh=focus,link=w in RELATION|{"gibi","üzere"},
        particle=nxt in PARTICLES,bound=nxt in BOUND,degree=w=="kadar",
        duration=bool(head and head["time"]),manner=bool(head and head["manner"]),
        indirect=focus and w in {"merak","tahmin","ifade"} and len(right)>1 and
            any(v.finite() and lower(v.lemma) in {"et","ed"} and "TAM_IMP" not in v.tags for v in right[1][1]),
        restart=bool(right and right[0][0][:1].isupper() and focus),
        verb_first=any(p["distance"]==1 for p in predicates))


def evidence(cur,f):
    """Üç okumayı birbirinden bağımsız dayanaklarla karşılaştır."""
    h=f["head"]
    owned=cur.tags[-1][5:] if cur.tags and cur.tags[-1].startswith("POSS_") else ""
    people={z["person"] for z in f["owners"]}
    match=bool(owned and people=={owned})
    mismatch=bool(owned and people and owned not in people)
    clear=bool(h and not h["finite"] and not h["content"] and not (f["degree"] or f["manner"] or f["duration"]))
    reasons={ADJ:[],NOM:[],VERB:[]}
    scores={k:0 for k in reasons}
    def add(kind,level,why):
        reasons[kind].append(why)
        scores[kind]=max(level,scores[kind])
    if clear:
        if (h["bridge"] and any(w in QUANT for w in h["bridge"]) and
                (f["later"] or len(h["bridge"])>=2 or f["objects"])):
            add(ADJ,3,"Belirleyiciyle genişleyen ad öbeği ve ek bağlam")
        if h["plural"] and f["objects"] and f["coordinated"]:
            add(ADJ,3,"Nesne ve bağlaçla sıralanan çoğul baş")
        if (h["case"] or h["plural"] or h["bridge"]) and (f["later"] or f["objects"] or match):
            add(ADJ,2,"Çekimli veya genişleyen baş ve yan cümle bağı")
        if not scores[ADJ]:
            add(ADJ,1,"Olası ad başı")
    if f["question"] or f["report"]:
        add(VERB,3,"Soru parçacığı veya söz aktarımı")
    if f["indirect"] or (f["restart"] and not f["objects"]):
        add(VERB,2,"Soru sözü ve ayrı yargı başlangıcı")
    if f["wh"] and (f["verb_first"] or f["particle"]) and not clear:
        add(VERB,2,"Soru sözü ve sonraki yüklem veya parçacık")
    if f["degree"] or f["manner"]:
        add(VERB,1,"Derece veya tarz ifadesinde çekimli rakip")
    if owned:
        if f["link"] and not mismatch:
            add(NOM,3,"Kişi ekli yan cümle ve ilgeç")
        if h and h["content"] and (match or f["later"] or f["objects"]):
            add(NOM,3 if match else 2,"İyelikli içerik adı ve yan cümle kanıtı")
        if (f["verb_first"] or f["particle"]) and not clear and (match or f["later"]):
            add(NOM,2,"Kişi eki ve bağımsız yüklem")
        if f["duration"] or (not clear and not scores[NOM]):
            add(NOM,1,"Zaman öbeği veya belirsiz adlaşma")
    return scores,reasons,match,mismatch


def inspect_future(seq,i,current,allowed):
    paths=parse(seq[i]["keys"])
    cur=next(v for v in paths if v.key==current[0])
    kind=role(cur)
    f=context(seq,i)
    scores,reasons,match,mismatch=evidence(cur,f)
    pool={k:sorted({p.key for p in paths if role(p)==k and related(cur,p)
                     and (not allowed or p.key in allowed)}) for k in scores}
    lex=sorted({p.key for p in paths if chain(p) and p.lemma!=cur.lemma})
    targets=[k for k in scores if k!=kind and pool[k] and scores[k]]
    level=max((scores[k] for k in targets),default=0)
    leading=[k for k in targets if scores[k]==level]
    target=leading[0] if len(leading)==1 else ""
    alternatives=pool.get(target,[])
    own=scores.get(kind,0)
    # Yüksek kanıtlar çakışırsa veya iki özgün yol varsa zorla seçim yapma.
    blocked=bool(not target or len(alternatives)!=1 or kind==LEX or mismatch or
                 (level<=own and own>0) or (level>=2 and own>=2))
    chosen=alternatives if not blocked else current
    modes={BASE:current}
    for name,cut in zip(MODES[1:],(3,2,1),strict=True):
        modes[name]=chosen if level>=cut else current
    facts=dict(context=f,role=kind,lexical=lex,owner_match=match,owner_mismatch=mismatch,
               scores=scores,proof=reasons,pool=pool,target=target,level=level,blocked=blocked)
    rules={}
    for k,choice in modes.items():
        selected=role(next(p for p in paths if p.key==choice[0]))
        own_score=scores.get(selected,0)
        rival=max((scores[t] for t in scores if t!=selected and pool[t]),default=0)
        strong=rival>=2 and own_score<2 and not mismatch and len(alternatives)==1
        # İşaretler her seçimin kalan rakiplerine göre yeniden hesaplanır.
        disputed=rival>=2 or (mismatch and bool(rival))
        weak=disputed or (rival>0 and not own_score) or (
            selected==LEX and any(compatible(p,"K16.2") for p in paths)) or (
            selected==ADJ and bool(lex) and own_score<2)
        tier=3 if strong else 2 if disputed else 1 if weak else 0
        trigger=("güçlü karşı kanıt" if strong else "çatışma veya kişi uyuşmazlığı" if disputed
                 else "zayıf bağ veya sözlük rakibi" if weak else "erteleme işareti yok")
        rules[k]=dict(role=selected,tier=tier,signal=trigger,own=own_score,rival=rival,
            changed=choice!=current,reason=" | ".join(reasons.get(selected,[])) or "Önceki yol korunuyor")
    return dict(**{k:modes[k] for k in MODES[1:]},facts40=facts,rule40=rules)
