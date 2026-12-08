#!/usr/bin/env bash
# Set up the audio tools in ./.venv and download the Kokoro-82M v1.0 ONNX weights into ./models (about 350 MB).
# Needs python3 (3.10-3.12) and ffmpeg. Run from the repository root.
set -euo pipefail
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r tools/requirements.txt
SP=$(python -c "import site;print(site.getsitepackages()[0])")
if [ -d "$SP/unidic" ]; then   # misaki's Japanese G2P looks for unidic; point it at the small unidic-lite dictionary
  rm -rf "$SP/unidic/dicdir"
  ln -s "$(python -c "import unidic_lite,os;print(os.path.join(os.path.dirname(unidic_lite.__file__),'dicdir'))")" "$SP/unidic/dicdir"
fi
mkdir -p models
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro-v1.0.onnx ] || curl -L -o models/kokoro-v1.0.onnx $base/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ] || curl -L -o models/voices-v1.0.bin $base/voices-v1.0.bin
python -c "from kokoro_onnx import Kokoro;k=Kokoro('models/kokoro-v1.0.onnx','models/voices-v1.0.bin');print('voices:',[v for v in k.get_voices() if v.startswith('j')])"
