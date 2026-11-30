# Game Theory

Iterated Prisoner's Dilemma tournament: strategies play repeated rounds against each other and accumulate payoffs.

## Structure

- `_archive/` - cloned reference implementation from [Introduction_Computational_Science](https://github.com/Giovanny-HR/Introduction_Computational_Science), kept for reference only, not the active code
  - `game.py` - payoff rules for a single round
  - `strategies.py` - strategy definitions (rule-based and random)
  - `tournament.py` - round-robin tournament runner
  - `main.py` - entry point, defines the strategy pool and runs the tournament
- `src/` - own implementation, this is the active code
  - `game.py`, `strategies.py`, `tournament.py`, `main.py`, `gui.py`
  - `genetic.py` - genetic algorithm that evolves a strategy
  - `experiments.py` - generates the report figures (ranking, effect of rounds/payoffs)
  - `pyics/` - cellular automata/model utilities used by `gui.py`
  - `requirements.txt` - dependencies (numpy, matplotlib)
- `docs/` - notes and write-up

## Run

Own implementation:
```
cd src
pip install -r requirements.txt
python main.py
```

Archived reference implementation (not maintained):
```
cd _archive
python main.py
```
