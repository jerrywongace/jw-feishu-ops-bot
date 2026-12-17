"""Webhook dispatcher with dry-run mode, signing, and exponential backoff."""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Any, Callable

from src.signer import generate_feishu_sign


def dispatch_webhook(
    webhook_url: str,
    card_payload: dict[str, Any],
    secret: str = "",
    dry_run: bool = False,
    max_retries: int = 3,
    transport: Callable[[str, bytes], tuple[int, str]] | None = None,
) -> dict[str, Any]:
    body = dict(card_payload)
    if secret:
        ts, sign = generate_feishu_sign(secret)
        body["timestamp"] = ts
        body["sign"] = sign

    raw_bytes = json.dumps(body, ensure_ascii=False).encode("utf-8")
    if dry_run:
        return {"status": "dry_run", "attempts": 0, "payload": body}

    def default_transport(url: str, data: bytes) -> tuple[int, str]:
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8")

    send_fn = transport or default_transport
    last_error = ""
    for attempt in range(1, max_retries + 1):
        try:
            code, resp_text = send_fn(webhook_url, raw_bytes)
            if 200 <= code < 300:
                return {"status": "sent", "attempts": attempt, "http_code": code, "response": resp_text}
            last_error = f"http_{code}: {resp_text}"
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
        if attempt < max_retries:
            time.sleep(0.01 * attempt)

    raise RuntimeError(f"Webhook delivery failed after {max_retries} attempts: {last_error}")
