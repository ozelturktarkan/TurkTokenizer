"""Kalan önerileri görev etiketi olmadan biçim ve bağlamla karşılaştır."""
from experiments.p468_zaman_eylem_zinciri.bag import MOTION,lower
from experiments.p480_coklu_yol_kaniti.bag import parse,tags,nearby,alternate
from experiments.p482_kok_ve_gorev.bag import stem_pair,preferred_kind

MODES=("base","context","conv","lexical","derived")
KEN={"CONV_KEN","COP_WHILE"}


def younger(seq,i):
    # Sayı tek başına kişi belirtmez. Açık üçüncü kişi ve sağda iyelik ara.
    def bare(j,pos):
        keys=nearby(seq,i,j)
        return bool(keys) and all(parse(k)[1:]==(pos,(),pos) for k in keys)
    right=nearby(seq,i,i+1)
    return (bare(i-2,"PROPN") and bare(i-1,"NUM") and bool(right)
            and all(parse(k)[3]=="NOUN" and tags(k)[-1:]==("POSS_3_SING",) for k in right))


def direction(seq,i):
    for j in range(i-1,max(-1,i-5),-1):
        keys=nearby(seq,i,j)
        if not keys:
            break
        raw=lower(seq[j]["raw"])
        if raw in {"aşağı","yukarı","ileri","geri","içeri","dışarı"}:
            return any(parse(k)[3]=="ADV" for k in keys)
        if raw=="doğru" and any(parse(k)[3]=="ADP" for k in keys):
            continue
        if not any(parse(k)[3]=="ADV" for k in keys):
            break
    return False


def coordinated(seq,i,keys):
    # Aynı iyelik kişisiyle ortak başa giden iki sıfat-fiil.
    if not all(parse(k)[3]=="ADJ" and tags(k)[-2:]==("PART_DIK","POSS_3_SING") for k in keys):
        return []
    def at(j):
        return nearby(seq,i,i+j)
    if not any(parse(k)[3]=="NOUN" and tags(k)[-1:]==("CASE_GEN",) for k in at(-1)):
        return []
    if not any(parse(k)[3]=="CONJ" and parse(k)[0] in ("ve","veya") for k in at(1)):
        return []
    if not any(parse(k)[1]==parse(k)[3]=="NOUN" and tags(k)==("NUMBER_PL",) for k in at(3)):
        return []
    def passive(k):
        return (parse(k)[1]=="VERB" and tags(k)[:1]==("VOICE_PASS",) and parse(k)[3]=="ADJ")
    matches=[k for k in keys if passive(k) and any(passive(z) and parse(z)[0]==parse(k)[0]
              and tags(z)[-2:]==("PART_FUT","POSS_3_SING") for z in at(2))]
    if len(matches)!=1:
        return []
    root,_,path,end=parse(matches[0])
    for k in keys:
        if k==matches[0]:
            continue
        r,p,t,e=parse(k)
        if p not in ("ADJ","NOUN") or root not in (r+"la",r+"le") or e!=end or not t:
            return []
        if not ((t[0][0] in {"A_ACQUIRE","ACQUIRE"} and t[1:]==path[1:]) or
                (t[0][0] in {"A_MAKE","MAKE"} and t[1:]==path)):
            return []
    return matches


def views(seq,i,keys,witnesses,twins):
    modes={m:list(keys) for m in MODES}
    result=dict(modes=modes,group="diğer",reason="başlangıç korundu")
    if len(keys)<2 or not set(keys)<=set(nearby(seq,i,i)):
        return result
    roots={parse(k)[0] for k in keys}
    keep=keys
    pair=None
    group="diğer"
    reason="ayırt edici kanıt yok"
    if len(roots)==1 and all(tags(k)[-1:] and tags(k)[-1] in KEN and parse(k)[3]=="ADV" for k in keys):
        group="durum ve -ken"
        root=next(iter(roots))
        evidence=witnesses.get(root)
        if all(len(tags(k))==1 for k in keys) and evidence:
            choice=preferred_kind(evidence["filtered"])
            if choice and choice==preferred_kind(evidence["expanded"]):
                # Kök türü kanıtı eşsiz özel adın aleyhine yorumlanmaz.
                other="NOUN" if choice=="ADJ" else "ADJ"
                if all(any(parse(z)[1]==choice and parse(z)[2:]==parse(k)[2:] for z in keys)
                       for k in keys if parse(k)[1]==other):
                    keep=[k for k in keys if parse(k)[1]!=other]
                    reason="iki dış belge taraması aynı kök türünde birleşti"
        elif root=="yaş" and younger(seq,i):
            def replaced(k):
                r,p,t,e=parse(k)
                return (tags(k)[:2]==("POSS_2_SING","CASE_LOC") and len(t)==3 and
                        any(parse(z)==(r,p,(("POSS_3_SING",t[0][1]),)+t[1:],e) for z in keys))
            keep=[k for k in keys if not replaced(k)]
            reason="özel ad, sayı ve sağda üçüncü kişi iyeliği"
    elif any("ZERO_NOUN" in tags(k) for k in keys):
        group="adlaşma"
        if len(keys)==2:
            for a,b in (keys,keys[::-1]):
                if tags(a)[:1]==("ZERO_NOUN",) and alternate(a,keys) and parse(b)[1]=="NOUN":
                    pair=(a,b)
                    reason="adlaşmış sıfat ve doğrudan ad birlikte"
    elif any("PART_DIK" in tags(k) for k in keys):
        group="sıfat-fiil"
        matched=coordinated(seq,i,keys)
        if matched:
            keep=matched
            reason="tamlayan, eşgüdümlü edilgen sıfat-fiiller ve ortak çoğul baş"
    else:
        pair=stem_pair(keys,"VOICE_CAUS") or stem_pair(keys,"VOICE_PASS")
        if pair:
            group="gövde ve çatı"
            a,b=pair
            if (tags(a)[0]=="VOICE_PASS" and parse(b)[0] in MOTION and
                tags(b)[-2:]==("TAM_OPT","AGR_1_SING") and direction(seq,i)):
                keep=[b]
                reason="yön ve birinci tekil istek"
            else:
                reason="aynı devam ekleriyle iki gövde"
    if not keep:
        raise ValueError("Boş seçim")
    modes["context"]=list(keep)
    modes["conv"]=[k for k in keep if twins.get(k) not in keep]
    modes["lexical"]=[pair[1]] if pair else list(keep)
    modes["derived"]=[pair[0]] if pair else list(keep)
    if not all(v and set(v)<=set(keys) for v in modes.values()):
        raise ValueError("P21 dışında veya boş seçenek")
    return dict(modes=modes,group=group,reason=reason)
