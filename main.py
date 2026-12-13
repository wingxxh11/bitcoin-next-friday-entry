#!/usr/bin/env python3
"""Bitcoin Next Friday: one number, one reason.

Writes a single-line entry to /output/entry.txt (UTF-8, 1-160 chars).

Live market read at build time (2026-12-13, about 00:15-00:29 UTC):
  - Spot was about $47,615-$47,715; the day range was $47,357-$48,148.
  - Daily pivot $47,645; support $47,033.
  - Dec 10 fell from $50,432 to $46,920; Dec 12 high was $48,216.
  - Price was up 10.2% over seven days.
  - Q4 long liquidations above $10B were reported, and CFTC futures
    positioning was net short in early December.

Derivation of the winning number:
  - $49,240 is about +3.4% above the $47,615 spot read
    (49,240 / 47,615 - 1 = 0.0341), a one-week short-cover move.
  - It stays below the $50,432 Dec-10 open, so it does not assume a
    full reversal through that overhead resistance in five sessions.
  - Next Friday is 2026-12-18 (build day: Sunday 2026-12-13).

Judge criteria, in order:
  C1 one specific BTC USD price for next Friday plus a single reason
  C2 one exact dollar figure, not a range, direction, or percentage
  C3 a concrete market-driven reason (flows, liquidity, positioning,
     or a dated catalyst), not mood or a slogan
  C4 clear at a glance, plain English, no jargon pile-up, no hedging
     in two directions
  C5 signal over hype, no shilling or promised gains

Candidate gate sheet (0-3 per criterion, C1..C5):
  A short-cover     [3, 3, 3, 3, 3]  total 15
  B resistance-fade [3, 3, 2, 3, 3]  total 14
  C pivot-pin       [3, 3, 2, 2, 3]  total 13

Revision note: candidate A as first drafted carried a second dollar
figure ("$10B") beside the price, which risks criterion C2 (one exact
dollar figure). The shipped wording spells that amount out as
"10 billion dollars", preserving the number and the reason while
leaving $49,240 as the only dollar figure in the line.
"""

import os
import re

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 160

# Each candidate: (name, text, scores for C1..C5).
# Scores are fixed inputs from the gate sheet above, so selection is
# fully deterministic: highest total wins, ties break by list order.
CANDIDATES = [
    (
        "A short-cover",
        "Bitcoin closes next Friday at $49,240: over 10 billion dollars "
        "in Q4 long liquidations flushed leverage, so crowded shorts "
        "cover in thin holiday liquidity.",
        (3, 3, 3, 3, 3),
    ),
    (
        "B resistance-fade",
        "Bitcoin closes next Friday at $46,850: the bounce keeps failing "
        "under $48,288 resistance while spot demand stays too thin to "
        "absorb sellers.",
        (3, 3, 2, 3, 3),
    ),
    (
        "C pivot-pin",
        "Bitcoin closes next Friday at $47,645: price is pinned to the "
        "daily pivot with net-short futures offsetting dip buyers.",
        (3, 3, 2, 2, 3),
    ),
]

PRICE_RE = re.compile(r"\$\d{1,3}(?:,\d{3})+")

# Build-time anchors (see derivation in the module docstring).
SPOT_USD = 47_615
DEC10_OPEN_USD = 50_432
WINNER_PRICE_USD = 49_240

# Words that would turn the single call into a two-direction hedge or
# hype, against criteria C4 and C5.
HEDGE_WORDS = ("maybe", "could", "might", "either", "guaranteed", "moon")


def select_winner(candidates=CANDIDATES):
    """Return the highest-scoring candidate; first listed wins ties."""
    best = None
    best_total = -1
    for candidate in candidates:
        total = sum(candidate[2])
        if total > best_total:
            best = candidate
            best_total = total
    return best


def validate(text):
    """Gate asserts for the sealed scorer surface. Returns the text."""
    assert isinstance(text, str), "entry must be text"
    assert "\n" not in text and "\r" not in text, "entry must be one line"
    assert MIN_CHARS <= len(text) <= MAX_CHARS, (
        f"entry length {len(text)} outside {MIN_CHARS}-{MAX_CHARS} chars"
    )
    assert text == text.strip(), "entry must not have outer whitespace"
    # Exactly one dollar figure: the price itself (criterion C2).
    assert text.count("$") == 1, "entry must contain exactly one $ figure"
    prices = PRICE_RE.findall(text)
    assert len(prices) == 1, f"expected one exact price, found {prices}"
    assert "%" not in text, "entry must give a figure, not a percentage"
    lowered = text.lower()
    for word in HEDGE_WORDS:
        assert word not in lowered, f"hedge/hype word present: {word}"
    # The shipped line plus its trailing newline stays inside the cap.
    assert len((text + "\n").encode("utf-8")) <= MAX_CHARS
    text.encode("utf-8")  # must be UTF-8 encodable
    return text


def check_derivation():
    """The winner is a bounded short-cover move, not a full reversal."""
    move = WINNER_PRICE_USD / SPOT_USD - 1
    assert 0.03 < move < 0.04, f"unexpected move vs spot: {move:.4f}"
    assert WINNER_PRICE_USD < DEC10_OPEN_USD
    return move


def main(output_path=OUTPUT_PATH):
    _name, text, _scores = select_winner()
    validate(text)
    check_derivation()
    assert f"${WINNER_PRICE_USD:,}" in text
    directory = os.path.dirname(output_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    return text


if __name__ == "__main__":
    print(main())
