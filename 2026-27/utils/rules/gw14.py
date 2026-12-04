"""Projection adjustment for GW14: Striker Deal."""

import pandas as pd


def gw14_rules(projections: pd.DataFrame) -> pd.DataFrame:
    adjusted = projections.copy()
    eligible = (adjusted["Position"] == "Forward") & (adjusted["Cost"] <= 6.5)
    adjusted.loc[eligible, "Predicted_Points"] *= 2
    return adjusted
