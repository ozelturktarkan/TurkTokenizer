//! P567 proposes a competing key, P568 may undo a rejection. Never emit that rival.
use super::*;
pub(super) const PAIR: &str = "ikileme ve çekimli fiil";
const OTHER: &str = "ikileme ve olası eylem";
const HEAD: &str = "birleşik eylem ve sıfat-fiil";
fn numeral(x: &str) -> Option<(String, String)> {
    let x = lower(x);
    let b = x.as_bytes();
    let mut n = b.iter().take_while(|v| v.is_ascii_digit()).count();
    if n == 0 {
        return None;
    }
    if n + 1 < b.len() && matches!(b[n], b',' | b'.') && b[n + 1].is_ascii_digit() {
        n += 1;
        n += b[n..].iter().take_while(|v| v.is_ascii_digit()).count();
    }
    if !x[n..]
        .chars()
        .all(|c| c.is_ascii_lowercase() || "çğıöşü".contains(c))
    {
        return None;
    }
    Some((x[..n].into(), x[n..].into()))
}
fn paired(before: &str, after: &str) -> bool {
    if !before.ends_with([' ', '\t']) || !after.starts_with([' ', '\t']) {
        return false;
    }
    let a = before.split_whitespace().next_back().and_then(numeral);
    let b = after
        .split_whitespace()
        .next()
        .and_then(|t| numeral(t.trim_end_matches(['.', ',', '?', '!'])));
    matches!((a,b),(Some((x,u)),Some((y,v))) if u==v&&x!=y)
}
fn titled(t: &str) -> bool {
    alpha(t) && unicode::first_upper(t) && t.chars().skip(1).all(|ch| ch.is_lowercase())
}
fn nominal(w: &Word) -> bool {
    w.p().is_some_and(|p| named(&p.end) || p.end == "PRON")
}
fn has(w: &Word, k: &str) -> bool {
    w.p().is_some_and(|p| p.has(k))
}
fn unique<'a>(w: &'a Word, p: &PathInfo, test: impl Fn(&PathInfo) -> bool) -> Option<&'a PathInfo> {
    let mut found = w.paths.iter().filter(|q| p.key != q.key && test(q));
    let first = found.next();
    if found.next().is_none() {
        first
    } else {
        None
    }
}
type Rival<'a> = (&'static str, Option<&'a PathInfo>, bool);
fn decision<'a>(
    w: &'a Word,
    c: &Window,
    past: &[Step],
    arms: &Arms,
    plan: &raw::Plan,
    rt: &mut Runtime,
) -> io::Result<Rival<'a>> {
    if !past[w.j].ok {
        return Ok(("önceki ret", None, false));
    }
    let Some(p) = w.p() else {
        return Ok(("eksik arama veya sınır", None, false));
    };
    let (l, r) = (&c.l[..], &c.r[..]);
    let left = at(l, 0);
    let right = at(r, 0);
    let lf = form(l, 0);
    let rf = form(r, 0);
    let next = right.and_then(Word::p);
    let t = p.tags();
    let count = w.count(&p.key);
    if p.pos == "PART" && t == ["COP_PRESENT", "AGR_3_SING"] {
        return Ok(("parçacık ve sıfır ek fiil", None, false));
    }
    if p.pos == "NOUN"
        && t == ["CASE_INS"]
        && titled(&w.raw)
        && left.is_some_and(|x| {
            titled(&x.raw)
                && past[x.j].ok
                && x.p()
                    .is_some_and(|q| q.pos == "PROPN" && q.chain.is_empty())
        })
        && count == 0
        && !w.any(|q| q.pos == "PROPN" && q.chain.is_empty())
        && w.any(|q| q.pos == "PROPN" && q.end == "VERB")
    {
        return Ok((
            "özel ad sonrası kesmesiz araç hâli ve eksik yalın ad",
            None,
            true,
        ));
    }
    if p.pos == "VERB"
        && p.end == "NOUN"
        && t == ["VN_MA", "POSS_3_SING", "CASE_INS"]
        && w.paths.len() == 1
        && l.len() > 1
        && matches!(lf, "geri" | "ileri" | "ön" | "yeniden")
        && has(l[1], "CASE_GEN")
        && count == 0
        && early::plain(w, p, rt)?
    {
        return Ok(("ilgi eki, yön ve bağımsız ad", None, true));
    }
    if w.paths.len() == 1 {
        return Ok(("tek aday", None, false));
    }
    let span = plan.units[w.id].span;
    let others = [1, 2].map(|i| string(arms[i][w.id].get("chosen")));
    if let Some(conj) = unique(w, p, |q| q.bare("CONJ")) {
        if p.pos == "ADP"
            && w.form == "ile"
            && paired(
                &plan.chars[..span.start as usize].iter().collect::<String>(),
                &plan.chars[span.end as usize..].iter().collect::<String>(),
            )
        {
            return Ok(("eş birimli iki sayı arasında bağlaç", Some(conj), true));
        }
        if p.end == "VERB"
            && l.iter()
                .skip(1)
                .any(|x| x.form == w.form && x.p().is_some_and(|y| y.pos == "CONJ"))
            && others.contains(&conj.key.as_str())
            && l.iter().any(|x| has(x, "CASE_ABL"))
            && r.iter().any(|x| has(x, "CASE_ABL"))
        {
            return Ok(("yinelenen bağlaç ve paralel ayrılma", Some(conj), true));
        }
        if p.pos == "ADP"
            && r.iter()
                .skip(1)
                .take(3)
                .any(|x| x.form.starts_with("arası"))
        {
            return Ok(("aralık bildiren öbek", Some(conj), false));
        }
    }
    if let Some(adv) = unique(w, p, |q| q.bare("ADV")).filter(|_| p.pos == "ADJ" && t.is_empty()) {
        let run = if rf == w.form {
            &r[1..]
        } else if lf == w.form {
            r
        } else {
            &[]
        };
        if at(run, 0)
            .and_then(Word::p)
            .is_some_and(|x| x.pos == "VERB" && x.affix("TAM_"))
        {
            return Ok((PAIR, Some(adv), true));
        }
        if run
            .iter()
            .take(4)
            .any(|x| x.p().is_some_and(|q| q.pos == "VERB"))
        {
            return Ok((OTHER, Some(adv), false));
        }
        if next.is_some_and(|x| x.pos == "VERB" && (x.affix("TAM_") || x.affix("PART_"))) {
            return Ok(("eylem önünde zarf adayı", Some(adv), false));
        }
    }
    if matches!(lf, "benim" | "senin" | "bizim" | "sizin") {
        let person = shadow::person(lf);
        if let Some(q) = unique(w, p, |q| {
            q.pos == "NOUN"
                && q.end == "NOUN"
                && q.has(person)
                && (p.end == "VERB"
                    || q.root == p.root && !t.is_empty() && q.tags().last() == t.last())
        }) {
            return Ok((
                "açık kişi uyumu",
                Some(q),
                p.end == "VERB" && right.is_some_and(nominal),
            ));
        }
    }
    if p.pos == "NOUN" && t.is_empty() && matches!(lf, "yer" | "ele") && right.is_some() {
        if let Some(q) = unique(w, p, |q| {
            q.pos == "VERB" && q.end == "ADJ" && q.tags() == ["PART_AN"]
        }) {
            return Ok((
                HEAD,
                Some(q),
                q.root == "al" && (right.is_some_and(nominal) || matches!(rf, "ve" | "veya")),
            ));
        }
    }
    if p.pos == "VERB"
        && t == ["VN_MA"]
        && left.is_some()
        && right.is_none()
        && l.iter()
            .skip(1)
            .any(|x| has(x, "COP_COND") || has(x, "TAM_COND"))
    {
        if let Some(q) = unique(w, p, |q| {
            q.pos == "VERB" && q.tags() == ["POLARITY_NEG", "TAM_IMP", "AGR_2_SING"]
        }) {
            let after = plan.chars[span.end as usize..].iter().collect::<String>();
            let after = after.trim_start();
            return Ok((
                "koşuldan sonra olumsuz emir",
                Some(q),
                after.starts_with('!') || after.starts_with(":)"),
            ));
        }
    }
    if p.pos == "DET"
        && (right.is_none()
            || matches!(rf, "da" | "de" | "ne" | "kim" | "ise")
            || next.is_some_and(|x| x.end == "VERB" && x.affix("TAM_")))
    {
        if let Some(q) = unique(w, p, |q| q.bare("PRON")) {
            return Ok(("ad başı bulunmayan belirleyici", Some(q), false));
        }
    }
    if p.pos == "NOUN" && p.end == "NOUN" && !t.is_empty() {
        let end = |tag: &str| {
            unique(w, p, |q| {
                q.root == p.root
                    && q.pos == "NOUN"
                    && q.end == "NOUN"
                    && q.tags() == [&t[..t.len() - 1], &[tag]].concat()
            })
        };
        if t.last() == Some(&"CASE_ACC")
            && left.is_some_and(|x| {
                has(x, "CASE_GEN")
                    || nominal(x)
                        && x.p().is_some_and(|y| y.pos == "NOUN" && y.chain.is_empty())
                        && matches!(rf, "var" | "yok" | "ile")
            })
        {
            if let Some(q) = end("POSS_3_SING") {
                return Ok(("tamlayan ve iyelik", Some(q), false));
            }
        }
        if t.last() == Some(&"POSS_3_SING")
            && next.is_some_and(|q| q.pos == "VERB")
            && !l.iter().take(3).any(|x| has(x, "CASE_GEN"))
        {
            if let Some(q) = end("CASE_ACC") {
                return Ok(("eylem önünde nesne", Some(q), false));
            }
        }
    }
    if p.pos == "VERB" && p.end == "ADJ" && p.has("PART_DIK") && !right.is_some_and(nominal) {
        if let Some(q) = unique(w, p, |q| {
            q.root == p.root && q.pos == "VERB" && q.tags() == t && q.end == "NOUN"
        }) {
            return Ok(("başsız sıfat-fiil", Some(q), false));
        }
    }
    if t.is_empty()
        && next.is_some_and(|q| {
            q.pos == "VERB" && matches!(q.root.as_str(), "git" | "gel" | "var" | "dön" | "ulaş")
        })
    {
        if let Some(q) = unique(w, p, |q| {
            q.pos == "NOUN" && q.end == "NOUN" && q.tags() == ["CASE_DAT"]
        }) {
            return Ok(("hareket eylemi ve yönelme", Some(q), false));
        }
    }
    if let Some(q) = unique(w, p, |q| others.contains(&q.key.as_str())) {
        return Ok(("diğer seçicinin önerisi", Some(q), false));
    }
    if let Some(q) = unique(w, p, |q| w.count(&q.key) >= 3.max(3 * count)) {
        return Ok(("donmuş doğal sıklıkta baskın alternatif", Some(q), false));
    }
    Ok(("yetersiz kanıt", None, false))
}

pub(super) fn consider(
    w: &Word,
    c: &Window,
    past: &[Step],
    arms: &Arms,
    plan: &raw::Plan,
    rt: &mut Runtime,
    bank: &Bank,
) -> io::Result<(Step, V)> {
    let (why, alt, mut veto) = decision(w, c, past, arms, plan, rt)?;
    let mut alt_ids = vec![];
    let mut difference = "";
    if let Some(q) = alt {
        let p = w.p().ok_or_else(|| json::err("P567 primary"))?;
        difference = if p.root != q.root {
            "kök"
        } else if p.pos != q.pos {
            "kök türü"
        } else {
            "ek zinciri veya son tür"
        };
        let options = bank
            .get(&q.key)
            .ok_or_else(|| json::err("P567 alternative"))?;
        if options.len() == 1 {
            alt_ids = options.first().unwrap().clone()
        }
        if alt_ids.is_empty() {
            veto = false
        }
    }
    let before = past[w.j].ok;
    let now = before && !veto;
    if veto && (!before || !w.ready) {
        return Err(json::err("P567 veto"));
    }
    let bpe = if veto { fallback(w) } else { vec![] };
    let span = &arms[0][w.id];
    let record = obj!("start":span.get("start").clone(),"end":span.get("end").clone(),
 "before":s(route(before)),"route":s(route(now)),"alt":alt.map_or(V::Null,|q|s(&q.key)),
 "alt_ids":ids_value(&alt_ids),"difference":s(difference),"fallback":ids_value(&bpe),
 "chosen":span.get("chosen").clone(),"candidates":n(w.paths.len()),"reason":s(why),"veto":V::Bool(veto));
    Ok((step(now, why), record))
}
pub(super) fn finish(w: &Word, c: &Window, past: &[Step], last: &[Step]) -> Step {
    let (l, r) = (&c.l[..], &c.r[..]);
    let result = last[w.j];
    let hold = |why| step(result.ok, why);
    let veto = |x: &Word| past[x.j].ok && !last[x.j].ok && x.p().is_some();
    let head = |i| {
        at(r, i)
            .filter(|x| last[x.j].ok && x.paths.len() == 1)
            .and_then(Word::p)
    };
    if matches!(result.why, PAIR | OTHER) {
        let prev = form(l, 0) == w.form;
        let next = form(r, 0) == w.form;
        if prev == next {
            return hold("tekil veya çoklu tekrar");
        }
        let side = if prev { l } else { r };
        if form(side, 1) == w.form {
            return hold("çoklu tekrar");
        }
        if ![w, side[0]]
            .iter()
            .all(|x| last[x.j].why == PAIR && veto(x) && x.p().is_some_and(|p| p.bare("ADJ")))
        {
            return hold("ortak ek ret yok");
        }
        if head(usize::from(next)).is_some_and(|p| p.pos == "VERB" && p.finite()) {
            return hold("tek çekimli başla ikileme reddi korunuyor");
        }
        return step(past[w.j].ok, "çekimli baş tekil doğrulanmadı");
    }
    if result.why == HEAD && !l.is_empty() {
        if veto(w)
            && w.p().is_some_and(|p| p.bare("NOUN"))
            && head(0).is_some_and(|p| p.pos == "PROPN" && p.end == "PROPN" && p.affix("CASE_"))
        {
            return step(past[w.j].ok, "özel adlı başı ayrı incele");
        }
        return hold("ad veya bağlaç önünde önceki karar");
    }
    hold("önceki karar")
}

pub(super) fn checks() -> io::Result<()> {
    if !paired("ora 1,2km ", " 2km.")
        || paired("3km ", " 4m")
        || paired("3 ", " 3")
        || paired("2", " 3")
    {
        return Err(json::err("P567 sayılar"));
    }
    Ok(())
}
