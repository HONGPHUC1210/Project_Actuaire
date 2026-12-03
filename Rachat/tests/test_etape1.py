"""Contrôles de l'étape 1 : paramètres, tables de mortalité, taux plat."""
import numpy as np
import pandas as pd
import pytest

from conftest import RACINE
from rachat import mortalite, taux
from rachat.params import PARAMETRES, ModelPoint, Produit, Statut


@pytest.fixture(scope="module", params=["H", "F"])
def sexe(request):
    return request.param


def test_lx_decroissant_et_ages_continus(sexe):
    t = mortalite.charger_table(sexe)
    assert (t["lx"].diff().dropna() < 0).all()
    assert (np.diff(t.index) == 1).all()
    assert t["qx"].between(0, 1).all()


def test_qx_croissant_de_30_a_100(sexe):
    q = mortalite.charger_table(sexe)["qx"].loc[30:100].to_numpy()
    assert (np.diff(q) >= 0).all()


def test_qx_derive_coherent_avec_qx_publie(sexe):
    """lx est arrondi à l'entier : le qx dérivé diffère un peu du qx publié."""
    t = mortalite.charger_table(sexe).loc[:90]
    assert (t["qx"] - t["qx_publie"]).abs().max() < 2e-4


def test_lx_identique_au_fichier_brut(sexe):
    """Contrôle interne : le CSV propre reprend la colonne décès du fichier brut."""
    brut = pd.read_csv(RACINE / "data" / "raw" / "TH_TF_00-02_brut.csv",
                       skiprows=2, header=None, encoding="latin-1", thousands=",")
    col = {"F": 1, "H": 5}[sexe]
    # le fichier brut contient des lignes de pied de tableau, non numériques
    brut = brut[[0, col]].apply(pd.to_numeric, errors="coerce").dropna()
    brut = brut.astype(int).set_index(0)[col]
    t = mortalite.charger_table(sexe)
    communs = t.index.intersection(brut.index)
    assert len(communs) > 100
    assert (t.loc[communs, "lx"] == brut.loc[communs]).all()


def test_qx_projection():
    q = mortalite.qx_projection("F", age_debut=52, horizon=30)
    t = mortalite.charger_table("F")
    assert q.shape == (30,)
    assert q[0] == pytest.approx(1 - t.lx[53] / t.lx[52])
    assert q[29] == pytest.approx(1 - t.lx[82] / t.lx[81])


def test_courbe_plate():
    c = taux.courbe_plate(0.031, horizon=30)
    assert c.m.shape == (30,) and c.v.shape == (31,)
    assert c.v[0] == 1.0
    assert c.v[2] == pytest.approx(1 / 1.031 ** 2)


def test_pm_initiale():
    p = Produit()
    assert ModelPoint("neuf", 0, 1000.0).pm_initiale(p) == pytest.approx(980.0)
    assert ModelPoint("ancien", 5, 1000.0).pm_initiale(p) == 1000.0


def test_frais_reels_inferieurs_aux_frais_preleves():
    p = Produit()
    assert p.frais_reels < p.frais_encours


def test_chaque_parametre_a_un_statut_et_une_justification():
    assert PARAMETRES
    for nom, fiche in PARAMETRES.items():
        assert fiche.statut in set(Statut), nom
        assert fiche.justification.strip(), nom
