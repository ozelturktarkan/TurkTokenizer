"""Gerçek bağlam, tasarlanmış cümleler ve tek kanıt çıkarımları. Önbelleği değiştirmez."""
from .hazirla import NATURAL,require
from .bag import Word,choose,inspect,key,pairs


def contrasts(resolve,around,natural,seeds):
    from context_p21 import source_view
    from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
    out={}

    def record(code,group,raw,keys,left,right,text,change):
        pool=pairs(keys)
        require(len(pool)==1,code+" aynı çekimli tek çift")
        n,a=pool[0]
        facts=inspect(left,right[:15],keys)
        ad=choose(a,facts,left,right)
        noun=choose(n,facts,left,right)
        require(ad["question"]==noun["question"] and ad["scope"]==noun["scope"] and ad["allowed"]==noun["allowed"],code+" türden bağımsızlık")
        out[code]=dict(group=group,raw=raw,context=text,edit=change,adj=a,noun=n,previous=ad["base"],
             selected=ad["selected"],noun_previous=noun["base"],noun_selected=noun["selected"],
             rule="soru" if ad["question"]["linked"] else "",why=ad["question"]["why"] if ad["question"]["examined"] else ad["decision_note"],extra=ad["extra"],scope=ad["scope"],
             previous_scope=ad["previous_scope"],question=ad["question"],neighbors=[w.raw for w in right])

    def context_case(code,group,ctx,u,description):
        raw=ctx.words(u)[u.index]
        word=resolve(raw)
        require(word.complete,code+" adaylar")
        left,right=around(ctx,resolve)(u)
        record(code,group,raw,sorted({key(p)for p in word.paths}),left,right,ctx.text,description)

    ctx,u,_=natural
    context_case(NATURAL,"TRAIN",ctx,u,"Ham kayıt")
    for code,sentence in (
        ("T1","Köye [geldiği] gün yağmur yağdı ."),
        ("T2","Kurulun [değiştirmediği] karar yürürlükte kaldı ."),
        ("T3","Ali - [geldiği] takdirde - bize katılacak ."),
        ("T4","Bakanlık kararını - [değiştirmediği] takdirde - sorumlu olacak .")):
        tokens=sentence.split()
        i=next(i for i,t in enumerate(tokens)if t.startswith("["))
        ctx,bounds,by=source_view([dict(raw=t.strip("[]"))for t in tokens])
        u=source_unit(ctx,bounds,by,i,code)
        context_case(code,"tasarım",ctx,u,"Niteleme" if code in ("T1","T2")else "Çift tire")

    for code,k,i,tag in (
        ("M1","3.11.40/4",2,"CASE_ACC"),("M2","3.11.40/4",4,"CONJ"),
        ("M3","3.281.27/18",12,"POSS_3_SING"),("M4","3.281.27/18",14,"CASE_GEN")):
        raw,keys,left,right,text=seeds[k]
        w=right[i-1]
        kept=tuple(p for p in w.paths if tag not in p.tags and p.end!=tag)
        require(len(kept)<len(w.paths),code+" çıkarılacak dayanak")
        modified=right[:i-1]+(Word(w.raw,kept,w.complete),)+right[i:]
        record(code,"kanıt çıkarımı",raw,keys,left,modified,text,w.raw+" · "+tag)
    require(len(out)==9,"Dokuz karşıt kayıt")
    return out
