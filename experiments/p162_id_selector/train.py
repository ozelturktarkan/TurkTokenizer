"""User-run epoch selection; no time/epoch budget. No DEV access."""
import math
import itertools
import os
import random
import tempfile
import time
import torch
from experiments.p162_id_selector.model import ContextSelector, collate
from experiments.p162_id_selector.stopping import Stopper


def checkpoint(path, payload):
    fd,name = tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    os.close(fd)
    try:
        torch.save(payload,name)
        for attempt in range(20):
            try:
                os.replace(name,path)
                break
            except OSError as exc:
                if getattr(exc,'winerror',None) not in (5,32,33) or attempt == 19:
                    raise
                time.sleep(min(0.025*2**attempt,0.25))
    finally:
        if os.path.exists(name):
            os.unlink(name)


@torch.no_grad()
def measure(model, rows, config, device):
    model.eval()
    loss,correct = 0.0,0
    size = config['batch_size']
    for i in range(0,len(rows),size):
        b = collate(rows[i:i+size],device)
        logits = model(b)
        loss += float(torch.nn.functional.cross_entropy(logits,b['gold'],reduction='sum'))
        correct += int((logits.argmax(dim=1)==b['gold']).sum())
    mean = loss/len(rows)
    if not math.isfinite(mean):
        raise ValueError('P162_NONFINITE_EVAL_LOSS')
    return {'loss':mean,'correct':correct,'units':len(rows),'mode':'eval_no_grad_same_unregularized_CE'}


def fit(train, validation, config, vocab, device, out, payload, save, progress):
    from experiments.p162_id_selector.policy import parameter_count
    torch.manual_seed(config['seed'])
    torch.cuda.manual_seed_all(config['seed'])
    model = ContextSelector(config,vocab).to(device)
    parameters = sum(p.numel() for p in model.parameters())
    assert parameters == parameter_count(config,vocab) and 200000 <= parameters <= 500000
    from experiments.p162_id_selector.run import ROOT,BASE,read
    from experiments.p162_id_selector.reuse_dataset import verify_profile
    parent = verify_profile(ROOT,BASE)
    previous = read(parent/'cost.json')
    assert previous['parameters'] == parameters
    parity = {**read(parent/'packing-parity.json'),'reused_from':str(parent),'measured_in_this_run':False}
    cost = {**previous,'planned_epoch_cap':None,'configured_epoch_cap':None,'minimum_budget_epochs':None,
            'time_limits_enabled':False,'epoch_limit_enabled':False,'profile_steps_this_run':0,
            'reused_from':str(parent),'packing_parity':parity,
            'scope':'PREVIOUS_R1_PROFILE_INFORMATION_ONLY; never used to permit or stop training'}
    save(out/'cost.json',cost)
    save(BASE/'cost.json',cost)
    save(out/'packing-parity.json',parity)
    progress('reuse_profile_information_no_time_gate')
    torch.cuda.reset_peak_memory_stats(device)
    size = config['batch_size']
    torch.manual_seed(config['seed'])
    torch.cuda.manual_seed_all(config['seed'])
    optimizer = torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=config['weight_decay'])
    stopper = Stopper(config)
    rng = random.Random(config['seed'])
    started = time.monotonic()
    steps = 0
    history = []
    gradients = {k:0.0 for k in ('roots','events','chain','context')}
    reason = None
    for epoch in itertools.count(1):
        order = list(range(len(train)))
        rng.shuffle(order)
        progress('train_epoch',epoch=epoch,epoch_cap=None,no_best_epochs=stopper.bad_epochs,ratio_epochs=stopper.risk_epochs)
        for i in range(0,len(order),size):
            b = collate([train[j] for j in order[i:i+size]],device)
            model.train()
            optimizer.zero_grad(set_to_none=True)
            loss = model.loss(b)
            if not torch.isfinite(loss):
                raise ValueError('P162_NONFINITE_TRAIN_LOSS')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.0,error_if_nonfinite=True)
            if steps < 4 or steps%64 == 0:
                for name in gradients:
                    value = sum(float(p.grad.detach().abs().sum()) for p in model.get_submodule(name).parameters() if p.grad is not None)
                    gradients[name] = max(gradients[name],value)
            optimizer.step()
            steps += 1
            if torch.cuda.max_memory_reserved(device)/2**20 > config['gpu_reserved_limit_mib']:
                raise RuntimeError('P162_GPU_MEMORY_LIMIT')
            if steps%32 == 0:
                progress('train_epoch',epoch=epoch,step=steps,epoch_cap=None,no_best_epochs=stopper.bad_epochs,ratio_epochs=stopper.risk_epochs)
        progress('measure_epoch_TRAIN_and_validation',epoch=epoch)
        tr = measure(model,train,config,device)
        va = measure(model,validation,config,device)
        state = stopper.update(epoch,tr['loss'],va['loss'],va['correct'],va['units'])
        state.update(train_correct=tr['correct'],train_units=tr['units'],steps=steps,seconds=time.monotonic()-started)
        if state['new_best'] or state['new_safe_best']:
            record = {**payload,'state_dict':{k:v.detach().cpu().clone() for k,v in model.state_dict().items()},'training':dict(state)}
            if state['new_best']:
                checkpoint(out/'best.pt',record)
            if state['new_safe_best']:
                checkpoint(out/'safe-best.pt',record)
        history.append(state)
        save(out/'epochs.json',history)
        save(out/'training-state.json',{'latest':state,'best':stopper.best,'safe_best':stopper.safe_best})
        progress('epoch_complete',**state)
        if state['stop_reason']:
            reason = state['stop_reason']
            break
    name,selected = stopper.selected(reason)
    record = torch.load(out/name,map_location='cpu',weights_only=True)
    # Re-serialize selected weights with identical metadata; no further optimization.
    checkpoint(out/'model.pt',record)
    assert record['training']['epoch'] == selected['epoch']
    assert all(v > 0 for v in gradients.values()), gradients
    report = {'stop_reason':reason,'selected_checkpoint':name,'selected':selected,'epochs_completed':len(history),
              'steps':steps,'training_wall_seconds':time.monotonic()-started,'parameters':parameters,
              'gradient_seen':gradients,'best':stopper.best,'safe_best':stopper.safe_best,
              'ratio_measured_in_same_eval_mode':True,'validation_is_selection_data':True,
              'partial_last_epoch_discarded':False,'time_limits_enabled':False,'epoch_limit_enabled':False}
    save(out/'training-result.json',report)
    del optimizer,model
    return cost,report
