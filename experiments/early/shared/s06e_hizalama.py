"""Current public S06E-UA-Hizalama API; frozen R1/R2 experiments stay intact."""
import argparse
import json
from pathlib import Path
from s06e import Tokenizer as R1Tokenizer
from bootstrap import ROOT
from context_s06e_within import WithinPathSelector

VERSION = 'S06E-UA-Hizalama-v0.1.1'
ARMS = ('control', 'word', 'path', 'both', 'within_path')


def validate_registry_links(analyses, rows):
    for a in analyses:
        for rid, mid in zip(a['record_ids'], a['morpheme_ids']):
            if mid not in rows[rid]['morpheme_ids']:
                raise ValueError('REGISTRY_MORPHEME_MISMATCH:' + rid + '/' + mid)


class Tokenizer(R1Tokenizer):
    def __init__(self, arm=None, context_enabled=True, multilevel=False):
        if arm is None:
            release = json.loads((ROOT/'models/s06e-ua-hizalama/release.json').read_text(encoding='utf-8'))
            arm = release['arm']
        if arm not in ARMS:
            raise ValueError('Unknown S06E arm: ' + str(arm))
        super().__init__('control' if arm == 'within_path' else arm,
                         context_enabled and arm != 'within_path', multilevel)
        self.s06e_arm = arm
        if arm == 'within_path' and context_enabled:
            self.context_selector = WithinPathSelector(self.analyzer.rows)

    def _raw_schema_sentence(self, text):
        out = super()._raw_schema_sentence(text)
        for t in out['tokens']:
            validate_registry_links(t['analysis']['analyses'], self.analyzer.rows)
        return out

    def analyze_sentence(self, text):
        out = super().analyze_sentence(text)
        out['tokenizer_version'] = VERSION
        out['experiment'].update(id=VERSION, implementation_revision='S06E-within-path-R2' if self.s06e_arm == 'within_path' else 'S06E-R1')
        out['analysis_schema']['registry_morpheme_links_verified'] = True
        if self.s06e_arm == 'within_path' and self.context_selector:
            # The inherited parent manifest described its initial J centering.
            # R2 then adds a group shift; label the final convention precisely.
            out['context_selector']['ab04'].update(per_token_max_centered=False,
                score_origin='PARENT_J_CENTER_PLUS_GROUP_MAXIMUM_CONSERVATION')
        return out

    def analyze_word(self, word, n_best=None):
        complete = super().analyze_word(word)
        validate_registry_links(complete['analyses'], self.analyzer.rows)
        result = complete if n_best is None else super().analyze_word(word, n_best)
        result['tokenizer_version'] = VERSION
        result['analysis_schema']['registry_morpheme_links_verified'] = True
        return result


def make_runtime(arm=None, context_enabled=True, multilevel=False):
    return Tokenizer(arm, context_enabled, multilevel)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='S06E-UA-Hizalama güncel sürüm')
    p.add_argument('text', nargs='?')
    p.add_argument('--file', type=Path)
    p.add_argument('--arm', choices=ARMS)
    p.add_argument('--word', action='store_true')
    p.add_argument('--output', type=Path)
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
