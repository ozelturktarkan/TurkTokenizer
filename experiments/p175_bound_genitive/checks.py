"""Small constructed fixtures for the intervention, independent of the labelled TRAIN records."""
import json
from types import SimpleNamespace

from a23.runtime import Scores
from experiments.p175_bound_genitive.model import ACC, PARTS, POSS, attachment, bucket, remove_owner_suffix, window
from path_ranker_p21 import BASE_DIMENSIONS


def key(root, pos, events=(), final=None):
    return json.dumps([root,pos,events,final or pos],ensure_ascii=False,separators=(",",":"))


def check():
    # Inventories are deliberately constructed. This does not score the pilot corpus.
    words = ("Okulun","yeni","salonunu","açıp",",","bahçede","erken","geleni","bulmak")
    i = 7
    pairs = tuple(key("gel","VERB",stem+((mid,"-"),),"NOUN") for stem in PARTS for mid in (POSS,ACC))
    forms = {
        "Okulun":[key("okul","NOUN",(("CASE_GEN","-"),))],
        "yeni":[key("yeni","ADJ")],
        "salonunu":[key("salon","NOUN",((POSS,"-"),(ACC,"-")))],
        "açıp":[key("aç","VERB",(("CONV_IP","ADV"),),"ADV")],
        "bahçede":[key("bahçe","NOUN",(("CASE_LOC","-"),))], "erken":[key("erken","ADV")],
        "geleni":pairs, "bulmak":[key("bul","VERB",(("INF_MAK","NOUN"),),"NOUN")]}
    class Provider:
        def candidates(self, raw):
            return dict(search_complete=True, paths=[dict(key=k) for k in forms.get(raw,[])])
    class Fixed:
        def score(self, words, index, keys):
            return SimpleNamespace(total=tuple(range(len(keys))))
    def link(tokens=words, keys=pairs):
        return attachment(tokens,i,keys,Provider(),Fixed())
    assert link()["words"] == [words[0],words[2]]
    for j in (0,1,2,3,4,5,6,8):
        assert link(words[:j]+("belirsiz",)+words[j+1:]) is None
    assert link(keys=pairs[:1]) is None
    assert link(keys=pairs+(key("gelen","NOUN",((ACC,"-"),)),)) is None
    assert window(("şirketin","çalışanı"),1) is None
    assert window(("cadı","kazanı","kaynatmak"),1) is None
    forms["salonunu"].append(key("salon","NOUN",((ACC,"-"),)))
    assert link() is None
    forms["salonunu"].pop()
    class Incomplete(Provider):
        def candidates(self, raw):
            return dict(super().candidates(raw),search_complete=raw!="salonunu")
    assert attachment(words,i,pairs,Incomplete(),Fixed()) is None
    weights = {BASE_DIMENSIONS+bucket("BAG-1=okulun|M="+name):w for name,w in ((POSS,0.7),(ACC,0.1))}
    before = Scores((1.,)*4, (0.25,)*4, (0.75,)*4)
    after, removed = remove_owner_suffix(SimpleNamespace(weights=weights),words,i,pairs,before,0)
    assert removed == [0.7,0.1]*2 and after.local == before.local
    assert after.total == tuple(1.-w for w in removed) and after.context == tuple(.75-w for w in removed)
    # Same surface at another active BAG position must retain its shared bucket.
    repeat = (words[0],)+words
    assert remove_owner_suffix(SimpleNamespace(weights=weights),repeat,i+1,pairs,before,1)[0] == before
