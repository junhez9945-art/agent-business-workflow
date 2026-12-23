#!/usr/bin/env python3
"""Offline audit of verified business event records; no network or mutations."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

TYPES = set(
    "qualified first_contact_delivered tailored_delivered followup_delivered "
    "effective_reply portfolio_requested portfolio_shared order_confirmed "
    "delivered accepted payment_received activity_verified activity_submitted "
    "activity_approved activity_won reward_received".split()
)
KINDS = {"cash", "gift_card", "points", "item", "traffic"}
FIRST = {
    "qualified",
    "first_contact_delivered",
    "tailored_delivered",
    "portfolio_requested",
    "portfolio_shared",
    "activity_verified",
    "activity_submitted",
    "activity_approved",
    "activity_won",
}
ORDER = {"order_confirmed", "delivered", "accepted"}


def require(row, name):
    value = row.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing or invalid {name}")
    return value


def money(row):
    currency = require(row, "currency")
    if (
        len(currency) != 3
        or not currency.isascii()
        or not currency.isalpha()
        or currency.upper() != currency
    ):
        raise ValueError("currency must be an uppercase ASCII three-letter code")
    raw_amount = row.get("amount")
    if isinstance(raw_amount, bool) or raw_amount is None:
        raise ValueError("invalid amount")
    try:
        amount = Decimal(str(raw_amount))
    except (InvalidOperation, ValueError):
        raise ValueError("invalid amount") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be a finite positive number")
    return currency, amount


def audit(lines, day=None, timezone="Asia/Shanghai"):
    try:
        zone = ZoneInfo(timezone)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(
            f"unknown or missing timezone data for {timezone}; on Windows run 'pip install tzdata'"
        ) from exc
    day = date.fromisoformat(day) if day else None
    records, event_ids = [], {}
    errors = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
            if not isinstance(r, dict):
                raise ValueError("event must be an object")
            ident = require(r, "event_id")
            opp = require(r, "opportunity_id")
            typ = require(r, "type")
            require(r, "evidence")
            if typ not in TYPES:
                raise ValueError(f"unknown event type {typ}")
            at = datetime.fromisoformat(require(r, "at").replace("Z", "+00:00"))
            if at.utcoffset() is None:
                raise ValueError("timestamp must contain timezone")
            if typ in ORDER:
                require(r, "order_id")
            if typ == "payment_received":
                require(r, "order_id")
                require(r, "payment_id")
                money(r)
            if typ == "reward_received":
                require(r, "reward_id")
                if r.get("reward_kind") not in KINDS:
                    raise ValueError("invalid reward_kind")
                if r["reward_kind"] == "cash":
                    money(r)
            if ident in event_ids:
                if event_ids[ident] != r:
                    raise ValueError(f"conflicting duplicate event_id {ident}")
                continue
            event_ids[ident] = r
            records.append((at, n, r))
        except (ValueError, TypeError, KeyError) as e:
            errors.append(f"line {n}: {e}")
    if errors:
        raise ValueError("\n".join(errors))

    counts = Counter()
    cash, reward_cash, rewards = defaultdict(Decimal), defaultdict(Decimal), Counter()
    seen, financial_ids, order_owner = set(), {}, {}
    for at, n, r in sorted(records, key=lambda x: (x[0], x[1])):
        typ, opp = r["type"], r["opportunity_id"]
        local_day = at.astimezone(zone).date()
        selected = not day or local_day == day
        if typ in ORDER or typ == "payment_received":
            order_id = r["order_id"]
            if order_id in order_owner and order_owner[order_id] != opp:
                raise ValueError(
                    f"line {n}: order_id associated with different opportunity"
                )
            order_owner[order_id] = opp
        if typ == "payment_received" or typ == "reward_received":
            is_payment = typ == "payment_received"
            ident = r["payment_id"] if is_payment else r["reward_id"]
            key = (typ, ident)
            details = (
                opp,
                r.get("order_id"),
                r.get("reward_kind"),
                money(r)
                if is_payment or r.get("reward_kind") == "cash"
                else (r.get("amount"), r.get("currency")),
            )
            if key in financial_ids:
                if financial_ids[key] != details:
                    raise ValueError(f"line {n}: conflicting financial ID {ident}")
                continue
            financial_ids[key] = details
            if selected:
                counts[typ] += 1
                if is_payment:
                    currency, amount = money(r)
                    cash[currency] += amount
                else:
                    kind = r["reward_kind"]
                    rewards[kind] += 1
                    if kind == "cash":
                        currency, amount = money(r)
                        reward_cash[currency] += amount
            continue
        if typ in FIRST:
            key = (typ, opp)
        elif typ in ORDER:
            key = (typ, r["order_id"])
        else:  # unique (opportunity_id, local_day) so daily sums reconcile with total
            key = (typ, opp, local_day)
        if key in seen:
            continue
        seen.add(key)
        if selected:
            counts[typ] += 1
    return {
        "date": day.isoformat() if day else None,
        "timezone": timezone,
        "counts": {t: counts[t] for t in sorted(TYPES)},
        "business_cash_received": {k: str(v) for k, v in sorted(cash.items())},
        "activity_cash_rewards_received": {
            k: str(v) for k, v in sorted(reward_cash.items())
        },
        "reward_counts_by_kind": dict(sorted(rewards.items())),
        "verified_evidence_required": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--date")
    parser.add_argument("--timezone", default="Asia/Shanghai")
    args = parser.parse_args()
    try:
        with args.ledger.open(encoding="utf-8") as f:
            result = audit(f, args.date, args.timezone)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f"Audit failed: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
