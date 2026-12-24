"""Compare the same validation documents and gold candidate paths across epochs."""
import math
from training_controls.architecture_p21.gate_train import np


def paired_error(current, anchor, counts):
    """Document-clustered standard error of a paired macro-mean CE change."""
    totals = counts.sum(axis=0)
    n = len(counts)
    if n < 2 or np.any(totals == 0):
        raise ValueError("Doğrulama desteği eksik")
    diff = current-anchor
    means = diff.sum(axis=0)/totals
    influence = ((diff-counts*means)/totals).sum(axis=1)/2
    return math.sqrt(n/(n-1)*float(influence @ influence))


def advance(history, anchor_sums, train_loss, val_sums, counts, hits):
    totals = counts.sum(axis=0)
    validation_loss = float((val_sums.sum(axis=0)/totals).mean())
    if not np.isfinite([train_loss,validation_loss]).all():
        raise ValueError("Sonlu olmayan kayıp")
    epoch = len(history)+1
    # Integer numerator of balanced accuracy with a fixed validation population.
    score = int(hits[0])*int(totals[1])+int(hits[1])*int(totals[0])
    previous = history[-1] if history else {}
    anchor_epoch = previous.get("loss_anchor_epoch",epoch)
    reference = history[anchor_epoch-1] if history else None
    se = paired_error(val_sums,anchor_sums,counts) if reference else 0.
    val_delta = validation_loss-reference["validation_loss"] if reference else 0.
    train_gain = reference["train_loss"]-train_loss if reference else 0.
    val_limit = max(2*se,.01*reference["validation_loss"]) if reference else 0.
    risk = bool(reference and train_gain > .005*reference["train_loss"] and val_delta > val_limit)
    streak = previous.get("risk_streak",0)+1 if risk else 0
    best = previous.get("best_epoch")
    improved = best is None or score > history[best-1]["score_numerator"]
    safe = previous.get("safe_epoch")
    safe_improved = not risk and (safe is None or score > history[safe-1]["score_numerator"])
    patience = 0 if improved else previous["no_best"]+1
    new_anchor = reference is None or validation_loss < reference["validation_loss"]
    row = dict(epoch=epoch,train_loss=train_loss,validation_loss=validation_loss,
               balanced_accuracy=float((hits/totals).mean()),score_numerator=score,
               correct_ACC=int(hits[0]),correct_POSS=int(hits[1]),total_ACC=int(totals[0]),total_POSS=int(totals[1]),
               compared_to_epoch=anchor_epoch,train_loss_decrease=train_gain,validation_loss_increase=val_delta,
               document_standard_error=se,required_loss_increase=val_limit,risk=risk,risk_streak=streak,
               loss_anchor_epoch=epoch if new_anchor else anchor_epoch,best_epoch=epoch if improved else best,
               safe_epoch=epoch if safe_improved else safe,no_best=patience,
               stop="OVERFIT_3" if streak>=3 else "NO_BEST_9" if patience>=9 else None)
    return row
