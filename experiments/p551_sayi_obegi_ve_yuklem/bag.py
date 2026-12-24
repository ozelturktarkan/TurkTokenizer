"""Aday ve komşu sözcüklerden koşulun yüklemini bul. Etiket, adres ya da grup girişi yok."""
import json
from experiments.p550_bildirim_ve_ortak_bas.bag import (
    choose as previous_choice, inspect, physical, pairs, pair_for, finite, nominal, Word, path)
from experiments.p546_ortak_baglam.baglam import BOUND

ONES=set("bir iki üç dört beş altı yedi sekiz dokuz".split())
TENS=set("on yirmi otuz kırk elli altmış yetmiş seksen doksan".split())
SCALES={"bin":1,"milyon":2,"milyar":3,"trilyon":4,"katrilyon":5}
NUMBERS=ONES|TENS|set(SCALES)|{"sıfır","yüz"}
DASH={"-","–","—"}


def small(parts):
    """Binden küçük pozitif sayı sözcükleri veya tek rakam dizisi."""
    if not parts:
        return False
    if len(parts)==1 and parts[0].isdecimal():
        return True
    i=0
    if len(parts)>1 and parts[0]in ONES and parts[1]=="yüz":
        i=2
    elif parts[0]=="yüz":
        i=1
    if i<len(parts) and parts[i]in TENS:
        i+=1
    if i<len(parts) and parts[i]in ONES:
        i+=1
    return i==len(parts)


def cardinal(parts):
    if not parts:
        return False
    if len(parts)==1 and parts[0]=="sıfır":
        return True
    start=0
    last=100
    for i,v in enumerate(parts):
        if v not in SCALES:
            continue
        if SCALES[v]>=last or not (small(parts[start:i]) or (i==0 and v=="bin")):
            return False
        start=i+1
        last=SCALES[v]
    return start==len(parts) or small(parts[start:])


def numeric(w):
    return w.complete and (w.form.isdecimal() or (w.form in NUMBERS and any(
        t.pos==t.end=="NUM" and not t.tags for t in w.paths)))


def key(p):
    return json.dumps([p.root,p.pos,p.chain,p.end],ensure_ascii=False,separators=(",",":"))


def predicates(w):
    # Aynı yolda hem zaman/kip hem kişi aranır.
    return sorted(key(t)for t in w.paths if t.pos=="VERB" and finite(t)) if w.complete else []


def unit(w):
    return bool(nominal(w) and not predicates(w) and not numeric(w))


def trace(left,right):
    # Ofsetler hedeften sağa doğru, 1 koşul sözcüğüdür.
    result=dict(boundary="noktalamasız",predicate="",offset=0,finite_keys=[],steps=[],
                spans=[],reason="",strong=False)
    def stop(reason):
        result["reason"]=reason
        return result
    def log(i,action):
        w=right[i]
        result["steps"].append(dict(offset=i+1,raw=w.raw,action=action,
              numeric=numeric(w),nominal=bool(nominal(w)),finite_keys=predicates(w)))
    def accept(i):
        w=right[i]
        log(i,"yüklem")
        result.update(predicate=w.raw,offset=i+1,finite_keys=predicates(w),
                      strong=result["boundary"]=="virgül")
        return stop("Aynı yolda çekim ve kişi bulundu")
    if not right or not right[0].complete:
        return stop("Koşul bağlantısı eksik")
    start=1
    if len(right)>1 and right[1].raw=="," and right[1].complete:
        result["boundary"]="virgül"
        start=2
    elif len(right)>1 and right[1].raw in DASH:
        if not (left and left[0].complete and right[1].complete and left[0].raw==right[1].raw):
            result["boundary"]="tek tire"
            return stop("Eşleşmeyen tire")
        result["boundary"]="çift tire"
        start=2
    limit=min(len(right),start+11)
    i=start
    while i<limit:
        w=right[i]
        if not w.complete:
            return stop("Arama eksik")
        if w.form in BOUND or not any(c.isalnum() for c in w.raw):
            return stop("Öbek sınırı")
        if w.form in NUMBERS and not numeric(w) and not predicates(w):
            return stop("Sayı adayı doğrulanmadı")
        if numeric(w):
            j=i+1
            while j<limit and numeric(right[j]):
                j+=1
            terms=[t.form for t in right[i:j]]
            if j<limit and not right[j].complete:
                return stop("Sayı sonrasındaki arama eksik")
            if j==limit and j<len(right) and numeric(right[j]):
                return stop("Sayı pencerede tamamlanmadı")
            if not cardinal(terms):
                for n in range(i,j):
                    log(n,"belirsiz dizi")
                return stop("Sayı sırası doğrulanmadı")
            has_unit=j<limit and unit(right[j])
            if j==i+1 and not has_unit and predicates(w):
                # Sayı okuması tek başına gerçek bir eylemi bastırmasın.
                previous=right[i-1] if i>start else None
                final=j==len(right) or (j<limit and right[j].raw in (".","!","?",")",","))
                governed=previous and any("CASE_ACC" in p.tags or "CASE_DAT" in p.tags
                                         for p in nominal(previous))
                if final and governed and not nominal(w):
                    return accept(i)
                log(i,"sayı veya fiil")
                return stop("Tek sözcükte sayı ve fiil ayrışmadı")
            result["spans"].append(dict(start=i+1,end=j,words=[t.raw for t in right[i:j]],
                                  unit=right[j].raw if has_unit else "",unit_offset=j+1 if has_unit else 0))
            for n in range(i,j):
                log(n,"sayı")
            if has_unit:
                log(j,"miktar adı")
            i=j+int(has_unit)
            continue
        if predicates(w):
            if nominal(w):
                log(i,"ad veya fiil")
                return stop("Çekimli fiil ve ad rekabeti")
            return accept(i)
        if not w.paths:
            return stop("Komşu adayı yok")
        log(i,"ara sözcük")
        i+=1
    return stop("Pencere içinde açık yüklem yok")


def choose(first,facts,left,right):
    old=previous_choice(first,facts,right)
    base=old["evidence"]
    d=dict(old,prior=old["selected"],prior_via=base["via"],link=None)
    if base["group"]!="koşul":
        return d
    pair=pair_for(first,facts["pool"])
    if pair is None:
        raise ValueError("Koşul için tam çift eksik")
    link=trace(left,right)
    # Noktalamasız ve iki tireli okumada bağlantı raporlanır. P550'nin dar geçiş sınırı aynı kalır.
    allowed=link["strong"] and not old["root_guard"]
    d.update(link=link,allowed=allowed,selected=pair[0] if allowed else first,
             evidence=dict(base,via=[link["predicate"]] if link["predicate"]else [],
                why=link["boundary"]+" · "+link["reason"],strong=link["strong"]))
    return d
