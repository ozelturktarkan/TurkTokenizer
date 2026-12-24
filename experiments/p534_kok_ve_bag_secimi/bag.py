"""P534. Donmuş P21 yollarında ad, türetme ve sağ bağ kanıtı."""
from collections import defaultdict
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain, THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p533_kok_tur_ve_hal.bag import nominal_clause

BASE="ekli33"
REFERENCES=(BASE,"ek32","ek33")
NEW=("kok34","bag34","dar34","ek34")
MODES=REFERENCES+NEW


def witnesses(lex):
    """Bağımsız yazımlarda doğrudan fiil çekimi ve yalın türler. Sıklıklar oy vermez."""
    predicate=defaultdict(set)
    plain=defaultdict(set)
    for raw,keys in lex.items():
        roots=set()
        for v in parse(keys):
            root=lower(v.lemma)
            if v.bare(raw):
                plain[root].add(v.pos)
            if (v.pos=="VERB" and v.finite() and len(v.tags)==2 and
                    v.tags[0].startswith("TAM_") and v.tags[0] not in {"TAM_IMP","TAM_AOR"}):
                roots.add(root)
        if len(roots)==1:
            predicate[next(iter(roots))].add(lower(raw))
    return predicate,plain


def right_info(seq,i,f):
    """Karar için fiilimsinin türünü ve aynı sözcüğün yalın ad çekimlerini ayır."""
    right=list(window(seq,i,1,2))
    left=list(window(seq,i,-1,2))
    j=int(f["through"] and not f["clause"])
    word,paths=right[j] if len(right)>j else ("",[])
    clauses=[v for v in paths if nominal_clause(v)]
    forms={t for v in clauses for k,t in enumerate(v.tags[:-1])
           if t.startswith(("VN_","PART_")) and v.tags[k+1] in THIRD}
    direct=sorted({v.lemma for v in paths if chain(v)})
    # İyelik ve dış hâl aynı ad-fiil adayında olmalı.
    marked=any(v.tags[k]=="VN_MA" and v.tags[k+1] in THIRD and
               v.tags[k+2] in {"CASE_ACC","CASE_DAT"} for v in clauses
               for k in range(len(v.tags)-2))
    negative=any(t=="PART_DIK" and v.tags[k+1] in THIRD and "POLARITY_NEG" in v.tags[:k]
                 for v in clauses for k,t in enumerate(v.tags[:-1]))
    lw=lower(left[0][0]) if left else ""
    prev=lower(left[1][0]) if len(left)>1 else ""
    return dict(right=word,offset=j+1 if word else 0,forms=sorted(forms),direct=direct,
                marked=marked,negative=negative,
                contrast=lw=="bir" and prev in {"diğer","başka","öteki"},
                before=lw,
                quantified=lw=="çok" and prev in {"pek","bir","daha"})


def root_check(base,derived,f,ctx,support,index,raw):
    """Eski ada dönüş için iki ayrı biçimbilimsel ipucu ara."""
    predicate,plain=index
    stem=lower(derived.lemma)
    forms=len(predicate.get(stem,set())-{lower(raw)})
    homonym="NOUN" in plain.get(stem,()) or support.get(stem,0)>=2
    reason="Ekli kök korundu"
    level=0
    if base.key!=derived.key and derived.finite() and "TAM_AOR" in derived.tags:
        if base.tags==("NUMBER_PL",) and f["base_forms"]>=2 and not f["left_object"]:
            level=2 if forms<2 else 1
            reason="Çoğul adın çekim desteği ve zayıf yüklem bağı"
    elif base.key!=derived.key and derived.tags:
        first=derived.tags[0]
        if first=="VN_IS" and ctx["contrast"] and base.suffix("CASE_INS"):
            level,reason=2,"Karşılaştırmalı belirleyici ve araç hâli"
        elif first in {"VN_IS","VN_MA"} and not f["left_object"] and not f["owner"]:
            if not forms and f["base_forms"]>=2:
                level=2 if f["base_forms"]>=4 else 1
                reason="Doğrudan fiil çekimi bulunmayan yerleşik ad adayı"
            elif first=="VN_MA" and forms<2 and f["base_forms"]>=5 and f["predicate"]:
                level,reason=1,"Yüklem önünde güçlü ad çekimi ve sınırlı fiil kanıtı"
        elif first=="A_NESS" and f["base_forms"]>=3 and not f["degree"]:
            if homonym and not f["left_object"] and not f["adjective"]:
                level=2 if f["base_forms"]>=5 and support.get(stem,0)>=3 else 1
                reason="Türetim kökünde ad rakibi ve yerleşik adın çekimleri"
    return dict(level=level,reason=reason,verb_forms=forms,stem_noun=homonym,
                stem_forms=support.get(stem,0),base_forms=f["base_forms"])


def link_check(base,vote,f,c):
    """Tek yolun kuralı karşılaması yetmez. Rakip okumaları komşuda da değerlendir."""
    v,=parse([vote["key"]])
    mode=vote["mode"]
    if mode=="hal33":
        forms=set(c["forms"])
        if not f["owner"] or f["linker"] or f["left_linker"] or f["becoming"]:
            return 0,"Açık tamlayan bağı yok"
        if not (f["clause"] or f["through"]):
            return 0,"Fiilimsi yok"
        if "VN_MA" in forms:
            if c["marked"] and not f["through"]:
                return 2,"İyelik ve dış hâl taşıyan eylem adı"
            if not c["direct"] and not f["through"]:
                return 1,"Doğrudan ad rakibi olmayan eylem adı"
        if "PART_DIK" in forms and c["negative"] and not c["direct"] and not f["through"]:
            return 1,"Olumsuz sıfat-fiil ve tamlayan"
        return 0,"Fiilimsi bağı zayıf veya sağda ad rakibi var"
    if mode=="eksiz33" or (mode=="tur33" and not v.tags):
        if v.pos=="NOUN" and f["compound"]:
            if f["full_forms"]>=2 and (f["det"] or f["full_forms"]>=f["base_forms"]):
                return 2,"Çekim desteği olan eksiz ad ve iyelikli baş"
            if not f["full_forms"] and f["base_forms"]>=2:
                return 0,"İç çekimli adın desteği daha güçlü"
            return (1 if f["det"] else 0),"Belirleyici ve iyelikli baş"
        if v.pos=="ADJ":
            if f["det"] and f["head"] and (base.suffix("CASE_DAT") or not f["base_forms"]):
                return 2,"Belirleyiciden sonra sıfat ve ad"
            if f["becoming"] and not f["postpositional"] and f["base_forms"]<3:
                return 1,"Ol- önünde sıfat olasılığı"
            if f["head"] and base.suffix("CASE_DAT") and not f["owner"]:
                return 1,"Yönelme okumasına rakip ön sıfat"
            return 0,"Sıfatı destekleyen öbek yok"
        if v.pos=="ADV" and f["next_pronoun"]:
            return 1,"Zamir önünde zarf"
        if v.pos=="NOUN" and f["det"] and f["full_forms"]>f["base_forms"]:
            return 1,"Yalın adın çekim çeşitliliği"
    if mode=="tur33":
        if v.tags==("VN_MA",) and f["det"] and not f["left_gen"]:
            return 2,"Belirleyici ve eylem adı"
        if v.tags[:1]==("ZERO_NOUN",):
            if f["degree"] and not c["quantified"] and not f["head"]:
                if "NUMBER_PL" in v.tags:
                    return (1 if f["end_of_sentence"] and f["base_forms"]<4 else 0),"Çoğulda derece ve nicelik ayrımı"
                if v.suffix("CASE_LOC") or v.suffix("CASE_DAT"):
                    return (2 if f["base_forms"]<=3 else 1),"Derece ile hâlli adlaşmış sıfat"
            if f["owner"] and (f["postpositional"] or (not f["base_forms"] and f["end_of_sentence"])):
                return 1,"Tamlayan ile adlaşmış niteleyici"
        if v.pos=="PRON" and f["predicate"]:
            return 2,"Yüklemle uyumlu kişi zamiri"
    return 0,"Ek bağımsız kanıt yok"


def resolve(old,stem,root,links,mode):
    """Kök denetimini ve bağ denetimini birlikte veya ayrı uygula."""
    threshold=2 if mode=="dar34" else 1
    revert=mode!="bag34" and root["level"]>=threshold
    fallback=old if revert else stem
    options=[] if mode=="kok34" else [x for x in links if x["level"]>=threshold]
    # Bağımsız ekli kök kararıyla çelişen bağ, aynı anda kök ve hâl değiştiremez.
    blocked=stem!=old and not revert and bool(options)
    top=max((x["level"] for x in options),default=0)
    best=[x for x in options if x["level"]==top]
    tied=len({x["key"] for x in best})>1
    if blocked or tied or not best:
        why=("Kök kanıtı korunuyor" if blocked else "Eşit kanıt" if tied else
             root["reason"] if revert else "Önceki seçim")
        return fallback,dict(reason=why,level=root["level"] if revert else 0,tied=tied,blocked=blocked)
    return [best[0]["key"]],dict(reason=best[0]["reason"],level=top,tied=False,blocked=False)


def decide(seq,i,old,stem,previous,support,index):
    base,derived=parse(old+stem)
    f=previous["signals"]
    ctx=right_info(seq,i,f)
    root=root_check(base,derived,f,ctx,support,index,seq[i]["raw"])
    links=[]
    for z in previous["votes"]:
        if z["mode"]=="ekli33":
            continue
        level,reason=link_check(base,z,f,ctx)
        links.append(dict(key=z["key"],mode=z["mode"],level=level,reason=reason))
    result={}
    rules={}
    for mode in NEW:
        result[mode],rules[mode]=resolve(old,stem,root,links,mode)
    result.update(rule34=rules,facts34=dict(context=ctx,root=root,links=links))
    return result
