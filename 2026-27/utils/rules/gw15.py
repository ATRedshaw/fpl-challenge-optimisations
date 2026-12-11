"""Projection adjustment for GW15: Value Creators."""

import pandas as pd


def gw15_rules(projections: pd.DataFrame) -> pd.DataFrame:
    adjusted = projections.copy()
    eligible = (adjusted["Position"] == "Midfielder") & (adjusted["Cost"] <= 6.5)
    adjusted.loc[eligible, "Predicted_Points"] *= 2
    return adjusted
