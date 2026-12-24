from context_p21 import prepare_text

from .material import panel, partitions, verify_inputs
from .model import attachment


def preflight():
    verify_inputs()
    cases = panel()
    partitions(cases)
    # Constructed paths test only parsing and guard logic, with no model or panel inference.
    for text, expected in (
        ("geri bir paketi seçti", "nominal_attachment"),
        ("geri pakete döndü", "motion_complement"),
        ("gerisin geri pakete baktı", "directional_repetition"),
        ("geri pakete baktı", "noun_without_independent_cue"),
        ("geri, bir paketi seçti", "no_surface_noun_head"),
        ("geri\nbir paketi seçti", "no_surface_noun_head"),
    ):
        ctx = prepare_text(text)
        i, = (i for i,u in enumerate(ctx.units) if text[u.start:u.end] == "geri")
        rows = {}
        for j,u in enumerate(ctx.units):
            raw = text[u.start:u.end]
            key = {'paketi':'["paket","NOUN",[["CASE_ACC","-"]],"NOUN"]',
                   'pakete':'["paket","NOUN",[["CASE_DAT","-"]],"NOUN"]',
                   'döndü':'["dön","VERB",[],"VERB"]'}.get(raw)
            if key:
                rows[j] = dict(decision={"path":{"key":key}}, search_complete=True,
                               boundary={"allowed":True}, encodable=True)
        _, reason = attachment(ctx,i,rows)
        assert reason == expected, (text,reason)
    print("P245 hazırlığı doğrulandı. 9 hedef, 14 zarf ve 1 yönelme kontrolü. "
          "Belge ve içerik ayrımı, kaynak konumları ve yapay sınır örnekleri geçti.")
