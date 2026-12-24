"""Narrow structural admission, without confidence scores or reference labels.

Supported finite verb paths are checked for internal consistency. A successful
check is not semantic proof: unseen words and contexts can still be wrong.
Unsupported paths are abstentions, never asserted to be linguistic errors.
"""
import json
from r5.lexicon import lower
from morphology_s06e_r4 import project

VERSION = 'P6.1-STRICT-FINITE-PATH-1'
TAM = {
    'TAM_PAST': {'Mood': 'Ind', 'Tense': 'Past'},
    'TAM_EVID': {'Mood': 'Ind', 'Tense': 'Past', 'Evident': 'Nfh'},
    'TAM_PROG1': {'Mood': 'Ind', 'Tense': 'Pres', 'Aspect': 'Prog'},
    'TAM_PROG2': {'Mood': 'Ind', 'Tense': 'Pres', 'Aspect': 'Prog'},
    'TAM_AOR': {'Mood': 'Ind', 'Tense': 'Pres', 'Aspect': 'Hab'},
    'TAM_FUT': {'Mood': 'Ind', 'Tense': 'Fut'},
    'TAM_COND': {'Mood': 'Cnd', 'Tense': 'Pres'},
    'TAM_OPT': {'Mood': 'Opt', 'Tense': 'Pres'},
    'TAM_NEC': {'Mood': 'Nec', 'Tense': 'Pres'},
}
COPULAS = {'COP_PAST', 'COP_EVID', 'COP_COND', 'COP_GENERAL'}
AGREEMENT = {'AGR_' + p + '_' + n: {'Person': p, 'Number': n.title()}
             for p in ('1', '2', '3') for n in ('SING', 'PLUR')}


def path_signature(a):
    fields = ('lexeme_id', 'lemma', 'root_pos', 'output_pos', 'features',
              'record_ids', 'morpheme_ids', 'surface', 'realization_trace')
    return json.dumps({k: a[k] for k in fields}, sort_keys=True, ensure_ascii=False, allow_nan=False)


def assess(output, index):
    result = {'accepted': False, 'policy': VERSION, 'reason': 'STRUCTURAL_EVIDENCE_MISSING',
              'structural_checks_passed': False, 'full_path_correctness_established': False}
    try:
        token = output['tokens'][index]
        a = token['context_decision']['preferred_analysis']
        if (not a or a['root_pos'] != 'VERB' or a['output_pos'] != 'VERB'
                or a['features'].get('VerbForm') != 'Fin'):
            result['reason'] = 'STRICT_DOMAIN_NOT_VERIFIED'
            return result
        candidates = token['analysis']['analyses']
        if not token['analysis']['search_complete'] or not candidates:
            return result
        signature = path_signature(a)
        if any(path_signature(other) != signature for other in candidates):
            result['reason'] = 'STRICT_ALTERNATIVE_PATHS'
            return result
        view = token['lexical_decision']['preferred_view']
        if (not view or lower(view['lemma']) != lower(a['lemma']) or view['output_pos'] != 'VERB'
                or view['features'] != a['features']):
            result['reason'] = 'STRICT_VIEW_DISAGREEMENT'
            return result
        mids, records, trace = a['morpheme_ids'], a['record_ids'], a['realization_trace']
        if not mids or not len(mids) == len(records) == len(trace):
            return result
        cursor = 0
        negative = mids[0] == 'POLARITY_NEG'
        if negative:
            cursor += 1
        if cursor >= len(mids) or mids[cursor] not in TAM:
            result['reason'] = 'STRICT_UNSUPPORTED_CHAIN'
            return result
        tam_index = cursor
        expected = {'VerbForm': 'Fin', 'Polarity': 'Neg' if negative else 'Pos', **TAM[mids[cursor]]}
        cursor += 1
        if cursor < len(mids) and mids[cursor] in COPULAS:
            cop = mids[cursor]
            expected['Mood'] = 'Cnd' if cop == 'COP_COND' else 'Ind'
            if cop in {'COP_PAST', 'COP_EVID'}:
                expected['Tense'] = 'Past'
            if cop == 'COP_EVID':
                expected['Evident'] = 'Nfh'
            cursor += 1
        if cursor != len(mids) - 1 or mids[cursor] not in AGREEMENT:
            result['reason'] = 'STRICT_UNSUPPORTED_CHAIN'
            return result
        expected.update(AGREEMENT[mids[cursor]])
        if a['features'] != expected:
            result['reason'] = 'STRICT_FEATURE_PATH_CONTRADICTION'
            return result
        if not trace[tam_index]['suffix']:
            result['reason'] = 'STRICT_NO_VISIBLE_TAM'
            return result
        previous = lower(a['lemma'])
        for rid, mid, step in zip(records, mids, trace, strict=True):
            if (step['record_id'] != rid or step['morpheme_id'] != mid
                    or lower(step['before']) != previous
                    or lower(step['after']) != lower(step['realized_stem'] + step['suffix'])):
                result['reason'] = 'STRICT_TRACE_CONTRADICTION'
                return result
            previous = lower(step['after'])
        if previous != lower(token['raw']) or project(a, token['raw']) is None:
            result['reason'] = 'STRICT_SURFACE_CONTRADICTION'
            return result
        result.update(accepted=True, reason='STRICT_FINITE_PATH_ACCEPTED', structural_checks_passed=True)
        return result
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return result
