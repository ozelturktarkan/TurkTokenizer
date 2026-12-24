"""Add source-backed lexical readings; keep the frozen S05 grammar intact."""
import hashlib
import json
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
from analyzer_s05 import S05Analyzer
from bootstrap import ROOT
from r5.engine import fingerprint
from r5.lexicon import Lexicon

DATA = ROOT / 'data/s06e-r5/lexical-readings.json'


class R5Lexicon(Lexicon):
    def __init__(self, native):
        # Preserve S04 provenance and manifest attributes on the new instance.
        self.__dict__.update(native.__dict__)
        self.entries = list(native.entries)
        self.repairs = list(native.repairs)
        self.provenance = dict(native.provenance)
        self.r5_added = []
        data = json.loads(DATA.read_text(encoding='utf-8'))
        if data['format'] != 'S06E_R5_LEXICAL_READINGS_1':
            raise ValueError('R5_LEXICAL_FORMAT')
        for row in data['entries']:
            if any(e.lemma == row['lemma'] and e.pos == row['pos'] for e in self.entries):
                continue
            bases = [e for e in native.entries if e.lemma == row['lemma'] and e.pos == row['base_pos']]
            if len(bases) != 1:
                raise ValueError('R5_REQUIRES_UNIQUE_PINNED_BASE:' + row['lemma'])
            base = bases[0]
            entry = replace(base, id='S06ER5LEX:' + fingerprint([base.id, row['pos']])[:24],
                            pos=row['pos'], secondary='')
            self.entries.append(entry)
            self.r5_added.append(entry)
            self.provenance[entry.id] = {**row, 'base_lexeme_id': base.id, 'source': data['source']}
        self.by_stem = defaultdict(list)
        self.seed_index = defaultdict(list)
        for entry in self.entries:
            self.by_stem[entry.stem].append(entry)
            for seed in self.seed_variants(entry):
                self.seed_index[seed].append(entry)
        self.r5_readings_sha256 = hashlib.sha256(DATA.read_bytes()).hexdigest()
        self.sha256 = fingerprint([native.sha256, self.r5_readings_sha256,
                                  hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])


class R5Analyzer(S05Analyzer):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lexicon = R5Lexicon(self.lexicon)

    def manifest(self):
        native = super().manifest()
        return {**native, 'engine_version': 'S06E-R5-Lexical-v0.1.0',
                'lexical_readings_sha256': self.lexicon.r5_readings_sha256,
                'lexical_readings_added': len(self.lexicon.r5_added),
                'grammar_sha256': fingerprint([native['grammar_sha256'], self.lexicon.sha256])}
