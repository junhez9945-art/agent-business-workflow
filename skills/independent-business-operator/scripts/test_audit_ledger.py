import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_ledger import audit  # noqa: E402


def ev(i, typ, op="a", at="2030-01-01T09:00:00+08:00", **kw):
    return dict(
        event_id=i,
        type=typ,
        opportunity_id=op,
        at=at,
        evidence="synthetic fixture",
        **kw,
    )


def run(rows, **kwargs):
    return audit([json.dumps(r) for r in rows], **kwargs)


class AuditTest(unittest.TestCase):
    def test_replay_and_first_contact(self):
        first = ev("1", "first_contact_delivered")
        rows = [
            ev("q", "qualified"),
            first,
            first,
            ev("2", "first_contact_delivered", at="2030-01-02T09:00:00+08:00"),
            ev("3", "followup_delivered", at="2030-01-02T09:05:00+08:00"),
        ]
        self.assertEqual(run(rows)["counts"]["first_contact_delivered"], 1)
        daily = run(rows, day="2030-01-02")["counts"]
        self.assertEqual(daily["first_contact_delivered"], 0)
        self.assertEqual(daily["followup_delivered"], 1)

    def test_followup_reconciles_across_days(self):
        rows = [
            ev("1", "followup_delivered", at="2030-01-01T09:00:00+08:00"),
            ev("2", "followup_delivered", at="2030-01-01T15:00:00+08:00"),
            ev("3", "followup_delivered", at="2030-01-02T09:00:00+08:00"),
        ]
        d1 = run(rows, day="2030-01-01")["counts"]["followup_delivered"]
        d2 = run(rows, day="2030-01-02")["counts"]["followup_delivered"]
        total = run(rows)["counts"]["followup_delivered"]
        self.assertEqual(d1, 1)
        self.assertEqual(d2, 1)
        self.assertEqual(d1 + d2, total)

    def test_timezone_rollover(self):
        # 2030-01-01T16:30:00Z == 2030-01-02T00:30:00+08:00
        rows = [ev("1", "effective_reply", at="2030-01-01T16:30:00Z")]
        self.assertEqual(
            run(rows, day="2030-01-01", timezone="Asia/Shanghai")["counts"][
                "effective_reply"
            ],
            0,
        )
        self.assertEqual(
            run(rows, day="2030-01-02", timezone="Asia/Shanghai")["counts"][
                "effective_reply"
            ],
            1,
        )

    def test_requests_and_cash(self):
        rows = [
            ev("1", "portfolio_requested"),
            ev("2", "order_confirmed", order_id="o1"),
            ev(
                "3",
                "payment_received",
                order_id="o1",
                payment_id="p1",
                amount="50.50",
                currency="CNY",
            ),
            ev(
                "4",
                "payment_received",
                order_id="o1",
                payment_id="p1",
                amount="50.50",
                currency="CNY",
            ),
            ev(
                "5",
                "reward_received",
                op="contest",
                reward_id="r1",
                reward_kind="points",
                amount=500,
            ),
            ev(
                "6",
                "reward_received",
                op="contest2",
                reward_id="r2",
                reward_kind="cash",
                amount=20,
                currency="CNY",
            ),
        ]
        result = run(rows)
        self.assertEqual(result["counts"]["portfolio_shared"], 0)
        self.assertEqual(result["business_cash_received"], {"CNY": "50.50"})
        self.assertEqual(result["activity_cash_rewards_received"], {"CNY": "20"})
        self.assertEqual(result["reward_counts_by_kind"]["points"], 1)

    def test_invalid_money_and_currency(self):
        for bad_amount in ("NaN", "Inf", "-1", "0", True, None):
            with self.assertRaises(ValueError):
                run(
                    [
                        ev(
                            "1",
                            "payment_received",
                            order_id="o",
                            payment_id="p",
                            amount=bad_amount,
                            currency="CNY",
                        )
                    ]
                )
        for bad_currency in ("cny", "CN", "CNYY", "ΑΒΓ", "12A"):
            with self.assertRaises(ValueError):
                run(
                    [
                        ev(
                            "1",
                            "payment_received",
                            order_id="o",
                            payment_id="p",
                            amount="10",
                            currency=bad_currency,
                        )
                    ]
                )

    def test_conflicting_replay_and_financial_ids(self):
        with self.assertRaises(ValueError):
            run([ev("1", "qualified"), ev("1", "effective_reply")])
        with self.assertRaises(ValueError):
            run(
                [
                    ev(
                        "1",
                        "payment_received",
                        order_id="o1",
                        payment_id="p1",
                        amount="10",
                        currency="CNY",
                    ),
                    ev(
                        "2",
                        "payment_received",
                        order_id="o1",
                        payment_id="p1",
                        amount="20",
                        currency="CNY",
                    ),
                ]
            )
        with self.assertRaises(ValueError):
            run(
                [
                    ev("1", "order_confirmed", op="a", order_id="o1"),
                    ev("2", "delivered", op="b", order_id="o1"),
                ]
            )

    def test_schema_validation_errors(self):
        with self.assertRaises(ValueError):
            audit(["{bad json"])
        with self.assertRaises(ValueError):
            row = ev("1", "qualified", at="2030-01-01T09:00:00")
            run([row])
        with self.assertRaises(ValueError):
            row = ev("1", "qualified")
            row["evidence"] = "   "
            run([row])
        with self.assertRaises(ValueError):
            run([ev("1", "unknown_type")])

    def test_empty_lines_and_cli(self):
        self.assertEqual(audit(["", "   "])["counts"]["qualified"], 0)
        script = SCRIPTS_DIR / "audit_ledger.py"
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl", delete=False) as tf:
            tf.write("\n" + json.dumps(ev("1", "qualified")) + "\n")
            tmp_path = Path(tf.name)
        try:
            ok = subprocess.run(
                [sys.executable, str(script), str(tmp_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(ok.returncode, 0)
            self.assertEqual(json.loads(ok.stdout)["counts"]["qualified"], 1)
            fail = subprocess.run(
                [sys.executable, str(script), str(tmp_path.parent / "missing.jsonl")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(fail.returncode, 2)
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
