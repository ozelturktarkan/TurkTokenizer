//! P571 ortak kapısı. Komşu önerileri sabittir, bir aşama yalnız biten aşamaları görür.
use super::*;
use std::collections::BTreeMap;
#[path = "early.rs"]
mod early;
#[path = "late.rs"]
mod late;
#[path = "shadow.rs"]
mod shadow;

fn lower(raw: &str) -> String {
    raw.replace('I', "ı")
        .replace('İ', "i")
        .to_lowercase()
        .replace('’', "'")
}
fn named(t: &str) -> bool {
    matches!(t, "NOUN" | "PROPN")
}
fn route(ok: bool) -> &'static str {
    if ok {
        "MORPH"
    } else {
        "BPE"
    }
}
type Chain = Vec<(String, String)>;
fn seq(c: &[(String, String)], xs: &[(&str, &str)]) -> bool {
    c.len() == xs.len() && c.iter().zip(xs).all(|(a, b)| a.0 == b.0 && a.1 == b.1)
}
fn ends(c: &[(String, String)], xs: &[(&str, &str)]) -> bool {
    c.len() >= xs.len() && seq(&c[c.len() - xs.len()..], xs)
}
struct PathInfo {
    key: String,
    root: String,
    pos: String,
    chain: Chain,
    end: String,
}
impl PathInfo {
    fn parse(key: &str) -> io::Result<Self> {
        let (root, pos, chain, end) = features::path(key)?;
        Ok(Self {
            key: key.into(),
            root,
            pos,
            chain,
            end,
        })
    }
    fn tags(&self) -> Vec<&str> {
        self.chain.iter().map(|x| x.0.as_str()).collect()
    }
    fn has(&self, t: &str) -> bool {
        self.chain.iter().any(|x| x.0 == t)
    }
    fn affix(&self, prefix: &str) -> bool {
        self.chain.iter().any(|x| x.0.starts_with(prefix))
    }
    fn noun(&self) -> bool {
        named(&self.pos) && named(&self.end)
    }
    fn finite(&self) -> bool {
        self.end == "VERB" && self.affix("AGR_") && self.affix("TAM_")
    }
    fn bare(&self, pos: &str) -> bool {
        self.pos == pos && self.end == pos && self.chain.is_empty()
    }
}
struct Word {
    id: usize,
    j: usize,
    raw: String,
    form: String,
    morph: bool,
    complete: bool,
    ready: bool,
    original: bool,
    paths: Vec<PathInfo>,
    selected: Option<usize>,
    counts: Vec<(String, u64)>,
}
impl Word {
    fn choice(&self) -> Option<&PathInfo> {
        self.selected.map(|i| &self.paths[i])
    }
    fn known(&self) -> Option<&PathInfo> {
        self.choice().filter(|_| self.complete)
    }
    fn p(&self) -> Option<&PathInfo> {
        self.choice().filter(|_| self.ready)
    }
    fn any(&self, test: impl Fn(&PathInfo) -> bool) -> bool {
        self.complete && self.paths.iter().any(test)
    }
    fn has(&self, tag: &str) -> bool {
        self.any(|p| p.has(tag))
    }
    fn nominal(&self) -> bool {
        self.any(PathInfo::noun)
    }
    fn finite(&self) -> bool {
        self.any(PathInfo::finite)
    }
    fn count(&self, key: &str) -> u64 {
        self.counts.iter().find(|x| x.0 == key).map_or(0, |x| x.1)
    }
    fn read(rt: &mut Runtime, plan: &raw::Plan, id: usize, span: &V) -> io::Result<Self> {
        let u = &plan.units[id];
        let raw: String = plan.chars[u.span.start as usize..u.span.end as usize]
            .iter()
            .collect();
        let morph = matches!(u.span.kind, 1 | 2);
        let complete = !morph || span.get("complete").boolean();
        let paths = span
            .get("keys")
            .array()
            .iter()
            .map(|v| PathInfo::parse(v.text()))
            .collect::<io::Result<Vec<_>>>()?;
        let selected = if let V::String(k) = span.get("chosen") {
            Some(
                paths
                    .iter()
                    .position(|p| p.key == *k)
                    .ok_or_else(|| json::err("P185 candidate missing"))?,
            )
        } else {
            None
        };
        let ready = complete
            && span.get("boundary").boolean()
            && span.get("chosen_ids").truthy()
            && selected.is_some();
        let counts = if ready {
            rt.frequencies.word(&raw)?
        } else {
            vec![]
        };
        Ok(Self {
            id,
            j: u.index as usize,
            form: lower(&raw),
            raw,
            morph,
            complete,
            ready,
            original: span.get("route").text() == "MORPH",
            paths,
            selected,
            counts,
        })
    }
}
type Side<'a> = &'a [&'a Word];
fn at<'a>(side: Side<'a>, i: usize) -> Option<&'a Word> {
    side.get(i).copied()
}
fn form<'a>(side: Side<'a>, i: usize) -> &'a str {
    at(side, i).map_or("", |w| &w.form)
}
struct Window<'a> {
    l: Vec<&'a Word>,
    r: Vec<&'a Word>,
}
fn space(c: &char) -> bool {
    matches!(c, ' ' | '\t' | '\u{a0}')
}
fn adjacent(plan: &raw::Plan, a: &Word, b: &Word) -> bool {
    let lo = plan.units[a.id].span.end as usize;
    let hi = plan.units[b.id].span.start as usize;
    a.morph && b.morph && lo < hi && plan.chars[lo..hi].iter().all(space)
}
impl<'a> Window<'a> {
    fn wide(group: &'a [Word], i: usize) -> Self {
        Self {
            l: group[..i].iter().rev().take(10).collect(),
            r: group[i + 1..].iter().take(15).collect(),
        }
    }
    fn near(group: &'a [Word], i: usize, plan: &raw::Plan) -> Self {
        let l = (0..i)
            .rev()
            .take(6)
            .take_while(|&j| adjacent(plan, &group[j], &group[j + 1]))
            .map(|j| &group[j])
            .collect();
        let r = (i + 1..group.len())
            .take(6)
            .take_while(|&j| adjacent(plan, &group[j - 1], &group[j]))
            .map(|j| &group[j])
            .collect();
        Self { l, r }
    }
}
#[derive(Clone, Copy)]
struct Step {
    ok: bool,
    why: &'static str,
}
fn step(ok: bool, why: &'static str) -> Step {
    Step { ok, why }
}
fn fallback(w: &Word) -> Vec<u32> {
    codec::encode(w.raw.as_bytes())
}
fn string(v: &V) -> &str {
    if let V::String(s) = v {
        s
    } else {
        ""
    }
}
type Arms = [Vec<V>; 3];
type Bank = BTreeMap<String, BTreeSet<Vec<u32>>>;

// Preserve all realizations, even if one canonical key has more than one ID sequence.
pub(super) fn physical(codec: &mut Codec, pool: &Pool, word: &str) -> io::Result<Bank> {
    let mut bank = Bank::new();
    for (j, c) in pool.candidates().iter().enumerate() {
        let ids = bank.entry(c.key.clone()).or_default();
        if c.encodable {
            ids.insert(pool.physical(codec, word, j)?);
        }
    }
    Ok(bank)
}
fn ids(v: &V) -> io::Result<Vec<u32>> {
    v.array()
        .iter()
        .map(|x| {
            let i = x.usize()?;
            if i >= 345127 {
                return Err(json::err("ID range"));
            }
            Ok(i as u32)
        })
        .collect()
}
fn emit(w: &Word, arms: &Arms, bank: &Bank, final_ok: bool) -> io::Result<V> {
    let s0 = &arms[0][w.id];
    let mut span = s0.clone();
    if w.original == final_ok {
        return Ok(span);
    }
    let Some(p) = w.p() else {
        return Err(json::err("protected boundary"));
    };
    let proposed = ids(s0.get("chosen_ids"))?;
    if !bank
        .get(&p.key)
        .is_some_and(|paths| paths.contains(&proposed))
    {
        return Err(json::err("P185 ids"));
    }
    let pair = [&arms[1][w.id], &arms[2][w.id]];
    let result = if final_ok {
        if s0.get("reason").text() != "P180_BPE"
            || !pair.iter().all(|x| {
                x.get("chosen") == s0.get("chosen") && x.get("chosen_ids") == s0.get("chosen_ids")
            })
            || !pair
                .iter()
                .any(|x| x.get("route").text() == "MORPH" && x.get("ids") == s0.get("chosen_ids"))
        {
            return Err(json::err("P571 unsupported admission"));
        }
        s0.get("chosen_ids").clone()
    } else {
        ids_value(&fallback(w))
    };
    span.set("route", s(route(final_ok)));
    span.set("ids", result);
    span.set(
        "reason",
        s(if final_ok {
            "P571_P568_ADMIT"
        } else {
            "P571_P568_BPE"
        }),
    );
    span.set("risk", V::Null);
    span.set("prob", V::Null);
    Ok(span)
}
fn check_roundtrip(rt: &mut Runtime, plan: &raw::Plan, spans: &[V]) -> io::Result<usize> {
    let mut tokens = Vec::new();
    for row in spans {
        tokens.extend(ids(row.get("ids"))?)
    }
    let raw: String = plan.chars.iter().collect();
    if rt.decode_bytes(&tokens)? != raw.as_bytes() {
        return Err(json::err("P571 decode"));
    }
    Ok(tokens.len())
}
pub(super) fn apply(
    rt: &mut Runtime,
    plan: &raw::Plan,
    arms: &Arms,
    banks: BTreeMap<usize, Bank>,
) -> io::Result<V> {
    let mut groups: Vec<Vec<Word>> = plan.groups.iter().map(|_| vec![]).collect();
    for (id, u) in plan.units.iter().enumerate() {
        if u.group == u32::MAX {
            continue;
        }
        let group = &mut groups[u.group as usize];
        if group.len() != u.index as usize {
            return Err(json::err("group position"));
        }
        group.push(Word::read(rt, plan, id, &arms[0][id])?);
    }
    let mut final_spans = arms[0].clone();
    let mut stages = V::Object(Default::default());
    let mut alternatives = V::Object(Default::default());
    let mut restored = 0;
    for group in &groups {
        let mut prior = vec![(step(false, ""), step(false, "")); group.len()];
        for w in group.iter().filter(|w| w.morph) {
            prior[w.j] = early::first(w, &Window::wide(group, w.j), arms);
        }
        let mut past = vec![step(false, ""); group.len()];
        for w in group.iter().filter(|w| w.morph) {
            past[w.j] = early::derived(w, &Window::near(group, w.j, plan), &prior, rt)?;
        }
        let mut last = vec![step(false, ""); group.len()];
        for w in group.iter().filter(|w| w.morph) {
            let bank = &banks[&w.id];
            let (result, record) = late::consider(
                w,
                &Window::near(group, w.j, plan),
                &past,
                arms,
                plan,
                rt,
                bank,
            )?;
            last[w.j] = result;
            alternatives.set(&w.id.to_string(), record);
        }
        for w in group.iter().filter(|w| w.morph) {
            let (a, b) = prior[w.j];
            let c = past[w.j];
            let d = last[w.j];
            let e = late::finish(w, &Window::near(group, w.j, plan), &past, &last);
            if d.ok != e.ok && d.why == late::PAIR {
                restored += 1
            }
            if c.ok != w.original && w.original {
                let fallback = ids_value(&fallback(w));
                if !arms[1..].iter().all(|arm| {
                    arm[w.id].get("reason").text() == "P562_BELOW_THRESHOLD"
                        && arm[w.id].get("ids") == &fallback
                }) {
                    return Err(json::err("P564 paired rejection"));
                }
            }
            final_spans[w.id] = emit(w, arms, &banks[&w.id], e.ok)?;
            let base = arms[0][w.id].get("reason").text();
            stages.set(
                &w.id.to_string(),
                obj!(
 "routes":json::strings([w.original,a.ok,b.ok,c.ok,d.ok,e.ok].map(route)),
 "reasons":json::strings([base,a.why,b.why,c.why,d.why,e.why])),
            );
        }
    }
    if restored % 2 != 0 || stages.fields().len() != banks.len() {
        return Err(json::err("P568 scope"));
    }
    let count = check_roundtrip(rt, plan, &final_spans)?;
    let paths = V::Object(
        banks
            .into_iter()
            .map(|(id, bank)| {
                (
                    id.to_string(),
                    V::Object(
                        bank.into_iter()
                            .map(|(k, paths)| {
                                (
                                    k,
                                    V::Array(paths.iter().map(|seq| ids_value(seq)).collect()),
                                )
                            })
                            .collect(),
                    ),
                )
            })
            .collect(),
    );
    Ok(
        obj!("spans":V::Array(final_spans),"tokens":n(count),"stages":stages,"p567":alternatives,"paths":paths),
    )
}

#[path = "checks.rs"]
mod checks;
pub(super) fn controls() -> io::Result<()> {
    checks::check_all()
}
