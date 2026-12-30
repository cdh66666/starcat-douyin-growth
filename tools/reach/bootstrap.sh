#!/bin/bash
# Run from the repository root. Model files stay in ignored build/.
set -euo pipefail
mkdir -p build/reach/cn
python3 -m pip install sherpa-onnx==2.0.4
cd build/reach
id=kokoro-int8-multi-lang-v1_1
curl -fL --retry 2 "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$id.tar.bz2" -o "$id.tar.bz2"
echo "6ea79a9e7384721688b715d0fd4075a057559ca98e82b17760ead993918c777c  $id.tar.bz2" | sha256sum -c -
tar -xjf "$id.tar.bz2"
