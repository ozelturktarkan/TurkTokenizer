"""Synthetic structural checks only, no training or real corpus evaluation."""
import math
import torch
from .data import ARMS, CAP, cut, choose, encode_pair
from . import lm
from .report import compare


def check():
    text = "Bütün çocuklar sabah erkenden bahçeye çıktı bugün."
    prefix, tail = cut("1", text)
    assert text.startswith(prefix + tail) and prefix.endswith(" ") and 0 < len(tail.encode()) <= 16
    selected, audit = choose({"train":{"1":("a", text)}, "dev":{"2":("b", text[0].lower()+text[1:])}}, CAP)
    assert audit["shared_sentences_excluded"] == 1 and not any(selected.values())
    rows = [dict(id="1", doc="x", target="çiçek", P185=[801,802], BPE=[9,11,15]),
            dict(id="2", doc="y", target="çilek", P185=[801,802], BPE=[9,11,15])]
    torch.set_num_threads(1)
    torch.manual_seed(198)
    model = lm.LanguageModel().eval()
    a, b = (lm.tensors(rows, arm) for arm in ARMS)
    assert a[0].shape == b[0].shape and torch.equal(a[2], b[2])
    raw = list(rows[0]["target"].encode())
    assert a[2][0,:len(raw)].tolist() == raw
    assert a[0][0,:len(raw)+2].tolist() == [801,802,lm.START,*[lm.BYTE+x for x in raw[:-1]]]
    with torch.inference_mode():
        scores = model(a[0], a[1])
        # Targets differ beginning at the fourth byte. Their first four predictions
        # (including the differing byte itself) can only see identical histories.
        first_diff = next(i for i,(x,y) in enumerate(zip(raw,rows[1]["target"].encode())) if x!=y)
        torch.testing.assert_close(scores[0,:first_diff+1], scores[1,:first_diff+1])
        noisy = a[0].clone()
        noisy[noisy == lm.PAD] = 42
        again = model(noisy, a[1])
        torch.testing.assert_close(scores[a[2]!=-100], again[a[2]!=-100])
        model.head.weight.zero_()
        model.head.bias.zero_()
        uniform = lm.evaluate(model, a, rows)
    assert math.isclose(uniform["bpb"], 8, abs_tol=1e-5)
    seed = lm.SEEDS[0]
    mock = {(seed,arm):dict(init_sha256="i",parameters=1,schedule_sha256="o",steps=1,
                            train_bytes=1,padded_slots=1,final=uniform) for arm in ARMS}
    same = compare(mock, [seed], {"dev_bytes":uniform["bytes"]})
    assert same["delta"] == 0 and same["document_ci95"] == [0,0]
    mock[seed,"BPE"]["steps"] = 2
    try:
        compare(mock, [seed], {"dev_bytes":uniform["bytes"]})
    except ValueError:
        pass
    else:
        raise AssertionError("Eşit olmayan bütçe reddedilmedi")
    from experiments.p185_plural_owner.model import tokenizer
    actual = encode_pair(tokenizer(), "Çocuklar bahçeye çıktılar ")
    assert actual["P185"] != actual["BPE"]
