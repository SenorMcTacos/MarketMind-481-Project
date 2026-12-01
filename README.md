# MarketMind — NBA Winner Forecasts

CPSC 481 project by Michael Angelo Sainz, Jeremy Pham, and Dustin Demetria.
**Course release target: Tuesday, December 8, 2026.**

MarketMind forecasts NBA game winners before tipoff and compares its estimates
with the corresponding Kalshi winner contract prices. NBA results feed a
Python Elo model. A single Streamlit page shows the forecast, the market price,
and the inputs behind each. The planned demo will replay a saved pregame matchup.

**Status:** Both public data feeds were verified for one real matchup. The
forecast engine and dashboard are still to be built.

- [Current scope and release plan](docs/PROJECT.md)
- [Build queue and handoff](docs/STATUS.md)
- [Verified NBA and Kalshi data sample](docs/tasks/NBA-001.md)
- [Agent instructions](AGENTS.md) and [PM coordination](docs/ORCHESTRATION.md)
- [Evaluation plan](docs/EVALUATION.md)

## Start here

Use Python 3.11+ and run `python3.11 scripts/check_repo.py` from the repository
root to verify the foundation. The public data reads tested for this MVP do not
require API keys. The [development guide](docs/DEVELOPMENT.md) points to the
current build tasks. November's broad Kalshi proposal is retained as history.
