"""Veto only the local person witness in front of a contiguous proper-name head."""
from itertools import islice

from experiments.p208_context_signals.lexicon import lower
from experiments.p208_context_signals.signals import TOKEN


# The final word already includes third-person possessive morphology.
# Each entry licenses the bare compound head and its ordinary case forms.
HEADS = (
    ("üniversitesi",),
    ("köprüsü",),
    ("kültür", "merkezi"),
    ("güzel", "sanatlar", "üniversitesi"),
)


def head_forms(base):
    high = base[-1]
    low = "a" if high in "ıu" else "e"
    endings = ("n" + high, "n" + low, "nd" + low, "nd" + low + "n",
               "n" + high + "n", "yl" + low)
    return {base} | {base + separator + ending for ending in endings for separator in ("", "'")}


FORMS = {head[-1]: head_forms(head[-1]) for head in HEADS}


def institution_head(text, end):
    # Consume tokens directly after the surname. Punctuation or a new line breaks the phrase.
    words = []
    for match in islice(TOKEN.finditer(text, end), 3):
        gap = text[end:match.start()]
        if not gap or not all(char in " \t\u00a0" for char in gap) or not match[0][0].isupper():
            break
        words.append(match[0])
        end = match.end()
    normal = [lower(w).replace("’", "'") for w in words]
    for head in HEADS:
        n = len(head)
        if len(words) >= n and tuple(normal[:n-1]) == head[:-1] and normal[n-1] in FORMS[head[-1]]:
            return " ".join(words[:n])
    return None


def guard(person, text, end):
    head = institution_head(text, end) if person else None
    return person and head is None, head
