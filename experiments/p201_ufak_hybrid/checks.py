"""Preflight with fixed synthetic strings. No optimizer or evaluation-panel scoring."""
from types import SimpleNamespace

from experiments.p198_input_lm import data
from . import engine, inputs, pilot


def check():
    import torch
    from torch.nn import functional as F
    from transformers import AutoTokenizer

    env = pilot.configure()
    tok, pieces = inputs.native_tools()
    hf = AutoTokenizer.from_pretrained(inputs.MODEL, local_files_only=True, trust_remote_code=False)
    surfaces = [b"g", "öl".encode(), b" ", b"x", b""]
    codec = SimpleNamespace(surfaces=surfaces, entries=[dict(kind=k) for k in ("ROOT","AFFIX","BPE","BPE","AFFIX")],
                            decode_bytes=lambda ids:b"".join(surfaces[i] for i in ids))
    raw = "göl x"
    cut = [b"g\xc3", b"\xb6l ", b"x"]
    assert inputs.align(raw,[0,1,2],cut,[0,1,4,2,3],codec) == ([[[0,1],[1,1]],[[1,2]],[]], [[],[4],[]])
    rows = [inputs.pack(dict(id=str(i),doc=str(i),split="synthetic",prefix=raw,target=target,
                             P185=[0,1,4,2,3]),tok,pieces,codec) for i,target in enumerate((" kış", " yaz günü"))]
    for row in rows:
        assert row["p"] == hf.encode(raw,add_special_tokens=False)
    assert rows[0]["links"] == rows[1]["links"] and rows[0]["p"] == rows[1]["p"]
    material = data.read(inputs.BASE/"material.json")
    known = set(material["train_physical_ids"])
    counts = {k:0 for k in ("train","dev","news")}
    for r in data.records(inputs.CACHE):
        assert len(r["p"]) == len(r["links"]) == len(r["sizes"]) == len(r["zeros"]) and r["p"] and r["y"]
        assert all(k in known for slot in r["zeros"] for k in slot)
        assert all(0 <= i < inputs.NATIVE for i in r["p"]+r["y"])
        for slot,size in zip(r["links"],r["sizes"],strict=True):
            assert 0 <= sum(n for _,n in slot) <= size and all(k in known and n > 0 for k,n in slot)
        counts[r["split"]] += 1
    assert counts == {k:material["counts"][k]["samples"] for k in counts}
    base = engine.load_base("cuda")
    panel = engine.Panel(rows,base.device)
    batch = panel.batch([0,1])
    ids, mask, labels, side, weights = batch
    active = labels != -100
    for i,r in enumerate(rows):
        assert labels[i,active[i]].tolist() == r["y"]
        assert int(active[i].nonzero()[0].item()) == len(r["p"])-1
        assert not weights[i,len(r["p"]):].any() and not active[i,~mask[i]].any()
    torch.manual_seed(201)
    adapter = engine.InputAdapter().to(base.device)
    assert sum(p.numel() for p in adapter.parameters()) == engine.PARAMS == 45056
    with torch.no_grad():
        ref = base(input_ids=ids,attention_mask=mask,use_cache=False).logits
        ref_nll = F.cross_entropy(ref[active].float(),labels[active],reduction="none")
        bare,_ = engine.loss_rows(base,None,batch,False)
        gated,_ = engine.loss_rows(base,adapter,batch,True)
        torch.testing.assert_close(bare,ref_nll,atol=0.06,rtol=0)
        torch.testing.assert_close(gated,bare,atol=0,rtol=0)
        assert engine.evaluate(base,adapter,panel,True)["bytes"] == sum(r["nbytes"] for r in rows)
    for enabled in (False,True):
        adapter.zero_grad(set_to_none=True)
        losses,_ = engine.loss_rows(base,adapter,batch,enabled)
        losses.sum().backward()
        assert torch.isfinite(adapter.up.weight.grad).all() and adapter.up.weight.grad.abs().sum() > 0
    assert all(not p.requires_grad and p.grad is None for p in base.parameters())
    with torch.no_grad():
        adapter.up.weight.normal_(std=0.2)
        emb = base.get_input_embeddings()(ids)
        plain = adapter(emb,ids,side,weights,False)
        hybrid = adapter(emb,ids,side,weights,True)
        assert torch.equal((hybrid != plain).any(-1),weights.sum(-1) > 0)
    print(f"{env['device']} · {sum(counts.values())} kayıt · yerel tokenizer, bağlı çıkış, maske ve iki kolun gradyanları doğrulandı.")
