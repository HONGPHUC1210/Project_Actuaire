"""Recoupement Excel et Python (étape 5). Nécessite Microsoft Excel."""
from dataclasses import replace

import openpyxl
import pytest

from rachat import recoupement as rc
from rachat.params import Actif, LoiRachat, Marche, MODEL_POINT_V1, Produit

BASE = (MODEL_POINT_V1, Produit(), Actif(), LoiRachat(), Marche())


@pytest.fixture(scope="module")
def excel():
    pytest.importorskip("win32com.client")
    try:
        with rc.application_excel() as app:
            yield app
    except rc.ExcelIndisponible as e:
        pytest.skip(str(e))


def test_classeur_a_formules(tmp_path):
    chemin = rc.construire(tmp_path / "r.xlsx", *BASE)
    ws = openpyxl.load_workbook(chemin)["Projection"]
    for ligne in range(rc.PREMIERE_LIGNE, rc.PREMIERE_LIGNE + rc.ANNEES):
        for col in rc.COLONNES.values():
            assert str(ws[f"{col}{ligne}"].value).startswith("="), f"{col}{ligne}"


@pytest.mark.parametrize("nom,variation", [
    ("central", {}),
    ("hausse, TMG inactif", {"marche": {"taux_plat": 0.07}}),
    ("TMG actif", {"produit": {"tmg": 0.035}}),
    ("baisse, ancien contrat", {"marche": {"taux_plat": 0.005}, "mp": {"anciennete": 6}}),
])
def test_ecarts_inferieurs_a_un_dix_millieme(excel, tmp_path, nom, variation):
    mp, produit, actif, loi, marche = BASE
    mp = replace(mp, **variation.get("mp", {}))
    produit = replace(produit, **variation.get("produit", {}))
    marche = replace(marche, **variation.get("marche", {}))
    chemin = rc.construire(tmp_path / "r.xlsx", mp, produit, actif, loi, marche)
    rapport = rc.comparer(excel, chemin, mp, produit, actif, loi, marche)
    assert len(rapport) == rc.ANNEES * len(rc.GRANDEURS)
    assert rapport["ecart_relatif"].max() < rc.TOLERANCE
