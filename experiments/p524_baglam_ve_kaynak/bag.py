"""P524 · Kararlar ham sözcükler, P21 adayları ve önceki kural önerileriyle sınırlıdır."""
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import parse, owner, THIRD, NOUNS
from experiments.p522_dar_baglam_denetimi.bag import BOUNDARY, DEGREE, resolve

MODES=("kanit","ek","ortak")


def possessive_head(v):
    """Aynı adayın son iyelik eki ve varsa dış hâli."""
    if v.pos not in NOUNS or v.end!=v.pos:
        return False
    tags=v.tags[:-1] if v.tags and v.tags[-1].startswith("CASE_") else v.tags
    return bool(tags and tags[-1] in THIRD and not any(t.startswith("CASE_") for t in tags[:-1]))


def cues(seq,i):
    def side(step,limit):
        for n in range(1,limit+1):
            j=i+n*step
            if not adjacent(seq,j-step,j) or lower(seq[j]["raw"]) in BOUNDARY:
                break
            yield seq[j]["raw"],parse(seq[j]["keys"])
    left=next(side(-1,1),("",[]))
    right=list(side(1,3))
    (w,a),(w2,b),(_,c)=(right+[("",[])]*3)[:3]
    gen=any(owner(v) for v in left[1]) and not any(v.pos==v.end=="ADP" and not v.tags for v in left[1])
    head1=any(possessive_head(v) for v in a)
    bare=any(v.pos in NOUNS and v.bare(w) for v in a)
    title=bool(w[:1].isupper() and w2[:1].isupper() and bare and any(possessive_head(v) for v in b))
    bridge=any(v.pos==v.end=="NOUN" and v.suffix("CASE_DAT") for v in a) and any(
        v.pos=="ADP" and v.bare(w2) for v in b)
    head3=bool(bridge and any(possessive_head(v) for v in c))
    new_owner=any(owner(v) for v in a)
    light=bare and any(v.pos=="VERB" and v.lemma in {"yap","et","eyle","kıl"} and
                       (v.finite() or any(t.startswith("CONV_") for t in v.tags)) for v in b)
    cop=any(v.pos=="VERB" and v.lemma=="ol" and v.end=="ADJ" and
            v.tags==("POLARITY_NEG","PART_AN") for v in a)
    neg=any(v.pos=="DET" and v.bare(left[0]) and v.lemma=="hiçbir" for v in left[1]) and any(
        v.lemma=="yok" and (v.bare(w) or (v.end=="VERB" and v.tags==("COP_GENERAL","AGR_3_SING"))) for v in a)
    return dict(gen=gen,head1=head1,title=title,bridge=bridge,head3=head3,new_owner=new_owner,
                light=light,negative_participle=cop,negative_existence=neg)


def propose(code,raw,options,old,shape,current,f):
    if code=="K15.3" and f["light"] and shape.bare(raw) and shape.pos=="ADV":
        if (current.pos==current.end=="ADJ" and current.tags==("CONV_CASINA",) and
                current in old and lower(raw)[:-2]==lower(current.lemma) and lower(raw)[-2:] in {"ca","ce","ça","çe"}):
            manner=[v for v in options if v.pos=="ADJ" and v.lemma==current.lemma
                    and v.tags==("DERIV_MANNER_CA",) and v.end=="ADV"]
            if manner:
                if lower(current.lemma) in DEGREE:
                    return "Miktar tabanı ve yardımcı fiil önünde eksiz zarf",[shape]
                return "Ad ve yardımcı fiil önünde tarz zarfı",manner
    if code=="K02.2" and current.pos=="NOUN" and current.bare(raw):
        if f["negative_existence"]:
            # Yüklem bağımsız. Bildirme yoluyla aynı kökü taşıyan iyelik adayına bak.
            roots={v.lemma for v in options if v.pos=="NOUN" and v.end=="VERB" and
                   v.tags==("COP_PRESENT","AGR_1_SING")}
            first=[v for v in old if v.pos==v.end=="NOUN" and v.tags==("POSS_1_SING",)]
            if len(first)>1:
                return "Olumsuz varlık yüklemi ve ortak ad kökü",[v for v in first if v.lemma in roots]
        if f["head1"]:
            return "İyelikli sağ baş önünde eksiz ad",[current]
    if code=="K04.2" and f["gen"]:
        adj=[v for v in options if v.pos=="ADJ" and v.bare(raw)]
        owned=[v for v in old if v.pos==v.end=="NOUN" and v.tags==("POSS_3_SING",)]
        if not owned or not adj:
            return "",[]
        if f["new_owner"]:
            return "Yeni tamlayan sınırı",[current]
        if f["negative_participle"] and current in adj:
            return "Tamlayan ve olumsuz ol- sıfat-fiili",owned
        if current in adj or current in owned:
            if f["head1"]:
                return "Sağdaki iyelikli baştan önce sıfat",adj
            if f["title"] and raw[:1].isupper():
                return "Özel ad dizisinin iyelikli son başı",adj
            if f["head3"]:
                return "Yönelme ve ilgeçten sonraki iyelikli baş",adj
            if current in owned:
                return "Yakın tamlanan korunuyor",[current]
    return "",[]


def inspect(seq,i,code,base,dar,shape,narrow,allowed):
    if dar==base:
        if narrow!=shape or shape!=dar:
            raise ValueError("P524 sabit kapsam")
        return dict(ortak=narrow)
    unit=seq[i]
    choices=parse(unit["keys"])
    by_key={v.key:v for v in choices}
    if (not base or len(shape)!=1 or len(narrow)!=1 or
            not set(base+shape+narrow+dar)<=by_key.keys()):
        raise ValueError("P524 özgün yollar")
    facts=cues(seq,i)
    old=[by_key[k] for k in base]
    reason,options=("",[]) if dar!=shape else propose(
        code,unit["raw"],choices,old,by_key[shape[0]],by_key[narrow[0]],facts)
    decision,rule=resolve(narrow,allowed,reason,options)
    return dict(ortak=decision,rule=rule,cues=facts)
