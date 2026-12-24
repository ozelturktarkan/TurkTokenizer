"""Sonuç dökümü. Yeni kök, sabit sözlük ve gözetimde görülmüş desenin kesişimi."""
import json
import unicodedata
from collections import Counter
from hazirla import HERE, LEDGER, AUTH, read, lines, write, digest, require


def fold(text):
    return unicodedata.normalize("NFC",text).replace("I","ı").replace("İ","i").lower()


def stats(rows):
    return dict(n=len(rows),roots=len({r["root"] for r in rows}),forms=len({r["fold"] for r in rows}),
                docs=len({r["document"] for r in rows}),unique=len({(r["signature"],r["slot"]) for r in rows}),
                status=Counter(r["status"] for r in rows),choice=Counter(r["selector"] for r in rows),
                matched_roots=sum(r["proposal_root"] for r in rows),matched_typed=sum(r["proposal_typed"] for r in rows))


def mids(key):
    return [m for m,_ in json.loads(key)[2]]


def compare(r):
    left,right=mids(r["gold_key"]),mids(r["proposal_key"])
    if left and left[0]=="NUMBER_PL" and "POSS_3_PLUR" in left and \
            right==["POSS_3_SING" if t=="POSS_3_PLUR" else t for t in left]:
        return "possessor_number"
    if {tuple(left),tuple(right)}=={("CASE_ACC",),("POSS_3_SING",)}:
        return "case_or_possession"
    return "other"


def audit():
    run=HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text().strip()
    ledger=run/"bicimler.jsonl.gz"
    require(digest(ledger)==read(run/"receipt.json")["outputs"][ledger.name] and
            digest(LEDGER)==read(LEDGER.parent/"receipt.json")["outputs"][LEDGER.name],"Kaynak")
    new=[r for r in lines(ledger) if r["surface"]=="new" and r["comparable"]]
    strict=[r for r in new if not r["reference"]["lemma"] and not r["pool"]["lemma"]]
    typed=[r for r in strict if r["lexicon"]=="typed"]
    derived=[r for r in typed if r["inflected"] and r["pos"]!="PROPN"]
    seen=[r for r in derived if r["positive"]["shape"]]
    raw={fold(r["raw"]) for r in lines(LEDGER) if r["group"]==0}
    raw.update(fold(w) for r in read(AUTH) for w in r["words"])
    unseen=[r for r in seen if r["root"] not in raw]
    groups=dict(strict=strict,typed=typed,derived=derived,positive_pattern=seen,also_not_raw=unseen)
    diff=[r for r in seen if r["selector"]=="different"]
    details=[]
    for r in derived:
        details.append(dict(address=r["address"],raw=r["raw"],root=r["root"],document=r["document"],
            seen_pattern=r["positive"]["shape"],root_as_word=r["root"] in raw,
            status=r["status"],selector=r["selector"],reference=r["gold_key"],proposal=r["proposal_key"],
            contrast=compare(r) if r["selector"]=="different" else None))
    obj=dict(phase="P436",run=run.name,posthoc=True,applied=False,training_applied=False,
             groups={k:stats(v) for k,v in groups.items()},differences=stats(diff),
             contrast={k:stats([r for r in diff if compare(r)==k]) for k in sorted({compare(r) for r in diff})},
             details=details)
    target=HERE/"desen_kesisimi.json"
    if target.exists():
        require(obj==read(target),"Döküm")
    else:
        write(target.name,obj)
    print(obj["groups"]["positive_pattern"],obj["groups"]["also_not_raw"])
    print(obj["contrast"])


if __name__=="__main__":
    audit()
