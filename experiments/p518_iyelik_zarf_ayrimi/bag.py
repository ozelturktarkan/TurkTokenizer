"""Kişi ile eksiz zarf yarışını etiket ve sözcük listesi kullanmadan incele."""
from experiments.p510_kok_siniri_cekim.bag import unpack
from experiments.p512_tamlayan_zarf_bagi.bag import GEN,SECOND,THIRD,CASES

BOUNDARY={".","!","?",";",":","…","..."}
MODES=("local","joint","wide")


def bare_adverbs(keys):
    return sorted({k for k in keys if unpack(k)[1:]==("ADV",(),"ADV")})


def pair_shape(pairs,keys):
    """Tek bir özgün çiftin yalnız kişi olayı değişebilir."""
    cases=set()
    members=set()
    for a,b in pairs:
        r,t,e,n=unpack(a)
        u,v,f,m=unpack(b)
        if not (a in keys and b in keys and r==u and t==v and m==n=="NOUN" and
                len(e)==len(f)>=2 and e[:-2]==f[:-2] and e[-2][0]==SECOND and f[-2][0]==THIRD
                and e[-2][1]==f[-2][1] and e[-1]==f[-1] and e[-1][0] in CASES and
                not any(mark.startswith("POSS_") for mark,_ in e[:-2])):
            raise ValueError("Özgün kişi çifti")
        cases.add(e[-1][0])
        members.update((a,b))
    if not members:
        raise ValueError("Kişi çifti yok")
    # Üçüncü, iyeliksiz bir ad yolu varken iki okuma arasına sıkıştırma.
    rivals=[]
    for k in sorted(set(keys)-members):
        _,_,events,end=unpack(k)
        if end=="NOUN" and not any(mark.startswith("POSS_") for mark,_ in events):
            rivals.append(k)
    return sorted(cases),rivals


def owner(keys):
    gens=[]
    for k in keys:
        _,_,seq,end=unpack(k)
        if end in {"NOUN","PROPN","PRON"} and seq and seq[-1][0]==GEN:
            gens.append(k)
    pron=any(unpack(k)[-1]=="PRON" for k in gens)
    event=bool(keys) and len(gens)==len(keys) and all(
        unpack(k)[-1]=="NOUN" and any(mark.startswith("VN_") or mark in {"PART_DIK","PART_FUT"}
                                      for mark,_ in unpack(k)[2][:-1]) for k in gens)
    return dict(genitive=sorted(gens),pronoun=pron,event=event)


def finite(k):
    _,_,events,end=unpack(k)
    if end!="VERB":
        return False
    # İçteki zaman olayı dıştaki fiilimsiye yüklem özelliği kazandırmaz.
    for mark,_ in reversed(events):
        if mark.startswith(("VN_","CONV_","PART_")) or mark=="INF_MAK":
            return False
        if mark.startswith(("TAM_","COP_")):
            return mark!="TAM_IMP"
    return False


def following(words,i,lex):
    """Sağda ilk çekimli yüklem adayı, en çok 20 sözcük ve bir virgül."""
    comma=words[i+1:i+2]==[","]
    commas=0
    content=False
    for j in range(i+1,min(len(words),i+21)):
        w=words[j]
        if w in BOUNDARY:
            break
        if w==",":
            commas+=1
            if commas>1:
                break
            continue
        if not any(c.isalnum() for c in w):
            continue
        content=True
        hits=sorted(k for k in lex.get(w,()) if finite(k))
        if hits:
            return dict(comma=comma,content=True,offset=j-i,verb=w,verb_keys=hits)
    return dict(comma=comma,content=content,offset=0,verb="",verb_keys=[])


def facts(words,i,lex,pairs):
    keys=lex[words[i]]
    adv=bare_adverbs(keys)
    if len(adv)!=1:
        raise ValueError("Tek eksiz zarf adayı bekleniyor")
    cases,rivals=pair_shape(pairs,keys)
    left=words[i-1] if i else ""
    return dict(adv=adv[0],cases=cases,rivals=rivals,left=left,initial=i==0,
                **owner(lex.get(left,()) if i else ()),**following(words,i,lex))


def witnesses(row,pool):
    """Aynı biçimin başka belge ve farklı cümlelerdeki iki kullanımını bul."""
    start=[]
    comma=[]
    for x in pool:
        if (not x["usable"] or x["form"]!=row["form"] or not x["offset"]
                or x["document"]==row["document"] or x["signature"]==row["signature"]):
            continue
        if x["initial"]:
            start.append(x)
        if x["comma"]:
            comma.append(x)
    for x in start:
        for y in comma:
            if x["document"]!=y["document"] and x["signature"]!=y["signature"]:
                return x["address"],y["address"]
    return (start[0]["address"] if start else ""),""


def decide(f,previous,opening,detached):
    """İç içe üç koşulu aynı adreste sakla. Yeni iyelik kişisi üretme."""
    if previous not in ("",SECOND,THIRD) or (detached and not opening):
        raise ValueError("Kişi veya tanık sırası")
    allow=not (f["pronoun"] or previous==SECOND or f["rivals"] or len(f["cases"])!=1)
    pred=bool(f["offset"])
    after=f["content"]
    abl=f["cases"]==["CASE_ABL"] and f["event"] and after
    equ=f["cases"]==["CASE_EQU"] and pred
    local=allow and (abl or equ)
    wide=allow and (local or bool(opening and after and (pred or f["comma"])))
    joint=local or (wide and bool(detached))
    if not allow:
        why="kişi veya zamir" if f["pronoun"] or previous==SECOND else "başka ad yolu veya hâl"
    elif abl:
        why="eylem adı ve ayrılma"
    elif equ:
        why="eşitlik ve yüklem"
    elif joint:
        why="iki farklı belge ve sağ bağlam"
    elif wide:
        why="yalnız cümle başı tanığı"
    elif not after:
        why="sağ bağlam kapalı"
    else:
        why="yetersiz bağlam"
    return dict(local=local,joint=joint,wide=wide,reason=why,opening=opening,detached=detached,
                person="" if joint else previous,proposal=f["adv"] if joint else "")
