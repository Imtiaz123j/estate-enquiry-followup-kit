"""Small, dependency-free follow-up planner for estate agency enquiries.

Reads a CSV export of enquiries, removes duplicates, scores urgency from
simple transparent rules, and writes a follow-up plan CSV. It sends nothing.
Agencies review every message before use.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
HOT_WORDS = ("viewing", "offer", "valuation", "today", "urgent", "cash buyer", "chain free")
WARM_WORDS = ("price", "available", "brochure", "details", "rent", "sale")


@dataclass
class Enquiry:
    name: str
    email: str
    phone: str
    property_ref: str
    message: str
    received_at: datetime


def parse_time(value: str) -> datetime:
    value = (value or "").strip()
    if not value:
        return datetime.now(timezone.utc)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.now(timezone.utc)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def clean_email(value: str) -> str:
    email = (value or "").strip().lower()
    return email if EMAIL_RE.match(email) else ""


def load_enquiries(path: Path) -> list[Enquiry]:
    rows: list[Enquiry] = []
    seen: set[tuple[str, str, str]] = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            email = clean_email(row.get("email", ""))
            phone = re.sub(r"[^+\d]", "", row.get("phone", "") or "")
            prop = (row.get("property_ref") or "").strip()
            key = (email or phone, prop.lower(), (row.get("message") or "").strip().lower()[:80])
            if not (email or phone) or key in seen:
                continue
            seen.add(key)
            rows.append(Enquiry(
                name=(row.get("name") or "there").strip() or "there",
                email=email,
                phone=phone,
                property_ref=prop,
                message=(row.get("message") or "").strip(),
                received_at=parse_time(row.get("received_at", "")),
            ))
    return rows


def score(enquiry: Enquiry, now: datetime) -> int:
    text = enquiry.message.lower()
    points = 10
    points += 25 * sum(word in text for word in HOT_WORDS)
    points += 10 * sum(word in text for word in WARM_WORDS)
    if enquiry.phone:
        points += 10
    if enquiry.property_ref:
        points += 10
    age_hours = max(0.0, (now - enquiry.received_at).total_seconds() / 3600)
    if age_hours <= 1:
        points += 20
    elif age_hours <= 24:
        points += 10
    return min(points, 100)


def band(points: int) -> str:
    return "hot" if points >= 60 else "warm" if points >= 35 else "cold"


def next_touch(points: int, now: datetime) -> datetime:
    hours = 1 if points >= 60 else 24 if points >= 35 else 96
    return now + timedelta(hours=hours)


def draft(enquiry: Enquiry) -> str:
    prop = f" about {enquiry.property_ref}" if enquiry.property_ref else ""
    return (f"Hi {enquiry.name}, thanks for your enquiry{prop}. "
            "Would you like us to arrange a viewing, or send more details first?")


def build_plan(enquiries: list[Enquiry], now: datetime | None = None) -> list[dict[str, str]]:
    now = now or datetime.now(timezone.utc)
    plan = []
    for enquiry in sorted(enquiries, key=lambda item: score(item, now), reverse=True):
        points = score(enquiry, now)
        plan.append({
            "name": enquiry.name,
            "email": enquiry.email,
            "phone": enquiry.phone,
            "property_ref": enquiry.property_ref,
            "score": str(points),
            "band": band(points),
            "next_touch_utc": next_touch(points, now).isoformat(),
            "draft_message": draft(enquiry),
        })
    return plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a reviewed follow-up plan from enquiry CSV.")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("followup-plan.csv"))
    args = parser.parse_args(argv)
    plan = build_plan(load_enquiries(args.input))
    fields = ["name", "email", "phone", "property_ref", "score", "band", "next_touch_utc", "draft_message"]
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(plan)
    print(f"Wrote {len(plan)} follow-ups to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
