"""K01.1 soldaki sıfata, K03.3 sağdaki iyelikli başa uygulanır."""
from experiments.p458_belirtisiz_tamlama.bag import lower, unpack, choices, good, sentence_id
from .hazirla import require

ADJ="K01.1"
NOUN="K03.3"
FLAGS={ADJ:("ad_basi_var","nitelik_ada_bagli"), NOUN:("tur_bildiren_yalin_ad","birlesik_adi_bitiren_bas")}
MODES=("sifat","ad","yerel","ortak","genis")


def direct(keys):
    return sorted(k for k in keys if unpack(k)[1:]==("ADJ",(),"ADJ"))


def options(rules,pos,keys,code):
    result=rules.review(pos,keys,FLAGS[code],source="P459 koşullu tür karşılaştırması")
    require(not result["applied"] and [b["code"] for b in result["branches"]]==[code],code)
    return set(result["branches"][0]["compatible"])


def has_degree(u):
    return lower(u["raw"]) in {"en","daha","pek"} and any(end=="ADV" for *_,end in choices(u))


def links(t):
    return bool(t["modes"]["sinir"] and t["left"] and t["left"]["noun"] and t["left"]["adj"])


def local(units,i,blocked):
    v=units[i]
    def at(j):
        if 0<=j<len(units):
            w=units[j]
            if w["group"]==v["group"] and good(w,blocked):
                return w
        return None
    left=at(i-1)
    before=at(i-2) if left else None
    degree=before["address"] if before and has_degree(before) else None
    number=bool(before and any(end=="NUM" for *_,end in choices(before)))
    return degree,number


def context(records,prior,blocked):
    """Bağlam dizininde kontrol adresleri ve etiketler kullanılmaz."""
    texts={}
    uses=[]
    heads=[]
    coords={}
    for row in records:
        units=row["units"]
        content=sentence_id(units)
        for i,u in enumerate(units):
            k=u["address"]
            texts[k]=content
            if not good(u,blocked):
                continue
            if i+1<len(units):
                v=units[i+1]
                if (v["group"]==u["group"] and good(v,blocked) and lower(v["raw"])=="olarak"
                        and any(lower(root)=="ol" and tags==("CONV_ARAK",) and end=="ADV"
                                for _,root,_,tags,end in choices(v))):
                    for key in direct(u["keys"]):
                        uses.append((lower(unpack(key)[0]),k))
            t=prior[k]
            if not (i and links(t) and good(units[i-1],blocked)):
                continue
            degree,number=local(units,i,blocked)
            if direct(t["left"]["adj"]) and not number:
                heads.append((t["pair"],k,bool(degree)))
            # İki komşu öbekte aynı sol kök, ayrı baş ve aynı dış hâl.
            if i<4:
                continue
            a,b,conj,c,d=units[i-4:i+1]
            if not all(w["group"]==u["group"] and good(w,blocked) for w in (a,b,conj,c)):
                continue
            if lower(conj["raw"]) not in {"ve","veya","yahut"} or not any(end=="CONJ" for *_,end in choices(conj)):
                continue
            other=prior[b["address"]]
            if not (links(other) and other["pair"][0]==t["pair"][0] and other["pair"][1]!=t["pair"][1]
                    and other["cases"]==t["cases"] and direct(other["left"]["adj"]) and direct(t["left"]["adj"])):
                continue
            if not {unpack(s)[2] for s in other["head"]}.intersection(unpack(s)[2] for s in t["head"]):
                continue
            coords[k]=b["address"]
            coords[b["address"]]=k
    return texts,uses,heads,coords


def evidence(units,i,prior,index,blocked):
    t=prior[units[i]["address"]]
    k=t["position"]
    a,b=t["pair"]
    texts,uses,heads,coords=index
    degree,num=local(units,i,blocked)
    adj=t["left"]["adj"]
    lexical=direct(adj)
    measure=num and any("FOR" in unpack(x)[2] for x in adj)
    idiom="CASE_DAT" in t["cases"] and any(unpack(x)[3]=="ADV" for x in t["left"]["other"])
    derived=all(unpack(x)[1] in ("NOUN","PROPN") and unpack(x)[2]==("FOR",) for x in adj)
    def outside(seq):
        seen=set()
        out=[]
        for pos in seq:
            text=texts[pos]
            if text!=texts[k] and text not in seen and pos not in blocked:
                seen.add(text)
                out.append(pos)
        return sorted(out)
    return dict(lexical=lexical,derived=derived,degree=degree,measure=measure,idiom=idiom,parallel=coords.get(k),
                cases=outside(r["position"] for r in t["refs"] if r["case"] not in t["cases"]),
                manner=outside(pos for root,pos in uses if root==a),
                varied=outside(pos for (x,y),pos,_ in heads if x==a and y!=b),
                graded=outside(pos for (x,y),pos,g in heads if x!=a and y==b and g))


def select(e,mode):
    if mode=="sifat":
        return ADJ,"sifat_varsayimi"
    if mode=="ad":
        return NOUN,"ad_varsayimi"
    if e["measure"]:
        return None,"olcu_rakibi"
    if e["idiom"]:
        return None,"kalip_rakibi"
    if e["degree"]:
        return (ADJ,"derece") if e["lexical"] else (None,"derece_ve_turetim")
    if mode=="yerel":
        return None,"yerel_kanit_yok"
    if e["derived"] and not e["lexical"] and e["cases"]:
        return NOUN,"yalin_ad_ve_farkli_hal"
    if e["lexical"] and e["parallel"] and e["manner"]:
        return ADJ,"esgudum_ve_zarf"
    if mode=="genis" and e["lexical"]:
        if e["manner"] and e["varied"]:
            return ADJ,"farkli_bas_ve_zarf"
        if e["graded"]:
            return ADJ,"ayni_bas_derece"
    return None,"tur_acik"


def decide(rules,units,i,prior,index,blocked):
    u=units[i]
    k=u["address"]
    t=prior[k]
    out=dict(position=k,raw=u["raw"],kept=u["keys"],applied=False,scope=t["scope"],outer=t["outer"],
             previous=t["modes"]["ortak"],active=False,left=None,branches={},evidence=None,
             modes={},sensitivity={},common=t["modes"]["ortak"])
    if not links(t) or not i or not good(u,blocked) or not good(units[i-1],blocked):
        return out
    v=units[i-1]
    if v["group"]!=u["group"] or v["address"]!=t["left"]["position"]:
        return out
    require(not out["previous"],"P458 rakip konumu")
    adj=sorted(options(rules,v["address"],v["keys"],ADJ)&set(t["left"]["adj"]))
    head=sorted(options(rules,k,u["keys"],NOUN)&set(t["modes"]["sinir"]))
    require(adj and head and head==t["modes"]["sinir"],"Dal adayları")
    branches={ADJ:dict(left=adj,head=head),NOUN:dict(left=t["left"]["noun"],head=head)}
    e=evidence(units,i,prior,index,blocked)
    out.update(active=True,left=v["address"],branches=branches,evidence=e)
    for mode in MODES:
        code,reason=select(e,mode)
        lhs=branches[code]["left"] if code else []
        if mode not in ("ad","sifat") and code==ADJ:
            lhs=e["lexical"]
        out["modes"][mode]=dict(branch=code,reason=reason,left=lhs,head=head if code else [])
    out["common"]=out["modes"]["ortak"]["head"]
    # Tek bir haricî cümle çıkarılınca dal değişiyor mu? Aday veya model üretilmez.
    fields=("cases","manner","varied","graded")
    texts=index[0]
    for mode in ("ortak","genis"):
        losses=[]
        for pos in sorted({p for field in fields for p in e[field]}):
            reduced=dict(e)
            for f in fields:
                reduced[f]=[p for p in e[f] if texts[p]!=texts[pos]]
            if select(reduced,mode)[0]!=out["modes"][mode]["branch"]:
                losses.append(pos)
        out["sensitivity"][mode]=losses
    return out
