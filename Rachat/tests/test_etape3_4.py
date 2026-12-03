"""Contrôles des étapes 3 et 4 : projection, actif, taux servi, marge, PVFP, point mort."""
from dataclasses import replace

import numpy as np
import pytest

from rachat import actif, controles, loi_rachat, mortalite, rentabilite, taux
from rachat.params import Actif, LoiRachat, Marche, ModelPoint, MODEL_POINT_V1, Produit
from rachat.projection import projeter

P, A, L, M = Produit(), Actif(), LoiRachat(), Marche()
PLAT = taux.courbe_plate(M.taux_plat, M.horizon)


def boucle(mp, produit, act, loi, m, q):
    """Calcul indépendant, année par année, sans vectorisation."""
    lignes = []
    pm = mp.pm_initiale(produit)
    y = act.y0
    for t in range(len(m)):
        if t > 0:
            y = y - y / act.duration + m[t] / act.duration
        r = y - produit.frais_encours
        if r < produit.tmg:
            r = produit.tmg
        lam = float(loi_rachat.lambda_total(mp.anciennete + t, m[t] - r, loi))
        revalorisee = pm + pm * r
        deces = q[t] * revalorisee
        rachat = (revalorisee - deces) * lam
        lignes.append((pm, y, r, lam, deces, rachat, pm * (y - r - produit.frais_reels)))
        pm = revalorisee - deces - rachat
    return np.array(lignes).T, pm


def test_rendement_actif_retard():
    m = np.full(4, 0.05)
    y = actif.rendement_actif(m, Actif(duration=4, y0=0.01))
    assert y == pytest.approx([0.01, 0.02, 0.0275, 0.033125])


def test_taux_servi_plancher():
    r = actif.taux_servi(np.array([0.03, 0.008]), Produit(tmg=0.005))
    assert r == pytest.approx([0.025, 0.005])


@pytest.mark.parametrize("anciennete", [0, 8])
@pytest.mark.parametrize("m", [0.031, 0.005, 0.07])
def test_projection_contre_boucle(anciennete, m):
    mp = ModelPoint("x", anciennete, 1e6)
    courbe = taux.courbe_plate(m, 30)
    q = mortalite.qx_projection(mp.sexe, mp.age_initial, 30)
    df = projeter(mp, P, A, L, courbe)
    attendu, pm_finale = boucle(mp, P, A, L, courbe.m, q)
    for nom, ligne in zip(["pm", "y", "r", "lambda", "deces", "rachat", "marge"], attendu):
        assert df[nom].to_numpy() == pytest.approx(ligne, rel=1e-12), nom
    assert df["pm_fin"].iloc[-1] == pytest.approx(pm_finale, rel=1e-12)


def test_pm_initiale_nette_des_frais_d_entree():
    df = projeter(MODEL_POINT_V1, P, A, L, PLAT)
    assert df["pm"].iloc[0] == pytest.approx(1e6 * 0.98)
    assert list(df.index) == list(range(30))


def test_reconciliation_et_chainage():
    df = projeter(MODEL_POINT_V1, P, A, L, PLAT)
    assert controles.ecart_reconciliation(df) < 1e-12
    assert df["pm"].iloc[1:].to_numpy() == pytest.approx(df["pm_fin"].iloc[:-1].to_numpy())


def test_sans_rachat_ni_deces_capitalisation_au_taux_servi():
    loi = replace(L, facteur_struct=0.0, facteur_conj=0.0)
    df = projeter(MODEL_POINT_V1, P, A, loi, PLAT, q=np.zeros(30))
    attendu = 980_000 * np.cumprod(1 + df["r"])
    assert df["pm_fin"].to_numpy() == pytest.approx(attendu.to_numpy(), rel=1e-12)


def test_marge_nulle_si_rendement_egal_taux_servi():
    p = replace(P, frais_encours=0.0, frais_reels=0.0)
    df = projeter(MODEL_POINT_V1, p, A, L, PLAT)
    assert (df["y"] == df["r"]).all()
    assert np.abs(df["marge"]).max() == 0.0


def test_marge_tmg_inactif_puis_actif():
    inactif = projeter(MODEL_POINT_V1, P, A, L, PLAT)
    assert inactif["marge"].to_numpy() == pytest.approx(0.002 * inactif["pm"].to_numpy())
    actif_ = projeter(MODEL_POINT_V1, replace(P, tmg=0.03), A, L, PLAT)
    assert (actif_["marge"] < 0.002 * actif_["pm"]).all()
    assert (actif_["cout_tmg"] > 0).all()


@pytest.mark.parametrize("tmg,m", [(0.005, 0.031), (0.03, 0.031), (0.02, 0.005)])
def test_decomposition_exacte(tmg, m):
    df = projeter(MODEL_POINT_V1, replace(P, tmg=tmg), A, L, taux.courbe_plate(m, 30))
    assert controles.ecart_decomposition(df) < 1e-6


def test_pvfp_marge_d_entree_et_point_mort():
    df = projeter(MODEL_POINT_V1, P, A, L, PLAT)
    res = rentabilite.rentabilite(df, MODEL_POINT_V1, P, PLAT)
    pvfp = sum(df["marge"].iloc[t] / 1.031 ** (t + 1) for t in range(30))
    assert res.pvfp == pytest.approx(pvfp)
    assert res.marge_entree == pytest.approx(20_000)
    assert res.acquisition == pytest.approx(30_000)
    assert res.pvfp_total == pytest.approx(20_000 - 30_000 + pvfp)
    assert res.marge_profit == pytest.approx(pvfp / 1e6)
    assert res.pv_marge_frais - res.pv_cout_tmg == pytest.approx(pvfp)
    cumul, attendu = -10_000.0, None
    for t in range(30):
        cumul += df["marge"].iloc[t] / 1.031 ** (t + 1)
        if cumul > 0 and attendu is None:
            attendu = t + 1
    assert attendu is not None and attendu > 1
    assert res.point_mort == attendu


def test_ancien_contrat_sans_frais_d_entree():
    mp = ModelPoint("a5", 5, 600_000.0)
    res = rentabilite.rentabilite(projeter(mp, P, A, L, PLAT), mp, P, PLAT)
    assert res.marge_entree == 0 and res.acquisition == 0
    assert res.marge_profit == pytest.approx(res.pvfp / 600_000)
    assert res.point_mort == 1


@pytest.mark.parametrize("initial,flux,attendu", [
    (0.0, [-1.0, -1.0], None),     # jamais positif
    (0.0, [5.0, 5.0], 1),          # positif dès la première année
    (-8.0, [4.0, 5.0], 2),         # perte initiale récupérée en année 2
    (5.0, [-8.0, 4.0], 2)])
def test_point_mort_cas_simples(initial, flux, attendu):
    assert rentabilite.point_mort(np.array(flux), initial) == attendu
