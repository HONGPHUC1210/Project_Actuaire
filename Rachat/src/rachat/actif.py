"""Rendement de l'actif avec retard de duration, et taux servi."""
import numpy as np

from .params import Actif, Produit


def rendement_actif(m, actif: Actif):
    """y_0 donné, puis y_t = (1 - 1/D) y_{t-1} + (1/D) m_t."""
    m = np.asarray(m, dtype=float)
    part = 1.0 / actif.duration
    y = np.empty_like(m)
    y[0] = actif.y0
    for t in range(1, len(m)):      # récurrence : non vectorisable simplement
        y[t] = (1 - part) * y[t - 1] + part * m[t]
    return y


def taux_servi(y, produit: Produit):
    """r_t = max(g, y_t - c)."""
    return np.maximum(produit.tmg, np.asarray(y) - produit.frais_encours)
