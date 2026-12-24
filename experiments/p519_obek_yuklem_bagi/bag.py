"""Aynı özgün adaylarla öbek ve yüklem ilişkisini sınar. Etiket almaz."""
from experiments.p510_kok_siniri_cekim.bag import unpack
from experiments.p518_iyelik_zarf_ayrimi.bag import (
    BOUNDARY,SECOND,THIRD,GEN,CASES,finite,owner,pair_shape,bare_adverbs,
)

MODES=("local","edge","joint")
STOP=BOUNDARY | {'"', "«","»","“","”","—"}
NAMES={"NOUN","PROPN"}
WINDOW=24


def marks(k):
    return tuple(m for m,_ in unpack(k)[2])


def plain(keys,pos):
    return any(unpack(k)[1:]==(pos,(),pos) for k in keys)


def last_case(k,case):
    return unpack(k)[3] in NAMES|{"PRON"} and marks(k)[-1:]==(case,)


def nonfinite(k):
    return unpack(k)[3]!="VERB" and any(m.startswith(("VN_","CONV_","PART_")) or
                                        m=="INF_MAK" for m in marks(k))


def unit(words,i,lex):
    """Sağda aynı cümle parçasını izle. Parantez içinden yüklem alma."""
    sites=[]
    lead=words[i+1:i+2]==[","]
    depth=0
    commas=0
    stop="son"
    closed=True
    for j in range(i+1,len(words)):
        w=words[j]
        if j-i>WINDOW:
            stop,closed="pencere",False
            break
        if w in {"(","["}:
            depth+=1
            continue
        if w in {")","]"}:
            if not depth:
                stop="parantez"
                break
            depth-=1
            continue
        if depth:
            continue
        if w in STOP:
            stop=w
            break
        if w==",":
            if j==i+1:
                continue
            commas+=1
            if commas>1 or (sites and sites[-1]["verbs"] and not sites[-1]["nested"]):
                stop,closed="virgül",False
                break
            continue
        if not any(c.isalnum() for c in w):
            continue
        keys=lex.get(w,())
        verbs=sorted(k for k in keys if finite(k))
        nested=sorted(k for k in keys if nonfinite(k))
        sites.append(dict(raw=w,offset=j-i,keys=keys,verbs=verbs,nested=nested))
    if depth:
        stop,closed="açık parantez",False
    return sites,lead,commas,stop,closed


def nominal_predicate(sites):
    """Son ad ya tamlanan olmalı ya da belirleyicili bir öbeği bitirmeli."""
    if len(sites)<2:
        return []
    before=sites[:-1]
    end=sites[-1]["keys"]
    gen=any(any(last_case(k,GEN) for k in x["keys"]) for x in before)
    det=plain(before[-1]["keys"],"DET")
    return sorted(k for k in end if unpack(k)[3]=="NOUN" and
                  ((gen and marks(k)[-1:]==(THIRD,)) or (det and not marks(k))))


def predicate(sites,closed):
    """Önce kesin çekim, sonra cümle sonunda çekim veya ad yüklemi."""
    rejected=[]
    for j,x in enumerate(sites):
        vs=x["verbs"]
        if not vs:
            continue
        terminal=closed and j==len(sites)-1
        if len(vs)==len(x["keys"]) or terminal:
            return j,("çekim" if len(vs)==len(x["keys"]) else "sonda çekim"),vs,rejected
        rejected.append([x["offset"],x["raw"],"fiilimsi rakibi" if x["nested"] else "başka tür"])
    alt=nominal_predicate(sites) if closed else []
    if alt:
        return len(sites)-1,"ad yüklemi",alt,rejected
    return -1,"açık",[],rejected


def left_side(words,i,lex):
    def keys(j):
        return lex.get(words[j],()) if j>=0 else ()
    left=keys(i-1)
    gen=owner(left)
    firm=bool(left) and len(left)==len(gen["genitive"]) and not gen["pronoun"]
    inner=firm and all(any(m.startswith("POSS_") for m in marks(k)[:-1]) for k in left)
    names=i>=2 and all(words[j][:1].isupper() and plain(keys(j),"PROPN") for j in (i-2,i-1))
    quantity=i>=2 and (words[i-2].isdigit() or plain(keys(i-2),"NUM")) and plain(left,"NOUN")
    # Yalın bir özne adayı, en çok bir aracı zarf. Özel ada da izin ver.
    j=i-2 if plain(left,"ADV") else i-1
    subj=keys(j)
    subject=(words[j] if subj and all(unpack(k)[1] in NAMES and not marks(k)
                                      and unpack(k)[3] in NAMES for k in subj) else "")
    return dict(inner=inner,names=names,quantity=quantity,subject=subject,**gen)


def examine(words,i,lex,pairs,previous,baseline):
    keys=lex[words[i]]
    adverbs=bare_adverbs(keys)
    cases,rivals=pair_shape(pairs,keys)
    if len(adverbs)!=1 or previous not in ("",SECOND,THIRD) or type(baseline) is not bool:
        raise ValueError("Özgün zarf, kişi veya yerel işaret")
    adv=adverbs[0]
    case=cases[0] if len(cases)==1 else ""
    left=left_side(words,i,lex)
    sites,lead,commas,stop,closed=unit(words,i,lex)
    j,head,paths,skipped=predicate(sites,closed)
    target=sites[j] if j>=0 else None
    before=sites[:j] if target else sites
    obj=any(last_case(k,"CASE_ACC") for x in before[:3] for k in x["keys"])
    prep=any(last_case(k,"CASE_DAT") for x in before[:3] for k in x["keys"])
    embedded=any(x["nested"] for x in before)
    agreed=bool(target and target["offset"]==1 and head=="çekim" and
                all(marks(k)[-1:]==("AGR_3_SING",) for k in paths))
    direct=sorted(b for a,b in pairs if unpack(b)[1]=="NOUN" and len(marks(b))==2)
    # Eşitlik hâli bir zarfa benzer görevde olabilir. Aynı çiftin tam ad yolunu sakla.
    nominal=case=="CASE_EQU" and len(direct)==len(pairs)==1 and bool(left["subject"])
    guarded=previous==SECOND or left["pronoun"] or bool(rivals) or not case
    # İki öbeğin ayrıldığını gösteren yapılar. Sözcüğe özgü istisna yok.
    if lead and (left["inner"] or left["quantity"]):
        boundary="virgüllü öbek"
    elif left["quantity"] and case=="CASE_LOC":
        boundary="sayı ve ad"
    elif left["names"] and case=="CASE_LOC":
        boundary="özel ad dizisi"
    elif left["inner"] and case in {"CASE_ABL","CASE_LOC"} and embedded:
        boundary="iç iyelik ve fiilimsi"
    else:
        boundary=""
    if boundary=="virgüllü öbek":
        link=bool(target and before)
    elif boundary=="sayı ve ad":
        link=bool(target and obj)
    elif boundary=="özel ad dizisi":
        link=head=="ad yüklemi" or bool(target and (obj or prep) and embedded)
    elif boundary=="iç iyelik ve fiilimsi":
        link=bool(target and (obj or prep or any(last_case(k,GEN) for x in before[:2] for k in x["keys"])))
    else:
        link=False
    local=adv if baseline else ""
    edge=local or (adv if boundary and not guarded else "")
    if guarded:
        joint,why=local,"önceki kişi veya rakip ad yolu"
    elif nominal and agreed and not previous:
        joint,why=direct[0],"yalın özne ve bitişik üçüncü tekil yüklem"
    elif nominal and baseline and not previous:
        joint,why="","iyelik olasılığı, kişi açık"
    elif local:
        joint,why=local,"yerel dayanak"
    elif link:
        joint,why=adv,"öbek ve yüklem desteği"
    else:
        joint,why="","yüklem bağı açık" if boundary else "sınır desteği yok"
    return dict(adv=adv,cases=cases,rivals=rivals,direct=direct,**left,
                lead=lead,commas=commas,stop=stop,closed=closed,object_hint=obj,dative=prep,embedded=embedded,
                head=head,verb=target["raw"] if target else "",offset=target["offset"] if target else 0,
                predicate_keys=paths,skipped=skipped,agreed=agreed,guarded=guarded,nominal=nominal,
                boundary=boundary,link=link,reason=why,local=local,edge=edge,joint=joint,
                person=("" if joint==adv else THIRD if joint else previous))
