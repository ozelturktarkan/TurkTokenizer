"""Source-only auxiliary labels; whole-document and exact-content isolation."""
from collections import Counter
import hashlib
import itertools
import json
from experiments.p153_hard_selector.data import read, records
from experiments.p153_hard_selector.policy import shared_contexts
from experiments.p157_bare_transfer.policy import bare_target, bounded


def metadata_eligible(row, document_group, excluded_contexts):
    """P21 retains -1 rows as provenance for excluded overlapping contexts."""
    group = row['inner_group']
    excluded = row['context_signature'] in excluded_contexts
    detail = f"{row['id']}:{row['unit']} document={row['document']} group={group} expected={document_group}"
    if group == -1:
        if not excluded:
            raise ValueError('P157_UNEXPLAINED_EXCLUDED_METADATA:'+detail)
        return False
    if group not in (0, 1) or group != document_group:
        raise ValueError('P157_METADATA_DOCUMENT_GROUP_MISMATCH:'+detail)
    return not excluded


def prepare(root, config, progress):
    from context_p21 import prepare_text, source_view, signature
    folder = root/'results_architecture_p21'
    plan, old_gate = read(folder/'document-plan.json'), read(folder/'admission-model.json')
    cases = read(root/'experiments/p155_propn_noun_review/cases.json')
    extras = read(root/'experiments/p156_train_positive_search/candidate-catalog.json')['records']
    related = read(root/'experiments/p156_train_positive_search/related-examples.json')
    # Reviews identify diagnostics only; their judgments never become fit labels.
    probes = {(r['id'],r['unit']):r.get('classification','P156_SUSPECT_SOURCE_REFERENCE') for r in cases+extras+related}
    reserved = {uid[0].rsplit('.',1)[0] for uid in probes}
    docs = {'train':{d for d,g in plan['documents'].items() if g==0}-reserved,
            'transfer_diagnostic':{d for d,g in plan['documents'].items() if g==1}|reserved,
            'fit':set(old_gate['fit_documents']),'threshold':set(old_gate['threshold_documents'])}
    cal, dev = list(records(folder/'calib-aligned-units.jsonl.gz')), list(records(folder/'dev-aligned-units.jsonl.gz'))
    docs['assessment'] = {r['document'] for r in dev}
    assert {r['document'] for r in cal} == docs['fit']|docs['threshold']
    for a,b in itertools.combinations(docs,2):
        assert not docs[a]&docs[b], ('P157_DOCUMENT_LEAK',a,b)
    signatures = {k:set() for k in docs}
    metadata, pool = {}, {'train':[], 'transfer_diagnostic':[]}
    legacy_excluded = set(plan['excluded_external_context_signatures'])|set(plan['excluded_cross_inner_context_signatures'])
    excluded_metadata = []
    counts = Counter()
    for row in records(folder/'native-trained/example-metadata.jsonl.gz'):
        counts['metadata_rows'] += 1
        role = 'train' if row['document'] in docs['train'] else 'transfer_diagnostic'
        assert row['document'] in docs[role]
        signatures[role].add(row['context_signature'])
        if (row['id'],row['unit']) in probes:
            metadata[(row['id'],row['unit'])] = row
        if not metadata_eligible(row, plan['documents'][row['document']], legacy_excluded):
            counts['legacy_excluded_metadata_rows'] += 1
            excluded_metadata.append({k:row[k] for k in ('id','unit','document','inner_group','context_signature')})
            continue
        if role == 'train' and row['inner_group'] != 0:
            raise ValueError(f"P157_NON_TRAIN_METADATA:{row['id']}:{row['unit']}")
        target = bare_target(row)
        if target is not None and row['label_origin']=='EXACT_WORD':
            pool[role].append({**row,'root':target[0],'label':target[1]})
    assert set(metadata)==set(probes), ('P157_MISSING_PROBES',set(probes)-set(metadata))
    contexts = {}
    for row in cal+dev:
        text = row['text']
        if text not in contexts:
            contexts[text] = signature(prepare_text(text))
        role = 'fit' if row['document'] in docs['fit'] else 'threshold' if row['document'] in docs['threshold'] else 'assessment'
        signatures[role].add(contexts[text])
    shared = shared_contexts(signatures)
    blocked = shared|legacy_excluded
    before = {'calib':len(cal),'dev':len(dev)}
    cal = [r for r in cal if contexts[r['text']] not in blocked]
    dev = [r for r in dev if contexts[r['text']] not in blocked]
    # Fixed seeded order, no baseline-score or evaluation-label mining.
    priority = lambda r: hashlib.sha256(f"{config['seed']}:{r['id']}:{r['unit']}".encode()).hexdigest()
    for role in pool:
        pool[role] = sorted([r for r in pool[role] if r['context_signature'] not in blocked],key=priority)
    wanted = {r['id'] for r in pool['train']+pool['transfer_diagnostic']+list(metadata.values())}
    source = {}
    progress('lookup_bare_source_contexts',sentences=len(wanted))
    for s in records(root/'results_architecture_p15/repaired-train.jsonl.gz'):
        if s['id'] in wanted:
            ctx,_,_ = source_view([{'raw':t['raw']} for t in s['tokens']])
            source[s['id']] = (ctx,s)
    assert set(source)==wanted
    def enrich(r, require_original=True):
        ctx,s = source[r['id']]
        assert signature(ctx)==r['context_signature'] and s['document']==r['document']
        unit = ctx.units[r['unit']]
        words = tuple(ctx.words(unit))
        assert unit.index==r['context_index'] and words[unit.index]==r['raw']
        if not bounded(words,r['keys'],config):
            counts['whole_example_bounds_skips'] += 1
            return None
        token = s['tokens'][r['token']]
        if require_original and (token['raw'] != r['raw'] or token.get('quality_status')!='ORIGINAL'
            or not (token.get('gold')==token.get('original_gold')==token.get('p12_gold'))):
            counts['non_original_or_non_exact_source_skips'] += 1
            return None
        return {**r,'words':words,'index':unit.index,'text':ctx.text,
                'source_gold':token.get('gold'),'source_original_gold':token.get('original_gold'),
                'source_quality_status':token.get('quality_status'),
                'training_label_authority':'UNCHANGED_P21_CACHED_GOLD_ROOT_POS_NOT_AGENT_REVIEW'}
    selected = {}
    for role in pool:
        cap = config['train_per_class'] if role=='train' else config['heldout_per_class']
        class_counts, doc_counts, root_counts = Counter(),Counter(),Counter()
        selected[role] = []
        for r in pool[role]:
            label,doc = r['label'],r['document']
            if class_counts[label]>=cap or doc_counts[(doc,label)]>=config['max_per_document_class'] or root_counts[(doc,r['root'],label)]>=config['max_per_document_root_class']:
                continue
            e = enrich(r)
            if e is None:
                continue
            selected[role].append(e)
            class_counts[label]+=1; doc_counts[(doc,label)]+=1; root_counts[(doc,r['root'],label)]+=1
        assert set(class_counts)=={0,1}, ('P157_INSUFFICIENT_CLASSES',role,dict(class_counts))
    train, heldout = selected['train'], selected['transfer_diagnostic']
    assert len({r['document'] for r in train if r['label']==1})>=config['min_positive_documents']
    target_rows, excluded_probes = [], []
    for uid,r in sorted(metadata.items()):
        if r['context_signature'] in blocked:
            excluded_probes.append({'id':uid[0],'unit':uid[1],'reason':'CROSS_ROLE_CONTEXT'})
            continue
        e = enrich(r,False)
        if e is None:
            excluded_probes.append({'id':uid[0],'unit':uid[1],'reason':'BOUNDS'})
            continue
        target_rows.append({**e,'review_classification':probes[uid],'agent_review_only':True,
                            'eligible_as_training_label':False})
    assert not {r['document'] for r in train}&{r['document'] for r in heldout+target_rows}
    assert '3.93' not in {r['document'] for r in train}
    counts.update(train=len(train),heldout=len(heldout),diagnostic_probes=len(target_rows))
    audit = {'documents':{k:sorted(v) for k,v in docs.items()},'reserved_diagnostic_documents':sorted(reserved),
        'excluded_cross_role_contexts':sorted(shared),'blocked_contexts':sorted(blocked),'excluded_probes':excluded_probes,
        'legacy_excluded_metadata':excluded_metadata,
        'counts':dict(counts),'before':before,'after':{'calib':len(cal),'dev':len(dev)},
        'new_head_document_disjoint':True,'agent_review_labels_imported':False,
        'label_noise_warning':'ORIGINAL does not mean linguistically correct; no new human gold',
        'overlap_method':'Exact frozen P21 observed-context signatures across all five roles; no semantic near-duplicate guarantee',
        'baseline_note':'Frozen P21 already learned original TRAIN including these diagnostics; only the NEW head is held out',
        'assessment_scope':'REUSED_DEVELOPMENT_NOT_INDEPENDENT_TEST'}
    return train,heldout,target_rows,cal,dev,docs,audit
