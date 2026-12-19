"""One local model prompt per distinct pandas vector, four candidates each."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import urllib.request

import numpy as np
from .transfer import OUT, OPS, examples, SEED

REPO = "Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF"
REV = "ebb2015119c907b064c512bf053e945850b5875f"
SHA = "1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32"
MODEL = Path(sys.prefix) / "qwen2.5-coder-0.5b-instruct-q4_k_m.gguf"
URL = f"https://huggingface.co/{REPO}/resolve/{REV}/{MODEL.name}"
LOG = OUT / "qwen-candidates.json"
VERSION = "0.3.2"
TEMP = 0.45


def verify(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected model checksum. Do not use this file.")


def fetch():
    if sys.prefix == sys.base_prefix:
        raise RuntimeError("Select the project virtual environment")
    if not MODEL.exists():
        temp = MODEL.with_suffix(".part")
        urllib.request.urlretrieve(URL, temp)
        verify(temp)
        temp.replace(MODEL)
    verify(MODEL)
    print("Verified", MODEL.name)


def task(vector):
    n = max(2, len(vector))
    row = list(vector) + [0.] * (n - len(vector))
    scale = min(1000001, int(max(map(abs, row))) + 2)
    return row, [0, 1, 2, scale, -scale]


def prompt(vector):
    row, alphabet = task(vector)
    n = len(row)
    return ("<|im_start|>system\nYou design contrasting numeric examples to teach pandas."
            "<|im_end|>\n<|im_start|>user\n"
            f"Keep first row {row} of a {n} by {n} matrix. Fill its other {n-1} rows. "
            "Try to make column results differ from row results for as many functions as possible: "
            + ", ".join(OPS) + ". Give four varied matrices. Each line is one proposed fill. "
            f"Write exactly {n*(n-1)} digits per line in row-major order, without spaces. "
            f"Use digits 0,1,2,3,4 to index {alphabet}, respectively. "
            "The last matrix will have its bottom left cell replaced with NaN."
            "<|im_end|>\n<|im_start|>assistant\n")


def decode(vector, answer):
    row, alphabet = task(vector)
    n = len(row)
    codes = answer.strip().splitlines()
    if len(codes) != 4 or any(not re.fullmatch(r"[0-4]{%d}" % (n*(n-1)), s) for s in codes):
        raise ValueError("Malformed response. Only four exact digit rows are accepted.")
    matrices = []
    for idx, line in enumerate(codes):
        body = np.array([alphabet[int(ch)] for ch in line]).reshape(n-1,n)
        m = np.vstack((row, body)).astype(float, copy=False)
        if idx == 3:
            m[-1, 0] = np.nan
        matrices.append(m)
    return matrices


def generate(vectors=None, log_path=LOG):
    import llama_cpp as lc
    if lc.__version__ != VERSION:
        raise RuntimeError("Install requirements-model.txt first")
    verify(MODEL)
    OUT.mkdir(exist_ok=True)
    if vectors is None:
        vectors, _ = examples()
    log_path.parent.mkdir(exist_ok=True, parents=True)
    config = dict(model=REPO, revision=REV, sha256=SHA, engine=VERSION,
                  temperature=TEMP, seed=SEED, threads=4, context=1024)
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {"config": config, "rows":[]}
    if log["config"] != config:
        raise ValueError("Protocol changed. Archive the old candidates before starting a new trial.")
    llm = None
    for i, vector in enumerate(vectors):
        text = prompt(vector)
        if i < len(log["rows"]):
            saved = log["rows"][i]
            if saved["prompt"] != text or saved["input"] != list(vector):
                raise ValueError("Input or prompt changed during resume")
            decode(vector, saved["response"])
            continue
        if llm is None:
            llm = lc.Llama(model_path=str(MODEL), n_ctx=config["context"], n_threads=4,
                           n_threads_batch=4, n_gpu_layers=0, verbose=False)
        n = max(2, len(vector))
        line = " ".join(["[0-4]"] * (n*(n-1)))
        grammar = lc.LlamaGrammar.from_string('root ::= line "\\n" line "\\n" line "\\n" line\nline ::= ' + line,
                                             verbose=False)
        start = time.perf_counter()
        response = llm.create_completion(prompt=text, grammar=grammar, temperature=TEMP,
                                         seed=SEED+i, max_tokens=4*n*(n-1)+6)
        elapsed = time.perf_counter()-start
        answer = response["choices"][0]["text"]
        decode(vector, answer)
        log["rows"].append(dict(input=list(vector), seed=SEED+i, prompt=text, response=answer,
                                seconds=round(elapsed,3), tokens=response["usage"]))
        tmp = log_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(log,indent=2),encoding="utf-8")
        tmp.replace(log_path)
        print(f"{i+1}/{len(vectors)} vectors, {elapsed:.1f}s",flush=True)
    print(log_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Download and verify the model, then exit")
    if parser.parse_args().download:
        fetch()
    else:
        generate()
