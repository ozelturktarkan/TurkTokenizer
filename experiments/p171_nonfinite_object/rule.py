"""Conditional evidence for withholding a local possessive bonus. No labels or scores."""
from experiments.p169_poss_acc_evidence.rules import parse
from experiments.p170_local_genitive.evidence import local_link


def object_frames(registry):
    return {frame["lemma"] for frame in registry["frames"] if frame["active_transitive"]
            and any(role["relation"] == "obj" and "Acc" in role["cases"] for role in frame["roles"])}


def nominal_predicate(key):
    """Only active, third-person nominalizations. Match derivational group boundaries."""
    root, pos, events, final = parse(key)
    if pos != "VERB" or final != "NOUN":
        return None
    chain = list(map(tuple, events))
    for optional in (("ABILITY", "VERB"), ("POLARITY_NEG", "-")):
        if chain[:1] == [optional]:
            chain = chain[1:]
    if chain[:2] == [("PART_DIK", "ADJ"), ("ZERO_NOUN", "NOUN")]:
        kind, tail = "PART_DIK", chain[2:]
    elif chain[:1] in ([("PART_DIK", "NOUN")], [("VN_MA", "NOUN")]):
        kind, tail = chain[0][0], chain[1:]
    else:
        return None
    if not tail or tail[0] not in (("POSS_3_SING", "-"), ("POSS_3_PLUR", "-")):
        return None
    case = tail[1:]
    if case not in ([], [("CASE_ACC", "-")], [("CASE_DAT", "-")],
                    [("CASE_ABL", "-")], [("CASE_LOC", "-")]):
        return None
    if kind == "PART_DIK" and not case:
        return None  # The following noun could be the head of a relative clause.
    return root, tail[0][0], bool(case)


def plural_owner(key):
    root, pos, events, _ = parse(key)
    return ["NUMBER_PL", "-"] in events or (pos == "PRON" and root == "onlar")


def coordinated(words, index, inventories):
    if index < 3 or words[index - 2].casefold() != "ve":
        return False
    return any(parse(k)[1:] == ["CONJ", [], "CONJ"] for k in inventories[index - 2]) and any(
        pos == final and pos in ("NOUN", "PROPN") and not events
        for _, pos, events, final in map(parse, inventories[index - 3]))


def conditional_head(keys):
    return any(root in {"hal", "durum"} and pos == final == "NOUN"
               and events == [["POSS_3_SING", "-"], ["CASE_LOC", "-"]]
               for root, pos, events, final in map(parse, keys))


def inspect(words, index, inventories, pair, transitive):
    """Look at contiguous GEN, paired target, and one verb (or named light verb)."""
    link = local_link(words, index, inventories)
    proposed = bool(link["owner_keys"])
    result = {"local_bonus_before": int(proposed), "local_bonus_after": int(proposed),
              "withheld": False, "witnesses": [], "link_class": link["class"]}
    if not proposed or index + 1 >= len(words):
        return {**result, "reason": "no_owner_or_no_following_word"}
    right = index + 1
    # An intervening word is permitted only as the literal noun of a named compound.
    compound = None
    if words[right] in ("işgal", "tespit") and any(
        parse(key) == [words[right], "NOUN", [], "NOUN"] for key in inventories[right]
    ):
        compound = words[right]
        right += 1
    if right >= len(words) or not words[right].isalpha() or not inventories[right]:
        return {**result, "reason": "no_adjacent_predicate"}
    target_root = parse(pair["acc"])[0]
    for predicate_key in inventories[right]:
        path = nominal_predicate(predicate_key)
        if path is None:
            continue
        root, agreement, has_case = path
        if not has_case and (right + 1 >= len(words) or not conditional_head(inventories[right + 1])):
            continue
        # The existing registry lists simple active verbs. For polysemous geç,
        # license only the reviewed threshold sense, not arbitrary objects.
        if compound:
            if root != "et":
                continue
            frame = compound + " et"
        elif root in transitive:
            frame = root
        elif (root, target_root) == ("geç", "baraj"):
            frame = "baraj geç"
        else:
            continue
        # Do not bridge a different verbal root, finite reading or voice in this slot.
        if any(p != "VERB" or r != root or f == "VERB" or
               any(e.startswith(("PASS", "CAUS", "VOICE_")) for e, _ in ev)
               for r, p, ev, f in map(parse, inventories[right])):
            continue
        for owner_key in link["owner_keys"]:
            if agreement == "POSS_3_PLUR" and not (
                plural_owner(owner_key) or coordinated(words, index, inventories)
            ):
                continue
            result["witnesses"].append({
                "subject_index": index - 1, "subject_key": owner_key, "object_index": index,
                "object_key": pair["acc"], "predicate_index": right, "predicate_key": predicate_key,
                "frame": frame, "compound_index": index + 1 if compound else None,
            })
    if result["witnesses"]:
        result.update(withheld=True, local_bonus_after=0, reason="same_nonfinite_subject_and_object")
    else:
        result["reason"] = "no_matching_active_object_frame_and_agreement"
    return result
