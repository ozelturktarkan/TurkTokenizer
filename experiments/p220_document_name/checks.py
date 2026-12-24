"""Source coordinates and invented names only; never launch the pilot here."""
from morphology_p21 import make_path
from .pilot import inspect_document, p218, read
from .rules import Memory
from .source import load_documents


def check():
    documents = load_documents(read(p218.names.parent.p209.PLAN))
    assert len(documents) == 3
    key = make_path("örnek", "PROPN", [], "PROPN")["key"]
    def lookup(_, opened):
        assert opened
        return {key: [[91]]}, True

    def sentence(sid, words):
        tokens = words.split()
        i = tokens.index("Örnek")
        start = words.index("Örnek")
        return dict(sentence=sid, text=words, tokens=tokens,
                    target=dict(token=i, start=start, end=start+5, role=sid, reference=key))
    rows = [sentence(str(i), text) for i, text in enumerate([
        "Oya Örnek geldi", "Milletvekili Oya Örnek geldi", "Oya Örnek döndü",
        "Ece Örnek geldi", "Oya Örnek Vakfı kapandı", "Oya Örnek konuştu"])]
    arms = inspect_document("a", rows, lookup)
    assert [r["physical"]["selected"] for r in arms] == [[], [], [91], [], [], [91]]
    assert arms[3]["evidence"]["surname_only"] and arms[4]["evidence"]["without_org_guard"]
    assert arms[2]["evidence"]["witness"]["sentence"] == arms[5]["evidence"]["witness"]["sentence"] == "1"
    assert not inspect_document("b", rows[-1:], lookup)[0]["physical"]["selected"]
    assert not inspect_document("a", rows[2:3], lookup)[0]["physical"]["selected"]
    assert not inspect_document("a", rows[:3], lambda *_: ({key: [[91], [92]]}, True))[-1]["physical"]["selected"]
    assert not inspect_document("a", rows[:3], lambda *_: ({key: [[91]]}, False))[-1]["physical"]["selected"]
    memory = Memory("a")
    memory.observe(["Milletvekili", "Oya", "Örnek", "Vakfı"], 2, "1")
    assert not memory.witnesses
