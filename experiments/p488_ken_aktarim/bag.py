"""Sağ öbek veya kapanan alıntı için ham birimlerden konumlu kanıt çıkar."""
from experiments.p487_ken_obek_siniri.bag import evaluate as previous
from experiments.p486_yakin_bag.bag import verb_keys, direct, ends, KEN, DETS
from experiments.p485_baglam_kaniti.bag import (
    paths, parse, tags, nominal, window, lower, result, MOTION, OBJECT,
)
from experiments.p469_madan_zaman_kosul.bag import predicate_keys

MODES=("base","safe","both")
QUOTES={'"':'"', '“':'”', '«':'»'}
MARKS=set(QUOTES)|set(QUOTES.values())
SPEECH={"de","söyle","sor","bağır","seslen","haykır","fısılda","mırıldan","mırılda","anlat","düşün","ekle","yaz"}
LOCAL="yer, yalın nesne ve yeterlikli geniş zaman"
DIRECT="alıntı sonrasında diye ve aktarım fiili"
CHAIN="alıntı sonrasında diye, aktarım zarf-fiili ve süreklilik"
REFLEXIVE="alıntı sonrasında ayrılmalı mastar, dönüşlü nesne ve olumsuz yeterlik"


def evidence(scope,index,head_keys,verbs,reason):
    return dict(scope=scope,index=index,head_keys=head_keys,paths=verbs,reason=reason)


def location(seq,i,verbs):
    motion=[k for k in verbs if parse(k)[0] in MOTION]
    if not motion:
        return None
    right=list(window(seq,i,1,7))
    for j,w in enumerate(right):
        # İlk çekimli yüklemden öteye geçilmez.
        finite=predicate_keys(w)
        if not finite:
            continue
        keys=[k for k in finite if {"ABILITY","TAM_AOR"}<=set(tags(k)) and "POLARITY_NEG" not in tags(k)]
        if (keys and j>=2 and direct(paths(right[j-1]),{"NOUN"})
                and ends(nominal(paths(right[j-2])),"CASE_LOC")):
            return evidence("aynı",i+j+1,keys,motion,LOCAL)
        break
    return None


def closing(seq,i,next_seq):
    if not next_seq or i+3>=len(seq):
        return None
    marker,opening=seq[i+1:i+3]
    if marker["group"]!=seq[i]["group"] or opening["group"]!=seq[i]["group"]:
        return None
    if not ((not marker["word"] and marker["raw"] in {",",";",":"}) or
            (paths(marker) and lower(marker["raw"])=="sanki")):
        return None
    if opening["word"] or opening["raw"] not in QUOTES:
        return None
    # Alıntının içindeki adaylar kanıt değildir. İçerideki ikinci tırnak geçişi kapatır.
    quoted=seq[i+3:]
    if not any(w["word"] for w in quoted) or any(w["raw"] in MARKS for w in quoted):
        return None
    marks=[j for j,w in enumerate(next_seq) if w["raw"] in MARKS]
    if len(marks)!=1:
        return None
    j=marks[0]
    stop=next_seq[j]
    if (stop["word"] or stop["group"] is None or stop["raw"]!=QUOTES[opening["raw"]]
            or not any(w["word"] for w in next_seq[:j])):
        return None
    return j


def continuation(seq,i,next_seq,verbs):
    eligible=[k for k in verbs if parse(k)[0] in MOTION|OBJECT]
    if not eligible:
        return None
    close=closing(seq,i,next_seq)
    if close is None:
        return None
    tail=list(window(next_seq,close,1,3))
    if len(tail)<2:
        return None
    first,second=tail[:2]
    if lower(first["raw"])=="diye" and direct(paths(first),{"ADP","POSTP"}):
        keys=[k for k in predicate_keys(second) if parse(k)[0] in SPEECH]
        if keys:
            return evidence("sonraki",close+2,keys,eligible,DIRECT)
        if len(tail)==3 and any(parse(k)[0] in SPEECH and tags(k)[-1:]==("CONV_IP",) for k in paths(second)):
            keys=[k for k in predicate_keys(tail[2]) if parse(k)[0] in {"dur","kal","git"}]
            if keys:
                return evidence("sonraki",close+3,keys,eligible,CHAIN)
    if (len(tail)==3 and any(parse(k)[0] in SPEECH and tags(k)[-2:]==("INF_MAK","CASE_ABL")
                             for k in paths(first))
            and any(parse(k)[0]=="kendi" and tags(k)[-1:]==("CASE_ACC",) for k in nominal(paths(second)))):
        keys=[k for k in predicate_keys(tail[2]) if parse(k)[0]=="al"
              and {"POLARITY_NEG","ABILITY"}<=set(tags(k))]
        if keys:
            return evidence("sonraki",close+3,keys,eligible,REFLEXIVE)
    return None


def evaluate(seq,i,next_seq=()):
    old=previous(seq,i)["both"]
    verbs=verb_keys(paths(seq[i]),KEN)
    left=next(window(seq,i,-1,1),None)
    proof=None
    if verbs and not (left and lower(left["raw"]) in DETS):
        proof=location(seq,i,verbs) or continuation(seq,i,next_seq,verbs)
    local=final=old
    if proof and not old["paths"]:
        final=result("geniş zaman + ken",proof["reason"],proof["paths"])
        if proof["scope"]=="aynı":
            local=final
    return dict(base=old,safe=local,both=final),proof
