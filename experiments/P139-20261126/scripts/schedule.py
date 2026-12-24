"""Submit only the twelve new questions. Archive scores enter the report separately."""
import math
from itertools import product

def validate_scores(row):
    logits = row["logits"]
    assert len(logits)==4 and all(math.isfinite(v) for v in logits)
    ties = [i for i,v in enumerate(logits) if v==max(logits)]
    assert row["top_logit_ties"]==ties and row["prediction"]==ties[0]
    probabilities = row["probabilities"]
    assert len(probabilities)==4 and all(math.isfinite(v) and 0<=v<=1 for v in probabilities)
    assert abs(sum(probabilities)-1)<1e-5

def execute(data,predict,emit,stopped):
    expected=set(product(("resim","tahta"),("P10","P06","R2"),("SF","P0G0")))
    assert len(data)==len({r["id"] for r in data})==12
    assert {(r["object"],r["layout"],r["arm"]) for r in data}==expected
    assert all(r["phase"]=="new" and r["id"]==":".join((r["object"],r["layout"],r["arm"])) for r in data)
    for index,row in enumerate(data):
        if stopped():
            raise InterruptedError("STOP")
        result=predict(row["token_ids"])
        validate_scores(result)
        assert result["shape"]==row["shape"]
        record={k:row[k] for k in ("id","object","layout","arm","phase","choices","question","token_layout")}
        emit(dict(record,**result,index=index))
