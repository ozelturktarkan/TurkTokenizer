"""Four read-only variants of the P171 local possessive-bonus veto."""
from experiments.p169_poss_acc_evidence.rules import parse
from experiments.p170_local_genitive.evidence import local_link
from experiments.p171_nonfinite_object.rule import (
    conditional_head, coordinated, inspect, nominal_predicate, plural_owner,
)

ARMS = {"P171": (False, False), "cerceve": (True, False),
        "baglac": (False, True), "birlikte": (True, True)}


def compare(words, index, keys, pair, frames):
    baseline = inspect(words, index, keys, pair, frames)
    expanded = frames | {"karşıla"} if parse(pair["acc"])[0] == "talep" else frames
    frame_only = inspect(words, index, keys, pair, expanded)
    head = index + 1
    particle = head + 1
    paths = keys[head] if head < len(words) and words[head].isalpha() else []
    readings = list(map(parse, paths))
    marker = particle < len(words) and words[particle] in ("da", "de")
    definite_marker = marker and bool(keys[particle]) and all(
        parse(k) == [words[particle], "CONJ", [], "CONJ"] for k in keys[particle])
    owners = local_link(words, index, keys)["owner_keys"]
    checks = []
    for key in paths:
        nominal = nominal_predicate(key)
        if nominal is None:
            continue
        root, agr, cased = nominal
        # Apply the existing full-inventory predicate guard to the actual paths.
        competing = [k for k, (r, p, ev, f) in zip(paths, readings)
                     if p != "VERB" or r != root or f == "VERB" or
                     any(e.startswith(("PASS", "CAUS", "VOICE_")) for e, _ in ev)]
        eligible_owners = [o for o in owners if agr == "POSS_3_SING" or
                           plural_owner(o) or coordinated(words, index, keys)]
        checks.append({"key": key, "root": root, "bare_vn_ma": not cased,
                       "original_ending_ok": cased or (particle < len(words) and conditional_head(keys[particle])),
                       "old_frame": root in frames, "new_frame": root in expanded,
                       "competing_keys": competing, "agreeing_owner_keys": eligible_owners})
    arms = {}
    for name, (add_frame, add_particle) in ARMS.items():
        inherited = frame_only if add_frame else baseline
        witnesses = list(inherited["witnesses"])
        if add_particle and definite_marker and not witnesses:
            for c in checks:
                if (not c["bare_vn_ma"] or c["competing_keys"] or
                    not c["new_frame" if add_frame else "old_frame"]):
                    continue
                for owner in c["agreeing_owner_keys"]:
                    witnesses.append({"subject_index": index - 1, "subject_key": owner,
                                      "object_index": index, "object_key": pair["acc"],
                                      "predicate_index": head, "predicate_key": c["key"],
                                      "frame": c["root"], "compound_index": None,
                                      "particle_index": particle})
        arms[name] = {"withheld": bool(witnesses), "witnesses": witnesses,
                      "bonus_after": 0 if witnesses else baseline["local_bonus_before"]}
    return {"bonus_before": baseline["local_bonus_before"], "arms": arms,
            "particle": words[particle] if marker else None, "unambiguous_particle": definite_marker,
            "predicate_checks": checks}
