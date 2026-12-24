"""Yalnız ham bağlam ile özgün aday anahtarlarında rakip yol denetimi."""
from dataclasses import dataclass
from experiments.p453_arac_adi.bag import lower, unpack
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p520_yinelemeli_denetim.bag import CLASH

NOUNS = {"NOUN","PROPN"}
THIRD = {"POSS_3_SING","POSS_3_PLUR"}
SELF = {"POSS_1_SING","POSS_2_SING","POSS_1_PLUR","POSS_2_PLUR"}
FOUR = ("K02.2","K16.2","K15.3","K04.2")
MODES = ("E","dar","genis")


@dataclass(frozen=True)
class PathInfo:
    key: str
    lemma: str
    pos: str
    tags: tuple
    end: str

    def bare(self,raw):
        return self.pos==self.end and not self.tags and lower(self.lemma)==lower(raw)

    def suffix(self,tag):
        return self.tags[-1:]==(tag,)

    def finite(self):
        return self.end=="VERB" and any(t.startswith("TAM_") for t in self.tags) and any(
            t.startswith("AGR_") for t in self.tags)


def parse(keys):
    return [PathInfo(k,*unpack(k)) for k in keys]


def chain(v):
    # Çoğul, iyelik ve hâl tek bir anahtar üzerinde bu sırada bulunmalı.
    if v.pos not in NOUNS or v.end!=v.pos:
        return False
    tags = v.tags
    if tags[:1]==("NUMBER_PL",):
        tags = tags[1:]
    if tags and tags[0].startswith("POSS_"):
        tags = tags[1:]
    if tags and tags[0].startswith("CASE_"):
        tags = tags[1:]
    return not tags


def compatible(v,code):
    if not v.lemma or not v.tags:
        return False
    if code=="K02.2":
        return chain(v) and v.pos=="NOUN"
    if code=="K04.2":
        return chain(v) and v.tags[-1] in THIRD
    if code=="K15.3":
        return v.end=="ADJ" and v.tags[-1] in {"DERIV_SIMILAR_CA","CONV_CASINA"}
    if code=="K16.2" and v.pos=="VERB" and v.end=="ADJ" and "PART_FUT" in v.tags:
        tail=v.tags[v.tags.index("PART_FUT")+1:]
        return not tail or (len(tail)==1 and tail[0].startswith("POSS_"))
    return False


def owner(v):
    return v.end in NOUNS|{"PRON"} and v.suffix("CASE_GEN") and not (
        v.pos=="PRON" and lower(v.lemma) in {"ben","sen","biz","siz"})


def facts(seq,i,j,code):
    def side(n):
        if not adjacent(seq,i,n):
            return []
        return parse(seq[n]["keys"])
    left,right = side(i-1),side(i+1)
    det = any(v.end=="DET" and not v.tags for v in left)
    gen = any(owner(v) for v in left)
    noun = any(v.end in NOUNS for v in right)
    right_verb = any(v.finite() for v in right)
    clear_head = noun and not right_verb
    governed = any(v.end=="PRON" and v.suffix("CASE_ACC") for v in right)
    adverb = any(v.pos==v.end and v.end in {"ADP","ADV"} and not v.tags for v in right)
    nominalized = any(v.pos=="VERB" and v.end=="NOUN" and any(
        t.startswith("VN_") for t in v.tags) for v in right)
    reach = i<j<=i+7 and j<len(seq) and all(adjacent(seq,n,n+1) for n in range(i,j))
    anchor_noun = reach and any(v.end in NOUNS for v in parse(seq[j]["keys"]))
    ok = {"K02.2":j==i-1 and det,"K04.2":j==i-1 and gen,
          "K15.3":j==i+1 and clear_head,"K16.2":anchor_noun}[code]
    return dict(link=ok,det=det,gen=gen,head=clear_head,finite=right_verb,
                pron_acc=governed,adverb=adverb,verbal_noun=nominalized,offset=j-i)


def future_rivals(v,all_paths):
    before = v.tags[:v.tags.index("PART_FUT")]
    after = v.tags[len(before)+1:]
    person = "AGR_"+after[0][5:] if after else "AGR_3_SING"
    finite,nominal = [],[]
    for r in all_paths:
        if r.lemma!=v.lemma or r.pos!="VERB":
            continue
        if r.end=="VERB" and r.tags==before+("TAM_FUT",person):
            finite.append(r)
        if after and r.end=="NOUN" and r.tags==v.tags:
            nominal.append(r)
    return finite,nominal


def evidence(v,all_paths,raw,code,f):
    """2 güçlü, 1 karşılaştırma, 0 eski öneriyi sürdür. Kanıtlar toplanıp puanlanmaz."""
    def rule(level,why,choices=()):
        return dict(key=v.key,level=level,why=why,options=sorted({x.key for x in choices}))
    if not compatible(v,code):
        return rule(1,"dalın kök türü veya zinciri açık")
    if not f["link"]:
        return rule(1,"kesintisiz bağ doğrulanamadı")
    bare=[r for r in all_paths if r.bare(raw) and lower(r.lemma)!=lower(v.lemma)]
    common=[r for r in bare if r.pos=="NOUN"]
    modifier=[r for r in bare if r.pos in {"ADJ","DET"}]
    if code=="K02.2":
        if common and len(v.tags)==1 and v.tags[0] in SELF and not f["gen"]:
            return rule(2,"belirleyici ve eksiz tür adı, kişi dayanağı yok",common)
        if f["head"] and modifier:
            return rule(1,"belirleyiciden sonra niteleyici ve ad",modifier)
        if common and len(v.tags)==1:
            return rule(1,"eksiz tür adı ve tek çekim rakip",common)
    elif code=="K04.2":
        if f["head"] and modifier:
            return rule(2,"tamlayan ile ad arasındaki eksiz niteleyici",modifier)
        acc=[r for r in all_paths if r.end=="NOUN" and r.tags[-2:]==("POSS_3_SING","CASE_ACC")
             and lower(v.lemma) in {lower(r.lemma)+u for u in ("ın","in","un","ün")}]
        if acc:
            return rule(1,"kısa kökte iyelik ve belirtme",acc)
        same=[r for r in all_paths if r.lemma==v.lemma and r.pos==v.pos and r.end==v.end
              and r.tags==v.tags[:-1]+("CASE_ACC",)]
        if same and f["finite"] and not f["head"]:
            return rule(1,"yüklem önünde yalın iyelik ile belirtme yarışıyor")
    elif code=="K15.3":
        lexical=[r for r in bare if r.pos in {"ADV","ADP","NOUN","ADJ"}]
        if lexical:
            strong=v.suffix("DERIV_SIMILAR_CA") or all(r.pos in {"ADV","ADP"} for r in lexical)
            return rule(2 if strong else 1,"eksiz sözlük yolu ve -CA nitelemesi",lexical)
        conv=[r for r in all_paths if r.pos=="VERB" and r.end=="ADV" and r.suffix("CONV_INCA")]
        if conv:
            return rule(1,"zarf-fiil ve -CA nitelemesi",conv)
    elif code=="K16.2":
        finite,nominal=future_rivals(v,all_paths)
        if f["pron_acc"] and finite and f["offset"]==1:
            return rule(2,"aynı gövdede çekimli gelecek ve belirtmeli zamir",finite)
        if f["offset"]==1 and nominal and (f["verbal_noun"] or f["adverb"]):
            return rule(1,"iyelikli gelecek ve adlaşma olasılığı",nominal)
        if f["offset"]==1 and finite and (f["adverb"] or f["finite"]):
            return rule(1,"sağ başın zarf, ilgeç veya fiil rakibi",finite)
    return rule(0,"değişiklik için ek dayanak yok")


def choose(base,evidence_rows,allowed,threshold):
    # Birden çok eski yolun tamamı aynı tek rakibe işaret etmedikçe tekilleştirme.
    if tuple(base)==CLASH or not base:
        return list(base)
    if any(s["level"]<threshold for s in evidence_rows):
        return list(base)
    options={k for s in evidence_rows for k in s["options"]}
    if len(options)==1 and all(s["options"] for s in evidence_rows):
        key=next(iter(options))
        if not allowed or key in allowed:
            return [key]
    # Dar koşul belirsizlikte eski öneriyi korur. Geniş koşulda tek öneri ertelenebilir.
    return [] if threshold==1 and len(base)==1 else list(base)


def inspect(seq,i,j,code,base,supported,allowed):
    all_paths=parse(seq[i]["keys"])
    anchors=facts(seq,i,j,code)
    pool=supported if tuple(base)==CLASH else base
    if not pool or not set(pool)<=set(supported) or not set(supported)<=set(seq[i]["keys"]):
        raise ValueError("Dal ve aday yolu")
    notes=[evidence(v,all_paths,seq[i]["raw"],code,anchors) for v in all_paths if v.key in pool]
    if len(notes)!=len(pool):
        raise ValueError("Yinelenen aday")
    return dict(branch=code,anchor=seq[j]["address"],facts=anchors,notes=notes,
                dar=choose(base,notes,allowed,2),genis=choose(base,notes,allowed,1))
