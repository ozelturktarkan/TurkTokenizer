"""Experimental tokenizer with the same raw context contract as its training."""
import json
import bootstrap
from context_p21 import prepare_text
from pipeline_p21 import propose, emit
from typed_candidates_p21 import Analyzer
from codec_p21 import Tokenizer as Codec
from path_ranker_p21 import Ranker
from confidence_p21 import Gate

VERSION = 'S06E-P21-SharedContext-Experimental-v0.1.0'


class Tokenizer:
    def __init__(self):
        self.codec = Codec(); self.analyzer = Analyzer(); self.gate = Gate()
        self.ranker = Ranker(bootstrap.ROOT / self.gate.model['ranker_model_directory'])
        if self.analyzer.manifest() != self.gate.model['native_manifest']:
            raise ValueError('P21_NATIVE_DEPENDENCIES_CHANGED')

    def decode(self, ids):
        return self.codec.decode(ids)

    def encode(self, text):
        return self.analyze_sentence(text)['input_ids']

    def analyze_sentence(self, text):
        plan = prepare_text(text)
        proposals = propose(plan, self.ranker, self.analyzer, self.codec)
        ids, spans = emit(plan, proposals, self.gate, self.codec)
        return {'tokenizer_version': VERSION, 'raw': text, 'input_ids': ids, 'spans': spans,
            'lossless': True, 'production_selected': False, 'vocabulary_size': len(self.codec.entries),
            'dynamic_ids': False, 'morphology_target': 'CANONICAL_FUNCTIONAL_PATH', 'raw_boundary_gold_accuracy': None}


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(); p.add_argument('text'); a = p.parse_args()
    print(json.dumps(Tokenizer().analyze_sentence(a.text), ensure_ascii=False, indent=2))
