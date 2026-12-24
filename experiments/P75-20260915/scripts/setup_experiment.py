from pathlib import Path
b=Path("V:/TurkTokenizer/Deneyler/P75-20260915")
s=(b/"scripts/experiment.py").read_text(encoding="utf8")
old=(b.parent/"P74-20260915/scripts/experiment.py").read_text(encoding="utf8")
tail=old[old.index("def pilot():"):].replace("a23_codec_v1.exe","a23_plan_v1.exe")
(b/"scripts/experiment.py").write_text(s+"\n"+tail,encoding="utf8")
