"""Local, read-only proposals over existing ROOT_NAME candidates."""
from experiments.p208_context_signals.lexicon import NON_PERSON, lower
from experiments.p208_context_signals.signals import bare_title
from morphology_p21 import make_path


ACTIVE = frozenset(("yılmaz", "doğan"))
CONTROL = "hakan"
# Require the whole title immediately before the name pair.
TITLES = (("genelkurmay", "başkanı"), ("genel", "müdürü"), ("kaynakçı",))


def person_link(left, right):
    def attached(prefix, peer, position):
        if not bare_title(peer) or lower(peer) in NON_PERSON:
            return None
        tail = tuple(map(lower, prefix[-2:]))
        for title in TITLES:
            if tail[-len(title):] == title:
                return dict(title=" ".join(title), peer=peer, position=position)
        return None

    links = []
    if left:
        links.append(attached(left[:-1], left[-1], "soyadı"))
    if right:
        links.append(attached(left, right[0], "ön ad"))
    matches = [link for link in links if link]
    return matches[0] if len(matches) == 1 else None


def propose(word, link, paths, complete):
    if word not in ACTIVE or not link or not complete:
        return []
    key = make_path(word, "PROPN", [], "PROPN")["key"]
    ids = paths.get(key, [])
    if len(ids) == 1 and len(ids[0]) == 1:
        return ids[0]
    return []
