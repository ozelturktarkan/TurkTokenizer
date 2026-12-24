"""Scientific controls: no target leakage, no invented candidates, no prompt loss."""
import copy
import json
import unittest

from features import BASE, context_views, load_resolver, make_prompt


class FeatureContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observations = json.loads((BASE / "data/observations.json").read_text(encoding="utf8"))
        cls.resolver = load_resolver()

    def test_views_never_mutate_physical_ids_or_candidates(self):
        for record in self.observations:
            before = copy.deepcopy(record["observation"])
            views, _ = context_views(record["observation"], self.resolver)
            self.assertEqual(before, record["observation"])
            self.assertEqual(views, record["views"])

    def test_missing_accusative_does_not_invent_object(self):
        row = next(r for r in self.observations if r["observation"]["text"] == "Telefonu Ece'ye verdim.")
        damaged = copy.deepcopy(row["observation"])
        target = next(w for w in damaged["words"] if w["raw"] == "Telefonu")
        target["paths"] = [p for p in target["paths"] if "CASE_ACC" not in p["events"]]
        self.assertEqual(self.resolver.resolve(damaged["words"])["status"], "unsupported")

    def test_uncertain_owner_is_not_resolved_to_recipient(self):
        row = next(r for r in self.observations if r["observation"]["text"] == "Telefonunu Ece'ye verdim.")
        readings = self.resolver.resolve(row["observation"]["words"])["readings"]
        self.assertEqual({r["owner"] for r in readings}, {"addressee", "third"})
        self.assertEqual({r["recipient"] for r in readings}, {"Ece"})

    def test_incomplete_search_abstains(self):
        words = copy.deepcopy(self.observations[0]["observation"]["words"])
        words[0]["complete"] = False
        self.assertEqual(self.resolver.resolve(words)["status"], "unsupported")

    def test_same_evidence_for_all_questions_on_context(self):
        for split in ("train", "dev"):
            rows = [json.loads(s) for s in (BASE / "data" / f"{split}.jsonl").read_text(encoding="utf8").splitlines()]
            by_context = {}
            for row in rows:
                self.assertEqual(by_context.setdefault(row["context_id"], row["evidence"]), row["evidence"])
                changed = dict(row, answer="SENTINEL_ANSWER", family="SENTINEL_FAMILY")
                prompt = make_prompt(changed["text"], changed["question"], changed["evidence"]["C3"])
                self.assertNotIn("SENTINEL", prompt)


class TrainingContracts(unittest.TestCase):
    def test_loss_ignores_prompt_and_padding_targets(self):
        import torch
        from train import answer_loss
        logits = torch.randn(1, 8, 9, requires_grad=True)
        labels = torch.tensor([[-100, -100, -100, -100, 2, 3, -100, -100]])
        answer_loss(logits, labels).backward()
        self.assertEqual(logits.grad[0, :3].abs().sum().item(), 0)
        self.assertGreater(logits.grad[0, 3:5].abs().sum().item(), 0)
        self.assertEqual(logits.grad[0, 5:].abs().sum().item(), 0)

    def test_native_bpe_answers_equal_and_no_silent_truncation(self):
        from transformers import AutoTokenizer
        from train import encode_example, collate
        tokenizer = AutoTokenizer.from_pretrained(BASE / "model", local_files_only=True)
        row = json.loads((BASE / "data/train.jsonl").read_text(encoding="utf8").splitlines()[0])
        encoded = [encode_example(tokenizer, row, arm) for arm in ("C0", "C1", "C2", "C3")]
        self.assertTrue(all(e["target_ids"] == encoded[0]["target_ids"] for e in encoded))
        for e in encoded:
            n = len(e["prompt_ids"])
            self.assertEqual(e["labels"][:n], [-100] * n)
        with self.assertRaises(ValueError):
            collate(encoded, tokenizer.pad_token_id, 4, "cpu")
        batch = collate(encoded, tokenizer.pad_token_id, 512, "cpu")
        self.assertTrue((batch["labels"][batch["attention_mask"] == 0] == -100).all())


if __name__ == "__main__":
    unittest.main(verbosity=2)
