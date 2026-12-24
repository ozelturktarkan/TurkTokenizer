"""R2 path scoring plus candidate-bound agreement checks in plan proposals."""
from context_s06e_within import WithinPathSelector
from planner_s06e_r3 import AgreementPhrasePlanner

ARMS = ('plans', 'matched')


def install(selector):
    old = selector.planner
    selector.planner = AgreementPhrasePlanner(frames=old.frames, beam=old.beam)


class R3Selector(WithinPathSelector):
    def __init__(self, rows, arm='matched'):
        if arm not in ARMS:
            raise ValueError(arm)
        super().__init__(rows)
        self.r3_arm = arm
        install(self)
        if arm == 'matched':
            install(self.reference_ua)
        # Preserve the old non-UA reference, which belongs to the frozen
        # legacy AB04 gate. 'matched' changes only R2's own UA path reference.

    def manifest(self):
        return {**super().manifest(), 'implementation_revision': 'S06E-R3-' + self.r3_arm,
                'objective_change': 'R2 within-group scoring with compatible bound relation proposals',
                'r3_arm': self.r3_arm, 'additional_model_fit': False, 'new_training': False,
                'legacy_AB04_reference_changed': False,
                'UA_reference_planner_updated': self.r3_arm == 'matched',
                'word_and_path_score_formula_changed': False,
                'lemma_group_unary_maxima_preserved_against': 'ORIGINAL_CONTROL_UNARIES'}
