"""Receipt, archived schema and synthetic structure checks only."""
import json
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read
from .fit import policy
from .material import P254, calibration_items, train_items, verify_inputs
from .model import witness


def structures():
    def proposal(pos):
        key = json.dumps(["k",pos,[],pos])
        return dict(search_complete=True,decision=dict(path=dict(key=key)),candidate_keys=[
            json.dumps(["k",p,[],p]) for p in ("ADV","NOUN")])
    ctx = prepare_text("çok güzel")
    noun,adv = {2:proposal("NOUN")},{2:proposal("ADV")}
    assert witness(ctx,0,noun,noun)["pos"] == "NOUN"
    assert witness(ctx,0,adv,adv)["pos"] == "ADV"
    assert witness(ctx,0,noun,adv)["state"] == "disagree"
    assert witness(ctx,0,noun,{})["pos"] is None
    assert witness(prepare_text("çok, güzel"),0,noun,noun)["state"] == "boundary"
    assert witness(prepare_text("çok"),0,noun,noun)["pos"] is None
    def sample(i,status,pos):
        return dict(document=str(i),signature=str(i),fold=i%5,family="fixture",status=status,
                    shared_pair=True,neighbor=dict(pos=pos,state="agree"),split="fit" if i%2 else "threshold")
    good = [sample(i,"correct","NOUN") for i in range(5)]
    bad = [sample(i+5,"wrong","ADV") for i in range(5)]
    assert policy(good+bad,good)[0]["fixture"] == ["ADV"]
    assert policy(good+bad[:1],good)[0]["fixture"] == []
    assert policy(good+bad,good+[sample(11,"correct","ADV")])[0]["fixture"] == []
    assert policy(good+bad,good[:2])[0]["fixture"] == []


def preflight():
    verify_inputs()
    structures()
    train = [r for item in train_items() for r in item["rows"]]
    cal,other = calibration_items(),calibration_items(extra=True)
    assert len(train) == 674 and set(x["fold"] for x in train) == set(range(5))
    assert all(r["right"] and r["status"]=="correct" for item in cal for r in item["rows"])
    assert all(r["right"] for item in other for r in item["rows"])
    assert read(P254/"gate.json")["phase"] == "P254"
    print("P255 hazırlığı doğrulandı. Makbuzlar, 674 TRAIN konumu, ortak CALIB’de 34 ve ek CALIB’de "
          "22 konum ile yapay karar yapıları tutarlı. Model yüklenmedi, deney başlatılmadı.")
