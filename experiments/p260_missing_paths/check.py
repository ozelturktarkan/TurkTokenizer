"""Structure checks and synthetic examples only. No archive classification or live A1."""
from types import SimpleNamespace
import json
from .material import (CACHES, NATURAL, RUN, records, relation, require, subset, verify_inputs)
from .audit import Lexicon, candidates, classify, link_names, plain, summarize, STAGES
from .report import detail, render


def fixtures():
    def key(root="ad",pos="NOUN",events=(),final="NOUN"):
        return json.dumps([root,pos,events,final],ensure_ascii=False,separators=(",",":"))
    def physical(k,seq):
        r,p,ev,f = json.loads(k)
        return dict(key=k,root=r,root_pos=p,events=ev,final_pos=f,parts=[dict(kind="ROOT",surface="Ad")],
                    registry_analysis=dict(lexeme_id="x",analysis_id=str(seq),record_ids=[]))
    def pack(keys):
        return candidates("Ad",dict(raw="Ad",search_complete=True,native_analyses=len(keys),
                                    paths=[physical(k,i) for i,k in enumerate(keys)]),"synthetic")
    def empty_evidence():
        return dict(exact=[],stems=[],accent=[],shape=True,seeds=[],allowed=[])
    entry = SimpleNamespace(id="x",lemma="ad",stem="ad",pos="NOUN",attrs=set(),source_line=42,secondary="")
    model = SimpleNamespace(bound_seeds={},replay_lexemes={"x":entry},lexicon=SimpleNamespace(seeds=lambda s:[entry]),
                            name_readings={},compound_stems={},spelling_aliases={},_entry_allowed=lambda e,s,a:True)
    evidence = Lexicon(model,{"ad"}).evidence(dict(raw="Ad",root="ad",root_pos="NOUN"))
    assert evidence["allowed"] == ["x"] and evidence["exact"][0]["kind"] == "lexical"
    assert plain("hákim") == plain("hâkim") == "hakim" and plain("gül") != "gul"
    alt = key("a","ADJ",final="ADJ")
    name = key(pos="PROPN",final="PROPN")
    bare = key()
    plural = key(events=[["NUMBER_PL","-"]])
    def unit(i,keys,gold=bare):
        return dict(id="s",unit=i,raw="Ad",form="ad",root="ad",root_pos="NOUN",gold_key=gold,
                    selected_key=keys[0] if keys else None,candidate_count=len(set(keys)),
                    source=dict(alternatives=[dict(key=alt)]),diagnostic=relation(gold,keys[:1]),
                    pattern_count=5,root_count=1,lemma_seen=True,document="doc",start=0,end=2,text="Ad")
    empty = empty_evidence()
    rows = []
    for i,(ev,keys,gold,stage) in enumerate([
            (empty,[],bare,"no_lemma"),(dict(empty,exact=[dict(pos="PROPN")]),[name],bare,"other_pos"),
            (dict(evidence,shape=False,allowed=[],seeds=[]),[],bare,"shape"),
            (dict(evidence,allowed=[],seeds=[]),[],bare,"no_seed"),
            (dict(evidence,allowed=[]),[],bare,"entry_rule"),
            (evidence,[alt,name],bare,"no_typed_path"),(evidence,[alt,bare,bare],plural,"path")]):
        r = classify(unit(i,keys,gold),pack(keys),ev)
        assert r["stage"] == stage
        rows.append(r)
    assert set(r["cues"]) >= {"improved","plural","selected_alt","alt_source"}
    assert "name" in rows[1]["cues"] and rows[-2]["all_relation"] == "same_root_different_pos"
    assert set(STAGES) == {r["stage"] for r in rows}
    assert len(pack([bare,bare])["paths"][bare]) == 2
    anchor = dict(rows[0],raw="Ad’ın",root_pos="PROPN",gold_key=name,cues=[])
    example = dict(rows[0],cues=[])
    outside = dict(example,document="other",cues=[])
    link_names([anchor,example,outside])
    assert example["cues"] == ["name_pair"] and not outside["name_witnesses"]
    assert "Ad’ın" in detail([example])
    link_names(rows)
    for broken,group in ((unit(0,[bare]),pack([bare])), (unit(0,[name]),pack([alt])),
                         (unit(0,[alt,name]),pack([alt]))):
        try:
            classify(broken, group, evidence)
        except ValueError:
            continue
        raise AssertionError("Çelişkili arşiv reddedilmedi")
    for test in (rows,[]):
        s = summarize(test,{"Ad":pack([alt,name])} if test else {})
        s.update(a1="demo",p259="demo")
        assert "KAYITLAR.md" in render(json.loads(json.dumps(s)))
        assert detail(json.loads(json.dumps(test))).count("【Ad】") == len(test)


def preflight():
    verify_inputs()
    subset()
    fixtures()
    for path,fields in ((NATURAL,("tokens","document","id")),
                        (RUN/"units.jsonl.gz",("unit","raw","text","token","selected_key","eligible","gold_key",
                                              "candidate_count","reachable","pattern_count","source_alignment"))):
        require(set(fields) <= next(records(path)).keys(), "Arşiv şeması farklı " + path.name)
    for path in CACHES:
        row = next(r for r in records(path) if r["paths"])
        require({"native_analyses","raw","search_complete"} <= row.keys() and
                {"parts","registry_analysis","key","root","root_pos","events","final_pos"} <= row["paths"][0].keys(),
                "Aday şeması farklı " + path.name)
    print("P260 hazırlığı doğrulandı. P259 ve kaynak makbuzları, 767 hedef, aday arşivlerinin şeması, "
          "yedi yapay durum, tutarsızlık kontrolleri ve iki rapor uygun. Deney başlatılmadı.")
