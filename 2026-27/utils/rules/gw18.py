"""Projection adjustment for GW18: Special Delivery."""

import pandas as pd
import requests

from utils.constraints import fetch_bootstrap

LIVE_URL = "https://fplchallenge.premierleague.com/api/event/{}/live/"

# GWs 1 to 16 had 623 big chances created and 429.619 projected assists.
CHANCES_PER_PROJECTED_ASSIST = 1.45
# Selected by rolling Poisson loss over GWs 5 to 16.
PRIOR_MINUTES = 4500


def fetch_player_totals(session: requests.Session) -> pd.DataFrame:
    rows = []
    for event in fetch_bootstrap(session=session)["events"]:
        if event["id"] >= 18 or not event["finished"]:
            continue
        response = session.get(LIVE_URL.format(event["id"]), timeout=60)
        response.raise_for_status()
        for player in response.json()["elements"]:
            stats = player["stats"]
            if stats["minutes"] > 0:
                rows.append(
                    {
                        "ID": player["id"],
                        "Minutes": stats["minutes"],
                        "Big_Chances_Created": int(stats["big_chances_created"]),
                    }
                )
    return pd.DataFrame(rows).groupby("ID").sum()


def gw18_rules(
    projections: pd.DataFrame,
    *,
    session: requests.Session | None = None,
) -> pd.DataFrame:
    adjusted = projections.copy()
    totals = fetch_player_totals(session or requests.Session())
    minutes = adjusted["ID"].map(totals["Minutes"]).fillna(0)
    chances = adjusted["ID"].map(totals["Big_Chances_Created"]).fillna(0)

    # Projected assists already account for expected minutes.
    prior = adjusted["Projected_Assists"] * CHANCES_PER_PROJECTED_ASSIST
    projected = (prior * PRIOR_MINUTES + chances * adjusted["xMins"]) / (
        PRIOR_MINUTES + minutes
    )
    adjusted["Base_Predicted_Points"] = adjusted["Predicted_Points"]
    adjusted["Projected_Big_Chances_Created"] = projected.where(
        adjusted["xMins"] > 0, 0
    )
    adjusted["GW18_Extra_xPts"] = 6 * adjusted["Projected_Big_Chances_Created"]
    adjusted["Predicted_Points"] = (
        adjusted["Base_Predicted_Points"] + adjusted["GW18_Extra_xPts"]
    ).round(2)
    return adjusted
