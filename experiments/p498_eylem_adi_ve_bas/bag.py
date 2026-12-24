"""Arşivdeki her seçeneği kendi sol üyesi ve kendi başıyla sınar."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import parse_key
from experiments.p497_ortak_dal_denetimi.bag import fits, inspect


def plain(key):
    return parse_key(key)==("NOUN", (), "NOUN")


def align(row, item, words, specs, excluded):
    pos=row["position"]
    anchor=item["anchor"]
    peer=item["peer"]
    other=peer["position"] if peer else None
    issues=[]
    def check(ok,message):
        if not ok and message not in issues:
            issues.append(message)
    def available(address,keys):
        unit=words.get(address)
        return bool(unit and unit["address"]==address and unit["complete"] and unit["word"]
                    and address not in excluded and keys and set(keys)<=set(unit["keys"]))
    def place(address):
        code,i=address.rsplit("/",1)
        return code,int(i)
    def sits(a,b):
        return bool(a and b and place(a)[0]==place(b)[0] and place(a)[1]+1==place(b)[1])
    check(item["role"]=="K08.2" and not item["applied"] and row["split"]=="TRAIN","görev")
    check(available(pos,row["keys"]) and words[pos]["raw"]==row["raw"] and
          set(words[pos]["keys"])==set(row["keys"]),"sol adaylar")
    check(available(anchor,item["heads"]),"baş adayları")
    check(item["scope_open"]==bool(peer),"kapsam")
    if peer:
        check(sits(pos,peer["conjunction"]) and sits(peer["conjunction"],other) and
              sits(other,anchor) and sits(anchor,peer["outer"]),"eşgüdüm sırası")
        check(peer["conjunction"] in words and peer["conjunction"] not in excluded and
              available(other,peer["keys"]) and available(peer["outer"],peer["outer_keys"]),"eşgüdüm adayları")
    else:
        check(sits(pos,anchor),"komşuluk")
    verbal,nominal,partners=set(),set(),set()
    seen_heads=set()
    parts=[]
    for opt in item["alternatives"]:
        branch=opt["branch"]
        owner=opt["position"]
        keys,heads=set(opt["keys"]),set(opt["heads"])
        check(opt["anchor"]==anchor and heads<=set(item["heads"]),"baş adresi veya alt kümesi")
        check(available(owner,keys) and available(anchor,heads),"aday üyeliği")
        seen_heads.update(heads)
        if branch=="K08.2":
            check(owner==pos and all(fits(k,specs[branch]) for k in keys),"eylem adı")
            check(all(fits(h,specs["K03.2"]) for h in heads),"iyelikli baş")
            verbal.update(keys)
            kind="eylem"
        elif branch=="K03.3":
            check(owner==(other if peer else pos) and all(plain(k) for k in keys),"eksiz ad")
            check(all(fits(h,specs[branch]) for h in heads),"üçüncü kişi başı")
            kind="eş" if peer else "ad"
            (partners if peer else nominal).update(keys)
        else:
            check(False,"dal")
            continue
        # Hedef ve baş kümelerini yalnız tek bir seçenek içinde eşleştir.
        parts.extend([kind,owner,k,anchor,h] for k in sorted(keys) for h in sorted(heads))
    check(bool(verbal) and seen_heads==set(item["heads"]),"eksik seçenek")
    check(partners==set(peer["keys"] if peer else []),"eşin yolları")
    check(verbal|nominal==set(item["supported"])==set(row["branches"]["K08.2"]),"hedef kapsamı")
    check(not (verbal & nominal),"okuma çakışması")
    # Geçersiz seçenek varsa hiçbir çifti destek olarak sunma.
    return dict(position=pos,anchor=anchor,head=words.get(anchor,{}).get("raw",""),
                verbal=sorted(verbal),plain=sorted(nominal),peer=other,scope_open=item["scope_open"],
                risks=item["risks"],pairs=sorted(parts) if not issues else [],issues=issues,applied=False)


def project(row,detail,specs):
    # K08.2 sayacına eksiz ad girmez. Ayrı destek, eşin yolunu hedefe taşımaz.
    branches={"K08.2":detail["verbal"]}
    form=inspect(dict(row,branches=branches),specs)
    offered=sorted(set(form["paths"])|set(detail["plain"]))
    if detail["issues"] or form["state"]=="incele":
        offered=[]
    state="incele" if not offered else ("tek" if len(offered)==1 else "çoklu")
    return dict(row,branches=branches,evidence=form["evidence"],state=state,paths=offered,detail=detail)


def views(detail,common,specs):
    own={(k,h) for kind,owner,k,anchor,h in detail["pairs"] if owner==detail["position"]}
    return {
        "eylem":sorted((k,h) for k,h in own if k in detail["verbal"]),
        "ucuncu":sorted((k,h) for k,h in own if fits(h,specs["K03.3"])),
        "birlikte":sorted(own),
        "kesisim":sorted((k,h) for k,h in own if k in common),
    }
