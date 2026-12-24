"""Yapay sınır, aday ve öneri kontrolleri."""
from .kanit import classify, proposal, pair
from .hazirla import require


def tests():
    checks = []
    def test(name,ok):
        require(ok,name)
        checks.append(name)
    key = '["a","NOUN",[],"NOUN"]'
    alt = '["a","NOUN",[["CASE_ACC","-"]],"NOUN"]'
    other = '["b","NOUN",[],"NOUN"]'
    adj = '["a","ADJ",[],"ADJ"]'
    bad = '["a","NOUN",[["UNSUPPORTED:X","-"]],"NOUN"]'
    for name,g,keys,complete in [
        ("no_label",None,[],True),("unsupported",bad,[],True),
        ("incomplete",key,[key],False),("no_cache",key,None,None),
        ("empty",key,[],True),("root_gap",key,[other],True),
        ("pos_gap",key,[adj],True),("path_gap",key,[alt],True),
        ("unique",key,[key],True),("multiple",key,[other,key],True)]:
        test(name,classify(g,keys,complete)==name)
    for name,state,chosen in [("absent","path_gap",other),("match","unique",key),
                              ("different","multiple",alt),("outside","split",key),
                              ("no_choice","multiple",None)]:
        test(name,proposal(state,chosen,key)==name)
    a = dict(signature="s",document="d",slot=0,raw="a",keys=[key,alt],status="multiple",gold_key=key)
    b = dict(a,slot=1,raw="b")
    r = dict(addresses=["x","y"],signature="s",document="d",slot=[0,1],owner="a",head="b",pairs=[[key,key]],
             group="g",context="a b",previous="hypothesis",alert=True,cohort="P430",
             nominal={"flags":{"OWNER_ALT":False}},right=dict(pronouns=[],modifiers=[],possessive=[key]))
    for name,l,h in [("pair",key,key),("left_only",key,alt),("right_only",alt,key),("neither",alt,alt)]:
        test(name,pair(r,dict(x=dict(a,gold_key=l),y=dict(b,gold_key=h)))["compatibility"]==name)
    test("unavailable",pair(r,dict(x=a,y=dict(b,status="empty",gold_key=other)))["compatibility"]=="unavailable")
    return checks
