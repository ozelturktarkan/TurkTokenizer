"""Experimental lexical candidate repair with the unchanged R3 matched scorer."""
import argparse
import json
from pathlib import Path
from s06e_r3 import Tokenizer as R3Tokenizer
from analyzer_s06e_r5 import R5Analyzer
from runtime_s02 import S02Runtime

VERSION = 'S06E-R5-Lexical-v0.1.0'


class Tokenizer(R3Tokenizer):
    def __init__(self, arm='lexical', context_enabled=True, multilevel=False):
        if arm != 'lexical':
            raise ValueError('R5_UNKNOWN_ARM')
        super().__init__('matched', context_enabled, multilevel)
        self.analyzer = R5Analyzer()
        self._raw_runtime = S02Runtime(analyzer=self.analyzer, context_enabled=False)

    def analyze_sentence(self, text):
        out = super().analyze_sentence(text)
        out['tokenizer_version'] = VERSION
        out['experiment'].update(id=VERSION, arm='lexical', implementation_revision=VERSION,
            same_original_candidates=False, original_candidates_preserved=True,
            development_base='S06E-R3-matched', new_training=False,
            scorer_trained_with_new_lexical_inventory=False)
        return out

    def analyze_word(self, word, n_best=None):
        out = super().analyze_word(word, n_best)
        out['tokenizer_version'] = VERSION
        return out


def make_runtime(arm='lexical', context_enabled=True, multilevel=False):
    return Tokenizer(arm, context_enabled, multilevel)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='S06E-R5 sözcük türü aday onarımı')
    p.add_argument('text'); p.add_argument('--word', action='store_true')
    p.add_argument('--output', type=Path); args = p.parse_args()
    rt = Tokenizer()
    out = rt.analyze_word(args.text) if args.word else rt.analyze_sentence(args.text)
    payload = json.dumps(out, ensure_ascii=False, indent=2) + '\n'
    if args.output: args.output.write_text(payload, encoding='utf-8')
    else: print(payload, end='')
