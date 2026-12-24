from common import *
import platform
import numpy as np,tokenizers
write(BASE/"results/environment.json",dict(python=sys.version,python_executable=sys.executable,numpy=np.__version__,tokenizers=tokenizers.__version__,
 platform=platform.platform(),processor=platform.processor(),logical_cpus=os.cpu_count(),
 blas_threads=1,model_device="CPU",gpu_used=False,rustc=subprocess.check_output(["C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe","--version"],text=True).strip(),
 experiment_runtime_note="Existing NumPy is used only for the small neural experiment. Native P83 codec uses P82 Rust rlib and no Python runtime.",
 protocol_sha256=sha(BASE/"protocol.json"),pre_training_freeze_sha256=sha(BASE/"pre-training-freeze.json")))
