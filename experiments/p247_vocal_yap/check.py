import json

from context_p21 import prepare_text
from .material import panel, verify_inputs
from .model import attachment, verb_use


def synthetic_link(text, head, verb):
    ctx = prepare_text(text)
    words = [i for i,u in enumerate(ctx.units) if u.kind == "WORD"]
    first, second, third = words
    def proposal(key):
        return dict(decision={"path":{"key":json.dumps(key)}}, search_complete=True,
                    encodable=True, boundary={"allowed":True})
    return attachment(ctx, first, {second:proposal(head), third:proposal(verb)}, "noun_without_independent_cue")[0]


def preflight():
    verify_inputs()
    cases, votes = panel()
    head = ["vokal", "NOUN", [], "NOUN"]
    verb = ["yap", "VERB", [["TAM_PAST","-"]], "VERB"]
    assert synthetic_link("geri vokal yaptı", head, verb)
    assert synthetic_link("geri vokal yapmaya", head, ["yap","VERB",[["VN_MA","-"],["CASE_DAT","-"]],"NOUN"])
    assert not synthetic_link("geri vokal, yaptı", head, verb)
    assert not synthetic_link("geri vokal\nyaptı", head, verb)
    assert not synthetic_link("geri vokal yaptı", ["vokal","VERB",[],"VERB"], verb)
    assert not synthetic_link("geri vokal seslendirdi", head, ["seslendir","VERB",[],"VERB"])
    assert not verb_use(["yapımcı","NOUN",[],"NOUN"])
    print(f"P247 hazırlığı doğrulandı. {len(cases)} ölçüm konumu ve {len(votes)} ayrı tanık belgesi. "
          "Arşiv, CALIB ayrımı ve sentetik bağ kontrolleri geçti.")
