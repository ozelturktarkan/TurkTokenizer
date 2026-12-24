"""Keep routing denominators and reference matchers identical to the R4 study."""
import collections
from common import compatible, save_json
from s06e_r5bpe import Tokenizer
from evaluate_s06e_r4 import gold_pairs, percentages
import evaluation_common as ev


class Routing:
    def __init__(self):
        self.codec = Tokenizer()
        self.counts = {p: {pool: collections.Counter() for pool in ['MAIN', 'CALIB', 'CHECK', 'RESERVE']}
                       for p in ['selective', 'available']}
        self.rows = {p: [] for p in self.counts}

    def score(self, pool, output, pairs, identifier):
        pairs = list(pairs)
        for policy in self.counts:
            encoded = self.codec.encode_from_analysis(output, policy)
            assert self.codec.decode(encoded['input_ids']) == output['raw']
            c = self.counts[policy][pool]; c['roundtrip_documents'] += 1
            c['input_bytes'] += len(output['raw'].encode('utf-8'))
            c['output_ids'] += len(encoded['input_ids'])
            c['pure_BPE_ids'] += len(self.codec.encode_bytes(output['raw'].encode('utf-8')))
            spans = {(s['start'], s['end']): s for s in encoded['spans'] if s['token_index'] is not None}
            for s in encoded['spans']:
                if s['route'] == 'BPE':
                    c['bpe_bytes'] += len(output['raw'][s['start']:s['end']].encode('utf-8'))
                    c['bpe_ids'] += len(s['input_ids'])
            for g, t in pairs:
                c['gold_words'] += 1
                if t is None:
                    c['unaligned_words'] += 1
                    self.rows[policy].append({'pool': pool, 'document': identifier,
                        'surface': g.get('surface', g.get('form')), 'route': 'UNALIGNED_REFERENCE', 'correct': False})
                    continue
                c['aligned_words'] += 1
                a = t['context_decision']['preferred_analysis']; s = spans[t['start'], t['end']]
                broad = compatible(a, g, False) if pool in ['CALIB', 'CHECK'] else ev.match(a, g)
                strict = compatible(a, g) if pool in ['CALIB', 'CHECK'] else ev.match(a, g)
                c['base_preferred_lemma_pos'] += broad; c['base_preferred_original'] += strict
                if s['route'] == 'MORPH':
                    c['morph_words'] += 1
                    c['morph_correct_lemma_pos'] += broad; c['morph_wrong_lemma_pos'] += not broad
                    c['morph_correct_original'] += strict; c['morph_wrong_original'] += not strict
                else:
                    c['bpe_words'] += 1; c['reason:' + s['reason']] += 1
                    c['fallback_would_have_been_correct'] += broad
                self.rows[policy].append({'pool': pool, 'document': identifier, 'surface': t['raw'],
                    'route': s['route'], 'reason': s['reason'], 'correct_lemma_pos': broad,
                    'correct_original': strict, 'gold_lemma': g['lemma'], 'gold_pos': g['upos'],
                    'preferred': ev.pair(a), 'analysis_id': s['analysis_id']})

    def finish(self, dest):
        for policy, pools in self.counts.items():
            total = sum(pools.values(), collections.Counter())
            assert total['gold_words'] == 10023 and total['aligned_words'] == 9511
            assert total['roundtrip_documents'] == 736
            assert total['morph_words'] + total['bpe_words'] == total['aligned_words']
            pools['TOTAL'] = total
            save_json(dest / (policy + '-routing-rows.json'), self.rows[policy])
        result = {'status': 'COMPLETE', 'counts': self.counts,
            'rates': {p: {pool: percentages(c) for pool, c in pools.items()} for p, pools in self.counts.items()},
            'gold_changed': False, 'confidence_calibrated': False, 'new_unseen_test': False,
            'historical_BPE_model_and_IDs_unchanged': True}
        save_json(dest / 'routing-summary.json', result)
        return result
