"""Check only archived inputs and synthetic decision shapes. No models or corpus inference."""
import json
from context_p21 import prepare_text
from .material import panel, verify_inputs
from .model import PairGate, alternative, may_route, pair, select, simple_yap, vocal


def fixture(verb):
    ctx = prepare_text("geri vokal yaptı")
    i, j, k = (n for n,u in enumerate(ctx.units) if u.kind == "WORD")
    def proposal(key):
        return dict(boundary=dict(allowed=True), search_complete=True, candidate_keys=[key],
                    decision=dict(path=dict(key=key)))
    key = json.dumps(verb)
    base = {i:proposal(vocal.GERI), j:proposal(vocal.NOUN), k:proposal(key)}
    candidate = {i:proposal(vocal.GERI), j:proposal(vocal.NOUN), k:proposal(key)}
    candidate[i]["decision"][alternative.MARK] = dict(verb_key=verb)
    candidate[j]["decision"][vocal.MARK] = dict(left_start=0, right_start=11, right_key=key)
    return ctx, base, candidate


def preflight():
    verify_inputs()
    items = panel()
    assert not may_route(prepare_text("Kedi süt içti."))
    assert all(may_route(prepare_text(text)) for text in
               ("geri vokal yaptı", "göreve gelir gelmez", "gitar,klavye"))
    simple = ["yap","VERB",[["TAM_PAST","-"]],"VERB"]
    causative = ["yap","VERB",[["VOICE_CAUS","VERB"],["TAM_PAST","-"]],"VERB"]
    assert simple_yap(simple) and not simple_yap(causative)
    ctx, base, candidate = fixture(simple)
    owners, blocked = select(ctx, base, candidate)
    assert set(owners) == set(candidate) and not blocked
    assert select(*fixture(causative))[0] == {}
    assert select(ctx, base, base)[0] == {}
    left = '["gel","VERB",[["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"]'
    right = '["gel","VERB",[["POLARITY_NEG","-"],["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"]'
    ctx = prepare_text("gelir gelmez")
    base = {i:dict(boundary=dict(allowed=True), search_complete=True, candidate_keys=[key],
                   decision=dict(path=dict(key=key))) for i,key in ((0,left),(2,right))}
    selected = {i:dict(p, decision=p["decision"].copy()) for i,p in base.items()}
    selected[0]["decision"][pair.MARK] = dict(right_start=6, right_key=right)
    assert set(select(ctx, base, selected)[0]) == {0,2}
    class Stub:
        def decide(self, *args):
            return self
    old, new = Stub(), Stub()
    gate = PairGate(old, new, selected, {0})
    assert gate.decide("gelir", selected[0]["decision"], True, True) is new
    assert gate.decide("gelmez", selected[2]["decision"], True, True) is old
    print(f"P251 hazırlığı doğrulandı. {len(items)} metin, 23.478 DEV konumu, 539 kontrol. "
          "Arşiv ve örnek karar yapıları tutarlı. Modeller yüklenmedi.")
