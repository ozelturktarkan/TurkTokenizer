//! User-run controls, independent of panel data.
use super::*;
fn check(ok: bool, label: &str) -> io::Result<()> {
    if ok {
        Ok(())
    } else {
        Err(json::err(label))
    }
}
fn word(j: usize, t: &str, k: &str) -> io::Result<Word> {
    Ok(Word {
        id: j,
        j,
        raw: t.into(),
        form: lower(t),
        morph: true,
        complete: true,
        ready: true,
        original: true,
        paths: vec![PathInfo::parse(k)?],
        selected: Some(0),
        counts: vec![],
    })
}
pub(super) fn check_all() -> io::Result<()> {
    let mut w = word(
        0,
        "Geldiği",
        r#"["gel","VERB",[["PART_DIK","NOUN"],["POSS_3_SING","-"]],"NOUN"]"#,
    )?;
    w.paths.push(PathInfo::parse(
        r#"["gel","VERB",[["PART_DIK","ADJ"],["POSS_3_SING","-"]],"ADJ"]"#,
    )?);
    let noun = word(1, "gün", r#"["gün","NOUN",[],"NOUN"]"#)?;
    let ctx = Window {
        l: vec![],
        r: vec![&noun],
    };
    let none = Window {
        l: vec![],
        r: vec![],
    };
    let p = w.p().unwrap();
    check(
        shadow::decide(&w, p, &ctx)
            .alt
            .is_some_and(|(_, k)| k == 'A'),
        "P546 ad başı",
    )?;
    check(shadow::decide(&w, p, &none).alt.is_none(), "P546 eksik baş")?;
    let mut no = w;
    no.ready = false;
    let empty: Arms = Default::default();
    let (a, b) = early::first(&no, &none, &empty);
    check(
        a.ok && b.ok && a.why == "korunan sınır veya eksik yol",
        "P564 sınır",
    )?;
    let p1 = word(0, "sık", r#"["sık","ADJ",[],"ADJ"]"#)?;
    let p2 = word(1, "sık", r#"["sık","ADJ",[],"ADJ"]"#)?;
    let mut head = word(
        2,
        "gelir",
        r#"["gel","VERB",[["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"]"#,
    )?;
    let before = [step(true, ""); 3];
    let after = [
        step(false, late::PAIR),
        step(false, late::PAIR),
        step(true, ""),
    ];
    let pair = |h: &Word| {
        [
            late::finish(
                &p1,
                &Window {
                    l: vec![],
                    r: vec![&p2, h],
                },
                &before,
                &after,
            )
            .ok,
            late::finish(
                &p2,
                &Window {
                    l: vec![&p1],
                    r: vec![h],
                },
                &before,
                &after,
            )
            .ok,
        ]
    };
    check(pair(&head) == [false, false], "P568 tek baş")?;
    head.paths
        .push(PathInfo::parse(r#"["gelir","NOUN",[],"NOUN"]"#)?);
    check(pair(&head) == [true, true], "P568 ortak geri alma")?;
    let name = word(
        2,
        "Ankara'da",
        r#"["ankara","PROPN",[["CASE_LOC","-"]],"PROPN"]"#,
    )?;
    let mut rejected = after;
    rejected[1] = step(false, "birleşik eylem ve sıfat-fiil");
    check(
        late::finish(
            &noun,
            &Window {
                l: vec![&p1],
                r: vec![&name],
            },
            &before,
            &rejected,
        )
        .ok,
        "P568 özel ad",
    )?;
    late::checks()?;
    early::checks()
}
