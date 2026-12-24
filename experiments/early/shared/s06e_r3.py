"""Separate S06E-UA-Hizalama R3 development entry; historical releases frozen."""
import argparse, json
from pathlib import Path
from s06e_hizalama import Tokenizer as R2Tokenizer
from context_s06e_r3 import ARMS, R3Selector

VERSION = 'S06E-UA-Hizalama-R3-v0.1.0'


class Tokenizer(R2Tokenizer):
    def __init__(self, arm='matched', context_enabled=True, multilevel=False):
        if arm not in ARMS:
            raise ValueError(arm)
        super().__init__('within_path', False, multilevel)
        self.r3_arm = arm
        if context_enabled:
            self.context_selector = R3Selector(self.analyzer.rows, arm)

    def analyze_sentence(self, text):
        out = super().analyze_sentence(text)
        out['tokenizer_version'] = VERSION
        out['experiment'].update(id=VERSION, arm=self.r3_arm,
            implementation_revision='S06E-R3-' + self.r3_arm,
            development_base='S06E-within-path-R2', new_training=False)
        return out

    def analyze_word(self, word, n_best=None):
        out = super().analyze_word(word, n_best)
        out['tokenizer_version'] = VERSION
        return out


def make_runtime(arm='matched', context_enabled=True, multilevel=False):
    return Tokenizer(arm, context_enabled, multilevel)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='S06E-UA-Hizalama R3')
    p.add_argument('text', nargs='?'); p.add_argument('--file', type=Path)
    p.add_argument('--arm', choices=ARMS, default='matched')
    p.add_argument('--word', action='store_true'); p.add_argument('--output', type=Path)
    args = p.parse_args()
    if (args.text is None) == (args.file is None):
        p.error('Metin veya --file verin.')
    text = args.text if args.text is not None else args.file.read_text(encoding='utf-8')
    rt = make_runtime(args.arm, multilevel=True)
    out = rt.analyze_word(text) if args.word else rt.analyze_sentence(text)
    payload = json.dumps(out, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')
