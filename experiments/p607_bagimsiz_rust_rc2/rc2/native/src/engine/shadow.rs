//! P546. Only a unique positive alternative can act as evidence.
use super::*;
fn bound(t: &str) -> bool {
    matches!(
        t,
        "ve" | "veya"
            | "ya"
            | "ama"
            | "fakat"
            | "ancak"
            | "ile"
            | "lakin"
            | "çünkü"
            | "da"
            | "de"
            | "ki"
            | "ise"
            | "yahut"
    )
}
fn soft(t: &str) -> bool {
    matches!(t, "," | "ve" | "veya" | "ama" | "ancak" | "fakat" | "yahut")
}
fn post(t: &str) -> bool {
    matches!(
        t,
        "için"
            | "kadar"
            | "gibi"
            | "diye"
            | "göre"
            | "üzere"
            | "beri"
            | "sonra"
            | "önce"
            | "rağmen"
            | "sanki"
            | "mi"
            | "mı"
            | "mu"
            | "mü"
    )
}
fn digit(c: char) -> bool {
    crate::raw_props::flags(c) & 8 != 0
}
fn window<'a>(side: Side<'a>, allow: bool) -> Side<'a> {
    let k = side
        .iter()
        .take_while(|w| {
            allow && soft(&w.form)
                || (w.complete
                    && w.raw
                        .chars()
                        .any(|c| crate::text_props::flags(c) & 1 != 0 || digit(c))
                    && (allow || !bound(&w.form)))
        })
        .count();
    &side[..k]
}
fn head(side: Side) -> usize {
    for (j, w) in side.iter().take(4).enumerate() {
        if bound(&w.form) || post(&w.form) || !w.complete {
            break;
        }
        if matches!(
            w.form.as_str(),
            "bir" | "bu" | "şu" | "o" | "her" | "bazı" | "birkaç"
        ) {
            continue;
        }
        if w.nominal() {
            return j + 1;
        }
        if !w.any(|p| p.end == "ADJ") {
            break;
        }
    }
    0
}
pub(super) fn person(s: &str) -> &'static str {
    match s {
        "benim" => "POSS_1_SING",
        "senin" => "POSS_2_SING",
        "onun" => "POSS_3_SING",
        "bizim" => "POSS_1_PLUR",
        "sizin" => "POSS_2_PLUR",
        "onların" => "POSS_3_PLUR",
        _ => "",
    }
}
fn owner(side: Side) -> &'static str {
    for w in side.iter().take(3) {
        let o = person(&w.form);
        if !o.is_empty() {
            return o;
        }
        if w.has("CASE_GEN") || !w.any(|p| matches!(p.end.as_str(), "ADJ" | "DET")) {
            break;
        }
    }
    ""
}
fn parallel(r: Side) -> bool {
    if !soft(form(r, 0)) {
        return false;
    }
    for (j, w) in r.iter().enumerate().take(12).skip(1) {
        if soft(&w.form) {
            return false;
        }
        if w.any(|p| {
            p.end == "NOUN"
                && ends(
                    &p.chain,
                    &[
                        ("PART_DIK", "NOUN"),
                        ("POSS_3_PLUR", "-"),
                        ("CASE_ACC", "-"),
                    ],
                )
        }) && window(&r[j + 1..r.len().min(j + 4)], false)
            .iter()
            .any(|x| x.finite())
        {
            return true;
        }
    }
    false
}
fn repeated(t: &str, l: Side, r: Side) -> bool {
    let Some(i) = l.iter().take(9).position(|w| w.form == t) else {
        return false;
    };
    i > 0
        && r.len() >= 2
        && r.iter().take(8).enumerate().any(|(j, w)| {
            [
                "CASE_DAT", "CASE_ABL", "CASE_ACC", "CASE_INS", "CASE_LOC", "CASE_GEN",
            ]
            .iter()
            .any(|t| l[0].has(t) && w.has(t))
                && r[j + 1..].iter().any(|x| x.finite())
        })
}
fn human(p: &PathInfo) -> bool {
    p.pos == "NOUN"
        && p.end == "NOUN"
        && matches!(
            p.root.as_str(),
            "insan"
                | "öğrenci"
                | "çocuk"
                | "kişi"
                | "arkadaş"
                | "üye"
                | "oyuncu"
                | "çalışan"
                | "yolcu"
                | "genç"
                | "katılımcı"
                | "vatandaş"
                | "işçi"
                | "öğretmen"
                | "aday"
                | "yazar"
                | "okur"
                | "sporcu"
                | "müşteri"
        )
}
pub(super) fn dik(p: &PathInfo, q: &PathInfo) -> bool {
    let a = &p.chain;
    let b = &q.chain;
    let n = a.len();
    p.root == q.root
        && p.pos == "VERB"
        && q.pos == "VERB"
        && p.end == "NOUN"
        && q.end == "ADJ"
        && n >= 2
        && b.len() == n
        && a[..n - 2] == b[..n - 2]
        && seq(&a[n - 2..n - 1], &[("PART_DIK", "NOUN")])
        && seq(&b[n - 2..n - 1], &[("PART_DIK", "ADJ")])
        && a[n - 1] == b[n - 1]
        && a[n - 1].0.starts_with("POSS_")
}
pub(super) struct Evidence<'a> {
    pub alt: Option<(&'a PathInfo, char)>,
    pub head: usize,
    pub owner: &'static str,
}
pub(super) fn decide<'a>(w: &'a Word, p: &PathInfo, ctx: &Window) -> Evidence<'a> {
    let l = window(&ctx.l, false);
    let r = window(&ctx.r, false);
    let rr = window(&ctx.r, true);
    let h = head(r);
    let own = owner(l);
    let offer = |q: &PathInfo| -> Option<char> {
        let same = p.root == q.root;
        let a = &p.chain;
        let b = &q.chain;
        if dik(p, q) && h > 0 {
            return Some('A');
        }
        if same && p.pos == q.pos && p.end == "NOUN" && q.end == "NOUN" {
            if ends(
                a,
                &[
                    ("PART_DIK", "NOUN"),
                    ("NUMBER_PL", "-"),
                    ("POSS_3_PLUR", "-"),
                    ("CASE_ACC", "-"),
                ],
            ) && b.len() + 1 == a.len()
                && a[..a.len() - 3] == b[..b.len() - 2]
                && a[a.len() - 2..] == b[b.len() - 2..]
            {
                let number = l.first().is_some_and(|x| {
                    x.raw.chars().all(digit)
                        || matches!(
                            x.form.as_str(),
                            "çok" | "birçok" | "birkaç" | "tüm" | "bütün"
                        )
                });
                if !number && matches!(own, "" | "POSS_3_PLUR") && parallel(rr) {
                    return Some('B');
                }
            }
            if a.len() == b.len() && !own.is_empty() {
                let mut changes = a.iter().zip(b).filter(|(x, y)| x != y);
                if let Some((x, y)) = changes.next() {
                    if changes.next().is_none() && x.0.starts_with("POSS_") && y.0 == own {
                        return Some('B');
                    }
                }
            }
        }
        if p.pos == "NOUN" && p.end == q.end && q.pos == "ADJ" && own.is_empty() {
            if same
                && b.len() == a.len() + 1
                && seq(&b[..1], &[("ZERO_NOUN", "NOUN")])
                && b[1..] == a[..]
                && matches!(form(l, 0), "daha" | "en" | "pek" | "oldukça")
            {
                return Some('C');
            }
            let stance = matches!(form(l, 1), "her" | "bu" | "şu" | "birçok" | "o" | "bazı")
                && matches!(
                    form(l, 0),
                    "açıdan" | "yönden" | "bakımdan" | "yönüyle" | "bakımlardan"
                )
                || (form(l, 0) == "derece" && form(l, 1) == "son");
            if !same
                && a.len() > 2
                && seq(&a[..2], &[("POSS_3_SING", "-"), ("CASE_LOC", "-")])
                && a[2..] == b[..]
                && b[0].0.starts_with("COP_")
                && stance
            {
                return Some('C');
            }
        }
        if !same
            && p.pos == "VERB"
            && q.pos == "VERB"
            && p.end == "ADJ"
            && q.end == "ADJ"
            && !a.is_empty()
            && seq(&a[..1], &[("VOICE_PASS", "VERB")])
            && b[..] == a[1..]
            && ends(b, &[("POLARITY_NEG", "-"), ("PART_AN", "ADJ")])
            && q.root.starts_with(&p.root)
        {
            let agent = l
                .iter()
                .take(4)
                .any(|x| x.form.starts_with("tarafından") || x.form == "tarafınca");
            let modal = h > 0
                && rr.len() > h + 1
                && matches!(form(rr, h), "da" | "de")
                && window(&rr[h + 1..rr.len().min(h + 4)], false)
                    .iter()
                    .any(|x| x.any(|p| p.finite() && p.has("ABILITY")));
            if h > 0
                && r[h - 1].any(human)
                && !agent
                && (modal || l.first().is_some_and(|x| x.has("CASE_DAT")))
            {
                return Some('C');
            }
        }
        if p.pos == "VERB" && p.end == "VERB" && q.bare("CONJ") && repeated(&w.form, l, r) {
            return Some('D');
        }
        if same
            && a.is_empty()
            && b.is_empty()
            && ((p.pos == "PRON" && q.pos == "DET" && h == 1)
                || (p.pos == "ADJ"
                    && q.pos == "PROPN"
                    && w.raw.contains('\'')
                    && unicode::first_upper(&w.raw)
                    && h == 0))
        {
            return Some('D');
        }
        None
    };
    let mut options = w
        .paths
        .iter()
        .filter(|q| q.key != p.key)
        .filter_map(|q| offer(q).map(|k| (q, k)));
    let first = options.next();
    Evidence {
        alt: if options.next().is_some() {
            None
        } else {
            first
        },
        owner: own,
        head: h,
    }
}
