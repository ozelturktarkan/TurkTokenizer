"""Check receipts, context alignment and masks without scoring the two real targets."""
import torch

from . import pilot, report


def check():
    env = pilot.p202.p201.configure()
    # Same physical ID repeats across tokens and in the neighboring example.
    side = torch.tensor([[[1,2],[1,3],[0,0]], [[1,2],[0,0],[0,0]]])
    w = torch.tensor([[[.4,.5],[.3,.2],[0.,0.]], [[.8,.2],[0.,0.],[0.,0.]]])
    batch = (None,None,None,side,w)
    changed = pilot.suppress(batch,0,side[0] == 1)
    assert torch.equal(changed[-1][0],torch.tensor([[0.,.5],[0.,.2],[0.,0.]]))
    assert torch.equal(w[1],changed[-1][1]) and w[0,0,0] > 0
    assert all(a is b for a,b in zip(batch[:-1],changed[:-1],strict=True))
    cases = pilot.prepare("cpu")
    expected = {"halktv:38234/5":{216810,48000,34115}, "halktv:11177/9":{74472,129268,183132}}
    mock = {}
    for name,(meta,batch,at,roots) in cases.items():
        assert set(batch[-2][at][roots].tolist()) == expected[name] == {r["id"] for r in meta["roots"]}
        assert torch.equal(batch[2][at][batch[2][at] != -100], torch.tensor(meta["target_ids"]))
        assert b"".join(bytes.fromhex(x) for x in meta["target_pieces"]) == meta["target"].encode()
        merged = batch
        singles = {}
        for r in meta["roots"]:
            mask = roots & (batch[-2][at] == r["id"])
            merged = pilot.suppress(merged,at,mask)
            singles[str(r["id"])] = dict(delta_bits=-.25)
        assert torch.equal(merged[-1],pilot.suppress(batch,at,roots)[-1])
        mock[name] = dict(meta=meta,seeds={str(s):dict(joint_bits=-.7,residual_bits=.05,single=singles,
                                         replay_error_bpb={"both":0.,"no_root":0.}) for s in pilot.SEEDS})
    for seed in pilot.SEEDS:
        adapter = pilot.p202.frozen_adapter(seed,"cpu")
        assert not any(p.requires_grad for p in adapter.parameters())
    output = report.render(dict(cases=mock,replay_atol_bpb=pilot.p202.REPLAY_ATOL))
    assert all(str(k) in output for ids in expected.values() for k in ids)
    print(f"{env['device']} · P201 ağırlıkları, iki P202 hedefi, altı kök ID’si, maskeler ve rapor doğrulandı.")
