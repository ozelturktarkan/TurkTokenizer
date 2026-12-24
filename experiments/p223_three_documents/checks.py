from collections import Counter
from types import SimpleNamespace

from a23.runtime import BoundGate
from experiments.p180_bulk_admission.model import Gate as Parent
from experiments.p181_path_support.combined import CombinedGate
from experiments.p181_path_support.functional import FunctionalGate
from experiments.p181_path_support.model import Gate as WitnessGate
from experiments.p184_compound_gate.model import Gate as CompoundGate
from experiments.p185_plural_owner.model import Gate as OwnerGate
from experiments.p222_external_witness.gate import keys, value
from .material import distinct, load_material
from .pilot import build_gate, same_bpe


def check():
    groups, cases, _, _ = load_material()
    if Counter(r["cohort"] for r in cases) != {"person":9, "organization":1, "place_org":33}:
        raise ValueError("P223 panel büyüklüğü farklı")
    sample = groups["Tabanlıoğlu"]
    assert distinct(sample, "other", set())
    assert not distinct(sample, sample[1]["document"], set())
    assert not distinct([sample[0],sample[0]], "other", set())
    assert not distinct([sample[0], dict(sample[1], text=sample[0]["text"])], "other", set())
    assert same_bpe({"route":"BPE","ids":[1,2]}, {"route":"BPE","ids":[1,2],"accepted":False})
    assert not same_bpe({"route":"BPE","ids":[1,2]}, {"route":"BPE","ids":[2,1],"accepted":False})

    # Exercise N document votes and frequency increments on invented data only.
    name = "Örnekoğlu"
    path = '["örnekoğlu","PROPN",[],"PROPN"]'
    base = SimpleNamespace(frequencies={"words":{}, "paths":{}})
    parent = Parent(base, {"tables":[{}, {}, {}, {}], "weights":[1,1,0,0]})
    combined = CombinedGate(parent, WitnessGate(parent, {}, {}), FunctionalGate(parent, None, {}))
    bound = BoundGate(OwnerGate(CompoundGate(combined, [])), scorer_id="s", a1_contract_id="a", model_id="test")
    donors = [dict(raw=name, key=path, document=str(i), text=f"Metin {i}") for i in range(3)]
    votes = {k:{} for k in keys(name, path)}
    for n in (1,2,3):
        _, fork, terms = build_gate(bound, donors[:n], "target", set(), votes, .9, "fixture")
        assert fork.base.frequencies["words"][name][path] == fork.base.frequencies["paths"][path] == n
        expected = value({str(i):[(True, str(i))] for i in range(n)}, .9)
        assert all(term["updated"] == expected for term in terms)
    assert votes == {k:{} for k in keys(name, path)} and base.frequencies == {"words":{}, "paths":{}}
    assert parent.model["tables"] == [{}, {}, {}, {}]
