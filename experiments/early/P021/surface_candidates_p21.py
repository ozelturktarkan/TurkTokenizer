"""Registry-backed path provider with explicit compounds and apostrophe layout.

Compound structure comes from pinned lexical metadata, never substring guesses.
The lexicalized compound remains one root ID; its internal components and
inherited possessive feature are annotations on that lexical unit. Productive
suffixes still require executable registry traces and vocabulary membership.
"""
import copy
import re
from dataclasses import replace

import bootstrap
from grammar_p21 import Analyzer as PhonologyAnalyzer
from projection_paths_p21 import make_path, native_paths
from r5.engine import feat_tuple, fingerprint
from r5.lexicon import lower, harmonic_i, VOWELS

VERSION = 'P11-REGISTRY-PATH-PROVIDER-1'


def quote_slot(parts, at):
    """Only root/plural/possessive boundaries can precede a title quote."""
    cursor = 0
    for index, part in enumerate(parts):
        if part['kind'] == 'AFFIX' and not part['morpheme_id'].startswith(('NUMBER_', 'POSS_')):
            return None
        cursor += len(part['surface'])
        if cursor > at:
            return None
        if cursor == at:
            return index + 1
    return None


class Analyzer(PhonologyAnalyzer):
    def __init__(self):
        super().__init__()
        source = (bootstrap.UPSTREAM / 'base/data/lexicon-combined.dict').read_text(encoding='utf-8').splitlines()
        self.compounds = {}
        self.compound_stems = {}
        for entry in self.lexicon.entries:
            if 'CompoundP3sg' not in entry.attrs or entry.pos != 'NOUN': continue
            line = source[entry.source_line - 1]
            match = re.search(r'Roots:([^;\]]+)', line)
            components = match.group(1).strip().split('-') if match else []
            if len(components) < 2 or not all(c.isalpha() for c in components): continue
            self.compounds[entry.id] = {
                'lexeme_id': entry.id, 'lemma': entry.lemma, 'components': components,
                'kind': 'LEXICALIZED_COMPOUND_P3SG', 'source_line': entry.source_line,
                'source_lexicon_sha256': self.lexicon.native_sha256,
                'internal_possessive_realization': 'INCLUDED_IN_LEXICAL_ROOT_SURFACE',
                'components_are_separate_emitted_root_ids': False,
            }
        # Explicit internal Roots metadata supplies the bound stem; it cannot
        # occur alone and must pass through a possessive ending (after plural,
        # or directly). The lexical lemma remains the complete compound.
        additions=[]
        for entry in list(self.lexicon.entries):
            compound=self.compounds.get(entry.id)
            if not compound: continue
            base=lower(''.join(compound['components']))
            voiced=base[:-1]+{'p':'b','ç':'c','t':'d','k':'ğ'}.get(base[-1],base[-1])
            attrs=(entry.attrs-{'CompoundP3sg','Voicing'})|{'P9CompoundStem'}
            if entry.stem==base+('s' if base[-1] in VOWELS else '')+harmonic_i(base): pass
            elif entry.stem==voiced+harmonic_i(base): attrs=attrs|{'Voicing'}
            else: continue
            bound=replace(entry,id='P9COMPOUND:'+entry.id,stem=base,pronunciation=base,attrs=attrs)
            additions.append(bound)
            self.compound_stems[bound.id]={**compound,'stem_kind':'BOUND_COMPOUND_REQUIRES_POSSESSIVE',
                                          'bound_stem':base,'inherited_possessive':False}
        for entry in additions:
            self.lexicon.entries.append(entry);self.lexicon.by_stem[entry.stem].append(entry)
            for seed in self.lexicon.seed_variants(entry):self.lexicon.seed_index[seed].append(entry)
        self.lexicon.sha256=fingerprint([self.lexicon.sha256,self.compound_stems])
        for alias_id, info in self.name_readings.items():
            compound = self.compounds.get(info['source_lexeme_id'])
            if compound:
                self.compounds[alias_id] = {**compound, 'lexeme_id': alias_id,
                    'common_compound_lexeme_id': info['source_lexeme_id']}

    def _initial(self, entry):
        node = super()._initial(entry)
        if 'P9CompoundStem' in entry.attrs:
            return replace(node,phase='COMPOUND_BASE')
        if entry.id in self.compounds:
            # -n- after an inherited third-person compound ending is licensed
            # by the same context predicate as productive third-person suffixes.
            return replace(node, phase='POSS', possessive='POSS_3_SING',
                           feats=feat_tuple({'Person[psor]': '3', 'Number[psor]': 'Sing'}))
        return node

    def _classes(self,n,e):
        if n.phase=='COMPOUND_BASE':return ['clE','ylE']
        if n.phase=='COMPOUND_NUM':return ['ylE']
        return super()._classes(n,e)

    def _transition(self,n,e,r,mid):
        if n.phase in {'COMPOUND_BASE','COMPOUND_NUM'}:
            local=replace(n,phase='N' if n.phase=='COMPOUND_BASE' else 'NUM')
            out=super()._transition(local,e,r,mid)
            if out and mid=='NUMBER_PL':
                out=[(p,'COMPOUND_NUM',f,par,num,poss,cop,deriv) for p,phase,f,par,num,poss,cop,deriv in out]
            return out
        return super()._transition(n,e,r,mid)

    def _final_ok(self,n):
        if n.phase in {'COMPOUND_BASE','COMPOUND_NUM'}:return False
        return super()._final_ok(n)

    def candidates(self, raw):
        output = self.analyze(raw)
        hypotheses = []
        quotes = [(i, c) for i, c in enumerate(raw) if c in "'’"]
        for a in output['analyses']:
            layout = None; projected_raw = raw
            if quotes:
                if len(quotes) != 1 or a['root_pos'] != 'PROPN': continue
                at, char = quotes[0]
                projected_raw = raw[:at] + raw[at + 1:]
                layout = at, char
            for p in native_paths(a, self.rows, projected_raw):
                p = copy.deepcopy(p)
                if layout:
                    at, char = layout
                    slot = quote_slot(p['parts'], at)
                    if slot is None or slot == len(p['parts']): continue
                    reading = self.name_readings.get(a['lexeme_id'], {})
                    if reading.get('kind') == 'INFLECTED_TITLE' and not any(
                            piece['kind']=='AFFIX' and piece['surface']
                            for piece in p['parts'][:slot]): continue
                    p['parts'].insert(slot, {'kind': 'LAYOUT', 'surface': char})
                compound = self.compounds.get(a['lexeme_id'])
                if compound:
                    # This is lexical information on the root token, not an
                    # invented empty affix ID or a second surface suffix.
                    events = [('POSS_3_SING', '-')] + [tuple(e) for e in p['events']]
                    core = make_path(p['root'], p['root_pos'], events, p['final_pos'])
                    p.update(core, lexical_structure=compound,
                             inherited_events=[{'event': 'POSS_3_SING', 'realized_in': 'ROOT_ID'}])
                if a['lexeme_id'] in self.compound_stems:
                    p['lexical_structure']=self.compound_stems[a['lexeme_id']]
                if a['lexeme_id'] in self.spelling_aliases:
                    p['spelling_provenance']=self.spelling_aliases[a['lexeme_id']]
                if a['lexeme_id'] in self.name_readings:
                    p['name_reading_provenance'] = self.name_readings[a['lexeme_id']]
                if ''.join(piece['surface'] for piece in p['parts']) != raw:
                    raise ValueError('P11_PROVIDER_SURFACE_MISMATCH')
                p['registry_analysis'] = {'analysis_id': a['analysis_id'], 'lexeme_id': a['lexeme_id'],
                                         'morpheme_ids': a['morpheme_ids'], 'record_ids': a['record_ids'],
                                         'features': a['features']}
                hypotheses.append(p)
        return {'raw': raw, 'search_complete': output['search_complete'],
                'native_analyses': len(output['analyses']), 'paths': hypotheses,
                'provider_version': VERSION}


def encodable(path, codec):
    return all(p['kind'] == 'LAYOUT' or (p['kind'], p['key']) in codec.lookup for p in path['parts'])


def encode_path(path, codec, raw):
    ids = []
    for p in path['parts']:
        if p['kind'] == 'LAYOUT': ids.extend(codec.encode_bytes(p['surface'].encode('utf-8')))
        else:
            token_id = codec.lookup.get((p['kind'], p['key']))
            if token_id is None: raise ValueError('P11_MORPH_VOCAB_MISS')
            ids.append(token_id)
    if codec.decode(ids) != raw: raise ValueError('P11_MORPH_ROUNDTRIP')
    return ids
