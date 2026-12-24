"""Small sparse CPU logistic auxiliary head; source labels are not clean gold."""
from collections import Counter
import time
from experiments.p157_bare_transfer.policy import features, components


def fit(rows, config, progress):
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.optimize import minimize
    from scipy.special import expit
    start = time.monotonic()
    vectors = [features(r['words'], r['index'], r['root']) for r in rows]
    vocab = sorted(set().union(*vectors))
    columns = {v:i for i,v in enumerate(vocab)}
    rr, cc, vv = [], [], []
    for i, vector in enumerate(vectors):
        for k, v in vector.items():
            rr.append(i); cc.append(columns[k]); vv.append(v)
    x = csr_matrix((vv,(rr,cc)),shape=(len(rows),len(vocab)),dtype=np.float64)
    y = np.asarray([r['label'] for r in rows], dtype=np.float64)
    # Equal class mass; equal document mass inside each class.
    counts = Counter((r['label'], r['document']) for r in rows)
    ndocs = Counter(label for label, doc in counts)
    mass = np.asarray([.5/(ndocs[r['label']]*counts[(r['label'],r['document'])]) for r in rows])
    assert set(y) == {0,1} and abs(float(mass.sum())-1) < 1e-9
    penalty = np.full(len(vocab), config['l2']); penalty[columns['bias']] = 0
    def objective(w):
        z = x@w
        loss = float(mass@(np.logaddexp(0,z)-y*z)+.5*(penalty*w)@w)
        grad = np.asarray(x.T@(mass*(expit(z)-y))).ravel()+penalty*w
        if not np.isfinite(loss) or not np.isfinite(grad).all():
            raise ValueError('P157_NONFINITE_TRAINING')
        return loss, grad
    iterations = []
    def callback(w):
        loss, _ = objective(w)
        iterations.append({'iteration':len(iterations)+1,'loss':loss,'seconds':time.monotonic()-start})
        if len(iterations) % 8 == 0:
            progress('fit_bare_root_head_CPU',step=len(iterations),loss=loss)
    optimum = minimize(objective,np.zeros(len(vocab)),jac=True,method='L-BFGS-B',callback=callback,
                       options={'maxiter':config['optimizer_iterations'],'maxls':20,'ftol':1e-8})
    assert np.isfinite(optimum.x).all()
    if not optimum.success and int(optimum.status) != 1:
        raise ValueError('P157_OPTIMIZER_FAILED:'+str(optimum.message))
    return dict(zip(vocab,optimum.x.tolist())), {'parameters':len(vocab),'iterations':iterations,
        'converged':bool(optimum.success),'message':str(optimum.message),'loss':float(optimum.fun),
        'seconds':time.monotonic()-start,'class_document_counts':dict(ndocs)}


def diagnostic(rows, weights, fit_roots):
    details = []
    for r in rows:
        c = components(weights,r['words'],r['index'],r['root'])
        details.append({k:r[k] for k in ('id','unit','document','raw','root','label')} |
            {'root_seen_in_fit':r['root'] in fit_roots,'components':c,
             'predicted_propn':sum(c.values()) > 0,'correct':int(sum(c.values()) > 0) == r['label']})
    groups = {}
    for label in (0,1):
        for seen in (False,True):
            subset = [r for r in details if r['label']==label and r['root_seen_in_fit']==seen]
            groups[f'label={label};root_seen={seen}'] = {'units':len(subset),'correct':sum(r['correct'] for r in subset),
                'documents':len({r['document'] for r in subset})}
    return {'scope':'SOURCE_LABEL_AUXILIARY_DIAGNOSTIC_NOT_HUMAN_GOLD','groups':groups,'rows':details}
