"""User-run cost profile and full-epoch checkpoint selection. No DEV access."""
import math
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


class TrainingBudgetExpired(Exception):
    pass


@torch.no_grad()
def measure(model, rows, config, device, deadline=None):
    model.eval()
    loss,correct = 0.0,0
    size = config['batch_size']
    for i in range(0,len(rows),size):
        if deadline is not None and time.monotonic() > deadline:
            raise TrainingBudgetExpired()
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
    optimizer = torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=config['weight_decay'])
    initial = {k:v.detach().cpu().clone() for k,v in model.state_dict().items()}
    heavy = sorted(train,key=lambda r:sum(len(p) for p in r['context_keys']),reverse=True)
    # User-run, bitwise input parity before any training. The model class itself
    # is byte-for-byte AST identical; only padding/copies changed in R1.
    from experiments.p162_id_selector.test_packing import tensor_parity
    progress('verify_bulk_packing_tensor_parity')
    parity = tensor_parity(heavy[:config['batch_size']],device)
    save(out/'packing-parity.json',parity)
    train_times,eval_times = [],[]
    size = config['batch_size']
    torch.cuda.reset_peak_memory_stats(device)
    progress('profile_8_TRAIN_steps')
    for n in range(config['profile_steps']):
        rows = heavy[n*size:(n+1)*size]
        model.train()
        torch.cuda.synchronize(device)
        before = time.monotonic()
        b = collate(rows,device)
        optimizer.zero_grad(set_to_none=True)
        loss = model.loss(b)
        if not torch.isfinite(loss):
            raise ValueError('P162_NONFINITE_PROFILE_LOSS')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.0,error_if_nonfinite=True)
        optimizer.step()
        torch.cuda.synchronize(device)
        train_times.append(time.monotonic()-before)
        model.eval()
        before = time.monotonic()
        with torch.no_grad():
            model(collate(rows,device))
        torch.cuda.synchronize(device)
        eval_times.append(time.monotonic()-before)
        progress('profile_8_TRAIN_steps',step=n+1,total=config['profile_steps'])
    # Includes collate allowance, full TRAIN+validation eval and checkpoint IO.
    epoch_bound = (math.ceil(len(train)/size)*max(train_times[2:]) +
                   (math.ceil(len(train)/size)+math.ceil(len(validation)/size))*max(eval_times[2:]))*1.5+1.0
    allowed_epochs = min(config['max_epochs'],int(config['training_seconds_limit']/max(epoch_bound,1e-6)))
    cost = {'parameters':parameters,'fp32_parameter_bytes':parameters*4,'profile_train_seconds':train_times,
            'profile_eval_seconds':eval_times,'projected_epoch_seconds_conservative':epoch_bound,
            'planned_epoch_cap':allowed_epochs,'configured_epoch_cap':config['max_epochs'],
            'minimum_budget_epochs':config['patience']+1,'profile_updates_discarded':True,
            'scope':'TRAIN cost profile only; total watchdog separately includes preparation/A2/DEV',
            'packing_revision':'R1_BULK_IDENTICAL_ID_TENSORS','packing_parity':parity,
            'gpu_peak_allocated_mib':torch.cuda.max_memory_allocated(device)/2**20,
            'gpu_peak_reserved_mib':torch.cuda.max_memory_reserved(device)/2**20}
    save(out/'cost.json',cost)
    save(out.parent.parent/'cost.json',cost)
    if allowed_epochs < config['patience']+1 or cost['gpu_peak_reserved_mib'] > config['gpu_reserved_limit_mib']:
        raise RuntimeError('P162_COST_LIMIT; see cost.json; actual training not started')
    model.load_state_dict(initial,strict=True)
    assert all(torch.equal(v.detach().cpu(),initial[k]) for k,v in model.state_dict().items())
    del initial,optimizer,b,loss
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
    for epoch in range(1,allowed_epochs+1):
        # Do not start an epoch which cannot fit the conservative remaining budget.
        if time.monotonic()-started+epoch_bound > config['training_seconds_limit']:
            reason = 'TRAIN_TIME_LIMIT'
            break
        order = list(range(len(train)))
        rng.shuffle(order)
        progress('train_epoch',epoch=epoch,epoch_cap=allowed_epochs,no_best_epochs=stopper.bad_epochs,ratio_epochs=stopper.risk_epochs)
        for i in range(0,len(order),size):
            if time.monotonic()-started > config['training_seconds_limit']:
                reason = 'TRAIN_TIME_LIMIT'
                break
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
                progress('train_epoch',epoch=epoch,step=steps,epoch_cap=allowed_epochs,no_best_epochs=stopper.bad_epochs,ratio_epochs=stopper.risk_epochs)
        if reason:
            break
        progress('measure_epoch_TRAIN_and_validation',epoch=epoch)
        try:
            deadline = started+config['training_seconds_limit']
            tr = measure(model,train,config,device,deadline)
            va = measure(model,validation,config,device,deadline)
        except TrainingBudgetExpired:
            reason = 'TRAIN_TIME_LIMIT'
            break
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
    reason = reason or ('MAX_EPOCHS' if allowed_epochs == config['max_epochs'] else 'PROFILE_EPOCH_LIMIT')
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
              'partial_last_epoch_discarded':bool(reason=='TRAIN_TIME_LIMIT')}
    save(out/'training-result.json',report)
    del optimizer,model
    return cost,report
