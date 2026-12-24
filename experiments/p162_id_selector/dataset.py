"""Build inspectable ID-choice datasets from frozen source records, once per run."""
from collections import Counter
import gzip
import json
from experiments.p162_id_selector.policy import lattice, vocabulary, target_known, encode_example


def attach(rows, provider, config, cache, progress, label):
    kept, excluded = [], []
    for n,row in enumerate(rows):
        context, reason = lattice(row['words'],row['index'],row['keys'],provider,config,cache)
        if reason:
            excluded.append({'id':row['id'],'unit':row['unit'],'reason':reason})
        else:
            kept.append({**row,'context_keys':context})
        if (n+1)%256 == 0 or n+1 == len(rows):
            progress(label,done=n+1,total=len(rows))
    return kept, excluded


def encode(rows, vocab):
    kept, excluded = [], []
    for row in rows:
        if not target_known(row['keys'],vocab):
            excluded.append({'id':row['id'],'unit':row['unit'],'reason':'UNKNOWN_TARGET_ROOT_OR_EVENT_ID'})
            continue
        kept.append({**row,'encoded':encode_example(row,vocab),'target_index':row['keys'].index(row['gold_key'])})
    return kept, excluded


def export(path, rows):
    with gzip.open(path,'wt',encoding='utf8',compresslevel=3) as stream:
        for r in rows:
            x = {k:r[k] for k in ('id','unit','document','words','index','keys','gold_key','source_gold','label_authority','stratum','target_index')}
            x.update(encoded=r['encoded'],context_keys=r['context_keys'],eligible_for_fit=path.name.startswith('train-'),
                     semantic_human_verification=False)
            stream.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')


def prepare_ids(train, validation, provider, config, out, progress, save):
    cache = {}
    train, ta = attach(train,provider,config,cache,progress,'build_TRAIN_candidate_ID_contexts')
    validation, va = attach(validation,provider,config,cache,progress,'build_validation_candidate_ID_contexts')
    vocab = vocabulary(train,config)
    train, tb = encode(train,vocab)
    validation, vb = encode(validation,vocab)
    if len(train)<config['min_train_examples'] or len({r['document'] for r in train})<config['min_train_documents']:
        raise ValueError('P162_INSUFFICIENT_ID_TRAIN')
    if len(validation)<config['min_validation_examples'] or len({r['document'] for r in validation})<4:
        raise ValueError('P162_INSUFFICIENT_ID_VALIDATION')
    assert not {r['document'] for r in train}&{r['document'] for r in validation}
    assert not {r['context_signature'] for r in train}&{r['context_signature'] for r in validation}
    save(out/'vocabulary.json',vocab)
    export(out/'train-id-choices.jsonl.gz',train)
    export(out/'validation-id-choices.jsonl.gz',validation)
    # Three non-overlapping task views of ONE source corpus, not three independent corpora.
    views = {}
    for family in ('root','root_pos','affix_chain','other'):
        subset = [r for r in train if r['stratum']==family]
        export(out/('train-'+family+'-ids.jsonl.gz'),subset)
        views[family] = len(subset)
    manifest = {'train_units':len(train),'validation_units':len(validation),
                'train_documents':len({r['document'] for r in train}),
                'validation_documents':len({r['document'] for r in validation}),
                'disjoint_train_task_views':views,'source_corpora':1,'synthetic_labels':0,
                'exclusions':{'train':ta+tb,'validation':va+vb},
                'validation_role':'CHECKPOINT_SELECTION_NOT_INDEPENDENT_TEST',
                'target_unknown_policy':'WHOLE_EXAMPLE_P21_FALLBACK; no candidate removal',
                'context_unknown_policy':'Explicit UNK root/event/POS IDs; empty native set is zero morphology vector',
                'context_has_gold':False,'P21_physical_IDs_changed':False,
                'label_warning':'Source screened and known suspects removed; no independent semantic gold claim'}
    save(out/'dataset-manifest.json',manifest)
    return train,validation,vocab,cache,manifest
