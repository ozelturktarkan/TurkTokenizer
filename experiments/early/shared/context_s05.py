"""Keep frozen S03 model views compatible while exposing the full voice chain."""
from context_s03 import S03Selector
from view_evidence import Views


class FrozenVoiceViews(Views):
    def extract(self, analysis):
        if 'VoiceChain' in analysis['features']:
            analysis = {**analysis, 'features': {k:v for k,v in analysis['features'].items() if k != 'VoiceChain'}}
        return super().extract(analysis)


class S05Selector(S03Selector):
    def __init__(self, model, rows, context_model):
        super().__init__(model, rows, context_model)
        for selector in [self, self.reference_selector]:
            if selector is not None: selector.view_evidence.views = FrozenVoiceViews(rows)

    def manifest(self):
        return {**super().manifest(), 'selection_followup':'S05-E1', 'scoring_model_baseline':'S03-N1',
                'new_training_in_S05':False, 'voice_chain_exposed_but_not_a_trained_feature':True,
                'candidate_coverage_changed':True}
