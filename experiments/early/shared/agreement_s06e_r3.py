"""Conservative compatibility for bound relation hypotheses, never candidate deletion.

Person/possessor person are separate; lexical plurality of biz/siz is not
overwritten by an analyzer's nominal Number=Sing default. Third-person number
agreement is deliberately not required. These are scoped grammar hypotheses,
not calibrated semantic facts or a complete coordination analysis.
"""
from r5.legacy_context import lower, PERSON
from r5.relations import HARD, COORD


def referent(a):
    f = a['features']
    if f.get('VerbForm') == 'Fin':
        return None
    lemma = lower(a['lemma'])
    if a['output_pos'] == 'PRON':
        # A pronominalized base (bizimki etc.) is not the personal pronoun
        # itself; its possessor must not become the referent's person.
        derived = any(m.startswith('REL_KI') for m in a['morpheme_ids'])
        if lemma in PERSON and not derived and not f.get('Person[psor]'):
            person, number = PERSON[lemma]
            return person, 'Plur' if f.get('Number') == 'Plur' else number
        return '3', f.get('Number')
    if a['output_pos'] in {'NOUN', 'PROPN'}:
        return '3', f.get('Number')
    return None


def uncertain_scope(tokens, indices):
    if not indices:
        return False
    # Inspect the surrounding orthographic sentence, including conjunctions
    # omitted by a heuristic clause split. We cannot resolve coordinated
    # person or agreement carried by a separate question particle here.
    start, end = min(indices), max(indices)
    while start > 0 and tokens[start-1]['raw'] not in HARD:
        start -= 1
    while end+1 < len(tokens) and tokens[end+1]['raw'] not in HARD:
        end += 1
    for t in tokens[start:end+1]:
        if t['raw'] in {',', '(', ')'} or lower(t['raw']) in COORD:
            return True
        if any(a['output_pos'] in {'CCONJ', 'PART'} for a in t['analysis']['analyses']):
            return True
    return False


def subject_compatible(subject, predicate, nominal, uncertain=False):
    if uncertain:
        return True
    # Inclusive nominal subjects/appositions need a richer parser. Only
    # pronoun-headed subjects receive this additional constraint in R3.
    if subject['output_pos'] != 'PRON':
        return True
    source = referent(subject)
    if source is None:
        return True
    f = predicate['features']
    person = f.get('Person')
    if person is None and nominal and f.get('VerbForm') != 'Fin':
        person = '3'  # bare present nominal predicate's zero agreement
    if person is not None and source[0] != person:
        return False
    if person in {'1', '2'} and source[1] and f.get('Number'):
        return source[1] == f['Number']
    return True


def possessor_compatible(owner, head, uncertain=False):
    if uncertain:
        return True
    source = referent(owner)
    target = head['features'].get('Person[psor]')
    # Keep Number[psor] alternatives, including third-person syncretism and
    # polite second-person morphology. Person equality is sufficient here.
    return source is None or target is None or source[0] == target
