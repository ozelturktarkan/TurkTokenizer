"""P178 plus a conservative object-phrase test for recipe instructions."""
from pathlib import Path

from a23.runtime import Scores
from experiments.p176_poss_acc_refit import model as parent
from experiments.p177_document_train.recipe_actions import INGREDIENTS
from path_ranker_p21 import lower
from stable_p21 import ROOT, digest


BASE = Path(__file__).resolve().parent
P178 = ROOT / "experiments/p178_epoch_selector/runs/20261130T001409972001Z"
ACC, POSS = parent.ACC, parent.POSS
PREPARED = {"haşlanmış", "süzülmüş", "rendelenmiş", "doğranmış", "eritilmiş", "soyulmuş"}
CLAUSE_BREAK = {",", ";", ":", ".", "!", "?"}
COMPOUNDS = {
    "suyu": {"tavuk", "et", "kemik", "limon", "sebze"},
    "sosu": {"soya", "domates"},
    "mercimeği": {"su"},
}
ADD_AUX = {"edip", "ederek", "edin", "ediniz", "edelim", "ediyorum", "ediyoruz"}
ACTIONS = {"ekleyip", "ekleyerek", "ekleyin", "ekleyiniz", "ekleyelim",
           "kullanın", "kullanabilirsiniz", "kullanıp", "kullanarak"}


def phrase(words, i, keys):
    """Recognise a positive witness on both sides of a complete, plain noun pair."""
    form = lower(words[i])
    root = INGREDIENTS.get(form)
    if not root or i == 0:
        return None
    left = lower(words[i-1])
    compound = left in COMPOUNDS.get(form, ())
    if not compound:
        if left not in PREPARED or (i > 1 and words[i-2] not in CLAUSE_BREAK):
            return None
    j = i+1
    if j < len(words) and lower(words[j]) in {"da", "de"}:
        j += 1
    right = tuple(lower(w) for w in words[j:j+2])
    if right[:1] == ("ilave",) and len(right) == 2 and right[1] in ADD_AUX:
        verb = " ".join(right)
    elif right and right[0] in ACTIONS:
        verb = right[0]
    else:
        return None
    readings = {parent.parse(k) for k in keys}
    if readings != {(root, "NOUN", ((side, "-"),), "NOUN") for side in (ACC, POSS)}:
        return None
    return dict(kind="compound" if compound else "simple", modifier=left,
                predicate=verb, head=form, root=root)


class Scorer(parent.Scorer):
    def __init__(self, base, provider):
        super().__init__(base, provider, P178/"scorer.json")
        self.parent_id = self.model_id
        # These are the existing P178 weights shared by all plain noun targets.
        # Centre their difference to keep the pair's mean score unchanged.
        priors = {side:sum(self.weights[f"L|{side}|{f}"] for f in ("bias", "pos=NOUN", "stem=_"))
                  for side in (ACC, POSS)}
        mean = (priors[ACC]+priors[POSS])/2
        self.adjustment = {side:mean-prior for side,prior in priors.items()}
        self.model_id = "P179:"+digest(Path(__file__))+":"+digest(
            ROOT/"experiments/p177_document_train/recipe_actions.py")+":"+digest(
            ROOT/"experiments/p177_document_train/sources.py")+":"+self.parent_id

    def score(self, words, index, keys):
        before = super().score(words, index, keys)
        if not self.active(words[index]):
            return before
        proof = phrase(words, index, keys)
        if not proof or proof["kind"] != "simple":
            return before
        delta = [self.adjustment[parent.parse(k)[2][-1][0]] for k in keys]
        return Scores(tuple(v+d for v,d in zip(before.total, delta, strict=True)), before.local,
                      tuple(v+d for v,d in zip(before.context, delta, strict=True)))
