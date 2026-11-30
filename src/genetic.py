# Giovanny Marchena (16641485), Mees van Tol (15822311)
# genetic algorithm for the tournament

"""Genetic algorithm that evolves a memory-1 strategy.

chromosome = [first move, reply to CC, CD, DC, DD].
fitness = total score against the strategies in STRATEGIES.
"""

import random

from strategies import STRATEGIES
from game import play_match
from itertools import product

C, D = "C", "D"

MOVES = [C, D]

# the four situations a memory-1 strategy must answer, in a fixed order.
# a chromosome's genes 1..4 line up with these.
KEYS = [
    (me, opp)
    for me in product(MOVES, repeat=2)
    for opp in product(MOVES, repeat=2)
]


def random_chromosome():
    return [random.choice([C, D]) for _ in range(1 + len(KEYS))]


def as_function(chrom):
    """Turn a chromosome into a strategy function the tournament can play."""
    first = chrom[0]
    table = dict(zip(KEYS, chrom[1:]))

    def strat(me, opp):
        if len(opp) < 2:
            return first

        my_history = tuple(me[-2:])
        opp_history = tuple(opp[-2:])

        return table[(my_history, opp_history)]

    return strat


def fitness(chrom, opponents, rounds=200):
    """How good a strategy is: its total score against every opponent."""
    me = as_function(chrom)
    return sum(play_match(me, opp, rounds)[0] for opp in opponents)


def crossover(parent1, parent2):
    # one-point crossover
    cut = random.randint(1, len(parent1) - 1)
    return parent1[:cut] + parent2[cut:]


def mutate(chrom, rate=0.1):
    # flip genes at random
    return [(D if g == C else C) if random.random() < rate else g for g in chrom]


def evolve(generations=100, pop_size=50, rounds=200, seed=0, patience=10,
           tolerance=0.002):
    """Run the GA. Returns the best strategy found and the best-score history.

    Stops early (convergence) once the best-ever fitness has not improved by
    more than `tolerance` (as a fraction of itself) for `patience`
    consecutive generations, instead of always running the full
    `generations` count. A tolerance is used, not a strict "no improvement",
    because one opponent (`probabilistic`) is random, so even the exact same
    elite genome's fitness jitters a little from generation to generation.
    """
    random.seed(seed)
    opponents = list(STRATEGIES.values())

    population = [random_chromosome() for _ in range(pop_size)]
    history = []
    stall = 0
    best_ever = float("-inf")

    for _ in range(generations):
        ranked = sorted(population, key=lambda c: fitness(c, opponents, rounds),
                        reverse=True)
        best = ranked[0]
        best_fitness = fitness(best, opponents, rounds)
        history.append(best_fitness)

        # tolerance, not a strict "> best_ever": the "probabilistic" opponent
        # is random, so even the same elite genome's score jitters a little
        # each generation, and a strict check would basically never trigger.
        if best_fitness > best_ever * (1 + tolerance):
            best_ever = best_fitness
            stall = 0
        else:
            stall += 1
        if stall >= patience:
            break

        parents = ranked[:pop_size * 3 // 10]

        # keep best (elitism), breed the rest
        new_population = [best]
        while len(new_population) < pop_size:
            p1, p2 = random.sample(parents, 2)
            child = mutate(crossover(p1, p2))
            new_population.append(child)
        population = new_population

    return best, history


def save_plot(history, path="figures/ga_fitness.png"):
    # best fitness per generation, saved as a figure for the report
    import os
    import matplotlib
    matplotlib.use("Agg")                   # no window, just save a file
    import matplotlib.pyplot as plt
    os.makedirs(os.path.dirname(path), exist_ok=True)
    plt.figure()
    plt.plot(range(1, len(history) + 1), history, marker="o",
             label="best strategy in the population")
    plt.xlabel("generation number")
    plt.ylabel("fitness = total payoff against the whole field")
    plt.title("Genetic algorithm: best strategy fitness per generation")
    plt.legend()                 # label the line so the plot is self-explaining
    plt.grid(True, alpha=0.3)    # light grid so values are easy to read
    plt.tight_layout()
    plt.savefig(path)
    print("saved plot to", path)


if __name__ == "__main__":
    best, history = evolve()

    first = best[0]
    table = dict(zip(KEYS, best[1:]))
    print("best evolved strategy")
    print("  first move:", first)
    for k in KEYS:
        print(f"  after {k} -> {table[k]}")
    print("fitness went:", history)
    print(f"stopped after {len(history)} generations (converged or hit the cap)")

    try:
        save_plot(history)
    except Exception as e:
        print("(skipped plot:", e, ")")
