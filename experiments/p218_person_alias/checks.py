from morphology_p21 import make_path
from .pilot import examples, names
from .rules import person_link, propose


def check():
    # Read source spans/annotations only. No tokenizer or measured inference.
    rows = examples(names.read(names.parent.p209.PLAN))
    assert sorted(r["group"] for r in rows) == ["negative"]*2 + ["positive"]*2 + ["reference"]*2
    key = make_path("yılmaz", "PROPN", [], "PROPN")["key"]
    link = person_link(("bir", "kaynakçı", "Ece"), ("geldi",))
    assert link and link["position"] == "soyadı"
    assert person_link(("Genel", "Müdürü"), ("Örnek", "geldi"))["position"] == "ön ad"
    assert person_link(("Genel", "Müdürü", "Ece", "dedi", ","), ("bir", "sorun")) is None
    assert person_link(("kaynakçı",), ("bir", "kişi")) is None
    assert person_link(("Genel", "Müdürü"), ("Bankası",)) is None
    assert propose("yılmaz", link, {key: [[23]]}, True) == [23]
    assert not propose("yılmaz", None, {key: [[23]]}, True)
    assert not propose("yılmaz", link, {key: [[23], [24]]}, True)
    assert not propose("yılmaz", link, {key: [[23]]}, False)
    assert not propose("yılmaz", link, {}, True)
    control_key = make_path("hakan", "PROPN", [], "PROPN")["key"]
    assert not propose("hakan", link, {control_key: [[23]]}, True)
