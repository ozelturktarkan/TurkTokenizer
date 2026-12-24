"""Sabit P508 izleri ile TDK kanıtı. Hedef anahtarı yalnız karşılaştırmada kullanılır."""
from experiments.p505_tdk_toplu_denetim.tdk import assess
from experiments.p508_train_lik_aktarimi.bag import comparison,fold,hypothetical,key


def evidence(word,answer):
    """Yalnız aynı yazımdaki açık ad türünü kullan. Özel ad şüphesini ertele."""
    item=assess(word,"NOUN",answer)
    same=[h for h in answer["headwords"] if fold(h["headword"])==word] if answer else []
    names=[h for h in same if "isim" in h["tags"]]
    flags={h["ozel_mi"] for h in same}
    state=item["state"]
    if item["special_review"]:
        state="özel ad incelemesi"
    elif names:
        state="ad destekli"
    return dict(word=word,state=state,supported=state=="ad destekli",pending=not answer,
                ids=sorted({h["id"] for h in names}),flags=sorted(flags),types=item["types"],
                tags=item["tags"],heads=item["heads"],url=item["url"])


def project(info,entry):
    """P508'de fiziksel kuralları geçen kesmeleri yetkili sözlük kanıtına bağla."""
    if info["word"]!=entry["word"]:
        raise ValueError("Madde ile yazım ayrıştı")
    return {(t["original"],t["candidate"]) for t in info["traces"]} if entry["supported"] else set()


def contrast(info,edges,gold,choice):
    """Özgün adayları değiştirmeden tanısal ek okumaları karşılaştır."""
    keys=set(info["keys"])
    if choice and choice not in keys:
        raise ValueError("Kayıtlı öneri özgün yollarda bulunamadı")
    if not all(k in keys for k,v in edges):
        raise ValueError("Ek görünüm kaynağı kayıp")
    diff=comparison(edges,keys,set(),gold,choice)
    views={v for _,v in edges}
    added=views-keys
    picked={v for k,v in edges if k==choice}
    return dict(available=gold in keys,correct=choice==gold,choice_kept=bool(choice and choice in keys),
                **diff,distinct_views=len(views),added_count=len(added),
                only_new_hit=added=={gold},direct_hit=gold in picked,from_choice_views=sorted(picked),
                new_views=sorted(added),rivals=sorted(added-{gold}))


def compact_path(t):
    return dict(original=t["original"],analysis=t["analysis"],record=t["record"],partner=t["partner"],
                mid=t["mid"],base=t["base"],suffix=t["suffix"],rest=t["rest"],cut=t["cut"],
                candidate=hypothetical(t))
