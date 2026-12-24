"""İyelikli baş ile niteleyici görevinin birlikte mümkün olduğu durumlar."""
from experiments.p418_tamlayan_tamlanan.bag import THIRD
from experiments.p420_tamlayan_turu_kisi.uyum import parse
from experiments.p429_sag_bas.bas import bridge

MODES = ("OWNER_ALT","GEN","LEFT","ADJ_END","INF_END","WHOLE","LATER","LOCAL")
CASE = {"CASE_INS","CASE_ABL","CASE_DAT","CASE_LOC","CASE_ACC"}


def ending(words,end):
    return end==len(words)-1 or (end==len(words)-2 and words[-1] in (".","!","?","…"))


def alternatives(pairs,owners,inside,right,frames,verbs,terminal):
    # P431'in aynı anahtarlı çiftleri korunur. Kişi bilgisini başka adaydan taşıma.
    links = [(parse(a),parse(b)) for a,b in pairs if parse(b).poss in parse(a).owners
             and parse(b).poss in THIRD and not parse(a).embedded and not parse(b).embedded]
    nominal = [(a,b) for a,b in links if b.root==b.final=="NOUN" and b.events in
               ((b.poss,),("NUMBER_PL",b.poss))]
    owner_alt = [k for k in owners if parse(k).plain("ADP") or parse(k).plain("ADV")]
    unanimous = bool(links and owners and all(parse(k).owners for k in owners))
    pre = [list(map(parse,v)) for v in inside]
    left = []
    if 1 <= len(pre) <= 3:
        for i,group in enumerate(pre):
            choices = [p.key for p in group if bridge(p) or
                       (p.plain("ADV") and i+1<len(pre) and any(q.final=="ADJ" for q in pre[i+1]))]
            if not choices:
                left = []
                break
            left.append(choices)
    usable = bool(nominal and not owner_alt and (not inside or left))
    after = []
    for group in right[:5]:
        if not group:
            break
        after.append(list(map(parse,group)))
    clean_end = usable and terminal and len(after)==len(right) and not verbs
    adj_end, inf_end = [], []
    if clean_end and len(after)==2:
        adj_end = [[p.key,q.key] for p in after[0] if p.plain("ADV")
                   for q in after[1] if q.plain("ADJ")]
    if clean_end and left and after:
        inf_end = [p.key for p in after[-1] if p.final=="NOUN" and p.events[-1:]==("INF_MAK",)]
    # Dış ad hâl taşırken önceki iki sözcük de kendi içlerinde tamlama olabilir.
    whole, later = [], []
    for f in frames:
        d = f["distance"]
        if d > len(after) or not usable:
            continue
        for key in f["nouns"]:
            n = parse(key)
            if key not in {p.key for p in after[d-1]}:
                continue
            if (not inside and d==1 and unanimous and n.events and n.events[-1] in CASE and
                    any(d<t<=len(after) for t in verbs)):
                whole.extend([[a.key,b.key,key] for a,b in nominal if a.poss and
                              a.events[-2:] == (a.poss,"CASE_GEN")])
            if not n.events and d<len(after):
                for new in after[d]:
                    seq = new.events
                    if (new.root=="NOUN" and new.final=="VERB" and len(seq)>=3 and
                            seq[-1].startswith("AGR_") and seq[-2].startswith("COP_")):
                        later.extend([[a.key,key,new.key] for a,b in nominal
                                      if seq[-3] in a.owners and seq[:-3] in ((),("NUMBER_PL",))])
    flags = dict(OWNER_ALT=bool(owner_alt),GEN=unanimous,LEFT=bool(usable and left),
                 ADJ_END=bool(adj_end),INF_END=bool(inf_end),WHOLE=bool(whole),LATER=bool(later),
                 LOCAL=bool(adj_end or inf_end or whole))
    return dict(flags=flags,owner_alt=owner_alt,nominal=[[a.key,b.key] for a,b in nominal],
                left=left,adj_end=adj_end,inf_end=inf_end,whole=whole,later=later,selected=False)
