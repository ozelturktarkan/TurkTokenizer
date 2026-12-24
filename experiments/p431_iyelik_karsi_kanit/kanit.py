"""Karşı kanıt yalnız aynı ilgi–iyelik çiftinin kanonik anahtarlarından gelir."""
from experiments.p418_tamlayan_tamlanan.bag import THIRD
from experiments.p420_tamlayan_turu_kisi.uyum import parse

CASES = {"CASE_ACC","CASE_DAT","CASE_LOC","CASE_ABL","CASE_GEN","CASE_INS"}


def plural_owner(p):
    if p.final not in ("NOUN","PROPN","PRON") or not p.owners:
        return False
    stem = p.events[:-1]
    if stem and stem[-1].startswith("POSS_"):
        stem = stem[:-1]
    return stem[-1:] == ("NUMBER_PL",)


def evidence(pairs, flagged):
    links = []
    for a,b in pairs:
        left, right = parse(a),parse(b)
        if right.poss in THIRD and right.poss in left.owners:
            links.append((left,right))
    heads = {p.key:p for _,p in links}
    outer = {k:p.events[-1] for k,p in heads.items()
             if p.final in ("NOUN","PROPN","PRON") and p.events[-2:-1] == (p.poss,)
             and p.events[-1] in CASES}
    # İyelik taşıyan bir adıl kendi başına yeterli değil. Tamlayanın dış ad katmanında çoğul aranır.
    quantity = [[left.key,right.key] for left,right in links if plural_owner(left)
                and right.root == right.final == "PRON" and right.poss == "POSS_3_PLUR"
                and right.events[-2:] == ("NUMBER_PL","POSS_3_PLUR")]
    all_case = bool(heads) and len(outer)==len(heads)
    signal = dict(case_any=bool(outer),case_all=all_case,quantifier=bool(quantity),
                  joint=bool(quantity) or all_case)
    review = ("outside" if not heads else "not_flagged" if not flagged else
              "both" if all_case and quantity else "outer_case" if all_case else
              "quantifier" if quantity else "rival")
    return dict(eligible=bool(heads),heads=sorted(heads),outer=outer,quantity=quantity,
                signal=signal,review=review,selected=False)
