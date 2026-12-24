# P121 — Geçersiz hazırlık

sources() treated the mixed source file trmor2018.train as the project's isolated TRAIN partition. It read raw text from documents reserved by the P8 internal split. The source filename .train does not imply project TRAIN-only.

Stopped the P121 worker tree before teacher completion, model training, or quality evaluation. Preserve raw failed preparation. Do not rely on closed_internal_test_opened=false in its overlap-audit.json.

Raw text was normalized for an overlap index; no sealed annotations were used to train a model. P120/P121 produced no trained model or scientific quality result. Do not claim the internal held-out raw text remained unopened in these preparations.
