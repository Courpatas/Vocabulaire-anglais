# Moteur de reconnaissance vocale embarqué

- `ort/` : onnxruntime-web 1.31.1 (Microsoft, licence MIT), fichiers `ort.wasm.min.js`, `ort-wasm-simd-threaded.mjs`, `ort-wasm-simd-threaded.wasm` tirés du paquet npm.
- `../models/whisper/` : Whisper tiny.en (OpenAI, licence MIT), export ONNX de sherpa-onnx (k2-fsa, release `asr-models`, `sherpa-onnx-whisper-tiny.en`).
  Encodeur : version int8 d'origine. Décodeur : version fp32 d'origine, avec la table des mots stockée en int8 (DequantizeLinear) et les MatMul quantifiés dynamiquement (onnxruntime.quantization), d'où 30 Mo au lieu de 90.
