"""Small preparation checks using only invented sentences and candidate IDs."""
import io
import json
from unittest.mock import patch

from experiments.p208_context_signals.signals import view
from .pilot import measure
from .report import render
from .rules import decide, pair_bank


def check():
    def path(pos, events):
        return json.dumps(["kaya", pos, [[e, "-"] for e in events], pos], ensure_ascii=False)
    gen, poss, bare = [path("PROPN", ev) for ev in (["CASE_GEN"], ["POSS_2_SING"], [])]
    noun = path("NOUN", ["CASE_GEN"])
    pool = {"proper": {gen: [[10, 20]], poss: [[10, 25]]}, "noun": [noun]}
    bare_pool = {"proper": {bare: [[10]]}, "noun": [path("NOUN", [])]}
    prev = ["abstain", []]
    names = {"ece"}
    def morph(word):
        return [("rapor", "NOUN", "NOUN", ())] if word == "rapor" else []

    def outcome(text, raw, inventory=None, old=prev, given=names, donors=None):
        word = raw.lower().replace("’", "")
        a = text.index(raw)
        left, right = view(text, a, a+len(raw), word)
        if inventory is None:
            inventory = bare_pool if word == "kaya" else pool
        return decide(old, left, right, inventory, given, donors or {}, morph)

    sentence = "Ece Kaya’nın yazdığı rapor yayımlandı."
    loose, strict, clue = outcome(sentence, "Kaya’nın")
    assert strict == ["PROPN", [gen]] and clue["link"] == "genitive_relative" and len(loose[1]) == 2
    assert outcome("ece kayanın yazdığı rapor yayımlandı.", "kayanın")[1] == strict
    assert outcome(sentence, "Kaya’nın", given=set())[1] == prev
    assert outcome(sentence, "Kaya’nın", given=set(), donors={("ece","kaya"): [("D2","S3")]})[1] == strict
    assert outcome("Ece Kaya konuştu.", "Kaya")[1] == ["PROPN", [bare]]
    for text, target in (("Ece Kaya’nın hatasıyla oynadık.", "Kaya’nın"),
                         ("Ece Kaya’nın arkadaşı konuştu.", "Kaya’nın"),
                         ("Ece Kaya, Mert konuştu.", "Kaya"), ("Ece Kaya’ya konuştum.", "Kaya’ya"),
                         ("Ece Kaya konuşmadı.", "Kaya"), ("Ona Ece Kaya dedi.", "Kaya"),
                         ("Ece Kaya’nın yazıldığı rapor.", "Kaya’nın"), ("Ece Kaya’nın yazdığı söylendi.", "Kaya’nın")):
        assert outcome(text, target)[1] == prev, text
    assert outcome("Ece Kaya’nın hatasıyla oynadık.", "Kaya’nın")[0][0] == "PROPN"
    for ambig in ({**pool["proper"], gen: [[10,20],[11,20]]}, {poss: [[10,25]]}):
        assert outcome(sentence, "Kaya’nın", dict(pool, proper=ambig))[1] == prev
    for prior in (["conflict", []], ["NOUN", [noun]], ["PROPN", [gen]]):
        assert outcome(sentence, "Kaya’nın", old=prior)[1] == prior
    # Confirm aggregation, abstention and false positives with identical inputs
    # and different scoring labels. A decision never reads that label.
    left, right = view(sentence, 4, 4+len("Kaya’nın"), "kayanın")
    tokens = dict(document="D", sentence="S", token=1, word="kayanın", text=sentence, start=4,
                  end=4+len("Kaya’nın"), current=prev, reference=gen, proper_ids={}, physical_correct=False)
    rows = [tokens, dict(tokens, reference=noun, sentence="N")]
    log = io.StringIO()
    result = measure(rows, [(left,right)]*2, {"kayanın": {"inventory":pool}}, names, {}, morph, log)
    assert result["counts"]["new_correct_path"] == result["counts"]["new_false_proper"] == 1
    assert result["counts"]["new_wrong_path"] == 1 and result["branches"]["genitive_relative/gain"] == 1
    assert len(log.getvalue().splitlines()) == 2 and "çekimli eylem" in render(dict(result, success=False))

    def sent(doc, sid, *words):
        tokens = []
        for w in words:
            gold = w + "+Noun+Prop+A3sg+Pnon+Nom"
            tokens.append(dict(raw=w, gold=gold, original_gold=gold, quality_status="ORIGINAL"))
        return dict(document=doc, id=sid, tokens=tokens)
    source = [sent("P","p","Ece","Kaya"), sent("P","p2","ortak","metin"),
              sent("X","x","Ece","Kaya","yazdı"), sent("X","x2","ortak","metin"),
              sent("T","t","Ece","Kaya","geldi"), sent("C","c","Ece","Kaya","sordu")]
    plan = dict(fit_documents=["C"], threshold_documents=[], dev_documents=[], context_by_id={})
    with patch("experiments.p213_person_action.rules.records", return_value=iter(source)):
        witnesses = pair_bank([{"document":"P"}], {"ece":{"kaya"}}, plan)
    assert witnesses == {("ece","kaya"): [("T","t")]}
