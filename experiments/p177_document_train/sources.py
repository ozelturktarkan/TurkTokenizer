"""Prepare provenance-preserving evidence from the original published TRAIN sources."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import tarfile

from context_p21 import MORPH_KINDS, prepare_text
from path_ranker_p21 import lower

BASE = Path(__file__).resolve().parent
MAT = BASE / "material"
PARLA = MAT / "ParlaMint-TR.ana.tgz"
RECIPES = MAT / "recipes-train.jsonl"
POSS, ACC = "POSS_3_SING", "CASE_ACC"
RECIPE_SHA = "a53c1424e9fac257641c44ea9ac28d089b89e47accd8902f2b826a6114c74e06"
PARLA_MD5 = "8bea2e089839631cedf7efcdc047a7c7"
MEASURES = {"kaşığı": ("kaşık", {"yemek","tatlı","çay","çorba"}),
            "bardağı": ("bardak", {"su","çay","kahve"})}
MEASURE_RE = re.compile(r"\b(yemek|tatlı|çay|çorba|su|kahve)\s+(kaşığı|bardağı)\b",re.I)
QUANTITY = re.compile(r"(?:\d+(?:[.,/]\d+)?|bir|iki|üç|dört|beş|yarım|çeyrek)(?:\s+(?:dolu|silme|tepeleme|tam))?\s*$",re.I)
FOODS = dict(x.split("/") for x in (
    "unu/un sütü/süt şekeri/şeker tuzu/tuz pirinci/pirinç bulguru/bulgur mercimeği/mercimek "
    "nohudu/nohut nohutu/nohut soğanı/soğan sarımsağı/sarımsak biberi/biber domatesi/domates "
    "patlıcanı/patlıcan kabağı/kabak havucu/havuç patatesi/patates tavuğu/tavuk eti/et "
    "balığı/balık peyniri/peynir yoğurdu/yoğurt hamuru/hamur karışımı/karışım harcı/harç "
    "sosu/sos şerbeti/şerbet cevizi/ceviz bademi/badem fındığı/fındık fıstığı/fıstık "
    "keki/kek ekmeği/ekmek limonu/limon elmayı/elma kalıbı/kalıp kaşığı/kaşık bardağı/bardak"
).split())
COMMANDS = ("ekleyin ilave edin koyun katın doğrayın rendeleyin yıkayın süzün eleyin karıştırın "
            "kavurun çırpın ezin kesin dilimleyin bölün serpin sürün yayın açın yoğurun haşlayın "
            "pişirin kızartın eritin dökün ıslatın alın yerleştirin kullanın soyun ayıklayın").split()
OBJECT_RE = re.compile(r"\b("+"|".join(FOODS)+r")\s+(?:(?:iyice|güzelce|ince|incecik|hafifçe|yavaşça)\s+)?"
                       r"(?:"+"|".join(w for w in COMMANDS if w not in {"ilave","edin"})+r"|ilave\s+edin)\b",re.I)
LEFT_OBJECT = re.compile(r"(?:^|[.!?;:]|\b(?:bu|ardından|önce|sonra|üzerine|içine|tavaya|tencereye|kaba|karışıma))\s*$",re.I)


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",",":"))


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sentence_key(text):
    return fingerprint("".join(lower(text).split()))


def visible(words, index):
    # P176 stops at the first non-alphabetic neighbour on either side.
    left = index
    while left > max(0,index-4) and words[left-1].isalpha():
        left -= 1
    right = index+1
    while right < min(len(words),index+5) and words[right].isalpha():
        right += 1
    window = list(words[left:right])
    return window, index-left


def window_key(words, index):
    return fingerprint(compact([index,[lower(w) for w in words]]))


def unpack():
    with PARLA.open("rb") as stream:
        if hashlib.file_digest(stream,"md5").hexdigest() != PARLA_MD5:
            raise ValueError("ParlaMint 5.0 arşiv sağlama toplamı farklı")
    directory = MAT/"conllu"
    directory.mkdir(exist_ok=True)
    count = 0
    with tarfile.open(PARLA,"r|gz",bufsize=1024*1024) as archive:
        for entry in archive:
            if not entry.isfile() or not entry.name.endswith(".conllu"):
                continue
            dst = directory/Path(entry.name).name
            if not re.fullmatch(r"ParlaMint-TR_[0-9A-Za-z._-]+\.conllu",dst.name):
                raise ValueError(entry.name)
            with archive.extractfile(entry) as src, dst.with_suffix(".part").open("wb") as out:
                shutil.copyfileobj(src,out,1024*1024)
            dst.with_suffix(".part").replace(dst)
            count += 1
    if not count:
        raise ValueError("CoNLL-U bulunamadı")
    print("CoNLL-U belgeleri",count,flush=True)


def examples(text, targets, document, sid):
    if not targets:
        return
    plan = prepare_text(text)
    aligned = {(u.start,u.end):u for u in plan.units if u.kind in MORPH_KINDS}
    skey = sentence_key(text)
    for start,raw,lemma,side,evidence,number in targets:
        u = aligned.get((start,start+len(raw)))
        if u is None or plan.words(u)[u.index] != raw:
            continue
        words,index = visible(plan.words(u),u.index)
        yield [document,sid,start,skey,words,index,lemma,side,evidence,number]


def conllu_rows(text, sid, lines, doc):
    if not sid or not text:
        return
    tokens = [line.split("\t") for line in lines]
    by_id = {t[0]:t for t in tokens if t[0].isdigit()}
    if not any(t[3]=="NOUN" and ("Case=Acc" in t[5] or "Person[psor]=3" in t[5]) for t in by_id.values()):
        return
    children = {}
    for t in by_id.values():
        children.setdefault(t[6],[]).append(t)
    end_multi = cursor = 0
    targets = []
    for t in tokens:
        tid,raw,lemma,pos,_,feats,head,rel,_,_ = t
        if "." in tid:
            continue
        if "-" in tid:
            end_multi = int(tid.split("-")[1])
        elif int(tid) <= end_multi:
            continue
        while cursor < len(text) and text[cursor].isspace():
            cursor += 1
        if not text.startswith(raw,cursor):
            return
        start = cursor
        cursor += len(raw)
        if "-" in tid or pos != "NOUN" or not raw.isalpha() or lower(raw[-1]) not in "ıiuü":
            continue
        tags = set(feats.split("|"))
        if "Number=Sing" not in tags:
            continue
        parent = by_id.get(head)
        if "Case=Acc" in tags and not any("[psor]" in f for f in tags):
            if rel.split(":")[0] != "obj" or not parent or parent[3] != "VERB":
                continue
            side,evidence = ACC,"UD_obj_verb"
        elif {"Case=Nom","Number[psor]=Sing","Person[psor]=3"} <= tags:
            attached = any(c[3] in {"NOUN","PROPN","PRON"} and
                           (c[7].split(":")[0] in {"nmod","compound"} or "Case=Gen" in c[5])
                           for c in children.get(tid,[]))
            if attached:
                evidence = "UD_nominal_dependent"
            elif rel.split(":")[0] in {"nsubj","root","conj","appos"}:
                evidence = "UD_"+rel.split(":")[0]
            else:
                continue
            side = POSS
        else:
            continue
        targets.append((start,raw,lower(lemma),side,evidence,"Sing"))
    if text[cursor:].strip():
        return
    yield from examples(text,targets,doc,sid)


def scan_document(file):
    doc = "parla:"+file.stem
    out = MAT/"evidence"/(file.stem+".jsonl.gz")
    temp = out.with_suffix(".part")
    n = 0
    with file.open(encoding="utf8") as stream, gzip.open(temp,"wt",encoding="utf8",compresslevel=1) as dest:
        text = sid = ""
        lines = []
        for line in stream:
            line = line.rstrip("\r\n")
            if line.startswith("# text ="):
                text = line.partition("=")[2].strip()
            elif line.startswith("# sent_id ="):
                sid = line.partition("=")[2].strip()
            elif line and line[0].isdigit():
                lines.append(line)
            elif not line:
                for row in conllu_rows(text,sid,lines,doc):
                    dest.write(compact(row)+"\n")
                    n += 1
                text = sid = ""
                lines.clear()
        for row in conllu_rows(text,sid,lines,doc):
            dest.write(compact(row)+"\n")
            n += 1
    temp.replace(out)
    return n


def recipes():
    with RECIPES.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest() != RECIPE_SHA:
            raise ValueError("Tarif TRAIN kaynağı değişti")
    out = MAT/"evidence/recipes.jsonl.gz"
    # Counted measure + lexical compound in an actual ingredient or instruction.
    # Store the original recipe line locator, including the field and list offset.
    with RECIPES.open(encoding="utf8") as stream, gzip.open(out.with_suffix(".part"),"wt",encoding="utf8",compresslevel=1) as dest:
        count = 0
        for line_id,line in enumerate(stream,1):
            r = json.loads(line)
            doc = "recipe:"+sentence_key(r["title"])
            for field in ("ingredients","instructions"):
                for j,text in enumerate(r[field]):
                    matches = []
                    for m in MEASURE_RE.finditer(text):
                        raw = m[2]
                        measure = MEASURES.get(lower(raw))
                        if measure is None:
                            continue
                        lemma,allowed = measure
                        if lower(m[1]) in allowed and QUANTITY.search(text[:m.start()]):
                            matches.append((m.start(2),raw,lemma,POSS,"counted_"+lower(m[1])+"_"+lower(raw),"Sing"))
                    for row in examples(text,matches,doc,f"{line_id}/{field}/{j}"):
                        dest.write(compact(row)+"\n")
                        count += 1
    out.with_suffix(".part").replace(out)
    print("Tarif kanıtları",count,flush=True)


def recipe_objects():
    with RECIPES.open("rb") as source:
        if hashlib.file_digest(source,"sha256").hexdigest()!=RECIPE_SHA:
            raise ValueError("Tarif TRAIN kimliği değişti")
    out = MAT/"evidence/recipe-objects.jsonl.gz"
    with RECIPES.open(encoding="utf8") as stream, gzip.open(out.with_suffix(".part"),"wt",encoding="utf8",compresslevel=1) as dest:
        n=0
        for line_id,line in enumerate(stream,1):
            recipe=json.loads(line)
            doc="recipe:"+sentence_key(recipe["title"])
            for j,text in enumerate(recipe["instructions"]):
                targets=[]
                for m in OBJECT_RE.finditer(text):
                    lemma=FOODS.get(lower(m[1]))
                    if lemma and LEFT_OBJECT.search(text[:m.start()]):
                        targets.append((m.start(),m[1],lemma,ACC,"recipe_direct_object_imperative","Sing"))
                for row in examples(text,targets,doc,f"{line_id}/instructions/{j}"):
                    dest.write(compact(row)+"\n")
                    n+=1
    out.with_suffix(".part").replace(out)
    print("Tarif doğrudan nesne kanıtı",n,flush=True)
