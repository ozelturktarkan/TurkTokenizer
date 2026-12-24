"""Pair each new surface form with its original P136 input and scores."""
from itertools import product
import hashlib
import json
import sys

from tokenizers import Tokenizer

from common import BASE, EXP, OLD, PLAN, MODEL, read, save, jsonl, sha, sources, verify_external
from readout import EXPECTED, validate_readout
from shape import make_batch, shape_identity

WORDS = {"resim": "resmi", "tahta": "tahtayı"}
CHOICES = {"P10": ["yazar","Belirtilmedi","ressam","memur"],
           "P06": ["yazar","ressam","memur","Belirtilmedi"],
           "R2": ["memur","Belirtilmedi","ressam","yazar"]}
VIEWS = ("SF", "P0G0")
GRID = tuple(product(WORDS, CHOICES, VIEWS))
MARKERS = {"question": "Soru: ", **{c: c + ") " for c in "ABCD"}, "answer": "Cevap:"}
SCORES = ("logits","probabilities","prediction","top_logit_ties","shape")

def hash_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def select(path, ids, phase=None):
    records = {}
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            r = json.loads(line)
            if r["id"] in ids and (phase is None or r["phase"] == phase):
                key = r["id"] if phase is None else (r["id"], r["arm"])
                assert key not in records, key
                records[key] = r
    return records

def geometry(tok, prompt):
    enc = tok.encode(prompt, add_special_tokens=False)
    markers = {}
    for name, prefix in MARKERS.items():
        assert prompt.count("\n" + prefix) == 1
        offset = prompt.index("\n" + prefix) + 1
        markers[name] = next(i for i,(start,end) in enumerate(enc.offsets) if start <= offset < end)
    layout = dict(active=len(enc.ids),last_active=len(enc.ids)-1,markers=markers)
    return enc.ids, layout, shape_identity(make_batch(enc.ids))

def question_line(prompt, old, new):
    lines = prompt.split("\n")
    i, = [i for i,line in enumerate(lines) if line.startswith("Soru: ")]
    assert lines[i] == "Soru: " + old
    lines[i] = "Soru: " + new
    return "\n".join(lines)

def dataset():
    sys.path.append(str(OLD / "scripts"))
    try:
        from matcher import parse_question, route, select_field
    finally:
        sys.path.pop()
    tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
    plan = read(PLAN / "PLAN-KONTROL.json")["cells"]
    cells = {(c["object"],c["layout"],c["view"],c["status"]):c for c in plan}
    assert len(cells) == len(plan) == 24
    ids = {c["archive_source"]["p136_id"] for c in plan}
    controls = {c["archive_source"]["p138_control_id"] for c in plan} - {None}
    inputs = select(OLD/"data/inputs/main.jsonl", ids)
    public = select(OLD/"data/public/main.jsonl", ids)
    pred = select(OLD/"results/predictions.jsonl", ids, "main")
    replay = select(EXP/"P138-20261126/results/predictions.jsonl", controls, "archive")
    assert len(inputs)==len(public)==6 and len(pred)==12 and len(replay)==8
    new_rows, archive = [], {}
    for obj, order, arm in GRID:
        old = cells[obj,order,arm,"archived"]
        new = cells[obj,order,arm,"planned_unmeasured"]
        ref = old["archive_source"]
        assert new["archive_source"]==ref and new["scores"] is None
        rid = ref["p136_id"]
        x, pub, actual = inputs[rid], public[rid], pred[rid,arm]
        choices = pub["choices"]
        word = WORDS[obj]
        assert choices == old["choices"] == new["choices"] == CHOICES[order]
        assert pub["sentences"] == ["Öğrencinin kitabını doktor okudu.","Doktorun bardağını öğrenci aldı.","Ressam sildi "+word+"."]
        assert pub["question"] == old["question"] == word.capitalize()+" kim sildi?"
        assert new["question"] == word.capitalize()+" silen kimdi?"
        assert x["query"]["requested_role"]=="SUBJECT" and x["routing"]["matching_event_ids"]==["C3"]
        assert x["routing"]["routing_state"]=="UNIQUE" and x["routing"]["selected_event_id"]=="C3"
        assert x["computed_field"]["value"]=="Ressam" and x["computed_field"]["source"]==dict(sentence_id="C3",start=0,end=6)
        raw_query = parse_question(new["question"],x["query_candidates"])
        routing = route(raw_query, [])
        assert raw_query["reason"]=="UNSUPPORTED_QUESTION" and raw_query["requested_role"]=="UNKNOWN"
        assert routing["routing_state"]=="ANALYSIS_UNKNOWN" and select_field(raw_query,routing,[])["state"]=="ABSTAIN_ROUTE"
        original = x["prompts"][arm]
        prompt = question_line(original, old["question"], new["question"])
        assert hash_text(original)==ref["prompt_sha256"]
        masked = question_line(prompt,new["question"],"<biçim>")
        assert masked==question_line(original,old["question"],"<biçim>") and hash_text(masked)==ref["except_question_sha256"]
        old_ids, old_layout, old_shape = geometry(tok,original)
        assert old_ids==x["ids"][arm] and old_layout==x["layout"][arm] and old_shape==actual["shape"]
        assert old_shape["ids_sha256"]==ref["ids_sha256"]
        assert actual["logits"]==old["logits_A_B_C_D"] and choices[actual["prediction"]]==old["winner"]
        assert [choices[i] for i in actual["top_logit_ties"]]==old["ties"]
        assert actual["logits"][choices.index("ressam")]-actual["logits"][choices.index("Belirtilmedi")]==old["margin"]
        if ref["p138_control_id"]:
            prior = replay[ref["p138_control_id"],arm]
            assert all(prior[k]==actual[k] for k in SCORES)
        pair_id=f"{obj}:{order}:{arm}"
        ids_new, layout_new, shape_new = geometry(tok,prompt)
        new_rows.append(dict(id=pair_id,object=obj,layout=order,arm=arm,phase="new",choices=choices,
            question=new["question"],prompt=prompt,prompt_sha256=hash_text(prompt),token_ids=ids_new,
            token_layout=layout_new,shape=shape_new,archive_source_id=rid,except_question_sha256=hash_text(masked),
            evidence_origin="P136 archived unique event and source field",new_question_parser=raw_query["reason"]))
        archive[pair_id]=dict(id=pair_id,object=obj,layout=order,arm=arm,phase="archive",choices=choices,
            question=old["question"],prompt=original,token_layout=old_layout,archive_source=ref,
            **{k:actual[k] for k in SCORES})
    return new_rows,archive

def prepare():
    verify_external()
    assert not (BASE/"controls/ready.json").exists() and not any((BASE/"results").iterdir())
    data, archive = dataset()
    jsonl(BASE/"data/inputs.jsonl",data)
    save(BASE/"data/archive.json",archive)
    validate_readout(EXPECTED)
    save(BASE/"data/manifest.json",dict(new_inputs=len(data),archive_pairs=len(archive),scheduled_model_calls=len(data),
         label_token_ids=EXPECTED,files_sha256={p:sha(BASE/"data"/p) for p in ("inputs.jsonl","archive.json")},sources=sources()))
