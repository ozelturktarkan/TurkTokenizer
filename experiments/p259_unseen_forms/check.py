"""Only schema checks and synthetic fixtures. No inner archive evaluation here."""
import json
from .audit import analyze, classify
from .material import (AUTHORED, META, NATURAL, P258, SOURCE, UNITS, Exposure, form,
                       read, records, verify_inputs)
from .report import examples, render


def structures():
    assert form("IŞIK")=="ışık" and form("İL’İN") == "il'in"
    def key(pos="NOUN",root="k",events=(),final="NOUN"):
        return json.dumps([root,pos,events,final],separators=(",",":"))
    g = key()
    rival = key("ADJ",events=[["ZERO_NOUN","NOUN"]])
    alt = key(root="x")
    other = key("ADJ",final="ADJ")
    chain = key(events=[["NUMBER_PL","-"]])
    e = Exposure()
    e.add(g,2)
    e.add(key(root="b",events=[["NUMBER_PL","-"]]),1,authored=True)
    e.authored.add("eski")
    assert e.lookup("eski",g)["seen"]
    assert e.lookup("yeni",chain)["support"]=="recombined"
    assert e.lookup("yeni",alt)["support"]=="new_root"
    assert e.lookup("yeni",other)["support"]=="both_new"
    assert e.lookup("yeni",key(events=[["CASE_DAT","-"]]))["support"]=="new_pattern"

    def fixture(i,choice,keys,gold=g,raw="yeni",**extra):
        decision = dict(path=dict(key=choice),candidate_paths=len(keys)) if choice else None
        row = dict(raw=raw,id=str(i),document="d",unit=0,token=0,source_alignment="EXACT_WORD",
                   start=0,end=len(raw),text=raw,search_complete=True,encodable=bool(choice),
                   source_label_resolved=bool(gold),gold_key=gold,boundary=dict(allowed=True),
                   reachable=gold in keys,correct=bool(gold and choice==gold),decision=decision)
        row.update(extra)
        meta = dict(row,keys=keys) if gold in keys and len(keys)>1 else None
        return dict(row,**classify(row,e,meta),role="fit",typed_root="k",signature=str(i))

    bad = fixture(1,rival,[g,rival])
    good = fixture(2,g,[g,rival])
    assert bad["difference"]=="root_pos_same_end" and good["competition"]
    assert fixture(3,alt,[g,alt])["difference"]=="lemma"
    assert fixture(4,chain,[g,chain])["difference"]=="chain"
    assert fixture(5,other,[g,other])["difference"]=="root_pos_different_end"
    assert fixture(6,None,[],gold=None)["outcome"]=="unresolved"
    assert fixture(7,None,[],gold=key("UNSUPPORTED"))["outcome"]=="unsupported"
    assert fixture(8,None,[],source_alignment="UNALIGNED_UNIT")["outcome"]=="unaligned"
    rows = [bad,good,fixture(3,g,[g]),fixture(4,None,[]),fixture(5,alt,[alt],gold=alt),
            fixture(6,g,[g],raw="eski"),fixture(7,g,[g],source_alignment="PROJECTED_WORD"),
            fixture(8,None,[],search_complete=False),fixture(9,None,[],boundary=dict(allowed=False))]
    rows = json.loads(json.dumps(rows))
    result = analyze(rows)
    n = result["new"]
    assert n["main"]["rows"]==5 and n["main"]["reachable"]==4 and n["main"]["single"]==2
    assert n["main"]["multi"]==2 and n["main"]["multi_ok"]==1
    assert n["conflicting_locations"]==1 and n["distinct_consistent"]["rows"]==0
    assert result["competition"]["rows"]==2 and result["same_final_root_change"]["rows"]==1
    assert result["projected_new"]["rows"]==1 and result["seen"]["main"]["rows"]==1
    assert result["excluded"]=={"incomplete":1,"boundary":1}
    assert "ZERO_NOUN" in examples(rows)
    for test in (result,analyze([])):
        test.update(archive=dict(counts=dict(source_words=0),natural_docs=0,authored=0,held_docs=0,source_counts={}),
                    anchors=dict(targets=0,outside_new_scope=[]))
        assert "KOKLER.md" in render(json.loads(json.dumps(test)))


def preflight():
    verify_inputs()
    structures()
    for path,required in ((SOURCE,("id","unit","runtime_status","token","gold_key")),
                          (UNITS,("source_alignment","boundary","decision","reachable","search_complete")),
                          (NATURAL,("id","document","tokens")),
                          (META,("inner_group","keys","context_signature","token","unit"))):
        if not set(required).issubset(next(records(path))):
            raise ValueError("Arşiv şeması farklı " + path.name)
    if len(read(AUTHORED))!=576:
        raise ValueError("P17 eğitim arşivi eksik")
    examples258 = read(P258/"cases.json")["rows"]
    tracked = {c["right"]:c for c in examples258 if c["n"] in (15,28,53)}
    assert len(examples258)==160 and set(tracked)=={"zorda","inatlaşıyor","paraleldirler"}
    for c in tracked.values():
        assert {c["right_key"],c["right_gold_key"]}==set(c["right_archived_candidates"])
    print("P259 hazırlığı doğrulandı. Arşiv özetleri, 220 ve 51 belge ayrımı, P258 örnekleri, "
          "yapay adaylar ve rapor şeması tutarlı. Ölçüm başlatılmadı.")
