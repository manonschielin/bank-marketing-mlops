# bank-marketing-mlops

Projet MLOps réalisé à ESIEE Paris (E4). L'objectif est de prédire quels clients d'une banque vont souscrire à un dépôt à terme après un appel téléphonique, et surtout de construire tout ce qu'il faut autour du modèle : contrat de données, tests, suivi des entraînements, registre de modèles, intégration continue et détection de dérive.

## Auteurs

- Manon SCHIELIN, étudiante A
- Thomas QUERO, étudiant B

## Les données

Le fichier `bank-full.csv` (jeu Bank Marketing) contient 45 211 clients et 17 colonnes, rangés par date de mai 2008 à novembre 2010. Seuls 11,7 % des clients ont souscrit.

Les modèles sont comparés avec un coût métier : un appel coûte 5 €, et un client intéressé qu'on n'a pas appelé coûte 50 €. Le but est de trouver le modèle et le seuil qui coûtent le moins cher.

La colonne `duration` (durée de l'appel) n'est pas utilisée, car on ne la connaît qu'une fois l'appel terminé.

## Installation

Il faut [uv](https://docs.astral.sh/uv/) et Python 3.13 ou plus.

```bash
git clone https://github.com/manonschielin/bank-marketing-mlops.git
cd bank-marketing-mlops
uv sync
```

`bank-full.csv` n'est pas dans Git : il faut le placer dans `data/`, puis vérifier qu'il respecte le contrat de données.

```bash
uv run python -m mlops_projet.data.check data/bank-full.csv
```

## Utilisation

Toutes les commandes se lancent depuis la racine du projet.

### 1. Entraîner et comparer les modèles

Quatre modèles sont disponibles : `logreg`, `hgb`, `rf` et `knn`. L'option `--register` inscrit le modèle au registre MLflow. Elle est refusée si des modifications ne sont pas commitées.

```bash
for m in logreg hgb rf knn; do
  uv run python -m mlops_projet.models.train --model $m --register
done
```

Pour voir les résultats sur http://127.0.0.1:5001 :

```bash
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001
```

### 2. Choisir le modèle de production

Le modèle le moins cher reçoit l'alias `@champion`, et le meilleur modèle d'un autre type reçoit `@challenger`.

```bash
uv run python -m mlops_projet.models.promote
```

### 3. Détecter une dérive et réentraîner

On simule l'arrivée de nouveaux clients en trois lots, puis on compare le dernier lot arrivé à l'historique avec le PSI. Il y a dérive si le PSI dépasse 0,2 sur au moins une colonne.

```bash
uv run python -m mlops_projet.data.lots
cp lots_a_venir/lot_*.parquet donnees/lots/
uv run python -m mlops_projet.monitoring.drift
uv run python -m mlops_projet.models.retrain
```

Le modèle réentraîné ne devient `@champion` que s'il coûte moins cher que l'ancien.

## Résultats

| Modèle | PR AUC (validation croisée) | Coût en validation |
|---|---:|---:|
| **hgb** (gradient boosting) | **0,430** | **28 800 €** |
| rf (forêt aléatoire) | 0,417 | 29 655 € |
| logreg (régression logistique) | 0,390 | 32 165 € |
| knn (k plus proches voisins) | 0,337 | 32 290 € |

Seul `lot_3` dérive. Sur une moitié de ce lot qu'aucun des deux modèles n'a vue, le modèle réentraîné coûte 17 625 €, contre 44 450 € pour l'ancien.

L'analyse complète est dans [docs/comparaison.md](docs/comparaison.md), et les réponses aux autres questions des TP dans [docs/questions.md](docs/questions.md).

## Qualité du code

```bash
uv run ruff check src tests
uv run pytest
```

GitHub Actions lance ces deux commandes à chaque pull request et à chaque fusion dans `main`. Les tests qui ont besoin de `data/` y sont sautés, puisque le fichier n'est pas dans Git.

## Organisation du projet

```text
├── .github/workflows/ci.yml   intégration continue
├── docs/
│   ├── comparaison.md         comparaison et choix des modèles
│   ├── questions.md           réponses aux autres questions des TP
│   └── data_contract.md       contrat de données
├── donnees/                   historique et lots reçus
├── src/mlops_projet/
│   ├── data/                  chargement, contrat, découpage, lots
│   ├── features/              création des features et de la cible
│   ├── models/                pipeline, réglages, entraînement, registre
│   └── monitoring/            détection de dérive
└── tests/                     tests pytest
```
