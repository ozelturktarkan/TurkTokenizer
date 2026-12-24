"""Koşul kapsamı ile fiilen uygulanan kararları ayıran Türkçe rapor."""
from html import escape
from .ilgec import MODES, FAMILIES


REASON = {"all":"Bütün yollar aynı biçimde", "common":"Ortak olay, farklı dış okumalar",
          "alternative":"Rakip yol veya biçim var", "no_form":"Aranan fiilimsi yok",
          "no_adp":"Yalın ilgeç yolu yok", "left_missing":"Sol birim kullanılamıyor",
          "target_missing":"Hedef kullanılamıyor", "boundary":"Bağlam sınırı",
          "start":"Cümle başı", "missing":"Eksik aday"}
LABELS = {"EK":"EK · önceki koşullu karar", "MAK":"MAK · mastar",
          "ANY":"ANY · en az bir tam yol", "COMMON":"COMMON · ortak olay",
          "ALL":"ALL · bütün yollar aynı biçimde"}
FORMS = {"INF_MAK":"-mak / -mek", "VN_MA":"-ma / -me + iyelik",
         "PART_DIK":"-DIK + iyelik", "PART_FUT":"-AcAK + iyelik"}
ROLES = {"imperative":"İkinci çoğul emir", "possessive":"İkinci tekil iyelik",
         "adposition":"İlgeç"}
STATE = {"hypothesis":"açık", "defer":"askıda"}


def report(s):
    data = s["modes"]
    anchor, = [r for r in s["examples"] if r["old_candidate"]]
    lines = ["# P426 · “İçin” bağlantıları", "",
             "P425’te eşgüdüm engeli kaldırılırsa 128 varsayım açık, 15 varsayım askıdaydı. "
             f"128 açık varsayımdan {data['ANY']['added']['n']} tanesi en az bir tam yolla, "
             f"{data['COMMON']['added']['n']} tanesi ortak olayla, "
             f"{data['ALL']['added']['n']} tanesi bütün yollar aynı biçimdeyken ek olarak askıya geçti.",
             "", "**“Yansıtmadıkları için başlarına”** · " +
             " · ".join(f"{m} {STATE[anchor['states'][m]]}" for m in MODES),
             "", "143 hedefin tamamında P424 engeli korunuyor. Hiçbir morfolojik seçim uygulanmadı.",
             "", "## Aynı 143 bağlantıda koşullu karşılaştırma", "",
             "| Yöntem | Açık | Askıda | Yeni askı | Yeni tekil | Bitişik | Aralıklı | Belge |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m in MODES:
        v = data[m]
        t, a = v["states"], v["added"]
        vals = [t.get("hypothesis",0),t.get("defer",0),a["n"],a["unique"],v["immediate"],
                a["n"]-v["immediate"],a["documents"]]
        lines.append("| " + LABELS[m]+" | "+" | ".join(map(str,vals))+" |")
    lines += ["", "Her satır EK ile ayrı karşılaştırılır. Yeni askılar toplanmaz. "
              "COMMON için en az bir tam tanık ve bütün yollarda aynı fiilimsi olayı gerekir. "
              "İçteki olayın varlığı dış okumayı tek başına kanıtlamaz.",
              "", "## Önceki sözcüğün biçimi", "",
              "| Uyumlu yol | Tüm hedefler | Önceden açık 128 içinde |","|---|---:|---:|"]
    for f in FAMILIES:
        v = s["families"][f]
        lines.append(f"| {FORMS[f]} | {v['total']} | {v['open']} |")
    lines += ["", "Bir konum farklı biçimler için tanık taşıyabilir. Aşağıdaki ayrımda her konum bir kez sayılır.", ""]
    for reason, n in s["reasons"].items():
        lines.append(f"- {REASON[reason]} · {n}")
    lines += ["", "## Dört örnek", "",
              "| Önceki sözcük ve öbek | Kanıt | EK | MAK | ANY | COMMON | ALL |",
              "|---|---|---|---|---|---|---|"]
    for r in s["examples"]:
        phrase = escape(r["left"]+" "+r["phrase"]).replace("|","/")
        lines.append("| " + " | ".join([phrase,REASON[r["reason"]]]+
                     [STATE[r["states"][m]] for m in MODES])+" |")
    lines += ["", "## Ayrı kontroller", "",
              "“Bizim düşüncemiz” ve “teröristlerin liderlerini” iki ayrı kontrol olarak bütün yöntemlerde açık kaldı. "
              "Kurma örneklerde belirtilen yolun varlığı kontrol edildi. Bu yol otomatik olarak seçilmedi.", ""]
    for p in s["constructed"]:
        lines.append(f"- {p['text']} · {ROLES[p['expected']]} yolu mevcut · {REASON[p['reason']]}")
    lines += ["", f"{len(s['checks'])} yapısal sınama geçti. Ajan taslağı ve geliştirme gözlemidir. "
              "Yeni askı sayıları düzeltilmiş hata sayısını vermez. P21 ve modeller değişmedi.",
              "", "[Tablo](inceleme.tsv) · [Karşılaştırma](karsilastirma.json) · "
              "[Aday izleri](baglar.jsonl) · [Kurma örnekler](kontroller.json) · "
              "[Sayımlar](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
