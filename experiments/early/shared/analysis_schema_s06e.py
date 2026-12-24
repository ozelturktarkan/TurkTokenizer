"""Explicit, lossless adapters for the existing S05 candidate/model schema.

This contract preserves historical labels. It does not infer a derived lemma
or promote an analyzer default into an observed morphological fact.
"""
import copy
import hashlib
import json
import math
from pathlib import Path
import bootstrap
from bootstrap import ROOT
from common import canonical_pos, lower, DERIV_CLASSES

VERSION = 'S06E-analysis-schema-1'


def signature(pos, features):
    case = features.get('Case', 'Nom' if pos in {'NOUN', 'PROPN', 'PRON'} else '-')
    form = features.get('VerbForm', 'Fin' if pos in {'VERB', 'AUX'} else '-')
    return pos, '|'.join([pos, case, form])


def training_signature(token, explicit_copula_mwt=False):
    pos, f = token['upos'], dict(token['feats'])
    if explicit_copula_mwt and pos in {'ADJ', 'ADV'} and f.get('Case') == 'Nom':
        f.pop('Case')
    if pos == 'VERB' and f.get('VerbForm') in {'Part', 'Vnoun', 'Conv'}:
        mapped = canonical_pos(token)
        if len(mapped) != 1:
            raise ValueError('NONUNIQUE_TRAIN_POS_PROJECTION')
        pos = next(iter(mapped))
    return signature(pos, f)


def lemma_pos_key(a):
    return lower(a['lemma']), a['output_pos']


def path_key(a):
    # Distinct record IDs realizing the same functional path are equivalent.
    # Root POS and all exposed features remain part of the interpretation.
    return json.dumps([lower(a['lemma']), a['root_pos'], a['output_pos'],
                       a['morpheme_ids'], sorted(a['features'].items())],
                      ensure_ascii=False, separators=(',', ':'))


def validate_analysis(a, rows):
    mids, ids, trace = a['morpheme_ids'], a['record_ids'], a['realization_trace']
    if not len(mids) == len(ids) == len(trace):
        raise ValueError('SCHEMA_PATH_LENGTH')
    if not isinstance(a['features'], dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in a['features'].items()):
        raise ValueError('SCHEMA_FEATURE_TYPES')
    if not math.isfinite(a['cost']):
        raise ValueError('SCHEMA_NONFINITE_COST')
    previous = None
    for rid, mid, step in zip(ids, mids, trace):
        if rid not in rows or step['record_id'] != rid or step['morpheme_id'] != mid:
            raise ValueError('SCHEMA_RECORD_REFERENCE')
        if previous is not None and step['before'] != previous:
            raise ValueError('SCHEMA_BROKEN_TRACE')
        if step['realized_stem'] + step['suffix'] != step['after']:
            raise ValueError('SCHEMA_REALIZATION')
        previous = step['after']
    if previous is not None and previous != a['surface']:
        raise ValueError('SCHEMA_FINAL_SURFACE')
    return a


def canonical_analysis(a, rows):
    validate_analysis(a, rows)
    derived = (any(rows[r]['class_tag'] in DERIV_CLASSES for r in a['record_ids'])
               or any(mid.startswith('VOICE_') for mid in a['morpheme_ids'])
               or a['root_pos'] != a['output_pos']
               or a['features'].get('VerbForm') in {'Part', 'Vnoun', 'Conv'})
    return {'analysis_id': a['analysis_id'], 'root_lemma': a['lemma'],
            'lexeme_lemma': None if derived else a['lemma'],
            'lexeme_lemma_status': 'UNRESOLVED_DERIVED_LEXEME' if derived else 'LEXICON_BASE',
            'root_pos': a['root_pos'], 'output_pos': a['output_pos'],
            'features': dict(a['features']),
            'feature_origin': 'ANALYZER_OUTPUT_EXPLICIT_VS_DEFAULT_NOT_SEPARATED',
            'morpheme_path': list(a['morpheme_ids']), 'normalized_surface': a['surface'],
            'surface_projection': 'REALIZATION_TRACE_NOT_RAW_CHARACTER_BOUNDARIES',
            'zero_morpheme_ids': [s['morpheme_id'] for s in a['realization_trace'] if not s['suffix']],
            'sequence_tag': signature(a['output_pos'], a['features']),
            'functional_path_key': path_key(a)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_bundle(bundle=None):
    bundle = copy.deepcopy(bundle) if bundle is not None else json.loads(
        (ROOT / 'models/s06e-ua-hizalama/bundle.json').read_text(encoding='utf-8'))
    required = {'schema': 'S06E_SCHEMA_1', 'ranker': 'FROZEN_UA_U_PLUS_A',
                'ngram': 'ORTHOGRAPHIC_MWT_NOMINAL_CASE_R2', 'AB04': 'FROZEN_S05_VOICE_COMPAT',
                'unigram': 'SENTENCEPIECE_E_IDENTITY', 'registry': 'S05_REGISTRY_031'}
    if bundle.get('schema_version') != VERSION or set(bundle.get('resources', {})) != set(required):
        raise ValueError('INCOMPATIBLE_MODEL_SCHEMA')
    for name, adapter in required.items():
        item = bundle['resources'][name]
        path = (ROOT / item['path']).resolve()
        if item.get('adapter') != adapter or not path.is_relative_to(ROOT.resolve()):
            raise ValueError('INCOMPATIBLE_MODEL_ADAPTER:' + name)
        if sha(path) != item['sha256']:
            raise ValueError('MODEL_HASH_MISMATCH:' + name)
    for name, digest in bundle.get('dependencies', {}).items():
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT.resolve()) or sha(path) != digest:
            raise ValueError('DEPENDENCY_HASH_MISMATCH:' + name)
    return bundle
