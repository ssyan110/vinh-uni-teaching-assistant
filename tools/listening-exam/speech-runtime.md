# Restore the offline Mandarin speech runtime

Run the following commands from the project root on Apple Silicon macOS. Use Python 3.12.12 and the 97 package versions in the lock file. The synthesizer reads model assets from `tools/listening-exam/.runtime/model`.

```sh
cd tools/listening-exam
uv venv --python 3.12.12 .venv
uv pip install --python .venv/bin/python -r speech-requirements.txt
```

Copy the four files listed in `speech-runtime.json` from a verified local model backup, preserving the relative paths under `.runtime/model/`. For an initial network installation, the equivalent pinned download is:

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
from huggingface_hub import snapshot_download

manifest = json.loads(Path('speech-runtime.json').read_text())
snapshot_download(manifest['repository'], revision=manifest['revision'],
                  allow_patterns=list(manifest['files']), local_dir='.runtime/model')
PY
```

Run the verifier before recording. It checks each installed dependency and all model and voice hashes. Synthesis runs offline.

```sh
.venv/bin/python verify_speech_runtime.py
.venv/bin/python -c "from project_speech import create_speaker; speak=create_speaker(); print([len(speak('你好。', role)) for role in ('A','B')])"
```

The final command prints positive sample counts for both voices. It writes no recording. Use the normal preview launcher for exam production. Keep the exam manuscripts, recordings, virtual environment and model weights local. The model license is in `MODEL-LICENSE.txt`.
