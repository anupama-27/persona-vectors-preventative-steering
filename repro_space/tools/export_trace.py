"""Export Copilot (VS Code) session logs as a public trace dataset.

Writes, for each session:
  raw/<id>.events.jsonl   the agent's own event log, only redacted (never summarised)
  sts/<id>.jsonl          the same session converted message-for-message to the
                          Hub Session Trace Simple Format, so the trace viewer renders it

Redaction only removes: email addresses, home-folder paths, proxy session
URLs, key-like strings, embedded screenshot bytes, and any extra private terms
you pass in REDACT_TERMS (comma-separated, e.g. your username or employer).

Usage: REDACT_TERMS="term1,term2" python export_trace.py OUT_DIR SESSION_ID [...]
"""
import json, os, re, sys, pathlib

SRC = pathlib.Path.home() / ".copilot/session-state"
OUT = pathlib.Path(sys.argv[1])
SESSIONS = sys.argv[2:]

RULES = [
    (re.compile(r"https?://[^\s\"\\)\]]*isolation\.[^\s\"\\)\]]*"), "[proxy-url-redacted]"),
    (re.compile(r"(?<![\w.+-])(?!223556219\+Copilot@)[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"), "[email-redacted]"),
    (re.compile(r"\b(?:hf_|sk-|ghp_|gho_|ghs_|ak-|as-)[A-Za-z0-9_-]{20,}"), "[key-redacted]"),
    (re.compile(r"hmac=[0-9a-f]{16,}"), "hmac=[redacted]"),
    (re.compile(r"/Library/CloudStorage/[^/\s\"\\]+"), "/Library/CloudStorage/CLOUD"),
    (re.compile(r"/(?:Users|home)/[^/\s\"\\]+"), "/home/USER"),
]

EXTRA = [t.strip() for t in os.environ.get("REDACT_TERMS", "").split(",") if t.strip()]
if EXTRA:
    RULES.append((re.compile(r"\w*(?:%s)\w*" % "|".join(re.escape(t) for t in EXTRA), re.I), "[redacted]"))


def redact(o):
    if isinstance(o, str):
        for rx, rep in RULES:
            o = rx.sub(rep, o)
        return o
    if isinstance(o, list):
        return [redact(x) for x in o]
    if isinstance(o, dict):
        return {redact(k): redact(v) for k, v in o.items()}
    return o


def to_sts(events, sid):
    out = [{"type": "session", "harness": "copilot-vscode", "id": sid,
            "name": "Persona Vectors reproduction (Copilot SDK in VS Code)"}]
    for e in events:
        t, d = e["type"], e.get("data", {})
        if t == "user.message":
            out.append({"type": "message", "message": {"role": "user", "content": d.get("content", "")}})
        elif t == "assistant.message":
            m = {"role": "assistant", "content": d.get("content", ""), "model": d.get("model")}
            if d.get("reasoningText"):
                m["reasoningContent"] = d["reasoningText"]
            reqs = d.get("toolRequests") or []
            if reqs:
                m["toolCalls"] = [{"id": r["toolCallId"], "function": {
                    "name": r["name"], "arguments": json.dumps(r.get("arguments", {}))}} for r in reqs]
            out.append({"type": "message", "message": m})
        elif t == "tool.execution_complete":
            r = d.get("result") or {}
            c = r.get("content") if isinstance(r, dict) else r
            if c is None:
                c = json.dumps(d.get("error", ""))
            out.append({"type": "message", "message": {
                "role": "tool", "toolCallId": d["toolCallId"], "content": c if isinstance(c, str) else json.dumps(c)}})
    return out


for sid in SESSIONS:
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    (OUT / "sts").mkdir(parents=True, exist_ok=True)
    events = []
    with open(SRC / sid / "events.jsonl") as f, open(OUT / "raw" / f"{sid}.events.jsonl", "w") as raw:
        for line in f:
            e = json.loads(line)
            if e["type"] == "session.binary_asset":
                e["data"]["data"] = "[screenshot bytes removed]"
            e = redact(e)
            raw.write(json.dumps(e, ensure_ascii=False) + "\n")
            events.append(e)
    with open(OUT / "sts" / f"{sid}.jsonl", "w") as f:
        for row in to_sts(events, sid):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(sid, len(events), "events")
