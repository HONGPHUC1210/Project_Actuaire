"""Projection annuelle d'un model point.

Conventions : événements en fin d'année, dans l'ordre revalorisation, décès, rachat.
La prestation décès est la PM revalorisée. L'actif adossé vaut la PM (A_t = PM_t).
La marge porte sur la PM de début d'année, donc sur l'encours restant.
"""
import numpy as np
import pandas as pd

from . import loi_rachat as lr
from .actif import rendement_actif, taux_servi
from .mortalite import qx_projection
from .params import Actif, LoiRachat, ModelPoint, Produit
from .taux import Courbe


def projeter(mp: ModelPoint, produit: Produit, actif: Actif, loi: LoiRachat,
             courbe: Courbe, q=None) -> pd.DataFrame:
    """Une ligne par année t = 0 à T - 1. q permet d'imposer la mortalité (contrôles)."""
    T = len(courbe.m)
    if q is None:
        q = qx_projection(mp.sexe, mp.age_initial, T)
    t = np.arange(T)
    anciennete = mp.anciennete + t

    y = rendement_actif(courbe.m, actif)
    r = taux_servi(y, produit)
    delta = courbe.m - r
    lam = lr.lambda_total(anciennete, delta, loi)

    # PM_{t+1} = PM_t (1 + r_t)(1 - q)(1 - lambda) : un produit cumulé suffit
    facteur = (1 + r) * (1 - q) * (1 - lam)
    pm = mp.pm_initiale(produit) * np.concatenate(([1.0], np.cumprod(facteur)[:-1]))
    pm_reval = pm * (1 + r)
    deces = q * pm_reval
    rachat = (1 - q) * lam * pm_reval
    marge = pm * (y - r - produit.frais_reels)
    marge_frais = pm * (produit.frais_encours - produit.frais_reels)
    cout_tmg = pm * np.maximum(0.0, produit.tmg - (y - produit.frais_encours))

    return pd.DataFrame({
        "anciennete": anciennete, "m": courbe.m, "y": y, "r": r, "delta": delta,
        "q": q, "lambda": lam, "pm": pm, "pm_reval": pm_reval, "deces": deces,
        "rachat": rachat, "pm_fin": pm * facteur, "marge": marge,
        "marge_frais": marge_frais, "cout_tmg": cout_tmg,
    }, index=pd.Index(t, name="t"))
