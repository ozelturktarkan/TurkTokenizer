# P117 pre-run design review
One experiment authorized by user's latest continue reply. P116 suffix_plan is shared baseline; no attempt to rerun P116 until first-use significance appears.

Muhalif's accepted constraints:
- Only frozen mask-dependent class contents may be reused within one search. Dynamic surface::classes and PROPN guard unchanged.
- Lists are derived from original by_class order, with every mid and multiplicity; no ROW.class reconstruction or dedup.
- Logical skipped uses rejected mid count, added only for actual class visits past guard.
- suffix_oracle retains old loop; optimized path requires separate independent list oracle plus full budget/output/audit parity.
- Lazy build/reuse/new-search reset, empty/unknown/allfalse/alltrue and duplicate row/mid cases tested.
- List construction/access/drop and temporary heap included in runtime. Diagnostic counters/capacities are not total allocator/CPU attribution.
- Prior experiment/data receipts and closed TEST boundary preserved. Stop after report; no automatic P118.

Source and scripts to be separately reviewed before launch and final results after completion.

Final Muhalif prelaunch review PASS: four source edits reversed independently; 42 unchanged Rust sources byte-equal; script AST, primary cfg and historical candidate references correct. Unknown slot and 48-case suffix_oracle preserved-loop check reviewed. build_ns includes diagnostic bookkeeping and is descriptive only. No blocking issue.
