"""One fixed score rule; no words, references, record IDs or learned parameters."""
import json

VERSION = 'P166-TWO-BARE-ADJ-NOUN-LOCAL-CONFLICT-1'


def pair_indices(keys):
    if len(keys) != 2 or len(set(keys)) != 2:
        return None
    parsed = [json.loads(k) for k in keys]
    if any(len(p) != 4 or p[2] != [] or p[1] != p[3] for p in parsed):
        return None
    if parsed[0][0] != parsed[1][0] or {p[1] for p in parsed} != {'ADJ', 'NOUN'}:
        return None
    return next(i for i, p in enumerate(parsed) if p[1] == 'ADJ'), next(i for i, p in enumerate(parsed) if p[1] == 'NOUN')


def apply(keys, total, local, context):
    """Return vectors and activation flag; preserve every value outside scope."""
    assert len(keys) == len(total) == len(local) == len(context)
    pair = pair_indices(keys)
    if pair is not None:
        adj, noun = pair
        if total[noun] > total[adj] and local[adj] > local[noun]:
            return (tuple(local), tuple(local), (0.0, 0.0)), True
    return (total, local, context), False


def possibly_active(decision):
    """Necessary conditions from frozen P21 logs; not a substitute for pair check."""
    if not decision or decision['candidate_paths'] != 2:
        return False
    root, pos, events, final = json.loads(decision['path']['key'])
    return (pos == final == 'NOUN' and events == []
            and decision['context_evidence']['features']['ev_local_margin'] < 0)
