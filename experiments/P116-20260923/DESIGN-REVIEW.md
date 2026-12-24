# P116 pre-run review

User authorized one experiment after P115. Muhalif separately read P115 and P116 sources, supporting a bounded immutable per-rule predicate plan with unchanged mask semantics.

Accepted constraints:
- Group key includes suffix and exact VERB/a/e progressive flag; ALWAYS includes empty, TAM_IMP, COP_PRESENT.
- Every ROW retained including disabled or unusual class rows. No sorted/renumbered rules.
- Independent unchanged possible() function is oracle; full row mask equality, not only selected final outputs.
- Synthetic build_rows/evaluate test covers different flags and None/empty surfaces; actual engine mask oracle covers corpus Rust-normalized targets.
- Lazy plan creation remains inside first query. No text/result cache. Extra per-query group vector and plan memory accounted.
- Timing excludes oracle and profiler in both primary arms; separate profile pair is descriptive only.
- Full native process memory, transient peak counters and executable delta reported; capacity estimates do not claim total allocation footprint.
- Reused DEV corpus and representation mismatch to flat BPE remain explicit.
- No automatic next experiment.

Review scope before launch: source semantics and test design. Final raw results and scripts will receive a separate review.

Final prelaunch Muhalif review: source reversal and remaining 42 Rust files byte-equal; all script AST parse PASS; primary cfg excludes profiler/oracle; plan initialization stays in first timer; six AB/BA/bootstrap and equality gates reviewed. Process peaks do not isolate temporary plan-building allocations and may be dominated by earlier initialization. No blocking issue found.
