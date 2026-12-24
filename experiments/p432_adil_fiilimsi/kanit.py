"""Adıl nesneden sonra gelebilen uyumlu fiilimsi için gözlem. Bağ kurmaz."""
from experiments.p420_tamlayan_turu_kisi.uyum import parse

MODES = ("ANY","MATCH","OBJECT","ADJACENT","LOCAL","EXTENDED","PREDICATE")


def bridge(group):
    return [p.key for p in group if p.plain("ADV") or
            (p.final=="ADV" and p.events[-1:]==("CONV_IP",))]


def observe(pairs, pronouns, following, verbs):
    # Tamlayan kişisi yalnız önceki sözleşmenin izin verdiği bir çiftteki ilk anahtardan gelir.
    owners = {a:parse(a).owners for a,b in pairs if parse(b).poss in parse(a).owners}
    objects = [k for k in pronouns if parse(k).root==parse(k).final=="PRON"
               and parse(k).events==("CASE_ACC",)]
    window = []
    for group in following[:5]:
        if not group:
            break
        window.append([parse(k) for k in group])
    results = []
    for d,group in enumerate(window,1):
        targets = [p for p in group if p.person_head()]
        if not targets:
            continue
        matches = [[k,p.key] for p in targets for k,licenses in owners.items() if p.poss in licenses]
        prefix = window[:d-1]
        adverbs = bridge(prefix[0]) if prefix else []
        nouns = [p.key for p in prefix[-1] if p.plain("NOUN")] if prefix else []
        # P430 yüklem desteğinin üzerinden yeni bir yerel başa sıçrama.
        clear = all(n>d for n in verbs)
        local = d==1 or (d==2 and bool(adverbs))
        expanded = (d==2 or (d==3 and bool(adverbs))) and bool(nouns)
        obj = bool(objects and matches)
        extension = obj and clear and (local or expanded)
        flags = dict(ANY=True,MATCH=bool(matches),OBJECT=obj,ADJACENT=obj and clear and d==1,
                     LOCAL=obj and clear and local, EXTENDED=extension,
                     PREDICATE=extension and any(d<n<=len(window) for n in verbs))
        results.append(dict(distance=d,targets=[p.key for p in targets],matches=matches,first_bridge=adverbs,
                            last_noun=nouns,clear=clear,flags=flags))
    return dict(objects=objects,sites=results,flags={m:any(x["flags"][m] for x in results) for m in MODES},
                selected=False)
