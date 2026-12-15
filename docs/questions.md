# Réponses aux autres questions des TP

Les questions sur la comparaison et le choix des modèles sont dans [comparaison.md](comparaison.md). Ce fichier regroupe les autres.

## TP 2 : à vous de réfléchir

Nous avons réfléchi à ces trois points et essayé le code en local, mais nous ne l'avons pas gardé dans le dépôt.

**Question 1 : Une règle à vous**

Limiter `campaign` entre 1 et 100. Le maximum du fichier est 63 : au-delà de 100 appels pour un même client, c'est presque sûrement une erreur de comptage. C'est utile pour la banque, car un compteur faux fausserait aussi `nb_contacts_total`.

**Question 2 : Un autre fichier cassé**

Avec `sed`, on remplace l'âge 58 par -58. Le fichier contient 740 clients de 58 ans, donc on attend 740 problèmes, tous sur la règle de l'âge (entre 18 et 100).

**Question 3 : Une feature à vous**

`deja_endette` vaut 1 si le client a un crédit immobilier ou un prêt personnel. C'est une règle fixe, car elle ne dépend d'aucun calcul sur les données. On la connaît avant l'appel, puisque la banque a déjà cette information dans le dossier du client.

## TP 3, partie 1 : données et modèles

**Pourquoi 46 colonnes et pas 19 ?**

Le `OneHotEncoder` crée une colonne par catégorie. Les 9 colonnes de texte deviennent 36 colonnes de 0 et de 1. On ajoute les 9 colonnes numériques et le taux du mois : 36 + 9 + 1 = 46.

**Que fait `cout_metier` ?**

Elle calcule le coût d'une campagne où on appelle tous les clients dont la probabilité atteint le seuil : 5 € par appel et 50 € par client intéressé qu'on n'a pas appelé.

Avec les 4 clients de l'exemple et un seuil de 0,3, on appelle ceux à 0,9 et 0,4 (2 × 5 = 10 €) et on manque celui à 0,2, qui a souscrit (50 €). Le total est de 60 €.

## TP 3, partie 2 : Ruff et pytest

**Que vérifie chaque test de `test_pipeline.py` ?**

| Test | Ce qu'il vérifie | Ce qui casserait sans lui |
|---|---|---|
| `test_toutes_les_colonnes` | Chaque colonne est dans un seul groupe. | Une colonne oubliée serait ignorée sans aucun message. |
| `test_proba_entre_0_et_1` | Les 4 modèles s'entraînent et donnent des probabilités entre 0 et 1. | Un modèle mal branché ne se verrait qu'au vrai entraînement. |
| `test_normalisation_choisie` | La normalisation demandée est bien celle utilisée. | On pourrait croire comparer 3 normalisations en utilisant toujours la même. |
| `test_deterministe` | Deux entraînements donnent le même résultat. | Les chiffres pourraient changer à chaque lancement. |
| `test_categorie_inconnue` | Un métier jamais vu ne fait pas planter la prédiction. | Le modèle planterait en production à la première valeur nouvelle. |
| `test_noms_inconnus` | Un mauvais nom de modèle ou de normalisation est refusé. | Une faute de frappe ne donnerait pas une erreur claire. |

**Quel test échoue quand on casse le code exprès ?**

| Modification | Test qui échoue |
|---|---|
| `"month"` ajouté à `CATEGORIELLES` | `test_toutes_les_colonnes` : la colonne est dans deux groupes. |
| `modele__n_neighbors` renommé en `modele__k` | `test_parametres_grille[knn]` : le paramètre n'existe pas. |
| `>=` remplacé par `>` dans `cout_metier` | Aucun au départ. |

**Pourquoi aucun test n'échoue avec `>` ?**

Les deux signes ne donnent un résultat différent que si une probabilité est exactement égale au seuil, et aucun des seuils testés n'était dans ce cas. On a donc ajouté le seuil 0,4, qui est la probabilité du 2e client : le coût attendu est de 60 €, alors qu'avec `>` on obtient 55 € et le test échoue.

## TP 4, partie 2 : la CI

**Quelle étape est rouge sur la PR cassée exprès ?**

C'est l'étape Ruff (`uv run ruff check src tests`). Elle signale que `os` est importé mais jamais utilisé (F401) et que les imports sont mal rangés (I001). Les tests ne sont même pas lancés, car la CI s'arrête à la première étape en erreur.

**Le bouton Merge est-il disponible ?**

Non, il est bloqué, car la règle sur `main` exige que le contrôle `qualite` soit vert. On a fermé la PR sans la fusionner.
