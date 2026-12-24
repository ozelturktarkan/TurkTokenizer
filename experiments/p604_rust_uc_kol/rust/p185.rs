//! P180 reliability, P181 functional scorer and support guard, P184/P185.
use super::*;
use crate::unicode::lower;
type Choice = (Option<usize>, Admission);

fn logit(p: f64, eps: f64) -> f64 {
    let p = p.clamp(eps, 1. - eps);
    math::log(p / (1. - p)).clamp(-12., 12.)
}
fn dot(v: &[f64], weights: &V) -> f64 {
    assert_eq!(v.len(), weights.array().len());
    v.iter()
        .zip(weights.array())
        .map(|(x, w)| x * number(w))
        .sum()
}
fn adjust(model: &V, p: f64, x: &[f64]) -> (bool, f64) {
    let risk = sigmoid((logit(p, 1e-15) + dot(x, model.get("weights"))).clamp(-60., 60.));
    let t = model.get("threshold");
    (*t != V::Null && risk >= number(t), risk)
}
fn parent(rt: &mut Runtime, m: &V, word: &str, pool: &Pool, r: &Ranked) -> io::Result<Admission> {
    let base = pool.evidence(word, r, &mut rt.frequencies)?;
    let Some(p) = base.risk else {
        return Ok(Admission::new(false, base.reason, None));
    };
    let path = json::parse(&pool.candidates()[r.selected.unwrap()].key)?;
    let [root, pos, chain, end] = path.array() else {
        return Err(json::err("P180 key"));
    };
    let keys = [
        vec![
            s(lower(word)),
            root.clone(),
            pos.clone(),
            chain.clone(),
            end.clone(),
        ],
        vec![root.clone(), pos.clone()],
        vec![pos.clone(), chain.clone(), end.clone()],
        vec![
            pos.clone(),
            chain.clone(),
            end.clone(),
            s(if r.ordered.len() == 1 { "one" } else { "many" }),
        ],
    ];
    let model = m.get("parent");
    let x = keys
        .into_iter()
        .enumerate()
        .map(|(i, k)| value(&model.get("tables").array()[i], &V::Array(k).dump()))
        .collect::<Vec<_>>();
    let (ok, risk) = adjust(model, p, &x);
    Ok(Admission::new(
        ok,
        if ok { "P180_ACCEPT" } else { "P180_BPE" },
        Some(risk),
    ))
}
fn family(m: &V, key: &str) -> io::Result<Option<(String, bool)>> {
    let (root, pos, chain, end) = features::path(key)?;
    Ok(
        if chain.is_empty()
            && pos == end
            && matches!(pos.as_str(), "PRON" | "DET")
            && m.get("roots").array().contains(&s(&root))
        {
            Some((root, pos == "PRON"))
        } else {
            None
        },
    )
}
fn signals(m: &V, w: &[String], i: usize) -> f64 {
    let types = m.get("types");
    let weights = m.get("signals");
    let mut z = value(weights, "bias");
    let mut tags = Vec::new();
    for shift in [-2isize, -1, 1, 2] {
        let raw = w
            .get(i.wrapping_add_signed(shift))
            .map_or("#", String::as_str);
        let word = lower(raw);
        let tag = [raw, word.as_str()]
            .iter()
            .map(|k| types.get(k))
            .find(|v| v.truthy())
            .map_or_else(|| if alpha(raw) { "?" } else { &word }, V::text);
        let suffix = word
            .chars()
            .skip(word.chars().count().saturating_sub(3))
            .collect::<String>();
        for k in [
            format!("{shift}p{tag}"),
            format!("{shift}w{word}"),
            format!("{shift}s{suffix}"),
        ] {
            z += value(weights, &k);
        }
        tags.push(tag.to_string());
    }
    let mut cased = false;
    let mut any = false;
    let title = w[i].chars().all(|c| {
        let up = c.is_uppercase();
        let lo = c.is_lowercase();
        let ok = (!up && !lo) || (up && !cased) || (lo && cased);
        cased = up || lo;
        any |= cased;
        ok
    }) && any;
    for k in [
        format!("next={}/{}", tags[2], tags[3]),
        format!("around={}/{}", tags[1], tags[2]),
        format!("title={}", if title { "True" } else { "False" }),
        format!("root={}", lower(&w[i])),
    ] {
        z += value(weights, &k);
    }
    z
}
fn support<'a>(votes: &'a V, w: &[String], i: usize) -> Option<(&'a str, f64)> {
    let mut rows = Vec::new();
    for (side, j) in [("L", i.wrapping_sub(1)), ("R", i + 1)] {
        if let Some(other) = w.get(j).filter(|v| alpha(v)) {
            let k = format!("{}|{}|{}", w[i], side, other);
            if votes.has(&k) {
                rows.push(votes.get(&k));
            }
        }
    }
    if rows.is_empty() {
        rows.push(votes.get(&w[i]));
    }
    let mut key = None;
    let mut count = 0f64;
    for row in rows {
        for (k, v) in row.fields() {
            if key.is_some_and(|x| x != k.as_str()) {
                return None;
            }
            key = Some(k.as_str());
            count = count.max(number(v));
        }
    }
    key.filter(|_| count >= 3.)
        .map(|k| (k, math::log1p(count).min(math::log(11.))))
}
struct Context<'a> {
    w: &'a [String],
    i: usize,
    pool: &'a Pool,
    ctx: &'a features::Group,
}
impl Context<'_> {
    fn rerank(
        &self,
        initial: &Ranked,
        target: &str,
        bonus: f64,
        force: bool,
        weights: &[f32],
    ) -> io::Result<Option<Ranked>> {
        let c = self.pool.candidates();
        let top = initial.selected.unwrap();
        let Some(&(candidate, score)) = initial.ordered.iter().find(|(j, _)| c[*j].key == target)
        else {
            return Ok(None);
        };
        if top == candidate {
            return Ok(None);
        }
        let delta = if force {
            initial.ordered.iter().find(|(j, _)| *j == top).unwrap().1[0] - score[0] + bonus
        } else {
            bonus
        };
        let mut copy = c.to_vec();
        for &(j, mut v) in &initial.ordered {
            if j == candidate {
                v[0] += delta;
                v[2] += delta;
            }
            copy[j].forced = Some(v);
        }
        ranking::rank_with_group(self.w, self.i, &copy, true, weights, self.ctx).map(Some)
    }
    // P181D keeps the functional A3 proposal even if the witness vetoes it.
    fn combined(&self, rt: &mut Runtime, m: &V) -> io::Result<Choice> {
        let Self { w, i, pool, ctx } = *self;
        let word = &w[i];
        let initial = pool.rank(w, i, &rt.weights, ctx)?;
        let Some(top) = initial.selected else {
            return Ok((None, Admission::new(false, "NO_SUPPORTED_PATH", None)));
        };
        let old = &pool.candidates()[top].key;
        let base = parent(rt, m, word, pool, &initial)?;
        let mut changed = None;
        if let Some((root, positive)) = family(m, old)? {
            let z = signals(m, w, i);
            if z.abs() >= math::log(9.) && positive != (z > 0.) {
                let pos = if positive { "DET" } else { "PRON" };
                let other = V::Array(vec![s(root), s(pos), V::Array(vec![]), s(pos)]).dump();
                changed = self.rerank(&initial, &other, z.abs().min(12.), true, &rt.weights)?;
            }
        }
        let selected = changed.as_ref().unwrap_or(&initial);
        let key = &pool.candidates()[selected.selected.unwrap()].key;
        let current = if changed.is_some() {
            parent(rt, m, word, pool, selected)?
        } else {
            base
        };
        let Some(p) = current.risk else {
            return Ok((selected.selected, current));
        };
        if !base.ok {
            if let Some((_, positive)) = family(m, key)? {
                let rule = m.get("functional");
                let x = [
                    1.,
                    selected.margin.unwrap_or(0.).min(10.) / 5.,
                    if positive { 1. } else { 0. },
                ];
                let risk = sigmoid(logit(p, 1e-12) + dot(&x, rule.get("fit")));
                let ok = risk >= number(rule.get("cut"));
                return Ok((
                    selected.selected,
                    Admission::new(
                        ok,
                        if ok { "P181C_ACCEPT" } else { "P181C_BPE" },
                        Some(risk),
                    ),
                ));
            }
            return Ok((selected.selected, current));
        }
        let votes = m.get("votes");
        let mut witness = None;
        if initial.ordered.len() > 1 && votes.has(word) {
            if let Some((target, bonus)) = support(votes, w, i) {
                witness = self.rerank(&initial, target, bonus, false, &rt.weights)?;
            }
        }
        let check = witness.as_ref().unwrap_or(&initial);
        let guard_key = &pool.candidates()[check.selected.unwrap()].key;
        let guard = if witness.is_some() {
            parent(rt, m, word, pool, check)?
        } else {
            base
        };
        let (ok, risk) = if let Some(p) = guard.risk.filter(|_| votes.has(word)) {
            let row = votes.get(word);
            let same = value(row, guard_key);
            let all = row.fields().values().map(number).sum::<f64>();
            let (ok, v) = adjust(
                m.get("witness"),
                p,
                &[math::log1p(same), math::log1p((all - same).max(0.))],
            );
            (ok, Some(v))
        } else {
            (guard.ok, guard.risk)
        };
        let ad = if ok && key == old && key == guard_key {
            Admission::new(true, "P181_PAIRED_ACCEPT", base.risk)
        } else {
            Admission::new(false, "P181_PATH_VETO", risk)
        };
        Ok((selected.selected, ad))
    }
}

fn word(t: &str) -> bool {
    let mut a = t.split(['\'', '’']);
    alpha(a.next().unwrap()) && a.next().is_none_or(alpha) && a.next().is_none()
}
fn form(t: &str) -> String {
    lower(&t.replace('’', "'"))
}
fn analyses(pool: &Pool) -> io::Result<Vec<Parsed>> {
    if !pool.prepared.search_complete {
        return Ok(vec![]);
    }
    pool.candidates()
        .iter()
        .map(|c| features::path(&c.key))
        .collect()
}
fn noun(p: &Parsed, tags: &[&str]) -> bool {
    p.1 == "NOUN"
        && p.3 == "NOUN"
        && p.2.len() == tags.len()
        && p.2.iter().zip(tags).all(|((k, v), t)| k == t && v == "-")
}
fn owner(
    rt: &mut Runtime,
    m: &V,
    w: &[String],
    i: usize,
    ctx: &features::Group,
) -> io::Result<bool> {
    if !word(&w[i]) {
        return Ok(false);
    }
    let pool = Pool::new(rt, &w[i])?;
    let options = analyses(&pool)?;
    if form(&w[i]) == "onların"
        && options.iter().any(|p| {
            p.0 == "o"
                && p.1 == "PRON"
                && p.3 == "PRON"
                && p.2
                    == [
                        ("NUMBER_PL".into(), "-".into()),
                        ("CASE_GEN".into(), "-".into()),
                    ]
        })
    {
        return Ok(true);
    }
    let gen = |p: &Parsed| noun(p, &["NUMBER_PL", "CASE_GEN"]);
    if !options.iter().any(gen) {
        return Ok(false);
    }
    let (j, gate) = Context {
        w,
        i,
        pool: &pool,
        ctx,
    }
    .combined(rt, m)?;
    Ok(gate.ok && gen(&features::path(&pool.candidates()[j.unwrap()].key)?))
}
fn phrase(
    rt: &mut Runtime,
    m: &V,
    w: &[String],
    i: usize,
    ctx: &features::Group,
) -> io::Result<bool> {
    if i < 2 {
        return Ok(false);
    }
    let bare = analyses(&Pool::new(rt, &w[i - 1])?)?;
    if bare.is_empty()
        || !bare
            .iter()
            .all(|p| p.1 == p.3 && matches!(p.1.as_str(), "NOUN" | "PROPN") && p.2.is_empty())
    {
        return Ok(false);
    }
    let mut j = i - 2;
    if !owner(rt, m, w, j, ctx)? {
        if j == 0 || !word(&w[j]) {
            return Ok(false);
        }
        let adj = analyses(&Pool::new(rt, &w[j])?)?;
        if !adj.iter().any(|p| p.1 == "ADJ")
            || !adj.iter().all(|p| {
                p.1 == p.3 && matches!(p.1.as_str(), "ADJ" | "NOUN" | "ADV") && p.2.is_empty()
            })
        {
            return Ok(false);
        }
        j -= 1;
        if !owner(rt, m, w, j, ctx)? {
            return Ok(false);
        }
    }
    let end = |t: &str| matches!(t, "." | "!" | "?");
    let tail = &w[i + 1..];
    Ok((!tail.is_empty()
        && matches!(form(&tail[0]).as_str(), "var" | "yok")
        && (tail.len() == 1 || end(&tail[1]) || unicode::first_upper(&tail[1])))
        || (j == 0 && (tail.is_empty() || tail.len() == 1 && end(&tail[0]))))
}
// A suffix counts only if all encodable physical paths for that key agree.
fn suffix(
    pool: &Pool,
    codec: &mut Codec,
    raw: &str,
    key: &str,
    tag: &str,
) -> io::Result<Option<u32>> {
    let mut id = None;
    for (j, _) in pool
        .candidates()
        .iter()
        .enumerate()
        .filter(|(_, c)| c.encodable && c.key == key)
    {
        let Some(part) = pool.path(j).get("parts").array().last() else {
            return Ok(None);
        };
        if part.get("kind").text() != "AFFIX"
            || !part.get("surface").truthy()
            || part.get("morpheme_id") != &s(tag)
        {
            return Ok(None);
        }
        let last = pool.physical(codec, raw, j)?.last().copied();
        if id.is_some() && id != last {
            return Ok(None);
        }
        id = last;
    }
    Ok(id)
}
pub(super) fn decide(
    rt: &mut Runtime,
    m: &V,
    w: &[String],
    i: usize,
    pool: &Pool,
    ctx: &features::Group,
) -> io::Result<Choice> {
    let old = Context { w, i, pool, ctx }.combined(rt, m)?;
    if old.1.reason != "P180_BPE" || i == 0 || !word(&w[i - 1]) {
        return Ok(old);
    }
    let key = &pool.candidates()[old.0.unwrap()].key;
    let path = features::path(key)?;
    let plural = noun(&path, &["NUMBER_PL", "POSS_3_SING"]);
    if !plural && !noun(&path, &["POSS_3_SING"]) {
        return Ok(old);
    }
    let counts = m.get("pairs").get(&form(&w[i - 1])).get(&path.0);
    if !counts.get("linked").truthy() || counts.get("other").truthy() {
        return Ok(old);
    }
    if let Some(t) = w.get(i + 1).filter(|t| word(t)) {
        let next = Pool::new(rt, t)?;
        if !next.prepared.search_complete
            || analyses(&next)?.iter().any(|p| {
                p.1 == "VERB"
                    && p.2
                        .iter()
                        .any(|(k, _)| k.starts_with("VN_") || k.starts_with("PART_"))
                    && p.2.iter().any(|(k, _)| k.starts_with("POSS_"))
            })
        {
            return Ok(old);
        }
    }
    let raw = &w[i];
    let Some(id) = suffix(pool, &mut rt.codec, raw, key, "POSS_3_SING")? else {
        return Ok(old);
    };
    let alt = |tag: &str| {
        let mut chain = vec![];
        if plural {
            chain.push(json::strings(["NUMBER_PL", "-"]));
        }
        chain.push(json::strings([tag, "-"]));
        V::Array(vec![s(&path.0), s("NOUN"), V::Array(chain), s("NOUN")]).dump()
    };
    if suffix(pool, &mut rt.codec, raw, &alt("CASE_ACC"), "CASE_ACC")?.is_none_or(|k| k == id) {
        return Ok(old);
    }
    if plural
        && phrase(rt, m, w, i, ctx)?
        && suffix(pool, &mut rt.codec, raw, &alt("POSS_3_PLUR"), "POSS_3_PLUR")?
            .is_some_and(|k| k != id)
    {
        return Ok((
            old.0,
            Admission::new(false, "P185_PLURAL_OWNER_CONFLICT", None),
        ));
    }
    Ok((
        old.0,
        Admission::new(true, "P184_P180_BPE/linked_pair", None),
    ))
}

pub(super) fn witness_checks() -> bool {
    let words = ["sol".to_owned(), "bu".to_owned(), "sağ".to_owned()];
    let mut v = obj!("bu":obj!("det":n(5)), "bu|L|sol":obj!("pron":n(3)));
    if support(&v, &words, 1).map(|x| x.0) != Some("pron") {
        return false;
    }
    v.set("bu|R|sağ", obj!("det":n(6)));
    support(&v, &words, 1).is_none()
}
