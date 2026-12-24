"""Kullanıcı koşusunda P421'in sayım mantığını sınar. Morfolojiye müdahale etmez."""
from .hazirla import require
from .karsilastir import MODES, result_at, matches


def tests():
    passed = []
    def check(ok, name):
        require(ok, name)
        passed.append(name)

    row = dict(aligned=True, search_complete=True, owner_paths=["a"], head_paths=["b"],
               pairs=[["a", "b"]], rf="hypothesis", rf_pairs=[["a", "b"]],
               modes={m: dict(state="defer" if m == "TK" else "hypothesis") for m in MODES})
    check(result_at(row, "P419") == "hypothesis", "Başlangıç")
    check(result_at(row, "TK") == "defer", "Yeni askıya alma")
    for prop, value, expected in (
            ("aligned", False, "alignment"), ("search_complete", False, "incomplete"),
            ("owner_paths", [], "missing_role"), ("head_paths", [], "missing_role"),
            ("pairs", [], "no_pair"), ("rf", "blocked", "scope"),
            ("rf_pairs", [], "pair_filtered"), ("rf", "supported", "supported")):
        check(result_at({**row, prop: value}, "TK") == expected, prop + " · " + expected)
    spec = dict(left=["sen", "PRON", "PRON"], suffix=["POSS_2_SING"])
    check(matches('["sen","PRON",[["CASE_GEN","-"]],"PRON"]', spec, True), "Kişi zamiri")
    check(not matches('["sen","NOUN",[["CASE_GEN","-"]],"NOUN"]', spec, True), "Eş biçimli ad")
    check(matches('["ses","NOUN",[["POSS_2_SING","-"]],"NOUN"]', spec, False), "İyelik")
    check(not matches('["ses","NOUN",[["POSS_3_SING","-"]],"NOUN"]', spec, False), "Yanlış kişi")
    return passed
