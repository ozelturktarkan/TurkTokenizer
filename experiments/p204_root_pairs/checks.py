"""Exercise the masks, loss arithmetic and report without scoring either real target."""
import math
import torch

from . import pilot, report


def check():
    env = pilot.p202.p201.configure()
    previous = pilot.read(pilot.PARENT/"result.json")
    cases = pilot.p203.prepare("cpu")
    mock = {}
    for key,(meta,batch,at,roots) in cases.items():
        assert meta == previous["cases"][key]["meta"]
        pairs = pilot.pairs_for(meta)
        assert pairs[0] == pilot.FOCUS[key] and len({frozenset(pair) for pair in pairs}) == 3
        row_ids = batch[-2][at]
        for pair in pairs:
            masked = pilot.mask_pair(batch,at,roots,pair)
            ref = batch
            for k in pair:
                ref = pilot.p203.suppress(ref,at,roots & (row_ids == k))
            assert torch.equal(masked[-1],ref[-1])
            assert all(x is y for x,y in zip(batch[:-1],masked[:-1],strict=True))
            assert set(row_ids[(masked[-1][at]>0) & roots].tolist()) == {r["id"] for r in meta["roots"]}-set(pair)
        mock[key] = dict(meta=meta,focus_ids=list(pairs[0]),seeds={})
        # Additive fixture with a +0.25 bit departure confined to the first target token.
        for s in pilot.SEEDS:
            old = previous["cases"][key]["seeds"][str(s)]
            fixture = []
            for a,b in pairs:
                tokens = [x+y+z for x,y,z in zip(old["both"]["token_bits"],
                    old["single"][str(a)]["delta_token_bits"],old["single"][str(b)]["delta_token_bits"],strict=True)]
                tokens[0] += 0.25
                effect = pilot.pair_effect((a,b),dict(bits=sum(tokens),token_bits=tokens),old["both"],old)
                assert math.isclose(effect["interaction_bits"],0.25,abs_tol=1e-9)
                assert math.isclose(effect["delta_bits"]+effect["third_given_pair_bits"],old["joint_bits"],abs_tol=1e-9)
                fixture.append(effect)
            mock[key]["seeds"][str(s)] = dict(pairs=fixture,p203_residual_bits=old["residual_bits"],
                three_way_bits=old["residual_bits"]-0.75,replay_error_bpb={"both":0.,"no_root":0.})
    for seed in pilot.SEEDS:
        adapter = pilot.p202.frozen_adapter(seed,"cpu")
        assert not any(p.requires_grad for p in adapter.parameters())
    output = report.render(dict(cases=mock))
    assert all(str(k) in output for pair in pilot.FOCUS.values() for k in pair) and "+0,25000" in output
    print(f"{env['device']} · iki kaynak haber, altı maske, üç adaptör ve bit hesabı doğrulandı.")
