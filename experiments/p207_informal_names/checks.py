from types import SimpleNamespace

from .pilot import add_counts, inspect, panel
from .probe import Inventory, Probe, Reading, known_index, nominal, spellings, unmark
from .report import ratio
from collections import Counter


def check():
    stem = "İlay"
    index = {"ilay":{stem}}
    assert spellings("ilaya", index) == ["İlay'a", "İlaya"]
    assert "İlaylar'a" in spellings("ilaylara", index)
    assert unmark("Işık’a") == "ışıka" and unmark("İlay'a") == "ilaya"
    assert not spellings("ilay", index) and not spellings("ormana", index)
    assert nominal([("POSS_2_SING","-"), ("CASE_DAT","-")])
    assert not nominal([]) and not nominal([("DERIV","VERB")])
    ref = dict(root_pos="PROPN", final_pos="PROPN", events=[("CASE_DAT","-")])
    assert panel("İlay’a", ref) == "controlled_proper" and panel("ilaya",ref) == "natural_proper"
    assert not panel("İLAY’A", ref)
    assert panel("ormana", dict(ref, root_pos="NOUN", final_pos="NOUN")) == "natural_common"
    p = Reading("gold", (12, 14))
    empty = Inventory(True, frozenset(), frozenset())
    anchor = Inventory(True, frozenset({"gold"}), frozenset({p}))
    obs = empty, {p:"İlay'a"}, True
    hit = inspect("controlled_proper","gold",obs,anchor)
    assert hit["outcome"] == hit["physical_outcome"] == "recovered"
    assert inspect("controlled_proper","gold",obs,empty)["physical_outcome"] == "original_reference_unavailable"
    assert inspect("natural_proper","other",obs)["outcome"] == "missed"
    assert inspect("natural_proper","gold",(anchor,obs[1],True))["outcome"] == "already_present"
    assert inspect("natural_common","common",(anchor,obs[1],True))["outcome"] == "no_false_open"
    assert inspect("natural_common","common",(empty,obs[1],False))["outcome"] == "incomplete"
    common = Inventory(True, frozenset({"common"}), frozenset())
    c = Counter()
    add_counts(c, inspect("natural_common","common",(common,obs[1],True)))
    assert c["false_open"] == c["false_with_noun"] == c["new_paths"] == 1
    assert ratio(0, 0).endswith("(örnek yok)")

    def root(ident, text):
        return dict(kind="ROOT", lexeme_id=ident, surface_hex=text.encode().hex())
    entries = [root("proper", stem), root("derived", "Orman")]
    lex = SimpleNamespace(pos="PROPN", lemma=stem, attrs=set())
    analyzer = SimpleNamespace(replay_lexemes={"proper":lex,"derived":lex}, name_readings={"derived":{}})
    path = dict(root_pos="PROPN", final_pos="PROPN", events=ref["events"], key="gold", parts=[
        dict(kind="ROOT", lexeme_id="proper", key="stem", surface=stem), dict(kind="LAYOUT", surface="'"),
        dict(kind="AFFIX", key="dat", surface="a")])
    analyzer.candidates = lambda form: dict(search_complete=True, paths=[path] if form == "İlay'a" else [])
    codec = SimpleNamespace(entries=entries, lookup={("ROOT","stem"):12, ("AFFIX","dat"):14},
                            encode_bytes=lambda b:[13], decode=lambda ids: "".join({12:stem,13:"'",14:"a"}[i] for i in ids))
    runtime = SimpleNamespace(codec=codec, analyzer=analyzer)
    assert known_index(runtime) == (index, {"ilay"}, {"proper"})
    probe = Probe(runtime)
    base, variants, complete = probe.observe("ilaya")
    assert complete and not base.keys and variants == {p:"İlay'a"}
