# Giovanny Marchena (16641485), Mees van Tol (15822311)
# pyics viewer for a single match

"""Watch one match in a window, using the pyics framework from the CA labs.

pick two strategies and a round count, then Reset and Step or Run. each round is
a column: top row player A, bottom row player B, filled = cooperate. the payoff
values are editable too, so you can see how changing the game changes the match.
"""

import numpy as np

from pyics.model import Model  # GUI imported later, only when launching
from strategies import STRATEGIES, C, D


class PDModel(Model):
    """One iterated prisoner's dilemma match, step by step."""

    def __init__(self):
        Model.__init__(self)
        # the two players and how many rounds (editable in the GUI)
        self.make_param('strategy_a', 'tit_for_tat')
        self.make_param('strategy_b', 'always_defect')
        self.make_param('rounds', 50)
        # payoff values, so you can experiment with the game itself
        self.make_param('both_cooperate', 3)   # reward
        self.make_param('i_defect_alone', 5)    # temptation
        self.make_param('both_defect', 1)       # punishment
        self.make_param('i_cooperate_alone', 0)  # sucker
        self.reset()

    def reset(self):
        # look the names up, fall back to tit_for_tat if one is misspelled
        self.fn_a = STRATEGIES.get(self.strategy_a, STRATEGIES['tit_for_tat'])
        self.fn_b = STRATEGIES.get(self.strategy_b, STRATEGIES['tit_for_tat'])
        # build the payoff table from the current parameters
        self.payoff = {
            (C, C): self.both_cooperate,
            (C, D): self.i_cooperate_alone,
            (D, C): self.i_defect_alone,
            (D, D): self.both_defect,
        }
        self.a_moves = []
        self.b_moves = []
        self.score_a = 0
        self.score_b = 0
        self.t = 0

    def step(self):
        # stop once all rounds are played
        if self.t >= self.rounds:
            return True
        move_a = self.fn_a(self.a_moves, self.b_moves)
        move_b = self.fn_b(self.b_moves, self.a_moves)
        self.score_a += self.payoff[(move_a, move_b)]
        self.score_b += self.payoff[(move_b, move_a)]
        self.a_moves.append(move_a)
        self.b_moves.append(move_b)
        self.t += 1

    def draw(self):
        # pyplot imported here (pyics sets the backend first)
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap

        # two rows, 1 = cooperate (green), 0 = defect (red). This works for
        # any pair of strategies: the grid only ever depends on the recorded
        # move history, never on which strategy produced it.
        row_a = [1 if m == C else 0 for m in self.a_moves]
        row_b = [1 if m == C else 0 for m in self.b_moves]
        if not row_a:
            row_a, row_b = [0], [0]
        grid = np.array([row_a, row_b])
        n_rounds = grid.shape[1]

        plt.cla()
        ax = plt.gca()
        cmap = ListedColormap(['#d64545', '#2e8b45'])  # 0=red defect, 1=green cooperate
        ax.imshow(grid, aspect='auto', vmin=0, vmax=1, cmap=cmap)

        # thin white gridlines between rounds, so each column reads as one
        # discrete round instead of a blurred strip
        ax.set_xticks(np.arange(-0.5, n_rounds, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, 2, 1), minor=True)
        ax.grid(which='minor', color='white', linewidth=1)
        ax.tick_params(which='minor', length=0)

        step = max(1, n_rounds // 10)
        ax.set_xticks(np.arange(0, n_rounds, step))

        plt.yticks([0, 1], [f'[1] {self.strategy_a}', f'[2] {self.strategy_b}'],
                   fontsize=10, fontweight='bold', color='black')
        plt.xlabel('round number  (green = cooperate, red = defect)')
        plt.title(f'{self.strategy_a} [1]: {self.score_a}   vs   '
                  f'{self.strategy_b} [2]: {self.score_b}')
        plt.tight_layout()


def show_instructions(root, model):
    """Open a small popup with the steps to use the GUI and the defaults."""
    from tkinter import Toplevel, Label, LEFT, W, X
    from tkinter import ttk

    steps = (
        "1. Pick strategy_a and strategy_b from the dropdowns.\n"
        "2. Set rounds and the four payoff values if you want to change them.\n"
        "3. Click 'Apply changes above & reset' (plain Reset ignores the\n"
        "   dropdowns/fields; only this button re-reads them).\n"
        "4. Click Run (or Step Once to go round by round).\n"
        "5. Read the plot: top row = A, bottom row = B, filled = cooperate."
    )
    defaults = (
        f"Defaults: {model.strategy_a} vs {model.strategy_b}, "
        f"{model.rounds} rounds\n"
        f"Payoffs: both_cooperate={model.both_cooperate}  "
        f"i_defect_alone={model.i_defect_alone}  "
        f"both_defect={model.both_defect}  "
        f"i_cooperate_alone={model.i_cooperate_alone}"
    )

    win = Toplevel(root, background='white')
    win.wm_title("How to use this GUI")
    win.resizable(False, False)
    Label(win, text=steps, justify=LEFT, anchor=W, background='white',
          foreground='black', padx=12, pady=12).pack(fill=X)
    Label(win, text=defaults, justify=LEFT, anchor=W, background='white',
          foreground='black', padx=12).pack(fill=X, pady=(0, 12))
    ttk.Button(win, text="Got it", command=win.destroy,
               style='White.TButton').pack(pady=(0, 12))


if __name__ == '__main__':
    sim = PDModel()
    from pyics import GUI
    strategy_names = sorted(STRATEGIES)
    cx = GUI(sim, param_choices={
        'strategy_a': strategy_names,
        'strategy_b': strategy_names,
    })
    show_instructions(cx.rootWindow, sim)
    cx.start()
