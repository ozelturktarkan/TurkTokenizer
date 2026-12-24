"""Inference-only features and finite arithmetic for the P6 emission gate."""
import math
from training_controls.confidence_p4.features import signals, design

FEATURE_VERSION = 'P6-EMISSION-FEATURES-1'
TARGET = 'native_features'


def feature_map(output, index):
    result = design(signals(output, index), 'head_score')
    token = output['tokens'][index]
    native = token['context_decision']['preferred_analysis']
    view = token['lexical_decision']['preferred_view']
    result['native_view_lemma_equal'] = float(native['lemma'] == view['lemma'])
    result['native_view_pos_equal'] = float(native['output_pos'] == view['output_pos'])
    common = native['features'].keys() & view['features'].keys()
    result['shared_feature_count'] = math.log1p(len(common))
    result['shared_feature_disagreement'] = math.log1p(sum(
        native['features'][key] != view['features'][key] for key in common))
    result['derivation_length'] = math.log1p(len(native.get('derivation_key') or []))
    if any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in result.values()):
        raise ValueError('NONFINITE_GATE_FEATURE')
    return result


def sigmoid(value):
    if not math.isfinite(value):
        raise ValueError('NONFINITE_GATE_LOGIT')
    if value >= 0:
        return 1. / (1. + math.exp(-value))
    e = math.exp(value)
    return e / (1. + e)


def logit(model, features):
    schema = model['schema']
    values = [(float(features.get(k, 0.)) - mean) / sd
              for k, mean, sd in zip(schema['keys'], schema['mean'], schema['sd'], strict=True)]
    return model['weights'][0] + math.fsum(
        w * x for w, x in zip(model['weights'][1:], values, strict=True))


def probability(model, features):
    calibration = model['calibration']
    return sigmoid(calibration['intercept'] + calibration['slope'] * logit(model, features))
