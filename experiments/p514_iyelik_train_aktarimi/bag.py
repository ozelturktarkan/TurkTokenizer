"""Özgün aday çiftleri ile önceki kişi kurallarını ayır. Adres veya etiket alma."""
from experiments.p510_kok_siniri_cekim.bag import key,unpack
from experiments.p510_kok_siniri_cekim.kisi import cue
from experiments.p511_bulunma_iyelik.kisi import inspect as local
from experiments.p512_tamlayan_zarf_bagi.bag import SECOND,THIRD,CASES,inspect as attach
from experiments.p513_iyelik_bag_kaniti.bag import signal,combine

PERSONS=(SECOND,THIRD)


def singular(k):
    if not k:
        return ""
    marks=[m for m,_ in unpack(k)[2] if m.startswith("POSS_")]
    return marks[0] if len(marks)==1 and marks[0] in PERSONS else ""


def paired(keys):
    """Sadece tek iyelik olayının kişisi değişebilir. Ön zincir de eşit olmalı."""
    groups={}
    for k in keys:
        who=singular(k)
        if not who:
            continue
        root,start,events,end=unpack(k)
        masked=tuple(("*" if m==who else m,v) for m,v in events)
        groups.setdefault((root,start,masked,end),{})[who]=k
    return sorted((g[SECOND],g[THIRD]) for g in groups.values() if len(g)==2)


def scope(k):
    if not singular(k):
        return ""
    _,start,events,end=unpack(k)
    if (end!="NOUN" or len(events)<2 or events[-2][0] not in PERSONS
            or events[-1][0] not in CASES):
        return ""
    if start=="NOUN" and len(events)==2:
        return "doğrudan"
    return "çoğul" if start=="NOUN" and tuple(m for m,_ in events[:-2])==("NUMBER_PL",) else "diğer zincir"


def view(k):
    # Sadece tam eşleşmiş özgün çiftlerden kişi ve dış hâl görünümü çıkar.
    if not scope(k):
        raise ValueError("İyelik ve dış hâl bekleniyor")
    root,_,events,end=unpack(k)
    return key([root,"NOUN",events[-2:],end])


def infer(words,i,pairs,lex):
    if not pairs:
        raise ValueError("Kişi çifti eksik")
    views=[(view(a),view(b)) for a,b in pairs]
    initial=cue(words,i,[k for pair in views for k in pair],lex)
    before=local(words,i,views,lex,initial)
    old=attach(words,i,views,lex,before)
    hint=signal(words,i,views,lex)
    decision=combine(old,hint)
    return dict(proximity=old["proximity"],previous=old["person"],
                attachment=old["attachment"],old_reason=old["reason"],old_proof=old["proof"],
                **hint,**decision)
