"""Paramètres du modèle. Tous les taux sont en décimal, les montants en euros.

Chaque paramètre numérique a une fiche dans PARAMETRES (statut et justification),
reprise telle quelle par la fiche technique.
"""
from dataclasses import dataclass
from enum import Enum


class Statut(str, Enum):
    SOURCE = "SOURCÉ"
    ILLUSTRATIF = "ILLUSTRATIF"
    A_VERIFIER = "À VÉRIFIER"


@dataclass(frozen=True)
class Produit:
    tmg: float = 0.005
    frais_encours: float = 0.005       # c
    frais_reels: float = 0.003         # e
    frais_entree: float = 0.02         # ancienneté 0 seulement
    cout_acquisition: float = 0.03     # ancienneté 0 seulement, en part de la prime


@dataclass(frozen=True)
class ModelPoint:
    nom: str
    anciennete: int                    # a
    encours: float                     # prime P_0 si a = 0, sinon PM_0
    age_souscription: int = 50         # x
    sexe: str = "F"

    @property
    def age_initial(self) -> int:
        return self.age_souscription + self.anciennete

    def pm_initiale(self, produit: Produit) -> float:
        if self.anciennete == 0:
            return self.encours * (1 - produit.frais_entree)
        return self.encours


@dataclass(frozen=True)
class Actif:
    duration: float = 8.0              # D
    y0: float = 0.031


@dataclass(frozen=True)
class LoiRachat:
    forme: str = "paliers"             # "paliers" (retenue) ou "logistique"
    lambda_max: float = 0.30
    struct_base: float = 0.03
    struct_bosse: float = 0.03
    struct_centre: float = 8.0
    struct_largeur: float = 1.0
    log_plafond: float = 0.15          # L_max
    log_pente: float = 150.0           # k
    log_inflexion: float = 0.015       # Delta_0
    paliers_deltas: tuple = (0.0, 0.01, 0.03, 0.04)
    paliers_taux: tuple = (0.0, 0.02, 0.10, 0.15)
    facteur_struct: float = 1.0        # sensibilités
    facteur_conj: float = 1.0


@dataclass(frozen=True)
class Marche:
    taux_plat: float = 0.031           # m en V1
    horizon: int = 30                  # T


MODEL_POINT_V1 = ModelPoint("a0", 0, 1_000_000.0)

PORTEFEUILLE = (
    MODEL_POINT_V1,
    ModelPoint("a2", 2, 800_000.0),
    ModelPoint("a5", 5, 600_000.0),
    ModelPoint("a8", 8, 400_000.0),
    ModelPoint("a12", 12, 200_000.0),
)


@dataclass(frozen=True)
class FicheParametre:
    valeur: str
    statut: Statut
    justification: str


_I, _V = Statut.ILLUSTRATIF, Statut.A_VERIFIER

PARAMETRES = {
    "frais_entree": FicheParametre("2 %", _I, "Convention du projet, nouveaux contrats seulement."),
    "tmg": FicheParametre("0,5 %", _I,
        "Central. Taux technique moyen ACPR 2025 à confirmer sur le document officiel."),
    "frais_encours": FicheParametre("0,50 %", _V,
        "Ordre de grandeur à comparer au chargement de gestion ACPR 2025, selon le segment."),
    "frais_reels": FicheParametre("0,30 %", _I,
        "Choisi inférieur aux frais prélevés. Aucune source SFCR ouverte à ce stade."),
    "cout_acquisition": FicheParametre("3 % de la prime", _I,
        "Ajouté pour que le point mort soit informatif. Absent du PVFP du PRD."),
    "duration": FicheParametre("8 ans", _I, "Proxy d'un portefeuille obligataire."),
    "y0": FicheParametre("3,1 %", _I, "Choisi pour que y_0 moins c vaille 2,6 %."),
    "taux_plat": FicheParametre("3,1 %", _I, "Scénario V1 où le rendement de l'actif reste stable."),
    "horizon": FicheParametre("30 ans", _I, "Run off, sans affaires nouvelles."),
    "model_points": FicheParametre(
        "ancienneté 0, 2, 5, 8, 12 ans ; 1000, 800, 600, 400, 200 k€", _I,
        "Portefeuille réduit et lisible."),
    "age_sexe": FicheParametre("50 ans à la souscription, femme", _I, "Sexe paramétrable."),
    "lambda_max": FicheParametre("30 %", _I, "Borne du taux de rachat total."),
    "lambda_struct": FicheParametre("3 %, relèvement de 3 points centré sur 8 ans", _I,
        "Relèvement lié à l'échéance fiscale : hypothèse à vérifier."),
    "lambda_logistique": FicheParametre("L = 15 %, k = 150, Delta_0 = 1,5 %", _I,
        "Forme comparée puis écartée : plus éloignée de la loi ACPR Moy aux petits écarts."),
    "lambda_paliers": FicheParametre("0, 2 %, 10 %, 15 % aux écarts 0, 1, 3, 4 %", _I,
        "Forme retenue : seuils lisibles, monotone, continue, entre les lois ACPR Min et Max "
        "(QIS5) jusqu'à un écart de 5 %. Écart absolu moyen à la loi Moy de 0,95 point sur "
        "les écarts 0 à 2 % (logistique 2,27), mais un peu supérieur sur 0 à 4 % (2,85 contre 2,56)."),
}
