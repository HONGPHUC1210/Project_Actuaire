"""Loi de rachat (surrender law) : part structurelle et part conjoncturelle.

delta = m - r : taux de marché moins taux servi, en décimal.
"""
import numpy as np

from .params import LoiRachat

# 5e étude quantitative d'impact (CEIOPS 2010), reprise au tableau I.1 du mémoire
# de S. Rozes (2021), voir docs/sources.md, entrée S2.
# Ordre : alpha, beta, gamma, delta, RC min, RC max. Seuils en R - TA.
ACPR_QIS5 = {
    "min": (-0.06, -0.02, 0.01, 0.02, -0.06, 0.20),
    "moy": (-0.05, -0.01, 0.01, 0.03, -0.05, 0.30),
    "max": (-0.04, 0.00, 0.01, 0.04, -0.04, 0.40),
}


def lambda_struct(anciennete, loi: LoiRachat):
    a = np.asarray(anciennete, dtype=float)
    z = (a - loi.struct_centre) / loi.struct_largeur
    return loi.struct_base + loi.struct_bosse * np.exp(-0.5 * z ** 2)


def lambda_conj_logistique(delta, loi: LoiRachat):
    """Logistique recentrée : nulle pour delta <= 0, de limite log_plafond."""
    d = np.maximum(np.asarray(delta, dtype=float), 0.0)
    s = 1.0 / (1.0 + np.exp(-loi.log_pente * (d - loi.log_inflexion)))
    s0 = 1.0 / (1.0 + np.exp(loi.log_pente * loi.log_inflexion))
    return loi.log_plafond * (s - s0) / (1.0 - s0)


def lambda_conj_paliers(delta, loi: LoiRachat):
    """Linéaire par morceaux, constante au delà du dernier seuil."""
    return np.interp(delta, loi.paliers_deltas, loi.paliers_taux)


FORMES = {"logistique": lambda_conj_logistique, "paliers": lambda_conj_paliers}


def lambda_conj(delta, loi: LoiRachat):
    return FORMES[loi.forme](delta, loi)


def lambda_total(anciennete, delta, loi: LoiRachat):
    """Somme des deux parts, bornée entre 0 et lambda_max."""
    total = (loi.facteur_struct * lambda_struct(anciennete, loi)
             + loi.facteur_conj * lambda_conj(delta, loi))
    return np.clip(total, 0.0, loi.lambda_max)


def lambda_conj_acpr(ecart, nom="moy"):
    """Loi ACPR de référence, pour comparaison seulement.

    ecart = taux attendu moins taux servi, soit l'opposé de R - TA.
    """
    alpha, beta, gamma, dlt, rc_min, rc_max = ACPR_QIS5[nom]
    return np.interp(-np.asarray(ecart, dtype=float),
                     (alpha, beta, gamma, dlt), (rc_max, 0.0, 0.0, rc_min))
