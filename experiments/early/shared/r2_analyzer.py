"""AB00-R1 v0.2: explicit, gold-free coverage repairs above frozen R1-F1.

Flags allow independent grammar screening. A lexical source row or an
executable transition must license every change. No evaluation references
or sentence-specific choices are consumed by this module.
"""
import hashlib, re
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import bootstrap
from r1_analyzer import R1Analyzer
from r5.engine import Node, NOM, NOM_CONVERT, feat_tuple, fingerprint
from r5.lexicon import Lexicon, Lexeme, VOWELS, lower, last_vowel, harmonic_i
from surface_search import SurfaceSearchMixin

FLAGS=frozenset({'imperative','ability_scope','closed_class','abbreviation','bound_possessive','vowel_drop'})
LETTER_NAMES=dict(zip('abcçdefgğhıijklmnoöprsştuüvyz',
    ['a','be','ce','çe','de','e','fe','ge','ğe','he','ı','i','je','ke','le','me','ne','o','ö','pe','re','se','şe','te','u','ü','ve','ye','ze']))


class CoverageLexicon(Lexicon):
    def __init__(self, path, flags):
        super().__init__(path)
        source=Path(path).read_text().splitlines();base_sha=self.sha256
        entries=[];self.repairs=[]
        for e in self.entries:
            text=source[e.source_line-1]
            metadata=dict(re.findall(r'(\w+):([^;\]]+)',text))
            primary=metadata.get('P','').split(',')[0].strip()
            before=e
            if 'abbreviation' in flags and primary=='Abbrv':
                pron=e.pronunciation
                if 'Ref' not in metadata and not any(c in VOWELS for c in e.stem) and all(c in LETTER_NAMES for c in e.stem):
                    pron=''.join(LETTER_NAMES[c] for c in e.stem)
                e=replace(e,id='R1V2:'+e.id,pos='PROPN',secondary='Abbrv',pronunciation=pron)
            if 'closed_class' in flags and primary=='Ques':
                e=replace(e,id='R1V2:'+e.id,lemma='mi',attrs=e.attrs|{'R1Question'})
            if 'closed_class' in flags and e.lemma=='değil' and e.pos=='VERB':
                e=replace(e,attrs=e.attrs|{'R1NegativeCopula'})
            # Both ritim and ritm are already present in the pinned dictionary.
            # This is one reviewed lexical alternation, not a general consonant-cluster guess.
            if 'vowel_drop' in flags and e.lemma=='ritim' and e.pos=='NOUN':
                e=replace(e,attrs=e.attrs|{'LastVowelDrop'})
            entries.append(e)
            if e!=before:self.repairs.append({'source_line':e.source_line,'kind':'metadata_or_reviewed_attribute','lemma':e.lemma})
            root=metadata.get('Roots','').strip()
            if ('bound_possessive' in flags and 'CompoundP3sg' in e.attrs
                    and root.isalpha() and e.pos=='NOUN' and root
                    and e.stem==root+('s' if root[-1] in VOWELS else '')+harmonic_i(root)):
                # A single, explicitly recorded underlying root. Multi-component
                # lexical-lemma policy is not guessed here.
                bound=Lexeme('R1BOUND:'+e.id,lower(root),lower(root),'NOUN',
                             frozenset({'R1BoundPossessiveRoot'}),lower(root),e.source_line)
                entries.append(bound)
                self.repairs.append({'source_line':e.source_line,'kind':'explicit_bound_possessive_root','lemma':bound.lemma})
        self.entries=entries;self.by_stem=defaultdict(list);self.seed_index=defaultdict(list)
        for e in entries:
            self.by_stem[e.stem].append(e)
            for seed in self.seed_variants(e):self.seed_index[seed].append(e)
        self.native_sha256=base_sha
        self.sha256=fingerprint([base_sha,sorted(flags),self.repairs,
                                hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])


class CoverageAnalyzer(SurfaceSearchMixin,R1Analyzer):
    def __init__(self,flags=None,**kwargs):
        self.flags=FLAGS if flags is None else frozenset(flags)
        if not self.flags<=FLAGS:raise ValueError('UNKNOWN_COVERAGE_REPAIR')
        lexicon=CoverageLexicon(bootstrap.UPSTREAM/'base/data/lexicon-combined.dict',self.flags)
        super().__init__(lexicon=lexicon,**kwargs)
        self.coverage_sha256=fingerprint([(name,hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest())
                                        for name in ['r2_analyzer.py','surface_search.py']])

    def _initial(self,e):
        n=Node(e.stem,e.pos,'BOUND' if e.pos=='LEXICAL_BASE' else 'V' if e.pos=='VERB'
               else 'N' if e.pos in NOM|NOM_CONVERT else 'END')
        if 'R1Question' in e.attrs:return replace(n,phase='QUESTION')
        if 'R1NegativeCopula' in e.attrs:return replace(n,phase='NEGATIVE_COPULA',feats=feat_tuple({'Polarity':'Neg'}))
        if 'R1BoundPossessiveRoot' in e.attrs:return replace(n,phase='BOUND_POSS')
        if 'closed_class' in self.flags and e.pos=='ADP':return replace(n,phase='POSTPOSITION')
        return n

    def _prefix_ok(self,n,e,r,mid,surface,target):
        if target.startswith(surface):return True
        # A zero imperative TAM has not realized a vowel yet. Do not discard
        # an et-/git- root before its vowel-initial plural agreement can voice it.
        if ('imperative' in self.flags and not n.ids and e.pos=='VERB'
                and 'Voicing' in e.attrs and mid=='TAM_IMP' and r['surface']==''):
            return any(target.startswith(v) for v in self.lexicon.seed_variants(e) if len(v)==len(e.stem))
        return False

    def _classes(self,n,e):
        if n.phase in {'QUESTION','NEGATIVE_COPULA','POSTPOSITION'}:return ['bfE']
        if n.phase=='BOUND_POSS':return ['ylE']
        return super()._classes(n,e)

    @staticmethod
    def _nominal_stage(n):
        return replace(n,phase='N') if n.phase in {'QUESTION','NEGATIVE_COPULA','POSTPOSITION','BOUND_POSS'} else n

    def _changed_stem(self,n,e,r,mid):
        if ('imperative' in self.flags and n.mids==('TAM_IMP',)
                and mid=='AGR_2_PLUR' and 'Voicing' in e.attrs):
            return super()._changed_stem(replace(n,ids=(),mids=()),e,r,mid)
        return super()._changed_stem(n,e,r,mid)

    def _context(self,n,e,r,mid,s,target):
        local=self._nominal_stage(n)
        ctx=super()._context(local,e,r,mid,s,target)
        if ('ability_scope' in self.flags and mid=='TAM_AOR' and n.mids
                and n.mids[-1]=='ABILITY'):
            ctx['polarity']='Pos'  # local allomorph selection; semantic Polarity is retained
        if 'abbreviation' in self.flags and e.secondary=='Abbrv' and not n.ids:
            pron=e.pronunciation
            if last_vowel(pron):
                ctx.update(last_vowel=last_vowel(pron),last_segment='VOWEL' if pron[-1] in VOWELS else 'CONSONANT',
                           last_voiceless=pron[-1] in 'fstkçşhp')
        return ctx

    def _transition(self,n,e,r,mid):
        local=self._nominal_stage(n)
        # Permit a new possibility scope after negation, including inability.
        if ('ability_scope' in self.flags and mid=='ABILITY' and n.phase=='V'
                and n.mids and n.mids[-1]=='POLARITY_NEG'):
            local=replace(local,mids=tuple(x for x in n.mids if x not in {'ABILITY','ABILITY_NEG_BASE'}))
        restore_negative=('ability_scope' in self.flags and mid=='TAM_AOR' and n.mids
                          and n.mids[-1]=='ABILITY' and dict(n.feats).get('Polarity')=='Neg')
        if restore_negative:
            f=dict(local.feats);f['Polarity']='Pos';local=replace(local,feats=feat_tuple(f))
        out=super()._transition(local,e,r,mid)
        if out and restore_negative:
            out=[(p,phase,{**f,'Polarity':'Neg'},par,num,poss,cop,deriv) for p,phase,f,par,num,poss,cop,deriv in out]
        return out

    def _final_ok(self,n):
        if n.phase in {'QUESTION','NEGATIVE_COPULA','BOUND_POSS'}:return False
        special=n.pos=='PART' or (n.pos=='VERB' and n.contexts and n.contexts[0].get('lexeme')=='değil')
        if special and 'COP_PRESENT' in n.mids and dict(n.feats).get('Person')=='3' and dict(n.feats).get('Number')=='Sing':
            return super()._final_ok(replace(n,cop_count=0))
        return super()._final_ok(n)

    def manifest(self):
        old=super().manifest()
        return {**old,'engine_version':'AB00-R1-v0.2.0','coverage_repairs':sorted(self.flags),
                'grammar_sha256':fingerprint([old['grammar_sha256'],self.coverage_sha256,sorted(self.flags)]),
                'candidate_coverage_changed':True,'native_lexicon_sha256':self.lexicon.native_sha256,
                'r1_v02_source_sha256':self.coverage_sha256}
