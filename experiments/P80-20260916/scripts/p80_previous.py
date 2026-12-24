from p80_native import *
from collections.abc import Mapping
import copy

class NativeLookup(Mapping):

    def __init__(self, c, reference):
        self.c, self.reference = (c, reference)

    def __len__(self):
        return len(self.reference)

    def __iter__(self):
        return iter(self.reference)

    def __getitem__(self, pair):
        hash(pair)
        if not isinstance(pair, tuple) or len(pair) != 2 or pair[0] not in ('ROOT', 'AFFIX') or (not isinstance(pair[1], str)):
            raise KeyError(pair)
        try:
            actual = self.c.morph_lookup([pair[0] + '\x00' + pair[1]])[0]
        except UnicodeEncodeError:
            raise KeyError(pair) from None
        if actual is None:
            raise KeyError(pair)
        return actual

class NativeCodec:

    def __init__(self, c, reference):
        self.c, self.reference = (c, reference)
        self.ranges = copy.deepcopy(reference.ranges)
        self.entries = range(len(reference.entries))
        self.lookup = NativeLookup(c, reference.lookup)

    def encode_bytes(self, raw):
        if not isinstance(raw, bytes):
            raise TypeError('ByteBPE expects bytes')
        actual = self.c.bpe([raw])[0]
        return actual

    def decode_bytes(self, ids):
        if any((type(i) is not int or not 8 <= i < len(self.entries) for i in ids)):
            raise ValueError('UNKNOWN_OR_RESERVED_TOKEN_ID')
        rows = list(ids)
        actual = self.c.decode_bytes(rows)
        return actual

    def decode(self, ids):
        return self.decode_bytes(ids).decode('utf-8')

def install_previous(m, c):
    import pipeline_p21, s06e_p21, stable_p21
    from optimized_p68 import clone
    from candidates_p21 import encodable as original_encodable, encode_path as original_encode_path
    from boundary_p21 import boundaries as original_boundaries
    from context_p21 import prepare_text as original_prepare
    from s06e_r4bpe import protected_spans as original_protected
    engine = m._engine
    ranker = engine.ranker
    gate = engine.gate
    reference_codec = engine.codec
    old_choose = ranker.choose
    old_gate = gate.decide
    old_analyze = engine.analyze_sentence
    gate_scope = m._p68_scopes[2]
    counter = dict(rank_decisions=0, gate_decisions=0, a2_feature_values=0, a2_logits=0, encodable=0, encode_path=0, boundary_units=0, plans=0, plan_units=0, plan_words=0, protected_regions=0)

    def choose(words, index, paths, codec=None):
        actual, scores = c.rank(words, index, paths, reference_codec if codec else None)
        ranker._evidence_scores = scores
        counter['rank_decisions'] += 1
        return actual

    def decide(raw, d, complete, can_encode):
        actual, details = c.gate(raw, d, complete, can_encode)
        counter['gate_decisions'] += 1
        return actual

    def encodable(path, codec):
        actual = c.encodable([path])[0]
        counter['encodable'] += 1
        return actual

    def encode_path(path, codec, raw):
        actual = c.encode_path(path, raw)
        counter['encode_path'] += 1
        return actual
    latest = [None, None]

    def prepare_text(text):
        actual = c.plans([text])[0]
        plan = actual['plan']
        latest[:] = [plan, actual['boundary']]
        counter['plans'] += 1
        counter['plan_units'] += len(plan.units)
        counter['plan_words'] += sum(map(len, plan.groups))
        counter['protected_regions'] += len(actual['protected'])
        return plan

    def boundaries(plan):
        assert latest[0] is plan
        actual = latest[1]
        counter['boundary_units'] += len(actual)
        return actual
    scope = dict(pipeline_p21.__dict__, encodable=encodable, encode_path=encode_path, boundaries=boundaries)
    propose = clone(pipeline_p21.propose, scope)
    emit = clone(pipeline_p21.emit, scope)
    analyze = clone(s06e_p21.Tokenizer.analyze_sentence, dict(s06e_p21.__dict__, propose=propose, emit=emit, prepare_text=prepare_text))
    lock = read(SOURCE / 'releases/p21-stable/lock.json')

    def stable_analyze(text):
        r = analyze(engine, text)
        r.update(tokenizer_version=stable_p21.VERSION, production_selected=True, release_channel='stable', selection_basis='USER_PINNED_P21', a1_contract_id=lock['a1_contract_id'])
        return r
    native_codec = NativeCodec(c, reference_codec)
    ranker.choose = choose
    gate.decide = decide
    engine.codec = native_codec
    engine.analyze_sentence = stable_analyze

    def restore():
        ranker.choose = old_choose
        gate.decide = old_gate
        engine.codec = reference_codec
        engine.analyze_sentence = old_analyze
    return (restore, counter)
from collections.abc import Sequence
import ast, inspect, textwrap, operator
from types import MethodType

class NativeMap(Mapping):

    def __init__(self, c, kind, reference):
        self.c, self.kind, self.reference = (c, kind, reference)

    def __len__(self):
        return len(self.reference)

    def __iter__(self):
        return iter(self.reference)

    def __getitem__(self, key):
        hash(key)
        if type(key) is not str:
            raise KeyError(key)
        try:
            actual = self.c.lex_lookup(self.kind, [key])[0]
        except UnicodeEncodeError:
            raise KeyError(key) from None
        if actual is None:
            raise KeyError(key)
        return actual

class NativeEntries(Sequence):

    def __init__(self, c, reference):
        self.c, self.reference = (c, reference)

    def __len__(self):
        return len(self.reference)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(len(self)))]
        index = operator.index(index)
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError(index)
        actual = self.c.lex_lookup(0, [str(index)])[0]
        return actual

def install_lexical(m, c):
    restore_previous, counter = install_previous(m, c)
    p = m._provider._provider
    reference = copy.copy(p)
    old_lex = p.lexicon
    old_replay = p.replay_lexemes
    old_names = p.name_readings
    original = p.analyze
    had_analyze = 'analyze' in p.__dict__
    native_lex = copy.copy(old_lex)
    native_lex.entries = NativeEntries(c, old_lex.entries)
    native_lex.by_stem = NativeMap(c, 1, old_lex.by_stem)
    native_lex.seed_index = NativeMap(c, 2, old_lex.seed_index)
    p.lexicon = native_lex
    p.replay_lexemes = NativeMap(c, 3, old_replay)
    p.name_readings = NativeMap(c, 4, old_names)
    counter.update(a1_seed_queries=0, a1_seed_entries=0, a1_allowed_entries=0)

    def seeds(target, raw, quote):
        count, actual, flags = c.lex_seeds([(target, raw, quote)])[0]
        counter['a1_seed_queries'] += 1
        counter['a1_seed_entries'] += len(actual)
        counter['a1_allowed_entries'] += sum(flags)
        return [e for e, allowed in zip(actual, flags) if allowed]
    tree = ast.parse(textwrap.dedent(inspect.getsource(original.__func__)))
    n_seed = n_allowed = 0
    expected = ast.parse('seeds=self.lexicon.seeds(target)+[e for stem,entries in self.bound_seeds.items() if target.startswith(stem) for e in entries]').body[0]
    guard = ast.parse('if not self._entry_allowed(e,raw,apostrophe):continue').body[0]

    class Transform(ast.NodeTransformer):

        def visit_Assign(self, node):
            nonlocal n_seed
            if ast.dump(node) == ast.dump(expected):
                n_seed += 1
                return ast.copy_location(ast.parse('seeds=_p76_seeds(target,raw,apostrophe)').body[0], node)
            return self.generic_visit(node)

        def visit_If(self, node):
            nonlocal n_allowed
            if ast.dump(node) == ast.dump(guard):
                n_allowed += 1
                return None
            return self.generic_visit(node)
    tree = Transform().visit(tree)
    assert (n_seed, n_allowed) == (1, 1)
    ast.fix_missing_locations(tree)
    scope = dict(original.__func__.__globals__, _p76_seeds=seeds)
    exec(compile(tree, '<p76-native-lexical-entry>', 'exec'), scope)
    p.analyze = MethodType(scope['analyze'], p)
    m.clear_caches()

    def restore():
        p.lexicon = old_lex
        p.replay_lexemes = old_replay
        p.name_readings = old_names
        if had_analyze:
            p.analyze = original
        else:
            del p.analyze
        restore_previous()
    return (restore, counter)
