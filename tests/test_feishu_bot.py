import unittest

from src.cards import build_alert_card, build_digest_card
from src.dispatcher import dispatch_webhook
from src.signer import generate_feishu_sign, verify_feishu_sign


class TestFeishuOpsBot(unittest.TestCase):
    def test_hmac_signature_roundtrip(self) -> None:
        ts, sign = generate_feishu_sign("demo_secret", timestamp=1700000000)
        self.assertTrue(verify_feishu_sign("demo_secret", ts, sign))
        self.assertFalse(verify_feishu_sign("wrong_secret", ts, sign))

    def test_alert_and_digest_card_builders(self) -> None:
        alert = build_alert_card("API 超时告警", "CRITICAL", "order-sync", "连续 3 次超时", "https://ops.example.com")
        self.assertEqual(alert["card"]["header"]["template"], "red")
        digest = build_digest_card("2026-12-17", {"同步任务": "12/12 成功", "异常告警": "0"})
        self.assertEqual(digest["msg_type"], "interactive")

    def test_dispatcher_dry_run_and_retry(self) -> None:
        card = build_alert_card("Test", "WARN", "worker", "queue high")
        dry = dispatch_webhook("https://open.feishu.cn/mock", card, secret="sec", dry_run=True)
        self.assertEqual(dry["status"], "dry_run")
        self.assertIn("sign", dry["payload"])

        calls = {"n": 0}

        def flaky_transport(url: str, data: bytes) -> tuple[int, str]:
            calls["n"] += 1
            if calls["n"] < 2:
                return 502, "bad gateway"
            return 200, '{"code":0}'

        sent = dispatch_webhook("https://open.feishu.cn/mock", card, max_retries=3, transport=flaky_transport)
        self.assertEqual(sent["status"], "sent")
        self.assertEqual(sent["attempts"], 2)


if __name__ == "__main__":
    unittest.main()
