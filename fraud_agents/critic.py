"""The Critic: checks a report against the evidence and says what to redo.

It is rules, not a model. Its job is to catch reports the evidence does not support, and an
LLM judging another LLM's report would share its blind spots (ADR 0002). Each rule names the
evidence it relies on, so a rejection is specific enough for the Reporter to act on.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any

from fraud_agents.schema import Check, Critique, Evidence, FraudType, Report

MIN_MICRO_CHARGES = 3  # card testing: at least this many charges <= 10 BRL in 5 minutes
HIGH_AMOUNT_RATIO = 3.0  # high amount: at least 3x the card's 95th-percentile purchase
HIGH_AMOUNT_FLOOR = 2000.0  # ...and at least this many BRL

REQUIRED_CHECKS: dict[str, tuple[Check, ...]] = {
    "card_testing": ("recent_activity",),
    "high_amount": ("card_profile",),
    "impossible_travel": ("card_profile", "model_score"),
}
ALWAYS_REQUIRED: tuple[Check, ...] = ("card_profile", "model_score")


def signals(evidence: list[Evidence]) -> dict[str, Any]:
    """Pattern signals computed from the evidence data (not from the model's words)."""
    by_check = {e.check: e.data for e in evidence}
    alert = by_check.get("alert", {})
    profile = by_check.get("card_profile")
    recent = by_check.get("recent_activity")
    out: dict[str, Any] = {"checks": set(by_check)}
    if recent is not None:
        out["micro_burst"] = recent["micro_charges"] >= MIN_MICRO_CHARGES
    if profile is not None:
        p95 = profile.get("p95_amount")
        amount = alert.get("amount", 0.0)
        out["high_amount"] = bool(
            p95 and amount >= HIGH_AMOUNT_RATIO * p95 and amount >= HIGH_AMOUNT_FLOOR
        )
        home = profile.get("home_city")
        out["away_from_home"] = bool(home) and alert.get("city") != home
    if "model_score" in by_check:
        out["model_flagged"] = by_check["model_score"]["flagged"]
    return out


def _why(pattern: FraudType, sig: dict[str, Any]) -> str:
    return {
        "card_testing": "a burst of micro-charges just before it",
        "high_amount": "an amount far above anything this card usually spends",
        "impossible_travel": "a purchase outside the home city that the fraud model flags",
    }.get(pattern, "")


def supported_patterns(sig: dict[str, Any]) -> list[FraudType]:
    """Patterns the evidence supports on its own, strongest first."""
    out: list[FraudType] = []
    if sig.get("micro_burst"):
        out.append("card_testing")
    if sig.get("high_amount"):
        out.append("high_amount")
    if sig.get("away_from_home") and sig.get("model_flagged"):
        out.append("impossible_travel")
    return out


# What a summary can claim, and the signal that must back the claim. A claim inside a negation
# ("no micro-charges", "not flagged") is not a claim. Patterns are on the summary's words; the
# signals come from the evidence data.
CLAIMS: dict[str, tuple[str, str]] = {
    "micro_burst": (r"micro[- ]?charges?|card[- ]testing|small test (?:charges|purchases)",
                    "a burst of micro-charges"),
    "high_amount": (r"several times (?:above|higher|the)|far above|extreme amount"
                    r"|(?:high|large|unusual) amount", "an extreme amount"),
    "away_from_home": (r"outside (?:the|its|the card's) home city|away from (?:the )?home"
                       r"|far from (?:the|its) home", "a purchase away from home"),
    "model_flagged": (r"\bmodel (?:flags|flagged)\b|\bflagged by the (?:fraud )?model\b",
                      "a purchase the fraud model flagged"),
}  # fmt: skip
# "no evidence of a micro-charge burst, an extreme amount, or a flagged purchase away from home"
# negates the whole list, up to the end of the sentence or a "but".
NEGATION = re.compile(
    r"\b(?:no|not|none|without|zero|0|neither|nor)\b(?:(?!\b(?:but|however)\b)[^.;]){0,90}$",
    re.IGNORECASE,
)
NUMBER = re.compile(r"(?<![\w.])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
EVIDENCE_ID = re.compile(r"\[?\b(E\d+)\b\]?")
DATETIME = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?)?|\b\d{1,2}:\d{2}\b")
IDENTIFIER = re.compile(r"\b\w*[A-Za-z_]\w*\d\w*\b|\b\d+[A-Za-z_]\w*\b")


def _claims(summary: str) -> set[str]:
    """Which signals the summary asserts, ignoring negated mentions."""
    out = set()
    for signal, (pattern, _) in CLAIMS.items():
        for m in re.finditer(pattern, summary, re.IGNORECASE):
            if not NEGATION.search(summary[: m.start()]):
                out.add(signal)
    return out


def _numbers(text: str) -> list[tuple[str, Decimal, int]]:
    text = re.sub(r"(\d)x\b", r"\1 x", text)  # "4.92x the 95th percentile" is the number 4.92
    text = IDENTIFIER.sub(" ", DATETIME.sub(" ", EVIDENCE_ID.sub(" ", text)))
    out = []
    for m in NUMBER.finditer(text):
        digits = m.group(0).replace(",", "")
        decimals = len(digits.split(".")[1]) if "." in digits else 0
        try:
            out.append((m.group(0), Decimal(digits), decimals))
        except InvalidOperation:
            continue
    return out


def _evidence_values(evidence: list[Evidence]) -> list[Decimal]:
    # The rule thresholds count as sources: the Critic itself tells the Reporter about them.
    values = [Decimal(repr(x)) for x in (MIN_MICRO_CHARGES, HIGH_AMOUNT_RATIO, HIGH_AMOUNT_FLOOR)]
    for e in evidence:
        values += [v for _, v, _ in _numbers(e.fact)]
        for v in e.data.values():
            if isinstance(v, int | float) and not isinstance(v, bool):
                values.append(Decimal(repr(v)))
    return values


def summary_problems(summary: str, evidence: list[Evidence], sig: dict[str, Any]) -> list[str]:
    """The summary must say what the evidence says (eval run 2, case c18: an approved report's
    summary cited micro-charges that E3 rules out, and a 2,000 km trip E4 puts at 1,894 km)."""
    problems = []
    ids = {e.id for e in evidence}
    unknown = sorted({i for i in EVIDENCE_ID.findall(summary) if i not in ids})
    if unknown:
        problems.append(f"The summary cites evidence that does not exist: {', '.join(unknown)}.")
    for signal in sorted(_claims(summary)):
        if sig.get(signal) is False:
            problems.append(f"The summary claims {CLAIMS[signal][1]}, but the evidence does not "
                            "show that; describe only what the evidence shows.")  # fmt: skip
    values = _evidence_values(evidence)
    wrong = []
    for text, value, decimals in _numbers(summary):
        if decimals == 0 and value <= 10:
            continue  # "5 purchases", "3x": too ambiguous to check
        step = Decimal(1).scaleb(-decimals)
        if not any(abs(v - value) < step or abs(v * 100 - value) < step for v in values):
            wrong.append(text)
    if wrong:
        problems.append(f"The summary uses numbers that are in no evidence: {', '.join(wrong)}; "
                        "copy them from the evidence.")  # fmt: skip
    return problems


def critique(report: Report, evidence: list[Evidence]) -> Critique:
    ids = {e.id: e for e in evidence}
    sig = signals(evidence)
    problems: list[str] = []
    missing: list[Check] = []

    unknown = [i for i in report.evidence_ids if i not in ids]
    if unknown:
        problems.append(f"Cited evidence that does not exist: {', '.join(unknown)}.")
    if not [i for i in report.evidence_ids if i in ids]:
        problems.append("The report cites no evidence; cite the evidence ids that support it.")

    if report.verdict == "legitimate" and report.fraud_type != "none":
        problems.append("A legitimate verdict must have fraud_type 'none'.")
    if report.verdict == "fraud" and report.fraud_type == "none":
        problems.append("A fraud verdict must name the pattern (fraud_type).")

    for check in REQUIRED_CHECKS.get(report.fraud_type, ()):
        if check not in sig["checks"]:
            missing.append(check)
    if report.fraud_type == "card_testing" and sig.get("micro_burst") is False:
        problems.append(
            f"card_testing needs at least {MIN_MICRO_CHARGES} micro-charges in the previous 5 "
            "minutes; the recent-activity evidence does not show that."
        )
    if report.fraud_type == "high_amount" and sig.get("high_amount") is False:
        problems.append(
            f"high_amount needs an amount of at least {HIGH_AMOUNT_RATIO:g}x the card's "
            f"95th-percentile purchase and {HIGH_AMOUNT_FLOOR:,.0f} BRL; the profile evidence "
            "does not show that."
        )
    if report.fraud_type == "impossible_travel" and sig.get("away_from_home") is False:
        problems.append("impossible_travel needs the purchase to be outside the home city.")
    if (report.fraud_type == "impossible_travel" and sig.get("away_from_home")
            and sig.get("model_flagged") is False):  # fmt: skip
        # In this data many legitimate purchases are in another city; being away is not enough
        # (eval run 1, case c28).
        problems.append("The purchase is outside the home city, but the fraud model does not "
                        "flag it, so nothing makes the travel implausible.")  # fmt: skip

    # A legitimate verdict cannot ignore a pattern the evidence clearly shows.
    if report.verdict == "legitimate":
        if sig.get("micro_burst"):
            problems.append("The recent activity shows a burst of micro-charges (card testing).")
        if sig.get("high_amount"):
            problems.append("The amount is far above anything this card usually spends.")
    # The strongest signal wins: a burst of micro-charges is card testing even when the city
    # is also unusual.
    if report.fraud_type in {"impossible_travel", "high_amount"} and sig.get("micro_burst"):
        problems.append("The micro-charge burst points to card_testing, not "
                        f"{report.fraud_type}.")  # fmt: skip

    wording = summary_problems(report.summary, evidence, sig)
    if wording and not problems:
        # Eval run 2 approved 12 of 30 reports whose summary misstated the evidence. When only
        # the wording is wrong, say so, so the Reporter fixes the text, not the verdict.
        wording.append("The verdict and fraud_type are supported: keep them and rewrite only the "
                       "summary.")  # fmt: skip
    problems += wording

    for check in ALWAYS_REQUIRED:  # no verdict without the card's normal behaviour and the model
        if check not in sig["checks"]:
            missing.append(check)

    # When the claimed pattern fails but the evidence supports another, name it: in eval run 5 (150
    # cases) the reporter answered high_amount three times on 11 impossible-travel cases whose
    # evidence showed a flagged purchase hundreds of km from the last one, because each rejection
    # said only what was wrong, never what the evidence did show.
    supported = supported_patterns(sig)
    if (report.verdict == "fraud" and problems and not missing and supported
            and report.fraud_type not in supported):  # fmt: skip
        problems.append(
            f"The evidence supports {' and '.join(supported)} ({_why(supported[0], sig)}); "
            "report that pattern unless the evidence rules it out."
        )

    # When the claimed pattern fails and the evidence supports none, say so: in eval run 1 the
    # reporter kept swapping one unsupported pattern for another until it ran out of rounds.
    if report.verdict == "fraud" and problems and not missing and not supported_patterns(sig):
        problems.append(
            "No evidence supports any fraud pattern (no micro-charge burst, no "
            "extreme amount, no flagged purchase away from home). Unless you can "
            "cite evidence for one, the verdict is legitimate with fraud_type none."
        )
    return Critique(approved=not problems and not missing, problems=problems,
                    missing_checks=sorted(set(missing)))  # fmt: skip
