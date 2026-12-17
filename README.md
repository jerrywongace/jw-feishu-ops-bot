# jw-feishu-ops-bot

企业内部飞书 / Webhook 自动化巡检与日报推送机器人 · Internal Ops Alerting, Interactive Cards & Signed Webhook Dispatcher.

[![CI](https://github.com/jerrywongace/jw-feishu-ops-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/jerrywongace/jw-feishu-ops-bot/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 核心功能

```mermaid
flowchart LR
    S[定时巡检 / 异常监控脚本] --> C[cards.py: 组装飞书交互卡片]
    C --> G[signer.py: HMAC-SHA256 签名校验]
    G --> D[dispatcher.py: 退避重试 / Dry-Run 投递]
    D --> F[飞书群机器人]
```

- **飞书安全签名（`src/signer.py`）**：严格按飞书自定义机器人 `timestamp + "\n" + secret` 规范生成与校验 HMAC-SHA256 签名。
- **结构化交互卡片（`src/cards.py`）**：内置分级告警卡（`INFO` / `WARN` / `CRITICAL`）与每日巡检简报模板。
- **可靠投递（`src/dispatcher.py`）**：支持 `--dry-run` 本地预演、自动签名与失败退避重试。

## 快速运行

```bash
python -m unittest discover -s tests -v
```

## License

MIT © 2026 Jerry Wong
