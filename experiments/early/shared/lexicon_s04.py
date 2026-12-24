"""S04-D1 additive lexical entries and the source's secondary-only Prop tag.

Runtime reads only the pinned dictionary and reviewed lexical metadata. It
never reads evaluation examples or labels and does not use the network.
"""
import hashlib
import re
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import bootstrap
from bootstrap import ROOT, UPSTREAM
from r5.lexicon import Lexicon
from r5.engine import fingerprint


class S04Lexicon(Lexicon):
    def __init__(self, native):
        additions_path = ROOT / 'data/s04/lexicon-additions.dict'
        extra = Lexicon(additions_path)
        source = (UPSTREAM / 'base/data/lexicon-combined.dict').read_text(encoding='utf-8').splitlines()
        self.native_sha256 = native.native_sha256
        self.entries = []
        self.repairs = list(native.repairs)
        self.provenance = {}
        for entry in native.entries:
            metadata = dict(re.findall(r'(\w+):([^;\]]+)', source[entry.source_line - 1]))
            # TurkishDictionaryLoader.getPosData permits secondary-only Prop.
            # The old Python reader incorrectly leaves this entry as X.
            if entry.pos == 'X' and metadata.get('P', '').strip() == 'Prop':
                entry = replace(entry, id='S04PROP:' + entry.id, pos='PROPN', secondary='Prop')
                self.repairs.append({'source_line': entry.source_line, 'kind': 'secondary_only_Prop', 'lemma': entry.lemma})
            self.entries.append(entry)
        existing = {(e.lemma, e.pos) for e in self.entries}
        for entry in extra.entries:
            if (entry.lemma, entry.pos) in existing:
                raise ValueError('S04_ADDITION_DUPLICATES_EXISTING_LEMMA_POS')
            entry = replace(entry, id='S04LEX:' + fingerprint([entry.lemma, entry.pos, entry.stem, sorted(entry.attrs)])[:24])
            self.entries.append(entry)
            existing.add((entry.lemma, entry.pos))
            self.provenance[entry.id] = {'file': 'data/s04/lexicon-additions.dict', 'line': entry.source_line}
        self.by_stem = defaultdict(list)
        self.seed_index = defaultdict(list)
        for entry in self.entries:
            self.by_stem[entry.stem].append(entry)
            for seed in self.seed_variants(entry): self.seed_index[seed].append(entry)
        self.additions_sha256 = extra.sha256
        self.sha256 = fingerprint([native.sha256, extra.sha256, hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])
