"""Read-only structural checks. No experiment, training or checkpoint evaluation."""
import math
import torch
from experiments.p198_input_lm import data, lm
from .pilot import ARMS, P198, SEEDS, compact, read_news
from .report import render


def check():
    rows = read_news()
    prev = list(data.records(P198/"pairs.jsonl.gz"))
    assert not set(SEEDS) & set(lm.SEEDS) and len(set(SEEDS)) == 3
    assert not {data.content_key(r["prefix"]) for r in rows} & {data.content_key(r["prefix"]) for r in prev}
    assert not {r["doc"] for r in rows} & {r["doc"] for r in prev}
    assert all(0 < len(r["prefix"].encode()) <= data.PREFIX_BYTES and
               0 < len(r["target"].encode()) <= data.TARGET_BYTES for r in rows)
    train = [r for r in prev if r["split"] == "train"]
    assert len(train) == 3072 and sum(len(r["target"].encode()) for r in train) * lm.EPOCHS == 80834
    assert all(len(list(lm.batches(len(train),s))) == 384 for s in SEEDS)
    # Exercise the archival checkpoint read path on a fabricated input only.
    net = lm.LanguageModel()
    net.load_state_dict(torch.load(P198/"145-P185.pt", map_location="cpu", weights_only=True))
    sample = [dict(doc="probe", target="ç", P185=[801,802])]
    probe = lm.evaluate(net, lm.tensors(sample,"P185"), sample)
    assert probe["bytes"] == 2 and math.isfinite(probe["bpb"])
    # A synthetic loss advantage must appear with the correct sign and location.
    mock = {}
    for s in SEEDS:
        for a in ARMS:
            loss = 3 if a == "P185" else 4
            doc = dict(nats=loss*math.log(2), bytes=1, samples=1)
            mock[s,a] = dict(init_sha256=str(s),parameters=5897552,schedule_sha256=str(s),steps=384,
                             train_bytes=80834,padded_slots=589824,
                             final=dict(docs={"a":doc,"b":doc},bytes=2,bpb=loss,first_byte_bits=loss))
    c = compact(mock,SEEDS,2)
    assert abs(c["relative_gain_percent"] - 25) < 1e-8 and c["ci"][1] < 0
    assert "201" in render({"cells":dict.fromkeys(("old_old","old_new","new_old","new_new"),c)})
