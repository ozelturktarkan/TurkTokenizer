"""Pure, independently testable two-counter epoch policy; no torch or data IO."""
import math


class Stopper:
    def __init__(self, config):
        self.config = config
        self.best = None
        self.safe_best = None
        self.bad_epochs = 0
        self.risk_epochs = 0
        self.last_epoch = 0

    def better(self, row, old):
        return old is None or row['correct'] > old['correct'] or (
            row['correct'] == old['correct'] and
            row['validation_loss'] < old['validation_loss'] - self.config['loss_min_delta'])

    def update(self, epoch, train_loss, validation_loss, correct, units):
        if epoch != self.last_epoch + 1:
            raise ValueError('P162_NONCONSECUTIVE_EPOCH')
        if not all(math.isfinite(x) and x >= 0 for x in (train_loss, validation_loss)):
            raise ValueError('P162_NONFINITE_OR_NEGATIVE_LOSS')
        if units <= 0 or not 0 <= correct <= units:
            raise ValueError('P162_INVALID_VALIDATION_METRIC')
        if self.best is not None and units != self.best['units']:
            raise ValueError('P162_VALIDATION_DENOMINATOR_CHANGED')
        ratio = validation_loss / max(train_loss, self.config['ratio_epsilon'])
        row = {'epoch': epoch, 'train_loss': train_loss, 'validation_loss': validation_loss,
               'correct': correct, 'units': units, 'ratio': ratio}
        improved = self.better(row, self.best)
        if improved:
            self.best = dict(row)
            self.bad_epochs = 0
        else:
            self.bad_epochs += 1
        risky = ratio > self.config['ratio_threshold']
        self.risk_epochs = self.risk_epochs + 1 if risky else 0
        safe_improved = not risky and self.better(row, self.safe_best)
        if safe_improved:
            self.safe_best = dict(row)
        # The ratio joker takes priority even if this epoch produced a new best.
        reason = 'RATIO_3' if self.risk_epochs >= self.config['ratio_patience'] else (
            'NO_BEST_9' if self.bad_epochs >= self.config['patience'] else None)
        self.last_epoch = epoch
        return {**row, 'new_best': improved, 'new_safe_best': safe_improved,
                'no_best_epochs': self.bad_epochs, 'ratio_epochs': self.risk_epochs,
                'stop_reason': reason}

    def selected(self, reason):
        # At an external budget limit prefer the previously safe record too.
        safe = reason in ('RATIO_3', 'TRAIN_TIME_LIMIT', 'PROFILE_EPOCH_LIMIT', 'MAX_EPOCHS')
        row = self.safe_best if safe else self.best
        if row is None:
            raise ValueError('P162_NO_SAFE_BEST; no A2/deployment artifact will be produced')
        return ('safe-best.pt' if safe else 'best.pt'), dict(row)
