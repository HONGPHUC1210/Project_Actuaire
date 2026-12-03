"""Taux de marché m_t et facteurs d'actualisation v_t."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Courbe:
    nom: str
    m: np.ndarray    # taux de marché de l'année t, t = 0 à T - 1
    v: np.ndarray    # facteurs d'actualisation, t = 0 à T, v[0] = 1


def courbe_plate(taux, horizon) -> Courbe:
    return Courbe(
        nom=f"plate {taux:.2%}",
        m=np.full(horizon, float(taux)),
        v=(1.0 + taux) ** -np.arange(horizon + 1, dtype=float),
    )
