"""Reuse immutable failed-run ID data; verify against unchanged freshly read TRAIN."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
from experiments.p162_id_selector.policy import encode_example


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def verify(root,base):
    plan = read(base/'reuse-plan.json')
    parent = (root/plan['parent_run']).resolve()
    if not parent.is_relative_to((base/'runs').resolve()):
        raise ValueError('P162_REUSE_PARENT_OUTSIDE_RUNS')
    for name,expected in plan['parent_files_sha256'].items():
        path = (parent/name).resolve()
        if not path.is_relative_to(parent) or digest(path) != expected:
            raise ValueError('P162_REUSE_PARENT_CHANGED:'+name)
    original = base/'revisions/r0-before-bulk-packing/preparation-receipt.json'
    assert digest(original) == plan['parent_preparation_sha256']
    old_config = base/'revisions/r1-before-time-limit-removal/config.json'
    assert digest(old_config) == plan['configuration_sha256']
    original,current = read(old_config),read(base/'config.json')
    # The user explicitly removed local time/epoch limits. Data/model settings
    # must still match the immutable dataset-producing configuration exactly.
    permitted = {'wall_seconds':None,'training_seconds_limit':None,'max_epochs':None,'profile_steps':0}
    assert current == {**original,**permitted}, 'P162_UNEXPECTED_CONFIG_CHANGE'
    assert read(parent/'preregister.json')['preparation_sha256'] == plan['parent_preparation_sha256']
    assert read(parent/'result.json')['state'] == 'COST_LIMIT'
    assert not any(parent.glob('*.pt')) and not (parent/'epochs.json').exists()
    return parent,plan


def verify_profile(root,base):
    plan = read(base/'profile-reference.json')
    parent = (root/plan['run']).resolve()
    assert parent.is_relative_to((base/'runs').resolve())
    for name,expected in plan['files_sha256'].items():
        path = (parent/name).resolve()
        assert path.is_relative_to(parent) and digest(path)==expected, name
    assert digest(base/'revisions/r1-before-time-limit-removal/preparation-receipt.json')==plan['preparation_sha256']
    assert read(parent/'preregister.json')['preparation_sha256']==plan['preparation_sha256']
    assert digest(base/'model.py')==plan['model_sha256']
    assert digest(base/'packing.py')==plan['packing_sha256']
    assert read(parent/'packing-parity.json')['tensors_bitwise_equal'] is True
    assert read(parent/'result.json')['actual_training_started'] is False
    assert not any(parent.glob('*.pt'))
    return parent


def restore(root,base,train,validation,audit,out,progress,save):
    parent,plan = verify(root,base)
    old_audit = read(parent/'split-audit.json')
    assert audit == old_audit, 'P162_REUSE_SPLIT_OR_SOURCE_POLICY_CHANGED'
    vocab = read(parent/'vocabulary.json')
    manifest = read(parent/'dataset-manifest.json')
    cache = {}
    def merge(original,name,expected):
        lookup = {(r['id'],r['unit']):r for r in original}
        rows,seen = [],set()
        with gzip.open(parent/name,'rt',encoding='utf8') as stream:
            for saved in map(json.loads,stream):
                uid = (saved['id'],saved['unit'])
                assert uid not in seen
                seen.add(uid)
                r = lookup[uid]
                for field in ('document','index','keys','gold_key','source_gold','label_authority','stratum'):
                    assert r[field] == saved[field], ('P162_REUSE_ROW_CHANGED',uid,field)
                assert list(r['words']) == saved['words']
                row = {**r,'context_keys':saved['context_keys']}
                assert encode_example(row,vocab) == saved['encoded']
                assert saved['target_index'] == r['keys'].index(r['gold_key'])
                row.update(encoded=saved['encoded'],target_index=saved['target_index'])
                rows.append(row)
                for word,keys in zip(r['words'],saved['context_keys'],strict=True):
                    item=(tuple(keys),True)
                    assert word not in cache or cache[word] == item
                    cache[word]=item
        assert len(rows) == expected
        return rows
    progress('reuse_verified_ID_dataset')
    tr=merge(train,'train-id-choices.jsonl.gz',manifest['train_units'])
    va=merge(validation,'validation-id-choices.jsonl.gz',manifest['validation_units'])
    names=['vocabulary.json','dataset-manifest.json','train-id-choices.jsonl.gz','validation-id-choices.jsonl.gz',
           'train-root-ids.jsonl.gz','train-root_pos-ids.jsonl.gz','train-affix_chain-ids.jsonl.gz','train-other-ids.jsonl.gz']
    for name in names:
        shutil.copyfile(parent/name,out/name)
        assert digest(out/name) == plan['parent_files_sha256'][name]
    save(out/'reuse-receipt.json',{'parent':str(parent),'train':len(tr),'validation':len(va),
         'files_sha256':{name:digest(out/name) for name in names},'fresh_source_and_split_matched':True,
         'labels_or_vocabulary_changed':False,'previous_training_checkpoint':None})
    return tr,va,vocab,cache,manifest
