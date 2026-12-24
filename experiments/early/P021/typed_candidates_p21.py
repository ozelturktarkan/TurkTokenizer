"""Keep only path interpretations backed by actual typed registry transitions.

Registry rows may advertise several output categories. Choosing their Cartesian
product can invent intermediate states that the executable grammar never took.
Replay each retained record sequence with the real transition/context functions;
use its actual intermediate categories to bind the functional interpretation.
"""
import hashlib
from pathlib import Path

from surface_candidates_p21 import Analyzer as SurfaceAnalyzer
from r5.engine import Node, NOM, feat_tuple
from r5.lexicon import lower
from morphology_p11 import functional_mid

VERSION = 'P11-TYPED-PATH-PROVIDER-1'
DERIV_CLASSES = {'atE','ffE','fiE','fsE','ifE','iiE','isE','kcE','sdE','sfE','siE','syE','ypE','zyE'}


def normal(pos):
    return 'NOUN' if pos == 'NOMINALIZED' else 'CONJ' if pos in {'CCONJ','SCONJ'} else pos


class Analyzer(SurfaceAnalyzer):
    def __init__(self):
        super().__init__()
        self.replay_lexemes = {e.id:e for e in self.lexicon.entries}
        self.replay_lexemes.update({e.id:e for entries in self.bound_seeds.values() for e in entries})

    def manifest(self):
        return {**super().manifest(), 'P11_typed_provider': VERSION,
                'P11_typed_source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'P11_surface_provider_sha256': hashlib.sha256(Path(__file__).with_name('surface_candidates_p21.py').read_bytes()).hexdigest()}

    def realizable_events(self, raw, path):
        a = path['registry_analysis']; entry = self.replay_lexemes.get(a['lexeme_id'])
        if entry is None: return set()
        target = lower(raw).replace("'", '').replace('’', '')
        root_pos = normal(entry.pos)
        inherited = [('POSS_3_SING','-')] if path.get('inherited_events') else []
        states = [(self._initial(entry), root_pos, inherited)]
        for index, (rid, mid) in enumerate(zip(a['record_ids'], a['morpheme_ids'])):
            row = self.rows.get(rid)
            if row is None or mid not in row['morpheme_ids']: return set()
            updated = []
            for n, logical_pos, events in states:
                transitions = self._transition(n, entry, row, mid)
                if not transitions: continue
                stem, rules = self._changed_stem(n, entry, row, mid); surface = stem + row['surface']
                if not self._prefix_ok(n, entry, row, mid, surface, target): continue
                if not self._next_ok(n, row, mid): continue
                if row['generator_policy']=='EXACT_LEXICAL_BASES_ONLY' and (n.surface,surface) not in self.licenses[rid]: continue
                context = self._context(n, entry, row, mid, stem, target)
                if n.paradigm=='IMP' and rid in {f'ksE{i:04d}' for i in range(49,57)}:
                    context['agreement_paradigm']='IMP_POLITE'
                if not self._local_ok(row,context): continue
                step={'record_id':rid,'morpheme_id':mid,'before':n.surface,'realized_stem':stem,
                      'suffix':row['surface'],'after':surface,'rules':list(rules)}
                for pos,phase,f,par,num,poss,cop,deriv in transitions:
                    prefix=[]; out=normal(pos); cls=row['class_tag']
                    if logical_pos in {'ADJ','NUM'} and out=='NOUN' and mid.startswith(('NUMBER_','POSS_','CASE_')):
                        prefix=[('ZERO_NOUN','NOUN')]
                    if mid.startswith('COP_'):
                        logical_out='ADV' if mid=='COP_WHILE' else 'VERB'
                        boundary=logical_out if logical_pos!='VERB' or mid in {'COP_PRESENT','COP_GENERAL','COP_WHILE'} else '-'
                    elif mid.startswith('VOICE_') or cls in {'ybE','bvE'}:
                        logical_out=boundary='VERB'
                    elif mid.startswith(('PART_','CONV_')) or mid in {'INF_MAK','VN_MA','VN_IS'} or cls in DERIV_CLASSES:
                        logical_out=boundary=out
                    else:
                        logical_out='NOUN' if prefix else logical_pos; boundary='-'
                    nn=Node(surface,pos,phase,n.ids+(rid,),n.mids+(mid,),n.contexts+(context,),n.traces+(step,),
                            feat_tuple(f),par,num,poss,cop,deriv)
                    updated.append((nn,logical_out,events+prefix+[(functional_mid(a['morpheme_ids'],index),boundary)]))
            states=updated
        result=set()
        for n,logical_pos,events in states:
            if n.surface!=target or not self._final_ok(n) or logical_pos!=path['final_pos']: continue
            f=dict(n.feats)
            if n.pos in NOM and n.phase!='AGR':
                f.setdefault('Case','Nom'); f.setdefault('Number',n.nominal_number)
            # Voice-chain and propagated polarity may be added by the native
            # analyzer's existing postprocessing. All shared state facts agree.
            if any(k in a['features'] and a['features'][k]!=v for k,v in f.items()): continue
            result.add(tuple(events))
        return result

    def filter_candidates(self, output):
        valid=[]; cache={}
        for path in output['paths']:
            cache_key=(path['registry_analysis']['analysis_id'],path['final_pos'],bool(path.get('lexical_structure')))
            if cache_key not in cache:
                cache[cache_key]=self.realizable_events(output['raw'],path)
            if tuple(tuple(e) for e in path['events']) in cache[cache_key]: valid.append(path)
        return {**output,'paths':valid,'provider_version':VERSION,
                'unrealizable_interpretations_removed':len(output['paths'])-len(valid),
                'native_record_sequences_replayed':True}

    def candidates(self, raw): return self.filter_candidates(super().candidates(raw))
