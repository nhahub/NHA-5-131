import json
import time
from datetime import datetime
from pathlib import Path

from llm import generate_sql
from validator import validate
from db import run_query

MODEL = "qwen2.5-coder:3b"
VERSION = "v2r"
LOG_FILE = Path("logs/queries.jsonl")

def _log(entry):
    LOG_FILE.parent.mkdir(exist_ok=True)
    row = {k: v for k, v in entry.items() if k != "data"}      # log the metadata, not the data
    row["time"] = datetime.now().isoformat(timespec="seconds")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def ask(question, role="analyst", model=MODEL, version=VERSION):
    """question -> model -> validator -> database. Never raises; returns a result dict."""
    start = time.time()
    out = {"question": question, "role": role, "sql": "", "status": "", "message": "", "data": None}
    try:
        out["sql"] = generate_sql(question, model, version, role)
        ok, reason = validate(out["sql"], role)
        if not ok:
            out["status"], out["message"] = "blocked", reason
        else:
            out["data"] = run_query(out["sql"])
            out["status"], out["message"] = "ok", f"{len(out['data'])} rows"
    except Exception as e:
        out["status"], out["message"] = "error", str(e).split("\n")[0][:200]
    out["seconds"] = round(time.time() - start, 2)
    _log(out)
    return out