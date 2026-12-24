"""K05 izleri. Girdiler yalnız aday yolları ve kayıtlı bağlantılardır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import matches,parse_key

CODES=("K05.1","K05.2","K05.3")
MODES=("once","ilgi","zorla","temkinli")
PL,GEN="NUMBER_PL","CASE_GEN"
SG3,PL3,SG2="POSS_3_SING","POSS_3_PLUR","POSS_2_SING"


def fits(k,code,specs):
    return matches(parse_key(k),specs[code])


def rival(a,b):
    # Aynı tabanda yalnız en dış ilgi ve ikinci tekil iyelik yer değiştirir.
    x,t,y,z=json.loads(a)
    u,v,w,j=json.loads(b)
    return ((x,t,z)==(u,v,j) and len(y)>=2 and len(y)==len(w) and y[:-1]==w[:-1]
            and y[-2][0]==PL and y[-1][0]==GEN and w[-1][0]==SG2)


def family(k,specs):
    root,start,events,end=json.loads(k)
    tags=[e[0] for e in events]
    hits=[n for n,t in enumerate(tags) if t.startswith("POSS_")]
    if len(hits)!=1:
        return None
    i=hits[0]
    codes=[code for code in CODES if fits(k,code,specs)]
    if len(codes)!=1 or tags[i] not in (SG3,PL3):
        return None
    code=codes[0]
    # Yalnız bitişik sayı ve iyelik olaylarını çıkar. Öteki olayları aynen tut.
    first=i if code=="K05.3" else i-1
    if first<0 or (first<i and tags[first]!=PL):
        return None
    sig=json.dumps([root,start,events[:first],events[i+1:],end],ensure_ascii=False,separators=(",",":"))
    return sig,code


def families(keys,specs):
    groups={}
    for k in sorted(set(keys)):
        parsed=family(k,specs)
        if parsed:
            sig,code=parsed
            groups.setdefault(sig,{}).setdefault(code,[]).append(k)
    return groups


def holder_plural(k):
    tags=parse_key(k)[1]
    return [t for t in tags if t.startswith("POSS_")]==[PL3]


def inspect(pairs,left,right,specs):
    indices=list(range(len(pairs)))
    plural=[i for i,(a,b) in enumerate(pairs) if fits(a,"K05.4",specs)]
    if not plural:
        return None
    owners={pairs[i][0] for i in plural}
    heads={pairs[i][1] for i in plural}
    second=sorted(k for k in left if fits(k,"K05.5",specs))
    exact=[k for k in second if any(rival(a,k) for a in owners)]
    other=sorted(k for k in left if GEN in parse_key(k)[1] and not fits(k,"K05.4",specs))
    forced=[i for i in plural if holder_plural(pairs[i][1])]
    cautious=[] if second or other else plural
    groups=[]
    for sig,paths in families(right,specs).items():
        active={code:[k for k in ks if k in heads] for code,ks in paths.items()}
        if any(active.values()):
            groups.append(dict(signature=sig,available=paths,linked={c:ks for c,ks in active.items() if ks}))
    return dict(modes=dict(once=indices,ilgi=plural,zorla=forced,temkinli=cautious),
                second=second,exact=exact,other=other,groups=groups,
                branches={code:[i for i in plural if fits(pairs[i][1],code,specs)] for code in CODES})


def number(keys,chosen,holder,specs):
    # P457'nin kapalı üçlüsünü aynı taban ve dış hâlde karşılaştır.
    groups=families(chosen,specs)
    complete=(len(groups)==1 and len(chosen)==3 and set(chosen)<=set(keys)
              and set(next(iter(groups.values())))==set(CODES))
    single=bool(holder and holder["keys"] and all(parse_key(k)==("NOUN",(GEN,),"NOUN") for k in holder["keys"]))
    result=sorted(k for k in chosen if not single or fits(k,"K05.1",specs)) if complete else []
    return dict(complete=complete,conditional=single,paths=result,ambiguous_owner=bool(holder and holder["alternative"]))
