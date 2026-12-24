# P118 prelaunch design
Explicit user request: locate cost and remove it without quality loss. Diagnosis then evidence-backed optimization in separate folder; automatic loop remains disabled.
Primary arms are identical P117 features; sampling only candidate. Old full profiler separate. Clock samples do not get added to full tree. All stages share hash selection; exact None/Err/aborted accounting, source search wrapper excludes replay.
Freeze six process seeds before measurement; no post-hoc retuning if overhead exceeds gate. Tiny stages remain potentially clock-biased even on passing aggregate gate.
Preserve error behavior, outputs, budgets and full raw counters. Next optimization must pass entire contract and paired uninstrumented benchmark.

Muhalif source review: seed xor ordinal would only permute small ordinal blocks for nearby seeds. Before any execution changed selection to mix(mix(seed) xor ordinal), with per-reset mixed key. Added independent Python mixing, deterministic adjacent-seed separation checks, all None terminals, macro inner-? error test and !Send guards tied to TLS. All decisions precede timing; no data-dependent retune.
