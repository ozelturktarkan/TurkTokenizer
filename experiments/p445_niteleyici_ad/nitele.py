"""Tek bir baş araması, iki koşullu P416 dalı. Etiket veya beklenen adres almaz."""
from experiments.p417_baglam_isaretleri_archive.gozlem import endings, _parse, _common

MODES=("near","phrase","strict","joint")
LABELS=("Hemen sağdaki ad","Öbek","Bağlam ve ortak biçim","Bağlam ve aday yolu")
CA="ca_bicimi"
FUT="gelecek_sifat_fiili"
LINK="nitelik_ada_bagli"


def properties(token):
    attrs=set()
    for k in token["keys"]:
        _,root,seq,end=_parse(k)
        if end in ("NOUN","PROPN") and not any(a.startswith(("PART_","VN_","CONV_")) for a in seq):
            attrs.add("noun")
            if not seq:
                attrs.add("bare")
        if end=="CONJ":
            attrs.add("conj")
        if end=="DET" and not seq:
            attrs.add("det")
        if end=="NUM" and not seq:
            attrs.add("num")
        if end=="ADJ" and "FOR" in seq:
            attrs.add("measure")
        if end=="ADJ" and "PART_FUT" in seq:
            attrs.add("adj_fut")
        if end=="ADJ" and "PART_AN" in seq:
            attrs.add("adj_an")
        if end=="VERB" and seq and seq[-1].startswith("AGR_"):
            attrs.add("finite")
        if root=="PART":
            attrs.add("particle")
    return attrs


def cues(unit):
    keys=unit["keys"]
    if not keys:
        return None
    paths=[_parse(k) for k in keys]
    ca=CA in endings(unit["raw"]) and any(set(chain) & {
        "CONV_CASINA","DERIV_SIMILAR_CA","DERIV_MANNER_CA","CASE_EQU"} for _,_,chain,_ in paths)
    # Bu ikinci tanık yalnız alternatif kolda kullanılır. Bir başka yoldan ADJ ödünç alma.
    part=[k for k,(_,_,chain,end) in zip(keys,paths) if end=="ADJ" and
          "PART_FUT" in chain and "TAM_FUT" not in chain]
    future=bool(part) or any("TAM_FUT" in chain for _,_,chain,_ in paths)
    if not ca and not future:
        return None
    return dict(ca=ca,future=future,part=part,common=FUT in _common(paths),
                manner=[k for k,(_,_,chain,end) in zip(keys,paths)
                        if end=="ADV" and "DERIV_MANNER_CA" in chain],
                finite=[k for k,(_,_,chain,end) in zip(keys,paths)
                        if end=="VERB" and "TAM_FUT" in chain])


def locate(tokens,attrs,i,signals):
    n=len(tokens)
    def has(j,role):
        return 0<=j<n and role in attrs[j]
    def mark(j,s):
        return 0<=j<n and tokens[j]["state"]=="mark" and tokens[j]["raw"]==s
    def amount(j):
        # Sayı tek, bölünmemiş bir yüzey tanığıdır. P21 yolu veya sayı etiketi üretilmez.
        if j>=n or tokens[j]["state"]!="number" or not tokens[j]["raw"].isdecimal():
            return None
        j+=1
        while has(j,"num") and not has(j,"det"):
            j+=1
        if has(j,"measure") and has(j+1,"det") and has(j+2,"noun"):
            return j+2
        return None
    j=i+1
    near=j if has(j,"noun") else None
    phrase=near
    cue="adjacent" if near is not None else "no_head"
    if has(j,"det") and has(j+1,"noun"):
        phrase,cue=j+1,"determiner"
    # Yalnız tam ve eşlenmiş alternatif parantezi. Genel noktalama atlama yok.
    if (signals["part"] and has(i-3,"adj_fut") and mark(i-2,"(") and has(i-1,"conj")
            and mark(j,")") and has(j+1,"det") and has(j+2,"noun")):
        phrase,cue=j+2,"parallel"
    value=amount(j+1 if has(j,"bare") else j)
    if value is not None:
        phrase,cue=value,"amount"
    head=phrase
    guards=[]
    if j>=n:
        guards.append("end")
    elif has(j,"particle") and mark(j+1,"?"):
        guards.append("question")
        head=None
    elif (i>0 and tokens[i-1]["raw"].isupper() and tokens[i]["raw"].isupper()
          and tokens[j]["raw"].istitle()):
        guards.append("title")
        head=None
    if j<n and tokens[j]["state"]=="word" and not tokens[j]["keys"]:
        guards.append("neighbor_missing")
    if signals["manner"] and phrase==j and has(j,"bare"):
        if has(j+1,"finite"):
            # Yalın ad + çekimli eylem. Tarz ve ad nitelemesi arasında karar verme.
            guards.append("manner_or_modifier")
            head=None
        elif has(j+1,"adj_an"):
            guards.append("participle_alternative")
    return dict(near=near,phrase=phrase,head=head,cue=cue,guards=guards)


def compare(rules,units,attrs,i,signal):
    word=units[i]
    loc=locate(units,attrs,i,signal)
    result={}
    for mode in MODES:
        head=loc.get(mode,loc["head"])
        evidence=[]
        if signal["ca"]:
            evidence.append(CA)
        if signal["common"] or (mode!="strict" and signal["part"]):
            evidence.append(FUT)
        if head is not None:
            evidence.append(LINK)
        trial=rules.review(word["address"],word["keys"],evidence,source="P445 geliştirme")
        branches=[v["code"] for v in trial["branches"]]
        if not set(branches)<={"K15.3","K16.2"} or trial["applied"]:
            raise ValueError("Dal kapsamı")
        compatible=sorted(trial["compatible"])
        # Etkin dal yok, çelişki veya boş kesişim varsa tüm yollar kalsın.
        kept=compatible or word["keys"]
        if mode in ("strict","joint") and "participle_alternative" in loc["guards"]:
            kept=sorted(set(kept)|set(signal["manner"]))
        result[mode]=dict(head=head,flags=evidence,branches=branches,status=trial["status"],
                          compatible=compatible,kept=kept,linked=head if compatible else None)
    return dict(index=i,signals=signal,location=loc,modes=result,applied=False)


def scan_units(rules,units):
    attrs=[properties(u) for u in units]
    return [compare(rules,units,attrs,i,entry) for i,u in enumerate(units) if (entry:=cues(u))]
