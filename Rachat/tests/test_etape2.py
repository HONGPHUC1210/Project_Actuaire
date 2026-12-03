"""Contrôles de l'étape 2 : loi de rachat."""
import math
from dataclasses import replace

import numpy as np
import pytest

from rachat import loi_rachat as lr
from rachat.params import LoiRachat

LOI = LoiRachat()
GRILLE = np.linspace(-0.03, 0.08, 11001)
FORMES = ["logistique", "paliers"]


def conj(forme, delta):
    return lr.lambda_conj(delta, replace(LOI, forme=forme))


@pytest.mark.parametrize("forme", FORMES)
def test_nulle_sous_zero_bornee_monotone_continue(forme):
    y = conj(forme, GRILLE)
    assert (y[GRILLE <= 0] == 0).all()
    assert (y >= 0).all() and y.max() <= LOI.log_plafond + 1e-12
    assert (np.diff(y) >= -1e-15).all()
    assert np.abs(np.diff(y)).max() < 5e-4
    assert conj(forme, np.array([0.50]))[0] == pytest.approx(0.15, abs=1e-9)


@pytest.mark.parametrize("delta", [0.001, 0.005, 0.015, 0.03, 0.06])
def test_logistique_contre_calcul_independant(delta):
    s = lambda d: 1 / (1 + math.exp(-150 * (d - 0.015)))
    attendu = 0.15 * (s(delta) - s(0)) / (1 - s(0))
    assert conj("logistique", delta) == pytest.approx(attendu, rel=1e-12)


@pytest.mark.parametrize("delta,attendu", [
    (0.005, 0.01), (0.01, 0.02), (0.02, 0.06), (0.03, 0.10),
    (0.035, 0.125), (0.04, 0.15), (0.07, 0.15)])
def test_paliers_valeurs(delta, attendu):
    assert conj("paliers", delta) == pytest.approx(attendu)


def test_structurel_contre_calcul_independant():
    a = np.arange(0, 41)
    attendu = [0.03 + 0.03 * math.exp(-((k - 8) ** 2) / 2) for k in a]
    assert lr.lambda_struct(a, LOI) == pytest.approx(attendu)
    assert lr.lambda_struct(8, LOI) == pytest.approx(0.06)


@pytest.mark.parametrize("forme", FORMES)
def test_total_borne_et_monotone_en_delta(forme):
    loi = replace(LOI, forme=forme, lambda_max=0.12)
    y = lr.lambda_total(8, GRILLE, loi)
    assert y.max() == pytest.approx(0.12)
    assert (np.diff(y) >= -1e-15).all()


def test_facteurs_de_sensibilite():
    loi = replace(LOI, facteur_struct=1.25, facteur_conj=0.75)
    attendu = 1.25 * lr.lambda_struct(3, LOI) + 0.75 * lr.lambda_conj(0.02, LOI)
    assert lr.lambda_total(3, 0.02, loi) == pytest.approx(attendu)


@pytest.mark.parametrize("nom,ecart,attendu", [
    # ecart = taux attendu moins taux servi, soit l'opposé de R moins TA
    ("moy", 0.0, 0.0), ("moy", 0.03, 0.15), ("moy", 0.05, 0.30), ("moy", 0.09, 0.30),
    ("min", 0.015, 0.0), ("min", 0.04, 0.10), ("max", 0.02, 0.20),
    ("moy", -0.03, -0.05), ("max", -0.04, -0.04)])
def test_loi_acpr_tableau_I1(nom, ecart, attendu):
    assert lr.lambda_conj_acpr(ecart, nom) == pytest.approx(attendu)
