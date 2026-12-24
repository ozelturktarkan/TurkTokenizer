"""P176 conditional NLL and L2, with a chunked sparse matrix for 16 GiB systems."""
from array import array
from pathlib import Path
import tempfile

from experiments.p176_poss_acc_refit.model import ENDINGS, features, parse


def fit(rows,directory,tick,chunk_size=8192,class_weights=None):
    from training_controls.architecture_p21.gate_train import np, minimize
    from scipy.sparse import csr_matrix
    vocab,classes = {},set()
    total = evaluations = 0
    total_weight = 0.
    with tempfile.TemporaryDirectory(dir=directory,prefix="A3-matrix-") as temp:
        blocks = []
        iterator = iter(rows)
        from itertools import islice
        while chunk := list(islice(iterator,chunk_size)):
            columns,ptr,offsets,targets = array("i"),[0],[],[]
            masses=[]
            for r in chunk:
                offsets.append(len(ptr)-1)
                targets.append(offsets[-1]+r["keys"].index(r["gold_key"]))
                side=parse(r["gold_key"])[2][-1][0]
                classes.add(side)
                masses.append(1. if class_weights is None else class_weights[side])
                for key in r["keys"]:
                    for group in features(r["words"],r["index"],key):
                        columns.extend(vocab.setdefault(f,len(vocab)) for f in group)
                    ptr.append(len(columns))
            path = Path(temp)/f"{len(blocks):06d}.npz"
            np.savez(path,columns=np.frombuffer(columns,np.int32),ptr=np.asarray(ptr,np.int32),
                     offsets=np.asarray(offsets,np.int32),targets=np.asarray(targets,np.int32),masses=np.asarray(masses))
            blocks.append(path)
            total += len(chunk)
            total_weight += sum(masses)
            if len(blocks)%10==0:
                tick("A3 özellik matrisi",examples=total)
        if classes!=ENDINGS:
            raise ValueError("İki eğitim işlevi gerekli")
        def objective(weights):
            nonlocal evaluations
            loss = 0.
            gradient = np.zeros_like(weights)
            for path in blocks:
                with np.load(path,allow_pickle=False) as b:
                    columns,ptr,offsets,targets,masses = (b[k] for k in ("columns","ptr","offsets","targets","masses"))
                matrix = csr_matrix((np.ones(len(columns)),columns,ptr),shape=(len(ptr)-1,len(vocab)))
                scores = matrix @ weights
                sizes = np.diff(np.append(offsets,len(scores)))
                peaks = np.maximum.reduceat(scores,offsets)
                values = np.exp(scores-np.repeat(peaks,sizes))
                sums = np.add.reduceat(values,offsets)
                loss += masses @ (peaks+np.log(sums)-scores[targets])
                residual = values/np.repeat(sums,sizes)
                residual[targets] -= 1
                residual *= np.repeat(masses,sizes)
                gradient += matrix.T @ residual
            evaluations += 1
            if evaluations==1 or evaluations%5==0:
                tick("A3 optimizasyonu",objective_evaluations=evaluations)
            return loss/total_weight+.02*(weights@weights)/2,gradient/total_weight+.02*weights
        result = minimize(objective,np.zeros(len(vocab)),jac=True,method="L-BFGS-B",options={"maxiter":200})
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError("A3 yakınsamadı "+str(result.message))
    return dict(weights={f:float(result.x[i]) for f,i in vocab.items()},iterations=int(result.nit),
                initialization="zeros",loss=float(result.fun),l2=.02,examples=total,class_weights=class_weights)
