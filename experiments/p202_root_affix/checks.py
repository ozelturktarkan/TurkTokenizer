import math

import torch

from experiments.p198_input_lm.data import read
from experiments.p201_ufak_hybrid.inputs import SEEDS
from . import pilot, report


def check():
    env = pilot.p201.configure()
    for seed in SEEDS:
        adapter = pilot.frozen_adapter(seed, "cpu")
        assert all(not p.requires_grad for p in adapter.parameters())
    # One token covering a root and an affix plus one silent affix, then fallback.
    row = dict(p=[20,21], y=[22,23], sizes=[4,1], links=[[[1,2],[2,2]],[]],
               zeros=[[3],[]], doc="synthetic", nbytes=2)
    views, _ = pilot.views([row], torch.tensor([0,1,2,2]), "cpu")
    full = views["both"].fields
    assert views["neither"] is views["both"]
    for mode,expected in (("no_root",[0.,0.4,0.2]), ("no_affix",[0.4,0.,0.])):
        masked = views[mode].fields
        assert all(a is b for a,b in zip(masked[:-1],full[:-1],strict=True))
        torch.testing.assert_close(masked[-1][0,0], torch.tensor(expected))
        assert not masked[-1][0,1:].any()
    torch.testing.assert_close(full[-1][0,0], torch.tensor([0.4,0.4,0.2]))
    original = read(pilot.PARENT / "result.json")
    _, coverage = pilot.panels("cpu",original["counts"])

    def fake(bpb):
        return dict(bpb=bpb, bytes=3, docs={str(n):dict(nats=n*bpb*math.log(2),bytes=n,samples=1)
                                            for n in (1,2)})
    values = {"both":2., "neither":2.7, "no_root":2.5, "no_affix":2.2}
    payload = {s:dict(measurements={"fixture":{k:fake(bpb) for k,bpb in values.items()}}) for s in SEEDS}
    summary = report.summarize(payload, original["training"], "fixture", 3)
    effects = summary["effects"]
    assert math.isclose(effects["root_minus_affix"]["delta"], 0.3)
    assert report.verdict(effects).startswith("Kök ID")
    assert pilot.replay_error(fake(2.),fake(2.)) == 0
    try:
        pilot.replay_error(fake(2.), fake(2.1))
    except ValueError:
        pass
    else:
        raise AssertionError("P201 tekrar farkı yakalanmadı")
    mock = dict(summary=dict(news=summary,dev=summary),coverage=coverage,
                replay={s:{"news":{"both":0.,"neither":0.}} for s in SEEDS})
    assert "Kökü kapatma eksi eki kapatma" in report.render(mock)
    print(f"{env['device']} · üç hibrit ağırlık, iki panel, yüzeysiz ek, maske ve rapor denetimleri geçti.")
