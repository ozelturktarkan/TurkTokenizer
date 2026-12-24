"""Experimental S03-N1: canonical-role n-grams, otherwise the fixed S02 decoder."""
import bootstrap
from bootstrap import ROOT
from context_s02 import S02Selector
from r5.ngram import NgramModel

class S03Selector(S02Selector):
    def __init__(self, model, rows, context_model):
        super().__init__(model, rows, context_model)
        self.ngram = NgramModel(ROOT / "models/ngram-canonical-s03.json")
        self.reference_selector.ngram = self.ngram

    def manifest(self):
        return {**super().manifest(), "selection_followup": "S03-N1_EXPERIMENT",
                "canonical_nonfinite_ngram_training": True,
                "additional_model_fit": True, "same_final_objective_as": None,
                "objective_change": "CANONICAL_NONFINITE_NGRAM",
                "reference_and_final_same_ngram": True, "default_runtime_promoted": False}
