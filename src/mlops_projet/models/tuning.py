import argparse

from sklearn.model_selection import GridSearchCV, StratifiedKFold
from mlops_projet.models.pipeline import build_pipeline
from mlops_projet.data.split import charger_et_decouper

GRILLES = {
    "logreg": {
        "modele__C": [0.01, 0.1, 1.0]
    },
    "hgb": {
        "modele__learning_rate": [0.05, 0.1],
        "modele__max_depth": [3, None]
    },
    "rf": {
        "modele__max_depth": [10, None],
        "modele__min_samples_leaf": [1, 5]
    },
    "knn": {
        "modele__n_neighbors": [25, 50, 100]
    }
}

def rechercher(model, scaler, X, y):

    pipeline = build_pipeline(model, scaler)

    plis = StratifiedKFold(
        3,
        shuffle=True,
        random_state=42
    )

    recherche = GridSearchCV(
        estimator=pipeline,
        param_grid=GRILLES[model],
        scoring="average_precision",
        cv=plis,
        n_jobs=-1
    )

    recherche.fit(X, y)

    return recherche

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--model",
        choices=["logreg", "hgb", "rf", "knn"],
        default="logreg"
    )

    parser.add_argument(
        "--scaler",
        choices=["standard", "robust", "minmax"],
        default="standard"
    )

    args = parser.parse_args()

    X_train, X_val, X_test, y_train, y_val, y_test = charger_et_decouper()

    recherche = rechercher(
        args.model,
        args.scaler,
        X_train,
        y_train
    )

    for params, score in zip(
        recherche.cv_results_["params"],
        recherche.cv_results_["mean_test_score"]
    ):
        print(f"{params} : PR AUC = {score:.3f}")

    print("Meilleurs paramètres :", recherche.best_params_)
    print(f"PR AUC (CV) = {recherche.best_score_:.3f}")


if __name__ == "__main__":
    main()