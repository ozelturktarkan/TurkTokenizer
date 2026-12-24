"""Source-bounded suffix repairs over the S04 lexical revision."""
import copy
import hashlib
from dataclasses import replace
from pathlib import Path
import bootstrap
from bootstrap import ROOT, UPSTREAM
from analyzer_s04 import S04Analyzer
from r5.engine import fingerprint
from r5.lexicon import VOWELS

DIM_STEMS = {('dar','ADJ'):'dara', ('genç','ADJ'):'gence', ('az','ADV'):'azı', ('bir','NUM'):'biri'}
VOICE = {'VOICE_CAUS':'Cau','VOICE_PASS':'Pass','VOICE_RECIP':'Rcp','VOICE_REFL':'Rfl'}


class S05Analyzer(S04Analyzer):
    def __init__(self, **kwargs):
        kwargs.setdefault('registry', ROOT / 'registry/s05-v0.3.1.json')
        kwargs.setdefault('licenses', UPSTREAM / 'base/registry/licenses-v0.3.0.json')
        super().__init__(**kwargs)
        # The reviewed genç -> gence alternation is not an ordinary dictionary
        # seed variant. Index only these declared stems; transitions still
        # require the corresponding lexeme/POS and DIM_CIK.
        for entry in self.lexicon.entries:
            seed = DIM_STEMS.get((entry.lemma, entry.pos))
            if seed and entry not in self.lexicon.seed_index[seed]:
                self.lexicon.seed_index[seed].append(entry)
        self.lexicon.sha256 = fingerprint([self.lexicon.sha256, sorted((a,b,c) for (a,b),c in DIM_STEMS.items())])
        self._allow_repeated = False
        self._repeat_variant = None

    def analyze_repeated(self, word):
        """For the raw-text adapter only, after an adjacent repeat is observed.

        A distinct analyzer/cache prevents context permission leaking into the
        ordinary word API, including after cache warming in either direction.
        """
        if self._repeat_variant is None:
            child = copy.copy(self)
            child._cache = {}
            child._allow_repeated = True
            child._repeat_variant = None
            self._repeat_variant = child
        return self._repeat_variant.analyze(word)

    @staticmethod
    def _as_if(n):
        return (n.pos == 'VERB' and n.phase == 'AGR' and len(n.mids) >= 2
                and n.mids[-1] == 'AGR_3_SING' and n.mids[-2] in {'TAM_AOR','TAM_EVID'})

    @staticmethod
    def _zero_nominal(n, e):
        return n.mids == ('COP_PRESENT',) and n.surface == e.stem and e.pos != 'VERB'

    def _classes(self, n, e):
        classes = list(super()._classes(n, e))
        if not n.ids and (e.lemma,e.pos) == ('az','ADV'):
            classes.append('kcE')
        if self._as_if(n): classes.append('flE')
        return list(dict.fromkeys(classes))

    def _prefix_ok(self, n, e, r, mid, surface, target):
        if super()._prefix_ok(n,e,r,mid,surface,target): return True
        if not n.ids and mid == 'COP_PRESENT' and 'Voicing' in e.attrs:
            return any(target.startswith(v) for v in self.lexicon.seed_variants(e) if len(v) == len(e.stem))
        if not n.ids and mid == 'TAM_IMP' and e.stem == 'ye' and e.pos == 'VERB':
            return target.startswith('yi')
        return False

    def _changed_stem(self, n, e, r, mid):
        if (n.mids == ('TAM_IMP',) and e.stem == 'ye' and e.pos == 'VERB' and mid == 'AGR_2_PLUR'):
            return 'yi', ('diR0001',)
        if self._zero_nominal(n,e) and r['surface'] and r['surface'][0] in VOWELS:
            # Only voicing is transferred across the zero copula. Vowel drop
            # and doubling have separate lexical/paradigm conditions.
            return super()._changed_stem(replace(n, ids=(), mids=()), e, r, mid)
        if not n.ids and mid == 'DIM_CIK' and (e.lemma,e.pos) in DIM_STEMS:
            return DIM_STEMS[e.lemma,e.pos], ('hdR0001',)
        if not n.ids and mid in {'CONV_REPEAT_A','TAM_OPT'} and e.pos == 'VERB' and e.stem in {'de','ye'}:
            return e.stem[0] + 'i', ('diR0001',)
        return super()._changed_stem(n,e,r,mid)

    def _context(self, n, e, r, mid, s, target):
        ctx = super()._context(n,e,r,mid,s,target)
        if mid == 'CONV_REPEAT_A' and self._allow_repeated:
            ctx['construction_license'] = {'REPEATED_CONVERB'}
        if mid == 'CONV_CASINA' and self._as_if(n):
            ctx['construction_license'] = {'AS_IF'}
        return ctx

    def _transition(self, n, e, r, mid):
        if mid == 'CONV_CASINA':
            if not self._as_if(n): return None
            f = dict(n.feats)
            out = [('ADV','END',{'VerbForm':'Conv','Polarity':f.get('Polarity','Pos'),
                                **({'Voice':f['Voice']} if 'Voice' in f else {})},
                    n.paradigm,n.nominal_number,n.possessive,n.cop_count,n.derivations+1)]
        elif r.get('implementation_handler') == 'S05_BIR_DIMINUTIVE':
            if n.ids or e.lemma != 'bir' or e.pos != 'NUM' or n.phase != 'N': return None
            out = [('ADJ','N',{},'', 'Sing','',n.cop_count,n.derivations+1)]
        else:
            local = replace(n,phase='N') if (not n.ids and mid == 'DIM_CIK' and (e.lemma,e.pos)==('az','ADV')) else n
            out = super()._transition(local,e,r,mid)
        if out:
            chain = [VOICE[x] for x in n.mids + (mid,) if x in VOICE]
            if len(chain) > 1:
                out = [(p,phase,{**f, 'VoiceChain':','.join(chain)} if 'Voice' in f else f,par,num,poss,cop,deriv)
                       for p,phase,f,par,num,poss,cop,deriv in out]
        return out

    def manifest(self):
        parent = super().manifest()
        return {**parent, 'engine_version':'AB00-R1-S05-E1',
                'suffix_repairs':['zero_copula_voicing','ye_imperative','reviewed_diminutive_stems','repeated_converb_context','as_if_phase','voice_chain'],
                'voice_summary':'Voice is outermost; VoiceChain is the ordered multi-voice chain when present.',
                'construction_licenses':['REPEATED_CONVERB'] if self._allow_repeated else [],
                'grammar_sha256':fingerprint([parent['grammar_sha256'],hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])}
