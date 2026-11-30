# Giovanny Marchena (16641485), Mees van Tol (15822311)
# experiment plots for the report

"""Generate the experiment plots. Run: python experiments.py
Saves figures to figures/.
  1. tournament ranking (200 rounds, standard payoffs)
  2. effect of the number of rounds
  3. effect of the temptation payoff
"""

import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from strategies import STRATEGIES, C, D
from genetic import evolve as ga_evolve, as_function as ga_as_function

SEED = 0

# the GA-evolved strategy, computed once from the actual genetic.py so the
# figures always reflect whatever the GA currently produces, not a frozen
# snapshot from some past run.
_evolved_cache = {}


def get_evolved():
    if "fn" not in _evolved_cache:
        best, _ = ga_evolve(seed=SEED)
        _evolved_cache["fn"] = ga_as_function(best)
    return _evolved_cache["fn"]


def field():
    f = dict(STRATEGIES)
    f["evolved"] = get_evolved()
    return f


def match(a, b, rounds, payoff):
    ha, hb, sa, sb = [], [], 0, 0
    for _ in range(rounds):
        ma, mb = a(ha, hb), b(hb, ha)
        sa += payoff[(ma, mb)]
        sb += payoff[(mb, ma)]
        ha.append(ma); hb.append(mb)
    return sa, sb


def tournament(strats, rounds, payoff):
    totals = {n: 0 for n in strats}
    names = list(strats)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            sa, sb = match(strats[a], strats[b], rounds, payoff)
            totals[a] += sa; totals[b] += sb
    return totals


STD = {(C, C): 3, (C, D): 0, (D, C): 5, (D, D): 1}


def plot_ranking():
    random.seed(SEED)
    totals = tournament(field(), 200, STD)
    order = sorted(totals, key=totals.get)
    plt.figure(figsize=(8, 5))
    plt.barh(order, [totals[n] for n in order])
    plt.xlabel("total payoff over the tournament (200 rounds per match)")
    plt.title("Tournament ranking of all strategies")
    plt.tight_layout()
    plt.savefig("figures/ranking.png", dpi=110)
    plt.close()


def plot_rounds():
    watch = ["tit_for_tat", "always_defect", "forgiving_tft", "grudge", "evolved"]
    round_counts = [1, 2, 5, 10, 20, 50, 100, 200]
    series = {n: [] for n in watch}
    for r in round_counts:
        random.seed(SEED)
        totals = tournament(field(), r, STD)
        n_opponents = len(field()) - 1
        for n in watch:
            series[n].append(totals[n] / (r * n_opponents))
    plt.figure(figsize=(8, 5))
    for n in watch:
        plt.plot(round_counts, series[n], marker="o", label=n)
    plt.xlabel("number of rounds per match")
    plt.ylabel("average payoff per round")
    plt.title("Effect of the number of reencounters")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("figures/effect_of_rounds.png", dpi=110)
    plt.close()


def plot_payoff():
    watch = ["tit_for_tat", "always_defect", "forgiving_tft", "evolved"]
    temptations = [3, 4, 5, 6, 7]
    series = {n: [] for n in watch}
    for t in temptations:
        payoff = {(C, C): 3, (C, D): 0, (D, C): t, (D, D): 1}
        random.seed(SEED)
        totals = tournament(field(), 200, payoff)
        for n in watch:
            series[n].append(totals[n])
    plt.figure(figsize=(8, 5))
    for n in watch:
        plt.plot(temptations, series[n], marker="o", label=n)
    plt.xlabel("temptation payoff T (points for defecting on a cooperator)")
    plt.ylabel("total payoff over the tournament")
    plt.title("Effect of a more tempting payoff table")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("figures/effect_of_payoff.png", dpi=110)
    plt.close()


if __name__ == "__main__":
    os.makedirs("figures", exist_ok=True)
    plot_ranking()
    plot_rounds()
    plot_payoff()
    print("saved: figures/ranking.png, figures/effect_of_rounds.png, figures/effect_of_payoff.png")
