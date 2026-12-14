# PRD : Étude de rentabilité d'un contrat d'épargne en euros (produit de référence GMF Altinéo)

Statut : V1 réalisée (notebook complet, Steps 0 à 9). Des points restent à vérifier et à trancher avant toute utilisation sur un CV.
Macro CV cible : `\projetrachat`.

## Idée

Un assuré verse une prime sur un fonds en euros. L'assureur garantit le capital, sert un taux chaque année et l'assuré peut racheter à tout moment. Question : quelle est la valeur actuelle des profits futurs (PVFP) sur 30 ans, et comment dépend-elle des taux de marché, du comportement de rachat, du taux minimum garanti (TMG) et des frais ?

Le projet décrit des mécanismes sur un cas illustratif. Il ne mesure pas la rentabilité réelle de GMF.

## Périmètre

| Réalisé (V1) | Non réalisé |
|---|---|
| 1 model point, prime unique, rachat total | Portefeuille de plusieurs model points (ancienneté) |
| Taux de marché plat et scénarios de chocs | Courbe des taux EIOPA |
| Loi de rachat : structurel constant plus conjoncturel ACPR (lois basse et haute) | Loi structurelle selon l'ancienneté |
| Actif avec retard, taux servi avec TMG | Participation aux bénéfices, PPB, moins-values sur cession |
| Marge, PVFP, point mort, Best Estimate | TVOG, scénarios stochastiques, KID PRIIPS |
| Scénarios, sensibilités, tornado, contrôles | Recoupement Excel à formules |

## Données et hypothèses centrales

| Paramètre | Valeur | Statut |
|---|---|---|
| Versement P_0 | 100 000 € | ILLUSTRATIF |
| Frais sur versement | 3 % (maximum) | SOURCÉ |
| Frais sur encours c | 0,5 % par an | SOURCÉ |
| TMG g | 0 % | SOURCÉ |
| Taux servi 2024 | 2,70 % | SOURCÉ |
| Rendement initial de l'actif y_0 | 3,20 % | DÉRIVÉ (probablement un majorant) |
| Taux de marché et d'actualisation | 3,2 % plats | ILLUSTRATIF |
| Duration D de l'actif | 8 ans | ILLUSTRATIF |
| Frais réels e | 0,3 % | ILLUSTRATIF |
| Rachat structurel | 3 % par an | ILLUSTRATIF, À TRANCHER |
| Âge à la souscription | 50 ans | ILLUSTRATIF |
| Mortalité | Gompertz-Makeham synthétique (tables TF et TH 00-02 en sensibilité) | ILLUSTRATIF, À TRANCHER |
| Coût d'acquisition K_0 | 4 % de P_0 | ILLUSTRATIF, À TRANCHER |
| Horizon | 30 ans | ILLUSTRATIF |

Sources et statuts détaillés : `sources.md` et le registre à la fin du notebook.

## Méthode

Rendement de l'actif et taux servi :

$$y_t = \left(1 - \tfrac{1}{D}\right) y_{t-1} + \tfrac{1}{D}\, m_t, \qquad r_t = \max(g,\; y_t - c)$$

Rachat :

$$\lambda_t = \min\big(1,\; \max(0,\; RS + RC(\Delta_t))\big), \qquad \Delta_t = r_t - TA_t, \qquad TA_t = m_t$$

Provision et flux, en fin d'année (revalorisation, décès, rachat) :

$$PM_t^{+} = PM_t\,(1 + r_t), \qquad PM_{t+1} = PM_t^{+}\,(1 - q_{x+t})\,(1 - \lambda_t)$$

Marge et profit testing :

$$Marge_t = PM_t\,(y_t - r_t - e), \qquad PVFP = \sum_{t=0}^{T-1} v_{t+1}\, Marge_t$$

Point mort : première année où la marge cumulée actualisée dépasse la mise nette, égale à K_0 moins les frais d'entrée (1 000 €).

Best Estimate :

$$BE = \sum_{t=0}^{T-1} v_{t+1}\,(Deces_t + Rachat_t) + v_T\, PM_T$$

## Résultats (cas central, à 30 ans)

| Indicateur | Loi basse | Loi haute |
|---|---|---|
| PVFP | 3 259 € | 1 966 € |
| Point mort | fin de la 6e année | fin de la 7e année |
| Best Estimate | 88 852 € | 92 086 € |
| PM restante sur PM initiale | 58,8 % | 12,0 % |

Enseignements :

- Les sensibilités les plus fortes sont les frais réels e et le prélèvement c (environ 1 600 € de PVFP pour 0,1 point), puis la loi de rachat (1 294 €).
- L'effet d'une hausse de 200 pb dépend de la loi et de l'actualisation. Actualisation plate : PVFP en hausse de 383 € en loi basse, en baisse de 880 € en loi haute. Actualisation au taux du scénario : en baisse de 337 € en loi basse.
- Le TMG à 0 % ne coûte rien dans les scénarios testés. À 1 % avec une baisse de 250 pb, la PVFP devient négative (moins 468 €).

## Contrôles

Le Step 8 compte 34 contrôles : 30 réussis et 4 échecs, tous sur l'horizon (PM restante à 30 ans supérieure à 10 % de la PM initiale). La PVFP à 30 ans est donc une PVFP tronquée. Les valeurs de recette (mortalité constante à 0,2 %) sont reproduites à moins de 1 %.

## Livrables

- `notebooks/projetrachat_altineo.ipynb` : notebook autonome.
- `outputs/` : export HTML, `scenarios.csv`, `projection_5_ans.csv`.
- `docs/project.md` : guide de lecture en vietnamien.
- `requirements.txt`.

## Points ouverts

- Vérifier sur la page 6 de l'ONC 2013 les six paramètres de chaque loi et leur ordre.
- Lire la notice complète d'Altinéo (la copie utilisée est une copie tierce d'une notice de 2015).
- Trancher : K_0 et frais d'entrée dans le point mort, position dans le tunnel ACPR, rachat structurel constant ou selon l'ancienneté.
- Tracer la source des tables TH/TF.
- Choisir l'horizon.

## Description pour le CV (brouillon, à ne pas utiliser avant validation)

**Titre FR** : Étude de rentabilité d'un contrat d'épargne en euros : loi de rachat et taux servi
**Titre EN** : Profitability Study of a Euro-Fund Savings Contract: Surrender Behaviour and Credited Rate

**FR**
- Modélisé en Python la projection d'un contrat d'épargne en euros (rendement d'actif avec retard, taux servi, rachats structurels et conjoncturels, décès)
- Calculé la rentabilité du produit (marge annuelle, PVFP, point mort) et un Best Estimate déterministe
- Analysé la sensibilité de la PVFP aux scénarios de taux, à la loi de rachat, au taux minimum garanti et aux frais

**EN**
- Modelled in Python the projection of a euro-fund savings contract (lagged asset return, credited rate, structural and dynamic surrenders, deaths)
- Computed product profitability (annual margin, present value of future profits, break-even year) and a deterministic Best Estimate
- Analysed the sensitivity of the PVFP to rate scenarios, surrender law, minimum guaranteed rate and fees

Ne jamais mentionner PRIIPS, ESG stochastique, TVOG, courbe EIOPA ou portefeuille multiple : ils ne sont pas faits.
