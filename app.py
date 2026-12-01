"""Run with `python -m streamlit run app.py` from the repository root."""

from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from marketmind_dashboard import replay


EASTERN = ZoneInfo("America/New_York")


def eastern_time(stamp: datetime) -> str:
    return stamp.astimezone(EASTERN).strftime("%b %d, %Y at %I:%M %p %Z")


def main() -> None:
    st.set_page_config(page_title="MarketMind | NBA Replay", layout="centered")
    st.title("MarketMind")
    st.caption("NBA pregame outlook")

    try:
        game = replay.load_replay(replay.DEFAULT_SNAPSHOT)
    except replay.ReplayError as error:
        st.error(str(error))
        return

    st.badge(f"Replay · {game.game_date:%b %d, %Y}", color="blue")
    st.selectbox("Matchup", [game.label])
    st.caption(f"Tipoff · {eastern_time(game.tipoff)}")

    st.header("Win forecast")
    st.info("Forecast unavailable. No Elo forecast was saved for this replay.")

    st.header("Kalshi prices")
    st.caption("Historical YES asks captured before tipoff, in cents per contract.")
    for column, team in zip(st.columns(2), (game.away, game.home)):
        quote = game.quotes.get(team.code)
        with column:
            st.metric(team.label, f"{quote.ask_cents.normalize():f}¢" if quote else "Unavailable")
            if quote:
                st.caption(quote.ticker)

    if game.market_source:
        st.caption(f"Kalshi observation · {eastern_time(game.market_source.observed_at)}")

    with st.expander("Sources"):
        st.link_button("View NBA scoreboard data", game.nba_source.url)
        st.caption(f"NBA observation · {eastern_time(game.nba_source.observed_at)}")
        if game.market_source:
            st.link_button("View Kalshi event data", game.market_source.url)
            st.caption(f"Kalshi observation · {eastern_time(game.market_source.observed_at)}")


if __name__ == "__main__":
    main()
