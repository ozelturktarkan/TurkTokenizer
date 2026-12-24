"""Explicit dictionary revision over unchanged S02 morphology."""
import hashlib
from pathlib import Path
from analyzer_s02 import S02Analyzer
from lexicon_s04 import S04Lexicon
from r5.engine import fingerprint


class S04Analyzer(S02Analyzer):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lexicon = S04Lexicon(self.lexicon)

    def manifest(self):
        native = super().manifest()
        return {**native, 'engine_version': 'AB00-R1-S04-D1',
                'lexicon_additions_sha256': self.lexicon.additions_sha256,
                'lexicon_revision': 'TDK_VERIFIED_ADDITIONS_AND_SECONDARY_PROP',
                'grammar_sha256': fingerprint([native['grammar_sha256'], hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])}
