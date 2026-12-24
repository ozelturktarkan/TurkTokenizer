"""Reuse frozen candidate contexts; verify original TRAIN labels without fitting."""
import gzip
import json
from collections import Counter


def read(path):return json.loads(path.read_text(encoding='utf8'))


def records(path):
    with gzip.open(path,'rt',encoding='utf8') as stream:
        for line in stream:yield json.loads(line)


def load(root,config,tick):
    from context_p21 import source_view,signature
    from morphology_p21 import source_path
    from experiments.p160_tiny_selector.policy import source_consistent
    from experiments.p157_bare_transfer.data import metadata_eligible
    source=root/config['source_run'];audit=read(source/'split-audit.json')
    docs={k:set(v) for k,v in audit['documents'].items()}
    for a in docs:
        for b in docs:
            if a!=b:assert not docs[a]&docs[b],('P169_DOCUMENT_LEAK',a,b)
    plan=read(root/'results_architecture_p21/document-plan.json')
    blocked=set(audit['blocked_contexts'])
    data={'train':list(records(source/'train-id-choices.jsonl.gz')),
          'heldout':list(records(source/'validation-id-choices.jsonl.gz'))}
    assert len(data['train'])==config['expected_train_rows']
    assert len(data['heldout'])==config['expected_inner_validation_rows']
    lookup={}
    for role,rows in data.items():
        for row in rows:
            uid=(row['id'],row['unit'])
            assert uid not in lookup and row['document'] in docs[role]
            assert row['eligible_for_fit']==(role=='train')
            assert row['label_authority']=='UNCHANGED_P21_SOURCE_REFERENCE_NOT_AGENT_OR_HUMAN_REVIEW'
            assert not row['semantic_human_verification']
            assert len(row['words'])==len(row['context_keys'])
            assert set(row['context_keys'][row['index']])==set(row['keys'])
            assert row['gold_key'] in row['keys'] and row['keys'][row['target_index']]==row['gold_key']
            lookup[uid]=(role,row)
    tick('verify_frozen_TRAIN_metadata',targets=len(lookup))
    metadata={}
    for row in records(root/'results_architecture_p21/native-trained/example-metadata.jsonl.gz'):
        uid=(row['id'],row['unit'])
        if uid not in lookup:continue
        assert uid not in metadata
        role,saved=lookup[uid]
        assert metadata_eligible(row,plan['documents'][row['document']],blocked)
        assert row['inner_group']==(0 if role=='train' else 1)
        for name in ('document','keys','gold_key'):assert row[name]==saved[name],(uid,name)
        assert row['context_index']==saved['index'] and row['label_origin']=='EXACT_WORD'
        metadata[uid]=row
    assert set(metadata)==set(lookup)
    wanted={uid[0] for uid in lookup};original={}
    tick('verify_original_TRAIN_labels_and_contexts')
    for sentence in records(root/'results_architecture_p15/repaired-train.jsonl.gz'):
        if sentence['id'] in wanted:
            assert sentence['id'] not in original
            original[sentence['id']]=sentence
    assert set(original)==wanted
    plans={};contexts={'train':set(),'heldout':set()};seen=set();label_counts=Counter()
    for uid,(role,saved) in lookup.items():
        meta=metadata[uid];sentence=original[uid[0]]
        if uid[0] not in plans:plans[uid[0]]=source_view([{'raw':t['raw']} for t in sentence['tokens']])[0]
        ctx=plans[uid[0]];sig=signature(ctx);unit=ctx.units[uid[1]]
        assert sig==meta['context_signature'] and sig not in blocked
        assert sentence['document']==saved['document']
        assert list(ctx.words(unit))==saved['words'] and unit.index==saved['index']
        token=sentence['tokens'][meta['token']]
        canonical=source_path(token['gold']) if token.get('gold') else None
        assert source_consistent(meta,token,canonical['key'] if canonical else None),uid
        assert token['gold']==saved['source_gold']
        assert (sig,uid[1]) not in seen
        seen.add((sig,uid[1]));contexts[role].add(sig)
        saved['context_signature']=sig
        label_counts[role]+=1
    assert not contexts['train']&contexts['heldout']
    # P162's exported contexts were required to have complete native searches.
    # Their immutable receipt and unchanged policy are verified by preparation.
    report={'rows':dict(label_counts),'documents':{k:sorted({r['document'] for r in rows}) for k,rows in data.items()},
            'source_run':str(source),'original_labels_revalidated':True,'labels_changed':False,
            'candidate_context_source':'P162_COMPLETE_UNSELECTED_NATIVE_CONTEXT_EXPORT',
            'exact_cross_role_context_overlap':0,'reserved_documents':audit['reserved_review_documents'],
            'parent_blocked_context_count':len(blocked),'new_sampling':False,
            'near_duplicate_audit':False,'human_semantic_validation':False,
            'assessment_scope':'REUSED_TRAIN_INNER_VALIDATION_NOT_INDEPENDENT_TEST'}
    return data,report
