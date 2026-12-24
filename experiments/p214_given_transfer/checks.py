"""Synthetic source, leakage, and paired action checks. No panel scored here."""
import io
import json

from experiments.p180_bulk_admission.run import sig
from .pilot import measure, p213, NEGATIVE
from .report import render
from .transfer import collect, extract


def check():
    def word(raw, gold, line):
        return dict(raw=raw, gold=gold, original_gold=gold, quality_status="ORIGINAL", source_line=line)
    tokens = [word("avukat", "avukat+Noun+A3sg+Pnon+Nom", 1),
              word("Ece", "Ece+Noun+Prop+A3sg+Pnon+Nom", 2),
              word("Çetin’in", "Çetin+Noun+Prop+A3sg+Pnon+Gen", 3)]
    doc = "D"
    first = dict(id="D1", document=doc, tokens=tokens)
    second = dict(id="D2", document=doc, tokens=[word("ve", "ve+Conj", 4)] + tokens)
    target = dict(id="P1", document="P", tokens=[word("başka", "başka+Adj", 12)])
    plan = dict(fit_documents=[], threshold_documents=[], dev_documents=[], context_by_id={})
    locations = {"D1": 2, "D2": 2}
    def gather(rows, selected=plan):
        return collect(rows, {"P"}, selected, doc, locations)
    source = gather([first, second, target])
    assert len(source["mentions"]) == 2 and source["documents"] == [doc]
    assert extract([*tokens[:2], dict(tokens[2], quality_status="REPAIRED")], 2) is None
    assert extract([word("yer", "yer+Noun+A3sg+Pnon+Nom", 1), *tokens[1:]], 2) is None
    assert extract([tokens[0], word("Ece", "ece+Noun+A3sg+Pnon+Nom", 2), tokens[2]], 2) is None
    assert not gather([first, target, dict(target, document=doc, id="D3")])["mentions"]
    assert not gather([first, target], dict(plan, threshold_documents=[doc]))["mentions"]
    phrase = " ".join(t["raw"] for t in tokens)
    assert not gather([first, target], dict(plan, context_by_id={"V": sig(phrase)}))["mentions"]
    assert not collect([first], {doc}, plan, doc, locations)["mentions"]

    def path(lemma, pos, event):
        return json.dumps([lemma, pos, [[event, "-"]], pos], ensure_ascii=False)
    gen, poss = [path("kaya", "PROPN", e) for e in ("CASE_GEN", "POSS_2_SING")]
    noun = path("kaya", "NOUN", "CASE_GEN")
    pool = {"proper": {gen: [[10, 20]], poss: [[10, 21]]}, "noun": [noun]}
    pools = {"kayanın": {"inventory": pool}}
    def morph(token):
        return [("ekip", "NOUN", "NOUN", ())] if token == "ekip" else []
    prev = ["abstain", []]
    def row(at, tail, verb, linked):
        evidence = dict(first="ece", link="genitive_relative" if linked else None, nearby=verb,
                        verb=verb if linked else None, reason="ön ad veya ad çifti tanığı yok")
        return dict(sentence=at[0], token=at[1], document="P", text="Ece Kaya’nın " + tail,
                    start=4, end=4+len("Kaya’nın"), word="kayanın", reference=gen, current=prev,
                    window=prev, proper_ids={}, physical_correct=False, evidence=evidence)
    yes = row(p213.POSITIVE, "çalıştırdığı ekip.", "çalıştırdığı", True)
    no = row(NEGATIVE, "hatalarıyla oynadık.", "oynadık", False)
    def score(rows, witnesses=source, forms=pools):
        return measure(rows, forms, witnesses, morph, io.StringIO())
    result = score([yes, no])
    assert result["counts"]["positive"] == result["counts"]["negative"] == 1
    assert result["focus"][0]["proper_ids"] == {gen: [[10,20]]}
    assert result["focus"][1]["window"][0] == "PROPN" and result["focus"][1]["current"] == prev
    assert not score([yes], dict(source, mentions=[]))["changes"]
    same_surname = dict(source, mentions=[dict(source["mentions"][0], surname="kaya")])
    assert not score([yes], same_surname)["changes"]
    assert not score([dict(yes, document=doc)])["changes"]
    assert not score([yes], dict(source, mentions=[dict(source["mentions"][0], first="ayşe")]))["changes"]
    ambiguous = dict(pool, proper={gen: [[10,20], [11,20]], poss: [[10,21]]})
    assert not score([yes], forms={"kayanın":{"inventory":ambiguous}})["changes"]
    assert score([dict(yes, reference=noun)])["counts"]["false_proper"] == 1
    old = dict(yes, current=["PROPN", [gen]], proper_ids={gen:[[10,20]]}, physical_correct=True)
    assert score([old])["counts"]["previous_physical_preserved"] == 1
    assert "Öznenin eylemi" in render(dict(**result, success=True, witness=source))
