"""P557 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p556_kosul_kisi_ve_obek import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
INPUT=old.INPUT
NATURAL="2.1.1243/1"
RUN=PREV/"runs/20261223T172506849464Z"
PIN="b31301349a8a4184ff8cc6c1ec7ade7fb8d396b66facc96cf0997daf4298da26"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
P549,INDEX=old.P549,old.INDEX
BASE=ROOT/"experiments/p547_uc_desen_train/runs/20261223T044354851979Z/train_karsilastirma.tsv"
FLAGS=dict(old.FLAGS)
OUTPUTS=("bag_izleri.json","bag_42.tsv","ek_yollari.tsv","acik_16.tsv","uyusmazlik_1.tsv","koruma_25.tsv","diger_67.tsv","tarama.json","gecisler.tsv","ciftler.tsv","koruma_22.tsv","dagilim.tsv","kaynak_dagilimi.tsv","karsit_tur.tsv","kollar.tsv","kontroller.json","oneriler.json","oneri_makbuzu.json","takdirde_21.tsv","aday_izleri.tsv","tur_18.tsv",
         "soru_2.tsv","koruma_17.tsv","karsit_9.tsv","sifat_fiil_110.tsv","ayri_4.tsv","kontrol_146.tsv","panel_515.tsv","BAGLANTILAR.md","sonuclar.json","SONUC.md")


def sources():
    pins={}
    def pin(f,want):
        k=rel(f)
        require(f.resolve().is_relative_to(ROOT) and pins.get(k,want)==want and
                (k in pins or digest(f)==want),k)
        pins[k]=want
    f=PREV/"kosu_inceleme_makbuzu.json"
    pin(f,PIN)
    note=read(f)
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P556 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==125 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P556 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                BASE,PREV/"inceleme_42.tsv",INPUT/"girdiler.json",INPUT/"referans.json",INDEX,P549/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


REFERENCE={
"2.1.2056/5":["tanım","","Ad öbeği biçimindeki tanım kopyası ile bitiyor."],
"2.1.3166/0":["iyeliksiz","","Çakışma için iyelikli koşul dalı açılmaz."],
"2.1.3421/5":["açık","gösterir","Özneden sonraki virgül."],
"2.1.3428/4":["açık","yararlıdır","Sıfat ve ek fiil."],
"2.1.4686/0":["açık","iyidir","Karşılaştırma sonunda ek fiil."],
"3.90.77/8":["alıntı","","Tırnaktan sonraki yargıya taşma."],
"3.97.32/7":["eşgüdüm","aranmış","Yeni koşuldan önceki ilk eşgüdümlü yargı."],
"3.97.30/5":["eşgüdüm","olamıyor","Ama öncesindeki ilk yargı. Sonraki araştırılıyor ayrıca izlenir."],
"3.97.47/8":["eşgüdüm","hesaplanıyor","Ve öncesindeki ilk yargı. Sonraki yapılıyor ayrıca izlenir."],
"3.111.61/2":["açık","vaadetmekte","Özgün yazım korunur. Aday kapsamı ayrı."],
"3.176.4/11":["başlık","","Numaralı başlıktan metin cümlesine geçme."],
"3.176.21/10":["başlık","","Numaralı başlığı sonraki cümlenin yükleminden ayır. Eski çekim yollarını ayrıca denetle."],
"3.176.30/14":["açık","gerekmektedir","Ara alıntı ve virgüllerden sonraki son çekim."],
"3.192.19/2":["açık","belirtiliyor","Ad kökünden fiil ve sıralı yan cümleler."],
"3.267.10/16":["açık","çalışılacak","Uzun öbek ve araç bildiren yan yapı."],
"3.267.21/12":["açık","alınacak","Virgül öncesi ad ile çekimli fiil rakibi."],
"3.267.25/13":["açık","yapılacak","Özne virgülle ayrılmış."],
"3.300.41/3":["açık","olur","Yalın ad ve yargı sonundaki geniş zaman."],
"3.314.32/8":["açık","koruyacak","Ad kökünden fiil, belirtili nesne ve gelecek zaman."]
}
def freeze_ref(data):
    result=[]
    for r in data:
        k=r["address"]
        sid,i=k.split("/")
        role,raw,why=REFERENCE.get(k,("açık",r["outer"],"P556 bağlantısı ile aynı yargı."))
        seq=r["context"].split(" ")
        assert seq[int(i)]==r["raw"] and seq[int(i)+1].lower()==r["spelling"],(k,r["raw"])
        matches=[j for j,t in enumerate(seq)if j>int(i) and t==raw] if raw else []
        assert len(matches)==int(bool(raw)),(k,raw,matches)
        expected=f"{sid}/{matches[0]}" if raw else ""
        if k not in REFERENCE:
            assert expected==r["outer_address"],k
        result.append(dict(address=k,role=role,expected=expected,word=raw,note=why))
    assert len(result)==42 and len([r for r in result if r["word"]])==37
    return result


def plan():
    rows=table(PREV/"inceleme_42.tsv")
    package=read(RUN/"tarama.json")
    prior=read(RUN/"sonuclar.json")
    take={w["address"] for w in rows}
    require(len(take)==len(rows)==42 and sum(bool(w["possessive"])for w in rows)==41
        and Counter(w["outer_ref"] for w in rows)=={"uyum":25,"yok":16,"uyuşmazlık":1},
        "42 kaynak, 25 bağ, 16 erteleme ve 1 uyuşmazlık")
    require(prior["protection"]["all_kept"] and prior["sweep"]["retained"]==17
        and prior["sweep"]["preserved"]==22 and prior["protection"]["control_kept"]==142
        and prior["protection"]["panel_kept"]==489,"P556 koruma")
    # Karar aşaması 109 konumun tamamını görür. Hedef küme ve beklentiler ölçüme kadar ayrıdır.
    raw=[{k:w[k]for k in ("marker","hit","document","spelling","context")} for w in package["rows"]]
    require(len(raw)==109 and len({w["hit"]for w in raw})==109 and
            take<={w["address"] for w in package["rows"]},"P556 gözlem kapsamı")
    save(HERE/"girdiler.json",dict(summary=package["summary"],rows=raw))
    save(HERE/"beklentiler.json",dict(author="agent_draft",targets=freeze_ref(rows)))
    return dict(phase="P557",source_run=RUN.name,components=prior["components"],review="agent_draft",
        raw=109,targets=42,possessed=41,bare=1,previous_hits=25,previous_missing=16,
        previous_conflict=1,expected_links=37,expected_holds=5,comparisons=67,window=64,
        known=22,initial=18,protected_retry=17,controls=146,protect=142,panel=515,protected=489,
        development_only=True,reference_stage="after_trace",**FLAGS)


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    pins=sources()
    save(HERE/"plan.json",plan())
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    names=[n.args[0].value for n in ast.walk(tree)if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(names)==len(set(names)),"Sınama adları")
    old_count=read(RUN/"receipt.json")["checks"]
    names=["P556 · "+v for v in read(RUN/"kontroller.json")["checks"]]+names
    require(old_count==125 and len(names)==len(set(names)),"P556 ve P557 sınama adları")
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json","beklentiler.json","girdiler.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P557.md")
    save(HERE/"preparation.json",dict(phase="P557",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P557",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P557 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),"P557")


if __name__=="__main__":
    build()
