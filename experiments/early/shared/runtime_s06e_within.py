"""Separately frozen R2 intervention over the contracted S06E runtime."""
from runtime_s06e_ua_hizalama import S06ERuntime
from context_s06e_within import WithinPathSelector


class WithinPathRuntime(S06ERuntime):
    def __init__(self, context_enabled=True, multilevel=False):
        super().__init__('control', False, multilevel)
        self.s06e_arm = 'within_path'
        if context_enabled:
            self.context_selector = WithinPathSelector(self.analyzer.rows)

    def analyze_sentence(self, text):
        out = super().analyze_sentence(text)
        out['experiment']['implementation_revision'] = 'S06E-within-path-R2'
        return out


def make_runtime(arm='within_path', context_enabled=True, multilevel=False):
    if arm != 'within_path':
        raise ValueError(arm)
    return WithinPathRuntime(context_enabled, multilevel)
