"""Server-side LLM proxy: provider keys live only in environment secrets.

GET  /api/llm/providers  -> which providers have a key configured (never the key)
POST /api/llm/chat       -> {"provider": "groq"|"anthropic", "payload": {...}} forwarded upstream
GET  /hub                -> the single-file dashboard (built on first request)

Guards: fixed upstream URLs (not an open proxy), same-origin only, token cap,
and a small per-IP rate limit. Set secrets as env vars: GROQ_API_KEY, ANTHROPIC_API_KEY.
"""

import json
import os
import time
import urllib.error
import urllib.request
from collections import defaultdict, deque
from pathlib import Path

from flask import Response, jsonify, request, send_file

from data import EVENT_YEAR

UPSTREAM = {
    "groq": (
        "https://api.groq.com/openai/v1/chat/completions",
        "GROQ_API_KEY",
        lambda k: {"Authorization": f"Bearer {k}"},
    ),
    "anthropic": (
        "https://api.anthropic.com/v1/messages",
        "ANTHROPIC_API_KEY",
        lambda k: {"x-api-key": k, "anthropic-version": "2023-06-01"},
    ),
}
MAX_TOKENS, RATE, WINDOW = 2000, 40, 600  # 40 requests / 10 min / IP
_hits: dict[str, deque] = defaultdict(deque)
HUB = (
    Path(__file__).parent
    / "standalone"
    / "dist"
    / f"sponsor_dashboard_{EVENT_YEAR}.html"
)


def _limited(ip: str) -> bool:
    q, now = _hits[ip], time.time()
    while q and now - q[0] > WINDOW:
        q.popleft()
    q.append(now)
    return len(q) > RATE


def register(server):
    @server.get("/api/llm/providers")
    def providers():
        return jsonify(
            providers=[p for p, (_, env, _) in UPSTREAM.items() if os.getenv(env)]
        )

    @server.post("/api/llm/chat")
    def chat():
        origin = request.headers.get("Origin")
        if origin and origin.rstrip("/") != request.host_url.rstrip("/"):
            return (
                jsonify(error={"message": "Cross-origin requests are not allowed"}),
                403,
            )
        if _limited(
            request.headers.get("X-Forwarded-For", request.remote_addr or "?").split(
                ","
            )[0]
        ):
            return (
                jsonify(
                    error={"message": "Rate limit reached; try again in a few minutes"}
                ),
                429,
            )

        body = request.get_json(silent=True) or {}
        provider, payload = body.get("provider"), body.get("payload")
        if provider not in UPSTREAM or not isinstance(payload, dict):
            return jsonify(error={"message": "Unknown provider or bad payload"}), 400
        url, env, headers = UPSTREAM[provider]
        key = os.getenv(env)
        if not key:
            return jsonify(error={"message": f"{env} is not set on the server"}), 503

        cap = "max_tokens" if provider == "anthropic" else "max_completion_tokens"
        payload[cap] = min(int(payload.get(cap) or MAX_TOKENS), MAX_TOKENS)
        payload.pop("stream", None)

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            method="POST",
            headers={"content-type": "application/json", **headers(key)},
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return Response(r.read(), status=r.status, mimetype="application/json")
        except (
            urllib.error.HTTPError
        ) as e:  # pass upstream error text through, never the key
            return Response(e.read(), status=e.code, mimetype="application/json")
        except urllib.error.URLError as e:
            return jsonify(error={"message": f"Upstream unreachable: {e.reason}"}), 502

    @server.get("/hub")
    def hub():
        if not HUB.exists():
            from standalone.build_html import main

            HUB.parent.mkdir(parents=True, exist_ok=True)
            main(str(HUB))
        return send_file(HUB)
