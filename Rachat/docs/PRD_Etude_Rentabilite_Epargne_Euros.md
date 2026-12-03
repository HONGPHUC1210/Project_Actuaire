# PRD : Étude de rentabilité d'un contrat d'épargne en euros (loi de rachat, taux servi, profit testing)

Statut : 🔴 À faire, développement non démarré. Remplace la version du 07/09/2026 ("Suivi de Portefeuille Épargne, Loi de Rachat & Étude de Rentabilité").
Macro CV cible : `\projetrachat` (on garde le nom du placeholder existant pour ne pas casser le mapping de GUIDE.md ; seul le titre change).

## 🎯 Idée / Contexte

Gap identifié sur les offres Actuariat Produits Vie / Épargne / Retraite (ex : Suravenir Actuaire Produits, PRÉVOIR Chargé d'études actuarielles Produits) : la banque de projets ne contient aucun projet de **tarification et de rentabilité d'un produit d'épargne**. `\projetalm` couvre l'allocation d'actifs sur une rente viagère, `\projetemprunteur` couvre la tarification d'une garantie décès, mais rien ne couvre le cycle de vie d'un contrat en euros : taux minimum garanti, taux servi, comportement de rachat, marge de l'assureur.

Ce que les JD demandent et que ce projet doit prouver : **rentabilité multi-normes**, **loi de rachat**, **projection de flux**, **sensibilités**, aide à la décision produit. Le calcul PRIIPS est traité en V2 (optionnel, version simplifiée).

Différence avec l'ancien PRD : on ajoute la **mécanique du taux servi** (TMG, rendement de l'actif, frais), le **profit testing** (PVFP, marge, point mort) et des **scénarios de taux** (dont la hausse des taux, cas typique de rachats massifs). Le portefeuille est réduit à quelques model points pour rester lisible.

Atout : aucune donnée propriétaire n'est nécessaire. Le projet est **déterministe** avec des hypothèses explicites (comme `\projetemprunteur`). La mortalité (TH00-02 / TF00-02) et la courbe des taux (EIOPA) sont publiques.

## 🧭 Périmètre par version

| Version | Contenu | Durée estimée | Utilisable sur CV ? |
|---|---|---|---|
| V1 | 1 model point, taux plat, loi de rachat structurel + conjoncturel, projection de la PM, flux de décès et de rachat, taux servi avec TMG | 3 à 4 jours | Oui, une fois validée |
| V1.5 | Portefeuille de 5 model points (ancienneté), courbe EIOPA, rendement d'actif avec renouvellement, marge, PVFP, point mort, Best Estimate, sensibilités et scénarios de taux | 2 à 3 jours | Oui (version cible pour le CV) |
| V2 (optionnel) | ESG stochastique (Hull-White), TVOG (valeur temps du TMG), KID PRIIPS simplifié (SRI, scénarios, RIY) | 1 semaine | Seulement les éléments réellement faits |

## 📥 Input

- Contrat d'épargne en euros, **prime unique** versée à t = 0, sans versements libres (V1)
- Model points : ancienneté 0, 2, 5, 8, 12 ans ; encours initial par model point (valeurs illustratives)
- Âge de l'assuré et tables de mortalité **TH00-02 / TF00-02** (même chargeur que `\projetemprunteur`)
- Taux de marché m_t : taux plat en V1 ; courbe des taux sans risque **EIOPA** en V1.5 (publique, même source que `\projetalm`)
- Hypothèses produit (illustratives, à lister dans le notebook, jamais présentées comme calibrées sur un produit réel) : TMG g, frais prélevés sur encours c, frais de gestion réels e, frais d'entrée

## 🧪 Hypothèses et conventions à documenter

- Un seul type de produit : fonds en euros, sans unités de compte, sans rente, sans garantie plancher
- Actif adossé : A_t = PM_t (pas de fonds propres, pas de provision pour participation aux excédents dans la V1)
- Événements en fin d'année : revalorisation, puis décès, puis rachat (ordre à écrire dans le notebook)
- Prestation décès = PM revalorisée (simplification)
- Rendement de l'actif y_t : proxy d'un portefeuille obligataire de duration D, dont 1/D est renouvelé chaque année au taux de marché
- Horizon de projection : 30 ans (à trancher), run-off sans affaires nouvelles
- Taux d'actualisation : courbe sans risque, cohérente avec `\projetalm`
- ⚠️ À vérifier avant de l'affirmer : les contraintes réglementaires de participation aux bénéfices du Code des assurances (seuils minimaux de redistribution). La V1 les ignore, et le notebook doit le dire explicitement

## 🧮 Méthodologie

Notations : t année de projection, a ancienneté, g TMG, c frais prélevés sur l'encours, e frais de gestion réels, m_t taux de marché, y_t rendement de l'actif, r_t taux servi, q_{x+t} probabilité de décès, λ_t taux de rachat, v_t facteur d'actualisation.

**Rendement de l'actif (retard par rapport au marché)**

$$
y_t = \left(1 - \tfrac{1}{D}\right) y_{t-1} + \tfrac{1}{D}\, m_t
$$

Quand les taux montent, y_t suit avec retard : c'est ce décalage qui crée le risque de rachat (effet de ciseau).

**Taux servi**

$$
r_t = \max\left(g,\; y_t - c\right)
$$

**Loi de rachat** : structurel (ancienneté) plus conjoncturel (écart entre taux de marché et taux servi), borné.

$$
\lambda_t = \min\left(\lambda_{\max},\; \lambda^{struct}(a+t) + \lambda^{conj}(\Delta_t)\right), \quad \Delta_t = m_t - r_t
$$

Forme de λ^conj à comparer en V1 : (i) logistique, (ii) fonction linéaire par paliers. Les paramètres sont illustratifs et justifiés dans le notebook.

**Dynamique de la provision**

$$
PM_t^{+} = PM_t\,(1 + r_t), \qquad PM_{t+1} = PM_t^{+}\,(1 - q_{x+t})\,(1 - \lambda_t)
$$

**Flux sortants**

$$
Deces_t = q_{x+t}\, PM_t^{+}, \qquad Rachat_t = (1 - q_{x+t})\,\lambda_t\, PM_t^{+}
$$

**Marge annuelle de l'assureur**

$$
Marge_t = PM_t \,(y_t - r_t - e)
$$

Quand le TMG est actif (g > y_t − c), la marge peut devenir négative : c'est le coût de la garantie.

**Profit testing**

$$
PVFP = \sum_{t=0}^{T-1} v_{t+1}\, Marge_t, \qquad \text{marge de profit} = \frac{PVFP}{P_0}
$$

Point mort : première année où la marge cumulée actualisée devient positive.

**Best Estimate du passif** (flux sortants actualisés à la courbe sans risque)

$$
BE = \sum_{t=0}^{T-1} v_{t+1}\,(Deces_t + Rachat_t) + v_T\, PM_T
$$

La comparaison BE contre PM est un contrôle de cohérence à interpréter dans le notebook, sans la présenter comme un résultat réglementaire. Le PVFP déterministe n'inclut pas la valeur temps des options (TVOG) : à signaler.

## 📤 Output attendu

### 1. Loi de rachat
- Courbes λ^struct(ancienneté) et λ^conj(écart de taux), comparaison logistique contre paliers
- Graphique : taux de rachat total selon l'ancienneté et l'écart de taux

### 2. Projection et Best Estimate
- Projection de la PM, des décès et des rachats par model point, puis agrégée
- BE du portefeuille, sensibilité du BE à la loi de rachat (±25 % du rachat conjoncturel, à trancher)

### 3. Rentabilité
- Marge annuelle, PVFP, marge de profit, point mort
- Décomposition : marge sur frais (c − e) contre coût du TMG

### 4. Scénarios et sensibilités
- Taux : central, +100 pb permanent, −100 pb permanent, hausse progressive de +200 pb sur 3 ans (scénario de rachats massifs)
- Rachat structurel ±25 %, TMG (0 %, 0,5 %, 1 %), frais c et e

### 5. V2 (optionnel)
- Scénarios stochastiques de taux (modèle de Hull-White), distribution de la PVFP, estimation du TVOG
- KID simplifié : indicateur de risque, scénarios de performance, RIY. La méthode réglementaire PRIIPS est plus complexe : toute simplification doit être écrite

### 6. Livrables
- Notebook Python documenté : (0) paramètres, (1) loi de rachat, (2) projection, (3) BE, (4) rentabilité, (5) sensibilités, (6) contrôles
- Classeur Excel de recoupement sur 1 model point et 5 ans
- 3 à 4 graphiques clés
- Résumé méthodologique réutilisable dans CV / `bank_projets`

## ✅ Contrôles de cohérence (avant de déclarer le projet terminé)

- PM_0 égale à la prime nette de frais d'entrée ; réconciliation PM_t, décès, rachats, revalorisation à chaque période
- Cas limite : si y = r (pas de frais, pas de TMG actif), la marge est nulle ; si λ = 0 et q = 0, la PM suit la capitalisation au taux servi
- Si l'écart de taux Δ_t augmente, le rachat total augmente (monotonie)
- TMG non actif : marge égale à (c − e) fois la PM ; TMG actif : marge inférieure
- Tables TH/TF : q_x croissant avec l'âge, valeurs ponctuelles contrôlées sur la source officielle
- Recoupement Excel et Python : écart inférieur à 0,01 %

## 🔎 Repos GitHub de référence (à lire, pas à copier)

Résultats de recherche sur GitHub, basés sur les **descriptions seulement** : le code n'a pas été lu, et les licences n'ont pas été vérifiées. Le projet doit rester une implémentation personnelle ; ces repos servent à comparer la structure et les conventions.

| Repo | Intérêt pour ce projet |
|---|---|
| `lifelib-dev/lifelib` | Package de modèles actuariels en Python (229 étoiles). À consulter pour la structure d'un modèle de projection (vérifier s'il contient une bibliothèque épargne) |
| `lewisfogden/heavylight` | Cadre léger de modélisation actuarielle en Python : idée de calculs récursifs par pas de temps |
| `jason-ash/pyesg` | Générateur de scénarios économiques (taux, actions) : référence pour la V2 stochastique |
| `open-source-modelling/Light_Economic_Generator` | Hull-White et Vasicek calibrés sur la courbe EIOPA : référence pour la V2 |
| `open-source-modelling/insurance_jupyter` | Notebooks de recalcul des courbes EIOPA et de test de générateurs : référence pour la courbe de la V1.5 |
| `jean-helmreich/structlab` | Pricer de produits structurés avec scénarios PRIIPs : référence pour la V2 KID |
| `TimWilding/PRIIPS_History` | Routines de statistiques de rendement PRIIPS |
| `monoid-gmbh/kid` | Implémentation du RTS PRIIPs en Haskell : lecture de la méthode |

Aucun repo trouvé qui traite directement "fonds en euros + loi de rachat + profit testing" : la recherche par mots-clés n'a rien donné de pertinent. Cela renforce la valeur du projet comme travail original.

Références littérature sur les lois de rachat dynamiques (non ouvertes, à lire avant de fixer la fonction) : le papier de l'American Academy of Actuaries sur les lapses dynamiques (`actuary.org`, "life-paper-dynamic-lapses"), les notes Milliman sur les rachats partiels dynamiques, et WTW "Dynamic surrender assumptions".

## 🗺️ Plan d'exécution

- [ ] Étape 1 : paramètres, tables TH/TF (réutiliser le chargeur d'`emprunteur`), taux plat
- [ ] Étape 2 : loi de rachat (deux formes), graphiques
- [ ] Étape 3 : projection d'un model point, contrôles de réconciliation
- [ ] Étape 4 : taux servi, rendement d'actif avec retard, marge, PVFP, point mort
- [ ] Étape 5 : recoupement Excel (1 model point, 5 ans)
- [ ] Étape 6 (V1.5) : 5 model points, courbe EIOPA, BE, sensibilités et scénarios de taux
- [ ] Étape 7 : résumé méthodologique et bloc LaTeX `\projetrachat` (FR et EN)
- [ ] Étape 8 (V2, optionnel) : ESG stochastique, TVOG, KID simplifié

## 📝 Description du projet (brouillon, à ne pas utiliser avant validation)

**Titre FR** : Étude de Rentabilité d'un Contrat d'Épargne en Euros : Loi de Rachat et Taux Servi
**Titre EN** : Profitability Study of a Euro-Fund Savings Contract: Surrender Behaviour and Credited Rate

**Bullets CV FR (cible V1.5)** :
- Modélisé en Python la loi de rachat (structurel et conjoncturel) d'un portefeuille de contrats d'épargne en euros, et projeté la provision mathématique, les flux de décès et de rachat sous un taux minimum garanti
- Calculé le Best Estimate du passif et la rentabilité du produit (marge annuelle, valeur actuelle des profits futurs, point mort) à partir de la courbe des taux sans risque EIOPA
- Analysé la sensibilité de la marge et du Best Estimate aux scénarios de hausse et de baisse des taux, au rachat et au taux minimum garanti

**CV bullets EN (V1.5 target)** :
- Modeled in Python the surrender behaviour (structural and dynamic) of a portfolio of euro-fund savings contracts, and projected the mathematical reserve, death and surrender cash flows under a minimum guaranteed rate
- Computed the liability Best Estimate and the product profitability (annual margin, present value of future profits, break-even year) using the EIOPA risk-free curve
- Analyzed margin and Best Estimate sensitivity to rising and falling rate scenarios, surrender assumptions and the guaranteed rate

**Phrase pour la lettre de motivation (§3)** : « j'ai mené un projet académique sur la rentabilité d'un contrat d'épargne en euros : j'ai modélisé le comportement de rachat des assurés, projeté les flux du contrat sous un taux minimum garanti, puis analysé la marge de l'assureur selon différents scénarios de taux. »

**Règle** : si seule la V1 est terminée, supprimer les bullets sur le Best Estimate, la courbe EIOPA et les scénarios de taux. Si la V2 n'est pas faite, ne jamais mentionner PRIIPS, ESG stochastique ni TVOG.

**Keywords ATS couverts** : épargne en euros, loi de rachat, rachat structurel, rachat conjoncturel, taux minimum garanti, taux servi, Best Estimate, rentabilité, profit testing, PVFP, sensibilités, scénarios de taux, courbe EIOPA, Python, Excel. Après V2 seulement : PRIIPS, ESG, TVOG.

## 🔗 Points à trancher avant développement

À confirmer (valeur par défaut proposée entre parenthèses) :
- [ ] Taille du portefeuille (5 model points) et horizon (30 ans)
- [ ] Forme de λ^conj : logistique ou paliers (comparer les deux en V1, garder une)
- [ ] Duration D de l'actif (8 ans) et rendement initial y_0
- [ ] Valeurs illustratives de g, c, e
- [ ] Politique de redistribution (V1 sans provision pour participation aux excédents ; vérifier les seuils du Code des assurances avant de les citer)
- [ ] Source exacte des tables TH/TF et de la courbe EIOPA (date de référence)
- [ ] Faire ou non la V2 (selon la date limite de candidature visée)

## ⚠️ Statut

🔴 À faire, développement non démarré. Aucune ligne de CV ou de lettre ne doit être rédigée au passé tant que le projet n'est pas terminé et validé (principe « no overclaiming »). Macro `\projetrachat` à remplacer dans `bank_projets_FR/EN.tex` une fois le projet validé, puis mettre à jour le mapping dans GUIDE.md section 4.
