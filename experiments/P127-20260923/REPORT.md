# P127 — Ön eğitimli 0.6B modelde morfolojik öğretmen

Dört LoRA kolu, üç başlangıç. Orijinal Qwen BPE her kolda korunur; P119 yalnız eğitim hedeflerini üretir. Donmuş uyarlanmamış taban ayrıca ölçülür.

P127 yalnız değerlendirme kurtarmasıdır: 12 eğitim P126’dan SHA eşitliğiyle kullanıldı. Dört eski TQuAD paragrafında mevcut Qwen NFC normalizasyonu için decoder kontrolü düzeltildi; token kimlikleri ve ham bayt paydaları aynıdır. Ana Wiki değerlendirmesi değişmedi. P126 başarısız kaydı korunur.
Mekanizma kabul eşiği: False. Genel tokenizer üstünlüğü veya büyük model eşdeğerliği gösterilmedi.

## Kaynak ve eğitim

{"train_documents": 3894, "train_content_tokens": 1999618, "train_eos_tokens": 3894, "train_target_tokens": 2003512, "train_bytes": 6053069, "wiki_documents": 128, "wiki_tokens": 63938, "wiki_bytes": 194715, "tquad_documents": 267, "tquad_tokens": 53237, "document_prefix_cap_codepoints": 4096, "base_pretraining_overlap_unknown": true, "eot_prefix_id": 151643, "tokenizer_metadata_eos_id": 151645, "tokenizer_adds_no_special_tokens": true}

## Ana değerlendirme

{
  "plain": {
    "per_seed": [
      {
        "seed": 17,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 169784.8557545754,
        "eos_nll": 329.0359660834074,
        "content_correct": 31105,
        "content_bits_per_byte": 1.257980994865182,
        "content_top1_accuracy": 0.48648690919328097
      },
      {
        "seed": 29,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 169804.1114026649,
        "eos_nll": 332.97955840826035,
        "content_correct": 31116,
        "content_bits_per_byte": 1.258123665065258,
        "content_top1_accuracy": 0.4866589508586443
      },
      {
        "seed": 43,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 169894.79912778133,
        "eos_nll": 332.67886236310005,
        "content_correct": 31155,
        "content_bits_per_byte": 1.2587955944558802,
        "content_top1_accuracy": 0.4872689167631143
      }
    ],
    "mean_content_nll": 169827.9220950072,
    "mean_content_bits_per_byte": 1.25830008479544,
    "mean_content_top1_accuracy": 0.48680492560501315,
    "mean_eos_nll": 331.5647956182559,
    "fixed_unadapted_reference": false
  },
  "morph": {
    "per_seed": [
      {
        "seed": 17,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170092.32258115476,
        "eos_nll": 333.50697227567434,
        "content_correct": 31040,
        "content_bits_per_byte": 1.2602590980721455,
        "content_top1_accuracy": 0.48547029935249775
      },
      {
        "seed": 29,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170154.9797557884,
        "eos_nll": 337.17893774062395,
        "content_correct": 31089,
        "content_bits_per_byte": 1.2607233416852215,
        "content_top1_accuracy": 0.48623666677093436
      },
      {
        "seed": 43,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170172.26211228385,
        "eos_nll": 337.4408354908228,
        "content_correct": 31130,
        "content_bits_per_byte": 1.26085139124489,
        "content_top1_accuracy": 0.4868779129781976
      }
    ],
    "mean_content_nll": 170139.854816409,
    "mean_content_bits_per_byte": 1.2606112770007523,
    "mean_content_top1_accuracy": 0.48619495970054327,
    "mean_eos_nll": 336.0422485023737,
    "fixed_unadapted_reference": false
  },
  "surface": {
    "per_seed": [
      {
        "seed": 17,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170060.58482479976,
        "eos_nll": 333.25672306120396,
        "content_correct": 31103,
        "content_bits_per_byte": 1.2600239446237607,
        "content_top1_accuracy": 0.48645562889048766
      },
      {
        "seed": 29,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170205.44024441333,
        "eos_nll": 335.86921589821577,
        "content_correct": 31104,
        "content_bits_per_byte": 1.2610972168191352,
        "content_top1_accuracy": 0.4864712690418843
      },
      {
        "seed": 43,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170212.90227039414,
        "eos_nll": 335.71533995866776,
        "content_correct": 31124,
        "content_bits_per_byte": 1.2611525049473098,
        "content_top1_accuracy": 0.4867840720698176
      }
    ],
    "mean_content_nll": 170159.64244653576,
    "mean_content_bits_per_byte": 1.2607578887967352,
    "mean_content_top1_accuracy": 0.4865703233340632,
    "mean_eos_nll": 334.9470929726958,
    "fixed_unadapted_reference": false
  },
  "shuffle": {
    "per_seed": [
      {
        "seed": 17,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170072.31211522064,
        "eos_nll": 328.6745324730873,
        "content_correct": 31070,
        "content_bits_per_byte": 1.260110835226607,
        "content_top1_accuracy": 0.4859395038943977
      },
      {
        "seed": 29,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170123.37840886597,
        "eos_nll": 335.1858044490218,
        "content_correct": 31104,
        "content_bits_per_byte": 1.2604891989304754,
        "content_top1_accuracy": 0.4864712690418843
      },
      {
        "seed": 43,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 170158.43127870013,
        "eos_nll": 334.76096577197313,
        "content_correct": 31109,
        "content_bits_per_byte": 1.2607489149332416,
        "content_top1_accuracy": 0.48654946979886765
      }
    ],
    "mean_content_nll": 170118.0406009289,
    "mean_content_bits_per_byte": 1.2604496496967748,
    "mean_content_top1_accuracy": 0.4863200809117165,
    "mean_eos_nll": 332.8737675646941,
    "fixed_unadapted_reference": false
  },
  "base": {
    "per_seed": [
      {
        "seed": 0,
        "documents": 128,
        "content_bytes": 194715,
        "content_tokens": 63938,
        "content_nll": 179422.15039956343,
        "eos_nll": 433.4968920946121,
        "content_correct": 29760,
        "content_bits_per_byte": 1.3293862650904342,
        "content_top1_accuracy": 0.46545090556476587
      }
    ],
    "mean_content_nll": 179422.15039956343,
    "mean_content_bits_per_byte": 1.3293862650904342,
    "mean_content_top1_accuracy": 0.46545090556476587,
    "mean_eos_nll": 433.4968920946121,
    "fixed_unadapted_reference": true
  }
}

## Eşlenmiş karşılaştırmalar

{
  "morph_vs_plain": {
    "relative_bpb_reduction": -0.0018367575693901054,
    "bootstrap_ci": [
      -0.0024502654244233945,
      -0.0013329872951525963
    ],
    "individual_seed_reductions": [
      {
        "seed": 17,
        "control_seed": 17,
        "relative_bpb_reduction": -0.0018109202096552313
      },
      {
        "seed": 29,
        "control_seed": 29,
        "relative_bpb_reduction": -0.002066312471619036
      },
      {
        "seed": 43,
        "control_seed": 43,
        "relative_bpb_reduction": -0.0016331458404081794
      }
    ],
    "all_three_seed_directions_positive": false,
    "minimum_relative_gain": 0.01,
    "ci_lower_exceeds_threshold": false,
    "meaningful_gate_passed": false,
    "primary": true
  },
  "morph_vs_surface": {
    "relative_bpb_reduction": 0.00011628862074607755,
    "bootstrap_ci": [
      -6.274390436733318e-05,
      0.00030625926101951874
    ],
    "individual_seed_reductions": [
      {
        "seed": 17,
        "control_seed": 17,
        "relative_bpb_reduction": -0.0001866261743583511
      },
      {
        "seed": 29,
        "control_seed": 29,
        "relative_bpb_reduction": 0.00029646813023407605
      },
      {
        "seed": 43,
        "control_seed": 43,
        "relative_bpb_reduction": 0.00023876073768919532
      }
    ],
    "all_three_seed_directions_positive": false,
    "minimum_relative_gain": 0.01,
    "ci_lower_exceeds_threshold": false,
    "meaningful_gate_passed": false,
    "primary": true
  },
  "morph_vs_shuffle": {
    "relative_bpb_reduction": -0.00012822987734299656,
    "bootstrap_ci": [
      -0.0003825825092846932,
      0.00011318680545832066
    ],
    "individual_seed_reductions": [
      {
        "seed": 17,
        "control_seed": 17,
        "relative_bpb_reduction": -0.00011765857525685446
      },
      {
        "seed": 29,
        "control_seed": 29,
        "relative_bpb_reduction": -0.00018575546299391077
      },
      {
        "seed": 43,
        "control_seed": 43,
        "relative_bpb_reduction": -8.128209386855259e-05
      }
    ],
    "all_three_seed_directions_positive": false,
    "minimum_relative_gain": 0.01,
    "ci_lower_exceeds_threshold": false,
    "meaningful_gate_passed": false,
    "primary": true
  },
  "morph_vs_base": {
    "relative_bpb_reduction": 0.05173439044445323,
    "bootstrap_ci": [
      0.04313421614106422,
      0.06368258592831677
    ],
    "individual_seed_reductions": [
      {
        "seed": 17,
        "control_seed": 0,
        "relative_bpb_reduction": 0.05199930887926404
      },
      {
        "seed": 29,
        "control_seed": 0,
        "relative_bpb_reduction": 0.05165009238345175
      },
      {
        "seed": 43,
        "control_seed": 0,
        "relative_bpb_reduction": 0.05155377007064389
      }
    ],
    "all_three_seed_directions_positive": true,
    "minimum_relative_gain": 0.0,
    "ci_lower_exceeds_threshold": true,
    "meaningful_gate_passed": true,
    "primary": true
  }
}

## Ajan taslağı iyelik tanısı

{
  "base": {
    "mean_accuracy": 0.7,
    "per_seed_accuracy": {
      "0": 0.7
    },
    "mean_margin": 1.4277745669086774
  },
  "plain": {
    "mean_accuracy": 0.6972222222222223,
    "per_seed_accuracy": {
      "17": 0.6833333333333333,
      "29": 0.7083333333333334,
      "43": 0.7
    },
    "mean_margin": 1.5671048257913855
  },
  "morph": {
    "mean_accuracy": 0.6972222222222223,
    "per_seed_accuracy": {
      "17": 0.6916666666666667,
      "29": 0.7083333333333334,
      "43": 0.6916666666666667
    },
    "mean_margin": 1.5745873579134544
  },
  "surface": {
    "mean_accuracy": 0.7000000000000001,
    "per_seed_accuracy": {
      "17": 0.6916666666666667,
      "29": 0.7083333333333334,
      "43": 0.7
    },
    "mean_margin": 1.5448009041241473
  },
  "shuffle": {
    "mean_accuracy": 0.7083333333333334,
    "per_seed_accuracy": {
      "17": 0.7166666666666667,
      "29": 0.7083333333333334,
      "43": 0.7
    },
    "mean_margin": 1.5717210681074196
  }
}

Bu 120 çift /30 kök tanısı insan gold değildir. Doğal metin değerlendirmesinin yerini alamaz. Ham kayıtlar ve TRAIN örtüşmesi data/probe-audit.json içinde.

## Maliyet

{
  "plain": {
    "mean_training_seconds": 666.1810288667135,
    "max_cuda_allocated_bytes": 2471619072,
    "target_tokens_per_run": 2003512,
    "steps": 374
  },
  "morph": {
    "mean_training_seconds": 665.9512550000023,
    "max_cuda_allocated_bytes": 2471619072,
    "target_tokens_per_run": 2003512,
    "steps": 374
  },
  "surface": {
    "mean_training_seconds": 667.6018400333511,
    "max_cuda_allocated_bytes": 2471619072,
    "target_tokens_per_run": 2003512,
    "steps": 374
  },
  "shuffle": {
    "mean_training_seconds": 667.9962741000345,
    "max_cuda_allocated_bytes": 2471619072,
    "target_tokens_per_run": 2003512,
    "steps": 374
  }
}

## Sınırlar

- Teacher predictions are not human morphology gold
- Same acceptance mask and output count do not equal auxiliary task difficulty/density
- Only POS and suffix functions; no root identity in the teacher labels
- Wikipedia main evaluation is one domain and may overlap base pretraining
- TQuAD is reused regression, not independent confirmation
- Agent-authored possessive probes are exploratory with root-cluster dependence
- No native tokenizer change, fewer-token claim, general BPE superiority or 12B/27B equivalence
- P121 prior raw-source access deviation remains recorded; forbidden mixed source is not accessed in P123
- BF16 numerical arithmetic differs from P122 FP32; within P123 all arms use same precision
