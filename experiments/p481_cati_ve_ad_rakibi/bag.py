"""Çatı rekabeti ve sıfat-fiil önerisine karşı ad kanıtı. Yalnız kayıtlı adayları kullanır."""
from experiments.p480_coklu_yol_kaniti.bag import parse, tags, filtered, nearby
from experiments.p473_gecmis_ve_cati.bag import CHANGE
from experiments.p468_zaman_eylem_zinciri.bag import MOTION, lower


def has_case(keys,case):
    return any(parse(k)[3] in {"NOUN","PROPN","PRON"} and tags(k)[-1:]==(case,) for k in keys)


def suspect(seq,i,branch,old,links):
    # Bir rakip bulunması halinde mevcut görev ayrıca incelenir. Otomatik ad ataması yapılmaz.
    if branch!="K16.4" or not old or not all("PART_AOR" in tags(k) for k in old):
        return None
    here = nearby(seq,i,i)
    left,right = nearby(seq,i,i-1),nearby(seq,i,i+1)
    if not here or not right:
        return None
    def proof(reason,keys):
        return dict(reason=reason,alternatives=keys)
    plural = [k for k in here if parse(k)[1]=="NOUN" and tags(k)==("NUMBER_PL",) and parse(k)[3]=="NOUN"]
    if plural:
        reciprocal = (links.get(i)==("K16.4",seq[i+1]["address"]) and
                      links.get(i+1)==("K16.1",seq[i]["address"]))
        if reciprocal and any("TAM_FUT" in tags(k) and parse(k)[3]=="VERB" for k in right):
            return proof("çoğul ad ve karşılıklı yüklem bağı",plural)
        if any(parse(k)[3]=="DET" for k in left) and has_case(right,"CASE_GEN"):
            return proof("belirleyici ve yeni tamlayan sınırı",plural)
    measure = [k for k in here if parse(k)[1]=="NOUN" and tags(k)==("FOR",) and parse(k)[3]=="ADJ"]
    if measure and all("FOR" in tags(k) for k in old):
        number = any(parse(k)[1:]==("NUM",(),"NUM") for k in left)
        digits = i>0 and seq[i-1]["group"]==seq[i]["group"] and seq[i-1]["raw"].isdigit()
        if number or digits:
            return proof("sayıdan sonra ad köklü ölçü sıfatı",measure)
    conjunction = [k for k in here if parse(k)[1:]==("CONJ",(),"CONJ")]
    if conjunction and i==0:
        for j in range(i+1,min(len(seq),i+6)):
            keys = nearby(seq,i,j)
            if not keys:
                break
            if any(parse(k)[3]=="VERB" and set(tags(k)) & {"TAM_COND","COP_COND"} for k in keys):
                return proof("cümle başında bağlaç ve koşul yüklemi",conjunction)
    return None


def genitive_frame(seq,i,branch,keys,links):
    if not all(any(t.startswith("POSS_") for t in tags(k)) and
               set(tags(k)) & {"PART_DIK","PART_FUT"} for k in keys):
        return False
    if branch in ("K16.3","K17.2"):
        return has_case(nearby(seq,i,i-1),"CASE_GEN") and bool(nearby(seq,i,i+1))
    if branch not in ("K16.2","K16.4"):
        return False
    # Eşgüdümde aynı başa yönelen iki sıfat-fiil ve ilkinden önce bir tamlayan.
    for sign in (1,-1):
        j = i+2*sign
        mid = i+sign
        if not nearby(seq,i,mid) or not nearby(seq,i,j) or seq[mid]["raw"] not in ("ve","veya"):
            continue
        a = links.get(i)
        b = links.get(j)
        if (a and b and a[1] and a[1]==b[1] and b[0] in ("K16.2","K16.4") and
                has_case(nearby(seq,i,min(i,j)-1),"CASE_GEN")):
            return True
    return False


def passive_forms(keys):
    # -lAn ile -lA + edilgenlik yüzeyde çakışabilir. Kalan ek ve türler aynı olmalı.
    verbal = {parse(k) for k in keys if parse(k)[1]=="VERB" and tags(k)[:1]==("VOICE_PASS",)}
    def keep(k):
        root,pos,path,end = parse(k)
        if pos not in ("NOUN","ADJ") or tags(k)[:1] not in (("ACQUIRE",),("A_ACQUIRE",)):
            return True
        return not any(r in (root+"la",root+"le") and x[1:]==path[1:] and y==end
                       for r,_,x,y in verbal)
    direct = filtered(keys,keep)
    # Yalnız aynı türetmenin doğrudan adlaşan karşılığı edilgenle eşleşmişse.
    removed = {parse(k) for k in keys if k not in direct}
    def independent(k):
        root,pos,t,end = parse(k)
        for j in range(1,len(t)-2):
            if t[j] in (("PART_DIK","ADJ"),("PART_FUT","ADJ")) and t[j+1]==("ZERO_NOUN","NOUN") and t[j+2][0].startswith("POSS_"):
                variant = t[:j]+((t[j][0],"NOUN"),)+t[j+2:]
                if (root,pos,variant,end) in removed:
                    return False
        return True
    return direct,filtered(direct,independent)


def causative(keys):
    # Değişim fiili + ettirgen + edilgen ve sözlüksel fiil + edilgen.
    explicit = [parse(k) for k in keys if parse(k)[0] in CHANGE and parse(k)[1]=="VERB"
                and tags(k)[:2]==("VOICE_CAUS","VOICE_PASS")]
    def keep(k):
        stem,pos,steps,end = parse(k)
        if pos!="VERB" or tags(k)[:1]!=("VOICE_PASS",):
            return True
        return not any(stem.startswith(root) and stem[len(root):] in {"ar","er","ır","ir","ur","ür","t","tır","tir","tur","tür","dır","dir","dur","dür"}
                       and steps==t[1:] and end==e
                       for root,_,t,e in explicit)
    return filtered(keys,keep)


def evaluate(seq,i,branch,old,links):
    if not set(old)<=set(seq[i]["keys"]):
        raise ValueError("P21 dışında yol")
    risk = suspect(seq,i,branch,old,links)
    shape = full = old
    reasons = []
    if branch and len(old)>1 and nearby(seq,i,i) and not risk:
        framed = genitive_frame(seq,i,branch,old,links)
        if framed:
            direct,shape = passive_forms(old)
            if direct!=old:
                reasons.append("tamlayan ve edilgen sıfat-fiil")
            if shape!=direct:
                reasons.append("aynı türetmenin dolaylı adlaşması")
        full = shape
        ability = (branch=="K16.4" and all({"ABILITY","PART_AOR"}<=set(tags(k)) for k in shape) and
                   any(parse(k)[3]=="NOUN" for k in nearby(seq,i,i+1)))
        if (framed or ability) and len(shape)>1:
            full = causative(shape)
            if full!=shape:
                reasons.append("değişim fiili ve ettirgen edilgen dizisi")
        if branch=="K09.1" and all({"TAM_OPT","AGR_1_SING"}<=set(tags(k)) for k in shape):
            for j in range(i-1,max(i-5,-1),-1):
                if not nearby(seq,i,j):
                    break
                if lower(seq[j]["raw"]) in {"doğru","aşağı","yukarı","ileri","geri","içeri","dışarı"}:
                    if any("VOICE_PASS" in tags(k) for k in shape):
                        full = filtered(shape,lambda k:parse(k)[0] in MOTION and
                                        not any(t.startswith("VOICE_") for t in tags(k)))
                        if full!=shape:
                            reasons.append("yön belirteci ve birinci kişi hareketi")
                    break
    return dict(old=old,shape=shape,full=full,reasons=reasons,review=risk,applied=False)
