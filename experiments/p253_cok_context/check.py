"""No corpus inference or optimizer. Check immutable records and synthetic structures."""
from context_p21 import prepare_text
from experiments.p198_input_lm.data import records
from .fit import select
from .material import TRAIN, archived, verify_inputs
from .model import ADV, FEATURES, Context, target


def preflight():
    verify_inputs()
    sample = next(records(TRAIN))
    assert {"document","id","tokens"} <= sample.keys()
    assert {"gold","raw"} <= sample["tokens"][0].keys()
    positions = archived()
    assert len({r["document"] for r in positions}) == 19
    assert target("ÇOK",ADV) and target("çok",ADV)
    assert not target("çok", '["çok","DET",[],"DET"]') and not target("az",ADV)

    class Fixture:
        def candidates(self, word):
            key = '["örnek","NOUN",[],"NOUN"]'
            return dict(search_complete=word != "eksik", paths=[dict(key=key)])
    context = Context(Fixture())
    def observation(text):
        ctx = prepare_text(text)
        i = next(i for i,u in enumerate(ctx.units) if text[u.start:u.end] == "çok")
        return context.observe(ctx,i)
    en = observation("en çok örnek")
    assert en["family"] == "en_nominal" and len(en["values"]) == len(FEATURES)
    assert observation("çok örnek")["family"] == "other_nominal"
    assert observation("çok, örnek")["values"] is None
    assert observation("çok eksik")["values"] is None
    assert observation("çok")["values"] is None
    support = dict(docs=2,contexts=2)
    rows = [dict(document=i,signature=str(i),split="fit" if i<2 else "threshold",
                 status="correct",score=.8) for i in range(4)]
    assert select(support,rows)["threshold"] == .8
    assert select(support,rows[:3])["threshold"] is None
    assert select(dict(docs=1,contexts=2),rows)["threshold"] is None
    assert select(support,rows+[dict(rows[0],status="wrong")])["threshold"] is None
    assert select(support,rows+[dict(rows[0],status="unknown",score=.9)])["threshold"] is None
    print("P253 hazırlığı doğrulandı. Makbuzlar, TRAIN şeması, 72 CALIB konumu, 19 belge ve "
          "yapay komşu yapıları tutarlı. Model yüklenmedi, eğitim veya DEV ölçümü yapılmadı.")
