//! P601. P571 kabulü sabittir. Adaylar, yollar ve bağlamlar yalnız bu cümleden gelir.
use super::*;
use std::{cell::RefCell, collections::BTreeMap};
#[path = "values.rs"]
mod values;
use values::*;
#[path = "context_rules.rs"]
mod rules;

struct Frame {
    plan: D,
    pool: D,
    reps: D,
    decode: D,
    words: D,
    changes: D,
    paths: RefCell<BTreeMap<String, D>>,
    stages: RefCell<Vec<D>>,
}
fn empty() -> D {
    dict(vec![])
}
fn form(t: &str) -> String {
    t.replace('I', "ı")
        .replace('İ', "i")
        .to_lowercase()
        .replace('’', "'")
}
impl Frame {
    fn lower(&self, t: D) -> D {
        ds(&form(t.txt()))
    }
    fn path(&self, key: D) -> D {
        if let Some(p) = self.paths.borrow().get(key.txt()) {
            return p.clone();
        }
        let (root, pos, chain, end) = features::path(key.txt()).expect("P21 path");
        let tags = seq(chain.iter().map(|(a, _)| ds(a)).collect());
        let items = seq(chain.iter().map(|(a, b)| seq(vec![ds(a), ds(b)])).collect());
        let p = dict(vec![
            (ds("root"), ds(&root)),
            (ds("pos"), ds(&pos)),
            (ds("chain"), items),
            (ds("tags"), tags),
            (ds("end"), ds(&end)),
        ]);
        self.paths
            .borrow_mut()
            .insert(key.txt().to_owned(), p.clone());
        p
    }
    fn parse(&self, k: D) -> D {
        let p = self.path(k);
        seq(["root", "pos", "tags", "end"]
            .iter()
            .map(|x| p.field(x))
            .collect())
    }
    fn word(&self, a: Vec<D>, last: bool) -> D {
        let raw = a.first().cloned().unwrap_or_else(|| ds(""));
        let form = self.lower(raw.clone());
        let key = a
            .get(1)
            .cloned()
            .unwrap_or_else(|| if last { ds("") } else { D::Nil });
        let keys = a.get(2).cloned().unwrap_or_else(|| seq(vec![]));
        let (p, pos, end, tags) = if key.yes() {
            let p = self.path(key.clone());
            (p.clone(), p.field("pos"), p.field("end"), p.field("tags"))
        } else {
            (D::Nil, ds(""), ds(""), seq(vec![]))
        };
        let list = tags.iter();
        let has = |t: &str| list.iter().any(|x| x.txt() == t);
        let prefix = |t: &str| list.iter().any(|x| x.txt().starts_with(t));
        let abl = has("CASE_ABL")
            || (form.txt().contains('\'')
                && ["dan", "den", "tan", "ten"]
                    .iter()
                    .any(|x| form.txt().ends_with(x)));
        let part = pos.txt() == "VERB" && prefix("PART_");
        let finite = pos.txt() == "VERB" && end.txt() == "VERB" && prefix("TAM_") && prefix("AGR_");
        let finite3 = end.txt() == "VERB"
            && has("AGR_3_SING")
            && prefix("TAM_")
            && !["CONV_", "PART_", "VN_"].iter().any(|s| prefix(s));
        let nominal = matches!(end.txt(), "NOUN" | "PROPN");
        dict(vec![
            (ds("raw"), raw),
            (ds("key"), key),
            (ds("keys"), keys),
            (ds("form"), form),
            (ds("p"), p),
            (ds("pos"), pos),
            (ds("end"), end),
            (ds("tags"), tags),
            (ds("part"), db(part)),
            (ds("finite"), db(finite)),
            (ds("finite3"), db(finite3)),
            (ds("nominal"), db(nominal)),
            (ds("abl"), db(abl)),
        ])
    }
    fn single(&self, span: D, key: D) -> D {
        assert!(
            span.field("complete").yes()
                && span.field("boundary").yes()
                && key != span.field("chosen")
        );
        let choices = self.pool.at(span.field("start"));
        let v = choices
            .iter()
            .into_iter()
            .find(|v| v.field("key") == key)
            .unwrap()
            .field("paths")
            .iter();
        if v.len() == 1 {
            v[0].clone()
        } else {
            seq(vec![])
        }
    }
    fn record(&self, before: &D, stage: D, after: D) -> D {
        let a = before.iter();
        let b = after.iter();
        assert_eq!(a.len(), b.len());
        let mut edited = Vec::new();
        for (j, (s, t)) in a.iter().zip(b.iter()).enumerate() {
            if s.cmp_to("Is", t) {
                continue;
            }
            for k in [
                "start",
                "end",
                "route",
                "keys",
                "complete",
                "boundary",
                "physical_order",
            ] {
                assert_eq!(s.field(k), t.field(k))
            }
            let key = t.field("chosen");
            let ids = t.field("ids");
            if key == s.field("chosen") && ids == s.field("ids") {
                continue;
            }
            assert!(
                t.field("route") == ds("MORPH")
                    && ids == t.field("chosen_ids")
                    && t.field("keys").iter().contains(&key)
            );
            let choices = self.pool.at(t.field("start"));
            assert!(choices
                .iter()
                .iter()
                .any(|c| c.field("key") == key && c.field("paths").iter().contains(&ids)));
            let id = ds(&j.to_string());
            self.changes
                .method("setdefault", vec![id, seq(vec![])])
                .method("append", vec![stage.clone()]);
            edited.push(seq(vec![di(j as i64), key, ids]));
        }
        self.stages.borrow_mut().push(seq(vec![stage, seq(edited)]));
        after
    }
    fn new(rt: &mut Runtime, plan: &raw::Plan, base: &V) -> io::Result<Self> {
        let mut units = Vec::new();
        let choices = empty();
        let reps = empty();
        let decode = empty();
        let words = empty();
        let spans = base.get("spans").array();
        if spans.len() != plan.units.len() {
            return Err(json::err("P601 units"));
        }
        for (i, u) in plan.units.iter().enumerate() {
            let start = u.span.start as usize;
            let end = u.span.end as usize;
            let kind = raw::KINDS[u.span.kind as usize];
            let group = if u.group == u32::MAX {
                D::Nil
            } else {
                di(u.group as i64)
            };
            units.push(dict(vec![
                (ds("group"), group),
                (ds("kind"), ds(kind)),
                (ds("start"), di(start as i64)),
                (ds("end"), di(end as i64)),
            ]));
            let span = &spans[i];
            if span.get("route").text() != "MORPH" {
                continue;
            }
            let raw: String = plan.chars[start..end].iter().collect();
            let bank = base.get("paths").get(&i.to_string());
            let pool = Pool::new(rt, &raw)?;
            if !pool.prepared.search_complete
                || pool.order != *span.get("physical_order")
                || pool.keys != *span.get("keys")
            {
                return Err(json::err("P578 physical order"));
            }
            let mut stats = BTreeMap::new();
            let candidates = pool.candidates();
            for (j, c) in candidates.iter().enumerate() {
                let row = stats.entry(&c.key).or_insert((0i64, 0i64, None::<usize>));
                row.0 += 1;
                if !c.encodable {
                    row.1 += 1;
                    continue;
                }
                if row
                    .2
                    .map_or(true, |k| c.preference > candidates[k].preference)
                {
                    row.2 = Some(j)
                }
            }
            let mut options = Vec::new();
            let preferred = empty();
            for (key, (count, missing, selected)) in stats {
                let paths = bank.get(key);
                for path in paths.array() {
                    let ids = read_ids(path)?;
                    if ids.is_empty() || rt.decode_bytes(&ids)? != raw.as_bytes() {
                        return Err(json::err("P578 decode"));
                    }
                    decode.put(D::from_v(path), ds(&raw));
                }
                if let Some(j) = selected {
                    let ids = ids_value(&pool.physical(&mut rt.codec, &raw, j)?);
                    if !paths.array().contains(&ids) {
                        return Err(json::err("P597 preferred path"));
                    }
                    preferred.put(ds(key), D::from_v(&ids))
                }
                options.push(dict(vec![
                    (ds("key"), ds(key)),
                    (ds("paths"), D::from_v(paths)),
                    (ds("native"), di(count)),
                    (ds("unencodable"), di(missing)),
                ]));
            }
            let key = di(start as i64);
            choices.put(key.clone(), seq(options));
            reps.put(key, preferred);
            let freq = rt.frequencies.word(&raw)?;
            words.put(
                ds(&raw),
                dict(freq.iter().map(|(k, v)| (ds(k), di(*v as i64))).collect()),
            );
        }
        let text: String = plan.chars.iter().collect();
        Ok(Self {
            plan: dict(vec![(ds("text"), ds(&text)), (ds("units"), seq(units))]),
            pool: choices,
            reps,
            decode,
            words,
            changes: empty(),
            paths: Default::default(),
            stages: Default::default(),
        })
    }
}
fn read_ids(v: &V) -> io::Result<Vec<u32>> {
    v.array()
        .iter()
        .map(|id| {
            let x = id.usize()?;
            if x >= 345127 {
                return Err(json::err("ID range"));
            }
            Ok(x as u32)
        })
        .collect()
}
fn name_veto(rt: &mut Runtime, raw: &str, key: &str) -> io::Result<bool> {
    let pool = Pool::new(rt, raw)?;
    let mut selected = None::<&Candidate>;
    for c in pool
        .candidates()
        .iter()
        .filter(|c| c.encodable && c.key == key)
    {
        if selected.map_or(true, |old| c.preference > old.preference) {
            selected = Some(c)
        }
    }
    let winner = selected.ok_or_else(|| json::err("P601 representative"))?;
    if winner.flags & 4 == 0 {
        return Ok(false);
    }
    let mut quotes = raw.match_indices(['\'', '’']);
    let Some((i, _)) = quotes.next() else {
        return Ok(false);
    };
    if quotes.next().is_some() {
        return Ok(false);
    }
    let root = features::path(key)?.0;
    for c in pool.candidates() {
        if !c.encodable || c.flags & 2 != 0 || c.flags & 8 == 0 || c.first_surface != raw[..i] {
            continue;
        }
        let p = features::path(&c.key)?;
        if p.1 == "PROPN" && p.0 != root {
            return Ok(true);
        }
    }
    Ok(false)
}
pub(super) fn apply(rt: &mut Runtime, plan: &raw::Plan, base: &V) -> io::Result<V> {
    let env = Frame::new(rt, plan, base)?;
    let rows = D::from_v(base.get("spans"));
    let selected = rules::z601_select(
        &env,
        vec![
            env.plan.clone(),
            rows,
            D::from_v(base.get("p567")),
            D::Nil,
            env.words.clone(),
        ],
    );
    let result = selected.at(di(0)).iter();
    let mut spans = base.get("spans").array().to_vec();
    let mut veto = V::Object(Default::default());
    let mut applied = veto.clone();
    let steps = selected.at(di(1)).json();
    let mut tokens = Vec::new();
    if result.len() != spans.len() || env.stages.borrow().len() != 21 {
        return Err(json::err("P601 stage count"));
    }
    for (i, sp) in spans.iter_mut().enumerate() {
        let chosen = result[i].field("chosen");
        let ids = result[i].field("ids");
        let key = chosen.json();
        let new_ids = ids.json();
        let j = i.to_string();
        if key != *sp.get("chosen") || new_ids != *sp.get("ids") {
            if !steps.has(&j)
                || sp.get("route").text() != "MORPH"
                || !sp.get("complete").boolean()
                || !sp.get("boundary").boolean()
                || key == *sp.get("chosen")
                || !sp.get("keys").array().contains(&key)
                || env.reps.at(result[i].field("start")).at(chosen) != ids
            {
                return Err(json::err("P601 admission"));
            }
            let raw: String = plan.chars[sp.get("start").usize()?..sp.get("end").usize()?]
                .iter()
                .collect();
            if name_veto(rt, &raw, key.text())? {
                veto.set(
                    &j,
                    obj!("key":key,"reason":s("P21_KNOWN_NAME_ROOT_AMBIGUITY")),
                );
            } else {
                applied.set(&j,obj!("steps":steps.get(&j).clone(),"previous_route":s("MORPH"),"previous_key":sp.get("chosen").clone(),
      "selected_key":key.clone(),"same_ids":V::Bool(new_ids==*sp.get("ids"))));
                sp.set("chosen", key);
                sp.set("chosen_ids", new_ids.clone());
                sp.set("ids", new_ids);
                sp.set("reason", s("P601_RULE_ACCEPT"));
                sp.set("prob", V::Null);
                sp.set("risk", V::Null);
            }
        }
        tokens.extend(read_ids(sp.get("ids"))?)
    }
    let raw: String = plan.chars.iter().collect();
    if rt.decode_bytes(&tokens)? != raw.as_bytes() {
        return Err(json::err("P601 decode"));
    }
    let history = seq(env.stages.into_inner()).json();
    Ok(
        obj!("spans":V::Array(spans),"tokens":n(tokens.len()),"steps":steps,"applied":applied,"veto":veto,"history":history),
    )
}

/// Yalnız başlatıcıdaki --check adımı çalıştırır. Örneklerde panel adresi kullanılmaz.
pub(super) fn controls() -> io::Result<()> {
    let plan = dict(vec![(ds("text"), ds("")), (ds("units"), seq(vec![]))]);
    let env = Frame {
        plan: plan.clone(),
        pool: empty(),
        reps: empty(),
        decode: empty(),
        words: empty(),
        changes: empty(),
        paths: Default::default(),
        stages: Default::default(),
    };
    let out = rules::z601_select(&env, vec![plan, seq(vec![]), empty(), D::Nil, empty()]);
    if out.at(di(0)).yes() || out.at(di(1)).yes() || env.stages.borrow().len() != 21 {
        return Err(json::err("P606 stage order"));
    }
    let w = |k: &str| env.word(vec![ds("bildiği"), ds(k)], false);
    let noun = w(r#"["bil","VERB",[["PART_DIK","NOUN"],["POSS_3_SING","-"]],"NOUN"]"#);
    let adj = w(r#"["bil","VERB",[["PART_DIK","ADJ"],["POSS_3_SING","-"]],"ADJ"]"#);
    if rules::k591_family(&env, vec![noun.clone(), adj]) != ds("PART_DIK")
        || rules::k591_family(&env, vec![noun.clone(), noun]).yes()
    {
        return Err(json::err("P591 chain"));
    }
    let det = ds(r#"["şu","DET",[],"DET"]"#);
    let pron = ds(r#"["şu","PRON",[],"PRON"]"#);
    let subject = env.word(vec![ds("Şu"), det.clone()], true);
    let verb = env.word(
        vec![
            ds("geçti"),
            ds(r#"["geç","VERB",[["TAM_PAST","-"],["AGR_3_SING","-"]],"VERB"]"#),
        ],
        true,
    );
    let paths = dict(vec![
        (det, seq(vec![seq(vec![di(1)])])),
        (pron.clone(), seq(vec![seq(vec![di(2)]), seq(vec![di(3)])])),
    ]);
    let check = |lock| {
        rules::k597_decide(
            &env,
            vec![
                subject.clone(),
                paths.clone(),
                seq(vec![]),
                seq(vec![verb.clone()]),
                ds(lock),
            ],
        )
    };
    let pass = check("");
    if pass.field("alt") != pron
        || pass.field("arms").iter() != vec![ds("dar"), ds("genis")]
        || check("sabit").field("arms").yes()
    {
        return Err(json::err("P597 lock"));
    }
    paths.put(pron, seq(vec![seq(vec![di(2)])]));
    if check("").field("arms").yes() {
        return Err(json::err("P597 single path"));
    }
    let token = ds("İI’Ğ");
    if env.lower(token.clone()) != ds("iı'ğ") || token.cut(di(1), di(-1)) != ds("I’") {
        return Err(json::err("Turkish case"));
    }
    Ok(())
}
