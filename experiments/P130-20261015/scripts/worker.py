from common import *
import argparse, signal, math, random, time
import torch
from torch.nn import functional as F
from model import build, batch

STOP = False

def stop(signum, frame):
    global STOP
    STOP = True
    log('Stop requested; checkpoint after current optimizer step.')

def atomic_torch(path, payload):
    tmp = path.with_suffix('.tmp.pt')
    with tmp.open('wb') as f:
        torch.save(payload, f); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)

def setup():
    torch.set_num_threads(4); torch.set_num_interop_threads(2)
    torch.backends.cuda.matmul.allow_tf32 = False; torch.backends.cudnn.allow_tf32 = False
    versions()

def plan_for(n, seed):
    plan = []; c = config()
    for epoch in range(c['epochs']):
        order = list(range(n)); random.Random(seed+epoch*100003).shuffle(order)
        plan.extend([order[i:i+c['batch_size']] for i in range(0,n,c['batch_size'])])
    return plan

def run_identity(seed):
    return dict(protocol=sha(BASE/'protocol.json'), data=sha(BASE/'data/manifest.json'),
        sources=sha(BASE/'controls/execution-freeze.json'),
        reference=sha(P129/'models'/f'plain-{seed}.pt'))

def train(arm, seed):
    assert arm in config()['train_arms']
    signal.signal(signal.SIGINT, stop)
    setup(); verify_data()
    c = config(); tag = f'{arm}-{seed}'
    done = BASE/f'results/train-{tag}.json'; path = BASE/f'models/{tag}.pt'
    ident = run_identity(seed)
    if done.exists():
        d = read(done)
        assert d['status'] == 'COMPLETE' and d['identity'] == ident and sha(path) == d['checkpoint_sha256']
        return
    data = rows('train'); model = build(seed); model.train(); model.assert_contract()
    frozen = model.frozen_hash()
    params = list(model.adapter.parameters())
    opt = torch.optim.AdamW(params,lr=c['lr'],weight_decay=c['weight_decay'])
    initial = tensor_hash(model.adapter.named_parameters())
    plan = plan_for(len(data),seed); orderhash = digest(plan)
    start = 0; elapsed = 0.; history = []
    if path.exists():
        z = torch.load(path,map_location='cpu',weights_only=False)
        assert z['identity'] == ident and z['order'] == orderhash and z['initial'] == initial
        assert z['frozen'] == frozen and z['arm'] == arm and z['seed'] == seed
        model.restore(z['state']); opt.load_state_dict(z['optimizer'])
        start=z['step']; elapsed=z['elapsed']; history=z['history']
        torch.set_rng_state(z['rng']); torch.cuda.set_rng_state_all(z['cuda_rng'])
    torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); began=time.perf_counter()

    def checkpoint(step):
        torch.cuda.synchronize()
        atomic_torch(path,dict(arm=arm,seed=seed,step=step,state=model.snapshot(),optimizer=opt.state_dict(),
            rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state_all(),identity=ident,
            order=orderhash,initial=initial,frozen=frozen,history=history,
            elapsed=elapsed+time.perf_counter()-began))

    for step in range(start,len(plan)):
        indices=plan[step]; opt.zero_grad(set_to_none=True); total=0.; correct=0
        warm=max(1,int(len(plan)*.05))
        fraction=(step+1)/warm if step<warm else .1+.9*.5*(1+math.cos(math.pi*(step-warm)/max(1,len(plan)-warm)))
        for group in opt.param_groups:
            group['lr']=c['lr']*fraction
        for k in range(0,len(indices),c['microbatch']):
            rr=[data[i] for i in indices[k:k+c['microbatch']]]; b=batch(rr,'cuda')
            logits=model(b,arm); loss=F.cross_entropy(logits,b['labels'],reduction='sum')/len(indices)
            assert torch.isfinite(loss), 'Nonfinite loss'
            loss.backward(); total+=float(loss.detach()); correct+=int(logits.argmax(-1).eq(b['labels']).sum())
        norm=torch.nn.utils.clip_grad_norm_(params,c['gradient_clip'])
        assert torch.isfinite(norm), 'Nonfinite adapter gradient'
        assert all(p.grad is None for p in model.language.parameters())
        opt.step()
        assert all(p.isfinite().all() for p in params), 'Nonfinite adapter parameter'
        history.append(dict(step=step+1,loss=total,correct=correct,rows=len(indices),
            lr=opt.param_groups[0]['lr'],gradient_norm=float(norm)))
        if step == start or (step+1)%10 == 0 or step+1 == len(plan):
            torch.cuda.synchronize(); spent=time.perf_counter()-began
            eta=(len(plan)-step-1)*spent/max(1,step+1-start)
            log(f'{tag} {step+1}/{len(plan)} loss={total:.7f} grad={float(norm):.7g} remaining~{eta/60:.1f} min')
            state('TRAIN',arm=arm,seed=seed,step=step+1,total_steps=len(plan),
                  estimated_run_remaining_seconds=eta,worker_pid=os.getpid())
        stopping=STOP or (BASE/'STOP').exists()
        if (step+1)%c['checkpoint_every']==0 or stopping or step+1==len(plan):
            checkpoint(step+1)
        if stopping:
            log('PAUSED, checkpoint saved'); raise SystemExit(130)
    assert model.frozen_hash() == frozen, 'Frozen plain weights changed'
    final=tensor_hash(model.adapter.named_parameters())
    assert final != initial, 'Adapter never changed'
    save(done,dict(status='COMPLETE',arm=arm,seed=seed,steps=len(plan),examples=len(data)*c['epochs'],
        order_sha256=orderhash,initial_sha256=initial,final_sha256=final,parameters=model.counts(),
        frozen_sha256=frozen,frozen_unchanged=True,checkpoint_sha256=sha(path),
        training_seconds=elapsed+time.perf_counter()-began,peak_cuda_allocated=torch.cuda.max_memory_allocated(),
        identity=ident,evaluation_seen=False,history=history))

def evaluate(arm, seed):
    setup(); verify_data()
    c=config(); out=BASE/f'results/eval-{arm}-{seed}.json'; ident=run_identity(seed)
    if out.exists():
        old=read(out); assert old['status']=='COMPLETE' and old['identity']==ident
        return
    model=build(seed)
    if arm != 'plain':
        path=BASE/f'models/{arm}-{seed}.pt'; tr=read(BASE/f'results/train-{arm}-{seed}.json')
        assert tr['status']=='COMPLETE' and tr['identity']==ident and sha(path)==tr['checkpoint_sha256']
        z=torch.load(path,map_location='cpu',weights_only=False); model.restore(z['state'])
    model.eval(); data=rows('eval'); predictions=[]
    torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize(); started=time.perf_counter()
    with torch.no_grad():
        for i in range(0,len(data),c['microbatch']):
            rr=data[i:i+c['microbatch']]; b=batch(rr,'cuda'); logits=model(b,arm)
            assert logits.isfinite().all()
            pr=logits.softmax(-1).cpu().tolist()
            nll=F.cross_entropy(logits,b['labels'],reduction='none').cpu().tolist()
            for r,p,loss in zip(rr,pr,nll):
                chosen=max(range(4),key=p.__getitem__)
                predictions.append(dict(id=r['id'],group=r['group'],split=r['split'],role=r['role'],
                    target=r['target'],prediction=chosen,probabilities=p,nll=loss,
                    correct=chosen==r['target'],has_edges=bool(r['edges'])))
            if i%200==0:
                log(f'EVAL {arm}-{seed} {i}/{len(data)}')
                state('EVALUATE',arm=arm,seed=seed,rows=i,total_rows=len(data),worker_pid=os.getpid())
            if (BASE/'STOP').exists():
                raise SystemExit(130)
    torch.cuda.synchronize()
    baseline_check=None
    if arm=='plain':
        ref={r['id']:r for r in read(P129/f'results/eval-plain-{seed}.json')['predictions']}
        assert set(ref)=={r['id'] for r in predictions}
        changed=sum(r['prediction']!=ref[r['id']]['prediction'] for r in predictions)
        maxdiff=max(abs(p-q) for r in predictions for p,q in zip(r['probabilities'],ref[r['id']]['probabilities']))
        assert changed==0 and maxdiff<=c['tolerances']['p129_plain_prob_max_abs'], (changed,maxdiff)
        baseline_check=dict(prediction_mismatches=changed,max_probability_absolute_difference=maxdiff,
            p129_result_sha256=sha(P129/f'results/eval-plain-{seed}.json'))
    save(out,dict(status='COMPLETE',arm=arm,seed=seed,seconds=time.perf_counter()-started,
        peak_cuda_allocated=torch.cuda.max_memory_allocated(),identity=ident,
        baseline_reproduction=baseline_check,predictions=predictions))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['train','eval'])
    parser.add_argument('arm',choices=['plain','graph','scrambled']); parser.add_argument('seed',type=int)
    args=parser.parse_args(); (train if args.mode=='train' else evaluate)(args.arm,args.seed)
