"""İç eylemden dış yargıya kadar gerekli yolları sınar. Adayları ya da kökleri birleştirmez."""
from experiments.p553_kosul_kaniti_ve_tur.bag import (
    choose as previous, Word, path, inspect, physical, pairs, pair_for, key, nominal, form,
    inflected, CLOSE)


def future_objects(w):
    # İyelik ve belirtme aynı doğrudan gelecek sıfat-fiili yolunda.
    items=[]
    if w.complete:
        for p in w.paths:
            if p.pos!="VERB" or p.end!="NOUN" or ("PART_FUT","NOUN") not in p.chain:
                continue
            j=p.chain.index(("PART_FUT","NOUN"))
            tail=p.tags[j+1:]
            if tail[:1]==("NUMBER_PL",):
                tail=tail[1:]
            if len(tail)==2 and tail[0] in ("POSS_3_SING","POSS_3_PLUR") and tail[1]=="CASE_ACC":
                items.append(key(p))
    return sorted(items)


def simple(w):
    # Bir ortaçtan yeniden fiile dönen yollar, doğrudan çekim desteği sayılmaz.
    out=[]
    for k in inflected(w):
        p=path(k)
        if p.pos=="VERB" and len(p.tags)>=2 and p.tags[-1].startswith("AGR_") and p.tags[-2] in (
            "TAM_EVID","TAM_PAST","TAM_AOR","TAM_PROG1","TAM_FUT") and all(
                tag.startswith("VOICE_") or tag in ("POLARITY_NEG","ABILITY") for tag in p.tags[:-2]):
            out.append(k)
    return out


def common_inflection(w):
    direct=[path(k) for k in simple(w)]
    roots={path(k).root for k in inflected(w)}
    # İki kök de aynı kip ve kişiyi kendi doğrudan yolunda taşımalı.
    if len(roots)!=2 or {p.root for p in direct}!=roots or len({p.tags[-2:] for p in direct})!=1:
        return False
    return any(a.root!=b.root and a.tags[:-2]+("VOICE_CAUS",)==b.tags[:-2]
               for a in direct for b in direct)


def separate_gap(seq,i,j,unknown):
    # Eksik aday, özel ad içinde kalmalı. Bağ için gerekli sözcüklerin yerine geçemez.
    if len(unknown)!=1 or j<i+3:
        return False
    m=unknown[0]
    if not 1<m<i-2:
        return False
    name,blank,head=seq[m-1:m+2]
    if not (all(t.raw[:1].isupper() and t.complete for t in (name,blank,head)) and
            blank.raw.isalpha() and not blank.paths and form(name,"PROPN","PROPN",()) and
            form(head,"NOUN","NOUN",("POSS_3_SING",)) and not inflected(head)):
        return False
    if not (m+4==i and form(seq[m+2],"ADP","ADP",()) and
            any(p.tags[-2:]==("POSS_3_SING","CASE_GEN") for p in nominal(seq[i-1]))):
        return False
    # İyelikli yan cümle, -An ile nitelenen ad ve dış yüklemin nesnesi.
    return (seq[i+1].complete and any(p.pos=="VERB" and p.chain[-1:]==(("PART_AN","ADJ"),)
              for p in seq[i+1].paths) and any(p.tags[-1:]==("CASE_ACC",) for p in nominal(seq[i+2]))
            and all(any(p.tags[-1:]==("CASE_INS",) for p in nominal(x)) for x in seq[i+3:j]))


def local_support(scope,right):
    out=dict(rule="",why="Ek bağ kanıtı yok",roots=[],simple=[],objects=[],unknown=[])
    if not scope or not scope["local"] or not scope["outer"]:
        out["why"]="Eksik yargıda ertele"
        return out
    i,j=scope["local"]-1,scope["outer"]-1
    if (scope["boundary"]!="noktalamasız" or scope["bridges"] or not 0<i<j or
           j+1>=len(right) or right[j+1].raw not in CLOSE or not right[j+1].complete):
        return out
    marker=right[0]
    if not form(marker,"ADP","ADP",()) or not any("CASE_LOC" in p.tags for p in nominal(marker)):
        return out
    span=right[:j+1]
    if any(not t.complete or not any(c.isalnum() for c in t.raw) for t in span):
        return out
    local,outer=right[i],right[j]
    obj=sorted(set(future_objects(local))&set(scope["local_keys"]))
    direct=simple(outer)
    roots=sorted({path(k).root for k in scope["outer_keys"]})
    missing=[n for n,t in enumerate(span) if not t.paths]
    out.update(roots=roots,simple=direct,objects=obj,unknown=[m+1 for m in missing])
    if (not obj or not direct or nominal(outer) or set(inflected(outer))!=set(scope["outer_keys"]) or
        any(set(path(k).tags)&{"TAM_IMP","TAM_OPT"} for k in scope["outer_keys"])):
        return out
    if len(roots)>1:
        out["why"]="Kökler arası çekim veya nesne kanıtı eksik"
        if (not missing and not scope["uncertain"] and common_inflection(outer) and i>=2 and
            any(p.tags[-1:]==("CASE_ACC",) for p in nominal(right[i-1])) and
            (j==i+1 or (j==i+2 and right[i+1].form in ("de","da") and form(right[i+1],"CONJ","CONJ",())))):
            out.update(rule="ortak çekim",why="İki ayrı kökte aynı kip ve kişi, belirtili nesne ve iç eylem")
    elif missing:
        out["why"]="Aday eksikliği gerekli öbekten ayrılamadı"
        if (scope["uncertain"] and len(direct)==1 and len(roots)==1 and
            separate_gap(right,i,j,missing)):
            out.update(rule="ad içinde eksik",why="Tek boşluk ad öbeğinde, ilgi ve nesne yolları tam")
    return out


def choose(first,facts,left,right):
    old=previous(first,facts,left,right)
    s=old["scope"]
    link=dict(offset=s["outer"],finite_keys=s["outer_keys"]) if s else None
    note=local_support(s,right)
    pair=pair_for(first,facts["pool"])
    extra=bool(pair and not old["root_guard"] and note["rule"] and not old["allowed"])
    selected=pair[0] if extra else old["selected"]
    out=dict(old,base=old["selected"],previous_scope=s,link=link,selected=selected,extra=extra,proof=note,
             allowed=old["allowed"] or extra,decision_note=note["why"] if extra else old["decision_note"])
    if extra:
        out["evidence"]=dict(old["evidence"],strong=True,why=note["why"])
    return out
