"""Pick the 150 evaluation cases from the fraud model's test period and write cases/cases.json.

Only the last 20% of the timeline is used (the period the fraud model never trained on). The
mix is fixed and includes hard cases on purpose:

    high_amount 40 · card_testing 40 (10 of them the first charge of a burst, before any pattern
    is visible) · impossible_travel 35 · legitimate 35 (15 of them outside the home city)

Cases c01 to c30 are the original 30 (runs 1 to 3 used only those), drawn exactly as before;
c31 to c150 are drawn from the rows left over in each group, in the same proportions.

    python scripts/build_cases.py data/transactions.parquet
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 7


def main() -> None:
    df = pd.read_parquet(
        sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "transactions.parquet"
    )
    df["ts"] = pd.to_datetime(df["timestamp"], utc=True, format="ISO8601")
    df = df.sort_values("ts", kind="stable").reset_index(drop=True)
    cutoff = df["ts"].iloc[int(len(df) * 0.8)]
    home = json.loads((ROOT / "data" / "card_home_city.json").read_text(encoding="utf-8"))
    df["home"] = df["card_id"].map(home)

    # Position of each card-testing charge inside its burst (consecutive charges on one card).
    df = df.sort_values(["card_id", "ts"], kind="stable")
    prev_ct = df.groupby("card_id")["fraud_type"].shift(1).eq("card_testing")
    gap = df.groupby("card_id")["ts"].diff().dt.total_seconds().fillna(1e9)
    start = (df["fraud_type"] == "card_testing") & ~(prev_ct & (gap < 300))
    df["burst_id"] = start.cumsum().where(df["fraud_type"] == "card_testing")
    df["burst_pos"] = df.groupby("burst_id").cumcount().where(df["fraud_type"] == "card_testing")
    df = df.sort_values("ts", kind="stable")
    test = df[df["ts"] >= cutoff]

    def rows_of(rows: pd.DataFrame, label: str, difficulty: str) -> list[dict]:
        # Card + timestamp, not transaction_id: the generator draws ids with uuid4(), which the
        # seed does not control, so ids change on every rebuild while everything else repeats.
        return [{"card_id": r.card_id, "timestamp": r.ts.isoformat(), "expected_verdict":
                 "legitimate" if label == "none" else "fraud", "expected_type": label,
                 "difficulty": difficulty} for r in rows.itertuples()]  # fmt: skip

    groups = [  # (rows, label, difficulty, original count, total count)
        (test[test["fraud_type"] == "high_amount"], "high_amount", "normal", 8, 40),
        (test[(test["fraud_type"] == "card_testing") & (test["burst_pos"] >= 3)],
         "card_testing", "normal", 6, 30),
        (test[(test["fraud_type"] == "card_testing") & (test["burst_pos"] == 0)],
         "card_testing", "hard: first charge of a burst", 2, 10),
        (test[test["fraud_type"] == "impossible_travel"], "impossible_travel", "normal", 7, 35),
        (test[~test["is_fraud"] & (test["city"] == test["home"])], "none", "normal", 4, 20),
        (test[~test["is_fraud"] & (test["city"] != test["home"])], "none",
         "hard: legitimate purchase outside the home city", 3, 15),
    ]  # fmt: skip
    original: list[dict] = []
    added: list[dict] = []
    for frame, label, difficulty, n_original, n_total in groups:
        first = frame.sample(n_original, random_state=SEED)
        more = frame.drop(first.index).sample(n_total - n_original, random_state=SEED)
        original += rows_of(first, label, difficulty)
        added += rows_of(more, label, difficulty)
    cases = original + added
    for i, c in enumerate(cases, 1):
        c["id"] = f"c{i:02d}"
    out = ROOT / "cases" / "cases.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps([{"id": c.pop("id"), **c} for c in cases], indent=1) + "\n",
                   encoding="utf-8")  # fmt: skip
    print(f"{len(cases)} cases from the test period (after {cutoff}) -> {out}")


if __name__ == "__main__":
    main()
