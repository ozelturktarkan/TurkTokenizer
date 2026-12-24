"""One external observation for the bare noun in the two attested ticket forms."""
from copy import copy

from a23.runtime import BoundGate
from candidates_p21 import encodable, encode_path
from confidence_p21 import Gate
from experiments.p222_external_witness.gate import add_frequency
from experiments.p235_parenthetical_draw.model import NOUN

RAW = "çekiliş"
IDS = [140315]
MARK = "p238_ticket_compound"


def compound(words, index):
    return (0 <= index < len(words) - 1 and words[index] == RAW
            and words[index + 1] in ("biletini", "biletleri"))


class ContextRanker:
    """Pass the local relation to A2 without changing any candidate or score."""

    def __init__(self, parent):
        self.parent = parent

    def choose(self, words, index, paths, codec):
        decision = self.parent.choose(words, index, paths, codec)
        if decision and compound(words, index):
            path = decision["path"]
            if path["key"] == NOUN and encodable(path, codec) and encode_path(path, codec, RAW) == IDS:
                return dict(decision, **{MARK: True})
        return decision


class TicketGate(Gate):
    def __init__(self, parent, config, frequencies, donor):
        self.parent = parent
        self.model = config
        self.donor = donor
        self.frequencies = (add_frequency(frequencies, donor["raw"], donor["key"]) if donor else frequencies)

    def decide(self, raw, decision, done, can):
        prior = self.parent.decide(raw, decision, done, can)
        if (not self.donor or not decision or not decision.get(MARK) or raw != RAW
                or decision["path"]["key"] != NOUN or prior["accepted"]
                or prior["reason"] not in ("P236_BPE", "P237_BPE")):
            return prior
        if prior["threshold"] != self.model["threshold"]:
            raise ValueError("A2 eşikleri farklı")
        result = super().decide(raw, decision, done, can)
        if result["risk_score"] is not None:
            result["reason"] = "P238_ACCEPT" if result["accepted"] else "P238_BPE"
            result["donor_document"] = self.donor["document"]
            result["score_without_donor"] = prior["risk_score"]
        return result


def overlay(parent, config, frequencies, donor, identity):
    child = copy(parent)
    child.ranker = ContextRanker(parent.ranker)
    child.gate = BoundGate(TicketGate(parent.gate, config, frequencies, donor),
                           scorer_id=parent.scorer.model_id, a1_contract_id=parent.a1_contract_id,
                           model_id=identity)
    return child
