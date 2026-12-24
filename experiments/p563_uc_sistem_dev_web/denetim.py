"""Kapalı izlerden toplamlar ve P185/P546/P557 adresleri için ikinci sayım."""
from collections import Counter,defaultdict
import csv
import gzip
import json
from experiments.p543_kontrollu_a3.dosya import digest,read,table,require
from .hazirla import FILES,ARMS,SETS,WORDS,PAIRS,FLAGS
from .veri import control
from .olcum import LEVELS
from .rapor import report

def hashes(out):
    return {name:digest(out/name) for name in FILES}

def records(f):
    with gzip.open(f,"rt",encoding="utf-8-sig",newline="") as fp:
        yield from csv.DictReader(fp,delimiter="\t")

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["preparation"]==tag and obj["models"]==cfg["models"] and
            obj["thresholds"]==cfg["thresholds"] and obj["a1_contract_id"]==cfg["models"]["A"]["a1"]
            and all(obj[k]==v for k,v in FLAGS.items()),"Sonuç sözleşmesi")
    names=read(out/"kontroller.json")["checks"]
    require(len(names)==len(set(names))==checks,"Kayıtlı kontroller")
    ev=obj["evaluation"]
    wanted=control()
    panel={w["address"]:w for w in table(out/"panel_515.tsv")}
    require(panel.keys()==wanted.keys() and len(panel)==515,"515 adres denetimi")
    extras={k for k,v in wanted.items() if v["subset"]=="additional"}
    require(len(extras)==5 and table(out/"bes_kazanim.tsv")==[r for k,r in panel.items() if k in extras],
            "Beş ek konum")
    totals=defaultdict(Counter)
    docs=defaultdict(Counter)
    controls=defaultdict(Counter)
    addresses=set()
    changed=set()
    wrong=set()
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        k=r["panel"]
        require(a not in addresses and k in SETS and a==f"{k}/{r['sentence']}/{r['start']}:{r['end']}",a)
        addresses.add(a)
        if r["changed"]=="True":
            changed.add(a)
        for arm in ARMS:
            status=r[arm+"_state"]
            if status=="wrong":
                wrong.add(a)
            c=totals[k+"_full",arm]
            c[status]+=1
            c["correct_rejected"]+=int(r[arm+"_correct_rejected"]=="True")
            c["n"]+=1
            docs[k+"_full",arm,r["document"]][status]+=1
            if k=="P225":
                root=r[arm+"_root"]
                totals["P225_root",arm][root]+=1
                totals["P225_root",arm]["n"]+=1
                docs["P225_root",arm,r["document"]][root]+=1
            if a in panel:
                ref=wanted[a]
                p=panel[a]
                require(r["reference"]==p["reference"]==ref["reference"] and p["subset"]==ref["subset"]
                        and p[arm+"_state"]==status and p[arm+"_ids"]==r[arm+"_ids"] and
                        r[arm+"_choice"]==p[arm+"_choice"],a+" panel izi")
                hit=r[arm+"_choice"]==r["reference"] and (k=="DEV" or r[arm+"_chosen_ids"]==r["full_ids"])
                accepted=r[arm+"_route"]=="MORPH"
                require(hit==(r[arm+"_proposal_match"]=="True") and (hit and accepted)==(status=="correct"),
                        a+" panel önerisi")
                target=ref["subset"]!="open"
                for part in ("all",k,ref["subset"]):
                    ctrl=controls[part,arm]
                    ctrl["target"]+=int(target)
                    ctrl["correct"]+=int(hit and accepted)
                    ctrl["retained"]+=int(target and hit and accepted)
                    ctrl["proposal"]+=int(hit)
                    ctrl["target_proposal"]+=int(target and hit)
                    ctrl["lost_bpe"]+=int(target and not accepted)
                    ctrl["lost_wrong"]+=int(target and accepted and not hit)
                    ctrl["recovered"]+=int(not target and hit and accepted)
                    ctrl["same_ids"]+=int(target and accepted and hit and json.loads(r[arm+"_ids"])==ref["expected_ids"])
                    ctrl["n"]+=1
    require(len(addresses)==sum(WORDS.values())==ev["positions"] and wanted.keys()<=addresses,"Kaynak kapsamı")
    require(len(changed)==ev["changed"] and changed=={r["address"] for r in records(out/"degisimler.tsv.gz")}
            and wrong=={r["address"] for r in table(out/"yanlis_kabuller.tsv")},"Değişim adresleri")
    for (part,arm),c in controls.items():
        require(all(ev["control"][part][arm][m]==v for m,v in c.items()),part+" panel sayıları")
    for name,level in LEVELS:
        dataset=name+"_"+level
        q=ev["reports"][dataset]
        for arm in ARMS:
            t=q["totals"][arm]
            c=totals[dataset,arm]
            require(all(c[m]==t[m] for m in ("n","correct","wrong","unknown","bpe","split"))
                    and (level=="root" or c["correct_rejected"]==t["correct_rejected"]),dataset+" toplamlar")
            for doc,counts in q["documents"].items():
                require(all(docs[dataset,arm,doc][m]==counts[arm][m] for m in ("correct","wrong","unknown","bpe","split")),
                        dataset+" belge")
        for a,b in PAIRS:
            for key,v in q["paired"][b+"-"+a]["delta"].items():
                require(v["net"]==totals[dataset,b][key]-totals[dataset,a][key]==v["added"]-v["removed"],
                        dataset+" eşlenmiş fark")
    require(len(table(out/"karsilastirma.tsv"))==9 and len(table(out/"belgeler.tsv"))==3*(36+512*2),
            "Tablo satırları")
    require((out/"SONUC.md").read_text("utf8")==report(obj),"Rapor")
    return obj
