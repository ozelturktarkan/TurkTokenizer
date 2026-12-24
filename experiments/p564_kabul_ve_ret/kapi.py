"""Sadece ham metin, kayıtlı adaylar, eski kararlar ve donmuş P21 sıklıkları."""
from dataclasses import dataclass
from experiments.p546_ortak_baglam.baglam import Word,path,decide

@dataclass(frozen=True)
class Vote:
    key: str | None
    ids: tuple
    route: str
    reason: str

    @classmethod
    def from_span(cls,s):
        return cls(s["chosen"],tuple(s["chosen_ids"] or ()),s["route"],s["reason"])

    def backs(self,base):
        return bool(self.route=="MORPH" and self.key==base.key and self.ids and self.ids==base.ids)

@dataclass(frozen=True)
class Context:
    raw: str
    keys: tuple
    ready: bool
    left: tuple
    right: tuple
    prev: object
    next: object
    base: Vote
    pair: tuple

def evidence(ctx,freq):
    b=ctx.base
    p=path(b.key)
    alternatives=[path(k) for k in ctx.keys if k!=b.key]
    shadow=decide(ctx.raw,ctx.left,ctx.right,b.key,ctx.keys)
    picked=shadow["proposal"]
    hits=freq["words"].get(ctx.raw,{})
    count=hits.get(b.key,0)
    competing=sum(hits.values())-count
    left=ctx.left[0] if ctx.left else Word("")
    right=ctx.right[0] if ctx.right else Word("")
    nxt,prior=ctx.next,ctx.prev
    tags=p.tags
    f=dict(observed=count,other=competing,path_count=freq["paths"].get(b.key,0),
           support=sum(x.backs(b) for x in ctx.pair),
           consensus=all(x.key==b.key and x.ids==b.ids for x in ctx.pair),
           different=[x.key for x in ctx.pair if x.key and x.key!=b.key],
           shadow=picked,shadow_reason=shadow["reason"],shadow_rule="",
           link=shadow["facts"]["head_distance"],confirm="",warn="",block="")
    if picked!=b.key:
        f["shadow_rule"]=next(x["rule"] for x in shadow["links"] if x["key"]==picked)
    # Geniş zaman, sıfat-fiil ve çekim aynı kök üzerinde karşılaştırılır.
    explicit=bool(nxt and nxt.end in ("NOUN","PROPN") and (nxt.tags or
                  all(q.end in ("NOUN","PROPN") for q in right.paths)))
    if p.end=="ADV":
        if (prior and "CASE_ABL" in prior.tags) or left.has("CASE_ABL") and any(
                q.end=="ADP" for q in alternatives):
            f["block"]="ayrılma ve ilgeç"
        elif nxt and nxt.end in ("VERB","ADV","ADJ") and not (
              nxt.end=="ADJ" and any(q.end=="DET" for q in alternatives) and
              len(ctx.right)>1 and ctx.right[1].nominal() and right.nominal()):
            f["confirm"]="zarf ve sağ yüklem ya da niteleyici"
        else:
            f["block"]="zarfın sağ bağı eksik"
    elif p.end=="CONJ":
        if right.form in {"da","de"} and left.raw and left.raw[-1].isalpha():
            f["confirm"]="bağlaç ve ekleyici"
        else:
            f["block"]="bağlaç kanıtı eksik"
    elif p.end=="ADP":
        f["block"]="ilgeç istemi açık"
    elif p.end=="INTJ":
        if (not left.raw or not left.paths) and right.raw[:1].isupper():
            f["confirm"]="ünlem sınırı"
        else:
            f["block"]="ünlem bağlamı açık"
    elif p.end=="NOUN":
        if "VN_MA" in tags and any(t.startswith("POSS_") or t.startswith("CASE_") for t in tags):
            f["confirm"]="çekimli eylem adı"
        elif p.pos=="NOUN" and ("CASE_LOC" in tags or "CASE_ABL" in tags or "CASE_DAT" in tags):
            f["confirm"]="eğik hâl"
        elif p.pos=="NOUN" and any(t.startswith("POSS_") for t in tags) and (
                left.nominal() or left.has("CASE_GEN") or (prior and prior.end in ("ADJ","DET","PRON"))):
            f["confirm"]="iyelik ve sol öbek"
    elif p.end=="VERB" and any(t.startswith(("TAM_","COP_")) for t in tags):
        if "TAM_IMP" in tags or not any(t.startswith("AGR_") for t in tags):
            f["block"]="emir veya eksik kişi"
        elif not right.raw or right.form in (".",",","?","!","…"):
            f["confirm"]="çekimli fiil ve sağ sınır"
    elif p.end=="ADJ" and explicit:
        f["confirm"]="niteleyici ve sağ ad"

    if p.end=="DET" and any(q.end=="PRON" and q.root==p.root for q in alternatives) and (
            not right.raw or right.form in ("…","...",".","!","?") or
            (nxt and nxt.end=="PRON" and not shadow["facts"]["head"])):
        f["warn"]="başsız belirleyici"
    elif p.end=="VERB" and "TAM_FUT" in tags and "AGR_3_SING" in tags and explicit and any(
            q.root==p.root and q.end=="ADJ" and "PART_FUT" in q.tags and
            q.tags[:-1]==tags[:-2] for q in alternatives):
        f["warn"]="gelecek veya sıfat-fiil"
    elif p.end=="VERB" and any(q.end=="CONJ" for q in alternatives) and any(
            w.form in {"sadece","yalnızca","yalnız"} for w in ctx.left[:5]) and (
                right.form=="," or right.form in {"da","de"}):
        f["warn"]="sınırlama ve karşıtlık"
    elif p.end=="PROPN" and ctx.raw.isupper() and right.raw.isupper() and "'" not in ctx.raw and (
            any(q.end=="ADJ" and q.root==p.root for q in alternatives) and right.nominal()):
        f["warn"]="başlıkta sıfat rakibi"
    elif p.end=="NOUN" and tags==("POSS_3_SING",) and any(q.root==p.root and
            q.tags==("CASE_ACC",) for q in alternatives) and not shadow["facts"]["owner"]:
        paired=left.form in {"ve","veya"} and len(ctx.left)>1 and ctx.left[1].has("CASE_ACC")
        if (paired and right.finite()) or (left.form in {"ve","veya","ile"} and
             nxt and nxt.end=="VERB" and any(t.startswith("CONV_") for t in nxt.tags)):
            f["warn"]="koşut nesne"
    return f

def route(ctx,f):
    """İki önceden sabit politika. Alternatif çözümleme hiçbir zaman kabul edilmez."""
    b=ctx.base
    def hold(why):
        return dict(dar=b.route,baglam=b.route,why=why)
    if not ctx.ready or not b.ids or b.key not in ctx.keys:
        return hold("korunan sınır veya eksik yol")
    if b.route=="MORPH":
        if not all(x.route=="BPE" and x.reason=="P562_BELOW_THRESHOLD" for x in ctx.pair):
            return hold("çift eşik reddi yok")
        alt=f["shadow"]!=b.key
        joint=len(f["different"])==2 and len(set(f["different"]))==1
        if alt and f["shadow"] in f["different"]:
            return dict(dar="BPE",baglam="BPE",why="P546 ve seçici aynı rakipte")
        if f["warn"] or joint or (alt and f["shadow_rule"]=="C") or (
                f["observed"]==0 and f["other"] and f["different"]):
            return dict(dar="MORPH",baglam="BPE",why=f["warn"] or
                        ("ortak rakip" if joint else "rakip ve destek"))
        return hold("ret için bağımsız kanıt yok")
    if b.reason!="P180_BPE":
        return hold("eski engel korunuyor")
    if not f["support"]:
        return hold("kabul edilen aynı fiziksel yol yok")
    if not f["consensus"] or f["shadow"]!=b.key or f["warn"]:
        return hold("rakip öneri")
    if not ctx.raw.isalpha() or len(ctx.raw)<2 or ctx.raw.isupper():
        return hold("yazım riski")
    if f["block"]:
        return hold(f["block"])
    dominant=f["observed"]>f["other"]
    if f["other"] and not dominant and not (f["observed"] and f["confirm"]=="bağlaç ve ekleyici"):
        return hold("sıklıkta rakip")
    p=path(b.key)
    if f["confirm"] and dominant:
        return dict(dar="MORPH",baglam="MORPH",why=f["confirm"])
    if f["support"]==2 and dominant and not f["other"] and p.end=="NOUN":
        return dict(dar="MORPH",baglam="MORPH",why="iki kabul ve tek gözlenen ad yolu")
    if (f["confirm"] and (f["observed"] or f["support"]==2 or
            (p.pos=="NOUN" and p.end in ("NOUN","VERB") and not f["other"]))) or (
            dominant and f["support"]==2 and p.end in ("NOUN","ADJ")):
        return dict(dar="BPE",baglam="MORPH",why=f["confirm"] or "iki kabul ve baskın yol")
    return hold("ek destek yetersiz")

def decide_slot(ctx,freq):
    if not ctx.ready or not ctx.base.ids or ctx.base.key not in ctx.keys:
        return dict(route(ctx,{}),shadow=ctx.base.key,shadow_reason="unavailable")
    f=evidence(ctx,freq)
    return dict(route(ctx,f),**f)
