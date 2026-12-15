# Comparaison des modèles et réponses aux questions

Ce document regroupe la comparaison des modèles des TP 3 et 4 et les questions qui vont avec. Les autres réponses sont dans [questions.md](questions.md).

## TP 3, partie 1 : recherche des hyperparamètres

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

### Questions

**Question 1 : Quel modèle la normalisation ne change-t-elle pas ? Lequel change-t-elle le plus ? Pourquoi ?**

Le modèle de logistic regression ne change pas en fonction de la normalisation alors qu'il pourrait y être sensible car il utilise des poids associés aux variables. Alors que les modèles de Gradient boosting et de Random Forest ne sont pas sensibles à la normalisation car ils utilisent des arbres de décisions et des seuils. A l'inverse, KNN est sensible à la normalisation car il utilise des distances entre les points comme nous pouvons le voir dans les résultats. 

**Question 2 : Pourquoi knn est-il le moins bon avec RobustScaler ?**

En utilisant describe() sur pdays on put voir que Q1 et Q3 valent -1. Or, RobustScaler divise par cette valeur qui vaut 0. Pour éviter cela elle est remplacée par 1 mais n'est donc pas correcte

**Question 3 : En standard, le meilleur k de knn est 100, le bord de la grille. Que faire ?**

L'idéal serait d'essayer en augmentant l'hyperparamètre que l'on essaye avec KNN pour voir si plus que 100 donne de meilleurs résultats

**Question 4 : Pourquoi chercher sur le train seulement, jamais sur la validation ni le test ?**

Afin de garder une évaluation indépendant du modèle. Si on utilise les valeurs de tests, on risque d'optimiser les hyperparamètres selon les valeurs de tests.

## TP 3, partie 3 : suivi avec MLflow et choix du modèle

Chaque modèle a été entraîné avec `train.py` (normalisation `standard`) et enregistré dans MLflow : paramètres, métriques, empreinte des données et modèle. On a ensuite trié les runs par `cout_val` dans l'interface.

![Runs MLflow triés par cout_val](images/mlflow_runs.png)

| Modèle | cout_val | Seuil | PR AUC (CV) |
|---|---:|---:|---:|
| hgb | **28 800 €** | 0.10 | **0.430** |
| rf | 29 655 € | 0.15 | 0.417 |
| logreg | 32 165 € | 0.10 | 0.390 |
| knn | 32 290 € | 0.10 | 0.337 |

### Questions

**Question 1 : Quel modèle choisissez-vous, et pourquoi ?**

On choisit le modèle hgb (gradient boosting, `learning_rate=0.05`, `max_depth=None`) avec un seuil de 0.1. C'est celui qui coûte le moins cher sur la validation : 28 800 €, soit environ 850 € de moins que la forêt aléatoire et plus de 3 000 € de moins que logreg et knn. Comme c'est aussi lui qui a la meilleure PR AUC, les deux critères sont d'accord. On s'appuie surtout sur le coût parce que c'est ce qui intéresse la banque : un appel coûte 5 € et un client qui aurait souscrit mais qu'on n'a pas appelé en coûte 50.

**Question 2 : Pourquoi choisir sur `cout_val` et pas sur `cout_test` ?**

La validation sert à choisir (le modèle et le seuil), le test sert seulement à annoncer le résultat final. Si on choisissait le modèle avec `cout_test`, on l'adapterait aux données de test et le coût annoncé serait trop optimiste : on n'aurait plus de données jamais vues pour savoir ce que le modèle vaut vraiment une fois en production.

## TP 4, partie 1 : le registre de modèles

**Question 1 : Pourquoi l'API de la séance 5 chargera-t-elle `@champion`, et non `version 2` ?**

L'API charge @champion afin d'utiliser le modèle actuellement désigné comme le meilleur. Si un nouveau modèle plus performant est enregistré, il suffit de déplacer l'alias champion vers sa version, sans avoir à modifier le code de l'API.

**Question 2 : Pourquoi le challenger doit-il être un autre type de modèle ?**

Le challenger doit être d'un autre type afin de disposer d'une alternative performante qui repose sur une méthode d'apprentissage différente. C'st pour éviter que deux modeles presentent les memes faiblesses.

## TP 4, partie 3 : dérive et réentraînement continu

**Question 1 : Le PSI de `month` vaut plus de 10 sur chaque lot. Pourquoi l'avoir exclu ?**

Un lot ne couvre que quelques mois, alors que l'historique en couvre d'autres. Par exemple, lot_2 ne contient presque que des clients de mai. Le PSI de `month` est donc toujours énorme, mais ça vient du calendrier et pas d'un changement des clients. Si on le gardait, on aurait une alerte de dérive à chaque lot et elle ne voudrait plus rien dire.

**Question 2 : Le contrat de la séance 2 refuse lot_3. Quelle règle ? Est-ce une erreur dans les données, ou une dérive ?**

Chez nous, le contrat accepte lot_3 : aucune règle de notre `schema.py` n'est enfreinte (les âges vont de 18 à 95 ans, les catégories sont toutes connues). Les données sont donc valides, mais leur distribution a changé : c'est une dérive et pas une erreur. Le contrat vérifie que chaque valeur est possible, le PSI vérifie que l'ensemble ressemble encore à l'historique.

**Question 3 : Pourquoi ne pas juger le nouveau modèle sur tout lot_3 ?**

Le nouveau modèle a appris sur une moitié de lot_3. Si on le jugeait sur tout le lot, il serait noté en partie sur des clients qu'il connaît déjà, donc son coût serait trop optimiste et la comparaison avec l'ancien modèle serait injuste. On garde donc l'autre moitié, que les deux modèles n'ont jamais vue.

**Question 4 : Étape 2 : que compare-t-on, et quand y a-t-il dérive ?**

À l'étape 2, on compare le dernier lot arrivé à l'historique (les 30 000 premiers clients) sur trois colonnes : `age`, `balance` et `campaign`. Pour chacune, on découpe les valeurs en intervalles et on regarde si la part de clients dans chaque intervalle a changé, ce que le PSI résume en un seul nombre. Il y a dérive dès qu'une colonne dépasse 0,2. Seul lot_3 est dans ce cas, avec 0,346 pour `age`, 0,353 pour `balance` et 0,281 pour `campaign`.

**Question 5 : Étape 3 : quels modèles compare-t-on, sur quels clients, et quand le nouveau devient-il `@champion` ?**

À l'étape 3, on compare deux modèles hgb : l'ancien, entraîné sur l'historique seul, et le nouveau, entraîné sur l'historique, lot_1, lot_2 et la moitié de lot_3. Les deux sont jugés sur les mêmes clients, l'autre moitié de lot_3, avec le coût métier au seuil de 0,1. Le nouveau devient `@champion` seulement s'il coûte strictement moins cher, sinon il devient `@challenger`. Ici il gagne largement : 17 625 € contre 44 450 €.

**Question 6 : Le modèle réentraîné a-t-il les mêmes hyperparamètres que le champion du TP 3 ? Faut-il refaire la recherche à chaque réentraînement ?**

Non. `build_pipeline("hgb")` est appelé sans paramètres, donc il garde les valeurs par défaut de scikit-learn, avec `learning_rate=0.1`, alors que le champion du TP 3 avait `learning_rate=0.05` (`max_depth=None` est le même dans les deux cas). Refaire la recherche à chaque réentraînement n'est pas obligatoire : c'est long, et les bons réglages changent en général moins vite que les données. On pourrait plutôt reprendre ceux du TP 3, et relancer la recherche de temps en temps ou quand le coût se dégrade malgré le réentraînement.