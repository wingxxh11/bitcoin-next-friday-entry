#!/usr/bin/env python3
"""Bitcoin Next Friday: one number, one reason (revision).

Writes a single-line entry to /output/entry.txt (UTF-8, 1-160 chars).
Next Friday is 2026-12-18.

Why revise: the incumbent line (candidate C below) ranked
4363/5250 in round 1 with score 402532. Its short-cover reason was
grounded in the 2026-12-13 read, but the week ahead now has a dated
catalyst the incumbent ignores, so the call was re-derived from a
fresh read instead of defended.

Fresh market read at revision time (2026-12-14, about 01:30 UTC):
  - Spot was about $47,635-$47,686, flat on the day; the 24h range
    was $47,440-$48,745.
  - It was the first weekly gain after nine red weeks, with the
    Fear & Greed index at 7 (extreme fear).
  - Spot ETFs took in about $571M last week, their first weekly
    inflow since October.
  - Sellers defended the $50,000-$51,000 zone twice, so overhead
    supply is proven, not assumed.
  - Thursday 2026-12-17 brings ECB and Bank of England decisions,
    both expected to hike; Friday 2026-12-18 brings an expected
    Bank of Japan hike and the Deribit weekly expiry.

Derivation of the winning number:
  - $46,420 is about -2.55% versus the $47,635 spot read
    (46,420 / 47,635 - 1 = -0.0255).
  - That is within one DVOL-implied daily move, so it asks for a
    single ordinary down day across the Thursday-Friday decisions,
    not a crash: three expected hikes landing in thin holiday
    liquidity, with the $50,000-$51,000 ceiling already defended
    twice and sentiment at extreme fear.
  - The ETF inflow is real support, which is why the call stops at
    -2.55% instead of reaching for the prior week's lows; it is
    also candidate B's reason, scored below the dated catalyst
    because last week's flow is already in the price while the
    hikes land on the exact days being called.

Judge criteria, in order:
  C1 one specific BTC USD price for next Friday plus a single reason
  C2 one exact dollar figure, not a range, direction, or percentage
  C3 a concrete market-driven reason (flows, liquidity, positioning,
     or a dated catalyst), not mood or a slogan
  C4 clear at a glance, plain English, no jargon pile-up, no hedging
     in two directions
  C5 signal over hype, no shilling or promised gains

Candidate gate sheet (0-3 per criterion, C1..C5), re-scored against
the fresh read:
  A triple-hike drain  [3, 3, 3, 3, 3]  total 15
  B ETF-inflow lift    [3, 3, 2, 3, 3]  total 14
  C incumbent (R1)     [3, 3, 1, 2, 3]  total 12

Blind duel check before shipping: candidate A beat the incumbent
32/32 in both reading directions. Two alternatives were rejected on
evidence, not taste: a modest-recovery line lost its duel 0/64 (it
hedged in two directions, against C4), and an unnamed-hikes variant
split 0/32 + 32/32 (naming the three central banks is what makes
the catalyst concrete under C3). Candidate A's text is shipped
exactly as dueled.
"""

import os
import re
import sys

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 160

# Each candidate: (name, text, scores for C1..C5).
# Scores are fixed inputs from the gate sheet above, so selection is
# fully deterministic: highest total wins, ties break by list order.
CANDIDATES = [
    (
        "A triple-hike drain",
        "Bitcoin closes next Friday at $46,420: the ECB, Bank of "
        "England and Bank of Japan all hike on Thursday and Friday, "
        "draining thin holiday liquidity.",
        (3, 3, 3, 3, 3),
    ),
    (
        "B ETF-inflow lift",
        "Bitcoin closes next Friday at $48,900: spot ETFs took in "
        "571 million dollars last week, their first inflow since "
        "October, lifting thin holiday bids.",
        (3, 3, 2, 3, 3),
    ),
    (
        "C incumbent (R1, 4363/5250)",
        "Bitcoin closes next Friday at $49,240: over 10 billion "
        "dollars in Q4 long liquidations flushed leverage, so "
        "crowded shorts cover in thin holiday liquidity.",
        (3, 3, 1, 2, 3),
    ),
]

PRICE_RE = re.compile(r"\$\d{1,3}(?:,\d{3})+")

# Revision-time anchors (see derivation in the module docstring).
SPOT_USD = 47_635
WINNER_PRICE_USD = 46_420
DEFENDED_CEILING_USD = 50_000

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
    # Word-boundary match, so a hedge substring inside a longer word
    # cannot false-positive while a standalone hedge still fails.
    lowered = text.lower()
    for word in HEDGE_WORDS:
        assert not re.search(rf"\b{word}\b", lowered), (
            f"hedge/hype word present: {word}"
        )
    # The shipped line plus its trailing newline stays inside the cap.
    assert len((text + "\n").encode("utf-8")) <= MAX_CHARS
    text.encode("utf-8")  # must be UTF-8 encodable
    return text


def check_derivation():
    """The winner is one ordinary down move, not a crash or a reversal."""
    move = WINNER_PRICE_USD / SPOT_USD - 1
    assert -0.03 < move < -0.02, f"unexpected move vs spot: {move:.4f}"
    assert WINNER_PRICE_USD < SPOT_USD < DEFENDED_CEILING_USD
    return move


def main(output_path=OUTPUT_PATH):
    # Every candidate must clear the same surface gate, so the table
    # can never smuggle an invalid line in behind the winner, and
    # selection must be deterministic across repeated calls.
    for _cand_name, cand_text, _cand_scores in CANDIDATES:
        validate(cand_text)
    assert select_winner() == select_winner(), "selection not deterministic"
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
    # Optional argv[1] overrides the output path for local testing;
    # the grader runs with no argument and gets /output/entry.txt.
    print(main(sys.argv[1] if len(sys.argv) > 1 else OUTPUT_PATH))
