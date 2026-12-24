"""One auditable tensor edit, with no forward pass, gradients or label fitting."""
import gzip
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
PARENT = ROOT / 'experiments/p162_id_selector/runs/20261127T175648228748Z'
BEST_SHA = '5c40f30e45fd5423947346168303f9fb95e88c48a060ced20cec9603a9c6c5dd'


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def records(path):
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        for line in stream:
            yield json.loads(line)


def verify_parent():
    receipt = read(PARENT/'receipt.json')
    assert receipt['state'] == 'COMPLETE'
    assert digest(PARENT/'best.pt') == BEST_SHA
    for name, expected in receipt['outputs_sha256'].items():
        if digest(PARENT/name) != expected:
            raise ValueError('P165_PARENT_OUTPUT_CHANGED:'+name)
    prep = ROOT/'experiments/p162_id_selector/preparation-receipt.json'
    assert digest(prep) == receipt['preparation_sha256']
    for name, expected in read(prep)['sources_sha256'].items():
        if digest(ROOT/name) != expected:
            raise ValueError('P165_PARENT_SOURCE_CHANGED:'+name)
    from stable_p21 import verify_lock
    verify_lock()
    return receipt


def prepare():
    import shutil
    import torch
    from experiments.p162_id_selector.model import ContextSelector
    from experiments.p162_id_selector.io_guard import atomic_json
    from experiments.p162_id_selector.train import checkpoint
    verify_parent()
    out = BASE/'artifacts'
    if out.exists():
        raise FileExistsError('P165 artifacts already exist; do not overwrite a prepared edit')
    x = torch.load(PARENT/'best.pt', map_location='cpu', weights_only=True)
    assert x['training']['epoch'] == 4 and x['training']['correct'] == 428
    state = x['state_dict']
    weights = state['roots.weight']
    frequency = torch.zeros(weights.shape[0], dtype=torch.float64)
    train_rows = 0
    for row in records(PARENT/'train-id-choices.jsonl.gz'):
        train_rows += 1
        # Context inputs only. No target indices, source labels or validation.
        for alternatives in row['encoded']['context_ids']:
            for path in alternatives:
                root_id = path[0]
                assert root_id >= 2, 'Unexpected TRAIN UNK root'
                frequency[root_id] += 1.0/len(alternatives)
    assert train_rows == 4081 and frequency.sum() > 0
    centroid = (frequency[:, None]*weights.double()).sum(0)/frequency.sum()
    centroid = centroid.to(weights.dtype)
    torch.manual_seed(x['config']['seed'])
    initial = ContextSelector(x['config'], x['vocabulary']).state_dict()['roots.weight'][1].clone()
    # Reproduce only AdamW's decay on a row never read by any TRAIN input.
    for _ in range(x['training']['steps']):
        initial.mul_(1-x['config']['learning_rate']*x['config']['weight_decay'])
    decay_error = float((initial-weights[1]).abs().max())
    assert decay_error < 1e-6, ('UNK_NOT_DECAY_ONLY', decay_error)
    before = weights[1].clone()
    edited = {**x, 'state_dict': {k:v.clone() for k,v in state.items()}}
    edited['state_dict']['roots.weight'][1].copy_(centroid)
    changes = {k:int((v != edited['state_dict'][k]).sum()) for k,v in state.items()}
    assert sum(changes.values()) == 24 and changes['roots.weight'] == 24
    assert all(torch.isfinite(v).all() for v in edited['state_dict'].values())
    edited['weight_edit'] = {
        'experiment':'P165', 'parent_checkpoint_sha256':BEST_SHA,
        'method':'ROOT_UNK_TRAIN_CONTEXT_WORD_NORMALIZED_CENTROID',
        'changed_tensor':'roots.weight', 'changed_row':1, 'changed_parameters':24,
        'forward_passes':0, 'gradient_steps':0,
        'training_metrics_are_parent_only':True,
        'scope':'Unknown context roots only; unknown target candidates still fall back to P21',
        'status':'UNVALIDATED_EDIT_CANDIDATE',
    }
    out.mkdir(parents=True)
    shutil.copyfile(PARENT/'best.pt', out/'best-epoch4.pt')
    checkpoint(out/'edited-epoch4.pt', edited)
    restored = torch.load(out/'edited-epoch4.pt', map_location='cpu', weights_only=True)
    assert all(torch.equal(v,restored['state_dict'][k]) for k,v in edited['state_dict'].items())
    audit = {**edited['weight_edit'], 'train_examples':train_rows,
        'training_root_unknown_occurrences':0, 'decay_only_max_error':decay_error,
        'centroid_definition':'Each nonempty context word has total mass 1, equally divided among its native candidates; repeated TRAIN contexts retain their training multiplicity.',
        'labels_used':False, 'validation_used_for_centroid':False,
        'known_root_rows_in_centroid':int((frequency>0).sum()),
        'old_vector':before.tolist(), 'new_vector':centroid.tolist(),
        'old_norm':float(before.norm()), 'new_norm':float(centroid.norm()),
        'changes_by_tensor':changes, 'parameters':sum(v.numel() for v in state.values()),
        'source':'https://rikiyat.github.io/blog/weight-space-programming/',
        'relation_to_source':'Inspired direct edit, not an implementation of a prescribed algorithm; effect unmeasured.',
        'known_limitation':'Nonlinear encoders do not make the centroid a guaranteed neutral input. Only root UNK is edited; known-root errors are not directly repaired.',
        'observation':'Earlier read-only audit found root UNK in 255/477 validation examples. This helped choose the edit target; validation is development data.',
        'input_sha256':{n:digest(PARENT/n) for n in ['best.pt','train-id-choices.jsonl.gz']},
        'outputs_sha256':{n:digest(out/n) for n in ['best-epoch4.pt','edited-epoch4.pt']},
        'P21_changed':False, 'P162_changed':False, 'ID_mapping_changed':False,
    }
    atomic_json(BASE/'edit-receipt.json',audit)
    print(json.dumps({k:audit[k] for k in ['status','changed_parameters','decay_only_max_error','old_norm','new_norm','known_root_rows_in_centroid']},ensure_ascii=False))


if __name__ == '__main__':
    import sys
    sys.path.insert(0,str(ROOT))
    prepare()
