"""Versioned A1 extensions over P8. Old registry files and lexical IDs stay fixed.

Pronoun/agent transitions follow the pinned TurkishMorphotactics.java (lines
1177-1452, 1972-1977). Causative exceptions are an explicit reviewed list;
both stems must already occur as verbs in the pinned lexicon. No corpus label
is read by this module. New records have separate P9 identities.
"""
import copy
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import hashlib

from analyzer_s06e_p1 import PhonologyAnalyzer
from surface_search_p9 import PathIdentitySearchMixin
from r5.engine import fingerprint
from r5.lexicon import harmonic_i, last_vowel, VOWELS

VERSION = 'P9-CANDIDATE-GRAMMAR-1'
CAUSATIVES = {**{s:'IR' for s in ('art','bit','doğ','doy','duy','düş','geç','iç','kaç','piş','taş','uç')},
              'çık':'AR','kop':'AR','kork':'IT','ak':'IT'}
P3_ZERO = {'biri','birbiri','kimi','herbiri','hiçbiri','öbürü','öbürkü','beriki','kendi'}
PL_ZERO = {'hepsi','birkaçı','cümlesi','çoğu','tümü','topu','birçoğu'}
PERSONAL = {'ben','sen','o','biz','siz','bu','şu'}


class Analyzer(PathIdentitySearchMixin, PhonologyAnalyzer):
    def __init__(self):
        super().__init__()
        self.p9_records = []; self.causatives = {}
        verbs = {e.stem for e in self.lexicon.entries if e.pos == 'VERB'}
        for stem, form in CAUSATIVES.items():
            suffix = harmonic_i(stem)+'r' if form=='IR' else ('a' if harmonic_i(stem) in 'ıu' else 'e')+'r' if form=='AR' else harmonic_i(stem)+'t'
            if stem in verbs and stem+suffix in verbs: self.causatives[stem] = form
        for row in list(self.rows.values()):
            if row['morpheme_ids'] != ['V_INHERENT']: continue
            new = copy.deepcopy(row)
            new.update(id='P9:fiE:'+row['id'], class_tag='fiE', morpheme_ids=['V_AGENT'],
                       output_pos=['NOUN'], label_tr='Fiilden yapan/araç adı')
            self._add_record(new)
        # Lexical zero endings: retain an explicit morpheme identity and a
        # narrow grammar license. They cannot attach to arbitrary nouns.
        for rid, base, mid, words in [('P9:ylE:zero3sg','ylE0012','POSS_3_SING',P3_ZERO),
                                    ('P9:clE:zero3pl','clE0001','NUMBER_PL',PL_ZERO),
                                    ('P9:ylE:zero3pl','ylE0012','POSS_3_PLUR',PL_ZERO)]:
            row = copy.deepcopy(self.rows[base])
            row.update(id=rid, surface='', is_zero=True, record_kind='zero_morpheme', realization_pattern='', morpheme_ids=[mid],
                       input_pos=['PRON'], output_pos=['PRON'], phonological_contexts=[],
                       left_constraints=[], right_constraints=[], p9_roots=sorted(words),
                       p9_license='PRON_ZERO', generator_policy='REQUIRES_GRAMMAR_AND_CONSTRAINTS')
            self._add_record(row)
        for suffix, words in [('nunla',{'o','bu','şu'}),('nla',{'o','bu','şu'}),
                              ('inle',{'sen','siz'}),('imle',{'ben','biz'})]:
            row=copy.deepcopy(self.rows['vtE0001'])
            row.update(id='P9:vtE:pron:'+suffix, surface=suffix, realization_pattern=suffix, input_pos=['PRON'],output_pos=['PRON'],
                       left_constraints=[],phonological_contexts=[],p9_roots=sorted(words),p9_license='PRON_ROOT')
            self._add_record(row)
        base=next(r for r in self.rows.values() if r['morpheme_ids']==['CASE_GEN'] and r['generator_enabled'])
        row=copy.deepcopy(base)
        row.update(id='P9:hlE:pron:im',surface='im',realization_pattern='im',input_pos=['PRON'],output_pos=['PRON'],
                   left_constraints=[],phonological_contexts=[],p9_roots=['ben','biz'],p9_license='PRON_ROOT')
        self._add_record(row)

    def _add_record(self, row):
        if row['id'] in self.rows: raise ValueError('P9_RECORD_COLLISION')
        self.rows[row['id']]=row;self.by_class[row['class_tag']].append(row)
        self.enabled.append(row);self.p9_records.append(row)

    def _context(self,n,e,r,mid,s,target):
        ctx=super()._context(n,e,r,mid,s,target)
        if e.pos=='PRON' and e.stem in {'o','bu','şu'} and n.nominal_number=='Plur' and not n.possessive:
            ctx['requires_pronominal_n']=False
        if not n.ids and e.pos=='VERB' and e.stem in self.causatives:
            ctx['causative_realization']=self.causatives[e.stem]
        return ctx

    def _prefix_ok(self,n,e,r,mid,surface,target):
        if super()._prefix_ok(n,e,r,mid,surface,target):return True
        # A derived -lA stem is allowed to narrow before progressive -yor.
        # The next executable transition must actually perform the change;
        # this only prevents premature pruning of its intermediate state.
        if 'VERB' in r['output_pos'] and surface.endswith(('a','e')) and last_vowel(surface[:-1]):
            return target.startswith(surface[:-1]+harmonic_i(surface[:-1])+'yor')
        return False

    def _transition(self,n,e,r,mid):
        if r.get('p9_license'):
            if e.pos!='PRON' or e.stem not in r['p9_roots']: return None
            if r['p9_license']=='PRON_ROOT' and n.ids: return None
            if r['p9_license']=='PRON_ZERO':
                if mid=='POSS_3_PLUR':
                    if n.mids!=('NUMBER_PL',): return None
                elif n.ids: return None
        if e.pos=='PRON' and not n.ids:
            # Personal pronouns have genitive case, not productive possessors.
            if e.stem in PERSONAL and mid.startswith('POSS_'): return None
            if e.stem in {'ben','biz'} and mid=='CASE_GEN' and r['id']!='P9:hlE:pron:im': return None
            if e.stem in {'o','bu','şu'} and mid=='CASE_INS' and not r.get('p9_license'): return None
        return super()._transition(n,e,r,mid)

    def manifest(self):
        old=super().manifest()
        files=['grammar_p9.py','surface_search_p9.py']
        hashes={name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in files}
        return {**old,'P9_grammar':VERSION,'P9_source_sha256':hashes,
                'P9_record_extension_sha256':fingerprint(self.p9_records),
                'P9_records_added':len(self.p9_records),'P9_reviewed_causatives':self.causatives,
                'grammar_sha256':fingerprint([old['grammar_sha256'],hashes,self.p9_records,self.causatives]),
                'candidate_identity_includes_lexeme_and_root_pos':True}
