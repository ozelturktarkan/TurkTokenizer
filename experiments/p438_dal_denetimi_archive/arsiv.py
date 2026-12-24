"""P438 · Yalnız mühürlü dosyaları okur. Deney ve çözümleyici çalıştırmaz."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import io
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PINS = {416:"7543c5a992d1903fc04ac18b7206272d02a675ee3a6605e40848c1f1b4dbe8e6",
        417:"c81efb1300c0130267348459d7eaab9c99840f59deb5cf614122d6fa4add02fa",
        437:"aefc5339cd6b62095fc2cde3c5adf96e6c7378520b8871d9ba5fe7e85b8db45a"}
LABELS = dict(verified="Doğrulanmış",partial="Kısmen çözülmüş",open="Çözülmemiş",
              semantic="Anlam veya gönderge gerekiyor")
SOURCES = {}
BASE = {}
RUN = {}
PAPERS = {}
RECORDS = {}
FLAGS = dict(phase="P438",archive_only=True,agent_draft=True,training_ready=False,
             independent_evaluation=False,training_applied=False,calibration_applied=False,
             production_changed=False,applied=False,sealed_test_used=False,experiment_started=False,
             reference_changes=0,a1_contract_id=A1)


def require(ok,what):
    if not ok:
        raise ValueError(str(what))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def pin(path,expected=None):
    path = path.resolve()
    rel = path.relative_to(ROOT).as_posix()
    if rel not in SOURCES:
        SOURCES[rel] = sha(path)
    require(expected is None or SOURCES[rel]==expected,rel)
    return path


def text(path):
    return pin(path).read_text(encoding="utf-8-sig")


def read(path):
    return json.loads(text(path))


def pack(v):
    return json.dumps(v,ensure_ascii=False,indent=2)+"\n"


def links(n,file):
    return "../"+BASE[n].name+"/"+file


def existing():
    for n in range(416,438):
        folder, = HERE.parent.glob(f"p{n}_*")
        BASE[n]=folder
    for n in PINS:
        receipt=read(pin(BASE[n]/"receipt.json",PINS[n]))
        if n==437:
            require(receipt["archive_only"] and not receipt["training"] and not receipt["sealed_test_used"],n)
            outputs=receipt["files"]
        else:
            require(receipt["a1_contract_id"]==A1 and not receipt["applied"] and
                    not receipt["training_applied"] and not receipt["sealed_test_used"],n)
            outputs=receipt["output_sha256"]
        for f,h in outputs.items():
            pin(ROOT/f,h)
    stable=read(ROOT/"releases/selected.json")
    lock=read(pin(ROOT/"releases/p21-stable/lock.json",stable["lock_sha256"]))
    require(stable["A1_optimization_closed"] and lock["a1_contract_id"]==A1 and
            lock["vocabulary_size"]==345127,"P21")
    for n in range(418,437):
        folder=BASE[n]
        note=read(folder/("inceleme_makbuzu.json" if n==418 else "kosu_inceleme_makbuzu.json"))
        tag=text(folder/"LATEST_COMPLETE.txt").strip()
        require(tag==note["run"] and re.fullmatch(r"\d{8}T\d+Z",tag),n)
        run=folder/"runs"/tag
        state=read(folder/"status.json")
        require(state["state"]=="COMPLETE" and state["run"]=="runs/"+tag,n)
        prep=read(pin(folder/"preparation.json",note["preparation_sha256"]))
        receipt=read(pin(run/"receipt.json",note["receipt_sha256"]))
        require(receipt["preparation"]==note["preparation_sha256"] and
                receipt["a1_contract_id"]==prep["a1_contract_id"]==A1 and
                not any(receipt.get(k) for k in ("applied","sealed_test_used","production_changed",
                                                 "training_applied","model_training")),n)
        for base,table in ((run,receipt["outputs"]),(folder,note["outputs"]),(ROOT,prep["package"])):
            for file,digest in table.items():
                pin(base/file,digest)
        RECORDS[n]=[run/f for f in receipt["outputs"] if not f.endswith(".md")]
        review,=[file for file in note["outputs"] if file.endswith(".md")]
        PAPERS[n]=links(n,review)
        RUN[n]=run
    for p in ("arsiv.py","notlar.tsv","sablon.html","YONTEM.md"):
        pin(HERE/p)
    pin(ROOT/"DEVAM-NOKTASI-P438.md")


def catalog():
    rules=read(BASE[416]/"kurallar.json")["rules"]
    families={r["id"]:r for r in rules if r["id"].startswith("K")}
    originals={f"{fam}.{ordinal}":v for fam,r in families.items()
               for ordinal,v in enumerate(r["branches"],1)}
    cards=read(BASE[416]/"kartlar.json")["rows"]
    by_card={c["card_id"]:c for c in cards}
    require(len(cards)==len(by_card)==1315 and len(families)==19 and len(rules)==24,"Aileler")
    require(all(set(f["anchors"])<=by_card.keys() for f in families.values()),"Kart bağlantıları")
    s=read(BASE[417]/"summary.json")
    require(s["remaining_total"]==0,"Eski inceleme kuyruğu")
    features=read(BASE[417]/"isaretler.json")["features"]
    signs={x["feature"]:x for x in features}
    branches=read(BASE[417]/"dallar.json")["branches"]
    require(len(branches)==len(originals)==62 and set(originals)=={b["id"] for b in branches},"62 dal")
    require(len(features)==len(signs)==98 and Counter(x["level"] for x in features)==s["total"]["signal_counts"],
            "98 işaret")
    seen=defaultdict(list)
    for b in branches:
        code=b["id"]
        fam=code.split(".")[0]
        require(b["family"]==fam and b["title"]==families[fam]["title"],code)
        require(all(b[k]==originals[code][k] for k in ("requires","interpretation","match")),code)
        require(b["relation_only"]==(not b["match"]) and b["needs_semantics"]==bool(b["groups"]["S"]),code)
        require(Counter(b["requires"])==Counter(v for vals in b["groups"].values() for v in vals),code)
        for level,items in b["groups"].items():
            for v in items:
                require(signs[v]["level"]==level,v)
                seen[v].append(code)
        require(set(b["missing_after_BAC"])==set(b["groups"]["Y"]+b["groups"]["S"]),code)
        require(b["single_link"]==(len(b["groups"]["Y"])==1 and not b["groups"]["S"]),code)
    require(seen.keys()==signs.keys() and all(Counter(v)==Counter(signs[k]["branches"]) for k,v in seen.items())
            and sum(map(len,seen.values()))==131,"İşaretlerin ters dizini")
    controls=s["controls"]
    for k,name,count in [("spelling","yazim",3),("no_native_path","aday_eksigi",52)]:
        old=read(BASE[416]/f"kontrol_{name}.json")
        require(len(controls[k])==count and set(controls[k])=={c["position"] for c in old["rows"]},k)
    require(len(set(controls["spelling"]+controls["no_native_path"]))==55,"Kontroller")
    return families,branches,signs,controls


def mentions():
    # Kontrol listesini önceden dört dala daraltma. İsim geçmesi ile uygulama ayrı tutulur.
    index={}
    for n,files in RECORDS.items():
        index[f"P{n}"]={}
        for p in files:
            opener=gzip.open if p.suffix==".gz" else open
            hits=set()
            with opener(p,"rb") as f:
                for line in f:
                    if b"K" in line:
                        hits.update(m.decode("ascii") for m in re.findall(rb"K\d\d\.\d+",line))
            index[f"P{n}"][p.name]=sorted(hits)
    return index


def traces():
    # Bir metin içindeki dal kimliği tek başına etkinleşme sayılmaz.
    # Hedef kayıtları ile koşu sonu sayaçlarını iki ayrı yönden denetle.
    pilot=read(RUN[418]/"hedefler.json")
    modes=read(RUN[419]/"hedefler.json")
    require(len(pilot)==len(modes)==101 and len({r["position"] for r in pilot})==101 and
            [r["position"] for r in pilot]==[r["position"] for r in modes],"Pilot adresleri")
    direct=defaultdict(lambda:dict(synthetic=[],natural={},designed=[]))
    checks=read(RUN[418]/"result.json")["checks"]
    src=text(BASE[418]/"kontrol.py")
    tests={"yalın iyelik":["K03.1","K03.2","K04.2"],
           "çoğul ilgi ve dış belirtme":["K03.1","K05.4","K03.2"]}
    for label,ids in tests.items():
        require(label in checks and label in src,label)
        fragment=src.split('"'+label+'"',1)[0].rsplit("check(",1)[-1]
        require(re.findall(r"K\d\d\.\d+",fragment)==ids,label)
        for k in ids:
            direct[k]["synthetic"].append(label)
    orig=read(RUN[418]/"result.json")["targets"]["states"]
    count=Counter()
    for r in pilot:
        if not r["projection"]:
            continue
        for side in r["projection"].values():
            for k in side["branches"]:
                count[k]+=1
                direct[k]["natural"].setdefault("P418",[]).append(r["position"])
    require(count==Counter(orig["hypothesis"]["branch_uses"]) and not orig["supported"]["total"],"P418")
    reports=read(RUN[419]/"result.json")["modes"]
    for mode,report in reports.items():
        counter=Counter()
        for r in modes:
            case=r["modes"][mode]
            for k in case["branches"]:
                counter[k]+=1
                direct[k]["natural"].setdefault("P419-"+mode,[]).append(r["position"])
        require(counter==Counter(report["targets"]["branch_uses"]),mode)
    rf=reports["RF"]["targets"]
    require(rf["conditional"]==rf["exact"]==rf["key_retained"]==22 and rf["supported"]==0,"P419")
    require(len(set(direct["K03.1"]["natural"]["P419-RF"]))==22 and orig["hypothesis"]["total"]==5,"Pilot")
    require(direct["K03.1"]["natural"]==direct["K03.2"]["natural"],"Bağ yönleri")
    require(set(direct["K03.1"]["natural"]["P418"])<=set(direct["K03.1"]["natural"]["P419-RF"]),"Örtüşme")
    for line in text(RUN[421]/"baglar.jsonl").splitlines():
        r=json.loads(line)
        for edge in r["edges"]:
            for end,x in edge["p416_if_link"].items():
                for k in x["branches"]:
                    direct[k]["designed"].append(dict(case=r["case"],end=end,status=x["status"],
                                       reasons=x["reasons"],edge=[edge["owner"],edge["head"]]))
    require(any(x["case"]=="C" and x["status"]=="unsupported_reading" and "K04.2" in x["reasons"]
                for x in direct["K04.2"]["designed"]),"P421 C")
    pairs=read(BASE[435]/"iki_uc.json")
    subset=read(BASE[436]/"desen_kesisimi.json")
    require(pairs["comparable"]["n"]==332 and pairs["pairs"]["same_neither"]==40 and
            subset["groups"]["positive_pattern"]["n"]==223 and subset["differences"]["n"]==18,"Kesitler")
    # İleride yeni bir dal izi varsa onu eski yargıya otomatik olarak katma.
    require(set(direct)==set(read(BASE[417]/"summary.json")["conditional_branches_with_links"]),"İz değişti")
    return dict(direct)


def review(families,branches,signs,direct):
    notes=list(csv.DictReader(io.StringIO(text(HERE/"notlar.tsv")),delimiter="\t"))
    require([v["dal"] for v in notes]==[v["id"] for v in branches],"İnceleme sırası veya kapsamı")
    output=[]
    for b,note in zip(branches,notes,strict=True):
        k=b["id"]
        require(note["bulgu"] and note["siradaki"] and note["uçtan_uca_kanıt"],k)
        refs={f"P{i}":PAPERS[int(i)] for i in note["incelemeler"].split(",") if i}
        trace=direct.get(k)
        proof=note["uçtan_uca_kanıt"]
        verified=proof!="yok"
        if verified:
            require(proof in refs and trace and trace["natural"],k)
        if trace and trace["natural"]:
            grade="Doğal metinde koşullu iz"
        elif trace and trace["designed"]:
            grade="Tasarlanmış cümle ve yapay sınama"
        elif trace:
            grade="Yalnız yapay sınama"
        else:
            grade="Doğrudan dal izi saptanmadı"
        # Dördüncü sınıf, anlam gereksinimini tanımlayan operasyonel başlık.
        # Nihai hüküm, her dal için eldeki kanıta bakılarak notlar.tsv'de kaydedildi.
        # Bu arşivde hiçbir satır için tam kanıt kaydı bulunmadı.
        # Yeni kanıt çıkarsa inceleme notu ve kapsam yeniden denetlenmelidir.
        status="verified" if verified else "semantic" if b["needs_semantics"] else "partial" if trace else "open"
        form=[v for v in b["requires"] if signs[v]["level"] in "BAC"]
        gaps=[v for v in b["requires"] if signs[v]["level"] in "YS"]
        require(gaps and set(gaps)==set(b["missing_after_BAC"]),k)
        family=families[b["family"]]
        output.append(dict(**b,status=status,decision=LABELS[status],fully_verified=verified,
             evidence_level=grade,direct=trace,observation=note["bulgu"],next_check=note["siradaki"],
             observable=form,unverified_conditions=gaps,
             conditions=[dict(feature=v,level=signs[v]["level"],label=signs[v]["label"],
                              guard=signs[v]["guard"],evidence=signs[v]["evidence"]) for v in b["requires"]],
             family_contrast=family["contrast"],family_cards=family["anchors"],reviews=refs,
             branch_link=links(417,"DALLAR.md#"+k.replace(".","-")),
             family_link=links(416,"ARSIV.html#"+b["family"])))
    return output


def overview(rows,signs,controls):
    groups={}
    for key in LABELS:
        groups[key]=[r["id"] for r in rows if r["status"]==key]
    levels=Counter(r["evidence_level"] for r in rows)
    families={}
    for r in rows:
        k=r["family"]
        families.setdefault(k,dict(title=r["title"],branches=[],counts={x:0 for x in LABELS}))
        families[k]["branches"].append(r["id"])
        families[k]["counts"][r["status"]]+=1
    buckets={}
    for n,level in [("one",1),("two",2),("semantics",None)]:
        buckets[n]=[r["id"] for r in rows if ((r["needs_semantics"] and level is None)
                    or (not r["needs_semantics"] and len(r["groups"]["Y"])==level))]
    require(sum(map(len,buckets.values()))==len(rows) and len(families)==19,"Dal dağılımı")
    single=defaultdict(list)
    for r in rows:
        if r["single_link"] and r["status"]=="open":
            single[r["groups"]["Y"][0]].append(r["id"])
    require(list(map(len,buckets.values()))==[9,17,36] and len(single)==5 and
            [len(groups[k]) for k in LABELS]==[0,4,22,36],"Özet metniyle uyuşmazlık")
    clusters=[]
    for v in signs.values():
        if v["level"] in "YS":
            clusters.append(dict(feature=v["feature"],label=v["label"],level=v["level"],branches=v["branches"],
                                 request=v["evidence"],guard=v["guard"]))
    clusters.sort(key=lambda x:(-len(x["branches"]),x["feature"]))
    return dict(**FLAGS,status="ARCHIVE_AUDIT_COMPLETE",labels=LABELS,counts={k:len(v) for k,v in groups.items()},
         groups=groups,families=families,branches=len(rows),unverified=sum(not v["fully_verified"] for v in rows),
         role_only=[r["id"] for r in rows if r["relation_only"]],evidence_levels=levels,
         requirements=buckets,open_single_link=dict(single),controls=controls,clusters=clusters,
         related_counts_are_not_additive=True,applied_fixes=0,automated_training=False)


def col(row,levels):
    return " · ".join(v["label"] for v in row["conditions"] if v["level"] in levels) or "—"


def as_tsv(rows):
    buf=io.StringIO()
    t=csv.writer(buf,delimiter="\t",lineterminator="\n")
    t.writerow(["Dal","Aile","Okuma","Durum","Kanıt","Yalnız ilişki","Biçim koşulu","Sözdizimi","Anlam",
                "Aday koşulu","Bulgu","Sıradaki denetim","İnceleme kayıtları","P417","Aile kartları"])
    for r in rows:
        t.writerow([r["id"],r["title"],("'"+r["interpretation"] if r["interpretation"].startswith("-")
                    else r["interpretation"]),r["decision"],r["evidence_level"],"Evet" if r["relation_only"] else "Hayır",
                    col(r,"BAC"),col(r,"Y"),col(r,"S"),json.dumps(r["match"],ensure_ascii=False),
                    r["observation"],r["next_check"],", ".join(r["reviews"]),r["branch_link"],", ".join(r["family_cards"])])
    return "\ufeff"+buf.getvalue()


def as_md(rows,summary):
    lines=["# P438 · 62 dalın kararları","",
           "[Özet](SONUC.md) · [Etkileşimli liste](ARSIV.html) · [Yöntem](YONTEM.md) · [TSV](dallar.tsv)","",
           "Biçim koşulları P417 taslağında tarif edilen gözlemlerdir. Kalan sözdizimi ve anlam koşulları "
           "biçim işaretleri elde edilebilse bile ayrıca doğrulanmalıdır. Kartlar ailenin ortak dayanaklarıdır.",""]
    for fam,v in summary["families"].items():
        rr=[r for r in rows if r["family"]==fam]
        first=rr[0]
        lines.extend([f"## {fam} · {v['title']}","",first["family_contrast"],"",
                      f"[Aile ve kartlar]({first['family_link']}) · "+", ".join(first["family_cards"]),""])
        for r in rr:
            role=" · yalnız ilişki" if r["relation_only"] else ""
            refs=" · ".join(f"[{k}]({v})" for k,v in r["reviews"].items())
            lines.extend([f'<a id="{r["id"].replace(".","-")}"></a>',
                f"### {r['id']} · {r['interpretation']}","",
                f"**{r['decision']}** · {r['evidence_level']}{role}","",r["observation"],"",
                "| Biçim koşulu | Sözdizimi | Anlam ve gönderge |","|---|---|---|",
                f'| {col(r,"BAC")} | {col(r,"Y")} | {col(r,"S")} |',"",
                "**Sonraki kontrol** "+r["next_check"],"",
                f"[P417 koşulları]({r['branch_link']})"+(" · "+refs if refs else ""),""])
    return "\n".join(lines)


def as_html(rows,summary):
    obj=json.dumps(dict(rows=rows,summary=summary),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    return text(HERE/"sablon.html").replace("{{PAYLOAD}}",obj)


def as_summary(s):
    lines=[text(HERE/"ozet.md").strip(),"","## 19 aile","","| Aile | Dal | Doğrulanmış | Kısmen | Çözülmemiş | Anlam gerekli |",
           "|---|---:|---:|---:|---:|---:|"]
    for k,v in s["families"].items():
        counts=" | ".join(str(v["counts"][key]) for key in LABELS)
        lines.append(f'| [{k} · {v["title"]}](DALLAR.md#{k}-1) | {len(v["branches"])} | {counts} |')
    lines.extend(["| **Toplam** | **62** | "+" | ".join("**"+str(c)+"**" for c in s["counts"].values())+" |","",
                  "## Henüz doğrudan sınanmamış, tek sözdizimi koşullu dallar","",
                  "Biçim koşulları sağlanabilirse aşağıdaki yedi dal için beş farklı bağ gerekiyor. "
                  "Aynı bağın iki dalı desteklemesi iki ayrı doğrulama sayılmaz.","",
                  "| Bağ | Dallar | Aranacak kanıt |","|---|---|---|"])
    for k,ids in s["open_single_link"].items():
        v=next(c for c in s["clusters"] if c["feature"]==k)
        lines.append("| "+v["label"]+" | "+", ".join(ids)+" | "+v["request"]+" |")
    return "\n".join(lines)+"\n"


def build(check):
    existing()
    families,branches,signs,controls=catalog()
    index=mentions()
    direct=traces()
    for phase,table in index.items():
        found={k for ids in table.values() for k in ids}
        require(not found or (phase in ("P418","P419","P421") and found<=direct.keys()),(phase,found))
    rows=review(families,branches,signs,direct)
    summary=overview(rows,signs,controls)
    summary["branch_mentions_by_file"]=index
    files={"summary.json":pack(summary),"dallar.json":pack(dict(**FLAGS,branches=rows)),
           "dallar.tsv":as_tsv(rows),"DALLAR.md":as_md(rows,summary),
           "SONUC.md":as_summary(summary),"ARSIV.html":as_html(rows,summary)}
    require(len(list(csv.reader(io.StringIO(files["dallar.tsv"]),delimiter="\t")))==63,"TSV")
    require(len(re.findall(r'^### K\d\d\.\d+ ',files["DALLAR.md"],re.M))==62,"Dal bağlantıları")
    payload=re.search(r'<script id="data" type="application/json">(.*?)</script>',files["ARSIV.html"],re.S)
    require(payload and json.loads(payload[1])==dict(rows=rows,summary=summary),"HTML")
    for doc,base in [(v,HERE) for k,v in files.items() if k.endswith(".md")]+[
            (text(HERE/"YONTEM.md"),HERE),(text(ROOT/"DEVAM-NOKTASI-P438.md"),ROOT)]:
        for link in re.findall(r"\]\(([^)]+)\)",doc):
            file,_,key=link.partition("#")
            target=(base/file).resolve()
            require(target.is_file() or (target.parent==HERE and target.name in (*files,"receipt.json")),link)
            if key and target.suffix==".md":
                body=files[file] if target.parent==HERE else text(target)
                require('id="'+key+'"' in body,link)
    out={k:hashlib.sha256(v.encode("utf8")).hexdigest() for k,v in files.items()}
    files["receipt.json"]=pack(dict(**FLAGS,source_sha256=SOURCES,output_sha256=out,
                 previous_runs={str(n):p.name for n,p in RUN.items()},counts=summary["counts"]))
    for k,v in files.items():
        path=HERE/k
        content=v.encode("utf8")
        if check or path.exists():
            require(path.read_bytes()==content,k)
        else:
            with path.open("xb") as f:
                f.write(content)
    print("P438",summary["counts"],len(SOURCES),"kaynak",len(out),"çıktı","kontrol" if check else "arşiv")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    build(p.parse_args().check)
