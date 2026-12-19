"""Projection adjustment for GW16: Winger Wonderland."""

import pandas as pd
import requests

LIVE_URL = "https://fplchallenge.premierleague.com/api/event/{}/live/"

# Prior minutes selected by rolling Poisson loss over GWs 5 to 15.
CREATIVITY_MINUTES = 90
CROSS_MINUTES = 720


def fetch_player_totals(session: requests.Session) -> pd.DataFrame:
    # Season totals would include GW16 itself when rerunning after kick-off.
    rows = []
    for gameweek in range(1, 16):
        response = session.get(LIVE_URL.format(gameweek), timeout=60)
        response.raise_for_status()
        for player in response.json()["elements"]:
            stats = player["stats"]
            if stats["minutes"] > 0:
                rows.append(
                    {
                        "ID": player["id"],
                        "Minutes": stats["minutes"],
                        "Creativity": float(stats["creativity"]),
                        "Crosses": int(stats["open_play_crosses"]),
                    }
                )
    return pd.DataFrame(rows).groupby("ID").sum()


def gw16_rules(
    projections: pd.DataFrame,
    *,
    session: requests.Session | None = None,
) -> pd.DataFrame:
    adjusted = projections.copy()
    totals = fetch_player_totals(session or requests.Session())
    players = adjusted[["ID", "Position"]].join(totals, on="ID").fillna(0)
    positions = players.groupby("Position")[totals.columns].transform("sum")
    minutes = players["Minutes"]

    # Use relative creativity to distinguish attacking roles within a position.
    creativity_rate = (positions["Creativity"] / positions["Minutes"]).fillna(0)
    creativity = (players["Creativity"] + CREATIVITY_MINUTES * creativity_rate) / (
        minutes + CREATIVITY_MINUTES
    )
    prior = creativity * (positions["Crosses"] / positions["Creativity"]).fillna(0)
    cross_rate = (players["Crosses"] + CROSS_MINUTES * prior) / (
        minutes + CROSS_MINUTES
    )

    adjusted["Base_Predicted_Points"] = adjusted["Predicted_Points"]
    adjusted["Projected_Open_Play_Crosses"] = cross_rate * adjusted["xMins"]
    adjusted["GW16_Extra_xPts"] = 2 * adjusted["Projected_Open_Play_Crosses"]
    adjusted["Predicted_Points"] = (
        adjusted["Base_Predicted_Points"] + adjusted["GW16_Extra_xPts"]
    ).round(2)
    return adjusted
