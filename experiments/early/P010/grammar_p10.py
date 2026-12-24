"""Source-grounded P10 grammar additions; P9 records and IDs are inherited.

Pinned TurkishMorphotactics.java: time relatives 730-744, relative pronouns
1204-1215, de/ye passive alternatives 2159-2160. Reciprocal licenses require
an explicit Reciprocal dictionary entry and an existing base verb. Unmarked
circumflex spellings are separate lexical candidates, never input rewriting.
"""
from dataclasses import replace
from pathlib import Path
import hashlib

import bootstrap
from grammar_p9 import Analyzer as BaseAnalyzer
from r5.engine import fingerprint
from r5.lexicon import harmonic_i, VOWELS

VERSION='P10-GRAMMAR-1'
PLAIN=str.maketrans('âîû','aiu')


class Analyzer(BaseAnalyzer):
    def __init__(self):
        super().__init__()
        self.spelling_aliases={};self.reciprocals={};self.spelling_collisions=[]
        original=list(self.lexicon.entries)
        existing={(e.stem,e.lemma,e.pos) for e in original}
        verbs={e.stem for e in original if e.pos=='VERB'}
        for e in original:
            if e.pos=='VERB' and 'Reciprocal' in e.attrs and e.stem.endswith('ş'):
                base=e.stem[:-1] if e.stem[-2] not in VOWELS else e.stem[:-2]
                if base in verbs and e.stem==base+('' if base[-1] in VOWELS else harmonic_i(base))+'ş':
                    self.reciprocals[base]=e.id
            # A distinct ID retains the source lemma and provenance. Existing
            # unaccented homonyms survive; no global lemma/character folding.
            stem=e.stem.translate(PLAIN)
            if stem==e.stem or 'CompoundP3sg' in e.attrs:continue
            # kâr -> kar must not introduce an indistinguishable second
            # lexical sense into a key that cannot supervise sense identity.
            if (stem,e.lemma.translate(PLAIN),e.pos) in existing:
                self.spelling_collisions.append(e.id);continue
            alias=replace(e,id='P10SPELL:'+e.id,stem=stem,lemma=e.lemma.translate(PLAIN))
            self.spelling_aliases[alias.id]={'kind':'CIRCUMFLEX_OMISSION_CANDIDATE',
                'source_lexeme_id':e.id,'source_lemma':e.lemma,'source_stem':e.stem,
                'source_line':e.source_line,'raw_input_normalized':False,
                'lexical_sense_not_resolved_by_functional_path_key':True}
            self.lexicon.entries.append(alias);self.lexicon.by_stem[stem].append(alias)
            for seed in self.lexicon.seed_variants(alias):self.lexicon.seed_index[seed].append(alias)
            if e.id in self.pronunciation_sources:
                self.pronunciation_sources[alias.id]=self.pronunciation_sources[e.id]
        self.lexicon.sha256=fingerprint([self.lexicon.sha256,self.spelling_aliases])

    @staticmethod
    def _time_relative(n,e):
        return not n.ids and n.phase=='N' and (e.secondary=='Time' or e.stem in {'ileri','geri','öte','beri'})

    def _classes(self,n,e):
        classes=super()._classes(n,e)
        if self._time_relative(n,e) and 'atE' not in classes:classes=classes+['atE']
        return classes

    def _context(self,n,e,r,mid,s,target):
        ctx=super()._context(n,e,r,mid,s,target)
        if self._time_relative(n,e):ctx['relativizer_license']=True
        # Relative pronouns have n before vowel-initial cases, nd before
        # locative/ablative, but lose the buffer after overt plural -lAr.
        if n.pos=='PRON' and 'REL_KI_PRON' in n.mids and not n.possessive:
            ctx['requires_pronominal_n']=n.nominal_number!='Plur'
        if not n.ids and e.pos=='VERB' and e.stem in self.reciprocals:
            ctx['lexical_license']=ctx['lexical_license']|{'VOICE_RECIP'}
        if not n.ids and e.pos=='VERB' and e.stem in {'de','ye'} and r['id']=='ctE0022':
            ctx['passive_realization']='NIL'
        # All derived consonant-ending verbal stems use high-vowel aorist;
        # the root's one-syllable Aorist_A default must not leak after voice.
        if n.phase=='V' and any(m.startswith('VOICE_') for m in n.mids) and s[-1] not in VOWELS:
            ctx['aorist_paradigm']='I'
        return ctx

    def manifest(self):
        old=super().manifest()
        sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        return {**old,'P10_grammar':VERSION,'P10_grammar_source_sha256':sha,
            'P10_spelling_alias_count':len(self.spelling_aliases),
            'P10_same_key_spelling_collisions_skipped':self.spelling_collisions,
            'P10_spelling_alias_sha256':fingerprint(self.spelling_aliases),
            'P10_reciprocal_licenses':self.reciprocals,
            'grammar_sha256':fingerprint([old['grammar_sha256'],sha,self.reciprocals])}
