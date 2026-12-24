"""S06E-UA-Hizalama: contracted UA + aligned ngram development runtime."""
import argparse
import json
from pathlib import Path
import bootstrap
from bootstrap import ROOT
from runtime_s05 import S05Runtime
from analysis_schema_s06e import VERSION, canonical_analysis, verify_bundle, sha
from context_s06e import S06ESelector, ARMS


class S06ERuntime(S05Runtime):
    def __init__(self, arm='control', context_enabled=True, multilevel=False):
        self.bundle = verify_bundle()
        super().__init__(False)
        self.s06e_arm = arm
        self.multilevel = multilevel
        if context_enabled:
            self.context_selector = S06ESelector(self.analyzer.rows, arm)

    def analyze_sentence(self, text):
        # Validate morphology before any model consumes the candidates.
        out = self._raw_schema_sentence(text)
        if self.context_selector:
            out = self.context_selector.apply(out)
        out['tokenizer_version'] = 'S06E-UA-Hizalama-v0.1.0'
        out['experiment'] = {'id': 'S06E-UA-Hizalama-v0.1.0', 'arm': self.s06e_arm,
                              'same_original_candidates': True, 'new_training': False,
                              'default_promoted': False}
        out['analysis_schema'] = {'version': VERSION, 'model_bundle_verified': True,
                                  'bundle_sha256': sha(ROOT / 'models/s06e-ua-hizalama/bundle.json')}
        if self.multilevel:
            from multilevel import represent
            out['ab04_multilevel'] = represent(out)
        return out

    def _raw_schema_sentence(self, text):
        selector = self.context_selector
        self.context_selector = None
        try:
            out = S05Runtime.analyze_sentence(self, text)
        finally:
            self.context_selector = selector
        for t in out['tokens']:
            t['canonical_analyses'] = [canonical_analysis(a, self.analyzer.rows) for a in t['analysis']['analyses']]
        return out


def make_runtime(arm=None, context_enabled=True, multilevel=False):
    if arm is None:
        path = ROOT / 'models/s06e-ua-hizalama/development-default.json'
        arm = json.loads(path.read_text(encoding='utf-8'))['arm'] if path.exists() else 'control'
    return S06ERuntime(arm, context_enabled, multilevel)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('text', nargs='?')
    p.add_argument('--file', type=Path)
    p.add_argument('--arm', choices=ARMS)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    if (args.text is None) == (args.file is None):
        p.error('Metin veya --file verin.')
    text = args.text if args.text is not None else args.file.read_text(encoding='utf-8')
    payload = json.dumps(make_runtime(args.arm, multilevel=True).analyze_sentence(text), ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')
