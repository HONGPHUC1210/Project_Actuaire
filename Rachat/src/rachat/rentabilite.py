"""Profit testing : PVFP, marge de profit, point mort, décomposition."""
from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

from .params import ModelPoint, Produit
from .taux import Courbe


@dataclass(frozen=True)
class Resultat:
    pvfp: float                 # formule du PRD, hors frais d'entrée et acquisition
    marge_entree: float
    acquisition: float
    pvfp_total: float           # marge d'entrée - acquisition + PVFP
    marge_profit: float         # PVFP / encours initial brut
    pv_marge_frais: float
    pv_cout_tmg: float
    point_mort: Optional[int]   # année (1 = fin de la première année), None si jamais


def valeur_actuelle(flux, courbe: Courbe) -> float:
    """Somme des v_{t+1} flux_t."""
    return float(np.sum(courbe.v[1:] * np.asarray(flux)))


def point_mort(flux_actualises, initial=0.0) -> Optional[int]:
    """Première année où le cumul actualisé, solde initial compris, est positif."""
    positifs = np.flatnonzero(initial + np.cumsum(flux_actualises) > 0)
    return int(positifs[0]) + 1 if positifs.size else None


def rentabilite(df: pd.DataFrame, mp: ModelPoint, produit: Produit, courbe: Courbe) -> Resultat:
    neuf = mp.anciennete == 0
    entree = mp.encours * produit.frais_entree if neuf else 0.0
    acquisition = mp.encours * produit.cout_acquisition if neuf else 0.0
    pvfp = valeur_actuelle(df["marge"], courbe)
    return Resultat(
        pvfp=pvfp,
        marge_entree=entree,
        acquisition=acquisition,
        pvfp_total=entree - acquisition + pvfp,
        marge_profit=pvfp / mp.encours,
        pv_marge_frais=valeur_actuelle(df["marge_frais"], courbe),
        pv_cout_tmg=valeur_actuelle(df["cout_tmg"], courbe),
        point_mort=point_mort(courbe.v[1:] * df["marge"].to_numpy(), entree - acquisition),
    )
