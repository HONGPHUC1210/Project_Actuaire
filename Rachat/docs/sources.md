# Registre des sources

Date de consultation de toutes les entrées : 03/12/2026.
Règle : `SOURCÉ` seulement si le document a été ouvert et la valeur lue. Une valeur vue dans un extrait de moteur de recherche reste `À VÉRIFIER`.

## 1. Documents ouverts

### S1. Courbe des taux sans risque EIOPA : SOURCÉ
- Fichier local `data/raw/EIOPA_RFR_20260831_Term_Structures.xlsx`, publication au 31/08/2026.
- Page de publication : https://www.eiopa.europa.eu/tools-and-data/risk-free-interest-rate-term-structures_en (page non rouverte, fichier fourni par l'auteur du projet).
- Onglet `RFR_spot_no_VA`, colonne Euro : taux spot 1 an 2,916 %, 7 ans 3,167 %, 12 ans 3,338 %. UFR 3,30 %, LLP 20 ans, CRA 10 pb.
- Avec volatility adjustment (non retenu) : VA 14 pb.

### S2. Loi de rachat conjoncturel par paliers de l'ACPR : SOURCÉ (source secondaire)
- Sylvain Rozes, « Construction d'une loi de rachat dynamique », mémoire présenté le 13/01/2021, CNAM et Institut des Actuaires.
- https://www.institutdesactuaires.com/docs/mem/dd7e009b5c8e9673e9b59e72a7ffacb0.pdf
- Section I.4.2, tableau I.1, page 15, qui reprend la 5e étude quantitative d'impact (CEIOPS 2010).
- R = taux servi de l'année précédente, TA = taux attendu par l'assuré. Seuils exprimés en R moins TA.

| Fonction | alpha | beta | gamma | delta | RC min | RC max |
|---|---|---|---|---|---|---|
| Min | -6 % | -2 % | 1 % | 2 % | -6 % | 20 % |
| Moy | -5 % | -1 % | 1 % | 3 % | -5 % | 30 % |
| Max | -4 % | 0 % | 1 % | 4 % | -4 % | 40 % |

- Lecture : RC = RC max sous alpha, décroît linéairement jusqu'à 0 en beta, nul entre beta et gamma, puis décroît jusqu'à RC min en delta. Taux total borné entre 0 et 100 %.
- Le document original de la QIS5 et les textes ACPR n'ont pas été ouverts.

### S3. Tables TH00-02 et TF00-02 : À VÉRIFIER
- Fichiers repris du projet personnel Emprunteur. Provenance non tracée.
- Contrôles internes passés : cohérence avec le fichier brut et avec les q_x publiés qu'il contient. Ce n'est pas une vérification sur la source officielle.
- Valeurs à comparer au texte officiel :

| Âge | l_x TH | q_x TH | l_x TF | q_x TF |
|---|---|---|---|---|
| 30 | 97870 | 0,00116 | 98921 | 0,00042 |
| 50 | 92736 | 0,00582 | 96546 | 0,00251 |
| 60 | 85538 | 0,01146 | 93329 | 0,00468 |
| 70 | 72019 | 0,02658 | 87010 | 0,01133 |
| 90 | 14464 | 0,18059 | 32821 | 0,13260 |

## 2. Valeurs vues en extraits seulement : À VÉRIFIER

Le site de l'ACPR a refusé le téléchargement automatique (code 403). Aucun contournement tenté.

| Réf. | Valeur | Origine de l'extrait |
|---|---|---|
| S4 | Taux de revalorisation moyen des supports euros, contrats individuels : 2,63 % en 2025 et 2024 | ACPR, Analyses et synthèses n° 180 : https://acpr.banque-france.fr/system/files/2026-06/20260630_AS180_revalorisation_2025.pdf |
| S4 | Taux technique moyen 2025 : 0,32 % individuel, 0,98 % collectif | Idem |
| S4 | Taux de chargement de gestion 2025 : 0,63 % individuel, 0,47 % collectif. **Diffère de l'indication initiale (0,47 % sans segment).** | Idem, extrait d'un résumé de recherche |
| S5 | PPB fin 2025 : environ 3,7 % des encours (France Assureurs) | Source secondaire : https://placement.meilleurtaux.com/assurance-vie/actualites/2026-mars/assurance-vie-2025-fonds-euros-a-2-6-selon-france-assureurs.html |
| S5 | PPB fin 2025 selon l'ACPR : 4,0 % individuel, 2,0 % collectif (base différente) | Extrait de recherche |

## 3. Non consultés : aucun chiffre à citer

- Code des assurances, articles A132-3 et A132-11 : texte officiel non obtenu (la page Légifrance atteinte ne contenait que le sommaire).
- ACPR, Analyses et synthèses n° 84 (rachats selon l'ancienneté) et n° 59 (patrimoine et rachat) : accès refusé (403).
- ACPR, webinaire du 16/09/2025 sur le risque de taux et les rachats : accès refusé (403).
- SFCR d'assureurs vie (frais réels, frais d'entrée, duration) : non recherchés.
