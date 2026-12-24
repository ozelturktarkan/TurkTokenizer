from collections import Counter
from math import isclose

from a23.runtime import Tokenizer
from context_p21 import prepare_text
from experiments.p166_pair_local.run import read
from experiments.p176_poss_acc_refit import model
from experiments.p179_object_phrase.model import ACC, BASE, P178, POSS, Scorer, phrase
from experiments.p179_object_phrase.pilot import LENTIL, STOCK, keyed, pair_key, trace


def check():
    old = Tokenizer()
    scorer = Scorer(old.scorer, old.analyzer)
    readings = keyed(read(BASE/"review.json"))
    archived = keyed(read(P178/"dev-id-decisions.json"))
    if (Counter(r["reading"] for r in readings.values()) != {ACC:20, POSS:51, None:6}
            or readings[LENTIL]["reading"] != ACC or readings[STOCK]["reading"] != POSS
            or not readings.keys() <= archived.keys()):
        raise ValueError("P178 inceleme hedefleri uyuşmuyor")
    for ident,root,side,kind,affix in ((LENTIL,"mercimek",ACC,"simple",223449),(STOCK,"su",POSS,"compound",224952)):
        row = archived[ident]
        evidence = trace(row, scorer)
        if not evidence or evidence["kind"] != kind:
            raise ValueError(f"Özgün cümlede nesne kapsamı farklı {ident}")
        keys = evidence["keys"]
        chosen = lambda scores: keys[max(range(len(keys)), key=scores.__getitem__)]
        if (chosen(evidence["before"]) != row["P178"]["key"] or chosen(evidence["after"]) != pair_key(root, side)
                or evidence["changed"] != (kind == "simple") or
                model.reference_id(scorer.provider.candidates(row["raw"]), pair_key(root, side), old.codec, row["raw"]) != affix):
            raise ValueError(f"Özgün A3 yolu veya fiziksel ID farklı {ident}")
        acc, poss = (keys.index(pair_key(root, s)) for s in (ACC, POSS))
        gaps = [evidence[stage][acc]-evidence[stage][poss] for stage in ("before", "after")]
        print(f"{row['raw']} · belirtme eksi iyelik {gaps[0]:+.4f} → {gaps[1]:+.4f}")
    cases = [
        ("Süzülmüş suyu ilave edin.", "suyu", "simple"),
        ("Tavuk suyu ilave edin.", "suyu", "compound"),
        ("Haşlanmış su mercimeği ilave edip karıştırın.", "mercimeği", "compound"),
        ("Haşlanmış mercimeği dağılmadan haşlayın.", "mercimeği", None),
        ("Köyün haşlanmış mercimeği ilave edilmiştir.", "mercimeği", None),
        ("Aşçının haşlanmış mercimeği ilave edip etmediğini sordum.", "mercimeği", None),
        ("Haşlanmış mercimeği ilave edilmeli.", "mercimeği", None),
        ("Haşlanmış mercimeği, ilave edip karıştırın.", "mercimeği", None),
        ("Mercimeği ilave edin.", "Mercimeği", None),
        ("Haşlanmış pirinci ilave edin.", "pirinci", None),  # Multiple stem paths.
    ]
    for text,raw,kind in cases:
        plan = prepare_text(text)
        u, = [u for u in plan.units if text[u.start:u.end] == raw]
        words = plan.words(u)
        keys = sorted({p["key"] for p in scorer.provider.candidates(raw)["paths"]})
        link = phrase(words, u.index, keys)
        before = model.Scorer.score(scorer, words, u.index, keys)
        after = scorer.score(words, u.index, keys)
        if (link and link["kind"]) != kind or (after != before) != (kind == "simple"):
            raise ValueError("Karşı örnekte beklenmeyen müdahale "+text)
        if after.local != before.local or not isclose(sum(before.total),sum(after.total),abs_tol=1e-10):
            raise ValueError("A3 puan bileşenleri değişti "+text)
        if any(not isclose(t,l+c,abs_tol=1e-10) for t,l,c in zip(after.total,after.local,after.context)):
            raise ValueError("A3 puan toplamı tutarsız "+text)
    return len(cases)
