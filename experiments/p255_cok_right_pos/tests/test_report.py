"""Exercise the complete Markdown renderer without loading any tokenizer."""
from collections import Counter
import unittest

from experiments.p255_cok_right_pos.report import LABELS, render


class ReportTest(unittest.TestCase):
    def test_decision_and_cohort_labels_in_both_branches(self):
        family = "other_nominal"
        row = family + "/NOUN"
        groups = {k: {} for k in ("gained_194", "new_wrong_53", "lost_436", "removed_wrong_26")}
        for veto in (False, True):
            with self.subTest(veto=veto):
                decision = dict(train=Counter(), gap=0.25, protected=Counter(),
                                reason="veto" if veto else "protect_calib")
                summary = dict(all=Counter(), affected=Counter())
                result = dict(
                    counts={}, cohorts=groups, tested=Counter(), new_wrong_a1={}, cache={},
                    delta=Counter(), train=summary, train_shared_pair=Counter(),
                    calibration=dict(summary=summary, decisions={row: decision}),
                    contrast=dict(p254_roles={}, p255_roles={}),
                    veto={family: ["NOUN"] if veto else []}, distinct=Counter(),
                    roles={}, families={}, neighbors={},
                    panels={k: Counter() for k in ("P244", "P246", "P249/target")},
                )
                report = render(result)
                self.assertIn(f"| {LABELS[family]} · NOUN |", report)
                self.assertIn("| 194 yeni doğru |", report)
                self.assertIn("BPE’ye döndüren bağlamlar" if veto else "P254 kararları korunuyor", report)


if __name__ == "__main__":
    unittest.main()
