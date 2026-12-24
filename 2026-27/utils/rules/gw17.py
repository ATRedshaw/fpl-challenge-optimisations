"""Projection adjustment for GW17: Three Wise Picks."""

import pandas as pd


def gw17_rules(projections: pd.DataFrame) -> pd.DataFrame:
    adjusted = projections.copy()
    adjusted.loc[adjusted["Position"] == "Defender", "Predicted_Points"] *= 2
    return adjusted
