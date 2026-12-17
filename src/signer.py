"""Feishu/Lark custom webhook HMAC-SHA256 signature helper."""

from __future__ import annotations

import base64
import hashlib
import hmac
import time


def generate_feishu_sign(secret: str, timestamp: int | None = None) -> tuple[str, str]:
    """Return (timestamp_str, base64_hmac_sha256_sign) matching Feishu webhook spec."""
    ts = str(int(time.time()) if timestamp is None else timestamp)
    string_to_sign = f"{ts}\n{secret}"
    hmac_code = hmac.new(string_to_sign.encode("utf-8"), digestmod=hashlib.sha256).digest()
    sign = base64.b64encode(hmac_code).decode("utf-8")
    return ts, sign


def verify_feishu_sign(secret: str, timestamp: str, sign: str) -> bool:
    _, expected = generate_feishu_sign(secret, timestamp=int(timestamp))
    return hmac.compare_digest(expected, sign)
