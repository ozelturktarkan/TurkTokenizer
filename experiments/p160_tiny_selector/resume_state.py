"""Read-only verification of a pinned, completed training phase. No silent refit."""
import hashlib
import itertools
import json
import math
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def verify_resume(root,base,config):
    root,base = Path(root).resolve(),Path(base).resolve()
    plan = read(base/'resume-plan.json')
    if plan['mode']!='REUSE_TRAINED_MODEL_EVALUATION_ONLY' or plan['retrain_allowed']:
        raise ValueError('P160_INVALID_RESUME_MODE')
    parent = (root/plan['parent_run']).resolve()
    if not parent.is_relative_to(base/'runs') or not parent.is_dir():
        raise ValueError('P160_INVALID_PARENT_RUN')
    required = {'model.pt','train-sample.json','heldout-sample.json','probe-sample.json','split-audit.json',
                'cost.json','vocabulary.json','steps.jsonl','preregister.json','run.log','result.json'}
    if not required <= set(plan['parent_files_sha256']):
        raise ValueError('P160_RESUME_ARTIFACTS_MISSING')
    for name,expected in plan['parent_files_sha256'].items():
        if Path(name).name!=name or digest(parent/name)!=expected:
            raise ValueError('P160_PARENT_ARTIFACT_CHANGED:'+name)
    registration = read(parent/'preregister.json')
    if registration['config']!=config:
        raise ValueError('P160_RESUME_CONFIG_CHANGED')
    for name,expected in registration['preparation']['sources_sha256'].items():
        original = (root/plan['original_source_archive'].get(name,name)).resolve()
        if not original.is_relative_to(root) or digest(original)!=expected:
            raise ValueError('P160_PARENT_SOURCE_CHANGED:'+name)
    steps = [json.loads(line) for line in (parent/'steps.jsonl').read_text(encoding='utf8').splitlines()]
    cost = read(parent/'cost.json')
    if [r['step'] for r in steps]!=list(range(1,cost['planned_steps']+1)) or len(steps)!=512:
        raise ValueError('P160_PARENT_TRAINING_INCOMPLETE')
    if not all(math.isfinite(r['loss']) and math.isfinite(r['seconds']) and r['seconds']>=0 for r in steps):
        raise ValueError('P160_PARENT_TRAINING_INVALID')
    audit = read(parent/'split-audit.json')
    docs = {k:set(v) for k,v in audit['documents'].items()}
    for a,b in itertools.combinations(docs,2):
        if docs[a]&docs[b]:
            raise ValueError('P160_PARENT_DOCUMENT_OVERLAP')
    train = read(parent/'train-sample.json')
    if not all(r['inner_group']==0 and r['document'] in docs['train'] for r in train):
        raise ValueError('P160_PARENT_TRAIN_ROLE_CHANGED')
    # This marker follows gradient assertions, checkpoint save/load and score parity
    # in the hash-verified parent engine; gradient magnitudes were not persisted.
    log = (parent/'run.log').read_text(encoding='utf8')
    if '"phase": "diagnostic_heldout"' not in log:
        raise ValueError('P160_PARENT_CHECKPOINT_PHASE_NOT_REACHED')
    return parent,plan,steps,audit


def evaluation_rows(root,audit):
    from experiments.p153_hard_selector.data import records
    from context_p21 import prepare_text,signature
    blocked = set(audit['blocked_contexts'])
    cache = {}
    result=[]
    for name in ('calib','dev'):
        rows=[]
        for row in records(root/f'results_architecture_p21/{name}-aligned-units.jsonl.gz'):
            if row['text'] not in cache:
                cache[row['text']]=signature(prepare_text(row['text']))
            if cache[row['text']] not in blocked:
                rows.append(row)
        if len(rows)!=audit['after'][name]:
            raise ValueError('P160_RESUME_EVALUATION_DENOMINATOR_CHANGED:'+name)
        expected = (set(audit['documents']['fit'])|set(audit['documents']['threshold'])) if name=='calib' else set(audit['documents']['assessment'])
        if not {r['document'] for r in rows}<=expected:
            raise ValueError('P160_RESUME_EVALUATION_DOCUMENTS_CHANGED:'+name)
        result.append(rows)
    return result
