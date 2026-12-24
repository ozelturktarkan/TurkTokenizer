"""Canonical functional paths for corpus supervision and registry analyses.

Lexical root, ordered derivation/inflection events, and final morphological POS
are one hypothesis. UD lexical views are not part of its identity. Record IDs
and raw allomorph spans remain in the separate, lossless surface projection.
Unsupported source tags are never silently discarded to manufacture a match.
"""
import json
import re
from functools import lru_cache

import bootstrap
from r5.lexicon import lower
from projection_p11 import project
from analysis_schema_s06e import validate_analysis

VERSION = 'P11-FUNCTIONAL-PATH-1'
POS = {'Noun': 'NOUN', 'Verb': 'VERB', 'Adj': 'ADJ', 'Adverb': 'ADV',
       'Pron': 'PRON', 'Num': 'NUM', 'Postp': 'ADP', 'Conj': 'CONJ',
       'Det': 'DET', 'Interj': 'INTJ', 'Punct': 'PUNCT', 'Ques': 'PART',
       'Dup': 'DUP'}
TAG_MID = {
    'Acc': 'CASE_ACC', 'Dat': 'CASE_DAT', 'Gen': 'CASE_GEN', 'Loc': 'CASE_LOC',
    'Abl': 'CASE_ABL', 'Ins': 'CASE_INS', 'Equ': 'CASE_EQU',
    'Neg': 'POLARITY_NEG', 'Past': 'TAM_PAST', 'Narr': 'TAM_EVID', 'Fut': 'TAM_FUT',
    'Prog1': 'TAM_PROG1', 'Prog2': 'TAM_PROG2', 'Aor': 'TAM_AOR', 'Imp': 'TAM_IMP',
    'Opt': 'TAM_OPT', 'Neces': 'TAM_NEC', 'Desr': 'TAM_COND',
    'Pass': 'VOICE_PASS', 'Caus': 'VOICE_CAUS', 'Recip': 'VOICE_RECIP', 'Reflex': 'VOICE_REFL',
    'Able': 'ABILITY', 'PresPart': 'PART_AN', 'PastPart': 'PART_DIK',
    'FutPart': 'PART_FUT', 'AorPart': 'PART_AOR', 'NarrPart': 'PART_MIS',
    'FeelLike': 'PART_ASI', 'Inf1': 'INF_MAK', 'Inf2': 'VN_MA', 'Inf3': 'VN_IS',
    'ByDoingSo': 'CONV_ARAK', 'AfterDoingSo': 'CONV_IP', 'When': 'CONV_INCA',
    'AsLongAs': 'CONV_DIKCA', 'SinceDoingSo': 'CONV_ALI',
    'WithoutHavingDoneSo': 'CONV_MADAN', 'WithoutBeingAbleToHaveDoneSo': 'UNSUPPORTED_WITHOUT_ABILITY',
    'With': 'WITH', 'Without': 'WITHOUT', 'Related': 'RELATED', 'Agt': 'N_AGENT',
    'Dim': 'DIM_CIK', 'Rel': 'REL_KI_ADJ', 'Acquire': 'ACQUIRE', 'Become': 'BECOME',
    'Ly': 'DERIV_MANNER_CA', 'JustLike': 'SIMILAR', 'Hastily': 'V_HASTE',
    'Stay': 'V_STAY', 'EverSince': 'V_EVER', 'AsIf': 'CONV_CASINA',
    'Dist': 'NUM_DIST', 'Distrib': 'NUM_DIST', 'Ord': 'NUM_ORD', 'FitFor': 'FOR',
}
META = {'Prop', 'Card', 'Real', 'Time', 'Ratio', 'Pers', 'Demons', 'Quant', 'Ques',
        'PCNom', 'PCAbl', 'PCGen', 'PCDat', 'PCIns', 'PCAcc'}
DERIV_MIDS = set(TAG_MID[t] for t in (
    'Pass', 'Caus', 'Recip', 'Reflex', 'Able', 'PresPart', 'PastPart', 'FutPart',
    'AorPart', 'NarrPart', 'FeelLike', 'Inf1', 'Inf2', 'Inf3', 'ByDoingSo',
    'AfterDoingSo', 'When', 'AsLongAs', 'SinceDoingSo', 'WithoutHavingDoneSo',
    'With', 'Without', 'Related', 'Agt', 'Dim', 'Rel', 'Acquire', 'Become', 'Ly',
    'JustLike', 'Hastily', 'Stay', 'EverSince', 'AsIf', 'Dist', 'Ord', 'FitFor'))


def make_path(root, root_pos, events, final_pos, **metadata):
    core = [lower(root), root_pos, [list(e) for e in events], final_pos]
    return {'root': core[0], 'root_pos': root_pos, 'events': core[2], 'final_pos': final_pos,
            'key': json.dumps(core, ensure_ascii=False, separators=(',', ':')), **metadata}


@lru_cache(maxsize=150000)
def source_path(text):
    """Interpret source functional tags; preserve raw groups and subtypes too.

    Nom, Pnon, nominal A3sg and positive polarity are defaults, not emitted
    suffixes. Their source presence is retained in source_groups. Unknown tags
    become unsupported events, so they cannot match a native path accidentally.
    """
    if not text or text == '?':
        return None
    chunks = text.split('^DB+')
    first = chunks[0].split('+')
    # A literal plus has the analysis ++Punct.
    if text == '++Punct':
        return make_path('+', 'PUNCT', [], 'PUNCT', source=text, source_groups=[['Punct']], subtypes=[])
    if len(first) < 2 or first[1] not in POS:
        return make_path(text, 'UNSUPPORTED', [('UNSUPPORTED_SOURCE', '-')], 'UNSUPPORTED', source=text)
    root = first[0]; groups = [first[1:]] + [c.split('+') for c in chunks[1:]]
    root_pos = POS[first[1]]
    if root_pos == 'NOUN' and 'Prop' in groups[0]:
        root_pos = 'PROPN'
    if root_pos == 'PART' and lower(root) in {'mı', 'mi', 'mu', 'mü'}:
        root = 'mi'  # Question allomorphs share the lemma; raw source is retained.
    events = []; previous = root_pos; subtypes = []
    for gi, group in enumerate(groups):
        out = POS.get(group[0], 'UNSUPPORTED')
        if out == 'NOUN' and gi == 0 and root_pos == 'PROPN': out = 'PROPN'
        tags = group[1:]
        if gi and tags[:1] == ['Zero']:
            if out == 'VERB':
                # Zero establishes a nominal predicate. Its tense is one event.
                pass
            else:
                events.append(('ZERO_' + out, out))
        nominal_cop = gi > 0 and out == 'VERB' and tags[:1] == ['Zero']
        question = out == 'PART' and gi == 0
        negative_copula = gi == 0 and root_pos == 'VERB' and lower(root) == 'değil'
        for ti, tag in enumerate(tags):
            if tag == 'Reflex' and out == 'PRON':
                subtypes.append((gi, tag)); continue
            if negative_copula and tag == 'Neg':
                subtypes.append((gi, 'LEXICAL_NEGATIVE')); continue
            if tag == 'Since' and out == 'ADV':
                events.append(('TIME_SINCE', 'ADV')); continue
            if tag == 'NotState' and previous == 'VERB' and out == 'NOUN':
                events.extend([('POLARITY_NEG','-'), ('PART_AOR','ADJ'), ('A_NESS','NOUN')]); continue
            if tag in META:
                subtypes.append((gi, tag)); continue
            if tag in {'Nom', 'Pnon', 'Pos', 'Zero'}: continue
            if tag.startswith('P') and re.fullmatch(r'P[123](sg|pl)', tag):
                events.append(('POSS_' + tag[1] + ('_SING' if tag.endswith('sg') else '_PLUR'), '-')); continue
            if re.fullmatch(r'A[123](sg|pl)', tag):
                if out in {'VERB', 'PART'}:
                    events.append(('AGR_' + tag[1] + ('_SING' if tag.endswith('sg') else '_PLUR'), '-'))
                elif tag == 'A3pl': events.append(('NUMBER_PL', '-'))
                elif tag != 'A3sg': subtypes.append((gi, tag))
                continue
            if tag in {'Pres', 'Past', 'Narr', 'Cond'} and (nominal_cop or question or negative_copula):
                if tag == 'Pres' and 'Cop' in tags:
                    # Oflazer writes Pres+A3sg+Cop for a single visible -DIr
                    # predicate. Preserve source order separately; the registry
                    # realizes COP_GENERAL before the agreement endpoint.
                    events.append(('COP_GENERAL', 'VERB')); continue
                boundary = '-' if negative_copula and tag != 'Pres' else 'VERB'
                events.append(({'Pres': 'COP_PRESENT', 'Past': 'COP_PAST', 'Narr': 'COP_EVID', 'Cond': 'COP_COND'}[tag], boundary)); continue
            if tag == 'Cop':
                if not any(e[0] == 'COP_GENERAL' for e in events): events.append(('COP_GENERAL', 'VERB'))
                continue
            if tag == 'Cond':
                events.append(('COP_COND' if any(e[0].startswith('TAM_') for e in events) else 'TAM_COND', '-')); continue
            if tag == 'While':
                events.append(('COP_WHILE' if previous not in {'VERB', 'ADV'} else 'CONV_KEN', 'ADV')); continue
            if tag == 'Ness':
                events.append(('A_NESS' if previous == 'ADJ' else 'N_NESS_PLACE', out)); continue
            if tag in {'Past', 'Narr'} and any(e[0].startswith('TAM_') for e in events):
                events.append(('COP_PAST' if tag == 'Past' else 'COP_EVID', '-')); continue
            mid = TAG_MID.get(tag, 'UNSUPPORTED:' + tag)
            if tag == 'Agt' and previous == 'ADJ': mid = 'A_AGENT'
            if tag == 'Agt' and previous == 'VERB': mid = 'V_AGENT'
            if tag == 'Acquire' and previous == 'ADJ': mid = 'A_ACQUIRE'
            if tag == 'Become' and previous == 'ADJ': mid = 'A_BECOME'
            if tag == 'Rel' and out == 'PRON': mid = 'REL_KI_PRON'
            events.append((mid, out if gi and (ti == 0 or mid in DERIV_MIDS) else '-'))
        previous = out
    if root_pos == 'PART' and any(e[0].startswith('COP_') for e in events): previous = 'VERB'
    return make_path(root, root_pos, events, previous, source=text,
                     source_groups=groups, subtypes=subtypes)


def functional_mid(mids, index):
    # -(y)A+mA and -(y)Abil+mA share Able+Neg in this source's functional
    # target. Their physical suffix records, spelling and IDs remain distinct.
    if mids[index]=='ABILITY_NEG_BASE' and list(mids[index+1:index+2])==['POLARITY_NEG']:
        return 'ABILITY'
    return mids[index]


def native_paths(a, rows, raw=None):
    """Conservative registry bridge. Multiple derivation readings stay distinct.

    Only labels for implemented transitions are bridged. Neither a source gold
    label nor the chosen UD view is used. The analysis and its codec IDs remain
    untouched. Unrepresented subtypes are explicitly outside bridge accuracy.
    """
    validate_analysis(a, rows)
    raw = a['surface'] if raw is None else raw
    parts = project(a, raw)
    if parts is None:
        return []
    normal = lambda p: 'CONJ' if p in {'CCONJ', 'SCONJ'} else 'NOUN' if p == 'NOMINALIZED' else p
    root_pos = normal(a['root_pos']); final = normal(a['output_pos'])
    states = [(root_pos, [])]
    mids = a['morpheme_ids']
    for index, (rid, mid) in enumerate(zip(a['record_ids'], mids)):
        mid = functional_mid(mids, index)
        row = rows[rid]; cls = row['class_tag']; updated = []
        for pos, events in states:
            prefix = []
            participle_possessive = (pos == 'ADJ' and final == 'ADJ' and
                                    mid.startswith('POSS_') and any(m.startswith('PART_') for m in mids[:index]))
            if pos in {'ADJ', 'NUM'} and mid.startswith(('NUMBER_', 'POSS_', 'CASE_')) and not participle_possessive:
                prefix = [('ZERO_NOUN', 'NOUN')]; pos = 'NOUN'
            if mid.startswith('COP_'):
                target = 'ADV' if mid == 'COP_WHILE' else 'VERB'
                boundary = target if pos != 'VERB' or mid in {'COP_PRESENT', 'COP_GENERAL', 'COP_WHILE'} else '-'
                updated.append((target, events + prefix + [(mid, boundary)])); continue
            if mid.startswith('VOICE_') or cls in {'ybE', 'bvE'}:
                updated.append(('VERB', events + prefix + [(mid, 'VERB')])); continue
            if mid.startswith('PART_'):
                targets = ['ADJ', 'NOUN']
            elif mid.startswith('CONV_'):
                targets = ['ADV']
            elif mid in {'INF_MAK', 'VN_MA', 'VN_IS'}:
                targets = ['NOUN']
            elif cls in {'atE', 'ffE', 'fiE', 'fsE', 'ifE', 'iiE', 'isE', 'kcE',
                          'sdE', 'sfE', 'siE', 'syE', 'ypE', 'zyE'}:
                targets = sorted(set(normal(p) for p in row['output_pos']
                                     if p in {'NOUN', 'NOMINALIZED', 'ADJ', 'ADV', 'VERB', 'PRON', 'NUM', 'PROPN'}))
                if cls == 'kcE': targets = [pos]
            else:
                updated.append((pos, events + prefix + [(mid, '-')])); continue
            for target in targets:
                updated.append((target, events + prefix + [(mid, target)]))
        states = updated
    # The legacy engine keeps root POS on nominal predicates. Correct that only
    # in this path representation, using an explicit copular transition.
    if any(m.startswith('COP_') and m != 'COP_WHILE' for m in mids): final = 'VERB'
    result = {}
    for pos, events in states:
        if pos != final: continue
        p = make_path(a['lemma'], root_pos, events, final,
                      analysis_id=a['analysis_id'], parts=parts,
                      subtype_scope='NOT_IN_NATIVE_BRIDGE_KEY',
                      boundary_scope='TRACE_SURFACES_VALIDATED_NOT_CORPUS_BOUNDARY_GOLD')
        result[p['key']] = p
    return list(result.values())


def source_exact_key(text):
    """Full source tag identity, including every subtype and ^DB boundary."""
    p = source_path(text)
    if p is None: return None
    # Only root case is normalized; no POS/feature defaults are erased here.
    return json.dumps([p['root'], p.get('source_groups', [text])], ensure_ascii=False, separators=(',', ':'))
