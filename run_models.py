"""Ask each model for an analysis script and its tests. Saves every reply. Skips runs already on disk.

usage: run_models.py qwen|gemma|claude      (local models need OLLAMA on 127.0.0.1:11555)
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

import tasks

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = {"qwen": "qwen3.5:9b", "gemma": "gemma4:e4b-it-qat"}
RUNS = {"qwen": 10, "gemma": 10, "claude": 5}  # per task per prompt


def ask_local(model, text, seed):
    body = json.dumps({"model": LOCAL[model], "messages": [{"role": "user", "content": text}], "stream": False,
                       "think": False, "options": {"seed": seed, "temperature": 0.7, "num_ctx": 8192,
                                                   "num_predict": 4096}}).encode()
    req = urllib.request.Request("http://127.0.0.1:11555/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        d = json.load(r)
    return d["message"]["content"], {k: d.get(k) for k in ("model", "done_reason", "eval_count", "total_duration")}


def ask_claude(text):
    # Clean environment, empty folder, no settings, project files, memory, hooks, tools or MCP servers.
    env = {"HOME": os.environ["HOME"], "PATH": os.environ["PATH"]}
    with tempfile.TemporaryDirectory() as empty:
        p = subprocess.run(["claude", "-p", "--model", "opus", "--safe-mode", "--setting-sources", "",
                            "--strict-mcp-config", "--tools", "", "--no-session-persistence",
                            "--system-prompt", "You are a helpful assistant.", "--output-format", "json"],
                           input=text, capture_output=True, text=True, timeout=900, cwd=empty, env=env)
    d = json.loads(p.stdout)
    if d.get("is_error"):
        raise RuntimeError(d.get("result"))
    return d["result"], {"model": sorted(d.get("modelUsage", {})), "usage": d.get("usage")}


def split(reply):
    blocks = re.findall(r"```[a-zA-Z]*[ \t]*\n(.*?)\n[ \t]*```", reply, re.S)
    script = next((b for b in blocks if "def test_" not in b), None)
    test = next((b for b in blocks if "def test_" in b), None)
    return script, test


def main(model):
    for i in range(1, RUNS[model] + 1):
        for task in tasks.TASKS:
            for prompt in ("plain", "careful"):
                d = os.path.join(HERE, "runs", model, task, prompt, f"r{i:02d}")
                if os.path.exists(os.path.join(d, "reply.md")):
                    continue
                text = tasks.prompt(task, prompt == "careful")
                started = time.time()
                reply, meta = ask_claude(text) if model == "claude" else ask_local(model, text, i)
                os.makedirs(d, exist_ok=True)
                meta["seconds"] = round(time.time() - started, 1)
                script, test = split(reply)
                for name, body in (("analysis.py", script), ("test_analysis.py", test), ("reply.md", reply)):
                    if body is not None:
                        with open(os.path.join(d, name), "w") as f:
                            f.write(body + "\n")
                with open(os.path.join(d, "meta.json"), "w") as f:
                    json.dump(meta, f)
                print(model, task, prompt, i, meta["seconds"], "s", "script" if script else "NO SCRIPT",
                      "tests" if test else "NO TESTS", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
