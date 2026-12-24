"""Only validate existing records and tiny synthetic decision structures."""
from collections import Counter

from .fit import choose
from .material import (N_FOLDS, assign_folds, contrast_refs, shared_rows, split_fold,
                       training_rows, verify_inputs)
from .model import validate_limits


def structures():
    sample = [dict(document=d,signature=s,id=str(i)) for i,(d,s) in enumerate(
              [("a","1"),("b","1"),("b","2"),("c","2"),("d","3"),("e","4")])]
    groups = assign_folds(sample,2)
    assert groups["a"] == groups["b"] == groups["c"]
    assert groups == assign_folds(list(reversed(sample)),2)
    for k in range(2):
        split_fold(sample,groups,k)
    fixtures = [dict(document=str(i),signature=str(i),status="correct",score=.9,
                     split="fit" if i < 2 else "threshold") for i in range(4)]
    good = [dict(x,score=.8) for x in fixtures]
    bad = [dict(x,status="wrong",score=.5) for x in fixtures]
    assert choose(good+bad,fixtures,.3)["threshold"] == .8
    assert choose(good+bad,fixtures,None)["threshold"] is None
    assert choose(good+bad,fixtures[:-1],.3)["threshold"] is None
    assert choose(good+[dict(x,score=.8) for x in bad],fixtures,.3)["threshold"] is None
    assert choose(good+bad,fixtures,.85)["threshold"] is None
    validate_limits({"a":.2,"b":None},{"a":.3,"b":None})
    for t in ({"a":.1,"b":None},{"a":.3,"b":.8}):
        try:
            validate_limits({"a":.2,"b":None},t)
        except ValueError:
            continue
        raise AssertionError("P254 kapsam koruması")


def preflight():
    verify_inputs()
    structures()
    rows = training_rows()
    assignment = assign_folds(rows)
    sizes = [len(split_fold(rows,assignment,i)[1]) for i in range(N_FOLDS)]
    assert sum(sizes) == len(rows)
    assert Counter(r["status"] for r in rows if r["family"]=="other_nominal") == {"correct":550,"wrong":272}
    shared, other = shared_rows(), contrast_refs()
    assert not {(r["id"],r["unit"]) for r in shared} & {(r["id"],r["unit"]) for r in other}
    print(f"P254 hazırlığı doğrulandı. {len(assignment)} TRAIN belgesi, grup boyutları {sizes}. "
          f"CALIB konumları ayrı ({len(shared)} ortak, {len(other)} ek). "
          "Model yüklenmedi, eğitim ve DEV ölçümü yapılmadı.")
