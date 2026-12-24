//! Kural girdileri. Sözlükler eklenme sırasını, kümeler üyelik eşitliğini korur.
//! Liste kopyasıyla paylaşılan karar kaydı ve aşama anlık görüntüsü farklıdır.
use super::*;
use std::{cell::RefCell, rc::Rc};
type Shared<T> = Rc<RefCell<Vec<T>>>;
#[derive(Clone, Debug)]
pub(super) enum D {
    Nil,
    Flag(bool),
    Num(i64),
    Text(Rc<str>),
    List(Shared<D>),
    Set(Shared<D>),
    Map(Shared<(D, D)>),
}
use D::*;
pub(super) fn ds(t: &str) -> D {
    Text(Rc::from(t))
}
pub(super) fn db(v: bool) -> D {
    Flag(v)
}
pub(super) fn di(n: i64) -> D {
    Num(n)
}
pub(super) fn seq(v: Vec<D>) -> D {
    List(Rc::new(RefCell::new(v)))
}
pub(super) fn unique(v: Vec<D>) -> D {
    let mut out = Vec::new();
    for d in v {
        if !out.contains(&d) {
            out.push(d)
        }
    }
    Set(Rc::new(RefCell::new(out)))
}
pub(super) fn dict(items: Vec<(D, D)>) -> D {
    let out = Map(Default::default());
    out.extend_by(items);
    out
}
fn bound(n: i64, len: usize) -> usize {
    (if n < 0 { n + len as i64 } else { n }).clamp(0, len as i64) as usize
}
impl PartialEq for D {
    fn eq(&self, b: &D) -> bool {
        match (self, b) {
            (Nil, Nil) => true,
            (Num(_) | Flag(_), Num(_) | Flag(_)) => self.num() == b.num(),
            (Text(x), Text(y)) => x == y,
            (List(x), List(y)) => Rc::ptr_eq(x, y) || *x.borrow() == *y.borrow(),
            (Set(x), Set(y)) => {
                Rc::ptr_eq(x, y)
                    || (x.borrow().len() == y.borrow().len()
                        && x.borrow().iter().all(|z| y.borrow().contains(z)))
            }
            (Map(x), Map(y)) => {
                Rc::ptr_eq(x, y)
                    || (x.borrow().len() == y.borrow().len()
                        && x.borrow()
                            .iter()
                            .all(|(k, v)| b.find(k).as_ref() == Some(v)))
            }
            _ => false,
        }
    }
}
impl D {
    pub(super) fn from_v(v: &V) -> D {
        match v {
            V::Null => Nil,
            V::Bool(x) => db(*x),
            V::Number(x) => di(x.parse().expect("integer field")),
            V::String(x) => ds(x),
            V::Array(a) => seq(a.iter().map(Self::from_v).collect()),
            V::Object(o) => dict(
                o.iter()
                    .filter(|(k, _)| !matches!(k.as_str(), "prob" | "risk"))
                    .map(|(k, v)| (ds(k), Self::from_v(v)))
                    .collect(),
            ),
        }
    }
    pub(super) fn json(&self) -> V {
        match self {
            Nil => V::Null,
            Flag(x) => V::Bool(*x),
            Num(x) => V::Number(x.to_string()),
            Text(t) => s(t.as_ref()),
            List(q) | Set(q) => V::Array(q.borrow().iter().map(D::json).collect()),
            Map(q) => V::Object(
                q.borrow()
                    .iter()
                    .map(|(k, v)| (k.txt().to_owned(), v.json()))
                    .collect(),
            ),
        }
    }
    pub(super) fn snapshot(&self) -> D {
        match self {
            Map(q) => {
                // P601 snapshot uses sorted JSON object keys, including string unit indexes.
                let mut items: Vec<_> = q
                    .borrow()
                    .iter()
                    .map(|(k, v)| (k.clone(), v.snapshot()))
                    .collect();
                items.sort_by(|a, b| a.0.txt().cmp(b.0.txt()));
                dict(items)
            }
            List(q) => seq(q.borrow().iter().map(D::snapshot).collect()),
            Set(_) => panic!("set in snapshot"),
            _ => self.clone(),
        }
    }
    pub(super) fn txt(&self) -> &str {
        match self {
            Text(s) => s,
            _ => panic!("text expected {self:?}"),
        }
    }
    pub(super) fn num(&self) -> i64 {
        match self {
            Num(n) => *n,
            Flag(v) => *v as i64,
            Text(s) => s.parse().unwrap(),
            _ => panic!("number expected {self:?}"),
        }
    }
    pub(super) fn yes(&self) -> bool {
        match self {
            Nil => false,
            Flag(x) => *x,
            Num(n) => *n != 0,
            Text(s) => !s.is_empty(),
            List(v) | Set(v) => !v.borrow().is_empty(),
            Map(m) => !m.borrow().is_empty(),
        }
    }
    fn len(&self) -> usize {
        match self {
            Text(s) => s.chars().count(),
            List(v) | Set(v) => v.borrow().len(),
            Map(m) => m.borrow().len(),
            _ => panic!("size {self:?}"),
        }
    }
    pub(super) fn iter(&self) -> Vec<D> {
        match self {
            Text(s) => s.chars().map(|c| ds(&c.to_string())).collect(),
            List(q) | Set(q) => q.borrow().clone(),
            Map(q) => q.borrow().iter().map(|(k, _)| k.clone()).collect(),
            _ => panic!("sequence {self:?}"),
        }
    }
    fn has(&self, x: &D) -> bool {
        match self {
            Text(s) => s.contains(x.txt()),
            List(q) | Set(q) => q.borrow().contains(x),
            Map(_) => self.find(x).is_some(),
            _ => panic!("membership {self:?}"),
        }
    }
    pub(super) fn cmp_to(&self, op: &str, b: &D) -> bool {
        match op {
            "Eq" => self == b,
            "NotEq" => self != b,
            "Is" | "IsNot" => {
                let same = match (self, b) {
                    (Map(a), Map(c)) => Rc::ptr_eq(a, c),
                    (Nil, Nil) => true,
                    _ => false,
                };
                same == (op == "Is")
            }
            "In" => b.has(self),
            "NotIn" => !b.has(self),
            "LtE" if matches!(self, Set(_)) => self.iter().iter().all(|x| b.has(x)),
            "Gt" => self.num() > b.num(),
            "Lt" => self.num() < b.num(),
            "GtE" => self.num() >= b.num(),
            "LtE" => self.num() <= b.num(),
            _ => panic!("unknown comparison {op}"),
        }
    }
    pub(super) fn find(&self, key: &D) -> Option<D> {
        if let Map(m) = self {
            m.borrow()
                .iter()
                .find(|(k, _)| k == key)
                .map(|(_, v)| v.clone())
        } else {
            panic!("lookup {key:?} on {self:?}")
        }
    }
    pub(super) fn field(&self, k: &str) -> D {
        self.at(ds(k))
    }
    pub(super) fn at(&self, k: D) -> D {
        if matches!(self, Map(_)) {
            return self
                .find(&k)
                .unwrap_or_else(|| panic!("missing field {k:?}"));
        }
        let i = k.num();
        let j = if i >= 0 {
            i as usize
        } else {
            self.len().checked_sub((-i) as usize).unwrap()
        };
        match self {
            List(q) => q.borrow()[j].clone(),
            Text(t) => ds(&t.chars().nth(j).unwrap().to_string()),
            _ => panic!("index {k:?} on {self:?}"),
        }
    }
    pub(super) fn cut(&self, a: D, b: D) -> D {
        let l = self.len();
        let lo = if a == Nil { 0 } else { bound(a.num(), l) };
        let hi = if b == Nil { l } else { bound(b.num(), l) }.max(lo);
        match self {
            List(q) => seq(q.borrow()[lo..hi].to_vec()),
            Text(t) => ds(&t.chars().skip(lo).take(hi - lo).collect::<String>()),
            _ => panic!("slice"),
        }
    }
    pub(super) fn put(&self, key: D, value: D) {
        match self {
            Map(m) => {
                let mut v = m.borrow_mut();
                if let Some(pair) = v.iter_mut().find(|p| p.0 == key) {
                    pair.1 = value
                } else {
                    v.push((key, value))
                }
            }
            List(m) => {
                let mut v = m.borrow_mut();
                let i = bound(key.num(), v.len());
                v[i] = value
            }
            _ => panic!("assignment to {self:?}"),
        }
    }
    pub(super) fn extend_by(&self, pairs: Vec<(D, D)>) {
        for (k, v) in pairs {
            if k != Nil {
                self.put(k, v)
            } else if let Map(m) = v {
                for (a, b) in m.borrow().iter() {
                    self.put(a.clone(), b.clone())
                }
            } else if matches!(self, Set(_)) {
                for x in v.iter() {
                    self.method("add", vec![x]);
                }
            } else {
                panic!("dictionary required at merge {v:?}")
            }
        }
    }
    pub(super) fn plus(&self, b: D) -> D {
        match self {
            Text(t) => ds(&format!("{t}{}", b.txt())),
            List(_) => {
                let mut a = self.iter();
                a.extend(b.iter());
                seq(a)
            }
            _ => di(self.num() + b.num()),
        }
    }
    pub(super) fn minus(&self, b: D) -> D {
        match self {
            Set(_) => unique(self.iter().into_iter().filter(|x| !b.has(x)).collect()),
            _ => di(self.num() - b.num()),
        }
    }
    pub(super) fn times(&self, b: D) -> D {
        seq((0..b.num()).flat_map(|_| self.iter()).collect())
    }
    pub(super) fn rank(&self) {
        let List(q) = self else { panic!("rank") };
        q.borrow_mut().sort_by(|a, b| {
            b.field("grade")
                .num()
                .cmp(&a.field("grade").num())
                .then_with(|| a.field("key").txt().cmp(b.field("key").txt()))
        })
    }
    pub(super) fn ordered(&self, mode: &str) -> D {
        let mut a = self.iter();
        match mode {
            "normal" => a.sort_by(|a, b| a.txt().cmp(b.txt())),
            "score" => a.sort_by_key(|z| -z.field("score").num()),
            "num" => a.sort_by_key(D::num),
            _ => panic!("sort"),
        };
        seq(a)
    }
    pub(super) fn method(&self, k: &str, args: Vec<D>) -> D {
        match k {
            "get" => self
                .find(&args[0])
                .unwrap_or_else(|| args.get(1).cloned().unwrap_or(Nil)),
            "setdefault" => self.find(&args[0]).unwrap_or_else(|| {
                self.put(args[0].clone(), args[1].clone());
                args[1].clone()
            }),
            "items" | "values" => {
                let Map(m) = self else { panic!("items") };
                seq(m
                    .borrow()
                    .iter()
                    .map(|(a, b)| {
                        if k == "items" {
                            seq(vec![a.clone(), b.clone()])
                        } else {
                            b.clone()
                        }
                    })
                    .collect())
            }
            "keys" => unique(self.iter()),
            "copy" => seq(self.iter()),
            "append" | "add" => {
                let (List(m) | Set(m)) = self else {
                    panic!("append")
                };
                if k == "append" || !self.has(&args[0]) {
                    m.borrow_mut().push(args[0].clone())
                }
                Nil
            }
            "pop" => match self {
                Set(q) => q.borrow_mut().pop().unwrap(),
                Map(m) => {
                    let mut a = m.borrow_mut();
                    let i = a.iter().position(|p| p.0 == args[0]).unwrap();
                    a.remove(i).1
                }
                _ => panic!("pop"),
            },
            "index" => di(self.iter().iter().position(|q| q == &args[0]).unwrap() as i64),
            "has" => db(args.iter().any(|x| self.field("tags").has(x))),
            "starts" => db(self
                .field("tags")
                .iter()
                .iter()
                .any(|tag| args.iter().any(|p| tag.txt().starts_with(p.txt())))),
            "possible" => db(self.field("keys").iter().iter().any(|key| {
                let (_, pos, chain, _) = features::path(key.txt()).unwrap();
                pos == args[0].txt()
                    && args[1..]
                        .iter()
                        .all(|t| chain.iter().any(|(u, _)| u == t.txt()))
            })),
            _ => string_method(self.txt(), k, args),
        }
    }
}
pub(super) fn builtin(k: &str, a: Vec<D>) -> D {
    match k {
        "list" | "tuple" | "iter" => seq(a[0].iter()),
        "set" => unique(a.first().map(D::iter).unwrap_or_default()),
        "len" => di(a[0].len() as i64),
        "bool" => db(a[0].yes()),
        "int" => di(a[0].num()),
        "str" => ds(&a[0].num().to_string()),
        "range" => {
            let step = a.get(2).map(D::num).unwrap_or(1);
            assert_ne!(step, 0);
            let mut i = a[0].num();
            let end = a[1].num();
            let mut v = Vec::new();
            while (step > 0 && i < end) || (step < 0 && i > end) {
                v.push(di(i));
                i += step
            }
            seq(v)
        }
        "enumerate" => seq(a[0]
            .iter()
            .into_iter()
            .enumerate()
            .map(|(i, v)| seq(vec![di(i as i64 + a.get(1).map(D::num).unwrap_or(0)), v]))
            .collect()),
        "zip" | "strict_zip" => {
            let items: Vec<_> = a.iter().map(D::iter).collect();
            let n = items.iter().map(Vec::len).min().unwrap();
            if k == "strict_zip" {
                assert!(items.iter().all(|xs| xs.len() == n))
            }
            seq((0..n)
                .map(|i| seq(items.iter().map(|xs| xs[i].clone()).collect()))
                .collect())
        }
        "next" => a[0].iter().first().cloned().unwrap_or_else(|| a[1].clone()),
        "max" | "max_default" => a[0]
            .iter()
            .into_iter()
            .max_by_key(D::num)
            .unwrap_or_else(|| a[1].clone()),
        "min" => di(a[0].num().min(a[1].num())),
        "sum" => di(a[0].iter().iter().map(D::num).sum()),
        _ => panic!("unknown builtin {k}"),
    }
}

fn string_method(t: &str, k: &str, args: Vec<D>) -> D {
    let blank = |c| matches!(c, ' ' | '\t' | '\u{a0}');
    let flags = crate::raw_props::flags;
    let nonempty = |test: fn(char) -> bool| db(!t.is_empty() && t.chars().all(test));
    match k {
        "lower" => ds(&t.to_lowercase()),
        "startswith" | "endswith" => {
            let works = |x: &D| {
                if k == "startswith" {
                    t.starts_with(x.txt())
                } else {
                    t.ends_with(x.txt())
                }
            };
            db(if let Text(_) = &args[0] {
                works(&args[0])
            } else {
                args[0].iter().iter().any(works)
            })
        }
        "isdigit" => nonempty(|c| crate::raw_props::flags(c) & 8 != 0),
        "isdecimal" => nonempty(|c| crate::raw_props::flags(c) & 4 != 0),
        "isalpha" => nonempty(|c| crate::text_props::flags(c) & 1 != 0),
        "isupper" => db(unicode::all_upper(t)),
        "islower" => {
            db(t.chars().any(|c| flags(c) & 16 != 0) && !t.chars().any(|c| flags(c) & 32 != 0))
        }
        "istitle" => {
            let mut cased = false;
            let mut previous = false;
            for c in t.chars() {
                let f = flags(c);
                let upper = f & 32 != 0 || matches!(c, 'ǅ' | 'ǈ' | 'ǋ' | 'ǲ') || c.is_uppercase();
                let lower = f & 16 != 0 || c.is_lowercase();
                if (upper && previous) || (lower && !previous) {
                    return db(false);
                }
                previous = upper || lower;
                cased |= previous
            }
            db(cased)
        }
        "replace" => ds(&t.replace(args[0].txt(), args[1].txt())),
        "rsplit" => {
            let mut v: Vec<_> = t
                .rsplitn(args[1].num() as usize + 1, args[0].txt())
                .map(ds)
                .collect();
            v.reverse();
            seq(v)
        }
        "lstrip" => ds(t.trim_start_matches(|c: char| args[0].txt().contains(c))),
        "strip" => ds(t.trim_matches(|c| crate::text_props::flags(c) & 4 != 0)),
        "split" if t == "BOUNDARY" => seq(args[0]
            .txt()
            .split(['.', '!', '?', '…', ':', '\r', '\n'])
            .map(ds)
            .collect()),
        "findall" if t == "WORDS" => seq(args[0]
            .txt()
            .split(|c| crate::text_props::flags(c) & 2 == 0 || flags(c) & 4 != 0)
            .filter(|x| !x.is_empty())
            .map(ds)
            .collect()),
        "search" if t == "OPEN" => {
            let prefix = args[0].txt().trim_end_matches(blank);
            for quote in ["\x60\x60", "''", "\"", "“", "‘", "«"] {
                if prefix.ends_with(quote) {
                    return seq(vec![Nil, ds(quote)]);
                }
            }
            Nil
        }
        "search" if t == "ABL_END" => {
            let raw = args[0].txt();
            let cut = raw.trim_end_matches(blank);
            db(cut.len() < raw.len()
                && cut.rsplit_once(['\'', '’']).is_some_and(|(_, tail)| {
                    matches!(tail.to_lowercase().as_str(), "dan" | "den" | "tan" | "ten")
                }))
        }
        _ => panic!("string operation {k} on {t}"),
    }
}
