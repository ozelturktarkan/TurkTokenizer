"""Ayrı yapay kontroller. Komşular tasarımdır, hedefin adayları P578'den aynen gelir."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from .hazirla import require, ARMS, SCOPE
from .kural import (
    Word, decide, evidence_for, GEN, ACC, DAT, PL, P2, P3, PPL, FIN, PART, OPT, ADP, REVIEW
)


def word(raw,lemma,pos,*tags):
    return Word(raw,pack([lemma,pos,[(x,"-") for x in tags],pos]))


def pairs():
    """Bağlamlar okuma sırasına göre yazılır. Beklenti bağımsız bir dilbilgisi etiketi değildir."""
    def past(raw,lemma,agr="AGR_3_SING"):
        return word(raw,lemma,"VERB","TAM_PAST",agr)
    def owner(raw,lemma,plural=False,pos="NOUN"):
        return word(raw,lemma,pos,*((PL,GEN) if plural else (GEN,)))
    he = owner("Onun","o",pos="PRON")
    they = owner("Onların","o",True,"PRON")
    you = owner("Senin","sen",pos="PRON")
    dot = Word(".")
    def possess(a,b,verb,second=False):
        return [([a],[verb,dot],P2 if second else P3),([b],[verb,dot],P3 if second else PPL)]
    obj = word("ödülü","ödül","NOUN",ACC)
    return {
        "ihlalleriyle":possess(he,they,past("ilgilendik","ilgilen","AGR_1_PLUR")),
        "üstüne":possess(you,he,past("düştü","düş"),True),
        "ettiklerini":possess(he,they,word("unutmadım","unut","VERB","POLARITY_NEG","TAM_PAST","AGR_1_SING")),
        "oranları":possess(owner("Bankanın","banka"),owner("Bankaların","banka",True),past("değişti","değiş")),
        "tuşlarına":possess(owner("Klavyenin","klavye"),owner("Klavyelerin","klavye",True),
                            past("dokundum","dokun","AGR_1_SING")),
        "notları":[([owner("Öğrencinin","öğrenci")],[past("yükseldi","yüksel"),dot],P3),
                   ([word("Bu","bu","DET")],[past("inceledim","incele","AGR_1_SING"),dot],ACC)],
        "alacak":[([word("Ödülü","ödül","NOUN",ACC)],[word("öğrenci","öğrenci","NOUN"),past("geldi","gel"),dot],PART),
                  ([word("Kim","kim","PRON"),obj],[Word("?")],FIN)],
        "göre":[([word("Bana","ben","PRON",DAT)],[word("doğru","doğru","ADJ"),dot],ADP),
                ([word("Dilerim","dile","VERB","TAM_AOR","AGR_1_SING"),word("o","o","PRON"),
                  word("mutluluğu","mutluluk","NOUN",ACC)],[Word("!")],OPT)]
    }


def carries(q,expected):
    """Yalnız sınanan özelliği ölç. Tam bir kanonik yanıt dayatma."""
    if expected in (P3,PPL,P2):
        return q.end=="NOUN" and q.has(expected)
    if expected==ACC:
        return q.pos==q.end=="NOUN" and q.tags==(PL,ACC)
    if expected==FIN:
        return q.finite and q.has("TAM_FUT")
    if expected==PART:
        return q.end=="ADJ" and q.has("PART_FUT")
    if expected==ADP:
        return q.pos==q.end=="ADP"
    if expected==OPT:
        return q.finite and q.has("TAM_OPT")
    raise ValueError(expected)


def probe(t,ids,paths,left,right):
    # Bu işlev beklentiye ve kaynak anahtarına erişmez.
    near = left[::-1]
    votes,proof = decide(t,ids,paths,near,right,near,right,"")
    signal = evidence_for(t,near,right)
    return votes,proof,signal


def compare_pairs(focus,candidates):
    designs = pairs()
    require(len(focus)==len(designs)==8 and {r["raw"] for r in focus}==set(designs),"Karşıt bağlam kapsamı")
    records,items = [],[]
    for row in focus:
        a,raw = row["address"],row["raw"]
        t = Word(raw,row["p593_choice"])
        paths = {c["key"]:c["paths"] for c in candidates if c["address"]==a}
        require(len(paths)==row["candidate_count"] and all(len(v)==1 for v in paths.values())
                and pack(paths[t.key][0])==row["p593_ids"],a+" aynı aday havuzu")
        for n,(left,right,expected) in enumerate(designs[raw],1):
            votes,proof,signal = probe(t,paths[t.key][0],paths,left,right)
            score,role,why = signal
            context = " ".join([w.raw for w in left]+["["+raw+"]"]+[w.raw for w in right])
            keys = {k for k in paths if carries(Word(raw,k),expected)}
            require(keys and all(k in paths for k in proof),a+" karşıt rol havuzu")
            rec = dict(address=a,raw=raw,variant=n,synthetic=True,context=context,expected=expected,role=role,
                       role_found=role==expected and bool(score),reason=why,strength=score,
                       candidates=len(paths),compatible=len(keys),base=t.key,base_match=t.key in keys)
            for arm,v in votes.items():
                k = v["alt"] if v["arms"] else t.key
                require(k in paths and (not v["arms"] or (score>0 and v["ids"]==paths[k][0] and
                        all(v["ids"] not in seq for other,seq in paths.items() if other!=k))),a+" yapay yol")
                rec.update({arm+"_choice":k,arm+"_match":k in keys,arm+"_mode":v["mode"],
                            arm+"_reason":v["reason"],arm+"_changed":k!=t.key})
            records.append(rec)
            for k,seq in paths.items():
                vote = proof.get(k,[(0,"","")])[0]
                items.append(dict(address=a,raw=raw,variant=n,synthetic=True,key=k,paths=seq,
                                  expected_role=expected,compatible=k in keys,base=k==t.key,
                                  dar=k==rec["dar_choice"],genis=k==rec["genis_choice"],
                                  support=vote[0],reason=vote[2],review_only=vote[0]==REVIEW))
    require(len(records)==SCOPE["contrasts"] and len(items)==SCOPE["contrast_candidates"]
            and len({(x["address"],x["variant"],x["key"]) for x in items})==len(items),
            "Karşıt bağlam ve aday sayısı")
    summary = dict(cases=len(records),candidates=len(items),signals=sum(r["role_found"] for r in records),
                   pairs=sum(all(z["role_found"] for z in records if z["raw"]==raw) for raw in designs))
    for arm in ("base",*ARMS):
        summary[arm] = sum(r[arm+"_match"] for r in records)
    for arm in ARMS:
        summary[arm+"_loss"] = sum(r["base_match"] and not r[arm+"_match"] for r in records)
    return records,items,summary
