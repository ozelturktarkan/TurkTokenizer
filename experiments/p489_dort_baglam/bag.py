"""Yeni öneriler yalnız sıralı ham birimlerden ve P21 anahtarlarından gelir."""
from experiments.p485_baglam_kaniti.bag import (
    paths, parse, tags, nominal, lower, result, defer, window, MOTION,
)
from experiments.p469_madan_zaman_kosul.bag import predicate_keys
from experiments.p474_gonderge_ve_parca.bag import named, part_keys, object_head, whole

QUESTIONS={"mı","mi","mu","mü"}


def plain(keys,pos):
    return [k for k in keys if parse(k)[1]==parse(k)[3]==pos and not tags(k)]


def has(u,pos):
    return any(parse(k)[3]==pos for k in paths(u))


def case(u,tag):
    return any(tags(k)[-1:]==(tag,) for k in nominal(paths(u)))


def finite_pair(keys):
    """Aynı kök ve kişi için doğrudan çekim ile ad yüklemi yarışmalı."""
    pairs=[]
    for k in keys:
        root,pos,_,end=parse(k)
        ts=tags(k)
        if pos!="VERB" or end!="VERB" or len(ts)!=2 or not ts[1].startswith("AGR_"):
            continue
        other={"TAM_COND":"COP_COND","TAM_PAST":"COP_PAST"}.get(ts[0])
        if other and any(parse(x)[:2]==(root,"NOUN") and parse(x)[3]=="VERB"
                         and tags(x)==(other,ts[1]) for x in keys):
            pairs.append(k)
    return pairs


def inflection(keys,left,right):
    pair=finite_pair(keys)
    if not pair:
        return None
    previous=lower(left[0]["raw"]) if left else ""
    after=lower(right[0]["raw"]) if right else ""
    if previous in {"bir","bu","şu","benim","senin"}:
        return None
    argument=bool(left and any(case(left[0],t) for t in ("CASE_ACC","NUMBER_PL","POSS_1_PLUR")))
    cue=after=="ne" and len(right)>1 and any(parse(k)[0]=="ol" for k in predicate_keys(right[1]))
    concession=(after=="bile" and len(right)>=3 and case(right[1],"CASE_ACC")
                and any("ABILITY" in tags(k) for w in right[2:] for k in predicate_keys(w)))
    chosen=[]
    for k in pair:
        tense,person=tags(k)
        if tense=="TAM_COND" and ((cue and argument) or concession):
            chosen.append(k)
        elif tense=="TAM_PAST" and (argument or (after in QUESTIONS and person in {"AGR_2_SING","AGR_2_PLUR"})):
            chosen.append(k)
    if chosen:
        return result("çekim","aynı kökte koşul ve sonuç" if tags(chosen[0])[0]=="TAM_COND"
                      else "geçmiş zaman ve nesne veya ikinci kişi sorusu",chosen)


def person(seq,i,keys,history):
    candidates=plain(keys,"PROPN")
    if not candidates or not plain(keys,"NOUN"):
        return None
    link=named(seq,i,history)
    if not link or not all(paths(w) for w in link[1:] if w is not None):
        return None
    return result("kişi adı","kişi adında "+link[0],candidates)


def event(u,keys,left,right):
    nouns=plain(keys,"NOUN")
    conv=[k for k in keys if parse(k)[1]=="VERB" and tags(k)==("CONV_IP",)]
    if nouns and conv:
        if right and any(parse(k)[0] in MOTION for k in predicate_keys(right[0])) and left and has(left[0],"ADV"):
            return result("ad ve eylem","belirteç ve hareket yüklemi arasında zarf-fiil",conv)
        if (left and u["raw"].isupper() and left[0]["raw"].isupper() and has(left[0],"ADJ")
                and right and case(right[0],"CASE_GEN")):
            return result("ad ve eylem","büyük harfli sıfat ve başlık sonrasında tamlayan",nouns)
        if (left and lower(left[0]["raw"])=="bir" and len(right)>=2 and
                [lower(w["raw"]) for w in right[:2]]==["söz","konusu"]):
            return result("ad ve eylem","belirleyici ve söz konusu öbeği",nouns)
    # Çoğul iyelik ad görevini destekler. Adlaşmış sıfatı yalnız bu nedenle eleme.
    nominal_paths=[k for k in keys if parse(k)[3]=="NOUN" and tags(k)[-2:-1]==("NUMBER_PL",)
                   and tags(k)[-1].startswith("POSS_") and
                   ((parse(k)[1]=="NOUN" and len(tags(k))==2) or
                    (parse(k)[1]=="ADJ" and tags(k)[:-2]==("ZERO_NOUN",)))]
    if ({parse(k)[1] for k in nominal_paths}=={"NOUN","ADJ"} and left and has(left[0],"ADJ")
            and right and any("CONV_ARAK" in tags(k) for k in paths(right[0]))):
        return result("ad ve eylem","çoğul ve iyelik ad görevinde, ilk tür açık",nominal_paths)


def first_person(seq,i):
    for j in range(i-1,max(i-7,-1),-1):
        u=seq[j]
        if u["group"]!=seq[i]["group"]:
            break
        if u["raw"].isdecimal() and j+1<i and has(seq[j+1],"ADJ"):
            continue
        ks=paths(u)
        if not ks or lower(u["raw"]) in {"ve","ama","ancak","ki","diye"}:
            break
        if any(parse(k)[0]=="ben" for k in plain(ks,"PRON")):
            return True
        if all(parse(k)[3]=="VERB" for k in ks):
            break
    return False


def phrase(seq,i,keys,left,right,history):
    pred=[k for k in keys if parse(k)[1]=="NOUN" and tags(k)==("COP_PRESENT","AGR_1_SING")
          and any(parse(x)[:2]==parse(k)[:2] and tags(x)==("POSS_1_SING",) for x in keys)]
    if pred and left and lower(left[0]["raw"])=="bir" and first_person(seq,i):
        return result("öbek görevi","birinci kişi öznesi ve belirsiz ad yüklemi",pred)
    if (len(right)>=3 and lower(right[0]["raw"]) in {"ve","veya"} and left and case(left[0],"CASE_GEN")
            and case(right[2],"NUMBER_PL")):
        person_tags={tags(k)[-1] for k in paths(right[1]) if parse(k)[3]=="ADJ" and len(tags(k))>=2
                     and tags(k)[-2] in {"PART_DIK","PART_FUT"} and tags(k)[-1].startswith("POSS_")}
        choices=[k for k in keys if parse(k)[3]=="ADJ" and len(tags(k))>=2
                 and tags(k)[-2]=="PART_DIK" and tags(k)[-1] in person_tags
                 and any(parse(x)[:2]==parse(k)[:2] and tags(x)==tags(k) and parse(x)[3]=="NOUN" for x in keys)]
        if choices:
            return result("öbek görevi","ortak çoğul adı niteleyen uyumlu iki sıfat-fiil",choices)
    pos=part_keys(seq[i],"POSS_3_SING")
    acc=part_keys(seq[i],"CASE_ACC")
    if pos and acc and left and lower(left[0]["raw"])=="bir":
        owner=whole(seq,i,history)
        obj=object_head(seq,i)
        if owner and not obj:
            return result("öbek görevi","parça ve "+owner[0]+" tamlayan",pos)
        if obj and not owner:
            return result("öbek görevi","parça ve nesne isteyen eylem",acc)


def decide(seq,i,history):
    keys=paths(seq[i])
    if len(keys)<2:
        return defer("iki aday yok")
    left=list(window(seq,i,-1,3))
    right=list(window(seq,i,1,6))
    rules=(inflection(keys,left,right),person(seq,i,keys,history),
           event(seq[i],keys,left,right),phrase(seq,i,keys,left,right,history))
    proposals=[v for v in rules if v]
    if len(proposals)>1:
        return defer("birden fazla öbek yorumu")
    return proposals[0] if proposals else defer("yerel kanıt eksik")


def evaluate(seq,i,history):
    local=decide(seq,i,[])
    extended=decide(seq,i,history) if history else local
    return dict(local=local,history=extended)
