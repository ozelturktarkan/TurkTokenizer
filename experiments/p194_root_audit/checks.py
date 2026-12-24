"""Fast synthetic preparation checks, with no corpus scoring or Kalbur pilot execution."""
from types import SimpleNamespace
import json
from unittest.mock import patch

from experiments.p194_root_audit import pilot
from experiments.p194_root_audit.witness import Witness, normal, vote, effect


def check():
    witness=Witness(["kitap IS YUM","burun IS DUS","renk IS YUM_NK","dal IS","dalga IS",
                     "gel FI","gelme IS","asıl SI YAL","dev IS"],
                    ["ı IS","u IS","i IS","sı IS","gası IS","meler FI","ler IS","lini SI","lık IS"],
                    ["kitabı,kitap:ı","kitabı,kitap:ı","dalgası,dalga:sı","dalgası,dal:gası"])
    assert normal("IŞIK")== "ışık" and normal("İZ")=="iz"
    for raw,root in (("kitabı","kitap"),("burnu","burun"),("rengi","renk"),("dev","dev")):
        assert witness.dictionary(raw)=={root}
    assert not witness.dictionary("kitablık")
    assert not witness.dictionary("asıl"+"lini")
    assert witness.dictionary("dalgası")=={"dal","dalga"}
    assert witness.listed["dalgası"]=={"dal","dalga"}
    assert not witness.dictionary("liste")
    for external,why in (({"x","z"},"ambiguous"),({"z"},"outside_candidates"),(set(),"no_evidence")):
        assert vote("x",{"x","y"},external)==("x",why)
    assert vote("x",{"x"},{"y"})==("x","same_root")
    assert vote("x",{"x","y"},{"y"})==("y","switch")
    assert vote("x",{"x","y"},{"x"})==("x","supports_baseline")
    assert effect("x","y","x")=="lost" and effect("x","y","y")=="fixed"
    assert effect("x","y",None)=="unscored" and effect("x","y","z")=="wrong_to_wrong"
    assert pilot.document_roles(["2","1","3","4"])==pilot.document_roles(["4","3","2","1"])
    assert not any(map(pilot.observed,["İlham","kök'ün","iki2"]))
    def make_path(root):
        return dict(key=json.dumps([root,"NOUN",[],"NOUN"]),root_pos="NOUN",final_pos="NOUN")
    paths=[make_path("kit"),make_path("kitap")]
    parent=SimpleNamespace(analyzer=SimpleNamespace(candidates=lambda raw:{"paths":paths,"search_complete":True}),
                           ranker=SimpleNamespace(choose=lambda *args:{"path":paths[0]}), codec=None,
                           gate=SimpleNamespace(decide=lambda *args:{"reason":"P180_BPE"}))
    docrows=[("d"+str(i),{"sent_id":"s"+str(i),"text":"kitabı"},
              [["1","kitabı",root,"NOUN"]]) for i,root in enumerate(("kitap","kit","defter"))]
    roles={"IMST:d0":"A","IMST:d1":"B","IMST:d2":"A"}
    with (patch.object(pilot,"imst_plan",return_value=(roles,set(),set(),set())),
          patch.object(pilot,"blocks",return_value=docrows),patch.object(pilot,"encodable",return_value=True)):
        rows,_=pilot.primary(parent,witness,lambda phase:None)
    s=pilot.summary(rows,"dictionary")
    assert s["counts"]["positions"]==3 and s["counts"]["fixed"]==1 and s["counts"]["lost"]==1
    assert s["counts"]["unscored"]==1 and s["counts"]["net"]==0 and s["reasons"]["switch"]==3
    print("P194 hazır. Sentetik doğru/yanlış, çekimserlik, belge ayrımı ve aynı kök kontrolleri geçti.")
