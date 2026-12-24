from collections import Counter, defaultdict

from experiments.p181_path_support.run import context
from . import pilot
from .measurement import ARMS, Encoders, common_boundary
from .report import render


def check():
    runtime = pilot.p185.tokenizer()
    encoders = Encoders(runtime.codec)
    # One root may be spelled differently from its lemma. Measure the observed
    # bytes, including the real apostrophe slot after the surface root.
    def candidate(root, tail):
        return {"parts":[{"kind":"ROOT","surface":root},{"kind":"AFFIX","surface":tail}]}
    def decision(paths, complete=True):
        return common_boundary("çığa",{"paths":paths,"search_complete":complete})
    p = candidate("çığ","a")
    assert decision([p,p])["boundary"] == len("çığ".encode())
    assert decision([p,candidate("çı","ğa")])["status"] == "disagree"
    assert decision([candidate("çığa","")])["status"] == "word_edge"
    assert decision([p],False)["boundary"] is None and decision([])["status"] == "no_candidate"
    names = pilot.controls(encoders)
    ctx = context("Küçük örnekler burada.")
    props = pilot.propose(ctx,runtime.ranker,runtime.analyzer,runtime.codec)
    _, spans = pilot.emit(ctx,props,runtime.gate,runtime.codec)
    assert "".join(s["raw"] for s in spans) == ctx.text
    totals = defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
    for word,stem in (("Çığ'da","Çığ"),("Çığ’da","Çığ"),("çığa","çığ"),("A🧪a","A")):
        end = len(stem.encode())
        obs = encoders.observe(word,end)
        for mode,arms in obs.items():
            prefix = " " if mode == "space" else ""
            for arm in ARMS:
                e = arms[arm]
                parts = [bytes.fromhex(h) for h in e["pieces"]]
                assert e["aligned"] and b"".join(parts)==(prefix+word).encode()
                actual = {len(b"".join(parts[:k])) for k in range(1,len(parts))}
                assert set(e["cuts"]) == actual and e["kept"] == (len(prefix)+end in actual)
        pilot.tally(totals,dict(word=word,runtime_status="EXACT_MORPH",
                                consensus={"boundary":end,"paths":2},encodings=obs))
    decomposed = encoders.observe("I\u0307a",3)
    assert not decomposed["word"]["NC-32k"]["aligned"] and not decomposed["word"]["NC-32k"]["kept"]
    assert all(totals["multi"]["space"][k]["assessed"] == 4 for k in ARMS)
    text = render(dict(source={"words":4,"bpe":4},totals=totals,boundary_status={"internal":4},controls=names))
    assert all(w in text for w in pilot.NAMES)
    print("İki sabit tokenizer, P185 yükleme, UTF-8 kesimleri, iki boşluk koşulu ve altı TRAIN kontrolü doğrulandı.")
