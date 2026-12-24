"""Donmuş P21 anahtarlarını değiştirmeden çoklu yol desteğini karşılaştır."""
import json
from functools import lru_cache

DERIVATION = {"MAKE":("la","le"),"A_MAKE":("la","le"),
              "BECOME":("laş","leş"),"A_BECOME":("laş","leş"),
              "ACQUIRE":("lan","len"),"A_ACQUIRE":("lan","len")}


@lru_cache(maxsize=8192)
def parse(k):
    root,kind,steps,end = json.loads(k)
    return root,kind,tuple((t,e) for t,e in steps),end


def tags(k):
    return tuple(t for t,_ in parse(k)[2])


def alternate(key, keys):
    root,kind,path,end = parse(key)
    if not path:
        return
    tag,output = path[0]
    others = {parse(k) for k in keys if k!=key}
    # Yalnız türetmeden sonraki bütün olaylar ve sonuç türü aynıysa karşılaştır.
    if kind in ("NOUN","ADJ") and tag in DERIVATION and output=="VERB":
        if any((root+suffix,"VERB",path[1:],end) in others for suffix in DERIVATION[tag]):
            return "aynı ek dizisini taşıyan fiil gövdesi"
    if kind=="ADJ" and (tag,output)==("ZERO_NOUN","NOUN") and (root,"NOUN",path[1:],end) in others:
        return "aynı kökte doğrudan ad"
    if kind=="VERB" and end=="NOUN":
        for j in range(len(path)-2):
            if (path[j] in (("PART_FUT","ADJ"),("PART_DIK","ADJ")) and path[j+1]==("ZERO_NOUN","NOUN")
                    and path[j+2][0].startswith("POSS_")):
                direct = path[:j]+((path[j][0],"NOUN"),)+path[j+2:]
                if (root,kind,direct,end) in others:
                    return "iyelik öncesi doğrudan adlaşma"


def filtered(keys,keep):
    chosen = [k for k in keys if keep(k)]
    return chosen if 0<len(chosen)<len(keys) else keys


def nearby(seq,i,j):
    if not 0<=j<len(seq) or seq[i]["group"] is None:
        return []
    v = seq[j]
    if seq[i]["group"]!=v["group"] or not v["word"] or not v["complete"]:
        return []
    return v["keys"]


def person(left):
    readings = [parse(k) for k in left]
    if any(p=="PRON" and t and t[-1][0]=="CASE_GEN" for _,p,t,_ in readings):
        return None
    if any(p in ("NOUN","PROPN") and e in ("NOUN","PROPN") and t and t[-1][0]=="CASE_GEN"
           for _,p,t,e in readings):
        return "tamlayan"
    if any(p=="NUM" and not t and e=="NUM" for _,p,t,e in readings):
        return "sayı"
    return None


def object_proof(seq,i):
    left = nearby(seq,i,i-1)
    if not any(parse(k)[3]=="NOUN" and tags(k)[-1:]==("CASE_DAT",) for k in left):
        return False
    j = i-2
    if j>=0 and seq[j]["raw"] in ("de","da") and nearby(seq,i,j):
        j -= 1
    for x in (j,i+1):
        if any(parse(k)[3] in ("PRON","NOUN","PROPN") and tags(k)[-1:]==("CASE_ACC",)
               for k in nearby(seq,i,x)):
            return True
    return False


def context(seq,i,branch,keys):
    left,right = nearby(seq,i,i-1),nearby(seq,i,i+1)
    if branch in {"K09.2","K12.2"}:
        clue = person(left)
        if clue and (clue!="sayı" or all(parse(k)[0]=="yaş" for k in keys)):
            # Yalnız ikinci / üçüncü tekil ve aynı kalan eklerle eşleşen çiftler.
            def keep(k):
                r,p,t,e = parse(k)
                if "CASE_LOC" not in tags(k) or "POSS_2_SING" not in tags(k):
                    return True
                alt = tuple(("POSS_3_SING" if a=="POSS_2_SING" else a,b) for a,b in t)
                return not any(parse(v)==(r,p,alt,e) for v in keys)
            return filtered(keys,keep), clue+" ve bulunma hâlinde iyelik"
    if branch=="K05.5" and any(parse(k)[1:]==("NOUN",(),"NOUN") for k in right):
        if all("PART_DIK" in tags(k) and "POSS_2_SING" in tags(k) for k in keys):
            return filtered(keys,lambda k:parse(k)[3]=="ADJ"),"sıfat-fiil ardından yalın ad"
    if branch=="K10.2" and object_proof(seq,i) and len({parse(k)[0] for k in keys})==1:
        if all("COP_PAST" in tags(k) and ("PART_MIS" in tags(k) or "TAM_EVID" in tags(k)) for k in keys):
            return filtered(keys,lambda k:"TAM_EVID" in tags(k)),"nesneli birleşik eylemde çekim"
        if all("TAM_IMP" in tags(k) for k in keys) and any("VOICE_PASS" in tags(k) for k in keys):
            return filtered(keys,lambda k:"VOICE_PASS" not in tags(k) and "AGR_2_PLUR" in tags(k)), "nesneli etkin emir"
    return keys,None


def evaluate(seq,i,branch,old):
    u = seq[i]
    if not set(old)<=set(u["keys"]):
        raise ValueError("P21 aday kümesi dışında yol")
    steps = []
    shape = full = old
    if len(old)>1 and branch and u["word"] and u["complete"] and u["group"] is not None:
        removed = {k:alternate(k,old) for k in old}
        shape = filtered(old,lambda k:not removed[k])
        if shape!=old:
            steps.extend(sorted({removed[k] for k in old if k not in shape}))
        full = shape
        if len(shape)>1:
            full,why = context(seq,i,branch,shape)
            if full!=shape:
                steps.append(why)
    return dict(old=old,shape=shape,full=full,reasons=steps,applied=False)
