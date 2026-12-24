"""Fixed UA scorer with independently selectable, already fitted aligned priors."""
import argparse
import json
from pathlib import Path
import bootstrap
from bootstrap import ROOT, UPSTREAM
from runtime_s05_ua import UARuntime, UASelector
from r5.ngram import NgramModel

ARMS = ('base', 'ngram', 'views', 'both')
NGRAM = ROOT / 'models/s05six/nominal-case/a-ngram.json'
VIEWS = ROOT / 'models/s05six/a-views.json'


class AlignmentSelector(UASelector):
    def __init__(self, rows, alignment_arm):
        super().__init__(rows)
        self.alignment_arm = alignment_arm
        if alignment_arm in ('ngram', 'both'):
            self.ngram = NgramModel(NGRAM)
            self.reference_selector.ngram = self.ngram
        if alignment_arm in ('views', 'both'):
            model = json.loads(VIEWS.read_text(encoding='utf-8'))
            for selector in (self, self.reference_selector):
                selector.view_evidence.model = model

    def manifest(self):
        return {**super().manifest(),
                'selection_followup': 'S05e-UA-alignment-v0.1.0',
                'alignment_arm': self.alignment_arm,
                'objective_change': 'Existing aligned priors; fixed UA local scorer and coefficients',
                'additional_model_fit': False,
                'decoder_weights_changed': False,
                'candidate_coverage_changed': False,
                'aligned_ngram': self.alignment_arm in ('ngram', 'both'),
                'aligned_AB04_counts': self.alignment_arm in ('views', 'both'),
                'reference_and_final_prior_models_identical': True,
                'default_runtime_promoted': False}


class AlignmentRuntime(UARuntime):
    def __init__(self, arm='both', context_enabled=True, multilevel=False):
        if arm not in ARMS:
            raise ValueError(arm)
        super().__init__(False, multilevel)
        self.alignment_arm = arm
        if context_enabled:
            self.context_selector = AlignmentSelector(self.analyzer.rows, arm)

    def analyze_sentence(self, text):
        out = super().analyze_sentence(text)
        out['tokenizer_version'] = 'S05e-UA-alignment-' + self.alignment_arm + '-v0.1.0'
        out['experiment'] = {'id': 'S05e-UA-alignment-v0.1.0',
                             'arm': self.alignment_arm,
                             'same_original_candidates': True,
                             'local_ranker': 'Frozen S05e-UA',
                             'new_model_fit': False,
                             'default_promoted': False}
        return out


def make_runtime(arm='both', context_enabled=True, multilevel=False):
    return AlignmentRuntime(arm, context_enabled, multilevel)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('text')
    p.add_argument('--arm', choices=ARMS, default='both')
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    payload = json.dumps(make_runtime(args.arm, multilevel=True).analyze_sentence(args.text),
                         ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')
