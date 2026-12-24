"""Audit saved scores only: no model imports, inference, training or relabeling."""
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PREV = HERE.parent / 'baseline-12-counterreview-20261127'
BROAD = HERE.parent / 'selector-errors-20261127'
RUN = ROOT / 'experiments/p165_weight_edit/runs/20261127T183205843593Z'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def uid(row):
    return row['id'], row['unit']


def select(path, wanted):
    result = {}
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        for line in stream:
            row = json.loads(line)
            key = uid(row)
            if key in wanted:
                assert key not in result
                result[key] = row
    assert set(result) == wanted
    return result


def extract(row, neural):
    decision = row['decision']
    result = {name: decision[name] for name in ('score', 'margin', 'candidate_paths')}
    result.update(selected_key=decision['path']['key'], reachable=row['reachable'],
                  evidence=decision['context_evidence'],
                  score_semantics='PURE_NEURAL_TOTAL_WITH_SYNTHETIC_CONTEXT_RESIDUAL' if neural else 'P21_LOCAL_PLUS_CONTEXT',
                  margin_semantics='WINNER_MINUS_RUNNER_UP_NOT_NECESSARILY_ADJ')
    # The stored candidate count is AFTER canonical-key deduplication.
    # Source is used only to identify the second candidate in this audit;
    # no proposed runtime rule is allowed to consume reference labels.
    if decision['candidate_paths'] == 2 and row['reachable'] and decision['path']['key'] != row['gold_key']:
        result['second_key_reconstructed_from_reachable_reference'] = row['gold_key']
        result['second_score_reconstructed'] = decision['score'] - decision['margin']
        result['margin_semantics'] = 'EXACT_WINNER_MINUS_REACHABLE_REFERENCE_TWO_CANDIDATES'
    return result


def main():
    protected = {str(p.relative_to(ROOT)): sha(p)
                 for folder in (PREV, BROAD) for p in folder.iterdir() if p.is_file()}
    targets = read(PREV / 'active-focus.json')
    guards = read(BROAD / 'micro-regression-guards.json')
    noun_controls = [r for r in read(BROAD / 'cases.json')
                     if r['group'] == 'bare_noun_to_adj'
                     and r['review_status'] == 'CLEAR_SELECTOR_ERROR_AGENT'
                     and r['P21_matches_source']]
    assert len(targets) == 4 and len(guards) == 59 and len(noun_controls) == 45
    extra = {('3.7.7', 44), ('3.137.19', 2), ('3.121.14', 0), ('3.297.35', 10)}
    wanted = {uid(r) for r in targets + guards + noun_controls} | extra
    paths = {'P21': ROOT / 'results_architecture_p21/dev-aligned-units.jsonl.gz',
             'epoch4': RUN / 'best_epoch4/dev-proposals.jsonl.gz',
             'edited_epoch4': RUN / 'edited_epoch4/dev-proposals.jsonl.gz'}
    records = {name: select(path, wanted) for name, path in paths.items()}
    output = []
    for target in targets:
        key = uid(target)
        row = records['P21'][key]
        root, pos, chain, final = json.loads(row['gold_key'])
        assert pos == final == 'ADJ' and chain == []
        selected = [root, 'NOUN', [], 'NOUN']
        for arm in records.values():
            assert json.loads(arm[key]['decision']['path']['key']) == selected
            assert arm[key]['gold_key'] == row['gold_key'] and arm[key]['reachable']
        assert records['epoch4'][key]['p162_in_scope']
        scores = {name: extract(arm[key], name != 'P21') for name, arm in records.items()}
        base = scores['P21']
        features = base['evidence']['features']
        exact_pair = base['candidate_paths'] == 2
        if exact_pair:
            assert features['ev_local_margin'] < 0 < features['ev_context_margin']
            assert abs(features['ev_local_margin'] + features['ev_context_margin'] - base['margin']) < 1e-5
        output.append({'id': key[0], 'unit': key[1], 'raw': row['raw'], 'text': row['text'],
                       'source_key_unchanged': row['gold_key'], 'scores': scores,
                       'cause_supported_by_saved_scores': 'P21_CONTEXT_OVERRIDES_ADJECTIVE_LOCAL_ADVANTAGE' if exact_pair else 'PAIR_COMPONENTS_NOT_LOGGED_CAUSE_UNRESOLVED',
                       'narrow_rule_arithmetic_only': 'WOULD_CHOOSE_ADJ_USING_PAIR_LOCAL_SCORES' if exact_pair else 'LEAVE_P21_UNCHANGED_MORE_THAN_TWO_CANDIDATES',
                       'authority': 'ASSISTANT_REVIEW_NOT_INDEPENDENT_HUMAN_GOLD',
                       'eligible_for_training': False})
    guard_log = []
    for guard in guards:
        row = records['P21'][uid(guard)]
        assert row['correct'] and row['reachable']
        assert row['decision']['path']['key'] == guard['P21_key'] == guard['source_key_unchanged']
        assert json.loads(row['decision']['path']['key'])[3] == 'ADJ'
        guard_log.append({'id': guard['id'], 'unit': guard['unit'],
                          'P21_key': guard['P21_key'], 'hypothesis_excluded_by': 'P21_ALREADY_ADJ'})
    noun_log = []
    for control in noun_controls:
        row = records['P21'][uid(control)]
        assert row['correct'] and row['decision']['path']['key'] == control['P21_key']
        assert json.loads(row['decision']['path']['key'])[3] == 'NOUN'
        local = row['decision']['context_evidence']['features']['ev_local_margin']
        assert local >= 0
        noun_log.append({'id': control['id'], 'unit': control['unit'], 'raw': row['raw'],
                         'text': row['text'], 'P21_key': control['P21_key'], 'local_margin': local,
                         'hypothesis_excluded_by': 'P21_NOUN_ALSO_LOCAL_WINNER_OR_TIED',
                         'authority': 'EXISTING_ASSISTANT_REVIEW_NOT_HUMAN_GOLD'})
    lock_path = ROOT / 'releases/p21-stable/lock.json'
    lock = read(lock_path)
    for name, expected in lock['files_sha256'].items():
        assert sha(ROOT / name) == expected, name
    old_receipt = read(RUN / 'receipt.json')
    for name, expected in old_receipt['outputs_sha256'].items():
        assert sha(RUN / name) == expected, name
    assert all(sha(ROOT / name) == expected for name, expected in protected.items())
    source_paths = list(paths.values()) + [lock_path, ROOT / 'path_ranker_p21.py',
        ROOT / 'context_evidence_p18.py', ROOT / 'context_evidence_p19.py', ROOT / 'context_evidence_p20.py',
        ROOT / 'context_evidence_p21.py', ROOT / 'a23/runtime.py', ROOT / 'a23/model_p162.py']
    summary = {'kind': 'P165_EXISTING_SCORE_AUDIT_NOT_NEW_EXPERIMENT',
               'targets': 4, 'exact_pair_score_explanations': 2, 'missing_pair_components': 2,
               'guards': {'unchanged': 59, 'hypothesis_excluded': len(guard_log),
                          'sha256': sha(BROAD / 'micro-regression-guards.json'),
                          'runtime_regression_run': False},
               'additional_reviewed_noun_controls': len(noun_log),
               'additional_controls_excluded_by_local_scores': len(noun_log),
               'proposed_rule': {
                   'status': 'HYPOTHESIS_ONLY_NOT_IMPLEMENTED_OR_VALIDATED_FOR_PROMOTION',
                   'base': 'FROZEN_P21_SCORES_AND_CANONICAL_CANDIDATES',
                   'when': ['Exactly two unique candidates: [root,ADJ,[],ADJ] and [same root,NOUN,[],NOUN]',
                            'P21 total winner is NOUN', 'P21 local score strictly favors ADJ'],
                   'then': 'In a separate A3 only, use local scores for this pair; otherwise retain P21 scores',
                   'no_runtime_inputs': ['reference labels', 'record IDs', 'root allowlist', 'micro residual context'],
                   'scope_limit': 'Two-candidate restriction is conservative pilot scope, not a linguistic law',
                   'new_model_specific_A2_required_before_use': True},
               'protected_previous_reviews_sha256': protected,
               'sources_sha256': {str(p.relative_to(ROOT)): sha(p) for p in source_paths},
               'P21_locked_files_verified': len(lock['files_sha256']),
               'P165_output_hashes_verified': len(old_receipt['outputs_sha256']),
               'forward_passes': 0, 'training_steps': 0, 'weights_changed': False,
               'labels_changed': False, 'runtime_changed': False,
               'limits': ['Repeated DEV is development data; this is no independent accuracy claim.',
                          'Four rows cover three roots and three documents; two radikal rows share one document.',
                          'The 45 noun controls were selected by an earlier error review, not random coverage.',
                          'Pair-local fallback can fail where context correctly overrides a lexical prior.',
                          'No complete candidate-score vectors were stored for the two multi-candidate targets.',
                          'Neural context evidence is a residual, not a causal attribution.',
                          'Root/POS grouping affects A2 evidence after selection; it does not cause the A3 winner.']}
    save('cases.json', output)
    save('guard-verification.json', guard_log)
    save('noun-controls.json', noun_log)
    save('controls.json', [{'id': k[0], 'unit': k[1], 'text': records['P21'][k]['text'],
                            'scores': {n: extract(a[k], n != 'P21') for n, a in records.items()}}
                           for k in sorted(extra | {('3.99.20', 6)})])
    save('summary.json', summary)
    names = ['cases.json', 'guard-verification.json', 'noun-controls.json', 'controls.json', 'summary.json', 'README.md']
    save('receipt.json', {'script_sha256': sha(Path(__file__)),
                          'outputs_sha256': {name: sha(HERE / name) for name in names}})
    print(json.dumps({'explained_pairs': 2, 'unresolved_pair_components': 2,
                      'guards_unchanged': 59, 'noun_controls_excluded': len(noun_log),
                      'P21_locked_files_verified': len(lock['files_sha256']),
                      'forward_passes': 0, 'runtime_changed': False}))


if __name__ == '__main__':
    main()
