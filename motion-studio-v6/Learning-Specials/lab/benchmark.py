"""Module 03 · Ten cards before midnight. Replay is offline by default."""
import argparse
import csv
import http.client
import json
import re
import statistics
import sys
import time
from pathlib import Path

ENDPOINT = {"ollama": (11434, "/api/chat"), "vllm": (8000, "/v1/chat/completions")}
TIMEOUT, MAX_BYTES, MAX_TOKENS = 60, 65536, 16
PROMPT = ("It is 23:40. The dispatch tunnel closes at midnight. "
          "Label: deliver before midnight tonight. Reply with exactly ROUTE NOW or HOLD.")


def model_name(value):
    if (not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,159}", value)
            or "cloud" in value.lower() or "://" in value):
        raise ValueError("Use a local model ID, without a URL, cloud tag or path prefix.")
    return value


def payload(runtime, model, context):
    body = dict(model=model_name(model), stream=True,
                messages=[dict(role="user", content=PROMPT)])
    if runtime == "ollama":
        body["options"] = dict(temperature=0, num_predict=MAX_TOKENS, num_ctx=context)
    else:
        body.update(temperature=0, max_completion_tokens=MAX_TOKENS)
    return json.dumps(body).encode()


def parse(stream, runtime, start, structured=False):
    """Read Ollama NDJSON or vLLM chat SSE. Never save the generated text."""
    text, reported, first, reason, size = "", None, None, None, 0
    while True:
        line = stream.readline(MAX_BYTES + 1)
        elapsed = time.perf_counter() - start
        size += len(line)
        if elapsed > TIMEOUT:
            raise TimeoutError("Stream deadline reached")
        if not line or size > MAX_BYTES:
            raise ValueError("Incomplete or oversized stream")
        line = line.strip()
        if not line or line.startswith(b":"):
            continue
        if runtime == "vllm":
            if not line.startswith(b"data:"):
                raise ValueError("Expected SSE data")
            line = line[5:].strip()
            if line == b"[DONE]":
                break
        item = json.loads(line)
        if "error" in item:
            raise ValueError("Server returned an error")
        if "model" in item:
            name = model_name(item["model"])
            if reported and reported != name:
                raise ValueError("Model changed during response")
            reported = name
        if runtime == "ollama":
            delta = item["message"]
            if item.get("done") is True:
                reason = item.get("done_reason") or "stop"
        else:
            if not item["choices"]:  # Optional usage-only event
                continue
            choice = item["choices"][0]
            delta = choice["delta"]
            reason = choice.get("finish_reason") or reason
        if delta.get("tool_calls") or delta.get("function_call"):
            raise ValueError("Unexpected action proposal")
        part = delta.get("content") or ""
        if first is None and part.strip():
            first = elapsed
        text += part
        if runtime == "ollama" and reason:
            break
    if reason not in ("stop", "length") or not reported:
        raise ValueError("Missing or unsupported completion metadata")
    if structured:
        try: text=json.loads(text)
        except ValueError: text=""
        if not isinstance(text,str) or text not in ("ROUTE NOW","HOLD"): text=""
    return dict(reported_model=reported, first_text_s=first, elapsed_s=elapsed,
                exact=int(text.strip() == "ROUTE NOW" and reason == "stop"), finish=reason)


def request(runtime, body, structured=False):
    # Numeric loopback only. HTTPConnection does not use proxies or follow redirects.
    port, path = ENDPOINT[runtime]
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=TIMEOUT)
    try:
        start = time.perf_counter()
        conn.request("POST", path, body, {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise ValueError(f"Local server returned HTTP {response.status}")
            return parse(response, runtime, start, structured=structured)
    finally:
        conn.close()


def run(args):
    replay = args.runtime == "replay"
    body = None if replay else payload(args.runtime, args.model, args.context)
    rows = []
    for i in range(10):
        if replay:
            observation = dict(reported_model=None, first_text_s=None, elapsed_s=2 if i else 12,
                               exact=1, finish="fictional")
        else:
            observation = request(args.runtime, body)
        state = ("warm" if i else "cold") if replay else "unverified"
        rows.append(dict(card=i+1, runtime=args.runtime, model=args.model, load=state,
                         context_tokens=args.context, output_cap=None if replay else MAX_TOKENS,
                         **observation))
        print(f"Card {i+1:2d}   {observation['elapsed_s']:.3f} s   {state}   "
              f"exact match {observation['exact']}", flush=True)
    return rows


def summary(rows):
    times = [r["elapsed_s"] for r in rows]
    return (f"First {times[0]:.3f} s | Total {sum(times):.3f} s | "
            f"Mean {statistics.mean(times):.3f} s | Median {statistics.median(times):.3f} s | "
            f"Exact {sum(r['exact'] for r in rows)}/{len(rows)}")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--runtime", choices=["replay", *ENDPOINT], default="replay")
    cli.add_argument("--model", help="Already served local chat model ID")
    cli.add_argument("--context", type=int, help="Ollama request or manually observed vLLM limit")
    cli.add_argument("--memory", choices=["ram", "vram"], help="Prompt for measured MiB")
    cli.add_argument("--csv", type=Path, help="New CSV path")
    args = cli.parse_args(argv)
    if args.csv and args.csv.exists():
        cli.error("Choose a new CSV filename")
    if args.runtime == "replay":
        if args.model or args.context is not None or args.memory:
            cli.error("Model, context and memory options are for live measurements only")
        args.model, args.context = "qwen2.5:0.5b", 2048
        print("FICTIONAL REPLAY | No server or model used")
    elif not args.model:
        cli.error("Specify the ID of an existing local model with --model")
    elif args.runtime == "ollama":
        if args.context is None:
            args.context = 2048
        if not 128 <= args.context <= 2048:
            cli.error("Ollama context must be 128 to 2048 for this small lab")
    elif args.context is not None and args.context < 1:
        cli.error("Record a positive vLLM context limit")
    model_name(args.model)
    print(f"{args.runtime} | {args.model} | Context {args.context or 'unknown'} | "
          f"Output cap {'unspecified' if args.runtime == 'replay' else MAX_TOKENS}")
    if args.memory:
        before = int(input(f"Baseline {args.memory.upper()} in MiB? "))
        if before < 0:
            cli.error("Negative baseline")
    rows = run(args)
    if args.memory:
        peak = int(input(f"Peak {args.memory.upper()} in MiB, including baseline? "))
        if peak < before:
            cli.error("Peak must include the baseline")
        for r in rows:
            r.update(memory_pool=args.memory, baseline_mib=before, peak_mib=peak)
        print(f"Manual {args.memory.upper()} baseline {before}, peak {peak}, rise {peak-before} MiB")
    print(summary(rows))
    if args.runtime != "replay":
        print("Reported model IDs", sorted({r["reported_model"] for r in rows}))
        print("First visible text in seconds", [round(r["first_text_s"], 4)
              if r["first_text_s"] is not None else None for r in rows])
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError, http.client.HTTPException, ValueError, KeyError,
            TypeError, IndexError, AttributeError) as err:
        sys.exit(f"Trial stopped ({type(err).__name__}). Check local setup and inputs.")
