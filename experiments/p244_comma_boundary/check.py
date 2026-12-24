from boundary_p21 import boundaries
from context_p21 import prepare_text

from .material import panel, verify_inputs
from .model import comma_boundaries, comma_offsets


def preflight():
    verify_inputs()
    cases = panel()
    for r in cases:
        ctx = prepare_text(r["text"])
        offsets = comma_offsets(ctx)
        target = r["start"] if r["group"] != "chandrika" else r["start"] - len("göreve ")
        assert target-1 in offsets
        if r["group"] in {"confirmed", "second_gate_rejection", "chandrika"}:
            i, = (j for j,u in enumerate(ctx.units) if u.start == target)
            assert not boundaries(ctx)[i]["allowed"] and comma_boundaries(ctx, offsets)[i]["allowed"]
        if r["group"] == "confirmed":
            assert r["baseline_route"] == "BPE" and r["expected_ids"] == r["spaced"]["ids"]
    for text in ("3,14", "tip2,kalem", "bir,2", "bir, iki", "bir ,iki", "bir,,iki",
                 "https://site.tr/a,b", "bilgi@site.tr,oku"):
        ctx = prepare_text(text)
        assert not comma_offsets(ctx) and comma_boundaries(ctx, []) == boundaries(ctx)
    ctx = prepare_text("«bir,iki,üç»")
    assert comma_offsets(ctx) == [4, 8]
    assert all(b["allowed"] for b in comma_boundaries(ctx, [4,8]).values())
    assert ctx.text == "«bir,iki,üç»"
    ctx = prepare_text("yük/alt,baş")
    revised = comma_boundaries(ctx, comma_offsets(ctx))
    assert [b["allowed"] for b in revised.values()] == [False, False, True]
    print("P244 hazırlığı doğrulandı. Altı tam yol, Chandrika, TÜKETİM ve sekiz ek inceleme kaydı. "
          "Çoklu virgül, sayı, korunan aralık ve bileşik grup sınır denetimleri geçti.")
