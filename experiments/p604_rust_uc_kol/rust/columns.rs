//! P561-B. Aynı kök ve aynı ön zincirde karşıt okuma bulunursa sütun ekle.
use crate::{
    features,
    unicode::{first_upper, lower},
};
use std::{collections::BTreeMap, io};
const END: [&str; 4] = [".", "!", "?", "…"];
fn punct(t: &str) -> bool {
    END.contains(&t) || matches!(t, "," | ":" | ";" | "—" | "(" | ")" | "\"" | "“" | "”")
}
fn ending(t: &str) -> bool {
    ["ın", "in", "un", "ün"].iter().any(|x| t.ends_with(x))
}
fn gen(t: &str) -> bool {
    ending(t)
        && t.chars()
            .filter(|c| crate::text_props::flags(*c) & 1 != 0)
            .count()
            >= 3
}
fn pair(l: &[String], strict: bool) -> bool {
    l.windows(3).any(|x| {
        x[1] == "ve" && super::alpha(&x[0]) && if strict { gen(&x[2]) } else { ending(&x[2]) }
    })
}
fn distribution(l: &[String]) -> bool {
    (3..l.len()).any(|i| {
        let t = l[i].as_str();
        let after = &l[i + 1..];
        let repeated = matches!(t, "ayrı" | "tek") && after.first() == Some(&l[i]);
        (repeated
            || (t == "sırasıyla"
                && after.iter().any(|v| v == "ve")
                && after
                    .iter()
                    .filter(|v| v.chars().any(|ch| crate::raw_props::flags(ch) & 8 != 0))
                    .count()
                    >= 2))
            && pair(&l[..i], false)
    })
}
fn cue(f: usize, l: &[String], right: &str) -> u32 {
    let near = &l[l.len().saturating_sub(4)..];
    let stop = right.is_empty() || punct(right);
    let r = lower(right);
    match f {
        0 => {
            if distribution(l) {
                0
            } else if l.iter().any(|w| w == "onların") {
                1
            } else if pair(l, true) {
                2
            } else if l.iter().any(|w| w == "onun" || gen(w)) {
                3
            } else {
                4
            }
        }
        1 => {
            if near
                .iter()
                .any(|w| matches!(w.as_str(), "onun" | "onların"))
            {
                0
            } else if near.iter().any(|w| gen(w)) {
                1
            } else {
                match near.last().map(String::as_str) {
                    Some("bu" | "şu" | "o") => 2,
                    Some("bir") => 3,
                    _ if stop => 4,
                    _ => 5,
                }
            }
        }
        2 => match r.as_str() {
            "takdirde" | "halinde" | "hâlinde" | "durumunda" => 0,
            "sürece" | "zaman" | "anda" | "sırada" => 1,
            "için" | "gibi" | "kadar" | "üzere" => 2,
            _ if stop => 3,
            _ => 4,
        },
        _ => {
            if right.is_empty() || END.contains(&right) {
                0
            } else if matches!(right, "," | ":" | ";") {
                1
            } else if matches!(r.as_str(), "ve" | "ama" | "fakat" | "ancak") {
                2
            } else if first_upper(right) {
                3
            } else {
                4
            }
        }
    }
}
type Event = (String, String);
type Pool = (usize, String, String, Vec<Event>, Option<Event>);
pub(crate) fn columns(
    words: &[String],
    i: usize,
    keys: &BTreeMap<&str, usize>,
) -> io::Result<BTreeMap<usize, Vec<u32>>> {
    let mut result = BTreeMap::<usize, Vec<u32>>::new();
    if keys.len() < 2 {
        return Ok(result);
    }
    let mut pools = BTreeMap::<Pool, Vec<(usize, u32)>>::new();
    for (&key, &j) in keys {
        let (root, pos, chain, end) = features::path(key)?;
        let n = chain.len();
        if n == 0 {
            continue;
        }
        let tags: Vec<&str> = chain.iter().map(|x| x.0.as_str()).collect();
        let mut add = |f, k, tail: Option<Event>, kind| {
            pools
                .entry((f, root.clone(), pos.clone(), chain[..k].to_vec(), tail))
                .or_default()
                .push((j, kind))
        };
        if end == "NOUN" {
            if tags.iter().filter(|&&t| t == "VN_MA").count() == 1 {
                let a = tags.iter().position(|&t| t == "VN_MA").unwrap();
                if chain[a].1 == "NOUN" {
                    let kind = match &tags[a + 1..] {
                        ["NUMBER_PL", "POSS_3_SING"] => Some(0),
                        ["NUMBER_PL", "POSS_3_PLUR"] => Some(1),
                        ["POSS_3_PLUR"] => Some(2),
                        _ => None,
                    };
                    if let Some(k) = kind {
                        add(0, a + 1, None, k)
                    }
                }
            }
            if matches!(tags[n - 1], "POSS_3_SING" | "CASE_ACC") {
                add(1, n - 1, None, (tags[n - 1] == "CASE_ACC") as u32)
            }
        }
        let nominal = matches!(end.as_str(), "NOUN" | "ADJ");
        if pos == "VERB"
            && nominal
            && n >= 2
            && tags[n - 2] == "PART_DIK"
            && chain[n - 2].1 == end
            && tags[n - 1].starts_with("POSS_")
            && chain[n - 1].1 == "-"
        {
            add(2, n - 2, Some(chain[n - 1].clone()), (end == "ADJ") as u32)
        }
        if tags.contains(&"VOICE_PASS") {
            if end == "VERB" && tags.ends_with(&["TAM_FUT", "AGR_3_SING"]) {
                add(3, n - 2, None, 0)
            } else if nominal && tags[n - 1] == "PART_FUT" && chain[n - 1].1 == end {
                add(3, n - 1, None, if end == "ADJ" { 1 } else { 2 })
            }
        }
    }
    if pools.is_empty() {
        return Ok(result);
    }
    let mut l: Vec<_> = words[..i]
        .iter()
        .rev()
        .take(16)
        .take_while(|s| !punct(s))
        .map(|x| lower(x))
        .collect();
    l.reverse();
    let right = words.get(i + 1).map_or("", String::as_str);
    for ((f, ..), pairs) in pools {
        if pairs.iter().all(|x| x.1 == pairs[0].1) || (f == 3 && !pairs.iter().any(|x| x.1 == 0)) {
            continue;
        }
        let (base, width) = [(0, 5), (15, 6), (27, 5), (37, 5)][f];
        let c = cue(f, &l, right);
        for (j, k) in pairs {
            result
                .entry(j)
                .or_default()
                .push(1048576 + base + k * width + c);
        }
    }
    for ids in result.values_mut() {
        ids.sort_unstable();
    }
    Ok(result)
}
