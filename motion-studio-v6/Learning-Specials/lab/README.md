# Ten cards before midnight

A five-minute exercise for Module 03, *The Queue Beneath the Waves*. Use Python 3.9+ from this folder. On Windows, replace `python` with `py -3` if needed.

## Predict Pip’s wait

The first card takes 12 seconds. The next nine each take two. Guess the mean and median, then replay the scene.

```console
python benchmark.py
python benchmark.py --csv episode.csv
python -B -m unittest -v
```

All three commands work offline with the standard library. The replay uses fictional timings and outcomes. It runs instantly. The tests use in-memory streams and mock connections.

The total is 30 seconds. Dividing by ten gives a **3-second mean**. The fifth and sixth sorted observations are both two seconds, so the **median is 2 seconds**. Keep the **12-second cold start** visible alongside both. How would the mean change if all ten cards took two seconds?

## Optional local trial

Use one already running local chat server at a time with an installed model. Verify the service stays local and has outbound access blocked. The client can constrain its own connection but cannot check server forwarding or logging. Replace the sample IDs with your actual served names. No setup, pull, unload or dispatch command is included.

```console
python benchmark.py --runtime ollama --model qwen2.5:0.5b --memory ram --csv ollama.csv
python benchmark.py --runtime vllm --model Qwen/Qwen2.5-0.5B-Instruct --context 2048 --memory vram --csv vllm.csv
```

- The client sends ten identical fictional labels in sequence, with temperature zero and a requested 16-token output limit. It exposes no tools and accepts no user mail. It connects directly to 127.0.0.1 on port 11434 or 8000, ignores proxies and rejects redirects. A failed request stops the trial. Each response is capped at 64 KiB with a 60-second socket timeout and elapsed checks between lines.
- Ollama requests a 2,048-token context by default. This small exercise permits 128–2,048. For vLLM, `--context` records your server setting only. Omit it if unknown. All real load states remain unverified.
- Optional `--memory` asks for baseline and peak MiB from the same monitor. Include baseline in the observed interval. Track RAM or VRAM separately. The program does no memory sampling.
- The CSV records model IDs, limits, timing and correctness, omitting raw answers. First visible text approximates first-token delay because a chunk may contain several tokens. End-to-end time includes connection setup through the final stream event. Only `ROUTE NOW` after trimming outer whitespace earns a match on normal completion.

One repeated input can benefit from caching. Even ten matches tell you little about unseen labels or concurrent traffic. For comparisons, record hardware, model revision, quantization, chat template and software versions separately. A served alias alone cannot verify them.

## Protocol references

[Ollama chat](https://docs.ollama.com/api/chat) · [NDJSON streaming](https://docs.ollama.com/api/streaming) · [Ollama limits](https://docs.ollama.com/modelfile) · [vLLM chat endpoint](https://docs.vllm.ai/en/stable/serving/online_serving/) · [vLLM request fields](https://docs.vllm.ai/en/v0.34.0/api/vllm/entrypoints/openai/chat_completion/protocol/)

## The desktop experiment

The separate Ollama-Windows-Lab.pdf and results.csv describe real trials with the already available Qwen3 4B model, run after the story was written. They use a different model from the film. The ten trials in each group repeat the same fictional prompt. The model was initially unloaded in each new server, though the operating system can cache files across sessions. The first server returned ten length-limited completions. The second returned ten valid JSON strings selecting the expected label. No model evaluation here compares a live vLLM server with Ollama.

- case.json and case-structured.json record observations without raw answers. The respective memory text files contain initial and peak cgroup memory in bytes across each server’s run. Peak includes file cache and can reflect initialization. The timing ends at the final stream event. The structured trial asks Ollama to emit one of two JSON strings. The client decodes it and requires the expected value with normal completion.
- local_case.py is the fixed experiment. local-run.cjs is an optional Docker wrapper specific to the original PC’s pinned images and existing model volume. It rejects existing results. The supplied files require no rerun. In a separate fresh copy of the lab source files only, the original workstation commands are node local-run.cjs and then node local-run.cjs --structured. Both derive from the same benchmark.py request function. There are no automatic downloads. Each run uses a temporary server without external networking and a short-lived client sharing its private loopback. The model mount is read-only.
- See [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) for the response format. A valid shape can still carry a wrong choice. Try a negative control and a case that needs escalation before relying on any result.
