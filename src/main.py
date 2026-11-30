# Giovanny Marchena (16641485), Mees van Tol (15822311)
# run the tournament and print the ranking

"""Run the tournament and print the ranking."""

from strategies import STRATEGIES
from game import show_match
from tournament import run_tournament

ROUNDS = 200  # the brief uses 200 encounters per pair

totals = run_tournament(STRATEGIES, ROUNDS)

# sort best to worst
ranking = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
n_opponents = len(STRATEGIES) - 1

print("ROUND-ROBIN TOURNAMENT")
print(f"every strategy plays every other once, {ROUNDS} rounds per match "
      f"({n_opponents} opponents each)")
print("score = total points added up across all of that strategy's matches")
print("-" * 60)
print(f"{'place':>5}  {'strategy':<22} {'total score':>12}")
for place, (name, score) in enumerate(ranking, start=1):
    print(f"{place:>5}. {name:<22} {score:>12}")

# example match, printed round by round, so you can see a strategy actually work.
# change the two names to debug any pair you like.
print()
print("EXAMPLE MATCH (first 10 rounds, for debugging one pairing)")
print("C = cooperate, D = defect. 'running score' is the cumulative total "
      "for each side so far.")
print()
show_match(
    STRATEGIES["forgiving_tft"], STRATEGIES["always_defect"],
    "forgiving_tft", "always_defect",
    rounds=10,
)
