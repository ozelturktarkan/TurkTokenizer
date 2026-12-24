"""A fresh conditional full-path ranker for complete same-root POSS/ACC inventories."""
from functools import lru_cache
import json
from pathlib import Path

from a23.runtime import BoundGate, Scores, Tokenizer, P21Scorer, p21_gate
from candidates_p21 import encodable, encode_path
from path_ranker_p21 import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
POSS, ACC = "POSS_3_SING", "CASE_ACC"
ENDINGS = {POSS, ACC}


@lru_cache(maxsize=32768)
def parse(key):
    root, pos, events, final = json.loads(key)
    return root, pos, tuple(map(tuple, events)), final


def surface(raw):
    return raw.isalpha() and lower(raw[-1]) in "ıiuü"


def scope(keys):
    roots, pairs = set(), {}
    for k in keys:
        root, pos, events, final = parse(k)
        if final != "NOUN" or not events or events[-1][1] != "-" or events[-1][0] not in ENDINGS:
            return False
        # A possessive followed by an accusative is a third interpretation.
        if any(m.startswith(("POSS_", "CASE_")) for m,_ in events[:-1]):
            return False
        roots.add(root)
        pairs.setdefault((pos,events[:-1]),set()).add(events[-1][0])
    return len(roots) == 1 and all(endings == ENDINGS for endings in pairs.values())


def target_id(p, codec, raw):
    """Require an emitted terminal affix; inherited possessives can live in a root ID."""
    if not p or not encodable(p,codec):
        return None
    part = p["parts"][-1]
    if part["kind"] != "AFFIX" or not part["surface"] or part["morpheme_id"] != parse(p["key"])[2][-1][0]:
        return None
    emitted = encode_path(p,codec,raw)[-1]
    if codec.entries[emitted]["key"] != part["key"]:
        raise ValueError("Ek ID sözleşmesi uyuşmuyor")
    return emitted


def reference_id(native, gold, codec, raw):
    ids = {target_id(p,codec,raw) for p in native["paths"] if p["key"] == gold and encodable(p,codec)}
    return ids.pop() if len(ids) == 1 else None


def features(words, i, key):
    root, pos, events, _ = parse(key)
    label = events[-1][0]
    stem = "/".join(m+"."+p for m,p in events[:-1]) or "_"
    local = ["bias", "pos="+pos, "stem="+stem, "root="+root, "form="+lower(words[i])]
    ctx = []
    for direction in (-1,1):
        for dist in range(1,5):
            j = i+direction*dist
            slot = str(direction*dist)
            if j < 0 or j >= len(words) or not words[j].isalpha():
                ctx.append(slot+"=boundary")
                break
            w = lower(words[j])
            ctx.extend((slot+"="+w, slot+"~"+w[-2:], slot+"~"+w[-3:]))
            if direction < 0 and w.endswith(("ın","in","un","ün")):
                ctx.append(slot+"=gen_surface")
            if direction > 0 and w.endswith(("mak","mek")):
                ctx.append(slot+"=inf_surface")
    # The derivational reading can vary even when the terminal ID function agrees.
    local = {"L|"+label+"|"+f for f in local} | {"L|deriv="+pos+"/"+stem}
    return sorted(local), sorted({"C|"+label+"|"+f for f in ctx})


def fit(rows):
    from training_controls.architecture_p21.gate_train import np, minimize
    from scipy.sparse import csr_matrix
    vocab, columns, starts, offsets, targets = {}, [], [0], [], []
    for row in rows:
        offsets.append(len(starts)-1)
        for key in row["keys"]:
            groups = features(row["words"],row["index"],key)
            columns.extend(vocab.setdefault(f,len(vocab)) for group in groups for f in group)
            starts.append(len(columns))
        targets.append(offsets[-1]+row["keys"].index(row["gold_key"]))
    if {parse(r["gold_key"])[2][-1][0] for r in rows} != ENDINGS:
        raise ValueError("Her iki eğitim sınıfı gerekli")
    X = csr_matrix((np.ones(len(columns)),columns,starts),shape=(len(starts)-1,len(vocab)))
    offsets = np.array(offsets)
    sizes = np.diff(np.append(offsets,X.shape[0]))
    penalty = .02
    def objective(weights):
        scores = X @ weights
        peaks = np.maximum.reduceat(scores,offsets)
        ex = np.exp(scores-np.repeat(peaks,sizes))
        sums = np.add.reduceat(ex,offsets)
        loss = np.mean(peaks+np.log(sums)-scores[targets])
        grad = ex/np.repeat(sums,sizes)
        grad[targets] -= 1
        return loss+penalty*(weights@weights)/2, X.T@grad/len(rows)+penalty*weights
    result = minimize(objective,np.zeros(len(vocab)),jac=True,method="L-BFGS-B",options={"maxiter":200})
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError("A3 yakınsamadı "+str(result.message))
    return {"weights":{f:float(result.x[j]) for f,j in vocab.items()},
            "initialization":"zeros","iterations":int(result.nit),"loss":float(result.fun),"l2":penalty}


class Scorer:
    def __init__(self, base, provider, file):
        self.base, self.provider = base, provider
        model = json.loads(file.read_text(encoding="utf8"))
        self.a1_contract_id = base.a1_contract_id
        if model["a1_contract_id"] != self.a1_contract_id or model["code"] != digest(Path(__file__)):
            raise ValueError("A3/A1 sözleşmesi farklı")
        self.weights = model["weights"]
        self.model_id = "P176:"+digest(file)+":"+base.model_id
        self.active = lru_cache(maxsize=16384)(self._active)

    def _active(self, raw):
        if not surface(raw):
            return False
        native = self.provider.candidates(raw)
        return native["search_complete"] and scope({p["key"] for p in native["paths"]})

    def score(self, words, index, keys):
        if not self.active(words[index]):
            return self.base.score(words,index,keys)
        if set(keys) != {p["key"] for p in self.provider.candidates(words[index])["paths"]}:
            raise ValueError("A3 eksik aday kümesi aldı")
        local, context = [], []
        for key in keys:
            left,right = features(words,index,key)
            local.append(sum(self.weights.get(f,0.) for f in left))
            context.append(sum(self.weights.get(f,0.) for f in right))
        return Scores(tuple(a+b for a,b in zip(local,context)),tuple(local),tuple(context))


def load_gate(scorer, file):
    from confidence_p21 import Gate
    model = json.loads(file.read_text(encoding="utf8"))
    if (model["scorer_id"],model["a1_contract_id"]) != (scorer.model_id,scorer.a1_contract_id):
        raise ValueError("P176 A2/A3 kimliği farklı")
    fitted = Gate()
    fitted.model = model
    old = p21_gate(scorer.base)
    class Router:
        def decide(self,raw,decision,search_complete,can_encode):
            gate = fitted if scorer.active(raw) else old
            return gate.decide(raw,decision,search_complete,can_encode)
    return BoundGate(Router(),scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                     model_id="P176-A2:"+digest(file)+":"+old.model_id)


def tokenizer(directory):
    from typed_candidates_p21 import Analyzer
    directory = Path(directory)
    scorer = Scorer(P21Scorer(),Analyzer(),directory/"scorer.json")
    return Tokenizer(scorer,load_gate(scorer,directory/"admission-model.json"))
