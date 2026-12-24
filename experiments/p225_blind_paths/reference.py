"""Project external inflectional groups into the immutable dictionary without querying either analyzer."""
import json
import re
from collections import Counter, defaultdict
from functools import lru_cache

from experiments.p208_context_signals.lexicon import lower
from training_controls.architecture_p53.dictionary import Dictionary
from .material import BASE, blocks

WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
POS = {"NN":"NOUN", "NNP":"PROPN", "VB":"VERB", "JJ":"ADJ", "RB":"ADV", "WRB":"ADV",
       "CC":"CONJ", "CD":"NUM", "DT":"DET", "PDT":"DET", "WDT":"DET", "IN":"ADP",
       "PRP":"PRON", "PRP$":"PRON", "PRD":"PRON", "WP":"PRON", "PRF":"PRON", "PRR":"PRON",
       "RPQ":"PART", "UH":"INTJ"}
CASE = {"Bare":None, "Nom":None, "Gen":"CASE_GEN", "Dat":"CASE_DAT", "Loc":"CASE_LOC",
        "Acc":"CASE_ACC", "Abl":"CASE_ABL", "Ins":"CASE_INS"}
TENSE = {"Past":"TAM_PAST", "Fut":"TAM_FUT", "Aor":"TAM_AOR", "Nar":"TAM_EVID",
         "Prog1":"TAM_PROG1", "Prog2":"TAM_PROG2", "Nec":"TAM_NEC", "Imp":"TAM_IMP",
         "Opt":"TAM_OPT", "Desr":"TAM_COND"}
DERIV = {"Pass":"VOICE_PASS", "Rfx":"VOICE_REFL", "Cau":"VOICE_CAUS", "Rcp":"VOICE_RECIP",
         "Able":"ABILITY", "PresPart":"PART_AN", "PastPart":"PART_DIK", "FutPart":"PART_FUT",
         "AorPart":"PART_AOR", "Inf":"INF_MAK", "Nonf":"VN_MA", "With":"WITH", "Wout":"WITHOUT"}
META = {"Proper","Temporal","Apostrophe","ConjunctionType","DeterminerType","ComplementType"}


def groups_at(text, rows):
    """Use the original sentence bytes and ig edges; never synthesize spaces from the annotation."""
    at, groups, current = 0, {}, []
    for fields in rows:
        if len(fields) != 10 or not fields[0].isdigit():
            return {}
        while at < len(text) and text[at].isspace():
            at += 1
        form = fields[1]
        if not form or not text.startswith(form, at):
            return {}
        if not current:
            start = at
        current.append(fields)
        at += len(form)
        if fields[7] == "ig":
            if int(fields[6]) != int(fields[0])+1 or fields[9] != "SpaceAfter=No":
                return {}
        else:
            groups[start, at] = current
            current = []
    return groups if not current and not text[at:].strip() else {}


def features(group):
    items = [s.split("=", 1) for s in group[5].split("|") if s != "_"]
    if any(len(s) != 2 for s in items) or len(dict(items)) != len(items):
        raise ValueError("duplicate_or_missing_features")
    return dict(items)


def agreement(value, prefix, label):
    match = re.fullmatch(prefix+r"([123])(sg|pl)", value)
    if not match:
        raise ValueError("agreement")
    return label + match[1] + ("_SING" if match[2] == "sg" else "_PLUR")


def events_for(g, first, root_pos):
    f = features(g)
    allowed = META | {"PersonNumber","Possessive","Case","Polarity","TenseAspectMood","Copula","Derivation"}
    if f.keys() - allowed:
        raise ValueError("unsupported_feature")
    pos = root_pos if first else g[3]
    if g[4] == "NOMP" or pos not in set(POS.values()):
        raise ValueError("unsupported_category")
    events = []
    if first == ("Derivation" in f):
        raise ValueError("unresolved_derivation")
    if not first:
        if f["Derivation"] not in DERIV:
            raise ValueError("unsupported_derivation")
        events.append([DERIV[f["Derivation"]], pos])
    number = f.get("PersonNumber")
    if number == "A3pl":
        events.append(["NUMBER_PL","-"])
    elif number and number.startswith("A") and number != "A3sg":
        raise ValueError("nominal_agreement")
    if f.get("Possessive","Pnon") != "Pnon":
        events.append([agreement(f["Possessive"],"P","POSS_"),"-"])
    case = f.get("Case","Bare")
    if case not in CASE:
        raise ValueError("case")
    if CASE[case]:
        events.append([CASE[case],"-"])
    if f.get("Polarity","Pos") not in ("Pos","Neg"):
        raise ValueError("polarity")
    if f.get("Polarity") == "Neg":
        events.append(["POLARITY_NEG","-"])
    if "TenseAspectMood" in f:
        if f["TenseAspectMood"] not in TENSE or pos != "VERB":
            raise ValueError("tense")
        events.append([TENSE[f["TenseAspectMood"]],"-"])
    # PresCop after finite TAM in TWT adds no second visible tense.
    if "Copula" in f and not (f["Copula"] == "PresCop" and "TenseAspectMood" in f):
        raise ValueError("copula")
    if number and number.startswith("V"):
        if pos != "VERB" or "TenseAspectMood" not in f:
            raise ValueError("verbal_agreement")
        events.append([agreement(number,"V","AGR_"),"-"])
    elif number not in (None,"A3sg","A3pl"):
        raise ValueError("person_number")
    return pos, events


class ReferenceDictionary:
    def __init__(self):
        self.d = Dictionary()
        self.aff = defaultdict(list)
        for i, entry in enumerate(self.d.entries):
            if entry["kind"] == "AFFIX":
                self.aff[entry["morpheme_id"]].append((self.d.surfaces[i].decode("utf8"), i))

    def resolve(self, raw, groups):
        row = dict(root_id=None, full_ids=None, key=None, reason="source_alignment")
        if not groups:
            return row
        g = groups[0]
        lemma, pos = lower(g[2]), POS.get(g[4])
        if not pos or lemma == "_" or (g[3] == "X" and g[4] != "UH"):
            row["reason"] = "source_root_category"
            return row
        if pos == "PART" and g[4] == "RPQ":
            lemma = "mi"
        roots = [(i,n) for n in range(1,len(g[1])+1)
                 for i in self.d.roots.get((lemma,pos,raw[:n]), ())]
        if len(roots) == 1:
            row["root_id"] = roots[0][0]
        row["root_key"] = [lemma, pos]
        if not roots:
            row["reason"] = "root_unmapped"
            return row
        key_events, steps = [], []
        boundary = 0
        try:
            for ix, group in enumerate(groups):
                final, events = events_for(group, ix == 0, pos)
                boundary += len(group[1])
                key_events.extend(events)
                steps.extend(e[0] for e in events)
                steps.append(boundary)
        except ValueError as exc:
            row["reason"] = str(exc)
            return row
        row["key"] = [lemma,pos,key_events,final]

        @lru_cache(None)
        def tails(j, at):
            if j == len(steps):
                return [()] if at == len(raw) else []
            step = steps[j]
            if isinstance(step, int):
                return tails(j+1, at) if at == step else []
            paths = []
            for surface, idx in self.aff[step]:
                if raw.startswith(surface, at):
                    paths.extend((idx, *p) for p in tails(j+1, at+len(surface)))
                    if len(paths) >= 2:
                        return paths[:2]
            return paths
        paths = [(root,*tail) for root,at in roots for tail in tails(0,at)]
        if len(paths) == 1:
            path, = paths
            if self.d.decode(path) != raw:
                raise ValueError("Reference dictionary roundtrip")
            row.update(root_id=path[0], full_ids=list(path), reason="mapped")
        else:
            row["reason"] = "multiple_physical_paths" if paths else "chain_or_surface_unmapped"
        return row


def freeze_gold(panel):
    selected = {d["sentence"]:d for d in panel}
    mapper = ReferenceDictionary()
    gold = {}
    reasons = Counter()
    for doc, sid, text, source in blocks():
        if sid not in selected:
            continue
        if (doc,text) != (selected[sid]["document"],selected[sid]["text"]):
            raise ValueError(sid)
        groups = groups_at(text, source)
        units = []
        for match in WORD.finditer(text):
            if not any(c.isalpha() for c in match[0]):
                continue
            g = groups.get(match.span())
            ref = mapper.resolve(match[0], g)
            units.append(dict(start=match.start(), end=match.end(), raw=match[0], **ref))
            reasons[ref["reason"]] += 1
        gold[sid] = units
    if gold.keys() != selected.keys():
        raise ValueError("Eksik kaynak cümlesi")
    return gold, dict(reasons)
