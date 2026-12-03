"""Tables TH00-02 et TF00-02. Chargeur repris du projet personnel Emprunteur."""
from pathlib import Path

import numpy as np
import pandas as pd

DOSSIER_RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
FICHIERS = {"H": "TH00-02.csv", "F": "TF00-02.csv"}


def load_table(chemin):
    """CSV avec colonnes age, lx (qx_publie sert au contrôle).

    Retourne un DataFrame indexé par âge avec qx = 1 - l(x+1) / l(x).
    Au dernier âge, l(x+1) vaut 0 par définition de l'âge limite, donc qx = 1.
    """
    df = pd.read_csv(chemin).sort_values("age").set_index("age")
    df["qx"] = (1 - df["lx"].shift(-1) / df["lx"]).fillna(1.0)
    return df


def charger_table(sexe, dossier=DOSSIER_RAW):
    return load_table(Path(dossier) / FICHIERS[sexe])


def qx_projection(sexe, age_debut, horizon) -> np.ndarray:
    """q_{age_debut + t} pour t de 0 à horizon - 1."""
    table = charger_table(sexe)
    ages = np.arange(age_debut, age_debut + horizon)
    return table.loc[ages, "qx"].to_numpy()
