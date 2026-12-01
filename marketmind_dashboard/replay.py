"""Read the checked-in NBA-001 observation for the dashboard preview."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
from urllib.parse import urlsplit


MONTH_CODES = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")

DEFAULT_SNAPSHOT = (
    Path(__file__).resolve().parents[1]
    / "docs/examples/nba-kalshi-pregame-2026-12-01.json"
)


class ReplayError(ValueError):
    """The saved matchup cannot be replayed."""


@dataclass(frozen=True)
class Source:
    url: str
    observed_at: datetime


@dataclass(frozen=True)
class Team:
    code: str
    city: str
    name: str

    @property
    def label(self) -> str:
        return f"{self.city} {self.name}"


@dataclass(frozen=True)
class Quote:
    ticker: str
    ask_cents: Decimal


@dataclass(frozen=True)
class Replay:
    game_date: date
    tipoff: datetime
    away: Team
    home: Team
    nba_source: Source
    market_source: Source | None
    quotes: dict[str, Quote]

    @property
    def label(self) -> str:
        return f"{self.away.label} at {self.home.label}"


def _text(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return value.strip()


def _timestamp(value: object) -> datetime:
    stamp = datetime.fromisoformat(_text(value))
    if stamp.utcoffset() is None:
        raise ValueError("Timestamp needs a timezone")
    return stamp


def _source(record: dict) -> Source:
    url = _text(record["source_url"])
    target = urlsplit(url)
    if target.scheme != "https" or not target.hostname:
        raise ValueError("Expected an HTTPS source")
    return Source(url, _timestamp(record["observed_at"]))


def _team(record: dict) -> Team:
    return Team(_text(record["teamTricode"]), _text(record["teamCity"]), _text(record["teamName"]))


def _market_quotes(
    record: dict, teams: tuple[Team, Team], game_date: date, tipoff: datetime
) -> tuple[Source | None, dict[str, Quote]]:
    try:
        source = _source(record)
        event = _text(record["event"]["event_ticker"])
        markets = record["markets"]
    except (KeyError, TypeError, ValueError):
        return None, {}

    if source.observed_at >= tipoff or not isinstance(markets, list):
        return None, {}

    # The fixture is an already-matched NBA-001 observation. The live
    # cross-source matchup rules belong to NBA-002.
    away, home = teams
    month = MONTH_CODES[game_date.month - 1]
    day_code = f"{game_date.year % 100:02d}{month}{game_date.day:02d}"
    if event != f"KXNBAGAME-{day_code}{away.code}{home.code}":
        return None, {}

    quotes = {}
    for team in teams:
        ticker = f"{event}-{team.code}"
        matches = [
            market for market in markets
            if isinstance(market, dict) and market.get("ticker") == ticker
        ]
        if len(matches) != 1:
            continue
        market = matches[0]
        if market.get("event_ticker") != event or market.get("yes_sub_title") != team.city:
            continue
        try:
            ask = Decimal(_text(market.get("yes_ask_dollars")))
        except (InvalidOperation, ValueError):
            continue
        if ask.is_finite() and 0 < ask <= 1:
            quotes[team.code] = Quote(ticker, ask * 100)

    return source, quotes


def load_replay(path: Path) -> Replay:
    try:
        snapshot = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReplayError("The saved replay could not be read. Check that the snapshot is present and valid JSON.") from exc

    try:
        scoreboard = snapshot["nba_scoreboard"]
        game = scoreboard["game"]
        game_date = date.fromisoformat(_text(scoreboard["game_date"]))
        tipoff = _timestamp(game["gameTimeUTC"])
        nba_source = _source(scoreboard)
        away, home = _team(game["awayTeam"]), _team(game["homeTeam"])
        if away.code == home.code or game["gameStatus"] != 1 or nba_source.observed_at >= tipoff:
            raise ValueError("Expected a pregame NBA observation with two distinct teams")
    except (KeyError, TypeError, ValueError) as exc:
        raise ReplayError("The saved replay is missing valid pregame NBA matchup data.") from exc

    market_source, quotes = _market_quotes(
        snapshot.get("kalshi_event"), (away, home), game_date, tipoff
    )
    return Replay(game_date, tipoff, away, home, nba_source, market_source, quotes)
