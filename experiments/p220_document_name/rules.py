"""Forward, document-local transfer of a title witness. Inputs are text only."""
from dataclasses import dataclass, field

from experiments.p208_context_signals.lexicon import lower
from experiments.p208_context_signals.signals import bare_title
from experiments.p219_title_attachment.rules import person_link


ORG_HEADS = {"vakfı", "holding", "derneği", "bankası"}


def stem(raw):
    return raw.replace("’", "'").split("'", 1)[0]


def pair_at(tokens, i):
    if i < 1 or not bare_title(tokens[i - 1]) or not stem(tokens[i]).isalpha():
        return None
    return lower(tokens[i - 1]), lower(stem(tokens[i]))


def institution(tokens, i):
    return i + 1 < len(tokens) and lower(stem(tokens[i + 1])) in ORG_HEADS


@dataclass
class Memory:
    document: str
    witnesses: dict = field(default_factory=dict)

    def observe(self, tokens, i, sentence):
        pair = pair_at(tokens, i)
        if not pair or not bare_title(stem(tokens[i])) or institution(tokens, i):
            return
        link = person_link(tokens[max(0, i - 3):i], ())
        if link and link["position"] == "soyadı":
            self.witnesses[pair] = dict(document=self.document, sentence=sentence,
                                         token=i, title=link["title"], pair=list(pair))

    def compare(self, tokens, i):
        pair = pair_at(tokens, i)
        exact = self.witnesses.get(pair)
        surname = lower(stem(tokens[i]))
        weaker = [w for (_, last), w in self.witnesses.items() if last == surname]
        head = tokens[i + 1] if institution(tokens, i) else None
        return dict(pair=list(pair) if pair else None, witness=exact, organization_head=head,
                    transfer=bool(exact and not head), without_org_guard=bool(exact),
                    surname_only=[w for w in weaker if not head])
