"""P531 değişimlerinde kısa bağ ve tekrarlanan başlık denetimi."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain, future_rivals, owner, THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p527_gelecek_sifat_fiil.bag import WH
from experiments.p531_gelecek_kaynak_ayrimi.bag import REPORT_NOUN

MODES=("ek31","kapali32","dar32","yerel32","ek32")
GROUPS={
    "Aynı kayıtta tekrarlanan başlık ve büyük harfli başlangıç":"başlık",
    "Tamlayan ve iyelikli aktarım biçimi":"aktarım",
    "İçerik adı, yan cümle ve sonraki yüklem":"aktarım",
    "İçerik adında iyelik ve solda yan cümle kanıtı":"aktarım",
    "Yeterlik ve kişi ekinden sonra derece öbeği":"derece",
    "Durum değişimi bildiren birleşik yapıda çekim karşılaştırması":"durum",
}
REASONS={"başlık":"Yinelenen başlık","aktarım":"İçerik adı ve aktarım",
         "derece":"Yeterlik ve derece","durum":"Durum değişimi"}


def pair_index(r,rows):
    """Yalnız aynı cümlede karşılıklı doğrulanan metin tekrarını eşleştir."""
    echo=r.get("facts31",{}).get("echo",{})
    delta=echo.get("offset",0)
    peer=rows.get(r["i"]+delta)
    if not delta or not peer or lower(peer["raw"])!=lower(r["raw"]):
        return None
    other=peer.get("facts31",{}).get("echo",{})
    if (other.get("offset")!=-delta or len(echo.get("words",[]))<3 or
            other.get("words")!=echo["words"]):
        return None
    return peer["i"]


def evidence(seq,r,rows):
    i=r["i"]
    right=list(window(seq,i,1,4))
    left=list(window(seq,i,-1,4))
    (w,first),(s,second)=(right+[("",[])]*2)[:2]
    def paths(vs,fn):
        return sorted({v.key for v in vs if fn(v)})
    def owned_case(v):
        return (chain(v) and len(v.tags)>=2 and v.tags[-2] in THIRD and
                ((v.suffix("CASE_LOC") and lower(v.lemma)=="şekil") or
                 (v.suffix("CASE_DAT") and lower(v.lemma) in REPORT_NOUN)))
    def finite(v):
        return v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags
    def plural(v):
        return chain(v) and len(v.tags)==2 and v.tags[0]=="NUMBER_PL" and v.tags[1] in THIRD
    proof={
        "owner":paths([v for _,vs in left for v in vs],owner),
        "oblique":paths(first,owned_case),
        "plural":paths(first,plural),
        "finite":paths(second,finite),
        "passive":paths(second,lambda v:finite(v) and "VOICE_PASS" in v.tags),
        "intervening":paths(second,lambda v:v.pos in {"DET","ADJ"} and v.bare(s)),
    }
    peer=pair_index(r,rows)
    return dict(proof={k:x for k,x in proof.items() if x},right=[raw for raw,_ in right],
                wh=bool(left and lower(left[0][0]) in WH),
                echo=bool(r.get("facts31",{}).get("echo")),peer=peer,
                same=peer is not None and rows[peer]["ek31"]==r["ek31"],
                capital=w[:1].isupper())


def decision(seq,r,rows):
    code=GROUPS.get(r.get("rule31",{}).get("reason"))
    before,now=r["ek30"],r["ek31"]
    if (code is None or not r["rule31"]["selected"] or
            before==now or len(before)!=1 or len(now)!=1 or before!=r["dar26"] or
            not set(before+now)<=set(seq[r["i"]]["keys"]) or
            (r["allowed"] and not set(before+now)<=set(r["allowed"]))):
        raise ValueError("P532 önceki karar veya aday havuzu")
    base,choice=parse(before+now)
    if base.pos!="VERB" or base.end!="ADJ" or "PART_FUT" not in base.tags:
        raise ValueError("P532 sıfat-fiil yolu")
    finite,nominal=future_rivals(base,[choice])
    if not (finite if code in ("başlık","durum") else nominal):
        raise ValueError("P532 gövde, kişi veya çatı farkı")
    f=evidence(seq,r,rows)
    z=f["proof"]
    # Tamlayan, iyelik ve dış hâl ile hemen sonraki çekimi birlikte ara.
    linked=(code=="aktarım" and {"owner","oblique","finite"}<=z.keys()
            and "intervening" not in z)
    narrow=linked and "passive" in z
    head=(code=="başlık" and f["echo"] and f["capital"] and "plural" in z)
    # Yerel varsayım tekrarı göz ardı eder. Ortak koşulda eşdeğer yargıyı bölme.
    shared=head and (f["wh"] or f["same"])
    local=linked or head
    joint=linked or (head and not shared)
    if linked:
        why="İyelikli aktarım adı ve bitişik edilgen yüklem" if narrow else "İyelikli içerik adı ve bitişik yüklem"
    elif head:
        why="Başlık sonrasında çoğul iyelikli ad olasılığı"
    else:
        why="Yol değişikliği için yeterli yerel kanıt yok"
    rule=dict(code=code,level=2 if narrow else int(local),reason=why,
              shared=shared,selected=joint,
              joint_reason="Soru veya aynı yargının tekrarı korunuyor" if shared else why)
    return dict(kapali32=before,dar32=before if narrow else now,
                yerel32=before if local else now,ek32=before if joint else now,
                rule32=rule,facts32=f)


def evaluate_sentence(seq,records):
    # Her aday yalnız dondurulmuş P530 ve P531 yollarını görür.
    rows={r["i"]:r for r in records}
    count=0
    for r in records:
        if r["ek30"]==r["ek31"]:
            r.update({k:r["ek31"] for k in MODES[1:]})
            continue
        r.update(decision(seq,r,rows))
        count+=1
    return count
