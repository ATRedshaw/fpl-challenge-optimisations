"""Projection adjustment for GW19: Looking Forward."""

import pandas as pd


def gw19_rules(projections: pd.DataFrame) -> pd.DataFrame:
    adjusted = projections.copy()
    adjusted.loc[adjusted["Position"] == "Forward", "Predicted_Points"] *= 2
    return adjusted
