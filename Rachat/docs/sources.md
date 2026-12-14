# Registre des sources

Règle : `SOURCÉ` seulement si le document a été ouvert et la valeur lue. Une valeur vue dans un extrait de moteur de recherche, ou rapportée sans que le notebook ait pu la relire, est signalée comme telle. Consultations : décembre 2026.

## 1. Sources utilisées par le notebook

### S1. Communiqué GMF/Covéa du 07/01/2025 : SOURCÉ
- https://covea.com/sites/default/files/2025-01/CP_Taux_de_rendement_GMF_07012025.pdf
- Taux 2024 de 2,70 %, net de frais de gestion, hors prélèvements sociaux et fiscaux, applicable notamment à Altinéo.
- Le taux a été soutenu par une reprise de réserves : y_0 = 3,20 % est donc à lire comme un majorant.

### S2. Encadré d'information Altinéo : SOURCÉ (copie tierce)
- https://lawinsider.com/fr/contracts/8olD4nmvew (notice valable pour les adhésions depuis le 01/06/2015, pas le site de GMF).
- Garantie en capital nette de frais, sans taux minimum annuel ; participation aux bénéfices d'au moins 90 % du solde du compte financier ; rachat sans frais ; 3 % maximum sur versement ; 25 € de dossier ; 0,5 % de frais de gestion.
- La notice complète n'a pas été lue.

### S3. ACPR, ONC 2013, section 2.4 : relecture rapportée, À VÉRIFIER
- https://esurfi-assurance.banque-france.fr/sites/default/files/20130527-onc-2013_0.pdf
- Le PDF n'était pas accessible lors de la construction du notebook (code 403, aucun contournement). Les éléments ci-dessous viennent d'une relecture transmise par l'auteur du projet.
- Confirmé dans le texte : λ = RS + RC ; RC dépend de l'écart entre taux servi et taux attendu (le TME peut servir de taux attendu) ; zone morte et saturation.
- Non confirmé : la borne [0 ; 1] (logique), la forme linéaire par morceaux, les six nombres de chaque loi et leur ordre (page 6 à contrôler visuellement).

### S4. S. Rozes, « Construction d'une loi de rachat dynamique », 2021 : ISSU DE LA LITTÉRATURE
- https://www.institutdesactuaires.com/docs/mem/dd7e009b5c8e9673e9b59e72a7ffacb0.pdf
- Tableau I.1, page 15 (lu), qui attribue les valeurs à la 5e étude quantitative d'impact (CEIOPS 2010). Source de la forme linéaire par morceaux.
- R y est le taux servi de l'année précédente ; le notebook utilise le taux servi de la même année.

| Loi | alpha | beta | gamma | delta | RC min | RC max |
|---|---|---|---|---|---|---|
| Basse (Min) | -6 % | -2 % | 1 % | 2 % | -6 % | 20 % |
| Haute (Max) | -4 % | 0 % | 1 % | 4 % | -4 % | 40 % |

### S5. Tables TH00-02 et TF00-02 : À VÉRIFIER (sensibilité seulement)
- Fichiers `data/raw/`, repris d'un projet personnel. Provenance non tracée.
- La mortalité centrale est une loi de Gompertz-Makeham synthétique (ILLUSTRATIF).

## 2. Présent dans le dépôt, non utilisé

- `data/raw/EIOPA_RFR_20260831_Term_Structures.xlsx` : courbe des taux sans risque au 31/08/2026. Le notebook utilise un taux plat.

## 3. Non consultés : aucun chiffre à citer

- Code des assurances, articles A132-3 et A132-11.
- ACPR, Analyses et synthèses n° 84 et n° 59, et webinaire du 16/09/2025 : accès refusé (403).
- SFCR d'assureurs vie (frais réels, duration).
