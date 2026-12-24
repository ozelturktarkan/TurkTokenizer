"""Yayımlanan dosyaların ve daha önce ölçülen kararların yerel dökümü."""
from collections import Counter
from pathlib import Path
import csv,gzip,json
from yayin import HERE,OUT,REPO,MAIN,README,TAG,FILES,PIN,read,save,digest,need

EXP=HERE.parent
A=EXP/"p567_dort_grup_kabul/runs/20261223T224504190559Z"
B=EXP/"p570_iyelik_ve_belirtme/runs/20261224T000601079683Z"
C=EXP/"p571_ortak_motor/runs/20261224T015500786974Z"
def table(folder,key):
    path=folder/key
    need(digest(path)==read(folder/"receipt.json")["outputs"][key],key)
    with (gzip.open if key.endswith(".gz") else open)(path,"rt",encoding="utf-8-sig",newline="") as s:
        rows=list(csv.DictReader(s,delimiter="\t"))
    index={r["address"]:r for r in rows}
    need(len(index)==len(rows),key+" yinelenen adres")
    return index

def inventory():
    remote=read(HERE/"yayin.json")
    before=read(HERE/"once.json")
    need(remote["tag"]==TAG and remote["prerelease"] and not remote["draft"] and
         remote["main"]==before["main"]==MAIN and remote["readme"]==before["readme"]==README and
         remote["notes"]==digest(HERE/"SURUM-NOTLARI.md") and remote["url"]=="https://github.com/"+REPO+"/releases/tag/"+TAG,"GitHub kaydı")
    need(sorted(a["name"] for a in remote["assets"])==sorted(FILES),"Yayın dosyaları")
    for a in remote["assets"]:
        f=OUT/a["name"]
        need(a["digest"]=="sha256:"+digest(f) and a["size"]==f.stat().st_size,f.name)
    need(read(OUT/"receipt.json")["exact"] and digest(OUT/FILES[0])==PIN,"Temiz kurulum")
    allrows=table(C,"kararlar.tsv.gz")
    past=table(A,"inceleme_398.tsv")
    pairs=table(B,"inceleme_165.tsv")
    cases=[]
    for address,r in allrows.items():
        if r["p571_state"]!="wrong":
            continue
        old=past[address]
        need(r["p571_route"]=="MORPH" and r["p571_choice"]==old["p185"] and
             all(old[k]==r[k] for k in ("reference","raw","a1","panel")) and r["same"]=="True",address)
        alt=old["alternative"]
        group=old["group"]
        need((group=="aday eksik")== (r["a1"]=="absent"),address)
        if alt=="match":
            need(old["alt"]==r["reference"] and json.loads(old["alt_ids"]) and r["a1"]=="present",address)
        bucket=("parçacık" if old["particle"]=="True" else "diğer eksik") if group=="aday eksik" else (
            "doğrulanmış rakip" if alt=="match" else "yeni seçim kanıtı gerekli")
        case={k:r[k] for k in ("address","panel","raw","context","p571_choice","reference","a1")}
        case.update(group=group,bucket=bucket,alternative=alt,prior_reason=old["reason"],
                    p570_narrow=pairs.get(address,{}).get("dar_effect",""))
        cases.append(case)
    need(len(allrows)==28450 and len(cases)==388 and len(past)==398,"P571 kapsamı")
    groups=Counter(x["group"] for x in cases)
    buckets=Counter(x["bucket"] for x in cases)
    need(list(sorted(groups.values()))==[72,98,102,116] and buckets["doğrulanmış rakip"]==42
         and buckets["parçacık"]==22 and buckets["yeni seçim kanıtı gerekli"]==248,"Döküm")
    with (HERE/"yerel_388.tsv").open("w",encoding="utf-8-sig",newline="") as s:
        w=csv.DictWriter(s,delimiter="\t",fieldnames=list(cases[0]))
        w.writeheader()
        w.writerows(cases)
    lines=["# P573 · GitHub ön sürümü ve 388 yanlış kabul","",
        f"[{TAG}]({remote['url']}) yayımlandı. ZIP ve SHA-256 dosyası GitHub özetleriyle eşleşti.",
        "Ana dalın commit kimliği ve ana sayfadaki README aynı kaldı. Yerel hata dökümü paylaşılmadı.","",
        "| Grup | DEV | P225 | Toplam | P567'de doğrulanmış doğru alternatif |",
        "|---|---:|---:|---:|---:|"]
    for k in ("kök","kök türü","ek zinciri veya son tür","aday eksik","Toplam"):
        group=[x for x in cases if k=="Toplam" or x["group"]==k]
        counts=Counter(x["panel"] for x in group)
        n=sum(x["alternative"]=="match" for x in group)
        lines.append(f'| {k} | {counts["DEV"]} | {counts["P225"]} | {len(group)} | {n} |')
    lines+=["","290 konumda doğru aday P21 havuzunda. 42 konumda P567 daha önce fiziksel kimlikleri de doğrulanmış bir alternatif önermişti. "
            "Bunlar kazanım sayılmadı. Geriye kalan 248 konumda seçici için ek kanıt gerekiyor.",
            "","98 konumda kaynak yolu adaylarda yok. Bunların 22'si soru parçacığı ve sıfır ek fiil ayrımıyla ilgili. "
            "Aynı yapıda 72 doğru kabul olduğu için toplu ret riskli. 76 diğer eksik ayrı tutuldu.",
            "","P570 dar öneri kolu 15 kazanımla birlikte bir doğru kaybı üretiyordu. “Derin bir krizi tetiklemesiyle” örneğinde "
            "belirtme okuması dilbilgisel açıdan mümkün. Kaynak iyelik gösterdiğinden kayıt ayrıca incelenmeli. Etiket değiştirilmedi.",
            "","Bu sayılar mevcut DEV ve P225 karşılaştırmalarından türetildi. Yeni bir eğitim, model çalıştırması veya bağımsız test yapılmadı.",""]
    (HERE/"SONUC.md").write_text("\n".join(lines),encoding="utf8")
    save(HERE/"receipt.json",dict(phase="P573",state="COMPLETE",release=remote,groups=dict(groups),buckets=dict(buckets),
       inputs={q.name:digest(q/"receipt.json") for q in (A,B,C,OUT)},
       files={k:digest(HERE/k) for k in ("SONUC.md","yerel_388.tsv","SURUM-NOTLARI.md","once.json","yayin.json","yayin.py","inceleme.py")},
       readme_changed=False,training=False,sealed_test_used=False,independent_result=False))
    print(groups,buckets)
if __name__=="__main__":
    inventory()
