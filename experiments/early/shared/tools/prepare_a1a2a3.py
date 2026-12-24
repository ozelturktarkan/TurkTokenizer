"""Export all 252 requested hard-negative targets without fitting or relabeling."""
import collections
import gzip
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from analysis_schema_s06e import lemma_pos_key, path_key
from report_s05six import read, rows
import evaluation_common as ev

DEST = ROOT / 'training/a1a2a3-v0.1'
RESULTS = ROOT / 'results_a1a2a3_preparation'


def build():
    if DEST.exists() or RESULTS.exists():
        raise RuntimeError('Refusing to overwrite preparation')
    frozen = read(ROOT / 'results_s06e_r5/historical-freeze.json')
    delivery = ROOT / 'results_s06e_r5/delivery-manifest.json'
    frozen.update(read(delivery)['files'])
    frozen[delivery.relative_to(ROOT).as_posix()] = sha(delivery)
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    names = ['A1-A2-A3-protokol-v0.1.json', 'results_s06e_r5/remaining-errors.json',
             'results_s06e_r5/score-diagnosis.json', 'upstream/base/evaluation/context-corpus.jsonl',
             'results_s06e_r5/lexical/context-runtime-decisions.jsonl.gz',
             'tools/prepare_a1a2a3.py']
    sources = {n: sha(ROOT / n) for n in names}
    targets = read(ROOT / 'results_s06e_r5/remaining-errors.json')['selection_with_candidate']
    assert len(targets) == len({t['id'] for t in targets}) == 252
    wanted = {t['id']: t for t in targets}
    diagnostics = {r['id']: r for r in read(ROOT / 'results_s06e_r5/score-diagnosis.json')['rows']}
    docs = {d['id']: d for d in rows(ROOT / 'upstream/base/evaluation/context-corpus.jsonl')}
    by_doc = collections.defaultdict(list)
    for t in targets: by_doc[t['document_id']].append(t)
    records = []; used_docs = []; counts = collections.Counter(); flags_count = collections.Counter()
    with gzip.open(ROOT / names[4], 'rt', encoding='utf-8') as src:
        for line in src:
            out = json.loads(line); did = out['document_id']
            if did not in by_doc: continue
            doc = docs[did]
            assert out['raw'] == doc['text'] and out['tokenizer_version'] == 'S06E-R5-Lexical-v0.1.0'
            spans = {(t['start'], t['end']): (i, t) for i, t in enumerate(out['tokens'])}
            golds = {g['id']: g for s in doc['sentences'] for g in s['tokens']}
            used_docs.append({'document_id': did, 'genre': doc['genre'], 'raw': doc['text'],
                'raw_utf8_sha256': __import__('hashlib').sha256(doc['text'].encode('utf-8')).hexdigest(),
                'frozen_runtime_cache': names[4], 'context_usage': 'FULL_DOCUMENT',
                'target_ids': [t['id'] for t in by_doc[did]]})
            for target in by_doc[did]:
                g = golds[target['id']]
                i, token = spans[g['document_start'], g['document_end']]
                assert token['raw'] == target['surface'] and token['analysis']['search_complete']
                aa = token['analysis']['analyses']; ids = {a['analysis_id'] for a in aa}
                assert len(ids) == len(aa)
                positives = [a for a in aa if ev.match(a, g)]
                negatives = [a for a in aa if not ev.match(a, g)]
                preferred = token['context_decision']['preferred_analysis']
                assert positives and negatives and preferred in negatives
                assert ev.pair(preferred) == target['preferred']
                declared = [a for a in positives if ev.match(a, g, True)]
                groups = collections.defaultdict(list)
                for a in positives: groups[path_key(a)].append(a['analysis_id'])
                contrast_same_lemma = any(a['lemma'] == g['lemma'] for a in negatives)
                flags = []
                if not g.get('feats'): flags.append('NO_FEATURE_GOLD')
                elif not declared: flags.append('NO_POSITIVE_MATCHES_ALL_DECLARED_FEATURES')
                if len(groups) > 1: flags.append('MULTIPLE_POSITIVE_FUNCTIONAL_PATHS')
                if contrast_same_lemma: flags.append('SAME_LEMMA_POS_CONTRAST_REVIEW')
                if any(len(v) > 1 for v in groups.values()): flags.append('EQUIVALENT_RECORD_IDS_NOT_EXTRA_POSITIVES')
                diag = diagnostics.get(target['id'])
                scores = token['decision_layers']['candidate_max_marginals']
                assert set(scores) == ids and all(math.isfinite(v) for v in scores.values())
                best_pos = max(scores[a['analysis_id']] for a in positives)
                best_neg = max(scores[a['analysis_id']] for a in negatives)
                assert best_neg >= best_pos - 1e-8
                records.append({'id': target['id'], 'document_id': did, 'token_index': i,
                    'sentence': target['sentence'], 'surface': token['raw'], 'start': token['start'], 'end': token['end'],
                    'gold': target['gold'], 'label_scope': 'LEMMA_POS',
                    'gold_review_status': 'UNADJUDICATED_ORIGINAL_REFERENCE',
                    'positive_analysis_ids': [a['analysis_id'] for a in positives],
                    'positive_functional_groups': [{'key': k, 'analysis_ids': v} for k, v in sorted(groups.items())],
                    'negative_analysis_ids': [a['analysis_id'] for a in negatives],
                    'hard_negative_analysis_id': preferred['analysis_id'],
                    'declared_feature_matching_positive_ids': [a['analysis_id'] for a in declared] if g.get('feats') else None,
                    'gold_full_morpheme_path_available': False,
                    'preferred_before_training': ev.pair(preferred),
                    'baseline_gap_best_positive_minus_best_negative': best_pos - best_neg,
                    'score_scope': 'RETAINED_CONFIGURATION_MAX_MARGINAL_NOT_LOCAL_LOGIT',
                    'detailed_component_audit': {'largest_negative_component': diag['largest_negative_component'],
                        'component_delta': diag['component_delta'], 'scope': 'CONSTRAINED_RETAINED_PLANS'} if diag else None,
                    'cause_established_for_all_candidates': False,
                    'review_flags': flags, 'candidate_analyses': aa,
                    'split_role': 'TRAIN_HARD_NEGATIVE_SUPPLEMENT_STAGING',
                    'A2_abstention_filters_this_example': False})
                counts.update(targets=1, positive_records=len(positives), negative_records=len(negatives),
                              positive_functional_groups=len(groups), detailed_component_audits=int(diag is not None))
                flags_count.update(flags)
    assert len(records) == 252 and {r['id'] for r in records} == set(wanted)
    assert counts['detailed_component_audits'] == 20
    ordering = {t['id']: i for i, t in enumerate(targets)}
    records.sort(key=lambda r: ordering[r['id']])
    DEST.mkdir(parents=True); RESULTS.mkdir()
    for name, data in [('hard-negatives.jsonl', records), ('documents.jsonl', used_docs)]:
        with (DEST / name).open('w', encoding='utf-8', newline='\n') as dst:
            for row in data: dst.write(json.dumps(row, ensure_ascii=False) + '\n')
    save_json(DEST / 'excluded-from-new-evaluation.json', {
        'unit': 'WHOLE_DOCUMENT_AND_DUPLICATES', 'MAIN_document_ids': sorted(docs),
        'hard_negative_document_ids': sorted(by_doc),
        'reason': 'All MAIN was repeatedly observed; 252 targets are now designated training material.'})
    save_json(RESULTS / 'historical-freeze.json', frozen)
    summary = {'status': 'PREPARED_NOT_TRAINED', 'counts': dict(counts), 'hard_negative_documents': len(used_docs),
        'review_flag_counts': dict(flags_count), 'original_gold_preserved': True,
        'multiple_positive_paths_preserved': True, 'full_path_supervision_invented': False,
        'historical_MAIN_excluded_from_independent_evaluation': True,
        'large_new_corpus_prepared': False, 'A1_A2_A3_models_trained': False,
        'sources': sources, 'historical_files_unchanged': len(frozen),
        'files': {p.relative_to(ROOT).as_posix(): sha(p) for p in DEST.iterdir() if p.is_file()}}
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    assert all(sha(ROOT / n) == h for n, h in sources.items())
    save_json(RESULTS / 'summary.json', summary)
    print(json.dumps({k: v for k, v in summary.items() if k not in ['sources', 'files']}, ensure_ascii=False), flush=True)


if __name__ == '__main__': build()
