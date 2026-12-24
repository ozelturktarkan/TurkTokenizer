"""Koşulda yargı bağlantısı ve hedef türü için iki ayrı karar."""
from copy import deepcopy
from experiments.p552_takdirde_bag_ve_tur.bag import (
    choose as previous, Word, path, inspect, physical, pairs, pair_for, key, nominal,
    inner, inflected, WINDOW, CLOSE, PRED_COP)


def form(w,kind,ending,tags):
    return w.complete and any(p.pos==kind and p.end==ending and p.tags==tags for p in w.paths)


def indefinite(w):
    return w.complete and any(p.end=="DET" and not p.tags for p in w.paths)


def object_clause(w):
    # İyelik ve belirtme tek bir eylem adı veya fiilimsi çözümlemesinde olmalı.
    return w.complete and any(p.pos=="VERB" and p.end=="NOUN" and
        p.tags[-1:]==("CASE_ACC",) and any(t.startswith("POSS_") for t in p.tags) and
        set(p.tags)&{"VN_MA","PART_FUT","PART_DIK"} for p in w.paths)


def object_support(right,j):
    # Cümle sonundaki ad rakibini ancak yalın ad ve tek çekim olduğunda ele.
    if j<2 or j+1>=len(right) or right[j+1].raw not in CLOSE:
        return ""
    w=right[j]
    options=inflected(w)
    if (len(options)!=1 or not w.raw.islower() or not form(w,"NOUN","NOUN",())
            or any(p.pos=="PROPN" or p.tags for p in nominal(w))):
        return ""
    v=path(options[0])
    if v.pos!="VERB" or not any(t in {"TAM_AOR","TAM_PAST","TAM_FUT","TAM_PROG1"} for t in v.tags):
        return ""
    if any(p.end=="CONJ" for p in w.paths) and any(x.form==w.form for x in right[1:j]):
        return ""
    prior=right[j-1]
    if object_clause(prior):
        return "Belirtme hâlli iyelikli eylem adı ve son çekim"
    if (j>=3 and indefinite(right[j-2]) and form(prior,"NOUN","NOUN",())
            and not inflected(prior) and not any(p.end=="CONJ" for p in w.paths)):
        return "Belirleyici, yalın nesne ve son çekim"
    return ""


def replacement(w,before):
    # Mastar ardından zarf okuması ile iyelik ve yönelme taşıyan yer bildiren ad.
    return (before.complete and any(p.pos=="VERB" and p.end=="NOUN" and
            p.tags[-1:]==("INF_MAK",) for p in before.paths)
            and form(w,"ADV","ADV",()) and form(w,"NOUN","NOUN",("POSS_3_SING","CASE_DAT"))
            and bool(inflected(w)) and all("TAM_OPT" in path(k).tags for k in inflected(w)))


def bridge_end(right,j):
    if j<2 or j+1>=len(right) or right[j+1].raw!="," or not replacement(right[j],right[j-1]):
        return None
    for t in range(j+2,min(len(right)-1,WINDOW,j+10)):
        w=right[t]
        if not w.complete or not w.paths or not any(c.isalpha() for c in w.raw):
            break
        if not inflected(w):
            continue
        if right[t+1].raw in CLOSE:
            keys=[k for k in inflected(w) if path(k).pos in ("NOUN","ADJ") and
                  set(path(k).tags)&PRED_COP]
            if len(keys)==1 and len(inflected(w))==1 and not nominal(w):
                return t,keys
            break
        # Yönelmeli eylem adı, olumsuz istek ile aynı yazılabilir.
        if not any(p.pos=="VERB" and p.end=="NOUN" and p.tags[-2:]==("VN_MA","CASE_DAT") for p in w.paths):
            break
    return None


def resolve_scope(prior,right):
    s=deepcopy(prior)
    s["repair"]=""
    if s["outer"] or not s["events"] or s["uncertain"]:
        return s
    last=s["events"][-1]
    j=last["offset"]-1
    if not (last["edge"] and last["finite"] and nominal(right[j])):
        return s
    bridge=bridge_end(right,j)
    if bridge:
        t,keys=bridge
        last["action"]="mastar sonrası ara öbek"
        s["bridges"]+=1
        s["repair"]="Mastar, yönelmeli ad ve virgül sonrası ek fiil"
        for i in range(j+2,t+1):
            w=right[i]
            s["events"].append(dict(offset=i+1,raw=w.raw,finite=inflected(w),inner=inner(w),
                edge=i==t,action="çekimli yüklem" if i==t else "ara öbek sonrası"))
    else:
        why=object_support(right,j)
        if not why:
            return s
        t,keys=j,last["finite"]
        last["action"]="nesneyle desteklenen çekim"
        s["repair"]=why
    s.update(outer=t+1,outer_keys=keys,reason=s["repair"])
    if not s["local"]:
        s.update(local=t+1,local_keys=keys)
    return s


def unmarked(s,right):
    # Bitişik koşul işaretinin hem ilgeç hem bulunma hâlli ad okuması aranır.
    if (s["boundary"]!="noktalamasız" or not s["local"] or not s["outer"] or
            not form(right[0],"ADP","ADP",()) or not any("CASE_LOC" in p.tags for p in nominal(right[0]))):
        return ""
    outer=[path(k) for k in s["outer_keys"]]
    if (not outer or len({p.root for p in outer})!=1 or
            any("TAM_IMP" in p.tags or "TAM_OPT" in p.tags for p in outer)):
        return ""
    i=s["local"]-1
    if i<s["outer"]-1:
        # Bir fiilimsinin bulunması ve ikinci yargıya bağlanması beraber aranır.
        local=right[i]
        nxt=right[i+1]
        if object_clause(local):
            return "Belirtili yan cümle ve çekimli dış yüklem"
        if any("VN_MA" in path(k).tags for k in s["local_keys"]) and (nxt.raw=="," or inner(nxt)):
            return "İyelikli eylem adı ve ardışık öbek"
        if any("PART_DIK" in path(k).tags for k in s["local_keys"]) and (i+2==s["outer"] or
            (nxt.complete and any(t.startswith("CONV_") for p in nxt.paths for t in p.tags))):
            return "İyelikli fiilimsi ve bağlı yargı"
        if any("PART_FUT" in path(k).tags for k in s["local_keys"]) and nominal(nxt):
            return "Gelecek sıfat-fiili ve ad başı"
        return ""
    span=right[1:i]
    if s["bridges"] or not span:
        return ""
    if any(any(p.tags and any(t.startswith(("CASE_","POSS_")) for t in p.tags) for p in nominal(w)) for w in span):
        return "Çekimli ad öbeği ve doğrudan yüklem"
    if any(indefinite(w) and form(v,"NOUN","NOUN",()) for w,v in zip(span,span[1:])):
        return "Belirleyicili ad öbeği ve doğrudan yüklem"
    if all(p.root=="ol" for p in outer) and span[-1].complete and any(p.end=="ADJ" for p in span[-1].paths):
        return "Sıfat ve çekimli yardımcı fiil"
    return ""


def choose(first,facts,left,right):
    base=previous(first,facts,left,right)
    old=base["scope"]
    # P552 ölçüm yordamı 'link' alanından önceki çekimli konumu okur.
    link=dict(offset=old["outer"],finite_keys=old["outer_keys"]) if old else None
    out=dict(base,base=base["selected"],previous_scope=old,link=link,only_type=base["selected"],
             only_link=base["selected"],support_note="",decision_note="P552 kararı")
    if old is None:
        return out
    s=resolve_scope(old,right)
    pair=pair_for(first,facts["pool"])
    note=unmarked(s,right)
    permitted=not base["root_guard"] and not s["uncertain"]
    comma=bool(s["repair"] and s["boundary"]=="virgül" and s["outer"]==s["local"])
    # Bağ tek başına ve tür tek başına aynı başlangıçta ayrıca ölçülür.
    by_link=permitted and comma
    by_type=permitted and bool(note) and bool(old["outer"])
    allow=base["allowed"] or (permitted and (comma or bool(note)))
    if base["allowed"]:
        why="Önceki açık koşul desteği"
    elif not permitted:
        why="Rakip kök veya eksik bağlam"
    elif allow:
        why=note or s["repair"]
    elif not s["outer"]:
        why="Açık yüklem bulunmadı"
    elif s["boundary"]=="çift tire":
        why="Ara sözde giriş türü korunur"
    else:
        why="Ek tür kanıtı yetersiz"
    out.update(scope=s,allowed=allow,selected=pair[0] if allow else first,support_note=note,decision_note=why,
        only_link=pair[0] if by_link else base["selected"],only_type=pair[0] if by_type else base["selected"],
        evidence=dict(base["evidence"],strong=allow,why=why,via=[right[s["outer"]-1].raw] if s["outer"] else []))
    return out
