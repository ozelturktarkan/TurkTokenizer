import collections,hashlib,math,time
from p80_common import dependencies
dependencies()
import numpy as np
from scipy.sparse import csr_matrix
from scipy.special import expit
DIMENSION=2**18
SEEDS=[5601,5602,5603]
STEPS=200
LR=.05
L2=.001
def features(sequences, seed, dimension=DIMENSION):
    assert dimension > 0 and dimension & dimension - 1 == 0
    data, indices, offsets = ([], [], [0])
    for ids in sequences:
        counts = collections.Counter(((i,) for i in ids))
        counts.update(zip(ids, ids[1:]))
        hashed = collections.defaultdict(float)
        for key, frequency in counts.items():
            raw = f'{seed}|{len(key)}|' + ','.join(map(str, key))
            value = int.from_bytes(hashlib.blake2b(raw.encode(), digest_size=8).digest(), 'little')
            column = value % dimension
            sign = 1 if value // dimension & 1 else -1
            hashed[column] += sign * math.log1p(frequency)
        norm = math.sqrt(sum((v * v for v in hashed.values())))
        if norm:
            for column, value in sorted(hashed.items()):
                if value:
                    indices.append(column)
                    data.append(value / norm)
        offsets.append(len(data))
    return csr_matrix((np.array(data, dtype=np.float64), np.array(indices, dtype=np.int32), np.array(offsets, dtype=np.int32)), shape=(len(sequences), dimension))

def loss_gradient(weights, bias, x, labels, l2=L2):
    logits = x @ weights + bias
    residual = expit(logits) - labels
    loss = np.mean(np.logaddexp(0, logits) - labels * logits) + 0.5 * l2 * np.dot(weights, weights)
    return (float(loss), np.asarray(x.T @ residual) / len(labels) + l2 * weights, float(residual.mean()))

def fit(x, labels, steps=STEPS, lr=LR, l2=L2):
    weights = np.zeros(x.shape[1])
    first = np.zeros_like(weights)
    second = np.zeros_like(weights)
    bias = bfirst = bsecond = 0.0
    history = []
    start = time.perf_counter()
    for step in range(1, steps + 1):
        loss, grad, bgrad = loss_gradient(weights, bias, x, labels, l2)
        first *= 0.9
        first += 0.1 * grad
        second *= 0.999
        second += 0.001 * grad * grad
        weights -= lr * (first / (1 - 0.9 ** step)) / (np.sqrt(second / (1 - 0.999 ** step)) + 1e-08)
        bfirst = 0.9 * bfirst + 0.1 * bgrad
        bsecond = 0.999 * bsecond + 0.001 * bgrad * bgrad
        bias -= lr * (bfirst / (1 - 0.9 ** step)) / (math.sqrt(bsecond / (1 - 0.999 ** step)) + 1e-08)
        if step == 1 or step % 20 == 0:
            history.append(dict(step=step, loss_before_update=loss))
    elapsed = time.perf_counter() - start
    final_loss, grad, bgrad = loss_gradient(weights, bias, x, labels, l2)
    return (weights, bias, dict(seconds=elapsed, steps=steps, parameters=x.shape[1] + 1, final_training_loss=final_loss, final_gradient_l2=float(np.linalg.norm(grad)), loss_history=history, sparse_nonzeros=x.nnz, sparse_multiply_add_pairs_per_fit=2 * steps * x.nnz, weights_bytes=weights.nbytes + 8, early_stopping=False))

def metrics(labels, probabilities, weights=None):
    labels = np.asarray(labels, dtype=int)
    probabilities = np.asarray(probabilities)
    predicted = probabilities >= 0.5
    weights = np.ones(len(labels)) if weights is None else np.asarray(weights)
    matrix = np.zeros((2, 2), dtype=float)
    for a in [0, 1]:
        for b in [0, 1]:
            matrix[a, b] = weights[(labels == a) & (predicted == b)].sum()
    f1 = []
    for a in [0, 1]:
        denom = matrix[a].sum() + matrix[:, a].sum()
        f1.append(2 * matrix[a, a] / denom if denom else 0.0)
    p = np.clip(probabilities, 1e-15, 1 - 1e-15)
    return dict(accuracy=float(matrix.trace() / matrix.sum()), macro_f1=float(np.mean(f1)), log_loss=float(np.average(-(labels * np.log(p) + (1 - labels) * np.log(1 - p)), weights=weights)), confusion=matrix.astype(int).tolist(), f1_by_class=f1)

def group_bootstrap(labels, movies, probabilities, repeats=2000, seed=5656):
    films = sorted(set(movies))
    index = {f: i for i, f in enumerate(films)}
    doc_groups = np.array([index[f] for f in movies])
    rng = np.random.default_rng(seed)
    differences = {arm: [] for arm in probabilities if arm != 'p21'}
    for _ in range(repeats):
        count = np.bincount(rng.integers(0, len(films), size=len(films)), minlength=len(films))
        weights = count[doc_groups]
        scores = {arm: np.mean([metrics(labels, p, weights)['macro_f1'] for p in runs]) for arm, runs in probabilities.items()}
        for arm in differences:
            differences[arm].append(float(scores['p21'] - scores[arm]))
    return dict(method='paired movie-cluster percentile bootstrap; mean macro-F1 over all three hash seeds', repeats=repeats, seed=seed, films=len(films), p21_minus={a: dict(low=float(np.quantile(d, 0.025)), high=float(np.quantile(d, 0.975)), bootstrap_mean=float(np.mean(d))) for a, d in differences.items()})
