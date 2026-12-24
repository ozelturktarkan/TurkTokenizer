"""Attach new titles locally. The target's own case is never observed."""
from experiments.p208_context_signals.lexicon import NON_PERSON, lower
from experiments.p208_context_signals.signals import bare_title
from experiments.p218_person_alias import rules as prior


NEW_TITLES = (("divan", "başkanı"), ("milletvekili",), ("grup", "başkanı"))
TITLE_WORDS = {word for title in (*prior.TITLES, *NEW_TITLES) for word in title}


def surname_link(left):
    if not left or not bare_title(left[-1]) or lower(left[-1]) in NON_PERSON:
        return None
    prefix = tuple(lower(word) for word in left[-3:-1])
    for title in NEW_TITLES:
        if prefix[-len(title):] == title:
            return dict(title=" ".join(title), peer=left[-1], position="soyadı")
    return None


def person_link(left, right):
    old = prior.person_link(left, right)
    new = surname_link(left)
    if old and new and old != new:
        return None
    return old or new


def other_pairs(left, right):
    # Use the same title-to-surname relation to locate a title elsewhere in
    # the sentence. Keep this diagnostic out of the target decision.
    tokens = (*left, "□", *right)
    pairs = []
    for index, token in enumerate(tokens):
        if bare_title(token) and lower(token) not in NON_PERSON:
            link = surname_link(tokens[max(0, index-3):index])
            if link:
                pairs.append(dict(title=link["title"], first=link["peer"], surname=token))
    return pairs


def mask_titles(tokens):
    return tuple("□" if lower(word) in TITLE_WORDS else word for word in tokens)
