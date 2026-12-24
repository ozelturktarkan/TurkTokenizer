"""TRAIN-document deletion stability, a heuristic, not a confidence interval."""
from a23.chain_p27 import np, PRIOR, SMOOTHING, CLIP


def pair_matrix(model, vocabulary):
    index = {s:i for i,s in enumerate(vocabulary)}
    counts = np.zeros((len(vocabulary)+1, len(vocabulary)+1), dtype=np.float64)
    for a, bs in model['pairs'].items():
        for b, n in bs.items():
            counts[index[a], index[b]] = n
    return counts


def potentials(counts):
    if counts.ndim != 2 or counts.shape[0] != counts.shape[1] or not np.isfinite(counts).all() or (counts < 0).any():
        raise ValueError('P30_INVALID_COUNTS')
    prior = (counts.sum(axis=0)+PRIOR)/(counts.sum()+PRIOR*counts.shape[0])
    left = counts.sum(axis=1)
    conditional = (counts+SMOOTHING*prior[None,:])/(left[:,None]+SMOOTHING)
    result = np.clip(np.log(conditional/prior[None,:]), -CLIP, CLIP)
    # With no observations the conditional equals the prior analytically.
    # Avoid a spurious 2e-16 signed association from multiply/divide roundoff.
    result[left == 0, :] = 0.
    return result


def stable_potentials(counts, documents):
    original = potentials(counts)
    low = original.copy(); high = original.copy(); reconstructed = np.zeros_like(counts)
    number = 0
    for part in documents:
        if part.shape != counts.shape or not np.isfinite(part).all() or (part < 0).any() or (part > counts).any():
            raise ValueError('P30_INVALID_DOCUMENT_COUNTS')
        without = potentials(counts-part)
        np.minimum(low, without, out=low); np.maximum(high, without, out=high)
        reconstructed += part; number += 1
    if not number or not np.array_equal(reconstructed, counts):
        raise ValueError('P30_DOCUMENT_COUNTS_NOT_EXHAUSTIVE')
    stable = np.where(original >= 0, np.maximum(0., low), np.minimum(0., high))
    assert (np.abs(stable) <= np.abs(original)).all() and (stable*original >= 0).all()
    return original, stable


class TableCompatibility:
    def __init__(self, vocabulary, table):
        self.index = {s:i for i,s in enumerate(vocabulary)}; self.unseen = len(vocabulary)
        self.table = np.asarray(table, dtype=np.float64).copy()
        if len(self.index) != len(vocabulary) or self.table.shape != (self.unseen+1, self.unseen+1) or not np.isfinite(self.table).all() or (np.abs(self.table) > CLIP).any():
            raise ValueError('P30_INVALID_TABLE')
        self.table.flags.writeable = False

    def value(self, left, right):
        if left is None or right is None:
            return 0.0
        return float(self.table[self.index.get(left,self.unseen), self.index.get(right,self.unseen)])
