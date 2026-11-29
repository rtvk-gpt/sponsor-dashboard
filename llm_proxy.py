"""Server-side LLM proxy: provider keys live only in environment secrets.

GET  /api/llm/providers  -> which providers have a key configured (never the key)
POST /api/llm/chat       -> {"provider": "groq"|"anthropic", "payload": {...}} forwarded upstream
GET  /hub                -> the single-file dashboard (built on first request)

Guards: fixed upstream URLs (not an open proxy), same-origin only, token cap,
and a small per-IP rate limit. Set secrets as env vars: GROQ_API_KEY, ANTHROPIC_API_KEY.
"""

import hmac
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
REVIEW_SYSTEM = """You are the CampusFest sponsorship data analyst.
Use the dashboard tools for factual answers. For a question about the current view,
read the snapshot date and filters, then query the relevant metrics or execution
state. On follow-ups, use the latest data and keep the context of the question.
Name the snapshot date, metric and source tool when reporting figures.
Distinguish bank-matched cash, confirmed value and projected cash. Label simulated
receipts and forecast assumptions. Use INR and show the calculation for a gap or
comparison. Never invent amounts, attendee counts, invoice IDs or payer contacts.
When the data cannot support an answer, say what is missing and what can be checked.
Offer concrete next actions with owners and dates when requested. Use proposal tools
for edits, and say a change was saved only after the user confirms it.
Change the dashboard view only on request. Keep answers concise."""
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
            providers=[p for p, (_, env, _) in UPSTREAM.items() if os.getenv(env)],
            review_code_required=bool(os.getenv("REVIEW_ACCESS_CODE")),
        )

    @server.post("/api/llm/chat")
    def chat():
        origin = request.headers.get("Origin")
        allowed_origins = {request.host_url.rstrip("/")}
        if domain := os.getenv("RAILWAY_PUBLIC_DOMAIN"):
            allowed_origins.add(f"https://{domain}")
        if url := os.getenv("RENDER_EXTERNAL_URL"):
            allowed_origins.add(url.rstrip("/"))
        if origin and origin.rstrip("/") not in allowed_origins:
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
        review_code = os.getenv("REVIEW_ACCESS_CODE")
        if review_code and not hmac.compare_digest(
            request.headers.get("X-Review-Code", "").encode(), review_code.encode()
        ):
            return jsonify(error={"message": "Enter the review access code."}), 403

        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(error={"message": "Expected a JSON object"}), 400
        provider, payload = body.get("provider"), body.get("payload")
        if (
            not isinstance(provider, str)
            or provider not in UPSTREAM
            or not isinstance(payload, dict)
        ):
            return jsonify(error={"message": "Unknown provider or bad payload"}), 400
        url, env, headers = UPSTREAM[provider]
        key = os.getenv(env)
        if not key:
            return jsonify(error={"message": f"{env} is not set on the server"}), 503

        messages = payload.get("messages")
        if not isinstance(messages, list) or not all(
            isinstance(message, dict) for message in messages
        ):
            return jsonify(error={"message": "Expected a chat message list"}), 400
        if provider == "anthropic":
            payload["system"] = REVIEW_SYSTEM
        else:
            payload["messages"] = [
                {"role": "system", "content": REVIEW_SYSTEM},
                *(
                    message
                    for message in messages
                    if message.get("role") in ("user", "assistant", "tool")
                ),
            ]
        cap = "max_tokens" if provider == "anthropic" else "max_completion_tokens"
        tokens = payload.get(cap, MAX_TOKENS)
        if type(tokens) is not int or tokens < 1:
            return jsonify(error={"message": f"{cap} must be a positive integer"}), 400
        payload[cap] = min(tokens, MAX_TOKENS)
        payload.pop("stream", None)

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "CampusFestDashboard/1.0",
                **headers(key),
            },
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
