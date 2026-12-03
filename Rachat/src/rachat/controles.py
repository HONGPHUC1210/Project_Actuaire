"""Contrôles de cohérence, sous forme de fonctions testables."""
import numpy as np
import pandas as pd


def ecart_reconciliation(df: pd.DataFrame) -> float:
    """Écart relatif maximal sur PM+ = PM suivante + décès + rachats."""
    ecart = df["pm_reval"] - df["pm_fin"] - df["deces"] - df["rachat"]
    return float(np.max(np.abs(ecart) / df["pm_reval"].replace(0, 1)))


def ecart_decomposition(df: pd.DataFrame) -> float:
    """Écart absolu maximal (euros) sur marge = marge sur frais - coût du TMG."""
    return float(np.abs(df["marge"] - (df["marge_frais"] - df["cout_tmg"])).max())
