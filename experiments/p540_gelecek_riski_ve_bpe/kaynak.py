"""Karar dosyası kapandıktan sonra kaynakla uyumu ve karşı kanıtı sınıflandır."""
from .bag import ADJ, BASE, MODES, role
from .hazirla import PARTS, require
from experiments.p521_dort_dal_uyumu.bag import parse
from experiments.p521_dort_dal_uyumu.olcum import pack


def diagnose(a,row,key,part):
    facts=row["facts40"]
    source=role(parse([key])[0])
    start=row["rule40"][BASE]
    joint=row["rule40"]["ek40"]
    require(key in row["candidates"] and (part==PARTS[3])==(row[BASE]==[key]),a+" P539 kaynak")
    available={k for vs in facts["pool"].values() for k in vs}
    # Kaynak okumasının denendiği aşama ile dilbilgisel şüphe ayrı tutulur.
    if row["ek40"]==[key]:
        stage="korundu" if row[BASE]==[key] else "kazanıldı"
    elif row[BASE]==[key]:
        stage="kaybedildi"
    elif key not in available:
        stage="uyumlu rakip kümesi dışında"
    elif not facts["scores"].get(source):
        stage="rakip için ek kanıt yok"
    elif facts["blocked"]:
        stage="çatışma, kişi veya birden fazla yol"
    elif facts["level"]<2:
        stage="yalnız geniş karşılaştırma"
    else:
        stage="başka yol"
    review=(row[BASE]!=[key] and start["role"]==ADJ and source!=ADJ and
            start["own"]>=2 and start["rival"]<2 and not facts["owner_mismatch"])
    return dict(address=a,raw=row["raw"],context=row["context"],group=part,anchor=row["anchor"],
        before=start["role"],proposed=joint["role"],source_role=source,
        baseline=row[BASE][0],proposed_key=row["ek40"][0],reference=key,
        **{m+"_hit":int(row[m]==[key]) for m in MODES},changed=int(row[BASE]!=row["ek40"]),
        candidate_count=len(row["candidates"]),available=int(key in available),stage=stage,
        source_review=int(review),baseline_signal=start["signal"],signal=joint["signal"],
        reason=joint["reason"],proof=pack(facts["proof"]),heads=pack(facts["context"]["heads"]),
        owners=pack(facts["context"]["owners"]),predicates=pack(facts["context"]["predicates"]),
        options=pack(facts["pool"]),lexical=pack(facts["lexical"]))
