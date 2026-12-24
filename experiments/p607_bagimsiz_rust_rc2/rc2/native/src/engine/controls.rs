//! Data-free checks for the user-run executable.
use super::*;
use std::collections::BTreeMap;
fn check(ok: bool, name: &str) -> io::Result<()> {
    if !ok {
        return Err(json::err(name));
    }
    Ok(())
}
fn offsets(
    words: &[&str],
    i: usize,
    keys: &[&str],
    expected: &[u32],
    name: &str,
) -> io::Result<()> {
    let map: BTreeMap<_, _> = keys.iter().enumerate().map(|(j, &s)| (s, j)).collect();
    let words = words.iter().map(|w| w.to_string()).collect::<Vec<_>>();
    let got = columns(&words, i, &map)?;
    check(
        got.len() == expected.len()
            && expected
                .iter()
                .enumerate()
                .all(|(j, v)| got.get(&j).is_some_and(|x| x == &[1048576 + v])),
        name,
    )
}
pub(super) fn controls() -> io::Result<()> {
    let ma = [
        r#"["oku","VERB",[["VN_MA","NOUN"],["NUMBER_PL","-"],["POSS_3_SING","-"]],"NOUN"]"#,
        r#"["oku","VERB",[["VN_MA","NOUN"],["POSS_3_PLUR","-"]],"NOUN"]"#,
    ];
    offsets(
        &["Ali", "ve", "Ayşe'nin", "ayrı", "ayrı", "okumaları"],
        5,
        &ma,
        &[0, 10],
        "VN_MA",
    )?;
    offsets(&["Onların", "okumaları"], 1, &ma, &[1, 11], "VN_MA owner")?;
    let poss = [
        r#"["ev","NOUN",[["POSS_3_SING","-"]],"NOUN"]"#,
        r#"["ev","NOUN",[["CASE_ACC","-"]],"NOUN"]"#,
    ];
    offsets(&["Bu", "evi"], 1, &poss, &[17, 23], "POSS_ACC")?;
    offsets(&["Onun", ",", "evi", "."], 2, &poss, &[19, 25], "boundary")?;
    offsets(&["evi"], 0, &poss[..1], &[], "single path")?;
    let dik = [
        r#"["gel","VERB",[["PART_DIK","NOUN"],["POSS_3_SING","-"]],"NOUN"]"#,
        r#"["gel","VERB",[["PART_DIK","ADJ"],["POSS_3_SING","-"]],"ADJ"]"#,
    ];
    offsets(&["geldiği", "takdirde"], 0, &dik, &[27, 32], "PART_DIK")?;
    let fut = [
        r#"["yaz","VERB",[["VOICE_PASS","-"],["TAM_FUT","-"],["AGR_3_SING","-"]],"VERB"]"#,
        r#"["yaz","VERB",[["VOICE_PASS","-"],["PART_FUT","ADJ"]],"ADJ"]"#,
        r#"["yaz","VERB",[["VOICE_PASS","-"],["PART_FUT","NOUN"]],"NOUN"]"#,
    ];
    offsets(
        &["yazılacak", "metin"],
        0,
        &fut,
        &[41, 46, 51],
        "PASSIVE_FUT",
    )?;
    offsets(&["yazılacak", "."], 0, &fut[1..], &[], "no finite rival")?;
    let layer = Layer(vec![
        ("bias".into(), 3., 1., 2.),
        ("missing".into(), 1., 2., 2.),
    ]);
    check(
        layer.score(&vec![("bias".into(), 3.)]) == 2.,
        "A2 centering",
    )?;
    check(p185::witness_checks(), "P181 support")?;
    check(
        crate::integrity::fingerprint(b"abc")
            == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        "physical order digest",
    )
}
