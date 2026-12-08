## Recherche des hyperparamètres

La recherche des meilleurs hyperparamètres est réalisée avec
`GridSearchCV`, en utilisant une validation croisée stratifiée
à 3 plis et la métrique PR AUC (`average_precision`).

### Résultats en validation croisée

| Modèle | StandardScaler | RobustScaler | MinMaxScaler | Meilleurs hyperparamètres |
|---|---:|---:|---:|---|
| Logistic Regression | 0.390 | 0.390 | 0.390 | `C=1.0` |
| HistGradientBoosting | **0.430** | **0.430** | **0.430** | `learning_rate=0.05`, `max_depth=None` |
| Random Forest | 0.417 | 0.417 | 0.417 | `max_depth=None`, `min_samples_leaf=5` |
| KNN | 0.337 | 0.317 | 0.351 | `n_neighbors=100` (Standard/MinMax), `50` (Robust) |

### Analyse des résultats

- **Logistic Regression** : score identique pour les trois
  normalisations (0.390).
- **HistGradientBoosting** : meilleur modèle avec une PR AUC
  de 0.430, indépendamment de la normalisation.
- **Random Forest** : deuxième meilleur modèle avec un score
  de 0.417 pour les trois normalisations.
- **KNN** : sensible au choix de la normalisation.
  MinMaxScaler donne le meilleur résultat (0.351).

### Modèle retenu

Le modèle HistGradientBoosting est retenu car il obtient
la meilleure PR AUC en validation croisée.

- Modèle : `hgb`
- Normalisation : `standard`
- Learning rate : `0.05`
- Max depth : `None`
- PR AUC (CV) : **0.430**

Le choix de StandardScaler est arbitraire puisque les trois
normalisations obtiennent le même score affiché pour ce modèle.

Question 1 : Le modèle de logistic regression ne change pas en fonction de la normalisation alors qu'il pourrait y être sensible car il utilise des poids associés aux variables. Alors que les modèles de Gradient boosting et de Random Forest ne sont pas sensibles à la normalisation car ils utilisent des arbres de décisions et des seuils. A l'inverse, KNN est sensible à la normalisation car il utilise des distances entre les points comme nous pouvons le voir dans les résultats. 

Question 2 : En utilisant describe() sur pdays on put voir que Q1 et Q3 valent -1. Or, RobustScaler divise par cette valeur qui vaut 0. Pour éviter cela elle est remplacée par 1 mais n'est donc pas correcte

Question 3 : L'idéal serait d'essayer en augmentant l'hyperparamètre que l'on essaye avec KNN pour voir si plus que 100 donne de meilleurs résultats

Question 4 : Afin de garder une évaluation indépendant du modèle. Si on utilise les valeurs de tests, on risque d'optimiser les hyperparamètres selon les valeurs de tests.

## Suivi avec MLflow et choix du modèle

Chaque modèle a été entraîné avec `train.py` (normalisation `standard`) et enregistré dans MLflow : paramètres, métriques, empreinte des données et modèle. On a ensuite trié les runs par `cout_val` dans l'interface.

![Runs MLflow triés par cout_val](images/mlflow_runs.png)

| Modèle | cout_val | Seuil | PR AUC (CV) |
|---|---:|---:|---:|
| hgb | **28 800 €** | 0.10 | **0.430** |
| rf | 29 655 € | 0.15 | 0.417 |
| logreg | 32 165 € | 0.10 | 0.390 |
| knn | 32 290 € | 0.10 | 0.337 |

Question 1 : On choisit le modèle hgb (gradient boosting, `learning_rate=0.05`, `max_depth=None`) avec un seuil de 0.1. C'est celui qui coûte le moins cher sur la validation : 28 800 €, soit environ 850 € de moins que la forêt aléatoire et plus de 3 000 € de moins que logreg et knn. Comme c'est aussi lui qui a la meilleure PR AUC, les deux critères sont d'accord. On s'appuie surtout sur le coût parce que c'est ce qui intéresse la banque : un appel coûte 5 € et un client qui aurait souscrit mais qu'on n'a pas appelé en coûte 50.

Question 2 : La validation sert à choisir (le modèle et le seuil), le test sert seulement à annoncer le résultat final. Si on choisissait le modèle avec `cout_test`, on l'adapterait aux données de test et le coût annoncé serait trop optimiste : on n'aurait plus de données jamais vues pour savoir ce que le modèle vaut vraiment une fois en production.

## Utiliser le champion

Question 1 : L'API charge @champion afin d'utiliser le modèle actuellement désigné comme le meilleur. Si un nouveau modèle plus performant est enregistré, il suffit de déplacer l'alias champion vers sa version, sans avoir à modifier le code de l'API.

Question 2 : Le challenger doit être d'un autre type afin de disposer d'une alternative performante qui repose sur une méthode d'apprentissage différente. C'st pour éviter que deux modeles presentent les memes faiblesses.