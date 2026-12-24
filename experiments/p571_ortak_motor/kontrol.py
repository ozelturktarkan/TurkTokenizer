"""Başlatıcının kullanıcı oturumunda çalıştırdığı sözleşme ve metin kontrolleri."""
from .hazirla import require
from .motor import ARMS,Admission,verify_emission
from .izler import marker

def tests(cfg,engine):
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    check("Tek kararlı A1",engine.a1_contract_id==cfg["engine"]["a1"] and
          all(v["a1"]==engine.a1_contract_id for v in cfg["models"].values()))
    check("Üç bileşen",tuple(engine.components)==ARMS and engine.models==cfg["models"])
    check("Kapı ve seçici bağı",all(g.scorer_id==engine.models[k]["a3"] and
          g.model_id==engine.models[k]["a2"] for k,(_,g) in engine.components.items()))
    check("Yeni motor kimliği",engine.layers==cfg["engine"] and engine.layers["a2"].startswith("P571:"))
    check("P185 seçicisi",engine.layers["a3"]==cfg["models"]["P185"]["a3"])
    check("İki sabit eşik",engine.thresholds==cfg["thresholds"] and len(engine.thresholds)==2)
    check("Kimlik uzayı",len(engine.codec.entries)==345127)
    check("Sabit sürüm",not cfg["production_changed"] and not cfg["training_applied"] and
          not cfg["calibration_applied"] and not cfg["p570_rules"])
    check("Girdi makbuzu",marker("p","D","x",["a"])!=marker("p","D","x",["b"]))
    check("Sürüm makbuzu",marker("p","D","x",["a"])!=marker("q","D","x",["a"]))
    check("Kabul",Admission("x",True).decide("a",{"path":{"key":"x"}},True,True)["accepted"])
    check("Ret",not Admission("x",False).decide("a",{"path":{"key":"x"}},True,True)["accepted"])
    try:
        Admission("x",True).decide("a",{"path":{"key":"y"}},True,True)
    except ValueError:
        check("Aday değiştirme engeli",True)
    else:
        raise ValueError("Yabancı aday kabul edildi")
    samples=[
        ("boş",""),("boşluk","  \t\r\n"),("Türkçe","Çocuklar sessizce geldiler."),
        ("kesme","İzmir’deki öğrencilerin bir bölümü geldi."),
        ("öbek","Onların elektronik nüfus cüzdanları var."),
        ("ikileme","Sık sık yürür, yavaş yavaş döneriz."),
        ("bağlam","Kıyıda yer alan küçük evleri gördük."),
        ("korunmuş","Örnek https://example.org/a?b=1 ve isim@example.org"),
        ("karma","(12,5)\tBÖLÜMÜ…\r\nIğdır 🌿")]
    for name,text in samples:
        first=engine.analyze_sentence(text)
        ids=first["input_ids"]
        verify_emission(text,ids,first["spans"],engine.codec)
        check(name+" · geri çözüm",engine.decode(ids)==text and first["raw"]==text)
        check(name+" · tekrar",ids==engine.encode(text))
        check(name+" · katmanlar",first["layers"]==cfg["engine"] and not first["production_selected"])
        check(name+" · yol",all((s["route"]=="BPE" and not s["accepted_path"]) or
              (s["route"]=="MORPH" and s["accepted_path"]==s["proposal"]["path"])
              for s in first["spans"]))
    return passed
