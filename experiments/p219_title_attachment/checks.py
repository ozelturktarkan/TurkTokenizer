"""Check input coordinates and invented contexts only."""
from morphology_p21 import make_path
from .pilot import examples, measure, p218, prior_panel
from .rules import other_pairs, person_link


def check():
    _, archive, docs = prior_panel()
    rows = examples(docs, p218.names.read(p218.names.parent.p209.PLAN))
    assert len(archive) == 317 and sorted(r["group"] for r in rows) == ["organization", "person", "person"]
    left = ("Bir", "Divan", "Başkanı", "Ece")
    assert person_link(left, (",",)) == dict(title="divan başkanı", peer="Ece", position="soyadı")
    assert person_link(("Milletvekili", "Oya"), (".",))["peer"] == "Oya"
    for prefix in (("Başkanı", "Ece"), ("Divan", "Başkanı", ",", "Ece"), ("Milletvekili", "biri"),
                   ("Grup", "Başkanı", "Ece", "Örnek", "ile")):
        assert not person_link(prefix, (".",))
    assert person_link(("Genel", "Müdürü"), ("Örnek", "."))["position"] == "ön ad"

    foreign = ("Holding", "ve", "Grup", "Başkanı", "Ece", "Örnek", "geldi")
    assert not person_link(("Ödülü",), foreign)
    assert other_pairs(("Ödülü",), foreign) == [dict(title="grup başkanı", first="Ece", surname="Örnek")]
    key = make_path("yılmaz", "PROPN", [], "PROPN")["key"]
    phrase = "Divan Başkanı Ece Yılmaz geldi."
    start = phrase.index("Yılmaz")
    row = dict(word="yılmaz", text=phrase, start=start, end=start+len("Yılmaz"), reference=key)
    def lookup(_, opened):
        return ({key:[[42]]} if opened else {}, True)
    arm = measure(row, lookup)
    assert arm["proposed_ids"] == [42] and arm["exact_original"]
    assert not (arm["old_ids"] or arm["closed_ids"] or arm["masked_ids"] or arm["masked_link"])
    assert not measure(row, lambda *_: ({key:[[42],[43]]}, True))["proposed_ids"]
