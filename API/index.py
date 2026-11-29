import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, request

import guild_core as core

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.sort_keys = False

CREATOR = core.CREATOR
CREDIT = core.CREDIT

core._load_disk_cache()


def reply(payload: dict, code: int = 200):
    payload = dict(payload)
    payload["creator"] = CREATOR
    payload["credit"] = CREDIT
    resp = jsonify(payload)
    resp.status_code = code
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.route("/")
def home():
    return reply({
        "ok": True,
        "route": "/guild?info=<guild_id_or_name>",
        "session_ready": bool(core._SESSION_CACHE.get("token")),
        "region": core._SESSION_CACHE.get("region") or "BD",
    })


@app.route("/guild")
def guild():
    t0 = time.monotonic()
    q = (request.args.get("info") or request.args.get("id") or request.args.get("name") or "").strip()
    custom_jwt = (request.args.get("jwt") or "").strip()
    if not q:
        return reply({"ok": False, "error": "Missing ?info=<guild_id_or_name>"}, 400)
    res = core.fetch_full_guild_info(q, override_jwt=custom_jwt)
    ms = int((time.monotonic() - t0) * 1000)
    if res:
        return reply({"ok": True, "elapsed_ms": ms, "guild": res})
    return reply({"ok": False, "elapsed_ms": ms, "guild": None, "diag": dict(core._LAST_DIAG)}, 404)


@app.errorhandler(404)
def not_found(_e):
    return reply({"ok": False, "error": "Use /guild?info=<guild_id_or_name>"}, 404)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
