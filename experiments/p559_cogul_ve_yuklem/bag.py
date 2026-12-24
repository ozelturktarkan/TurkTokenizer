"""Karar işlevleri konum kimliği veya kaynak etiketi almaz."""
import json
import math

SING="POSS_3_SING"
PLUR="POSS_3_PLUR"
END={".","!","?","…"}
WALL=END|{",",";",":","—","(",")",'"',"“","”"}


def fold(raw):
    return raw.translate(str.maketrans("Iİ","ıi")).lower()


def choices(trace):
    return [v for v in trace["paths"] if v["poss"]] if trace["active"] else []


def ambiguous(paths):
    return (len({(v["root"],v["start"],v["formation"]) for v in paths})==1 and len(paths)==3 and
            {(v["plural"],v["poss"]) for v in paths}=={(True,SING),(True,PLUR),(False,PLUR)})


def distribution(left):
    # Sol bağlamda son sınırdan öteye geçilmez. Tamlayan için yalnız biçim ipucu.
    part=[]
    for word in reversed(left[-16:]):
        if word in WALL:
            break
        part.append(fold(word))
    part.reverse()
    for i,w in enumerate(part):
        if i<3 or not (w=="sırasıyla" or part[i:i+2] in (["ayrı","ayrı"],["tek","tek"])):
            continue
        head=part[:i]
        pair=any(head[j]=="ve" and head[j-1].isalpha() and head[j+1].endswith(("ın","in","un","ün"))
                 for j in range(1,len(head)-1))
        if pair and (w!="sırasıyla" or "ve" in part[i+1:] and
                     sum(any(ch.isdigit() for ch in v) for v in part[i+1:])>=2):
            return True
    return False


def decide(paths,left,scores):
    # Belirsizlik sayacı ile tek öneri başarımını ayrı tut.
    out=dict(number=None,owner="",context="",model="",pick="",margin=None,reason="kapsam dışı")
    if not paths:
        return out
    numbers={v["plural"] for v in paths}
    people={v["poss"] for v in paths}
    out.update(number=next(iter(numbers)) if len(numbers)==1 else None,
               owner=next(iter(people)) if len(people)==1 else "",reason="yol kesişimi")
    if not ambiguous(paths):
        return out
    rank=sorted(scores.items(),key=lambda pair:(-pair[1],pair[0]))
    if set(scores)!={v["key"] for v in paths} or not all(math.isfinite(x) for x in scores.values()):
        raise ValueError("A3 puan kapsamı")
    out["margin"]=rank[0][1]-rank[1][1]
    if out["margin"]>1e-8:
        out["model"]=rank[0][0]
    if distribution(left):
        out["context"]=next(v["key"] for v in paths if v["plural"] and v["poss"]==PLUR)
    out["pick"]=out["context"] or out["model"]
    out["reason"]="dağıtım ipucu" if out["context"] else "P543 A önerisi" if out["model"] else "eşit puan"
    if out["pick"]:
        item=next(v for v in paths if v["key"]==out["pick"])
        out.update(number=item["plural"],owner=item["poss"])
    return out


def future(keys,prior):
    # Aynı kök, aynı çatı ve aynı türetim öneki. Ek okuma çekimli kararın yerini almaz.
    bases=set()
    for k in prior:
        root,pos,chain,end=json.loads(k)
        tags=[p[0] for p in chain]
        if end=="VERB" and tags[-2:]==["TAM_FUT","AGR_3_SING"] and "VOICE_PASS" in tags[:-2]:
            bases.add((root,pos,tuple(map(tuple,chain[:-2]))))
    result=[]
    for k in keys:
        root,pos,chain,end=json.loads(k)
        if end=="ADJ" and chain[-1:]==[["PART_FUT","ADJ"]] and (root,pos,tuple(map(tuple,chain[:-1]))) in bases:
            result.append(k)
    return sorted(set(result)-set(prior))


def has_object(keys):
    for k in keys:
        tags=[p[0] for p in json.loads(k)[2]]
        if (len(tags)>=3 and tags[-1]=="CASE_ACC" and tags[-2].startswith("POSS_") and
                set(tags[:-2]) & {"PART_FUT","PART_DIK","VN_DIK","VN_MA"}):
            return True
    return False


def predicate(previous,offsets):
    n=previous["offset"]
    result=dict(offset=n,primary=list(previous["keys"]),secondary=[],surface_only=None,
                reason=previous["reason"])
    if n:
        token=offsets[n-1]
        if token["complete"] and n<len(offsets) and offsets[n]["raw"] in END:
            result["secondary"]=future(token["keys"],result["primary"])
        return result
    # Yalnız işaretli eksik son birimde, önünde belirtili yan cümle varsa yer tahmini.
    if previous["reason"]!="Son sözcükte aday yok" or len(previous["missing"])!=1:
        return result
    gap=previous["missing"][0]
    if gap<3 or gap>=len(offsets) or offsets[gap]["raw"] not in END:
        return result
    last=offsets[gap-1]
    obj=offsets[gap-2]
    s=fold(last["raw"])
    if (last["keys"] or not last["complete"] or not obj["complete"] or not has_object(obj["keys"])
            or len(s)<7 or not s.isalpha() or not s.endswith(("makta","mekte"))):
        return result
    # Bu yalnızca parçalama hipotezidir. A1 aday kümesine eklenmez.
    result.update(offset=gap,reason="Aday yok, belirtili yan cümle ve -mAktA",
                  surface_only=dict(infinitive=s[:-2],suffix=s[-2:]))
    return result
