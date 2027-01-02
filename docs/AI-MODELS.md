# Speech and local inference

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


| Component | Input and output | Where to look |
|---|---|---|
| Piper | English or French text becomes speech. A voice needs its model and matching configuration. | [V3 synthesis](../versions/v3/voice.py) |
| English V6 speech | Loads one voice at a time and creates dialogue for the cast. | [Season worker](../motion-studio-v6/Season-01/engine/speech.py) |
| Supertonic 3 | Arabic text, voice style and ONNX models produce a 24 kHz voice track. | [Arabic worker](../motion-studio-v6/Season-01-AR/engine/arabic.py) |
| Ollama and Qwen3 | The campaign reviewer compares technical copy with source evidence and produces a structured verdict. | [Review worker](../kubernetes-motion-2027/review_v3.py) |

The workshop runs without any model. The English narration exercise uses Windows speech. Authored V3–V5 scripts do not demonstrate LLM inference.

## Check Ollama separately

1. Install [Ollama](https://ollama.com/download) if you want to explore local inference. Check disk and memory before downloading the model. Start the local service.
2. Run the following in a terminal. The pull downloads weights. The response is a manual smoke test.

~~~sh
ollama --version
ollama pull qwen3:8b
ollama list
ollama run qwen3:8b "Explain the difference between Running and Ready in one sentence."
~~~

3. Compare the answer with the readiness fixture. A useful answer distinguishes process state from eligibility for traffic. A manual answer cannot substitute for a review proof.
4. For integration, the worker expects mag-kubernetes-ollama on an internal Docker network at port 11434, plus /work/motion and /work/state. Its chat request uses JSON output, temperature zero and an 8192-token context. A host CLI response alone cannot confirm container connectivity. The separate [story adapter](../motion-studio-v6/storyroom.py) uses a different endpoint.

## Restore production speech

Read the selected worker before acquiring weights. Verify licenses, checksums, model configurations and sample rates. The English season resolves Norman and John under /existing and additional voices under /extra. The Arabic worker reads onnx/tts.json, onnx/unicode_indexer.json, model files and styles under its model root. Keep weights read-only and outputs separate. Follow [the original pilot setup](../motion-studio-v6/README.md) only with its host dependencies available.

Synthesize a short line, inspect duration with FFprobe, then align it with the intended shot. Repeat for each language. Stop if a model pin differs. The workshop does not reconstruct missing weights, production images or original audio.
