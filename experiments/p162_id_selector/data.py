"""Fixed source-consistency filter and diverse TRAIN sampling; no evaluation mining."""
from collections import Counter
import hashlib
import heapq
import itertools
from experiments.p153_hard_selector.data import read, records
from experiments.p157_bare_transfer.data import metadata_eligible
from experiments.p162_id_selector.policy import fields, family, in_scope, source_consistent, shared_contexts


def prepare(root,config,progress):
    from context_p21 import prepare_text, source_view, signature
    from morphology_p21 import source_path
    folder = root/'results_architecture_p21'
    plan,old_gate = read(folder/'document-plan.json'),read(folder/'admission-model.json')
    cases = read(root/'experiments/p155_propn_noun_review/cases.json')
    extras = read(root/'experiments/p156_train_positive_search/candidate-catalog.json')['records']
    related = read(root/'experiments/p156_train_positive_search/related-examples.json')
    reviewed = [r for r in read(root/'experiments/p154_reference_review/cases.json') if r['split']=='TRAIN']
    probes = {(r['id'],r['unit']):r.get('classification','P156_SUSPECT_SOURCE_REFERENCE') for r in extras+related+cases+reviewed}
    # P161 found a wrong ORIGINAL reference for pillow/yastik in this TRAIN doc.
    # Reserve the whole document; never turn the agent's suggested label into gold.
    probes[('3.158.16',10)] = 'P161_SUSPECT_YASTIK_SOURCE_NOT_TRAINING_GOLD'
    reserved = {uid[0].rsplit('.',1)[0] for uid in probes}
    docs = {'train':{d for d,g in plan['documents'].items() if g==0}-reserved,
            'heldout':{d for d,g in plan['documents'].items() if g==1}-reserved,
            'diagnostic':reserved, 'fit':set(old_gate['fit_documents']), 'threshold':set(old_gate['threshold_documents'])}
    cal,dev = list(records(folder/'calib-aligned-units.jsonl.gz')),list(records(folder/'dev-aligned-units.jsonl.gz'))
    docs['assessment'] = {r['document'] for r in dev}
    assert {r['document'] for r in cal} == docs['fit']|docs['threshold']
    for a,b in itertools.combinations(docs,2):
        assert not docs[a]&docs[b],('P162_DOCUMENT_LEAK',a,b)
    signatures = {role:set() for role in docs}
    blocked_legacy = set(plan['excluded_external_context_signatures'])|set(plan['excluded_cross_inner_context_signatures'])
    pools = {role:{f:[] for f in ('root_pos','affix_chain','root','other')} for role in ('train','heldout')}
    metadata,seen_gold,conflicts = {},{},set()
    counts = Counter()
    exclusions = []
    def priority(r):
        return int(hashlib.sha256(f"{config['seed']}:{r['id']}:{r['unit']}".encode()).hexdigest(),16)
    progress('scan_frozen_TRAIN_metadata')
    for n,row in enumerate(records(folder/'native-trained/example-metadata.jsonl.gz')):
        counts['metadata_rows'] += 1
        role = 'diagnostic' if row['document'] in reserved else 'train' if row['document'] in docs['train'] else 'heldout'
        assert row['document'] in docs[role]
        signatures[role].add(row['context_signature'])
        if (row['id'],row['unit']) in probes:
            metadata[(row['id'],row['unit'])] = row
        if not metadata_eligible(row,plan['documents'][row['document']],blocked_legacy):
            counts['legacy_excluded_rows'] += 1
            continue
        if role == 'diagnostic' or row['label_origin'] != 'EXACT_WORD':
            continue
        identity = (row['context_signature'],row['unit'])
        if identity in seen_gold and seen_gold[identity] != row['gold_key']:
            conflicts.add(identity)
        seen_gold[identity] = row['gold_key']
        assert row['gold_key'] in row['keys'] and len(set(row['keys']))==len(row['keys'])
        if not in_scope([row['raw']],row['keys'],config):
            counts['path_bounds_skips'] += 1
            continue
        f = family(row)
        row = {**row,'stratum':f}
        heap = pools[role][f]
        cap = config['pool_per_family'] if role=='train' else config['heldout_pool_per_family']
        entry = (-priority(row),n,row)
        if len(heap)<cap:
            heapq.heappush(heap,entry)
        elif entry>heap[0]:
            heapq.heapreplace(heap,entry)
    assert set(metadata)==set(probes),('P162_MISSING_REVIEW_PROBE',set(probes)-set(metadata))
    contexts = {}
    for row in cal+dev:
        if row['text'] not in contexts:
            contexts[row['text']] = signature(prepare_text(row['text']))
        role = 'fit' if row['document'] in docs['fit'] else 'threshold' if row['document'] in docs['threshold'] else 'assessment'
        signatures[role].add(contexts[row['text']])
    shared = shared_contexts(signatures)
    blocked = shared|blocked_legacy
    before = {'calib':len(cal),'dev':len(dev)}
    cal = [r for r in cal if contexts[r['text']] not in blocked]
    dev = [r for r in dev if contexts[r['text']] not in blocked]
    for role in pools:
        for f,heap in pools[role].items():
            pools[role][f] = sorted([x[2] for x in heap if x[2]['context_signature'] not in blocked and
                                    (x[2]['context_signature'],x[2]['unit']) not in conflicts],key=priority)
    candidates = [r for p in pools.values() for rows in p.values() for r in rows]+list(metadata.values())
    wanted = {r['id'] for r in candidates}
    source = {}
    progress('read_original_TRAIN_contexts',sentences=len(wanted))
    for sentence in records(root/'results_architecture_p15/repaired-train.jsonl.gz'):
        if sentence['id'] in wanted:
            source[sentence['id']] = sentence
    assert set(source)==wanted
    context_cache = {}
    def enrich(row,strict=True):
        s = source[row['id']]
        if row['id'] not in context_cache:
            context_cache[row['id']] = source_view([{'raw':t['raw']} for t in s['tokens']])[0]
        ctx = context_cache[row['id']]
        assert signature(ctx)==row['context_signature'] and s['document']==row['document']
        unit = ctx.units[row['unit']]
        words = tuple(ctx.words(unit))
        assert unit.index==row['context_index'] and words[unit.index]==row['raw']
        if not in_scope(words,row['keys'],config):
            counts['context_bounds_skips'] += 1
            return None
        token = s['tokens'][row['token']]
        gold = source_path(token['gold']) if token.get('gold') else None
        if strict and not source_consistent(row,token,gold['key'] if gold else None):
            counts['source_consistency_skips'] += 1
            exclusions.append({'id':row['id'],'unit':row['unit'],'reason':'SOURCE_INCONSISTENT'})
            return None
        return {**row,'words':words,'index':unit.index,'text':ctx.text,
                'source_gold':token.get('gold'),'source_quality_status':token.get('quality_status'),
                'label_authority':'UNCHANGED_P21_SOURCE_REFERENCE_NOT_AGENT_OR_HUMAN_REVIEW'}
    selected = {}
    for role in pools:
        cap = config['train_examples'] if role=='train' else config['heldout_examples']
        streams = {f:iter(rows) for f,rows in pools[role].items()}
        chosen,seen,doc_count,root_count = [],set(),Counter(),Counter()
        while streams and len(chosen)<cap:
            for f in list(streams):
                row = next(streams[f],None)
                if row is None:
                    del streams[f]
                    continue
                identity = (row['context_signature'],row['unit'])
                root_key = (row['document'],fields(row['gold_key'])[0])
                if (identity in seen or doc_count[row['document']]>=config['max_per_document'] or
                    root_count[root_key]>=config['max_per_document_root']):
                    continue
                enriched = enrich(row)
                if enriched is None:
                    continue
                chosen.append(enriched)
                seen.add(identity)
                doc_count[row['document']] += 1
                root_count[root_key] += 1
                if len(chosen)==cap:
                    break
        selected[role] = chosen
    train,heldout = selected['train'],selected['heldout']
    if len(train)<config['min_train_examples'] or len({r['document'] for r in train})<config['min_train_documents']:
        raise ValueError('P162_INSUFFICIENT_SOURCE_CONSISTENT_TRAIN')
    if len(heldout)<32 or len({r['document'] for r in heldout})<4:
        raise ValueError('P162_INSUFFICIENT_HELDOUT_DIAGNOSTIC')
    target_rows,skipped_probes = [],[]
    for uid,row in sorted(metadata.items()):
        if row['context_signature'] in blocked:
            skipped_probes.append({'id':uid[0],'unit':uid[1],'reason':'CROSS_ROLE_CONTEXT'})
            continue
        enriched = enrich(row,False)
        if enriched is not None:
            target_rows.append({**enriched,'review_classification':probes[uid],
                                'agent_review_only':True,'eligible_as_training_label':False})
        else:
            skipped_probes.append({'id':uid[0],'unit':uid[1],'reason':'WHOLE_EXAMPLE_BOUNDS'})
    for role,rows in selected.items():
        assert {r['document'] for r in rows}<=docs[role]
    assert all(r['inner_group']==0 for r in train)
    counts.update(train=len(train),heldout=len(heldout),probes=len(target_rows),conflicting_context_units=len(conflicts))
    audit = {'documents':{k:sorted(v) for k,v in docs.items()}, 'reserved_review_documents':sorted(reserved),
             'blocked_contexts':sorted(blocked),'excluded_cross_role_contexts':sorted(shared),
             'skipped_probes':skipped_probes,'source_exclusions':exclusions,'counts':dict(counts),'before':before,'after':{'calib':len(cal),'dev':len(dev)},
             'sampling':'Fixed hash order, round-robin contrast families, document/root caps; no scores/evaluation outcomes used',
             'train_strata':dict(Counter(r['stratum'] for r in train)),
             'train_documents':len({r['document'] for r in train}),
             'label_warning':'Source-consistent is NOT independently human-validated; ORIGINAL labels can be wrong',
             'agent_labels_imported':False,'new_head_document_disjoint':True,
             'overlap_method':'Exact frozen observed-context signatures across six roles; no near-duplicate guarantee',
             'assessment_scope':'REUSED_DEVELOPMENT_NOT_INDEPENDENT_TEST',
             'baseline_note':'Frozen P21 already saw original TRAIN; heldout becomes checkpoint-selection validation for NEW component',
             'validation_used_for_checkpoint_selection':True,
             'data_change':'P161 yastik document 3.158 quarantined; no labels rewritten; expanded sample caps',
             'clean_means':'Integrity screened, exact overlap removed, known suspect docs quarantined; NOT guaranteed semantic gold'}
    progress('source_consistent_selection_ready',**dict(counts))
    return train,heldout,target_rows,cal,dev,docs,audit
