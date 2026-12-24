from .evidence import query, trmor_hits, ud_hits
from .pilot import decide


def check():
    key = '["banka","PROPN",[["POSS_3_SING","-"],["CASE_DAT","-"]],"PROPN"]'
    pool = {"proper": {key: [[11, 21, 22]]}, "noun": ["noun"]}
    request = query("Birlik ", pool)
    assert request == query("birlik ", pool) == (("birlik", "banka"), key)
    assert query("Birlik, ", pool) is None
    assert query("Birlik ", dict(pool, proper={key: [[1], [2]]})) is None

    def token(raw, gold):
        return dict(raw=raw, gold=gold, original_gold=gold, quality_status="ORIGINAL")
    wanted = {request[0]}
    sample = [token("Birlik", "birlik+Noun+Nom"), token("Bankası'nda", "banka+Noun+Prop+P3sg+Loc")]
    assert list(trmor_hits(sample, wanted)) == [(request[0], "proper", "Birlik Bankası'nda")]
    assert not list(trmor_hits([sample[0], dict(sample[1], quality_status="REPAIRED")], wanted))
    assert not list(trmor_hits([sample[0], token("Banka", "banka+Noun+Prop+Nom")], wanted))
    assert list(trmor_hits([sample[0], token("bankasına", "banka+Noun+P3sg+Dat")], wanted))[0][1] == "common"
    linked = [["1", "Birlik", "birlik", "PROPN", "_", "_", "2", "flat"],
              ["2", "Bankası", "banka", "PROPN", "_", "_", "3", "nsubj"]]
    assert list(ud_hits(linked, wanted))
    assert not list(ud_hits([linked[0][:6] + ["3", "obj"], linked[1]], wanted))
    previous = ["abstain", []]
    witness = dict(corpus="trmor", document="D2", sentence="S2", kind="proper", exclusion="")
    def decision(items, overlap=None):
        return decide(previous, request, "D1", {request[0]: items}, overlap or {})[0]
    assert decision([witness]) == ["PROPN", [key]]
    assert decision([dict(witness, document="D1")]) == previous
    assert decision([witness], {("trmor", "D2"): {"D1"}}) == previous
    for block in ("panel_sentence", "calib_dev_sentence", "missing_document"):
        assert decision([dict(witness, exclusion=block)]) == previous
    assert decision([witness, dict(witness, kind="common")]) == previous
    for old in (["NOUN", ["noun"]], ["conflict", []], ["PROPN", [key]]):
        assert decide(old, request, "D1", {request[0]: [witness]}, {})[0] == old
