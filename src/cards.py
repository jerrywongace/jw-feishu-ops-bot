"""Interactive Feishu card payload builders for incident alerts and daily ops digests."""

from __future__ import annotations

from typing import Any


HEADER_TEMPLATES = {
    "INFO": "blue",
    "WARN": "orange",
    "CRITICAL": "red",
    "OK": "green",
}


def build_alert_card(
    title: str,
    severity: str,
    service: str,
    detail: str,
    action_url: str = "",
) -> dict[str, Any]:
    template = HEADER_TEMPLATES.get(severity.upper(), "blue")
    elements: list[dict[str, Any]] = [
        {
            "tag": "markdown",
            "content": f"**服务模块**：`{service}`\n**异常级别**：`{severity.upper()}`\n\n{detail}",
        }
    ]
    if action_url:
        elements.append(
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "查看运行日志"},
                        "type": "primary",
                        "url": action_url,
                    }
                ],
            }
        )

    return {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": title},
                "template": template,
            },
            "elements": elements,
        },
    }


def build_digest_card(date_label: str, metrics: dict[str, str]) -> dict[str, Any]:
    lines = [f"- **{k}**：{v}" for k, v in metrics.items()]
    return {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": f"每日自动化巡检简报 · {date_label}"},
                "template": "green",
            },
            "elements": [
                {
                    "tag": "markdown",
                    "content": "\n".join(lines),
                }
            ],
        },
    }
