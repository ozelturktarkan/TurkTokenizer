"""P442 · Aday anahtarlarından gözlem. Konum, yüzey, kaynak ve beklenti almaz."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import PERSON, THIRD, lower, reading

LEVELS=("direct","modifier","compound")
MODES=(*LEVELS,"person")


def owner(key):
    lemma,start,seq,end=_parse(key)
    if start==end=="PRON" and seq==("CASE_GEN",):
        person=PERSON.get(lower(lemma))
        if person and person not in THIRD:
            return person
    return None


def nominal(key):
    lemma,start,seq,end=_parse(key)
    if end!="NOUN":
        return None
    # Ayrı türetim katmanlarındaki iyelik ya da hâli başa taşıma.
    r=reading(key)
    case=seq[-1] if seq and seq[-1].startswith("CASE_") else "NONE"
    return dict(key=key,lemma=lemma,root=start,person=r.possessive,case=case,embedded=r.embedded)


def gap(keys):
    flags=set()
    for key in keys:
        _,_,seq,end=_parse(key)
        r=reading(key)
        if r.possessive or r.owners or r.embedded:
            flags.add("inner")
        elif end in {"VERB","CONJ","ADP","INTJ"}:
            flags.add("boundary")
        elif r.modifier=="simple":
            flags.add("modifier")
        elif not seq and end in {"NOUN","PROPN"}:
            flags.add("compound")
        else:
            flags.add("unknown")
    return sorted(flags)


def scope(between):
    flags=[gap(keys) for keys in between]
    if not flags:
        return "direct",flags
    if any(not v or {"boundary","inner","unknown"} & set(v) for v in flags):
        return "uncertain",flags
    # Açık bir niteleyici okumasıyla yarışan yalın adı da izde sakla.
    if all("modifier" in v for v in flags):
        return "modifier",flags
    return "compound",flags


def predicates(keys):
    kinds=set()
    for key in keys:
        _,_,seq,end=_parse(key)
        if end=="VERB" and seq and seq[-1].startswith("AGR_"):
            kinds.add("copula" if any(e.startswith("COP_") for e in seq) else "finite")
        elif any(e.startswith(("CONV_","PART_","VN_")) or e=="INF_MAK" for e in seq):
            kinds.add("nonfinite")
        else:
            kinds.add("other")
    return sorted(kinds)


def inspect(left,head,between,following,before):
    """İki uç ve kesintisiz yakın çevre. Başka bir başın kişisini ödünç alma."""
    owners={k:owner(k) for k in sorted(set(left)) if owner(k)}
    target=set(owners.values())
    heads=[v for k in sorted(set(head)) if (v:=nominal(k))]
    kind,flags=scope(between)
    pairs=[]
    if len(target)==1:
        pairs=[[l,v["key"]] for l,p in owners.items() for v in heads
               if v["person"]==p and not v["embedded"]]
    modes={name:(pairs if kind in LEVELS[:n+1] else []) for n,name in enumerate(LEVELS)}
    modes["person"]=pairs
    # Tek başına fiil varlığı, nesne veya hâl yönetimi tanığı sayılmaz.
    pred=[predicates(keys) for keys in following]
    parallel=False
    if len(before)==2 and before[1] and pred and {"finite","nonfinite"} & set(pred[0]):
        parallel=(all("CONV_IP" in _parse(k)[2] for k in before[1])
                  and any((n:=nominal(k)) and n["case"]=="CASE_ACC" for k in before[0]))
    return dict(owners=owners,heads=heads,scope=kind,gaps=flags,modes=modes,
                following=pred,possible_acc_parallel=parallel,applied=False)
