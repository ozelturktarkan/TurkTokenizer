"""Report observable differences. None of the review cues changes gold or A1."""
from collections import Counter, defaultdict
import json
from .material import form, relation, require
from r5.lexicon import lower
from typed_candidates_p21 import normal

STAGES = {
    "no_lemma": "Kök yazılışı sözlükte yok",
    "other_pos": "Kök var, kaynak türü yok",
    "shape": "Kök ve tür var, yüzey aramaya uygun değil",
    "no_seed": "Kök ve tür var, yüzeyde başlangıç bulunmuyor",
    "entry_rule": "Başlangıç var, ad veya kesme kuralı engelliyor",
    "no_typed_path": "Başlangıç uygun, aynı kök ve türde yol yok",
    "path": "Aynı kök ve türde aday var, kalan yol farklı",
}
CUES = {
    "alt_source": "Kaynağın başka bir çözümlemesi adaylarda var",
    "selected_alt": "A3’ün seçimi kaynak alternatiflerinde var",
    "name": "Aynı kökte NOUN ve PROPN ayrımı",
    "name_pair": "Aynı belgede kesmeli özel ad karşılığı var",
    "proper": "Kaynak kökü özel ad",
    "stem": "Kaynak kökü farklı madde başının gövdesi",
    "accent_lemma": "Aynı türde, vurgu veya düzeltme işareti farklı kök",
    "accent_other": "İşaret farkıyla başka türde kök kaydı var",
    "accent_raw": "Ham sözcük başı ile kökte işaret farkı",
    "quote": "Kesme işareti var",
    "bare_surface": "Kaynak, yüzeyi eksiz kök olarak almış",
    "derived": "Kaynak eksiz, daha kısa kökten türemiş aday var",
    "same_mids": "Aynı kök, tür ve ek adları, farklı tür geçişi veya son tür",
    "plural": "Kaynakta yalnız çoğul olayı var, aday eksiz",
    "projection": "Yerli analiz var, kanonik aday yok",
    "unseen_pattern": "Ek desenine etiketli destek yok",
    "improved": "Başka bir aday, kaynak köküne seçili yoldan daha yakın",
}
REL = {"empty":"Aday yok", "different_root":"Kök yazılışı farklı",
       "same_root_different_pos":"Kök aynı, tür farklı", "same_root_and_pos":"Kök ve tür aynı"}
LEX = {"missing":"Kök yok", "other":"Yalnız başka tür", "direct":"Kök ve tür mevcut",
       "generated":"Kök ve tür yalnız ek okumada"}
ACCENT = str.maketrans("âîûáéíóúàèìòù", "aiuaeiouaeiou")


def plain(s):
    # Diagnostic only. Do not remove Turkish letters, change inputs or query a folded cache key.
    return s.translate(ACCENT)


def entry_record(engine, e, bound):
    kind = ("name" if e.id in engine.name_readings else "compound_stem" if e.id in engine.compound_stems
            else "spelling" if e.id in engine.spelling_aliases else "bound" if e.id in bound
            else "lexical")
    return dict(id=e.id, lemma=lower(e.lemma), stem=e.stem, pos=normal(e.pos), native_pos=e.pos, kind=kind,
                attrs=sorted(e.attrs), line=e.source_line, secondary=e.secondary,
                name=engine.name_readings.get(e.id), spelling=engine.spelling_aliases.get(e.id))


class Lexicon:
    def __init__(self, engine, roots):
        self.engine = engine
        self.by_root, self.stem, self.variant = defaultdict(list), defaultdict(list), defaultdict(list)
        self.bound = {e.id for entries in engine.bound_seeds.values() for e in entries}
        variants = {plain(s) for s in roots}
        for e in engine.replay_lexemes.values():
            lemma = lower(e.lemma)
            if lemma in roots:
                self.by_root[lemma].append(e)
            if e.stem in roots and lemma != e.stem:
                self.stem[e.stem].append(e)
            if plain(lemma) in variants:
                self.variant[plain(lemma)].append(e)

    def evidence(self, row):
        raw, root, pos = row["raw"], row["root"], row["root_pos"]
        exact = self.by_root[root]
        typed = [e for e in exact if normal(e.pos) == pos]
        text = lower(raw).replace("’","'")
        at, target = text.find("'"), text.replace("'","")
        valid = text.count("'") <= 1 and at not in (0,len(text)-1) and target.isalpha()
        seeds, allowed = [], []
        if valid and typed:
            ids = {e.id for e in self.engine.lexicon.seeds(target)}
            ids.update(e.id for k, entries in self.engine.bound_seeds.items() if target.startswith(k) for e in entries)
            seeds = [e.id for e in typed if e.id in ids]
            allowed = [e.id for e in typed if e.id in ids and self.engine._entry_allowed(e,raw,at)]
        alt = [e for e in self.variant[plain(root)] if lower(e.lemma) != root]
        def pack(entries):
            return [entry_record(self.engine,e,self.bound) for e in sorted(entries, key=lambda x:x.id)]
        return dict(exact=pack(exact), stems=pack(self.stem[root]), accent=pack(alt),
                    shape=valid, seeds=sorted(seeds), allowed=sorted(allowed))


def candidates(raw, record, origin):
    require(record["search_complete"] and raw == record["raw"], "Eksik arama " + raw)
    paths = defaultdict(list)
    for p in record["paths"]:
        require(json.loads(p["key"]) == [p[k] for k in ("root","root_pos","events","final_pos")]
                and "".join(item["surface"] for item in p["parts"]) == raw, "Fiziksel yol farklı " + raw)
        trace = p["registry_analysis"]
        paths[p["key"]].append(dict(lexeme=trace["lexeme_id"], analysis=trace["analysis_id"],
                                     records=trace["record_ids"], parts=p["parts"]))
    return dict(raw=raw, origin=origin, paths=dict(paths), analyses=record["native_analyses"],
                removed=record.get("unrealizable_interpretations_removed"), physical=len(record["paths"]))


def classify(row, group, evidence):
    raw, gold, selected = row["raw"], row["gold_key"], row["selected_key"]
    keys = sorted(group["paths"])
    require(group["raw"] == raw and len(keys) == row["candidate_count"] and gold not in keys
            and (selected in keys if keys else selected is None), "P259 ile adaylar uyuşmuyor " + row["id"] + " " + raw)
    root, pos, events, final = json.loads(gold)
    refs = [json.loads(k) for k in keys]
    same = [v for v in refs if v[:2] == [root,pos]]
    typed = [e for e in evidence["exact"] if e["pos"] == pos]
    lexical = ("missing" if not evidence["exact"] else "other" if not typed else
               "direct" if any(e["kind"] == "lexical" for e in typed) else "generated")
    if same:
        require(typed and evidence["allowed"], "Aday için sözlük izi bulunamadı " + raw)
    stage = ("no_lemma" if lexical == "missing" else "other_pos" if not typed else
             "shape" if not evidence["shape"] else "no_seed" if not evidence["seeds"] else
             "entry_rule" if not evidence["allowed"] else "path" if same else "no_typed_path")
    rel = relation(gold, keys)
    alt = sorted({a["key"] for a in row["source"]["alternatives"]} & set(keys))
    surface = lower(raw)
    start = surface[:len(root)]
    flags = dict(
        alt_source=bool(alt), selected_alt=selected in alt,
        name=any(r == root and {pos,p} == {"NOUN","PROPN"} for r,p,_,_ in refs),
        proper=pos == "PROPN", stem=bool(evidence["stems"]),
        accent_lemma=any(e["pos"] == pos for e in evidence["accent"]),
        accent_other=any(e["pos"] != pos for e in evidence["accent"]),
        accent_raw=start != root and plain(start) == plain(root),
        quote=any(c in raw for c in "'’‘ʼ"), bare_surface=not events and surface == root,
        derived=not events and any(len(r)<len(root) and any(dst != "-" and not mid.startswith(
            ("ZERO_","COP_","VOICE_")) for mid,dst in ev) for r,_,ev,_ in refs),
        same_mids=any([e[0] for e in events] == [e[0] for e in v[2]] for v in same),
        plural=events == [["NUMBER_PL","-"]] and any(not v[2] and v[3] == final for v in same),
        projection=not keys and group["analyses"] > 0, unseen_pattern=row["pattern_count"] == 0,
        improved=rel != row["diagnostic"])
    return dict(**row, lexicon=evidence, lexical=lexical, stage=stage, all_relation=rel,
                cues=[k for k,v in flags.items() if v], shared_alternatives=alt,
                candidate_keys=keys, inventory=group["origin"], native_analyses=group["analyses"])


def link_names(rows):
    # Only within the same document and the fixed 767. A match is a cue, never a relabeling.
    index = defaultdict(list)
    for r in rows:
        base, quote, ending = form(r["raw"]).partition("'")
        if (r["root_pos"] == "PROPN" and quote and ending and base == r["root"]
                and r["raw"][:1].isupper()):
            index[r["document"],base].append(dict(id=r["id"],unit=r["unit"],raw=r["raw"],gold_key=r["gold_key"]))
    for r in rows:
        matches = []
        if r["root_pos"] != "PROPN" and r["raw"][:1].isupper():
            matches = index.get((r["document"],form(r["raw"])),[])
        r["name_witnesses"] = matches
        if matches and "name_pair" not in r["cues"]:
            r["cues"].append("name_pair")


def counts(rows):
    return dict(positions=len(rows), empty=sum(not r["candidate_count"] for r in rows),
                forms=len({r["form"] for r in rows}), raws=len({r["raw"] for r in rows}),
                roots=len({r["root"] for r in rows}), typed=len({(r["root"],r["root_pos"]) for r in rows}),
                docs=len({r["document"] for r in rows}))


def summarize(rows, inventory):
    def partition(field, labels):
        table = {k:counts([r for r in rows if r[field] == k]) for k in labels}
        require(sum(x["positions"] for x in table.values()) == len(rows), "Eksik grup " + field)
        return table
    cross = {}
    for key, pred in (("unseen",lambda r:not r["lemma_seen"]), ("other",lambda r:r["lemma_seen"] and not r["root_count"]),
                      ("known",lambda r:r["root_count"] > 0)):
        subset = [r for r in rows if pred(r)]
        cross[key] = {k:sum(r["lexical"]==k for r in subset) for k in LEX}
    return dict(total=counts(rows), stages=partition("stage",STAGES), lexical=partition("lexical",LEX),
                selected=partition("diagnostic",REL), all=partition("all_relation",REL),
                by_training=cross, cues={k:counts([r for r in rows if k in r["cues"]]) for k in CUES},
                origin=dict(Counter(g["origin"] for g in inventory.values())),
                arms={k:counts([r for r in rows if bool(r["candidate_count"]) == val])
                      for k,val in (("empty",False),("other",True))})
