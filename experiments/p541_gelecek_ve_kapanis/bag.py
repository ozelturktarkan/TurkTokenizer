"""Yeni bir yol üretmeden P540 değişiklikleri için bağımsız komşu kanıtı ara."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p527_gelecek_sifat_fiil.bag import WH, QUESTIONS
from experiments.p540_gelecek_riski_ve_bpe.bag import ADJ, NOM, VERB, LEX, related

BASE="ek39"
NEW=("dar41","ek41","genis41")
MODES=(BASE,"ek40",*NEW)
PERSONAL={"ben","sen","o","biz","siz","onlar","benim","senin","onun","bizim","sizin","onların"}
PREDICATE_NOUNS={"merak","tahmin","ifade","iddia","ilan","beyan","itiraf","kabul","fark","itiraz"}
SUPPORT={"et","ed","eyle"}
LINK_NOUNS={"yol","yön","anlam","şekil","biçim","durum","zaman","gün","yer","sıra"}


def reading(v):
    # Türetim bir addan da başlayabilir. Rolü son geçişe göre tanı.
    if "PART_FUT" in v.tags and v.end in {"ADJ","NOUN"}:
        return ADJ if v.end=="ADJ" else NOM
    if "TAM_FUT" in v.tags and v.finite():
        return VERB
    return LEX


def finite(v):
    return v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags


def inspect_word(raw,paths):
    def keys(test):
        return sorted({v.key for v in paths if test(v)})
    nouns=keys(chain)
    verbs=keys(finite)
    pron=keys(lambda v:v.end=="PRON" or v.pos=="PRON")
    question=keys(lambda v:v.pos=="PART" and lower(v.lemma) in QUESTIONS)
    modifier=keys(lambda v:v.end in {"DET","ADJ"} or any(t.startswith("PART_") for t in v.tags))
    # Aynı sözcüğün çokluk ve geniş zaman çözümlemelerini ayrı tut.
    plural=keys(lambda v:chain(v) and "NUMBER_PL" in v.tags)
    aor=keys(lambda v:finite(v) and "TAM_AOR" in v.tags)
    link=keys(lambda v:chain(v) and lower(v.lemma) in LINK_NOUNS)
    blocked=bool(pron or question or lower(raw) in PERSONAL or link)
    return dict(raw=raw,nouns=nouns,verbs=verbs,pronouns=pron,question=question,modifier=modifier,
        link=link,plural_aor=bool(plural and aor),mixed=bool(nouns and verbs),
        clean_head=bool(nouns and not (verbs or blocked or modifier)),
        clean_verb=bool(verbs and not (nouns or blocked or modifier)),
        verb_modifier=bool(verbs and modifier))


def relation(seq,i,facts):
    right=list(window(seq,i,1,7))
    left=list(window(seq,i,-1,3))
    obs=[inspect_word(w,vs) for w,vs in right]
    for j,b in enumerate(obs,1):
        b["distance"]=j
    h=facts["context"]["head"]
    j=h["distance"] if h else 0
    head=obs[j-1] if 0<j<=len(obs) else None
    first=obs[0] if obs else None
    # Ne zaman ... merak ediyorum gibi yapılarda ad ve yardımcı fiili birlikte ara.
    wh=any(lower(s) in WH for s,vs in left)
    pred_nouns=sorted(v.key for v in right[0][1] if chain(v) and not v.tags and
                      lower(v.lemma) in PREDICATE_NOUNS) if right else []
    aux=sorted(v.key for v in right[1][1] if finite(v) and lower(v.lemma) in SUPPORT) if len(right)>1 else []
    question=bool(wh and pred_nouns and aux and first and not first["verbs"] and
                  not first["question"] and not first["pronouns"] and obs[1]["clean_verb"])
    # Baş yokken +1 zaten verb_first için kullanılır. Baş varsa onun da ötesine bak.
    cutoff=max(1,j)
    later=[b["distance"] for b in obs if b["distance"]>cutoff and b["clean_verb"]]
    # Zarf veya yüklemden sonra uzaktaki adı ilk baş sayma.
    anchored=bool(head and head["clean_head"] and not any(z["verbs"] or z["pronouns"] or
                  z["question"] or z["link"] for z in obs[:j-1]))
    return dict(neighbors=obs,head_distance=j,anchored=anchored,later=later,wh=wh,
        pred_nouns=pred_nouns,aux=aux,indirect=question,
        ambiguous_predicate=any(z["mixed"] or z["verb_modifier"] for z in obs),
        plural_aor=any(z["plural_aor"] for z in obs),
        pronoun_head=bool(head and (head["pronouns"] or head["question"] or lower(head["raw"]) in PERSONAL)),
        relational_head=bool(head and head["link"]),
        verb_first=bool(first and first["clean_verb"]),mixed_first=bool(first and first["mixed"]))


def support_level(before,after,ctx,f):
    original,proposal=reading(before),reading(after)
    if before.key==after.key:
        return 0,"Eski yollar aynı"
    if original==LEX or proposal==LEX or not related(before,after):
        return 0,"Kök, görev veya ek dizisi ayrışıyor"
    if f["owner_mismatch"] or f["blocked"]:
        return 0,"Kişi veya yol engeli"
    c=f["context"]
    if proposal==VERB and ctx["indirect"] and not c["question"]:
        return 3,"Soru sözü, yalın ad ve çekimli yardımcı fiil"
    if ctx["pronoun_head"] or c["question"]:
        return 0,"Zamir veya soru parçacığıyla yarışan baş"
    if proposal==NOM:
        if ctx["verb_first"] and f["owner_match"] and not ctx["anchored"] and not c["heads"]:
            return 2,"Kişisi uyan tamlayan ve bağımsız çekimli yüklem"
        if ctx["verb_first"] and not c["heads"] and ctx["later"]:
            return 1,"Tamlayan kanıtı olmadan ikinci yüklem"
        return 0,"Adlaşma için bağımsız yüklem ve kişi desteği yetersiz"
    if proposal==ADJ:
        if not ctx["anchored"] or ctx["relational_head"] or c["duration"] or c["manner"]:
            return 0,"Baş rakip okumadan ayrılamadı"
        if not ctx["later"]:
            return 0,"Baş sonrasında açık yüklem yok"
        if c["objects"] and c["head"]["bridge"] and not ctx["ambiguous_predicate"]:
            return 2,"Nesne, belirleyicili baş ve ayrı yüklem"
        return 1,"Açık baş ve sonraki yüklem"
    return 0,"Yeni yargı için birleşik kanıt yok"


def compare(seq,i,base,trial,facts,allowed):
    if len(base)!=1 or len(trial)!=1 or not set(base+trial)<=set(seq[i]["keys"]):
        raise ValueError("P541 tek yol ve adaylar")
    before,after=parse(base+trial)
    ctx=relation(seq,i,facts)
    level,reason=support_level(before,after,ctx,facts)
    if base!=trial and allowed and trial[0] not in allowed:
        level,reason=0,"Kişi kısıtı dışındaki yol"
    result={}
    for mode,cut in zip(NEW,(3,2,1),strict=True):
        result[mode]=trial if level>=cut else base
    result["facts41"]=dict(context=ctx,level=level,reason=reason,
        before=reading(before),trial=reading(after),prior_change=base!=trial)
    return result
