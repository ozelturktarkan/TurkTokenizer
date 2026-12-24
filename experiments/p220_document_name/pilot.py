from pathlib import Path
import json

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import lower
from experiments.p218_person_alias import pilot as p218
from experiments.p219_title_attachment import pilot as p219
from morphology_p21 import make_path
from stable_p21 import ROOT, digest
from .rules import Memory, institution, pair_at, person_link, stem
from .source import load_documents


BASE = Path(__file__).resolve().parent
ARCHIVE = p219.BASE / "runs/20261206T211520734788Z"
OUTPUTS = p219.OUTPUTS
read = p218.names.read


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P220 girdisi değişti " + name)
    verified(ARCHIVE / "receipt.json", p219.verify(), OUTPUTS)
    return digest(prep)


def physical_arm(tokens, i, local, transfer, lookup):
    # Restore a candidate spelling from the masked target. A repetition carries
    # no physical IDs; the frozen inventory is queried for today's entire form.
    raw = tokens[i]
    paths, complete = lookup(lower(raw).capitalize(), True)
    lemma = lower(stem(raw))
    choices = {k: ids for k, ids in paths.items() if json.loads(k)[0] == lemma}
    if raw.isalpha():
        key = make_path(lemma, "PROPN", [], "PROPN")["key"]
        choices = {key: choices[key]} if key in choices else {}
    base_ids = p219.original.propose(lemma, local, paths, complete) if raw.isalpha() else []
    selected = base_ids
    selected_key = make_path(lemma, "PROPN", [], "PROPN")["key"] if base_ids else None
    if not base_ids and transfer and complete and len(choices) == 1:
        (key, candidate_paths), = choices.items()
        if len(candidate_paths) == 1:
            selected = candidate_paths[0]
            selected_key = key
    return dict(candidate_paths=choices, complete=complete, selected=selected,
                selected_key=selected_key, base_ids=base_ids)


def inspect_document(doc, sentences, lookup):
    memory = Memory(doc)
    result = []
    for sent in sentences:
        tokens, sid = sent["tokens"], sent["sentence"]
        for i, raw in enumerate(tokens):
            target = sent["target"]
            if target and target["token"] == i:
                evidence = memory.compare(tokens, i)
                local = person_link(tokens[max(0, i - 3):i], tokens[i + 1:i + 2])
                if institution(tokens, i):
                    local = None
                arm = physical_arm(tokens, i, local, evidence["transfer"], lookup)
                # The reference and original capitalisation enter after selection.
                anchor, complete = lookup(raw, True)
                original = anchor.get(target["reference"], [])
                result.append(dict(**target, document=doc, sentence=sid, text=sent["text"], raw=raw,
                                   evidence=evidence, local=local, physical=arm,
                                   no_memory_ids=arm["base_ids"],
                                   reference_paths=original,
                                   reference_match=bool(arm["selected_key"] == target["reference"] and complete
                                                        and arm["selected"] and original == [arm["selected"]])))
            # Only directly titled names can establish or refresh a witness.
            # Read each token before registering it, even in a shared sentence.
            memory.observe(tokens, i, sid)
    return result


def foundation_stress(rows, documents):
    source, target = rows["ugur_earlier"], rows["foundation"]
    if source["document"] != target["document"]:
        raise ValueError("Vakıf denetimi farklı belgelerde")
    sentences = documents[source["document"]]
    source_i, target_i = [next(i for i,s in enumerate(sentences) if s["sentence"] == row["sentence"])
                          for row in (source, target)]
    if source_i >= target_i:
        raise ValueError("Vakıf tanığı hedeften önce gelmeli")
    pair = pair_at(sentences[source_i]["tokens"], source["token"])
    if not pair:
        raise ValueError("Önceki ad-soyad çifti bulunamadı")
    memory = Memory(source["document"])
    memory.witnesses[pair] = dict(document=source["document"], sentence=source["sentence"],
                                  token=source["token"], pair=list(pair), title=None, hypothetical=True)
    return memory.compare(sentences[target_i]["tokens"], target["token"])


def verdict(rows, stress, saved):
    donor, repeat = rows["mustafa_anchor"], rows["mustafa_repeat"]
    witness = repeat["evidence"]["witness"] or {}
    expected = [337826]
    guard = rows["foundation"]
    osman = [rows[k] for k in ("osman_ins", "osman_nom_1", "osman_nom_2")]
    return dict(
        archived_anchor=(donor["local"] == saved["observation"]["link"] and donor["reference_match"]
                         and donor["physical"]["selected"] == saved["observation"]["proposed_ids"] == expected),
        mustafa_repeat=(repeat["evidence"]["transfer"] and witness.get("sentence") == donor["sentence"]
                        and witness.get("document") == donor["document"] == repeat["document"]
                        and witness.get("pair") == ["mustafa", "doğan"] and not repeat["local"]
                        and repeat["physical"]["selected"] == expected and repeat["reference_match"]
                        and not repeat["no_memory_ids"]),
        osman_guard=(bool(rows["faruk_anchor"]["local"])
                     and all(r["evidence"]["pair"] == ["osman", "çelik"] and not r["evidence"]["witness"]
                             and any(w["pair"] == ["faruk", "çelik"] for w in r["evidence"]["surname_only"])
                             and not r["local"] and not r["physical"]["selected"] for r in osman)),
        foundation_natural=(guard["evidence"]["organization_head"] == "Vakfı" and not guard["local"]
                            and not rows["ugur_earlier"]["local"] and not guard["evidence"]["witness"]
                            and not guard["evidence"]["transfer"] and not guard["physical"]["selected"]),
        foundation_stress=(bool(stress["witness"]) and stress["organization_head"] == "Vakfı"
                           and stress["without_org_guard"] and not stress["transfer"]),
        complete_pools=all(r["physical"]["complete"] for r in rows.values()))


def execute(out, tick):
    parent = read(ARCHIVE / "result.json")
    if not parent["full_success"] or not parent["protected"]:
        raise ValueError("P219 koruma kaydı başarısız")
    tick("Üç TRAIN belgesinde özgün cümle sırası ve sekiz kaynak konumu")
    documents = load_documents(read(p218.names.parent.p209.PLAN))
    runtime = p218.names.tokenizer()
    baseline = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if baseline != parent["baseline"]:
        raise ValueError("P185 bileşen kimlikleri değişti")
    lookup = p218.pools(runtime)
    rows = {}
    for doc, sentences in documents.items():
        tick("Belge içi unvan ve tam ad tekrarı · " + doc)
        rows.update((r["role"], r) for r in inspect_document(doc, sentences, lookup))
    stress = foundation_stress(rows, documents)
    saved, = [r for r in parent["focus"] if r["sentence"] == rows["mustafa_anchor"]["sentence"]]
    checks = verdict(rows, stress, saved)
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for row in rows.values():
            print(json.dumps(row, ensure_ascii=False), file=stream)
        print(json.dumps(dict(role="foundation_hypothetical", evidence=stress), ensure_ascii=False), file=stream)
    return dict(baseline=baseline, parent_preparation=digest(p219.BASE / "preparation.json"),
                focus=rows, stress=stress, checks=checks, full_success=all(checks.values()))
