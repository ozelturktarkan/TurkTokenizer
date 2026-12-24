//! P564 context, P565 safeguards, P566 derived modifier.
use super::*;
const FUT: &str = "gelecek veya sıfat-fiil";
const AGREED: &str = "P546 ve seçici aynı rakipte";
const VN: &str = "çekimli eylem adı";
const OBLIQUE: &str = "eğik hâl";
const ADJ: &str = "niteleyici ve sağ ad";
const CONJ: &str = "bağlaç ve ekleyici";
fn finite(t: &Word) -> bool {
    t.known()
        .is_some_and(|p| p.end == "VERB" && p.affix("AGR_") && (p.affix("TAM_") || p.affix("COP_")))
}
fn lexical<'a>(side: Side<'a>) -> impl Iterator<Item = &'a Word> {
    side.iter().copied().take_while(|w| {
        w.raw.chars().any(|c| crate::text_props::flags(c) & 2 != 0)
            && !w.known().is_some_and(|p| p.end == "CONJ")
    })
}
fn oblique(p: &PathInfo) -> bool {
    p.has("CASE_LOC") || p.has("CASE_DAT") || p.has("CASE_ABL")
}
fn owner_support(person: &str, l: Side, r: Side) -> bool {
    let (owner, agree) = if person == "POSS_2_SING" {
        ("senin", "AGR_2_SING")
    } else {
        ("sizin", "AGR_2_PLUR")
    };
    for w in lexical(l) {
        let gen = w.known().is_some_and(|p| p.has("CASE_GEN"));
        if gen && w.form == owner {
            return true;
        }
        if gen || finite(w) {
            break;
        }
    }
    lexical(r)
        .find(|t| finite(t))
        .is_some_and(|w| w.known().unwrap().has(agree))
}
fn admit(p: &PathInfo, l: Side, r: Side) -> Step {
    let before = at(l, 0).and_then(Word::known);
    if p.end == "ADJ" && p.has("REL_KI_ADJ") && before.is_some_and(|q| q.has("CASE_ABL")) {
        return step(false, "ayrılma sonrası ilgeç olasılığı");
    }
    if p.pos == "VERB"
        && p.end == "NOUN"
        && p.has("VN_MA")
        && p.has("POSS_3_SING")
        && !p.has("POLARITY_NEG")
        && before.is_some_and(|q| q.noun() && !q.affix("CASE_"))
    {
        return step(false, "eksiz tamlayan ve kalıcı ad olasılığı");
    }
    if p.pos == "NOUN" && p.end == "NOUN" && oblique(p) {
        if let Some(person) = p
            .tags()
            .into_iter()
            .find(|t| matches!(*t, "POSS_2_SING" | "POSS_2_PLUR"))
        {
            return if owner_support(person, l, r) {
                step(true, "tamlayan veya çekimli yüklem kişiyi destekliyor")
            } else {
                step(false, "ikinci kişi için ek bağlam yok")
            };
        }
    }
    step(true, "önceki kabul ve bağlam uyumlu")
}
fn participle(p: &PathInfo, q: &PathInfo, l: Side, r: Side) -> Step {
    if !shadow::dik(p, q) {
        return step(true, "aynı iyelikte sıfat-fiil rakibi yok");
    }
    let Some(head) = at(r, 0).and_then(Word::known).filter(|p| p.noun()) else {
        return step(true, "bitişik ad başı yok");
    };
    if let Some(w) = at(l, 0) {
        if head.chain.is_empty() {
            if w.known().is_some_and(|x| x.has("CASE_GEN")) {
                return step(false, "ilgi eki ve yalın baş");
            }
            if w.known().is_none()
                && (!w.complete || w.paths.is_empty())
                && alpha(&w.form)
                && w.form.chars().count() > 4
                && ["ının", "inin", "unun", "ünün"]
                    .iter()
                    .any(|x| w.form.ends_with(x))
            {
                return step(false, "olası ilgi eki ve yalın baş");
            }
        }
        if matches!(w.raw.as_str(), "," | ";" | ":")
            && (head.affix("NUMBER_") || head.affix("POSS_") || head.affix("CASE_"))
        {
            return step(false, "öbek sınırı ve çekimli ad başı");
        }
        if finite(w)
            && r[0].any(|p| {
                p.pos == "NOUN" && p.end == "NOUN" && p.root == head.root && p.has("CASE_ACC")
            })
            && lexical(&r[1..]).any(finite)
        {
            return step(false, "solda yargı, olası nesne ve sağda yüklem");
        }
    }
    step(true, "adlaşma olasılığı sürüyor")
}
fn future(w: &Word, p: &PathInfo, r: Side) -> Step {
    let tags = p.tags();
    if p.pos == "VERB"
        && p.end == "VERB"
        && tags.ends_with(&["TAM_FUT", "AGR_3_SING"])
        && w.any(|q| {
            q.pos == "VERB"
                && q.end == "ADJ"
                && q.root == p.root
                && q.tags() == [&tags[..tags.len() - 2], &["PART_FUT"]].concat()
        })
        && at(r, 0).and_then(Word::known).is_some_and(|x| {
            x.noun() && x.pos == "NOUN" && (x.chain.is_empty() || x.tags() == ["NUMBER_PL"])
        })
        && at(r, 1).is_some_and(finite)
    {
        step(false, "yalın ad başı ve ayrı yüklem")
    } else {
        step(true, "bağımsız yüklemle doğrulanmayan baş")
    }
}
fn evidence(
    w: &Word,
    p: &PathInfo,
    c: &Window,
    f: &shadow::Evidence,
) -> (&'static str, &'static str, &'static str) {
    let (l, r) = (&c.l[..], &c.r[..]);
    let left = at(l, 0);
    let right = at(r, 0);
    let prior = left.and_then(Word::known);
    let nxt = right.and_then(Word::known);
    let rf = form(r, 0);
    let lf = form(l, 0);
    let explicit = nxt.is_some_and(|q| {
        named(&q.end) && (!q.chain.is_empty() || r[0].paths.iter().all(|x| named(&x.end)))
    });
    let mut yes = "";
    let mut no = "";
    let mut warn = "";
    let other = |end: &str| w.any(|q| q.key != p.key && q.end == end);
    let tags = p.tags();
    match p.end.as_str() {
        "ADV" => {
            if prior.is_some_and(|q| q.has("CASE_ABL"))
                || left.is_some_and(|x| x.has("CASE_ABL")) && other("ADP")
            {
                no = "ayrılma ve ilgeç"
            } else if nxt.is_some_and(|q| {
                matches!(q.end.as_str(), "VERB" | "ADV" | "ADJ")
                    && !(q.end == "ADJ"
                        && other("DET")
                        && r.len() > 1
                        && r[1].nominal()
                        && r[0].nominal())
            }) {
                yes = "zarf ve sağ yüklem ya da niteleyici"
            } else {
                no = "zarfın sağ bağı eksik"
            }
        }
        "CONJ" => {
            if matches!(rf, "da" | "de")
                && left
                    .and_then(|w| w.raw.chars().last())
                    .is_some_and(|ch| crate::text_props::flags(ch) & 1 != 0)
            {
                yes = CONJ
            } else {
                no = "bağlaç kanıtı eksik"
            }
        }
        "ADP" => no = "ilgeç istemi açık",
        "INTJ" => {
            if left.is_none_or(|w| !w.complete || w.paths.is_empty())
                && right.is_some_and(|w| unicode::first_upper(&w.raw))
            {
                yes = "ünlem sınırı"
            } else {
                no = "ünlem bağlamı açık"
            }
        }
        "NOUN" => {
            if p.has("VN_MA") && (p.affix("POSS_") || p.affix("CASE_")) {
                yes = VN
            } else if p.pos == "NOUN" && oblique(p) {
                yes = OBLIQUE
            } else if p.pos == "NOUN"
                && p.affix("POSS_")
                && (left.is_some_and(|w| w.nominal() || w.has("CASE_GEN"))
                    || prior.is_some_and(|q| matches!(q.end.as_str(), "ADJ" | "DET" | "PRON")))
            {
                yes = "iyelik ve sol öbek"
            }
        }
        "VERB" if p.affix("TAM_") || p.affix("COP_") => {
            if p.has("TAM_IMP") || !p.affix("AGR_") {
                no = "emir veya eksik kişi"
            } else if matches!(rf, "" | "." | "," | "?" | "!" | "…") {
                yes = "çekimli fiil ve sağ sınır"
            }
        }
        "ADJ" if explicit => yes = ADJ,
        _ => (),
    }
    if p.end == "DET"
        && w.any(|q| q.end == "PRON" && q.root == p.root)
        && (matches!(rf, "" | "…" | "..." | "." | "!" | "?")
            || nxt.is_some_and(|q| q.end == "PRON") && f.head == 0)
    {
        warn = "başsız belirleyici"
    } else if p.end == "VERB"
        && p.has("TAM_FUT")
        && p.has("AGR_3_SING")
        && explicit
        && w.any(|q| {
            q.root == p.root
                && q.end == "ADJ"
                && q.has("PART_FUT")
                && q.tags()[..q.chain.len() - 1] == tags[..tags.len() - 2]
        })
    {
        warn = FUT
    } else if p.end == "VERB"
        && other("CONJ")
        && l.iter()
            .take(5)
            .any(|w| matches!(w.form.as_str(), "sadece" | "yalnızca" | "yalnız"))
        && matches!(rf, "," | "da" | "de")
    {
        warn = "sınırlama ve karşıtlık"
    } else if p.end == "PROPN"
        && unicode::all_upper(&w.raw)
        && right.is_some_and(|w| unicode::all_upper(&w.raw) && w.nominal())
        && !w.raw.contains('\'')
        && w.any(|q| q.end == "ADJ" && q.root == p.root)
    {
        warn = "başlıkta sıfat rakibi"
    } else if p.end == "NOUN"
        && tags == ["POSS_3_SING"]
        && w.any(|q| q.root == p.root && q.tags() == ["CASE_ACC"])
        && f.owner.is_empty()
    {
        let paired = matches!(lf, "ve" | "veya") && at(l, 1).is_some_and(|x| x.has("CASE_ACC"));
        if paired && right.is_some_and(Word::finite)
            || matches!(lf, "ve" | "veya" | "ile")
                && nxt.is_some_and(|q| q.end == "VERB" && q.affix("CONV_"))
        {
            warn = "koşut nesne"
        }
    }
    (yes, no, warn)
}

pub(super) fn first(w: &Word, c: &Window, arms: &Arms) -> (Step, Step) {
    let fixed = |why| (step(w.original, why), step(w.original, "sabit"));
    let Some(p) = w.p() else {
        return fixed("korunan sınır veya eksik yol");
    };
    let s0 = &arms[0][w.id];
    let pair = [&arms[1][w.id], &arms[2][w.id]];
    let same =
        |x: &V| x.get("chosen") == s0.get("chosen") && x.get("chosen_ids") == s0.get("chosen_ids");
    let support = pair
        .iter()
        .filter(|x| x.get("route").text() == "MORPH" && same(x))
        .count();
    if w.original {
        if !pair.iter().all(|x| {
            x.get("route").text() == "BPE" && x.get("reason").text() == "P562_BELOW_THRESHOLD"
        }) {
            return fixed("çift eşik reddi yok");
        }
    } else {
        if s0.get("reason").text() != "P180_BPE" {
            return fixed("eski engel korunuyor");
        }
        if support == 0 {
            return fixed("kabul edilen aynı fiziksel yol yok");
        }
    }
    let f = shadow::decide(w, p, c);
    let (yes, no, warn) = evidence(w, p, c, &f);
    let count = w.count(&p.key);
    let other = w.counts.iter().map(|x| x.1).sum::<u64>() - count;
    let l = &c.l[..c.l.len().min(4)];
    let r = &c.r[..c.r.len().min(7)];
    if w.original {
        let diff: Vec<_> = pair
            .iter()
            .map(|x| string(x.get("chosen")))
            .filter(|&k| !k.is_empty() && k != p.key)
            .collect();
        let joint = diff.len() == 2 && diff[0] == diff[1];
        let why = if f.alt.is_some_and(|(q, _)| diff.contains(&q.key.as_str())) {
            AGREED
        } else if !warn.is_empty() {
            warn
        } else if joint {
            "ortak rakip"
        } else if f.alt.is_some_and(|(_, t)| t == 'C')
            || count == 0 && other > 0 && !diff.is_empty()
        {
            "rakip ve destek"
        } else {
            return fixed("ret için bağımsız kanıt yok");
        };
        let second = if why == "ortak rakip" {
            step(true, "tek başına iki seçicinin uyuşması yetersiz")
        } else if why == AGREED && f.alt.is_some_and(|(_, t)| t == 'A') {
            participle(p, f.alt.unwrap().0, l, r)
        } else if warn == FUT {
            future(w, p, r)
        } else {
            step(false, "diğer ret korundu")
        };
        return (step(false, why), second);
    }
    if !pair.into_iter().all(same) || f.alt.is_some() || !warn.is_empty() {
        return fixed("rakip öneri");
    }
    if !alpha(&w.raw) || w.raw.chars().count() < 2 || unicode::all_upper(&w.raw) {
        return fixed("yazım riski");
    }
    if !no.is_empty() {
        return fixed(no);
    }
    let dominant = count > other;
    if other > 0 && !dominant && !(count > 0 && yes == CONJ) {
        return fixed("sıklıkta rakip");
    }
    let why = if !yes.is_empty() && dominant {
        yes
    } else if support == 2 && dominant && other == 0 && p.end == "NOUN" {
        "iki kabul ve tek gözlenen ad yolu"
    } else if !yes.is_empty()
        && (count > 0
            || support == 2
            || p.pos == "NOUN" && matches!(p.end.as_str(), "NOUN" | "VERB") && other == 0)
        || dominant && support == 2 && matches!(p.end.as_str(), "NOUN" | "ADJ")
    {
        if yes.is_empty() {
            "iki kabul ve baskın yol"
        } else {
            yes
        }
    } else {
        return fixed("ek destek yetersiz");
    };
    let second = if matches!(yes, VN | OBLIQUE | ADJ) {
        admit(p, l, r)
    } else {
        step(true, "diğer kabul korundu")
    };
    (step(true, why), second)
}
pub(super) fn plain(w: &Word, p: &PathInfo, rt: &mut Runtime) -> io::Result<bool> {
    let root = lower(&p.root);
    let stem = w
        .form
        .chars()
        .take(root.chars().count() + 2)
        .collect::<String>();
    if root.is_empty()
        || !alpha(&w.form)
        || !(stem == format!("{root}ma") || stem == format!("{root}me"))
    {
        return Ok(false);
    }
    for (k, n) in rt.frequencies.word(&stem)? {
        let q = PathInfo::parse(&k)?;
        if n > 0 && q.root == stem && q.bare("NOUN") {
            return Ok(true);
        }
    }
    Ok(false)
}
pub(super) fn derived(
    w: &Word,
    c: &Window,
    prior: &[(Step, Step)],
    rt: &mut Runtime,
) -> io::Result<Step> {
    let ok = prior[w.j].1.ok;
    let keep = |why| Ok(step(ok, why));
    let Some(p) = w.choice().filter(|p| p.has("VN_MA")) else {
        return keep("eylem adı dışı");
    };
    if !ok {
        return keep("önceki ret korunuyor");
    }
    if w.original {
        return keep("P185 kabulü korunuyor");
    }
    if !w.ready || w.paths.len() != 1 {
        return keep("arama veya aday belirsiz");
    }
    let n = p.chain.len();
    if !(p.pos == "VERB"
        && p.end == "NOUN"
        && (n == 2 || n == 3 && p.chain[2].0.starts_with("CASE_"))
        && seq(&p.chain[..2], &[("VN_MA", "NOUN"), ("POSS_3_SING", "-")]))
    {
        return keep("farklı kişi, çatı, olumsuzluk veya türetim");
    }
    let trusted = |j| at(&c.l, j).filter(|t| prior[t.j].1.ok).and_then(Word::p);
    if !trusted(0)
        .is_some_and(|q| q.pos == "ADJ" && q.end == "NOUN" && seq(&q.chain, &[("A_NESS", "NOUN")]))
    {
        return keep("bitişik yalın türemiş ad yok");
    }
    if trusted(1).is_some_and(|q| q.has("CASE_GEN")) {
        return keep("açık ilgi eki");
    }
    if w.count(&p.key) > 0 {
        return keep("seçilen yol bu yazımda gözlenmiş");
    }
    if !plain(w, p, rt)? {
        return keep("bağımsız ad kanıtı yok");
    }
    Ok(step(false, "türemiş tamlayan ve bağımsız ad kanıtı"))
}

pub(super) fn checks() -> io::Result<()> {
    let p = PathInfo::parse(r#"["ev","NOUN",[["POSS_2_SING","-"],["CASE_LOC","-"]],"NOUN"]"#)?;
    if admit(&p, &[], &[]).ok {
        return Err(json::err("P565 ikinci kişi"));
    }
    let q = PathInfo::parse(r#"["oku","VERB",[["VN_MA","NOUN"],["POSS_3_SING","-"]],"NOUN"]"#)?;
    if !admit(&q, &[], &[]).ok {
        return Err(json::err("P565 eylem adı"));
    }
    Ok(())
}
