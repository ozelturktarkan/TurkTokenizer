"""Fixed A2 score map: six existing signals, their cross-products and confidence interactions."""
import math
from a23.evidence_p34 import FEATURES as INPUT_FEATURES
from stable_p21 import ROOT, digest

VERSION='P35-BOUNDED-INTERACTIONS-A2-1'
PAIRS=tuple((i,j) for i in range(6) for j in range(i+1,6) if i//2 != j//2)
FEATURES=(tuple(INPUT_FEATURES)
          + tuple(INPUT_FEATURES[i]+'*'+INPUT_FEATURES[j] for i,j in PAIRS)
          + tuple(name+'*base_confidence_signed' for name in INPUT_FEATURES))


def model_id():
    return VERSION+':'+digest(ROOT/'a23/interaction_p35.py')


def sigmoid(z):
    if not math.isfinite(z):
        raise ValueError('P35_NONFINITE_LOGIT')
    return 1.0/(1.0+math.exp(-max(-60.,min(60.,z))))


def design(logit, values):
    if len(values)!=len(INPUT_FEATURES) or not all(math.isfinite(v) and 0<=v<=2.+1e-9 for v in values):
        raise ValueError('P35_INVALID_INPUT_FEATURES')
    if any(values[i]*values[i+1]!=0. for i in (0,2,4)):
        raise ValueError('P35_SUPPORT_CONFLICT_NOT_EXCLUSIVE')
    h=2.*sigmoid(logit)-1.
    return tuple(values)+tuple(values[i]*values[j] for i,j in PAIRS)+tuple(v*h for v in values)


def probability(logit, values, model):
    x=design(logit,values)
    correction=sum(w*v/s for w,v,s in zip(model['weights'],x,model['scales'],strict=True))
    return sigmoid(logit+correction)
