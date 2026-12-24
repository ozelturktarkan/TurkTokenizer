"""P525 · Karar işlevlerine kaynak etiketi, kayıt adresi veya seçici tercihi verilmez."""
from collections import defaultdict
import json
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import parse, future_rivals, compatible, NOUNS, THIRD
from experiments.p522_dar_baglam_denetimi.bag import BOUNDARY, DEGREE, resolve

MODES=("ortak","genis","dar25","ek25")
INFLECTIONS={"NUMBER_PL","CASE_GEN","CASE_ACC","CASE_DAT","CASE_LOC","CASE_ABL","CASE_INS"}
PERSONAL={"ben","sen","biz","siz","o","bu","şu","ne","kim"}


def paradigms(lex):
    """TRAIN yazımlarında bir doğrudan ad çekimine tek kök karşılık geliyorsa ek türünü say."""
    inventory=defaultdict(set)
    for keys in lex.values():
        lemmas=defaultdict(set)
        for k in keys:
            if '"NOUN"' not in k or ('"CASE_' not in k and '"NUMBER_PL"' not in k):
                continue
            root,pos,suffixes,end=json.loads(k)
            if pos==end=="NOUN" and len(suffixes)==1 and suffixes[0][0] in INFLECTIONS:
                lemmas[suffixes[0][0]].add(lower(root))
        for tag,roots in lemmas.items():
            if len(roots)==1:
                inventory[next(iter(roots))].add(tag)
    return {root:len(tags) for root,tags in inventory.items()}


def features(seq,i,current,support,facts):
    def window(step,limit):
        for size in range(1,limit+1):
            j=i+step*size
            if not adjacent(seq,j-step,j):
                break
            w=lower(seq[j]["raw"])
            if w in BOUNDARY:
                break
            yield w,parse(seq[j]["keys"])
    left=next(window(-1,1),("",[]))
    right=list(window(1,3))
    (w,a),(w2,b),(_,c)=(right+[("",[])]*3)[:3]
    def full(v):
        return v.finite() and "TAM_IMP" not in v.tags
    def nominal(v):
        return v.pos in NOUNS and v.end==v.pos
    def owned(v):
        t=v.tags[:-1] if v.tags and v.tags[-1].startswith("CASE_") else v.tags
        return nominal(v) and bool(t) and t[-1] in THIRD
    def verb(v):
        return v.pos=="VERB" and (v.finite() or any(
            t.startswith(("VN_","INF_","PART_","CONV_")) for t in v.tags))
    bare_head=any(nominal(v) and v.bare(w) for v in a)
    return dict(link=facts["link"],offset=facts["offset"],det=facts["det"],gen=facts["gen"],
        left_adp=any(v.pos=="ADP" and v.bare(left[0]) for v in left[1]),
        degree=left[0] in DEGREE,head=any(nominal(v) for v in a),bare_head=bare_head,
        owned=any(owned(v) for v in a),second=any(nominal(v) for v in b),
        det_head=any(v.pos=="DET" and v.bare(w) for v in a) and any(nominal(v) for v in b),
        finite=any(full(v) for v in a),near_verb=any(verb(v) for v in a+b+c),
        verbal=any(v.pos=="VERB" and v.end=="NOUN" and
                   any(t.startswith(("VN_","INF_")) for t in v.tags) for v in a),
        adp=any(v.pos=="ADP" and v.bare(w) for v in a),
        adv=any(v.pos=="ADV" and v.bare(w) for v in a),
        question=w in {"mi","mı","mu","mü"}, reported=w in {"diye","dedi","diyor","demiş"},
        follow=w, next_word=w2, prev=left[0],
        source_forms=support.get(lower(current.lemma),0),surface_forms=support.get(lower(seq[i]["raw"]),0))


def noun_case(cur,all_paths,bare,f):
    if not (f["link"] and f["det"]) or f["gen"]:
        return 0,"",[]
    pron=[v for v in all_paths if v.pos==v.end=="PRON" and v.lemma in PERSONAL and
          v.tags==cur.tags and v.tags in {("NUMBER_PL",),("CASE_DAT",),("CASE_ACC",)}]
    if pron:
        return 2,"Belirleyici sonrası zamir çekimi",pron
    nouns=[v for v in bare if v.pos=="NOUN"]
    adj=[v for v in bare if v.pos=="ADJ"]
    if cur.tags==("CASE_INS",) and f["degree"] and adj and not nouns:
        return 2,"Derece sözü ve eksiz sıfat",adj
    if adj and not nouns and (f["head"] or f["det_head"]) and not f["finite"]:
        return 2,"Ad önündeki tek eksiz sıfat",adj
    if nouns and cur.tags[-1] in {"CASE_DAT","CASE_LOC","CASE_EQU"}:
        simple=len(cur.tags)==1
        person=len(cur.tags)==2 and cur.tags[0].startswith("POSS_")
        if simple or person:
            n,m=f["surface_forms"],f["source_forms"]
            if n>=3 and n>=m+2:
                return 2,"Eksiz adın farklı çekimleri daha yaygın",nouns
            if (n>m or (not m and f["owned"])) and not f["adp"]:
                return 1,"Eksiz ada sınırlı çekim veya tamlama desteği",nouns
    if not nouns and cur.tags[-1]=="CASE_DAT" and f["owned"]:
        nominal=[v for v in all_paths if v.pos=="VERB" and v.end=="NOUN" and v.tags==("VN_MA",)]
        if nominal:
            return 1,"İyelikli baş önünde eylem adı",nominal
    return 0,"",[]


def future(cur,all_paths,f):
    finite,nominal=future_rivals(cur,all_paths)
    if not f["link"] or not f["follow"]:
        return 0,"",[]
    if nominal and f["follow"] in {"hakkında","için","gibi","üzere","konusunda"} and (f["adv"] or f["adp"]):
        return 2,"İyelikli gelecek ve ilgeç",nominal
    if finite and (f["question"] or f["reported"]):
        return 2,"Soru veya aktarım öncesi çekimli gelecek",finite
    if f["det_head"] or f["owned"] or f["follow"] in {"kadar","olan","bir","en"}:
        return 0,"Ad öbeği veya derece rakibi",[]
    if f["offset"]==1:
        if nominal and f["verbal"] and not f["bare_head"]:
            return 1,"Eylem adı öncesinde adlaşmış gelecek",nominal
        if finite and f["finite"] and not f["bare_head"] and not f["verbal"]:
            return 1,"Sağda yalın baş yerine çekim rakibi",finite
    if finite and f["adv"] and not f["bare_head"] and not f["second"] and not f["adp"]:
        return 1,"Bağımsız zarf öncesinde gelecek",finite
    return 0,"",[]


def owner_case(cur,all_paths,bare,f):
    if not f["link"] or not f["gen"]:
        return 0,"",[]
    pron=[v for v in all_paths if v.pos==v.end=="PRON" and v.tags==("CASE_ACC",)
          and v.lemma in PERSONAL]
    if pron and f["near_verb"]:
        return 2,"Eylem yakınında belirtmeli zamir",pron
    total=[v for v in all_paths if v.pos==v.end=="PRON" and v.tags==("NUMBER_PL","POSS_3_PLUR")]
    if total and not f["left_adp"]:
        return 2,"Tamlayanla çoğul iyelikli zamir",total
    det=[v for v in bare if v.pos=="DET"]
    adj=[v for v in bare if v.pos=="ADJ"]
    if det and (f["head"] or f["second"]):
        return 2,"İyelik yerine ad önünde belirleyici",det
    if adj and (f["det_head"] or f["owned"]):
        return 2,"Sıfatın sağında tamlanan veya belirleyicili ad",adj
    if adj and f["head"] and not f["verbal"]:
        return 1,"Ad başı önünde eksiz sıfat",adj
    if f["left_adp"] and f["near_verb"] and not f["owned"] and not f["det_head"]:
        acc=[v for v in all_paths if v.lemma==cur.lemma and v.pos==v.end==cur.pos
             and v.tags==cur.tags[:-1]+("CASE_ACC",)]
        if acc:
            return 1,"İlgeç rakibiyle nesne olasılığı",acc
    return 0,"",[]


def ca_form(cur,all_paths,bare,f,raw):
    if cur.tags==("DERIV_SIMILAR_CA",):
        if cur.pos=="PRON":
            return 2,"Zamir ve eşitlik hâli",[v for v in all_paths if v.pos==v.end=="PRON"
                    and v.lemma==cur.lemma and v.tags==("CASE_EQU",)]
        if cur.pos=="PROPN" and raw[:1].isupper():
            proper=[v for v in bare if v.pos=="PROPN"]
            if proper:
                return 2,"Eksiz özel ad",proper
        if cur.pos=="NOUN":
            conv=[v for v in all_paths if v.pos=="VERB" and v.end=="ADV" and v.tags==("CONV_INCA",)]
            if conv and not bare and f["follow"]:
                return 2,"Ad gövdesiyle yarışan -ınca zarf-fiili",conv
            common=[v for v in bare if v.pos=="NOUN"]
            if common and (f["surface_forms"]>=2 or f["owned"]):
                return 2,"Eksiz adın çekim veya tamlama desteği",common
            post=[v for v in bare if v.pos=="ADP"]
            if post:
                return 2,"Eksiz ilgeç",post
            other=[v for v in bare if v.pos in {"NUM","ADJ","NOUN"}]
            if other:
                return 1,"-CA yerine eksiz ad, sıfat veya sayı",other
            equal=[v for v in all_paths if v.pos==v.end=="NOUN" and v.lemma==cur.lemma and v.tags==("CASE_EQU",)]
            if equal and not conv and not bare:
                return 1,"Ad tabanında eşitlik hâli",equal
    if cur.pos=="ADJ" and cur.tags==("CONV_CASINA",) and cur.lemma[-1:] in set("aeıioöuü") and cur.lemma not in DEGREE:
        adv=[v for v in bare if v.pos=="ADV"]
        if adv:
            return 2,"Ünlü sonlu tabanla yarışan eksiz zarf",adv
        adj=[v for v in bare if v.pos=="ADJ"]
        if adj and f["head"]:
            return 1,"Eksiz sıfat ve ad",adj
    return 0,"",[]


def inspect(seq,i,code,base,allowed,support,facts):
    paths=parse(seq[i]["keys"])
    if len(base)!=1 or base[0] not in seq[i]["keys"]:
        raise ValueError("P525 tek aday alanı")
    cur=next(v for v in paths if v.key==base[0])
    raw=seq[i]["raw"]
    f=features(seq,i,cur,support,facts)
    bare=[v for v in paths if v.bare(raw) and lower(v.lemma)!=lower(cur.lemma)]
    if not compatible(cur,code):
        level,reason,options=0,"Dalın kök veya ek zinciri belirsiz",[]
    elif code=="K02.2":
        level,reason,options=noun_case(cur,paths,bare,f)
    elif code=="K16.2":
        level,reason,options=future(cur,paths,f)
    elif code=="K04.2":
        level,reason,options=owner_case(cur,paths,bare,f)
    else:
        level,reason,options=ca_form(cur,paths,bare,f,raw)
    chosen,rule=resolve(base,allowed,reason or "Yeterli dayanak yok",options)
    rule.update(level=level)
    return dict(dar25=chosen if level==2 else base,ek25=chosen,rule25=rule,facts25=f)
