"""One live tokenizer probe and fabricated scores only. No experiment or training."""
import math

from .pilot import SEEDS, third_input, tokenizer
from .report import ARMS, summarize


def check():
    tok = tokenizer()
    prefix = "Çocuklar bahçeye çıktılar "
    row = dict(id="probe", prefix=prefix, target="sonra")
    ids = third_input(tok, row)
    assert ids == third_input(tok, dict(row, target="başka")) and tok.decode(ids) == prefix
    fake = {}
    for seed in SEEDS:
        for arm in ARMS:
            loss = 4 if arm == "BPE" else 3
            doc = dict(bytes=1, samples=1, nats=loss*math.log(2))
            fake[seed,arm] = dict(arm=arm, seed=seed, init_sha256=f"i{seed}", schedule_sha256=f"s{seed}",
                                  steps=384, train_bytes=100, parameters=1, padded_slots=96,
                                  train_seconds=0., peak_allocated_mib=0.,
                                  final=dict(bpb=loss, first_byte_bits=loss, bytes=2, docs={"x":doc,"y":doc}))
    expected = dict(steps=384, train_bytes=100, parameters=1, padded_slots=96, dev_bytes=2)
    a,b,c = summarize(fake, SEEDS, expected)["comparisons"]
    assert a["winner"] is None and a["ci"] == [0.,0.] and b["winner"] == "P197" and c["winner"] == "P185"
    fake[145,"P197"]["schedule_sha256"] = "wrong"
    try:
        summarize(fake, SEEDS, expected)
    except ValueError:
        return
    raise AssertionError("Farklı eğitim sırası kabul edildi")
