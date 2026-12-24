from tempfile import TemporaryDirectory
from pathlib import Path

from context_p21 import prepare_text
from experiments.p180_bulk_admission.run import save
from experiments.p187_direct_owner.model import p185
from experiments.p188_nonfinite_owner import model
from experiments.p188_nonfinite_owner.calibration import policy
from experiments.p188_nonfinite_owner.pilot import comparator, design, encode_key
from stable_p21 import digest


def check():
    parent = model.parent_tokenizer()
    scorer = model.Scorer(parent)
    rule = scorer.rule
    reviewed,_ = design()
    target, = [r for r in reviewed if r["bag_okumasi"]=="fiilimsi_ve_nesne"]
    ctx = prepare_text(target["cumle"])
    u = ctx.units[target["birim"]]
    w = rule.match(ctx.words(u),u.index,encode_key(target["referans_kanonik_yol"]))
    assert w and w["coordinated"] == ["anahtarları"] and w["predicate"] == "depola"
    raw = "kitapları"
    key = encode_key(["kitap","NOUN",[p185.PL,p185.SING],"NOUN"])
    for sentence in ("Onların kitapları depolamalarını sağlar.",
                     "Onların kitapları ve dosyaları depolamalarını sağlar."):
        words, = prepare_text(sentence).groups
        assert rule.match(words,1,key)
    for sentence in ("Onların kitapları var.", "Onların kitapları, depolamalarını sağlar.",
                     "Onların kitapları başkalarının depolamalarını sağlar.",
                     "Onların kitapları satıldı ve dosyaları depolamalarını sağlar.",
                     "Onların kitapları kadar defterleri depolamalarını sağlar.",
                     "Onların kitapları depolanmalarını sağlar.",
                     "Onların kitapları depolamasını sağlar.",
                     "Onların kitapları ressamlardan daha fazla ilgi gördü."):
        words, = prepare_text(sentence).groups
        assert not rule.match(words,1,key), sentence
    def row(role, outcome):
        return dict(role=role,outcome=outcome)
    train,cal = row("train","correct"),row("threshold","correct")
    assert policy([train,cal])["enabled"]
    for rows in ([],[train],[cal],[train,cal,row("fit","wrong")],[train,cal,row("threshold","unknown")]):
        assert not policy(rows)["enabled"]
    # Exercise the real proposal, scorer and scorer-bound gate on a single
    # archived target. This writes only temporary fixture gates, no corpus run.
    with TemporaryDirectory(dir=model.BASE) as directory:
        path = Path(directory)/"gate.json"
        evidence = path.with_name("calib-evidence.json")
        save(evidence,[])
        words = ctx.words(u)
        native = parent.analyzer.candidates(target["hedef"])
        keys = tuple(sorted({p["key"] for p in native["paths"]}))
        original = parent.scorer.parent.score(words,u.index,keys)
        assert scorer.score(words,u.index,keys) == original
        for enabled in (False,True):
            save(path,dict(identity=model.identity(parent,scorer),evidence=digest(evidence),enabled=enabled))
            child = model.bind(parent,scorer,path)
            before,after,changed = comparator(parent,child)(target["cumle"])
            j = target["birim"]
            assert changed[j]["predicate"] == "depola" and before[j]["witness"]
            assert after[j]["key"] == encode_key(target["referans_kanonik_yol"])
            assert (after[j]["route"] == "MORPH") == enabled
    print("Hazırlık denetimi geçti. Hedefte puan geri alma, iki A2 durumu, karşı örnekler ve geri çözüm doğrulandı.")
