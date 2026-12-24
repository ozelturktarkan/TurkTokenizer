"""Quick structural checks. Do not load P185 or fit an A2."""
import json
from context_p21 import prepare_text
from .model import BASE, nominal_twin, witness
from .pilot import calib_contexts, material, next_text
from stable_p21 import ROOT, digest
from experiments.p198_input_lm.data import read


def check():
    panel = material()
    for name, sha in read(BASE/"preparation.json")["inputs"].items():
        assert digest(ROOT/name) == sha, name
    fit_docs, texts = calib_contexts(panel)
    cut_docs = {d for d,_ in texts} - fit_docs
    adjacent = sum(bool(next_text(d,s,texts)) for d,s in texts)
    print(f"CALIB: {len(fit_docs)} uyum, {len(cut_docs)} eşik belgesi; {adjacent} ardışık cümle çifti.")
    for c in panel:
        if c["role"] == "target":
            assert nominal_twin(c["baseline"]["key"]) == c["gold"]
        assert json.loads(c["gold"])[0] and len(c["ids"]) > 0

    def local(text, raw, after=""):
        ctx = prepare_text(text)
        u, = (u for u in ctx.units if text[u.start:u.end] == raw)
        return witness(ctx.words(u), u.index, after)

    assert local("Bahçedeki çekilişi kazanan konuk geldi.", "çekilişi")
    assert not local("Çekilişte konuştular. Konser büyük ödül kazandı.", "Çekilişte")
    assert not local("Çekilişe gitmeden önce birine hediye verdi.", "Çekilişe")
    toy = "Bisiklet üreticisi iki örnek için bir çekiliş düzenlemek üzere anlaştı."
    assert local(toy, "çekiliş", "Kazananlar bisikletlerini teslim aldı.")
    assert not local(toy, "çekiliş", "Kazananlar arabalarını teslim aldı.")
    assert not local(toy, "çekiliş")
    assert not local("Kütüphanenin açılışı için kitap hediye edildi.", "açılışı")
    assert not local("Ordunun geri çekilişine katılmış.", "çekilişine")
    docs = {("3.1","3.1.5"):"komşu", ("3.2","3.2.6"):"başka belge"}
    assert next_text("3.1","3.1.4",docs) == "komşu" and not next_text("3.1","3.1.5",docs)
    print("P227 hazırlığı doğrulandı. Beş hedef, iki kontrol, yakın bağ ve belge sınırı. Eğitim başlatılmadı.")
