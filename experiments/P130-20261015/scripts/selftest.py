from common import *
import argparse, copy, gc
import torch
from torch.nn import functional as F
from adapter import CandidateAdapter
from reference_adapter import P130SanitizedFeatureAdapter
from model import build,batch
from p129_relation_model import batch as old_batch

def parity(device):
    torch.manual_seed(13015)
    reference=P130SanitizedFeatureAdapter(8,4).to(device)
    with torch.no_grad():
        reference.Up_m.weight.normal_(std=.2); reference.Up_g.weight.normal_(std=.2)
    vector=CandidateAdapter(8,4).to(device); vector.load_state_dict(reference.state_dict())
    e=torch.randn(2,5,8,device=device)
    wi=torch.tensor([[0,0,1,-1,-1],[0,1,1,2,-1]],device=device)
    f=torch.tensor([[[[1,2],[3,4]],[[2,3],[4,5]],[[0,0],[0,0]]],
                    [[[1,2],[3,4]],[[2,3],[4,5]],[[6,7],[8,9]]]],device=device)
    scores=torch.tensor([[[.1,-.7],[.2,.9],[0,0]],[[.7,.1],[.1,.8],[-.2,.6]]],device=device)
    cm=torch.ones(2,3,2,dtype=torch.bool,device=device); cm[0,2]=False
    edges=torch.tensor([[[0,1,1],[2,0,2],[0,0,7]],[[0,1,1],[2,1,2],[1,2,4]]],device=device)
    for dtype in (torch.float32,torch.bfloat16):
        y=reference(e.to(dtype),wi,f,scores,cm,edges); z=vector(e.to(dtype),wi,f,scores,cm,edges)
        torch.testing.assert_close(z,y,atol=2e-6 if dtype==torch.float32 else .015625,rtol=2e-5 if dtype==torch.float32 else .008)
    y=reference(e,wi,f,scores,cm,edges); z=vector(e,wi,f,scores,cm,edges)
    target=torch.randn_like(y)
    (y*target).sum().backward(); (z*target).sum().backward()
    gradient_max=0.
    for (_,p),(_,q) in zip(reference.named_parameters(),vector.named_parameters()):
        assert p.grad is not None and q.grad is not None
        torch.testing.assert_close(q.grad,p.grad,atol=2e-5,rtol=2e-4)
        gradient_max=max(gradient_max,float((q.grad-p.grad).abs().max()))
    cm.zero_(); edges.zero_()
    assert torch.equal(vector(e,wi,f,scores,cm,edges),e)
    scores[0,0,0]=float('nan')
    try:
        vector(e,wi,f,scores,cm,edges)
    except ValueError:
        pass
    else:
        raise AssertionError('Nonfinite score accepted')
    return dict(device=device,forward_and_gradient_parity=True,gradient_max_abs=gradient_max,
                masked_no_edges_identity=True,nonfinite_scores_rejected=True)

def main(gpu=False):
    torch.set_num_threads(4); torch.set_num_interop_threads(2)
    torch.backends.cuda.matmul.allow_tf32=False; torch.backends.cudnn.allow_tf32=False
    versions(); verify_data()
    device='cuda' if gpu else 'cpu'
    checks=parity(device)
    records=rows('train')[:2]
    b=batch(records,device)
    # Data corruption cannot modify IDs, masks, labels or the number of candidates/edges.
    for i,r in enumerate(records):
        nw=len(r['candidate_features']); shift=1+r['shuffle_seed']%(nw-1)
        assert torch.equal(b['wrong_features'][i,:nw],b['features'][i,:nw].roll(shift,0))
        assert torch.equal(b['wrong_scores'][i,:nw],b['scores'][i,:nw].roll(shift,0))
        live=b['edges'][i,:,2]>0
        assert torch.equal(b['edges'][i,live,2],b['wrong_edges'][i,live,2])
        assert (b['edges'][i,live,:2]!=b['wrong_edges'][i,live,:2]).all()
    checks['corruption_preserves_bundles_and_counts']=True
    if gpu:
        checked=[]
        for index,seed in enumerate(config()['seeds']):
            model,old=build(seed,return_old=True); model.eval(); old.eval()
            with torch.no_grad():
                original=old(old_batch(records,device),'plain')
                plain=model(b,'plain'); graph=model(b,'graph'); wrong=model(b,'scrambled')
                assert torch.equal(original,plain) and torch.equal(plain,graph) and torch.equal(graph,wrong), 'Initial logit inequality'
            checks[f'initial_logits_exact_{seed}']=True
            if index==0:
                frozen=model.frozen_hash(); initial=model.snapshot()
                with torch.no_grad():
                    model.adapter.Up_m.weight.normal_(std=.1); model.adapter.Up_g.weight.normal_(std=.1)
                    g=model(b,'graph'); w=model(b,'scrambled')
                    assert not torch.equal(g,plain) and not torch.equal(g,w)
                model.restore(initial); model.train()
                opt=torch.optim.AdamW(model.adapter.parameters(),lr=config()['lr'],weight_decay=config()['weight_decay'])
                loss=F.cross_entropy(model(b,'graph'),b['labels']); assert loss.isfinite()
                loss.backward()
                grads={n:float(p.grad.abs().sum()) for n,p in model.adapter.named_parameters() if p.grad is not None}
                assert grads['Up_m.weight']>0 and grads['Up_g.weight']>0
                assert all(p.grad is None or p.grad.isfinite().all() for p in model.adapter.parameters())
                assert all(p.grad is None for p in model.language.parameters())
                opt.step(); assert model.frozen_hash()==frozen
                assert tensor_hash(initial.items())!=tensor_hash(model.adapter.named_parameters())
                model.eval(); expected=model(b,'graph').detach(); changed=model.snapshot()
                path=BASE/'tests/gpu-resume.pt'
                torch.save(dict(state=changed,optimizer=opt.state_dict()),path)
                payload=torch.load(path,map_location='cpu',weights_only=False)
                model.restore(initial); model.restore(payload['state']); opt.load_state_dict(payload['optimizer'])
                assert torch.equal(model(b,'graph').detach(),expected)
                other={k:v.clone() for k,v in b.items()}; other['labels']=(other['labels']+1)%4
                assert torch.equal(model(other,'graph').detach(),expected)
                # Bypass remains the exact fixed reference after an adapter update.
                assert torch.equal(model(b,'plain').detach(),plain)
                checks.update(frozen_all_parameters_including_lora_unchanged=True,
                    gradient_through_real_qwen=True,adapter_updated=True,checkpoint_roundtrip=True,
                    answer_label_not_input=True,plain_bypass_still_equal=True,
                    structure_affects_logits=True,gradient_l1_at_zero_init=grads,parameters=model.counts())
                del opt,payload,expected,changed,initial
            del model,old
            gc.collect(); torch.cuda.empty_cache()
            checked.append(seed)
        checks['checked_plain_checkpoint_seeds']=checked
    save(BASE/'tests'/('gpu.json' if gpu else 'cpu.json'),dict(status='PASS',at=now(),checks=checks,
        versions=versions(),protocol_sha256=sha(BASE/'protocol.json'),data_sha256=sha(BASE/'data/manifest.json'),
        main_training_started=False,fixture_source='First two P129 train rows; no evaluation selection'))
    log(('GPU' if gpu else 'CPU')+' ENGINEERING PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--gpu',action='store_true'); args=p.parse_args(); main(args.gpu)
