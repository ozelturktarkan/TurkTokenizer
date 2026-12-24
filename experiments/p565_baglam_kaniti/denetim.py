"""Sayım denetimi. Dosyaları kaynak kayıtlarına ve birbirine bağla."""
from collections import Counter,defaultdict
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import ARMS,FAMILIES,RUN,DIFF,FILES,A1,FLAGS,require,read,digest,stream,table
from .izler import closed
from .rapor import report

def hashes(out):
    return {f:digest(out/f) for f in FILES}

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["models"]==cfg["models"] and obj["preparation"]==tag and obj["a1_contract_id"]==A1
            and obj["source_run"]==RUN.name and all(obj[k]==v for k,v in FLAGS.items()),"P565 kaydı")
    ev=obj["evaluation"]
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"Ön sınamalar")
    meta=closed(out,tag)
    require(sum(len(t["trace"]) for t in stream(out/"izler.jsonl.gz"))==meta["slots"],"Karar sayısı")
    prev={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cases={r["address"]:r for r in table(DIFF)}
    seen={}
    docs=defaultdict(Counter)
    parts=defaultdict(set)
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        old=prev.pop(a)
        require(a not in seen and all(r[k]==old[k] for k in ("raw","subset","shared","document","panel","a1",
                "reference","p185","expected_ids","shadow_hit","shadow")) and
                r["family"]==cases.get(a,{}).get("family",""),a+" kaynak")
        seen[a]=r
        def result(record,k):
            return tuple(record[k+"_"+x] for x in ("state","route","ids","root"))
        for k in ARMS:
            if k!="p565":
                require(result(r,k)==result(old,k),a+" önceki karar")
            docs[r["panel"]+"_full",r["document"],k][r[k+"_state"]]+=1
            if r["panel"]=="P225":
                docs["P225_root",r["document"],k][r[k+"_root"]]+=1
        current=result(r,"p565")
        b=result(r,"baglam")
        x=result(r,"P185")
        require(current in (x,b) and (current!=b)==(r["changed"]=="True"),a+" fiziksel yol")
        if current!=b:
            require(a in cases,a+" beklenmeyen değişim")
            parts["changed"].add(a)
        label="stable"
        if x!=b:
            if x[0]=="bpe":
                label="gained" if b[0]=="correct" else "added_wrong"
            else:
                label={"wrong":"blocked","correct":"lost","unknown":"unknown_to_bpe"}[x[0]]
        require(label==r["previous"],a+" P564 geçişi")
        for key in ("all",r["panel"],label):
            parts[key].add(a)
        if a in cases:
            parts[r["family"]].add(a)
            if r["family"] in FAMILIES:
                parts["focus"].add(a)
        else:
            parts["outside"].add(a)
        if r["subset"]:
            parts[r["subset"]].add(a)
            parts["panel"].add(a)
        if x[0]=="correct":
            parts["protected"].add(a)
        if r["shared"]=="True":
            parts["shared"].add(a)
    require(not prev and len(seen)==28450 and len(parts["focus"])==63 and
            parts["focus"]|parts["diger"]==cases.keys(),"63 ve 49")
    for filename,key in (("inceleme_63.tsv","focus"),("kontrol_49.tsv","diger"),("panel_515.tsv","panel"),
             ("degisenler.tsv","changed"),("kazanim_46.tsv","gained"),("engellenen_17.tsv","blocked"),
             ("kayip_42.tsv","lost"),("yeni_yanlis_4.tsv","added_wrong"),("koruma_21975.tsv.gz","protected"),
             ("ortak_ret_4218.tsv.gz","shared")):
        f=out/filename
        todo=parts[key].copy()
        for r in (records(f) if filename.endswith(".gz") else table(f)):
            todo.remove(r["address"])
            require(seen[r["address"]]==r,filename)
        require(not todo,filename+" eksik kayıt")
    for g,arms in ev["counts"].items():
        for k,v in arms.items():
            rows=[seen[a] for a in parts[g]]
            by=Counter(r[k+"_state"] for r in rows)
            require(len(rows)==v["n"] and all(by[j]==v[j] for j in ("correct","wrong","bpe","unknown","split")),
                    g+" "+k+" toplam")
            require(v["kept_gain"]==sum(seen[a][k+"_state"]=="correct" for a in parts[g]&parts["gained"])
               and v["kept_block"]==sum(seen[a][k+"_state"]=="bpe" for a in parts[g]&parts["blocked"])
               and v["recovered"]==sum(seen[a][k+"_state"]=="correct" for a in parts[g]&parts["lost"])
               and v["removed_wrong"]==sum(seen[a][k+"_state"]=="bpe" for a in parts[g]&parts["added_wrong"])
               and v["retained"]==sum(seen[a][k+"_state"]=="correct" for a in parts[g]&parts["protected"])
               and v["same"]==sum(r[k+"_state"]=="correct" and r[k+"_ids"]==r["expected_ids"] for r in rows
                                   if r["expected_ids"]),g+" "+k+" koruma")
    for v in ev["counts"]["all"].values():
        require(v["target"]==v["proposal"]==489 and v["correct"]==v["retained"]+v["new_correct"]
                and v["wrong"]==415+v["new_wrong"]-v["stopped"],"Kimlikler ve genel toplam")
    totals=defaultdict(Counter)
    for row in table(out/"belgeler.tsv"):
        key=row["dataset"],row["document"],row["arm"]
        c=docs.pop(key)
        require(sum(c.values())==int(row["n"]) and all(int(row[j])==c[j] for j in
                ("correct","wrong","unknown","bpe","split")),str(key))
        totals[key[0],key[2]].update(c)
    require(not docs,"Belge eksik")
    for name,arms in ev["levels"].items():
        for k,t in arms.items():
            c=totals[name,k]
            require(sum(c.values())==t["n"] and all(c[j]==t[j] for j in ("correct","wrong","unknown","bpe","split")),
                    name+" "+k)
    require((out/"SONUC.md").read_text("utf8")==report(obj),"Sonuç raporu")
