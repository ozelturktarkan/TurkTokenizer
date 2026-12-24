//! Ortak P21 adayları, üç bağımsız A3 ve kendi A2 kararları.
use super::*;
use crate::{
    math,
    ranking::{Parsed, Ranked},
    unicode,
};
use std::collections::BTreeSet;
#[path = "columns.rs"]
mod columns;
pub(crate) use columns::columns;
#[path = "controls.rs"]
mod controls;
#[path = "p185.rs"]
mod p185;
#[path="policy.rs"] mod policy;
#[path="context.rs"] mod context;
pub fn check() -> io::Result<()> {
    controls::controls()?;
    policy::controls()?;
    context::controls()
}

fn alpha(t: &str) -> bool {
    !t.is_empty() && t.chars().all(|ch| crate::text_props::flags(ch) & 1 != 0)
}
fn number(t: &V) -> f64 {
    match t {
        V::Number(v) => v.parse().expect("model number"),
        _ => panic!("model number missing"),
    }
}
fn value(t: &V, key: &str) -> f64 {
    if t.has(key) {
        number(t.get(key))
    } else {
        0.0
    }
}
fn sigmoid(z: f64) -> f64 {
    1.0 / (1.0 + math::exp(-z))
}
fn load(dir: &Path, name: &str) -> io::Result<V> {
    json::parse(&std::fs::read_to_string(dir.join(name))?)
}
#[derive(Clone, Copy)]
struct Admission {
    ok: bool,
    reason: &'static str,
    risk: Option<f64>,
    prob: Option<f64>,
}
impl Admission {
    fn new(ok: bool, reason: &'static str, risk: Option<f64>) -> Self {
        Self {
            ok,
            reason,
            risk,
            prob: None,
        }
    }
}
struct Pool {
    native: V,
    prepared: Arc<Prepared>,
    keys: V,
    order: V,
}
impl Pool {
    fn new(rt: &mut Runtime, word: &str) -> io::Result<Self> {
        let native = rt.candidates(word)?;
        let paths = native.get("paths").array();
        let prepared =
            rt.prepared_candidates(word, paths, native.get("search_complete").boolean())?;
        let keys = json::strings(
            prepared
                .candidates
                .iter()
                .map(|c| c.key.as_str())
                .collect::<BTreeSet<_>>(),
        );
        let wire = V::Array(
            paths
                .iter()
                .map(|p| V::Array(vec![p.get("key").clone(), p.get("parts").clone()]))
                .collect(),
        );
        let order = s(crate::integrity::fingerprint(wire.dump().as_bytes()));
        Ok(Self {
            native,
            prepared,
            keys,
            order,
        })
    }
    fn path(&self, j: usize) -> &V {
        &self.native.get("paths").array()[j]
    }
    fn candidates(&self) -> &[Candidate] {
        &self.prepared.candidates
    }
    fn rank(
        &self,
        w: &[String],
        i: usize,
        weights: &[f32],
        ctx: &features::Group,
    ) -> io::Result<Ranked> {
        ranking::rank_with_group(w, i, self.candidates(), true, weights, ctx)
    }
    // Eligibility, baseline and contextual evidence use the arm's own frequencies.
    fn evidence(
        &self,
        word: &str,
        r: &Ranked,
        frequency: &mut Frequencies,
    ) -> io::Result<gate::Admission> {
        let c = self.candidates();
        let d = r.selected.map(|j| gate::Decision {
            key: c[j].key.clone(),
            count: r.ordered.len(),
            margin: r.margin,
            probability: r.probability,
            flags: c[j].flags,
            safety: if r.conflicts.is_empty() { 1 } else { 2 },
            evidence: Some(r.evidence.clone()),
        });
        gate::decide(
            word,
            d.as_ref(),
            self.prepared.search_complete,
            r.selected.is_some_and(|j| c[j].encodable),
            frequency,
        )
    }
    fn physical(&self, codec: &mut Codec, raw: &str, j: usize) -> io::Result<Vec<u32>> {
        codec
            .encode_path(&parts(self.path(j)), raw.as_bytes())?
            .map_err(|_| json::err("P604 physical path"))
    }
}
struct Layer(Vec<(String, f64, f64, f64)>);
impl Layer {
    fn read(m: &V, n: usize) -> io::Result<Self> {
        let [k, w, mu, sigma] = ["keys", "weights", "means", "scales"].map(|x| m.get(x).array());
        if [k, w, mu, sigma].iter().any(|x| x.len() != n) || sigma.iter().any(|x| number(x) <= 0.) {
            return Err(json::err("A2 layer"));
        }
        Ok(Self(
            (0..n)
                .map(|i| {
                    (
                        k[i].text().into(),
                        number(&w[i]),
                        number(&mu[i]),
                        number(&sigma[i]),
                    )
                })
                .collect(),
        ))
    }
    fn score(&self, fs: &ranking::FeatureMap) -> f64 {
        let mut z = 0.;
        for (k, w, m, s) in &self.0 {
            let x = fs.iter().find(|row| row.0 == *k).map_or(0., |row| row.1);
            z += w * (x - m) / s;
        }
        z
    }
}
struct Trained {
    weights: Vec<f32>,
    ev: Layer,
    anchor: Layer,
    a: f64,
    b: f64,
    threshold: f64,
}
impl Trained {
    fn open(dir: &Path, arm: &str, dim: usize, models: &V) -> io::Result<Self> {
        let file = std::fs::read(dir.join(format!("{arm}.bin")))?;
        let weights: Vec<f32> = file
            .chunks_exact(4)
            .map(|x| f32::from_le_bytes(x.try_into().unwrap()))
            .collect();
        let gate = load(dir, &format!("{arm}.json"))?;
        let meta = models.get(arm);
        if file.len() != dim * 4
            || weights.iter().any(|v| !v.is_finite())
            || gate.get("arm").text() != arm
            || gate.get("model_id") != meta.get("a2")
            || gate.get("scorer_id") != meta.get("a3")
            || gate.get("a1_contract_id") != meta.get("a1")
            || crate::integrity::fingerprint(&file) != meta.get("body").text()
        {
            return Err(json::err("P561/P562 model pairing"));
        }
        let m = gate.get("model");
        let cal = gate.get("calibration");
        Ok(Self {
            weights,
            ev: Layer::read(m, 26)?,
            anchor: Layer::read(m.get("anchor"), 48)?,
            a: number(cal.get("a")),
            b: number(cal.get("b")),
            threshold: number(gate.get("threshold").get("value")),
        })
    }
    fn decide(&self, e: gate::Admission) -> Admission {
        if e.risk.is_none() {
            return Admission::new(false, e.reason, None);
        }
        let z = self.ev.score(&e.evidence) + self.anchor.score(&e.baseline);
        let p = sigmoid(self.a * z + self.b);
        let ok = p >= self.threshold;
        Admission {
            ok,
            reason: if ok {
                "P562_ACCEPT"
            } else {
                "P562_BELOW_THRESHOLD"
            },
            prob: Some(p),
            risk: Some(p),
        }
    }
}
pub struct Engine {
    rt: Runtime,
    legacy: V,
    trained: [Trained; 2],
    freq: Frequencies,
}
impl Engine {
    pub fn open(data: &Path, dir: &Path) -> io::Result<Self> {
        let models = load(dir, "models.json")?;
        let rt = Runtime::open(data, 4194304)?;
        let trained = [
            Trained::open(dir, "A", 1048576, &models)?,
            Trained::open(dir, "B", 1048628, &models)?,
        ];
        let freq = Frequencies {
            words: Table::open(&dir.join("words.bin"))?,
            paths: Table::open(&dir.join("paths.bin"))?,
        };
        Ok(Self {
            rt,
            legacy: load(dir, "p185.json")?,
            trained,
            freq,
        })
    }

    pub fn analyze(&mut self, text: &str) -> io::Result<V> {
        let plan = raw::prepare(text)?;
        let units: Vec<_> = plan
            .units
            .iter()
            .map(|u| boundary::Unit {
                start: u.span.start as usize,
                end: u.span.end as usize,
                kind: u.span.kind,
            })
            .collect();
        let bounds = boundary::boundaries(text, &units)?;
        let words: Vec<Vec<String>> = plan
            .groups
            .iter()
            .map(|g| {
                g.iter()
                    .map(|sp| {
                        plan.chars[sp.start as usize..sp.end as usize]
                            .iter()
                            .collect()
                    })
                    .collect()
            })
            .collect();
        let mut contexts: Vec<_> = words.iter().map(|w| features::group(w)).collect();
        let mut banks = std::collections::BTreeMap::new();
        let mut out: [Vec<V>; 3] = Default::default();
        let mut ids: [Vec<u32>; 3] = Default::default();
        for (j, u) in plan.units.iter().enumerate() {
            let start = u.span.start as usize;
            let end = u.span.end as usize;
            let kind = raw::KINDS[u.span.kind as usize];
            let raw: String = plan.chars[start..end].iter().collect();
            let fallback = codec::encode(raw.as_bytes());
            if fallback.iter().any(|&id| !(8..2312).contains(&id)) {
                return Err(json::err("BPE bounds"));
            }
            let mut span = obj!("start":n(start),"end":n(end),"kind":s(kind),"keys":V::Array(vec![]),"boundary":V::Null,"complete":V::Null,"physical_order":V::Null);
            let morph = matches!(u.span.kind, 1 | 2);
            let pool = if morph {
                Some(Pool::new(&mut self.rt, &raw)?)
            } else {
                None
            };
            let mut decisions = [(None, Admission::new(false, kind, None)); 3];
            if let Some(pool) = &pool {
                banks.insert(j, policy::physical(&mut self.rt.codec,pool,&raw)?);
                let b = bounds
                    .iter()
                    .find(|v| v.unit == j)
                    .ok_or_else(|| json::err("word boundary"))?;
                span.set("keys", pool.keys.clone());
                span.set("physical_order", pool.order.clone());
                span.set("complete", V::Bool(pool.prepared.search_complete));
                span.set("boundary", V::Bool(b.reason == 0));
                let g = u.group as usize;
                let i = u.index as usize;
                let w = &words[g];
                let ctx = &mut contexts[g];
                if w[i] != raw {
                    return Err(json::err("raw group order"));
                }
                decisions[0] = p185::decide(&mut self.rt, &self.legacy, w, i, pool, ctx)?;
                for (index, arm) in self.trained.iter().enumerate() {
                    let r = pool.rank(w, i, &arm.weights, ctx)?;
                    let a = arm.decide(pool.evidence(&raw, &r, &mut self.freq)?);
                    decisions[index + 1] = (r.selected, a);
                }
                if b.reason != 0 {
                    let why = [
                        "",
                        "P20_UNRESOLVED_ORTHOGRAPHIC_GROUP",
                        "P20_UNRESOLVED_ABBREVIATION",
                    ][b.reason as usize];
                    for (_, ad) in &mut decisions {
                        *ad = Admission::new(false, why, None);
                    }
                }
            }
            for (a, (selected, ad)) in decisions.into_iter().enumerate() {
                let mut row = span.clone();
                let mut chosen = V::Null;
                let mut physical = None;
                if let (Some(p), Some(k)) = (&pool, selected) {
                    let c = &p.candidates()[k];
                    chosen = s(&c.key);
                    if c.encodable {
                        physical = Some(p.physical(&mut self.rt.codec, &raw, k)?);
                    }
                }
                let encoded = if ad.ok {
                    physical
                        .as_ref()
                        .ok_or_else(|| json::err("missing accepted path"))?
                } else {
                    &fallback
                };
                ids[a].extend_from_slice(encoded);
                row.set("ids", ids_value(encoded));
                row.set("route", s(if ad.ok { "MORPH" } else { "BPE" }));
                row.set("chosen", chosen);
                row.set("chosen_ids", physical.as_deref().map_or(V::Null, ids_value));
                row.set("reason", s(ad.reason));
                row.set("risk", ad.risk.map_or(V::Null, f));
                row.set("prob", ad.prob.map_or(V::Null, f));
                out[a].push(row);
            }
        }
        let mut result = V::Object(Default::default());
        result.set("P571", policy::apply(&mut self.rt, &plan, &out, banks)?);
        let final_result=context::apply(&mut self.rt,&plan,result.get("P571"))?;
        result.set("P601",final_result);
        for ((name, spans), tokens) in ["P185", "A", "B"].into_iter().zip(out).zip(ids) {
            if self.rt.decode_bytes(&tokens)? != text.as_bytes() {
                return Err(json::err("P604 roundtrip"));
            }
            result.set(name, obj!("tokens":n(tokens.len()),"spans":V::Array(spans)));
        }
        Ok(result)
    }
}

impl Engine {
    pub fn decode_ids(&mut self, ids: &[u32]) -> io::Result<String> {
        self.rt.decode(ids)
    }
}
