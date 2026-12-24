"""Typed adjective -CA derivations from the pinned morphotactics, lines 871-876.

New records use the existing nominal derivation engine class isE, but carry
explicit ADJ inputs and separate functional IDs. Old registry rows are intact.
"""
import copy
import hashlib
from pathlib import Path
from grammar_p11 import Analyzer as ParentAnalyzer
from r5.engine import fingerprint
from r5.lexicon import lower

VERSION = 'P21-ADJECTIVE-CA-GRAMMAR-1'
ASIF_BLOCKERS = frozenset({'CONV_CASINA', 'DERIV_MANNER_CA', 'N_AGENT', 'A_AGENT',
                          'V_AGENT', 'V_INHERENT', 'WITH', 'SIMILAR'})


def affected(raw):
    """A sound cache invalidation superset, never a candidate/acceptance rule."""
    text = lower(raw).replace("'", '').replace('’', '')
    return any(s in text for s in ('ca', 'ce', 'ça', 'çe'))


def records(rows):
    result = []
    for family, mid, out in [('manner', 'DERIV_MANNER_CA', 'ADV'), ('asif', 'CONV_CASINA', 'ADJ')]:
        for rid in ('isE0011', 'isE0012', 'isE0013', 'isE0014'):
            row = copy.deepcopy(rows[rid])
            row.update(id='P21:isE:' + family + ':' + row['surface'], morpheme_ids=[mid],
                       input_pos=['ADJ'], output_pos=[out], p21_family=family,
                       label_tr='Sıfattan ' + ('tarz zarfı' if family == 'manner' else 'benzerlik sıfatı'),
                       usage_conditions={mid: 'ADJ input; phonology and typed transition must be satisfied.'},
                       p21_evidence='TurkishMorphotactics.java:871-876')
            result.append(row)
    return result


class Analyzer(ParentAnalyzer):
    def __init__(self):
        super().__init__()
        self.p21_records = records(self.rows)
        for row in self.p21_records:
            assert row['id'] not in self.rows
            self.rows[row['id']] = row
            self.by_class[row['class_tag']].append(row)
            self.enabled.append(row)

    def _transition(self, n, e, r, mid):
        if r.get('p21_family'):
            if n.pos != 'ADJ' or n.phase != 'N':
                return None
            # Upstream ContainsMorpheme(asIf, ly, agt, with, justLike).not().
            # V_INHERENT is the older registry's adjective agentive identity.
            if r['p21_family'] == 'asif' and ASIF_BLOCKERS.intersection(n.mids):
                return None
            if r['p21_family'] == 'asif':
                # The old S05 handler reserves this MID for verbal -CAsInA.
                # This distinct physical record implements adjective -CA.
                return [('ADJ', 'N', {}, '', 'Sing', '', n.cop_count, n.derivations + 1)]
        return super()._transition(n, e, r, mid)

    def manifest(self):
        old = super().manifest()
        sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        evidence = Path(__file__).parent / 'upstream/base/data/TurkishMorphotactics.java'
        return {**old, 'P21_grammar': VERSION, 'P21_source_sha256': sha,
                'P21_record_sha256': fingerprint(self.p21_records), 'P21_records': len(self.p21_records),
                'P21_evidence_sha256': hashlib.sha256(evidence.read_bytes()).hexdigest(),
                'grammar_sha256': fingerprint([old['grammar_sha256'], sha, self.p21_records])}
