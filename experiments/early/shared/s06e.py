"""Public sentence/word API for S06E-UA-Hizalama; old runtimes stay frozen."""
import argparse
import json
from pathlib import Path
from runtime_s06e_ua_hizalama import S06ERuntime, make_runtime as experimental_runtime
from analysis_schema_s06e import canonical_analysis, VERSION
from context_s06e import ARMS


class Tokenizer(S06ERuntime):
    def analyze_word(self, word, n_best=None):
        if n_best is not None and (type(n_best) is not int or n_best < 1):
            raise ValueError('n_best must be a positive integer or None')
        original = super().analyze_word(word)
        # Validate the complete inventory before optionally shortening display.
        canonical = [canonical_analysis(a, self.analyzer.rows) for a in original['analyses']]
        shown = len(canonical) if n_best is None else min(n_best, len(canonical))
        return {**original, 'analyses': original['analyses'][:shown], 'canonical_analyses': canonical[:shown],
                'tokenizer_version': 'S06E-UA-Hizalama-v0.1.0',
                'analysis_schema': {'version': VERSION, 'model_bundle_verified': True},
                'selection_truncated': shown != len(canonical),
                'full_candidate_count': len(canonical),
                'output_inventory_complete': shown == len(canonical),
                'meaning_selection': 'NOT_PERFORMED_WITHOUT_SENTENCE_CONTEXT'}


def make_runtime(arm=None, context_enabled=True, multilevel=False):
    if arm is None:
        from bootstrap import ROOT
        path = ROOT / 'models/s06e-ua-hizalama/development-default.json'
        arm = json.loads(path.read_text(encoding='utf-8'))['arm'] if path.exists() else 'control'
    if arm not in ARMS:
        raise ValueError('Unknown S06E arm: ' + str(arm))
    return Tokenizer(arm, context_enabled, multilevel)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='S06E-UA-Hizalama Türkçe analiz sürümü')
    p.add_argument('text', nargs='?')
    p.add_argument('--file', type=Path)
    p.add_argument('--arm', choices=ARMS)
    p.add_argument('--word', action='store_true', help='Bağlamsız sözcük adaylarını göster')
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
